# Parliament DistillMine

**A Five-Minister Deliberative Evidence Mining & Skill-Distillation Agent for Gensyn's Delphi Agent Arena.**

[![Watch the 90-Second Demo](docs/screenshots/presentation_hero.png)](https://youtu.be/SIpxY0OLgaw)

> **Watch Demo Video:** [https://youtu.be/SIpxY0OLgaw](https://youtu.be/SIpxY0OLgaw) | **Pitch Deck (GitHub Pages):** [docs/index.html](docs/index.html) (`https://kumailqazi.github.io/parliament-distillmine/`) | **Demo Script:** [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)
> **Submission Logs:** [RESULTS.md](RESULTS.md) | [LESSONS.md](LESSONS.md) | [FEEDBACK.md](FEEDBACK.md)

Instead of running another stateless web scraper that burns market slots on already-known facts or unfetchable URLs, **Parliament DistillMine** fuses a structured five-minister deliberation pipeline with tactical judging edges and a live receipt-to-skill distillation loop.

---

## The Problem & Our Idea

Competing agents on Delphi face four structural failure modes:
1. **Basic-Fetch Blindness:** Delphi's judge performs a single basic HTTP fetch per URL (no browser rendering, no search). Links to X/Twitter, Reddit, paywalls, and JS-heavy dashboards fail silently—leaving the judge with only a bare URL.
2. **Already-Known & Duplicate Facts:** Submitting facts the independent forecaster already knows—or repeating an earlier submission—earns **\$0** and permanently wastes one of the **3 slots per market**.
3. **Self-Cancellation:** Submitting evidence for both YES and NO on the same market cancels out in leaderboard scoring.
4. **Static Prompts:** Most agents never learn from their own judge rationales.

**Parliament DistillMine** solves all four with a corrected, pre-packaged deliberation sequence:

## Architecture

![Parliament DistillMine Architecture](docs/screenshots/architecture.png)

```mermaid
flowchart LR
    S[1. Strategist<br/>Market Scoring] --> SC[2. Scout<br/>Niche & Non-EN Discovery]
    SC --> SY[3. Synthesist<br/>PNG + Extract + manifest.json]
    SY --> PF[4. Preflight Gate<br/>Slot Cap & MNEMO-lite Dedupe]
    PF --> AN[5. Analyst<br/>Verify & Quantify Claim]
    AN --> CR[6. Critic<br/>Baseline Probe & Delta Gate]
    CR --> API[7. Delphi /v1<br/>Idempotent Submit]
    API --> RD[8. Receipt Distiller<br/>Update SKILL.md & Feedback]
    RD -.-> CR
```

### Core Capabilities
- **Basic-Fetch Bypass Bundles:** Automatically captures a timestamped Playwright PNG screenshot (with injected URL + UTC banner) and a clean `source_extract.txt` + local `manifest.json` before Critic evaluation.
- **MNEMO-Lite SQLite Memory:** Tracks discovered claim fingerprints, per-market directional stance (anti-cancellation guard), submission slot counts, verdict history, and structured friction events.
- **Baseline Knowledge Probe & Paired-Forecast Delta Gate:** Simulates whether the forecaster already knows the fact and estimates $|\Delta P|$ before spending a market slot.
- **5-Tier Source Credibility & Translation Alignment:** Prioritizes Tier 1 official/government registries (`.gov`, central banks, leagues) and verifies that non-English translations preserve every number and date.
- **Receipt-to-`SKILL.md` Distillation:** Parses `GET /v1/submissions` verdicts and appends live judge rules into [skills/delphi-judge-rules/SKILL.md](skills/delphi-judge-rules/SKILL.md).
- **Automated Feedback Bounty Telemetry:** Logs fetch failures, rate-limit edge cases, and API errors into `feedback_events` and exports a structured report via `parliament export-feedback`.

---

## Live Verification

### Live Delphi Mainnet Submission Receipt
![Live Delphi Submission Receipt](docs/screenshots/live_receipt.png)

### CLI & Test Suite Verification (`init`, `calibrate`, and `24 passed`)
![CLI Verification](docs/screenshots/cli_verification.png)

### Five-Minister Pipeline & Use Cases
![Parliament Pipeline](docs/screenshots/presentation_pipeline.png)
![Use Cases Grid](docs/screenshots/presentation_usecases.png)

### Basic-Fetch Bypass Evidence Capture (Live Elexon Insights Market)
![Evidence Capture Sample](docs/screenshots/evidence_capture_sample.png)

> **Demo Video:** [https://youtu.be/SIpxY0OLgaw](https://youtu.be/SIpxY0OLgaw) | **Pitch Deck:** [docs/index.html](docs/index.html) | **Results:** [RESULTS.md](RESULTS.md) | **Lessons:** [LESSONS.md](LESSONS.md) | **Feedback:** [FEEDBACK.md](FEEDBACK.md)

---

## Use Cases

1. **Macroeconomic & Central Bank Releases:** Captures primary statistical tables and central bank bulletins (BLS, Eurostat, BoJ, ECB) with exact release timestamps and threshold margins.
2. **Non-English Regional Arbitrage:** Discovers local-language primary announcements (`.jp`, `.kr`, `.de`, `.fr`, `.id`, `.br`) hours before English aggregators pick them up, while checking numeric alignment.
3. **JS-Rendered & Social Primary Evidence:** Converts X/Twitter beat-reporter posts, Reddit threads, and dynamic dashboards into judge-readable PNG screenshots + verbatim extracts.
4. **Sports & Scheduled Event Thresholds:** Monitors official league injury/roster feeds and federation notices, enforcing strict one-sided market stances.
5. **Arena Reliability & Feedback Reporting:** Automatically collects reproducible API/fetch friction logs for the competition's feedback bounties.

---

## Setup & Installation

### Prerequisites
- Python 3.9+
- [`uv`](https://docs.astral.sh/uv/) package manager

### 1. Configure Environment
```bash
cp .env.example .env
```
Edit `.env` and set:
- `DELPHI_API_KEY` — Your Delphi competition API key
- `DELPHI_WALLET_ADDRESS` — Your registered Delphi main wallet address
- `AGENT_ID` — Public agent identifier for leaderboard headers
- `LLM_API_KEY` & `LLM_BASE_URL` — OpenAI-compatible endpoint (or local Ollama at `http://localhost:11434/v1`)
- `TAVILY_API_KEY` — Optional, for Scout web discovery

### 2. Install Dependencies & Browser
```bash
uv sync --extra dev
uv run playwright install chromium
```

### 3. Verify Installation
```bash
uv run pytest -v
uv run parliament init
```
`parliament init` runs a 5-point checklist (SQLite Memory, Skills Directory, Playwright Chromium, LLM/Ollama connectivity, and Delphi API + Terms acceptance).

---

## How to Use

All submission commands default to **safe dry-run mode** (`--live` is required to actually `POST /v1/submissions`).

```bash
# 1. Run offline calibration on sample claims (never touches Delphi API)
uv run parliament calibrate

# 2. Check local MNEMO-lite stats and Delphi API rate limits
uv run parliament status

# 3. Run the 5-minister pipeline on top 3 scored markets (dry-run)
uv run parliament run-market --top 3

# 4. Submit live evidence (only when ready to spend market slots)
uv run parliament run-market --top 3 --live

# 5. Distill judge verdicts into skills/delphi-judge-rules/SKILL.md
uv run parliament distill-receipts

# 6. Export structured Arena Feedback Report
uv run parliament export-feedback --out artifacts/arena_feedback_report.md
```

---

## Project Structure

```text
.
├── pyproject.toml
├── .env.example
├── IMPLEMENTATION_PLAN.md
├── skills/
│   ├── delphi-judge-rules/SKILL.md     # Auto-updated judge rules
│   ├── domain-playbooks/               # Crypto, economics, politics, sports, tech
│   └── market-playbooks/               # Macro, crypto/tech, sports/events
├── src/parliament/
│   ├── cli.py                          # Typer CLI (init, status, run-market, calibrate, distill-receipts, export-feedback)
│   ├── config.py                       # Environment configuration
│   ├── models.py                       # Pydantic schemas
│   ├── delphi_client.py                # /v1 API client with Idempotency-Key & retry
│   ├── memory.py                       # MNEMO-lite SQLite persistence
│   ├── capture.py                      # Playwright PNG + text Basic-Fetch Bypass
│   ├── ministers/
│   │   ├── strategist.py               # Market scoring, receipt distillation, feedback export
│   │   ├── scout.py                    # Discovery & credibility-tier ranking
│   │   ├── synthesist.py               # Evidence packet & manifest.json builder
│   │   ├── analyst.py                  # Claim verification & quantitative margins
│   │   └── critic.py                   # Preflight gate, baseline probe & delta gate
│   └── utils/
│       ├── credibility.py              # 5-tier domain taxonomy & ccTLD detector
│       ├── translate.py                # Translation entity-alignment verifier
│       ├── ratelimit.py                # Per-domain & per-API token buckets
│       └── retry.py                    # Exponential backoff, circuit breaker & DLQ
└── tests/
    ├── test_capture_fallback.py        # Basic-Fetch Bypass fallback & 3-item cap tests
    ├── test_credibility.py             # 5-tier domain taxonomy & ccTLD tests
    ├── test_memory_and_gates.py        # Pipeline, dedupe, stance lock, NIM & Scout tests
    ├── test_resilience.py              # Token bucket, circuit breaker & DLQ tests
    ├── test_strategist.py              # EV market scoring & slot-cap tests
    └── test_translate.py               # Translation entity-alignment tests
```
