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
| **Live Submit** | `0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0` | `466b8d77-12b6-486c-b779-4f5f551c7a90` | `v26.14.0` was released on `2026-11-30` (`YES`) | `nodejs.org/dist/index.json` + `source_extract.txt` | `approved=True`, `delta_p=0.50` | **`judged` / `accepted`** (`$0.00` below_minimum) |
| **Live Submit** | `0x9a6645fbd87058b37eeef4aa7b87bab54f6a3879` | `7d4a4683-07ac-484f-8ccc-e49046cb8b0a` | NWS Central Park Dec 10 forecast `44°F` (`YES`, >=38°F) | `api.weather.gov` + `source_extract.txt` | `approved=True`, `delta_p=0.50` | **`judged` / `accepted`** (`$0.00` below_minimum) |
| **Live Submit** | `0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94` | `0b9b12f1-a522-43de-8581-2d2e6f2911e7` | PM Lecornu invoked Art. 49.3 on 2027 PLFSS (Dec 8, 2026, `YES`) | `assemblee-nationale.fr` | `approved=True`, `delta_p=0.50` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0x36f7937d5210adb8e04ebc01c2cb029be57d8f69` | `442b4f70-bb61-47c4-a87f-182a7923c49e` | Sindarov leads Gukesh 7–5 after Game 12 (`YES`, needs 0.5 for 7.5) | `theguardian.com` | `approved=True`, `delta_p=0.25` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0xa0dc997ab509a48819f3920c4d35f010e8bd17c8` | `4c64d44e-b75d-43b6-a21a-31f9af7ac82a` | Calgary 2027 property tax hike trimmed to `14.93%` (`NO`, <=10%) | `globalnews.ca` | `approved=True`, `delta_p=0.45` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0x30e56b064ccaf3447d626366d9e8c37153d9ae50` | `2d643c25-4a1f-4982-bd5d-f8c7f0c4743f` | Withdean pool capital cost £9.004M, not viable (`NO`) | `imjustbrighton.co.uk` | `approved=True`, `delta_p=0.15` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0xb0313f249bda379c8871c27184b86d9401aaa172` | `8dae4ef5-8f55-48d8-99ac-50871f95e8cd` | PL 2.331/2022 on Senate Dec 9 Order of the Day (`YES`) | `senado.leg.br` | `approved=True`, `delta_p=0.25` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0x2b7c2f3fc81678be6b7bae7ac24cf5f99b6e0326` | `722f443f-1e7c-45c2-83dd-3e55d4371cea` | Coalition agreed on PNOG amendments Dec 2026 (`YES`) | `pflegematch24.de` | `approved=True`, `delta_p=0.15` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5` | `2de7b532-f05c-4149-81e5-57b655e2db01` | Live Wikipedia siteinfo statistics: `articles=7274990` (`NO`) | Wikipedia Siteinfo API + `evidence_capture.png` | `approved=True`, `delta_p=0.45` | `judged` / `duplicate` (refunded) |
| **Live Submit** | `0x92de723b5305ec3256dab11b1bd0a8dff993c07c` | `da259f75-b051-4b06-82a5-f7c382b8ae62` | Drupal 12.0.0 scheduled for week of Dec 7, 2026 (`YES`) | `drupal.org` | `approved=True`, `delta_p=0.25` | `queued` |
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

- **Current Qualification Status:** `judgedPairs: 10` across **10 distinct markets** (`2` `accepted` verdicts: `466b8d77` Node.js + `7d4a4683` NWS Central Park; `7` `duplicate` verdicts; `1` `queued` Drupal submission `da259f75`). Both **≥ 10 judged submissions** and **≥ 3 markets** floors are satisfied.
