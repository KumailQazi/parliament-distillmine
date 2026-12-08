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
| **Unit Test Suite** | `PASS` | `uv run --no-sync pytest -v` → **21 passed across 5 modules, 0 warnings** |

---

## 2. Pipeline Runs & Evidence Log

| Mode | Market ID | Submission ID | Claim | Source | Critic Decision | Outcome / Reward |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Live Submit (`POST /v1/submissions`)** | `0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5` | `2de7b532-f05c-4149-81e5-57b655e2db01` | Live Wikipedia siteinfo statistics: `articles=7274990` (`NO`, target `>=7,275,500`) | Wikipedia Siteinfo API + `evidence_capture.png` (33,645 bytes) | `approved=True`, `delta_p=0.45` | `queued` (pending judge verdict; `$0.00` so far) |
| **Calibration (`calibrate`)** | `0xcalibration1` | `N/A (offline)` | Eurostat flash estimate puts Euro area annual inflation at 2.6% in November 2026 (threshold >2.5%). | `https://ec.europa.eu/eurostat/news` | `approved=True`, `delta_p=0.15` | Offline calibration PASS |
| **Live Market Dry-Run (`run-market --top 3`)** | `0xa843db14258eab8ed1bdd069e91e853eec1525ed` | `N/A (dry-run)` | Demand was 41117 MW at 2026-12-06T17:15:00Z (`YES` on GB INDO 39,700 MW+ market) | `https://data.elexon.co.uk/bmrs/api/v1/demand/outturn/summary` + `evidence_capture.png` | `approved=True`, `total_items=3`, `idempotency_key=4d08fc3d62aed378528bcd30b88bd2ff` | `dry_run` (0 slots spent; caught Dec 6 vs Dec 9 target date before `--live`) |

---

## 3. Qualification Tracker (Target: ≥ 10 Judged Submissions Across ≥ 3 Markets)

- **Current Live Submissions:** `1` (`2de7b532-f05c-4149-81e5-57b655e2db01`, status `queued`). Run `uv run --no-sync parliament distill-receipts` after judging completes to pull verdict & reward updates.
