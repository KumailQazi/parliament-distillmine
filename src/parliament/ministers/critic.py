"""Critic Minister: Preflight Gate, Baseline Knowledge Probe, and Paired-Forecast Delta Gate."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple
from openai import OpenAI

from parliament.config import Settings
from parliament.llm_helper import chat_json
from parliament.memory import ParliamentMemory, compute_claim_fingerprint
from parliament.models import CriticVerdict, EvidenceBundle, EvidenceClaim, MarketInfo, Stance
from parliament.utils.credibility import credibility


class CriticMinister:
    """Runs preflight saturation checks and final go/no-go using packaged evidence + SKILL.md."""

    def __init__(self, settings: Settings, memory: ParliamentMemory) -> None:
        self.settings = settings
        self.memory = memory
        self.client = (
            OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
            if settings.llm_api_key
            else None
        )

    def check_freshness(self, published_date: Optional[str]) -> Tuple[bool, float]:
        """Score evidence freshness with decay (uses stdlib datetime; no external dateutil needed)."""
        if not published_date:
            return True, 0.5
        try:
            raw = published_date.strip().replace("Z", "+00:00")
            pub = datetime.fromisoformat(raw)
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            age_hours = max(0.0, (datetime.now(timezone.utc) - pub).total_seconds() / 3600.0)
            if age_hours < 1:
                return True, 1.0
            if age_hours < 24:
                return True, 0.9
            if age_hours < 72:
                return True, 0.7
            if age_hours < 168:
                return True, 0.5
            return False, 0.2
        except Exception:
            return True, 0.5

    def load_judge_rules(self) -> str:
        rules_path: Path = self.settings.skills_dir / "delphi-judge-rules" / "SKILL.md"
        if rules_path.exists():
            return rules_path.read_text(encoding="utf-8")
        return ""

    def preflight_gate(self, market: MarketInfo, bundle: EvidenceBundle) -> Optional[CriticVerdict]:
        """Cheap preflight check BEFORE burning Analyst LLM tokens."""
        used = max(market.submissions_used, self.memory.count_market_submissions(market.market_address))
        if used >= market.max_submissions:
            return CriticVerdict(
                approved=False,
                reason=f"Market slot cap reached ({used}/{market.max_submissions}).",
                matched_rules=["slot_cap"],
            )
        if self.memory.has_fingerprint(bundle.claim_fingerprint):
            return CriticVerdict(
                approved=False,
                reason="Duplicate packet already recorded in MNEMO-lite evidence graph.",
                is_duplicate=True,
                matched_rules=["dedupe_fingerprint"],
            )
        return None

    def evaluate(
        self,
        market: MarketInfo,
        claim: EvidenceClaim,
        bundle: Optional[EvidenceBundle] = None,
    ) -> CriticVerdict:
        matched_rules: List[str] = []

        # 1. Slot budget check (max 3 per market)
        used = max(market.submissions_used, self.memory.count_market_submissions(market.market_address))
        if used >= market.max_submissions:
            return CriticVerdict(
                approved=False,
                reason=f"Market slot cap reached ({used}/{market.max_submissions}).",
                matched_rules=["slot_cap"],
            )

        # 2. MNEMO-lite duplicate fingerprint check
        fp = claim.fingerprint or compute_claim_fingerprint(
            market.market_address, claim.claim_text, claim.source_url
        )
        if self.memory.has_fingerprint(fp):
            return CriticVerdict(
                approved=False,
                reason="Duplicate fact/source already recorded in MNEMO-lite evidence graph.",
                is_duplicate=True,
                matched_rules=["dedupe_fingerprint"],
            )

        # 3. Anti-cancellation stance check (evidence for both sides cancels out)
        prior_stances = self.memory.get_market_stances(market.market_address)
        if claim.stance in (Stance.YES, Stance.NO):
            opposite = Stance.NO if claim.stance == Stance.YES else Stance.YES
            if opposite in prior_stances:
                return CriticVerdict(
                    approved=False,
                    reason=f"Cancels prior {opposite.value} stance on this market.",
                    cancels_prior_stance=True,
                    matched_rules=["anti_cancellation"],
                )

        if claim.stance == Stance.NEUTRAL:
            return CriticVerdict(
                approved=False,
                reason="Claim stance is NEUTRAL; unlikely to move forecaster probability.",
                matched_rules=["directional_movement"],
            )

        # 4. Baseline Knowledge Probe + Paired-Forecast Delta Gate on packaged note
        if self.client is None:
            approved = claim.confidence >= 0.6
            return CriticVerdict(
                approved=approved,
                reason="Offline heuristic pass (no LLM key configured for baseline probe).",
                estimated_delta_p=0.05 if approved else 0.0,
                matched_rules=["offline_heuristic"],
            )

        rules_text = self.load_judge_rules()
        packet_note = bundle.note_markdown[:2000] if bundle else claim.claim_text
        attachments_info = [p.name for p in bundle.attachment_paths] if bundle else []
        prompt = (
            "You are the Critic Minister simulating the Delphi AI Forecaster & Judge.\n"
            f"Distilled Judge Rules:\n{rules_text[:2000]}\n\n"
            f"Market Question: {market.question}\n"
            f"Current Forecaster YES Probability: {market.yes_probability:.2f}\n"
            f"Candidate Claim ({claim.stance.value}): {claim.claim_text}\n"
            f"Quantitative Margin: {claim.quantitative_margin or 'N/A'}\n"
            f"Attachments: {attachments_info}\n"
            f"Packaged Note:\n{packet_note}\n\n"
            "Evaluate:\n"
            "1. Does a frontier forecaster ALREADY know this fact without seeing the submission?\n"
            "2. Is the claim 100% directly supported by the excerpt WITHOUT extrapolating a partial time window into a future NO/YES?\n"
            "3. If yes to (2) and no to (1), how much would this packaged evidence move P(YES) in absolute terms (0.00 to 0.50)?\n"
            "Respond strictly as JSON: "
            "{baseline_already_knows: bool, estimated_delta_p: float, approve: bool, reason: str}"
        )
        raw = chat_json(self.client, self.settings, prompt, temperature=0.0)
        already_known = bool(raw.get("baseline_already_knows", False))
        delta_p = float(raw.get("estimated_delta_p", 0.0))
        approve = bool(raw.get("approve", False)) and (not already_known) and (delta_p >= 0.04)

        return CriticVerdict(
            approved=approve,
            reason=str(raw.get("reason", "")),
            baseline_already_knows=already_known,
            estimated_delta_p=delta_p,
            matched_rules=matched_rules + ["baseline_probe", "paired_delta_gate"],
        )
