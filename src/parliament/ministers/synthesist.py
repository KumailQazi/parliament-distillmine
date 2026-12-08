"""Synthesist Minister: packages Scout briefs into self-contained Basic-Fetch Bypass bundles."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from parliament.capture import capture_evidence_artifacts
from parliament.config import Settings
from parliament.memory import ParliamentMemory, compute_claim_fingerprint
from parliament.models import EvidenceBundle, EvidenceClaim, MarketInfo, ScoutBrief, Stance


class SynthesistMinister:
    """Builds a self-contained EvidenceBundle (PNG + extract + manifest.json) before Analysis/Critic."""

    def __init__(self, settings: Settings, memory: ParliamentMemory) -> None:
        self.settings = settings
        self.memory = memory

    def package_brief(self, market: MarketInfo, brief: ScoutBrief) -> EvidenceBundle:
        """Package raw ScoutBrief into Basic-Fetch Bypass artifacts + manifest.json."""
        fp = claim_fp_raw = compute_claim_fingerprint(market.market_address, brief.raw_excerpt[:300], brief.source_url)
        mode_tag = "png" if brief.requires_browser_capture else "txt"
        idem_key = hashlib.sha256(f"{market.market_address}:{claim_fp_raw}:{mode_tag}".encode("utf-8")).hexdigest()[:32]

        if brief.requires_browser_capture:
            attachments: List[Path] = capture_evidence_artifacts(
                url=brief.source_url,
                excerpt_text=brief.raw_excerpt,
                artifacts_dir=self.settings.artifacts_dir,
                market_address=market.market_address,
                memory=self.memory,
            )
            png_files = [p for p in attachments if p.suffix.lower() == ".png"]
            selected_attachments = png_files[:1] if png_files else attachments[:1]
        else:
            # Clean APIs/HTML fetch directly; keep payload lightweight with source_extract.txt
            txt_dir = self.settings.artifacts_dir / market.market_address[:16] / idem_key[:12]
            txt_dir.mkdir(parents=True, exist_ok=True)
            txt_path = txt_dir / "source_extract.txt"
            txt_path.write_text(
                f"SOURCE_URL: {brief.source_url}\nCAPTURED_AT_UTC: {datetime.now(timezone.utc).isoformat()}\n\n{brief.raw_excerpt.strip()}\n",
                encoding="utf-8",
            )
            attachments = [txt_path]
            selected_attachments = [txt_path]

        # Write auditable manifest.json alongside artifacts (kept local; Delphi limit is 3 files)
        manifest_dir = (
            attachments[0].parent
            if attachments
            else (self.settings.artifacts_dir / market.market_address[:16] / idem_key[:12])
        )
        manifest_dir.mkdir(parents=True, exist_ok=True)
        manifest_path = manifest_dir / "manifest.json"
        manifest = {
            "market_address": market.market_address,
            "market_question": market.question,
            "sources": [
                {
                    "url": brief.source_url,
                    "title": brief.title,
                    "language": brief.language,
                    "published_at": brief.published_at,
                    "attachments": [str(p) for p in attachments],
                    "requires_browser_capture": brief.requires_browser_capture,
                }
            ],
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "agent_version": self.settings.agent_id,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        note = (
            f"### Evidence Packet\n"
            f"- **Market:** {market.question}\n"
            f"- **Source Title:** {brief.title}\n"
            f"- **Publication Date:** {brief.published_at or 'See attached capture'}\n"
            f"- **Primary Source:** {brief.source_url}\n\n"
            f"### Verbatim Excerpt\n"
            f"> {brief.raw_excerpt[:1000].strip()}\n"
        )

        return EvidenceBundle(
            market_address=market.market_address,
            stance=Stance.NEUTRAL,
            note_markdown=note,
            links=[brief.source_url],
            attachment_paths=selected_attachments,
            manifest_path=manifest_path,
            idempotency_key=idem_key,
            claim_fingerprint=fp,
        )

    def finalize_bundle(self, bundle: EvidenceBundle, market: MarketInfo, claim: EvidenceClaim) -> EvidenceBundle:
        """Enrich the packaged bundle with the Analyst's verified claim, stance, and margin."""
        margin_line = (
            f"- **Quantitative Margin:** {claim.quantitative_margin}\n"
            if claim.quantitative_margin
            else ""
        )
        enriched_note = (
            f"### Evidence Summary ({claim.stance.value})\n"
            f"- **Market:** {market.question}\n"
            f"- **Dated Fact:** {claim.claim_text}\n"
            f"{margin_line}"
            f"- **Publication Date:** {claim.published_at or 'See attached capture'}\n"
            f"- **Source Tier:** {claim.source_tier}\n"
            f"- **Primary Source:** {claim.source_url}\n\n"
            + bundle.note_markdown
        )
        return bundle.model_copy(
            update={
                "stance": claim.stance,
                "note_markdown": enriched_note,
                "claim_fingerprint": claim.fingerprint or bundle.claim_fingerprint,
            }
        )
