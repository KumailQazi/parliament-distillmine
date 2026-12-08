"""Typer CLI for Parliament DistillMine."""

from __future__ import annotations

import json
from pathlib import Path
import httpx
import typer
from rich.console import Console
from rich.table import Table

from parliament.config import load_settings
from parliament.delphi_client import DelphiClient
from parliament.memory import ParliamentMemory
from parliament.ministers.analyst import AnalystMinister
from parliament.ministers.critic import CriticMinister
from parliament.ministers.scout import ScoutMinister
from parliament.ministers.strategist import StrategistMinister
from parliament.ministers.synthesist import SynthesistMinister
from parliament.models import MarketInfo, ScoutBrief

app = typer.Typer(help="Parliament DistillMine — Delphi Evidence Mining Agent")
console = Console()


@app.command()
def init(
    accept_terms: bool = typer.Option(False, help="Accept Delphi evidence terms if not yet accepted"),
) -> None:
    """Initialize SQLite memory and run full pre-flight verification checklist."""
    settings = load_settings()
    memory = ParliamentMemory(settings.sqlite_db_path)

    checks = Table(title="Parliament Init Verification Checklist")
    checks.add_column("Check")
    checks.add_column("Status")
    checks.add_column("Details")

    # 1. SQLite DB
    checks.add_row("SQLite Memory", "PASS", str(memory.db_path))

    # 2. Skills directory
    rules_file = settings.skills_dir / "delphi-judge-rules" / "SKILL.md"
    checks.add_row(
        "Skills Directory",
        "PASS" if rules_file.exists() else "WARN",
        str(rules_file),
    )

    # 3. Playwright Chromium launch test
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            b.close()
        checks.add_row("Playwright Chromium", "PASS", "Headless browser ready")
    except Exception as exc:
        checks.add_row("Playwright Chromium", "FAIL", f"Run `uv run playwright install chromium` ({exc})")

    # 4. LLM / Ollama check
    if "localhost" in settings.llm_base_url or "127.0.0.1" in settings.llm_base_url:
        try:
            r = httpx.get(settings.llm_base_url.replace("/v1", "/api/tags"), timeout=3.0)
            checks.add_row("Local LLM (Ollama)", "PASS" if r.status_code == 200 else "WARN", f"HTTP {r.status_code}")
        except Exception as exc:
            checks.add_row("Local LLM (Ollama)", "WARN", str(exc))
    else:
        checks.add_row(
            "LLM API Key",
            "PASS" if settings.llm_api_key else "WARN",
            settings.llm_model if settings.llm_api_key else "LLM_API_KEY unset (offline heuristic mode)",
        )

    # 5. Delphi API key, limits, standing & terms
    if not settings.delphi_api_key or "your_delphi_api_key" in settings.delphi_api_key:
        checks.add_row(
            "Delphi API",
            "WARN",
            "Set DELPHI_API_ACCESS_KEY in .env (create at https://api-access.delphi.fyi/)",
        )
    else:
        try:
            client = DelphiClient(settings)
            limits = client.get_limits()
            ldata = limits.get("data", limits)
            standing = ldata.get("standing") or {}
            tier = standing.get("tier", "standard")
            if tier == "restricted":
                reasons = standing.get("restrictedReasons", [])
                checks.add_row("Delphi Standing", "WARN", f"restricted: {reasons}")
            else:
                checks.add_row("Delphi Limits", "PASS", f"tier={tier}")

            terms = client.get_terms()
            data = terms.get("data", terms)
            version = data.get("version") or data.get("termsVersion")
            terms_url = data.get("url", "https://delphi.fyi/tos")
            if data.get("acceptedAt"):
                checks.add_row("Delphi Terms", "PASS", f"v{version} accepted")
            elif accept_terms and version:
                client.accept_terms(str(version))
                checks.add_row("Delphi Terms", "PASS", f"Accepted v{version}")
            else:
                checks.add_row(
                    "Delphi Terms",
                    "WARN",
                    f"Not accepted yet ({terms_url}). Re-run with --accept-terms to accept v{version}.",
                )
        except Exception as exc:
            msg = str(exc)
            if "401" in msg or "no_delphi_account" in msg:
                msg = f"{msg} (See https://competition.delphi.fyi/key-recovery.md)"
            elif "404" in msg:
                msg = f"{msg} (No evidence access yet; verify DoraHacks registration with your Delphi wallet)"
            checks.add_row("Delphi API & Terms", "FAIL", msg)

    console.print(checks)


