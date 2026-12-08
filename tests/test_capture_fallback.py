"""Unit tests for Basic-Fetch Bypass capture fallback and 3-item submission cap."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from parliament.capture import capture_evidence_artifacts, needs_browser_capture
from parliament.config import Settings
from parliament.delphi_client import DelphiClient
from parliament.memory import ParliamentMemory
from parliament.ministers.synthesist import SynthesistMinister
from parliament.models import EvidenceBundle, MarketInfo, ScoutBrief, Stance


def _settings(tmp_path: Path) -> Settings:
    skills_dir = tmp_path / "skills"
    (skills_dir / "delphi-judge-rules").mkdir(parents=True, exist_ok=True)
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


def test_needs_browser_capture_flags_social_domains() -> None:
    assert needs_browser_capture("https://x.com/user/status/123") is True
    assert needs_browser_capture("https://www.reddit.com/r/news/123") is True
    assert needs_browser_capture("https://data.elexon.co.uk/api") is False


def test_capture_falls_back_to_text_extract_and_logs_feedback(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    mem = ParliamentMemory(s.sqlite_db_path)

    with patch("playwright.sync_api.sync_playwright", side_effect=RuntimeError("no browser")):
        files = capture_evidence_artifacts(
            url="https://x.com/example/status/1",
            excerpt_text="Primary quote with 42% figure.",
            artifacts_dir=s.artifacts_dir,
            market_address="0xmarket1234567890",
            memory=mem,
        )

    assert len(files) == 1
    assert files[0].name == "source_extract.txt"
    assert "42% figure" in files[0].read_text(encoding="utf-8")
    events = mem.list_feedback()
    assert len(events) == 1
    assert events[0]["event_type"] == "judge_fetch_fail"


def test_synthesist_and_client_enforce_three_item_cap(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    mem = ParliamentMemory(s.sqlite_db_path)
    syn = SynthesistMinister(s, mem)
    client = DelphiClient(s)

    market = MarketInfo(market_address="0xm1", question="Test?")
    brief = ScoutBrief(
        market_address="0xm1",
        source_url="https://bls.gov/cpi",
        title="BLS",
        raw_excerpt="CPI 3.1%",
    )
    bundle = syn.package_brief(market, brief)
    total = 1 + len(bundle.links) + len(bundle.attachment_paths)
    assert total <= 3

    oversized = EvidenceBundle(
        market_address="0xm1",
        stance=Stance.YES,
        note_markdown="note",
        links=["https://a.com", "https://b.com"],
        attachment_paths=[tmp_path / "f1.txt"],
        idempotency_key="k1",
    )
    try:
        client.submit_evidence(oversized, dry_run=True)
        assert False, "Expected ValueError for >3 items"
    except ValueError:
        pass
