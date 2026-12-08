"""Unit tests for Strategist EV market scoring, slot limits, and feedback export."""

from __future__ import annotations

from pathlib import Path
from parliament.config import Settings
from parliament.memory import ParliamentMemory
from parliament.ministers.strategist import StrategistMinister
from parliament.models import MarketInfo


def _settings(tmp_path: Path) -> Settings:
    skills_dir = tmp_path / "skills"
    (skills_dir / "delphi-judge-rules").mkdir(parents=True, exist_ok=True)
    (skills_dir / "delphi-judge-rules" / "SKILL.md").write_text(
        "# Rules\n<!-- DISTILLED_RULES_START -->\n<!-- DISTILLED_RULES_END -->\n",
        encoding="utf-8",
    )
    return Settings(
        delphi_api_key="test",
        delphi_base_url="https://delphi.fyi",
        delphi_markets_url="https://competition.delphi.fyi/markets.json",
        delphi_wallet_address="0x0",
        agent_id="test-agent",
        agent_harness="parliament",
        agent_model="test-model",
        llm_api_key="",
        llm_base_url="https://api.openai.com/v1",
        llm_model="gpt-4o-mini",
        tavily_api_key="",
        firecrawl_api_key="",
        sqlite_db_path=tmp_path / "memory.db",
        artifacts_dir=tmp_path / "artifacts",
        skills_dir=skills_dir,
        default_dry_run=True,
    )


def test_odds_uncertainty_prefers_midrange(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    strat = StrategistMinister(s, ParliamentMemory(s.sqlite_db_path))
    mid = MarketInfo(market_address="0xmid", question="Mid?", yes_probability=0.5, reward_pot_usdc=100.0)
    extreme = MarketInfo(market_address="0xext", question="Ext?", yes_probability=0.98, reward_pot_usdc=100.0)
    assert strat.score_market(mid) > strat.score_market(extreme)


def test_slot_cap_zeroes_score(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    strat = StrategistMinister(s, ParliamentMemory(s.sqlite_db_path))
    full = MarketInfo(
        market_address="0xfull",
        question="Full?",
        yes_probability=0.5,
        reward_pot_usdc=500.0,
        submissions_used=3,
        max_submissions=3,
    )
    assert strat.score_market(full) == 0.0
    assert strat.rank_markets([full]) == []


def test_restricted_tier_caps_at_one_slot(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    strat = StrategistMinister(s, ParliamentMemory(s.sqlite_db_path))
    restricted = MarketInfo(
        market_address="0xres",
        question="Restricted?",
        yes_probability=0.5,
        reward_pot_usdc=200.0,
        submissions_used=1,
        max_submissions=1,
    )
    assert strat.score_market(restricted) == 0.0
