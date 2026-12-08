"""Unit tests for MNEMO-lite memory, Critic gates, Strategist scoring, and receipt distillation."""

from __future__ import annotations

from pathlib import Path
from parliament.config import Settings
from parliament.memory import ParliamentMemory, compute_claim_fingerprint
from parliament.ministers.analyst import AnalystMinister
from parliament.ministers.critic import CriticMinister
from parliament.ministers.strategist import StrategistMinister
from parliament.ministers.synthesist import SynthesistMinister
from parliament.models import EvidenceClaim, FeedbackEvent, MarketInfo, ScoutBrief, Stance, SubmissionReceipt


def _make_settings(tmp_path: Path) -> Settings:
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


def test_critic_blocks_duplicate_and_cancelling_stance(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    memory = ParliamentMemory(settings.sqlite_db_path)
    critic = CriticMinister(settings, memory)
    market = MarketInfo(market_address="0xmarket1", question="Will X happen?", yes_probability=0.5)

    claim_yes = EvidenceClaim(
        market_address="0xmarket1",
        claim_text="Official report confirms X.",
        stance=Stance.YES,
        source_url="https://example.gov/report",
        confidence=0.9,
        fingerprint=compute_claim_fingerprint("0xmarket1", "Official report confirms X.", "https://example.gov/report"),
    )
    verdict1 = critic.evaluate(market, claim_yes)
    assert verdict1.approved is True

    memory.record_evidence(claim_yes, status="submitted", submission_id="sub-1")

    # Duplicate fingerprint must be rejected
    verdict_dup = critic.evaluate(market, claim_yes)
    assert verdict_dup.approved is False
    assert verdict_dup.is_duplicate is True

    # Opposite stance on same market must be rejected (anti-cancellation)
    claim_no = EvidenceClaim(
        market_address="0xmarket1",
        claim_text="Different source says NO.",
        stance=Stance.NO,
        source_url="https://other.gov/note",
        confidence=0.9,
        fingerprint=compute_claim_fingerprint("0xmarket1", "Different source says NO.", "https://other.gov/note"),
    )
    verdict_cancel = critic.evaluate(market, claim_no)
    assert verdict_cancel.approved is False
    assert verdict_cancel.cancels_prior_stance is True


def test_strategist_ranking_and_receipt_distillation(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    memory = ParliamentMemory(settings.sqlite_db_path)
    strategist = StrategistMinister(settings, memory)

    m1 = MarketInfo(market_address="0xm1", question="M1?", yes_probability=0.50, reward_pot_usdc=200.0, submissions_used=0)
    m2 = MarketInfo(market_address="0xm2", question="M2?", yes_probability=0.95, reward_pot_usdc=200.0, submissions_used=0)
    m3 = MarketInfo(market_address="0xm3", question="M3?", yes_probability=0.50, reward_pot_usdc=500.0, submissions_used=3)

    ranked = strategist.rank_markets([m2, m3, m1])
    assert [m.market_address for m in ranked] == ["0xm1", "0xm2"]

    receipt = SubmissionReceipt(
        submission_id="sub-42",
        market_address="0xm1",
        status="judged",
        verdict="accepted",
        rationale="Primary PDF table shifted forecaster +8%.",
        judgment_reward_usdc=14.5,
    )
    added = strategist.distill_receipts([receipt])
    assert added == 1

    skill_text = (settings.skills_dir / "delphi-judge-rules" / "SKILL.md").read_text(encoding="utf-8")
    assert "sub-42" in skill_text
    assert "Primary PDF table shifted forecaster +8%." in skill_text


def test_synthesist_before_analyst_and_feedback_export(tmp_path: Path) -> None:
    settings = _make_settings(tmp_path)
    memory = ParliamentMemory(settings.sqlite_db_path)
    synthesist = SynthesistMinister(settings, memory)
    analyst = AnalystMinister(settings)
    strategist = StrategistMinister(settings, memory)

    market = MarketInfo(market_address="0xm99", question="Will CPI exceed 3%?", yes_probability=0.5)
    brief = ScoutBrief(
        market_address="0xm99",
        source_url="https://bls.gov/cpi/release",
        title="BLS Release",
        published_at="2026-12-07",
        raw_excerpt="CPI rose 3.2% YoY in November 2026.",
    )
    bundle = synthesist.package_brief(market, brief)
    assert bundle.manifest_path is not None and bundle.manifest_path.exists()
    assert len(bundle.attachment_paths) >= 1

    claim = analyst.verify_packet(market, brief, bundle)
    assert claim is not None

    memory.log_feedback(
        FeedbackEvent(
            event_type="api_error",
            market_id="0xm99",
            source_url="https://bls.gov/cpi/release",
            error_message="429 Too Many Requests without Retry-After header",
            suggested_fix="Include Retry-After seconds on /v1/submissions 429 responses.",
            severity="major",
        )
    )
    report_path = strategist.export_feedback_report(tmp_path / "feedback.md")
    assert "429 Too Many Requests" in report_path.read_text(encoding="utf-8")


def test_ported_utilities_and_freshness_decay(tmp_path: Path) -> None:
    from datetime import datetime, timedelta, timezone
    from parliament.utils.credibility import credibility, is_non_english_opportunity
    from parliament.utils.translate import build_packet
    from parliament.utils.ratelimit import TokenBucket
    from parliament.utils.retry import CircuitBreaker, DeadLetterQueue

    tier_gov, score_gov, _ = credibility("https://www.bls.gov/news.release/cpi.htm")
    tier_soc, score_soc, _ = credibility("https://x.com/user/status/123")
    assert tier_gov == 1 and tier_soc == 5 and score_gov > score_soc
    assert is_non_english_opportunity("https://www.boj.or.jp/en/index.html") is True

    bad_tx = build_packet("Inflation hit 3.2% in 2026.", "Inflation rose in 2026.", "de")
    assert bad_tx["entities_aligned"] is False
    assert "3.2%" in bad_tx["alignment_detail"]["missing_numbers"]

    good_tx = build_packet("Inflation hit 3.2% in 2026.", "Inflation reached 3.2% in 2026.", "de")
    assert good_tx["entities_aligned"] is True

    tb = TokenBucket(rate_per_min=60, burst=2)
    assert tb.acquire() is True and tb.acquire() is True and tb.acquire(timeout=0.01) is False

    cb = CircuitBreaker(failure_threshold=2, reset_timeout_s=60)
    cb.record_failure("api")
    assert cb.is_open("api") is False
    cb.record_failure("api")
    assert cb.is_open("api") is True

    dlq = DeadLetterQueue(tmp_path / "dlq.jsonl")
    dlq.push("scout", {"market": "0x1"}, "timeout")
    assert len(dlq.read_all()) == 1

    settings = _make_settings(tmp_path)
    critic = CriticMinister(settings, ParliamentMemory(settings.sqlite_db_path))
    now_iso = datetime.now(timezone.utc).isoformat()
    old_iso = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    ok_new, w_new = critic.check_freshness(now_iso)
    ok_old, w_old = critic.check_freshness(old_iso)
    assert ok_new is True and ok_old is False and w_new > w_old


def test_nvidia_nim_auto_disables_thinking(tmp_path: Path) -> None:
    from dataclasses import replace
    from parliament.llm_helper import build_chat_kwargs

    base = _make_settings(tmp_path)
    nim = replace(
        base,
        llm_base_url="https://integrate.api.nvidia.com/v1",
        llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
    )
    nim_kwargs = build_chat_kwargs(nim, "test prompt")
    assert nim_kwargs["extra_body"] == {"chat_template_kwargs": {"enable_thinking": False}}

    openai_kwargs = build_chat_kwargs(base, "test prompt")
    assert "extra_body" not in openai_kwargs


def test_scout_duckduckgo_html_parser(tmp_path: Path) -> None:
    from parliament.ministers.scout import ScoutMinister

    settings = _make_settings(tmp_path)
    scout = ScoutMinister(settings)
    market = MarketInfo(market_address="0xddg", question="Will Elexon Insights publish 39,700 MW+?")
    queries = scout.build_queries(market)
    assert "Elexon Insights" in queries[0]

    sample_html = """
    <div class="result">
      <a class="result__a" href="/l/?uddg=https%3A%2F%2Fdata.elexon.co.uk%2Freport">Elexon Demand Report</a>
      <div class="result__snippet">GB INDO forecast reached 40,100 MW on Dec 8.</div>
    </div>
    """
    briefs = scout._parse_duckduckgo_html(market, sample_html)
    assert len(briefs) == 1
    assert briefs[0].source_url == "https://data.elexon.co.uk/report"
    assert "40,100 MW" in briefs[0].raw_excerpt
