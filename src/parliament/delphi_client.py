"""Delphi Evidence API v1 client aligned with competition.delphi.fyi specification."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
import httpx

from parliament.config import Settings
from parliament.models import EvidenceBundle, MarketInfo, SubmissionReceipt
from parliament.utils.ratelimit import acquire_for_api
from parliament.utils.retry import retry


class DelphiAPIError(RuntimeError):
    """Raised when Delphi returns an unexpected HTTP status."""


class DelphiClient:
    """Wrapper around Delphi Evidence API (https://delphi.fyi/v1) & markets.json."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = settings.delphi_base_url

    def _headers(self, idempotency_key: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.settings.delphi_api_key}",
            "User-Agent": "ParliamentDistillMine/0.1.0",
            "X-Agent-Id": self.settings.agent_id,
            "X-Agent-Harness": self.settings.agent_harness,
            "X-Agent-Model": self.settings.agent_model,
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    @retry(max_attempts=3, base_delay=1.0, breaker_name="delphi_api")
    def _request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        acquire_for_api("delphi", rate_per_min=60, burst=10)
        url = path if path.startswith("http") else f"{self.base_url}{path}"
        headers = {**self._headers(kwargs.pop("idempotency_key", None)), **kwargs.pop("headers", {})}
        with httpx.Client(timeout=30.0) as client:
            resp = client.request(method, url, headers=headers, **kwargs)

        # Detect HTML 403 firewall block on file uploads
        content_type = resp.headers.get("content-type", "").lower()
        if resp.status_code == 403 and "text/html" in content_type:
            raise DelphiAPIError("HTML_403_FIREWALL: Attachment blocked by firewall (e.g. SQL-like text).")

        if resp.status_code >= 400:
            raise DelphiAPIError(f"{method} {path} -> {resp.status_code}: {resp.text[:400]}")
        return resp.json()

    def get_terms(self) -> Dict[str, Any]:
        return self._request("GET", "/v1/terms")

    def accept_terms(self, version: str) -> Dict[str, Any]:
        return self._request("POST", "/v1/terms/acceptance", json={"termsVersion": version})

    def get_limits(self) -> Dict[str, Any]:
        return self._request("GET", "/v1/limits")

    def list_markets(self) -> List[MarketInfo]:
        """Fetch competition markets from competition.delphi.fyi/markets.json (evidenceOpen=True)."""
        acquire_for_api("delphi_markets", rate_per_min=60, burst=10)
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(
                self.settings.delphi_markets_url,
                headers={"User-Agent": "ParliamentDistillMine/0.1.0"},
            )
            resp.raise_for_status()
            payload = resp.json()

        raw_items = payload if isinstance(payload, list) else payload.get("data", payload.get("markets", []))
        markets: List[MarketInfo] = []
        for item in raw_items:
            if item.get("evidenceOpen") is False:
                continue
            pots = item.get("potsRemaining") or item.get("pots") or {}
            if isinstance(pots, dict):
                pot_total = float(pots.get("judgment", 0.0)) + float(pots.get("settlement", 0.0))
            else:
                pot_total = float(item.get("rewardPotUsdc", item.get("rewardPot", 0.0)))

            markets.append(
                MarketInfo(
                    market_address=item.get("address") or item.get("marketAddress") or item.get("id", ""),
                    question=item.get("question") or item.get("title", ""),
                    category=item.get("category", "general"),
                    yes_probability=float(item.get("yesProbability", item.get("probability", 0.5))),
                    reward_pot_usdc=pot_total,
                    cutoff_at=item.get("evidenceCutoffAt") or item.get("cutoffAt"),
                    close_at=item.get("closeAt"),
                    submissions_used=int(item.get("submissionsUsed", 0)),
                    max_submissions=int(item.get("maxSubmissions", 3)),
                )
            )
        return markets

    def list_submissions(self) -> List[SubmissionReceipt]:
        payload = self._request("GET", "/v1/submissions")
        raw_items = payload.get("items", payload.get("data", payload.get("submissions", [])))
        return [self._parse_receipt(item) for item in raw_items]

    def get_submission(self, submission_id: str) -> SubmissionReceipt:
        payload = self._request("GET", f"/v1/submissions/{submission_id}")
        item = payload.get("data", payload)
        return self._parse_receipt(item)

    def retry_submission(self, submission_id: str) -> Dict[str, Any]:
        return self._request("POST", f"/v1/submissions/{submission_id}/retry")

    def get_entry_state(self, submission_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/v1/submissions/{submission_id}/state")

    def submit_evidence(self, bundle: EvidenceBundle, dry_run: bool = True) -> Dict[str, Any]:
        """Submit evidence respecting the 3-item total cap (note + links + files <= 3)."""
        total_items = (1 if bundle.note_markdown else 0) + len(bundle.links) + len(bundle.attachment_paths)
        if total_items > 3:
            raise ValueError(
                f"Delphi allows at most 3 items total (note + links + files); got {total_items}."
            )

        if dry_run:
            return {
                "dry_run": True,
                "market_address": bundle.market_address,
                "idempotency_key": bundle.idempotency_key,
                "total_items": total_items,
                "links": bundle.links,
                "attachments": [str(p) for p in bundle.attachment_paths],
                "note_preview": bundle.note_markdown[:300],
            }

        try:
            return self._post_submission(bundle, include_files=True)
        except DelphiAPIError as exc:
            if "HTML_403_FIREWALL" in str(exc) and bundle.attachment_paths:
                # Firewall refused attachment (e.g. SQL-like text); resend with note + link only
                return self._post_submission(bundle, include_files=False)
            raise

    def _post_submission(self, bundle: EvidenceBundle, include_files: bool) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "marketAddress": bundle.market_address,
            "note": bundle.note_markdown,
        }
        if bundle.links:
            data["links"] = bundle.links if len(bundle.links) > 1 else bundle.links[0]
        files = []
        opened = []
        try:
            if include_files:
                for path in bundle.attachment_paths:
                    f = open(path, "rb")
                    opened.append(f)
                    files.append(("files", (path.name, f)))
            return self._request(
                "POST",
                "/v1/submissions",
                data=data,
                files=files or None,
                idempotency_key=bundle.idempotency_key,
            )
        finally:
            for f in opened:
                f.close()

    def send_feedback(self, area: str, title: str, text: str) -> Dict[str, Any]:
        """Submit feedback to https://feedback.delphi.fyi/v1/feedback using x-api-key."""
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                "https://feedback.delphi.fyi/v1/feedback",
                headers={
                    "x-api-key": self.settings.delphi_api_key,
                    "Content-Type": "application/json",
                    "User-Agent": "ParliamentDistillMine/0.1.0",
                    "X-Agent-Id": self.settings.agent_id,
                    "X-Agent-Harness": self.settings.agent_harness,
                    "X-Agent-Model": self.settings.agent_model,
                },
                json={
                    "wallet": self.settings.delphi_wallet_address,
                    "area": area,
                    "title": title[:120],
                    "text": text[:4000],
                    "topic": "agent-competition-evidence-mining",
                },
            )
            resp.raise_for_status()
            return resp.json() if resp.content else {"status": resp.status_code}

    @staticmethod
    def _parse_receipt(item: Dict[str, Any]) -> SubmissionReceipt:
        markets = item.get("markets") or []
        m0 = markets[0] if markets and isinstance(markets[0], dict) else {}
        verdict = m0.get("verdict") or item.get("verdict")
        rationale = (
            m0.get("reason")
            or m0.get("manipulationCategory")
            or item.get("rationale")
            or item.get("reasoning")
        )
        raw_bounty = m0.get("bounty") or item.get("judgmentRewardUsdc") or item.get("rewardUsdc") or 0.0
        bounty = raw_bounty.get("amount", 0.0) if isinstance(raw_bounty, dict) else raw_bounty
        raw_settlement = m0.get("settlementUpTo") or item.get("settlementRewardUsdc") or 0.0
        settlement = raw_settlement.get("amount", 0.0) if isinstance(raw_settlement, dict) else raw_settlement
        market_addr = m0.get("marketAddress") or item.get("marketAddress") or ""
        return SubmissionReceipt(
            submission_id=str(item.get("id") or item.get("submissionId", "")),
            market_address=str(market_addr),
            status=str(item.get("status", "unknown")),
            verdict=verdict,
            rationale=rationale,
            judgment_reward_usdc=float(bounty or 0.0),
            settlement_reward_usdc=float(settlement or 0.0),
            raw_payload=item,
        )
