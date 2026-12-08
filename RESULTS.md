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
| **Unit Test Suite** | `PASS` | `uv run --no-sync pytest -v` → **24 passed across 6 modules, 0 warnings** |

---

## 2. Pipeline Runs & Evidence Log

| Mode | Market ID | Submission ID | Claim | Source | Critic Decision | Outcome / Reward |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Live Submit** | `0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5` | `2de7b532-f05c-4149-81e5-57b655e2db01` | Live Wikipedia siteinfo statistics: `articles=7274990` (`NO`, target `>=7,275,500`) | Wikipedia Siteinfo API + `evidence_capture.png` | `approved=True`, `delta_p=0.45` | `queued` |
| **Live Submit** | `0x22776b52a93a908defa2ef7f106e6aca839372a9` | `5978d4cf-00a6-4481-9c0f-377238379b5e` | `v1.38.0-rc.0` was published on `2026-12-04T16:19:04Z` (`YES`) | GitHub Kubernetes Releases API + `evidence_capture.png` | `approved=True`, `delta_p=0.05` | `queued` |
| **Live Submit** | `0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0` | `3c9796ea-b476-4e80-9388-b53e7b1be13e` | `v26.14.0` was released on `2026-11-30` (`YES`) | `nodejs.org/dist/index.json` + `evidence_capture.png` | `approved=True`, `delta_p=0.45` | `queued` |
| **Live Submit** | `0x753cfef1272067f5acf9c49945e01f8a6a9a3dcf` | `c59b9efc-c42b-4728-b220-ea70a7cf6ff4` | NOAA SWPC Kp index reached `2.67` on `2026-12-07T18:00:00Z` (`NO`) | NOAA SWPC Planetary K-Index API + `evidence_capture.png` | `approved=True`, `delta_p=0.15` | `queued` |
| **Calibration (`calibrate`)** | `0xcalibration1` | `N/A (offline)` | Eurostat flash estimate puts Euro area annual inflation at 2.6% in November 2026 (threshold >2.5%). | `https://ec.europa.eu/eurostat/news` | `approved=True`, `delta_p=0.15` | Offline calibration PASS |
| **Live Market Dry-Run (`run-market --top 3`)** | `0xa843db14258eab8ed1bdd069e91e853eec1525ed` | `N/A (dry-run)` | Demand was 41117 MW at 2026-12-06T17:15:00Z (`YES` on GB INDO 39,700 MW+ market) | `https://data.elexon.co.uk/bmrs/api/v1/demand/outturn/summary` + `evidence_capture.png` | `approved=True`, `total_items=3`, `idempotency_key=4d08fc3d62aed378528bcd30b88bd2ff` | `dry_run` (0 slots spent) |

---

## 3. Live Feedback Bounty Submissions (`POST https://feedback.delphi.fyi/v1/feedback`)

| Area | Feedback ID | Created At (UTC) | Title |
| :--- | :--- | :--- | :--- |
| `docs` | `d5204808-556b-47dd-8ccf-7e7295c3a6bd` | `2026-12-08T18:23:13.000Z` | Align Evidence API base URLs, `markets.json`, and `terms/acceptance` in docs |
| `docs` | `5727e06b-817f-4106-a03c-052b1dcf85bf` | `2026-12-08T18:23:14.000Z` | Clarify 3 items total cap vs up to 3 files wording on DoraHacks |
| `keys` | `7b342afc-3e76-4cef-b8b4-f6977deaf995` | `2026-12-08T18:23:14.000Z` | Return issued `walletAddress` in `GET /v1/limits` for programmatic wallet check |

---

## 4. Qualification Tracker (Target: ≥ 10 Judged Submissions Across ≥ 3 Markets)

- **Current Live Submissions:** `4` across **4 distinct markets** (`queued`). Next hourly window (`submitsPerHour=5`), run additional vetted markets and `uv run --no-sync parliament distill-receipts` to reach ≥ 10 judged submissions.
