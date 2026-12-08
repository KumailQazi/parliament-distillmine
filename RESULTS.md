# Submission & Calibration Results Log

This log records verified runs from `parliament init`, `parliament calibrate`, and `parliament run-market` (backed by `data/parliament_memory.db`).

---

## 1. Live Account & Environment Verification (`parliament init` + `status`)

| Check | Status | Observed Output |
| :--- | :--- | :--- |
| **Delphi Mainnet Auth** | `PASS` | `tier=standard`, `submitsPerHour=5`, `submissionsPerMarket=3`, `strikes.inWindow=0` |
| **Delphi Evidence Terms** | `PASS` | `v2026-11-18` accepted via `POST /v1/terms/acceptance` |
| **LLM Verification Engine** | `PASS` | `nvidia/nemotron-3.5-bolt-e4b` (NVIDIA NIM, `enable_thinking: False` JSON mode) |
| **Headless Capture** | `PASS` | Playwright Chromium (`evidence_capture.png` with URL + UTC timestamp banner) |
| **Unit Test Suite** | `PASS` | `uv run --no-sync pytest -v` → **6 passed, 0 warnings** |

---

## 2. Pipeline Runs & Evidence Log

| Mode | Market ID | Claim | Source | Critic Decision | Outcome / Reward |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Calibration (`calibrate`)** | `0xcalibration1` | Eurostat flash estimate puts Euro area annual inflation at 2.6% in November 2026 (threshold >2.5%). | `https://ec.europa.eu/eurostat/news` | `approved=True`, `delta_p=0.15` | Offline calibration PASS |
| **Live Market Dry-Run (`run-market --top 3`)** | `0xa843db14258eab8ed1bdd069e91e853eec1525ed` | Demand was 41117 MW at 2026-12-06T17:15:00Z (`YES` on GB INDO 39,700 MW+ market) | `https://data.elexon.co.uk/bmrs/api/v1/demand/outturn/summary` + `evidence_capture.png` | `approved=True`, `total_items=3`, `idempotency_key=4d08fc3d62aed378528bcd30b88bd2ff` | `dry_run` (0 slots spent; caught Dec 6 vs Dec 9 target date before `--live`) |

---

## 3. Qualification Tracker (Target: ≥ 10 Judged Submissions Across ≥ 3 Markets)

- **Current Live Submissions:** `0` (ready to execute `uv run --no-sync parliament run-market --top 5 --live` and update this table via `parliament distill-receipts`).
