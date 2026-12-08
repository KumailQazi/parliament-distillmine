"""Analyst Minister: verifies packaged EvidenceBundle and extracts dated, quantitative claims."""

from __future__ import annotations

from typing import Optional
from openai import OpenAI

from parliament.config import Settings
from parliament.llm_helper import chat_json
from parliament.memory import compute_claim_fingerprint
from parliament.models import EvidenceBundle, EvidenceClaim, MarketInfo, ScoutBrief, Stance


class AnalystMinister:
    """Verifies Synthesist's packaged evidence and extracts structured quantitative claims."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = (
            OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
            if settings.llm_api_key
            else None
        )

    def verify_packet(
        self, market: MarketInfo, brief: ScoutBrief, bundle: EvidenceBundle
    ) -> Optional[EvidenceClaim]:
        if not brief.raw_excerpt.strip() and not bundle.note_markdown.strip():
            return None

        if self.client is None:
            claim = EvidenceClaim(
                market_address=market.market_address,
                claim_text=f"{brief.title}: {brief.raw_excerpt[:350]}",
                quantitative_margin=None,
                stance=Stance.NEUTRAL,
                source_url=brief.source_url,
                published_at=brief.published_at,
                source_tier="social" if brief.requires_browser_capture else "primary",
                confidence=0.5,
            )
            claim.fingerprint = compute_claim_fingerprint(
                market.market_address, claim.claim_text, claim.source_url
            )
            return claim

        prompt = (
            "Verify this packaged evidence packet and extract ONE dated, quantitative claim for the market.\n"
            f"Market Question: {market.question}\n"
            f"Current YES Probability: {market.yes_probability:.2f}\n"
            f"Packaged Evidence Note:\n{bundle.note_markdown[:2500]}\n"
            f"Attachments count: {len(bundle.attachment_paths)}\n\n"
            "Respond strictly as JSON with keys: "
            "claim_text (str), quantitative_margin (str or null), stance ('YES'|'NO'|'NEUTRAL'), "
            "source_tier ('primary'|'secondary'|'social'), confidence (float 0..1)."
        )
        raw = chat_json(self.client, self.settings, prompt, temperature=0.1)
        stance_val = raw.get("stance", "NEUTRAL").upper()
        stance = Stance(stance_val) if stance_val in ("YES", "NO", "NEUTRAL") else Stance.NEUTRAL
        claim = EvidenceClaim(
            market_address=market.market_address,
            claim_text=raw.get("claim_text", brief.raw_excerpt[:300]),
            quantitative_margin=raw.get("quantitative_margin"),
            stance=stance,
            source_url=brief.source_url,
            published_at=brief.published_at,
            source_tier=raw.get("source_tier", "primary"),
            confidence=float(raw.get("confidence", 0.5)),
        )
        claim.fingerprint = compute_claim_fingerprint(
            market.market_address, claim.claim_text, claim.source_url
        )
        return claim
