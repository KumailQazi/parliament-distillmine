"""MNEMO-lite SQLite persistent memory layer for Parliament DistillMine."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse

from parliament.models import EvidenceClaim, FeedbackEvent, Stance, SubmissionReceipt


def compute_claim_fingerprint(market_address: str, claim_text: str, source_url: str) -> str:
    """Create a normalized fingerprint to prevent duplicate fact submissions."""
    normalized = " ".join(claim_text.lower().split())
    domain = urlparse(source_url).netloc.lower()
    raw = f"{market_address.lower()}::{domain}::{normalized[:240]}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


class ParliamentMemory:
    """Local-first SQLite evidence graph, stance guard, and verdict journal."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS evidence_graph (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    market_address TEXT NOT NULL,
                    fingerprint TEXT NOT NULL UNIQUE,
                    stance TEXT NOT NULL,
                    claim_text TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'discovered',
                    idempotency_key TEXT,
                    submission_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS source_registry (
                    domain TEXT PRIMARY KEY,
                    requires_browser INTEGER NOT NULL DEFAULT 0,
                    fetch_failures INTEGER NOT NULL DEFAULT 0,
                    accepted_count INTEGER NOT NULL DEFAULT 0,
                    total_reward_usdc REAL NOT NULL DEFAULT 0.0,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS verdict_journal (
                    submission_id TEXT PRIMARY KEY,
                    market_address TEXT NOT NULL,
                    status TEXT NOT NULL,
                    verdict TEXT,
                    rationale TEXT,
                    judgment_reward_usdc REAL NOT NULL DEFAULT 0.0,
                    settlement_reward_usdc REAL NOT NULL DEFAULT 0.0,
                    distilled INTEGER NOT NULL DEFAULT 0,
                    raw_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS feedback_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    market_id TEXT,
                    claim TEXT,
                    source_url TEXT,
                    error_message TEXT,
                    screenshot_path TEXT,
                    suggested_fix TEXT,
                    severity TEXT DEFAULT 'major',
                    reported_at TEXT NOT NULL
                );
                """
            )

    def has_fingerprint(self, fingerprint: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM evidence_graph WHERE fingerprint = ? LIMIT 1",
                (fingerprint,),
            ).fetchone()
            return row is not None

    def get_market_stances(self, market_address: str) -> List[Stance]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT DISTINCT stance FROM evidence_graph
                WHERE market_address = ? AND status IN ('submitted', 'accepted', 'dry_run')
                """,
                (market_address,),
            ).fetchall()
            return [Stance(r["stance"]) for r in rows if r["stance"] in ("YES", "NO")]

    def count_market_submissions(self, market_address: str) -> int:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*) AS cnt FROM evidence_graph
                WHERE market_address = ? AND status IN ('submitted', 'accepted')
                """,
                (market_address,),
            ).fetchone()
            return int(row["cnt"]) if row else 0

    def record_evidence(
        self,
        claim: EvidenceClaim,
        status: str,
        idempotency_key: Optional[str] = None,
        submission_id: Optional[str] = None,
    ) -> None:
        fp = claim.fingerprint or compute_claim_fingerprint(
            claim.market_address, claim.claim_text, claim.source_url
        )
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO evidence_graph (
                    market_address, fingerprint, stance, claim_text,
                    source_url, status, idempotency_key, submission_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(fingerprint) DO UPDATE SET
                    status = excluded.status,
                    idempotency_key = COALESCE(excluded.idempotency_key, evidence_graph.idempotency_key),
                    submission_id = COALESCE(excluded.submission_id, evidence_graph.submission_id)
                """,
                (
                    claim.market_address,
                    fp,
                    claim.stance.value,
                    claim.claim_text,
                    claim.source_url,
                    status,
                    idempotency_key,
                    submission_id,
                    now,
                ),
            )

    def record_receipt(self, receipt: SubmissionReceipt) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO verdict_journal (
                    submission_id, market_address, status, verdict, rationale,
                    judgment_reward_usdc, settlement_reward_usdc, distilled, raw_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
                ON CONFLICT(submission_id) DO UPDATE SET
                    status = excluded.status,
                    verdict = excluded.verdict,
                    rationale = excluded.rationale,
                    judgment_reward_usdc = excluded.judgment_reward_usdc,
                    settlement_reward_usdc = excluded.settlement_reward_usdc,
                    raw_json = excluded.raw_json,
                    updated_at = excluded.updated_at
                """,
                (
                    receipt.submission_id,
                    receipt.market_address,
                    receipt.status,
                    receipt.verdict,
                    receipt.rationale,
                    receipt.judgment_reward_usdc,
                    receipt.settlement_reward_usdc,
                    json.dumps(receipt.raw_payload),
                    now,
                ),
            )

    def get_undistilled_receipts(self) -> List[SubmissionReceipt]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM verdict_journal WHERE distilled = 0 AND rationale IS NOT NULL"
            ).fetchall()
            return [
                SubmissionReceipt(
                    submission_id=r["submission_id"],
                    market_address=r["market_address"],
                    status=r["status"],
                    verdict=r["verdict"],
                    rationale=r["rationale"],
                    judgment_reward_usdc=r["judgment_reward_usdc"],
                    settlement_reward_usdc=r["settlement_reward_usdc"],
                    raw_payload=json.loads(r["raw_json"]),
                )
                for r in rows
            ]

    def mark_receipt_distilled(self, submission_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE verdict_journal SET distilled = 1 WHERE submission_id = ?",
                (submission_id,),
            )

    def log_feedback(self, event: FeedbackEvent) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO feedback_events (
                    event_type, market_id, claim, source_url, error_message,
                    screenshot_path, suggested_fix, severity, reported_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_type,
                    event.market_id,
                    event.claim,
                    event.source_url,
                    event.error_message,
                    event.screenshot_path,
                    event.suggested_fix,
                    event.severity,
                    event.created_at.isoformat(),
                ),
            )

    def list_feedback(self) -> List[Dict[str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT event_type, market_id, claim, source_url, error_message,
                       screenshot_path, suggested_fix, severity, reported_at
                FROM feedback_events ORDER BY id DESC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def summary_stats(self) -> Dict[str, float]:
        with self._connect() as conn:
            ev = conn.execute(
                "SELECT COUNT(*) AS total, COUNT(DISTINCT market_address) AS markets FROM evidence_graph WHERE status IN ('submitted', 'accepted')"
            ).fetchone()
            vj = conn.execute(
                "SELECT COALESCE(SUM(judgment_reward_usdc + settlement_reward_usdc), 0.0) AS rewards FROM verdict_journal"
            ).fetchone()
            return {
                "submitted_count": int(ev["total"]) if ev else 0,
                "markets_covered": int(ev["markets"]) if ev else 0,
                "total_usdc_rewards": float(vj["rewards"]) if vj else 0.0,
            }