@app.command()
def status() -> None:
    """Show local MNEMO-lite stats and Delphi API rate limits."""
    settings = load_settings()
    memory = ParliamentMemory(settings.sqlite_db_path)
    stats = memory.summary_stats()

    table = Table(title="Parliament DistillMine Status")
    table.add_column("Metric")
    table.add_column("Value")
    table.add_row("Submitted Evidence", str(stats["submitted_count"]))
    table.add_row("Markets Covered (min 3)", str(stats["markets_covered"]))
    table.add_row("Total USDC Rewards", f"${stats['total_usdc_rewards']:.2f}")
    console.print(table)

    if settings.delphi_api_key and "your_delphi_api_key" not in settings.delphi_api_key:
        client = DelphiClient(settings)
        limits = client.get_limits()
        console.print("[cyan]Delphi Limits:[/cyan]", limits.get("data", limits))


@app.command("run-market")
def run_market(
    top: int = typer.Option(3, help="Number of top-scored markets to process"),
    live: bool = typer.Option(False, help="Actually POST to Delphi (default is dry-run)"),
) -> None:
    """Run Strategist -> Scout -> Synthesist -> Preflight -> Analyst -> Critic -> Delphi."""
    settings = load_settings()
    dry_run = not live
    memory = ParliamentMemory(settings.sqlite_db_path)
    client = DelphiClient(settings)

    strategist = StrategistMinister(settings, memory)
    scout = ScoutMinister(settings)
    synthesist = SynthesistMinister(settings, memory)
    analyst = AnalystMinister(settings)
    critic = CriticMinister(settings, memory)

    markets = client.list_markets()
    if not markets:
        console.print("[yellow]No open competition markets found at markets.json.[/yellow]")
        return

    # Check standing tier before batch (restricted accounts capped at 1 per market)
    try:
        ldata = client.get_limits()
        ldata = ldata.get("data", ldata)
        standing = ldata.get("standing") or {}
        if standing.get("tier") == "restricted":
            console.print(f"[yellow]Account restricted:[/yellow] {standing.get('restrictedReasons')}")
            for m in markets:
                m.max_submissions = 1
    except Exception:
        pass

    ranked = strategist.rank_markets(markets)[:top]
    console.print(f"[cyan]Processing {len(ranked)} markets (dry_run={dry_run})[/cyan]")

    for market in ranked:
        console.rule(f"{market.question} (score={market.opportunity_score})")
        briefs = scout.discover(market)
        for brief in briefs:
            # 1. Synthesist packages raw evidence (PNG + extract + manifest.json)
            bundle = synthesist.package_brief(market, brief)

            # 2. Preflight Gate (cheap saturation & dedupe check before Analyst LLM tokens)
            preflight_reject = critic.preflight_gate(market, bundle)
            if preflight_reject:
                console.print(f"[yellow]Preflight rejected:[/yellow] {preflight_reject.reason}")
                continue

            # 3. Analyst verifies packaged evidence & extracts quantitative claim
            claim = analyst.verify_packet(market, brief, bundle)
            if not claim:
                continue

            # 4. Critic runs Baseline Knowledge Probe & Paired-Forecast Delta Gate
            final_bundle = synthesist.finalize_bundle(bundle, market, claim)
            verdict = critic.evaluate(market, claim, final_bundle)
            if not verdict.approved:
                console.print(f"[yellow]Critic rejected:[/yellow] {verdict.reason}")
                continue

            # 5. Submit (or dry-run)
            resp = client.submit_evidence(final_bundle, dry_run=dry_run)
            status_label = "dry_run" if dry_run else "submitted"
            sub_id = None if dry_run else str(resp.get("data", resp).get("id", ""))
            memory.record_evidence(
                claim,
                status=status_label,
                idempotency_key=final_bundle.idempotency_key,
                submission_id=sub_id,
            )
            console.print(f"[green]{status_label.upper()}[/green] -> {resp}")
            break


