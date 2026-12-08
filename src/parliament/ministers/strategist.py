"""Strategist Minister: market opportunity scoring, receipt distillation, and feedback export."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import List

from parliament.config import Settings
from parliament.memory import ParliamentMemory
from parliament.models import MarketInfo, SubmissionReceipt


class StrategistMinister:
    """Ranks Delphi markets and distills submission receipts into SKILL.md rules."""

    def __init__(self, settings: Settings, memory: ParliamentMemory) -> None:
        self.settings = settings
        self.memory = memory

    def score_market(self, market: MarketInfo) -> float:
        """Score market by odds uncertainty (sweet spot 0.15-0.85), pot size, and remaining slots."""
        used = max(market.submissions_used, self.memory.count_market_submissions(market.market_address))
        slots_left = max(0, market.max_submissions - used)
        if slots_left == 0:
            return 0.0

        # Peak uncertainty at p = 0.50 (4 * p * (1 - p) in [0, 1])
        uncertainty = 4.0 * market.yes_probability * (1.0 - market.yes_probability)
        pot_factor = max(1.0, market.reward_pot_usdc)
        score = round(pot_factor * (0.3 + 0.7 * uncertainty) * (slots_left / 3.0), 4)
        return score

    def rank_markets(self, markets: List[MarketInfo]) -> List[MarketInfo]:
        for m in markets:
            m.opportunity_score = self.score_market(m)
        return sorted(
            [m for m in markets if m.opportunity_score > 0],
            key=lambda m: m.opportunity_score,
            reverse=True,
        )

    def distill_receipts(self, receipts: List[SubmissionReceipt]) -> int:
        """Persist receipts and append new distilled rules to skills/delphi-judge-rules/SKILL.md."""
        for r in receipts:
            self.memory.record_receipt(r)

        undistilled = self.memory.get_undistilled_receipts()
        if not undistilled:
            return 0

        new_bullets: List[str] = []
        for r in undistilled:
            reward = r.judgment_reward_usdc + r.settlement_reward_usdc
            outcome = "ACCEPTED" if reward > 0 else "NO_REWARD"
            rationale = (r.rationale or "").replace("\n", " ").strip()[:220]
            ts = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            new_bullets.append(
                f"- [{ts}] `{r.submission_id}` ({outcome}, ${reward:.2f}): {rationale}"
            )
            self.memory.mark_receipt_distilled(r.submission_id)

        rules_path: Path = self.settings.skills_dir / "delphi-judge-rules" / "SKILL.md"
        if rules_path.exists():
            content = rules_path.read_text(encoding="utf-8")
            now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            stats = self.memory.summary_stats()
            lines = content.splitlines()
            updated_lines = []
            for line in lines:
                if line.startswith("## Last Updated:"):
                    updated_lines.append(f"## Last Updated: {now_iso}")
                elif line.startswith("## Markets Covered:"):
                    updated_lines.append(f"## Markets Covered: {stats['markets_covered']}")
                elif line.startswith("## Submissions Analyzed:"):
                    updated_lines.append(f"## Submissions Analyzed: {len(receipts)}")
                else:
                    updated_lines.append(line)
            content = "\n".join(updated_lines) + ("\n" if content.endswith("\n") else "")

            marker = "<!-- DISTILLED_RULES_END -->"
            if marker in content:
                insertion = "\n".join(new_bullets) + "\n" + marker
                content = content.replace(marker, insertion, 1)
            rules_path.write_text(content, encoding="utf-8")

        return len(new_bullets)

    def export_feedback_report(self, out_path: Path) -> Path:
        """Export structured Arena Friction & Reliability Report for the $250 Feedback Bounties."""
        events = self.memory.list_feedback()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Delphi Agent Arena — Structured Feedback & Reliability Report",
            "",
            f"Generated: {datetime.now(timezone.utc).isoformat()}",
            f"Agent ID: `{self.settings.agent_id}`",
            "",
            "## Observed Friction & Edge Cases",
            "",
        ]
        if not events:
            lines.append("- No friction events logged yet.")
        else:
            for ev in events:
                lines.append(
                    f"- **[{ev['severity'].upper()} | {ev['event_type']}]** `{ev['source_url']}` "
                    f"(market={ev.get('market_id') or 'N/A'}, {ev['reported_at']})\n"
                    f"  - Error: `{str(ev.get('error_message') or '')[:300]}`\n"
                    f"  - Suggested Fix: {ev.get('suggested_fix') or 'N/A'}"
                )
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return out_path