@app.command()
def calibrate(
    claims: Path = typer.Option(Path("data/test_claims.json"), help="JSON file of sample markets/briefs"),
) -> None:
    """Run offline pipeline calibration on sample claims without touching the Delphi API."""
    settings = load_settings()
    memory = ParliamentMemory(settings.sqlite_db_path)
    synthesist = SynthesistMinister(settings, memory)
    analyst = AnalystMinister(settings)
    critic = CriticMinister(settings, memory)

    if not claims.exists():
        sample = [
            {
                "market_address": "0xcalibration1",
                "question": "Will Eurozone HICP YoY exceed 2.5% in Nov 2026?",
                "yes_probability": 0.45,
                "source_url": "https://ec.europa.eu/eurostat/news",
                "title": "Eurostat Flash Estimate",
                "published_at": "2026-12-01",
                "raw_excerpt": "Eurostat flash estimate puts Euro area annual inflation at 2.6% in November 2026.",
            }
        ]
        claims.parent.mkdir(parents=True, exist_ok=True)
        claims.write_text(json.dumps(sample, indent=2), encoding="utf-8")
        console.print(f"[cyan]Created sample calibration file:[/cyan] {claims}")

    items = json.loads(claims.read_text(encoding="utf-8"))
    for item in items:
        market = MarketInfo(
            market_address=item["market_address"],
            question=item["question"],
            yes_probability=float(item.get("yes_probability", 0.5)),
        )
        brief = ScoutBrief(
            market_address=item["market_address"],
            source_url=item["source_url"],
            title=item.get("title", "Sample Source"),
            published_at=item.get("published_at"),
            raw_excerpt=item["raw_excerpt"],
        )
        bundle = synthesist.package_brief(market, brief)
        claim = analyst.verify_packet(market, brief, bundle)
        if claim:
            final_bundle = synthesist.finalize_bundle(bundle, market, claim)
            verdict = critic.evaluate(market, claim, final_bundle)
            console.print(
                f"[bold]{market.question}[/bold] -> approved={verdict.approved}, "
                f"delta_p={verdict.estimated_delta_p:.2f}, reason={verdict.reason}"
            )


@app.command("distill-receipts")
def distill_receipts() -> None:
    """Fetch Delphi submission receipts and distill judge learnings into SKILL.md."""
    settings = load_settings()
    memory = ParliamentMemory(settings.sqlite_db_path)
    client = DelphiClient(settings)
    strategist = StrategistMinister(settings, memory)

    receipts = client.list_submissions()
    added = strategist.distill_receipts(receipts)
    console.print(f"[green]Distilled {added} new judge rules into skills/delphi-judge-rules/SKILL.md[/green]")


@app.command("export-feedback")
def export_feedback(
    out: Path = typer.Option(Path("artifacts/arena_feedback_report.md"), help="Output markdown path"),
) -> None:
    """Export Arena Friction & Reliability Report for the $250 Feedback Bounties."""
    settings = load_settings()
    memory = ParliamentMemory(settings.sqlite_db_path)
    strategist = StrategistMinister(settings, memory)
    path = strategist.export_feedback_report(out)
    console.print(f"[green]Exported feedback report:[/green] {path}")


@app.command()
def lessons() -> None:
    """Display post-hoc engineering and distillation lessons from LESSONS.md."""
    from rich.markdown import Markdown

    lessons_path = Path("LESSONS.md")
    if not lessons_path.exists():
        console.print("[yellow]LESSONS.md not found in current directory.[/yellow]")
        raise typer.Exit(code=1)
    console.print(Markdown(lessons_path.read_text(encoding="utf-8")))
