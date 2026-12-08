# Engineering & Distillation Lessons (`LESSONS.md`)

Key architectural, model, and Delphi API lessons learned while building and validating **Parliament DistillMine**.

---

## 1. `Synthesist` Must Run *Before* `Analyst` and `Critic`
- **Problem:** In our initial design (`Scout → Analyst → Critic → Synthesist`), the Critic evaluated raw URLs and snippets without seeing the packaged note body, screenshot status, or translation alignment.
- **Fix:** Reordered the pipeline to `Strategist → Scout → Synthesist → Preflight → Analyst → Critic`. Adding a cheap deterministic `PreflightGate` before the Analyst also avoids wasting LLM tokens on saturated or duplicate markets.

## 2. Thinking Models Silently Break JSON Mode (`content: None`)
- **Problem:** Testing `nvidia/nemotron-3.5-lightning-30b-a3b` and `nvidia/nemotron-3.5-bolt-e4b` on NVIDIA NIM with `response_format={"type": "json_object"}` and small `max_tokens` returned `content: None` because the model spent its token budget in `reasoning_content`.
- **Fix:** [llm_helper.py](src/parliament/llm_helper.py) auto-detects `integrate.api.nvidia.com` and injects `extra_body={"chat_template_kwargs": {"enable_thinking": False}}` with `max_tokens=1024`.

## 3. Delphi's 3-Item Total Cap Means `1 Note + 1 Link + 1 File`
- **Problem:** We initially assumed "up to 3 files" meant 3 attachments on top of the note and links. The official Delphi spec clarifies: *"Each submission holds up to 3 items in total: the note, each link and each file count as 1."*
- **Fix:** `Synthesist` strictly selects **1 attachment** (preferring the Playwright PNG screenshot) alongside `1 note + 1 link = 3 items`, while keeping `manifest.json` and `source_extract.txt` locally for auditability.

## 4. Target Date Alignment Matters on Time-Series Markets
- **Observation:** During our live dry-run on the Elexon Insights market (*"Dec 9, 2026 settlement period 36"*), `Scout` fetched the latest outturn summary (`2026-12-06T17:15:00Z`, `41117 MW`). Because `dry_run=True` is the default, we caught the date mismatch before burning a permanent market slot.
- **Takeaway:** Never auto-submit without verifying that the evidence timestamp/settlement period matches the market's resolution window.

## 5. `stdlib` Over Optional Date Parsers
- **Observation:** In the archived `delphi-parliament` codebase, `test_freshness_decays_with_age` failed silently because `_check_freshness()` imported `dateutil.parser` inside a `try/except` block, returning `0.5` for every timestamp when `python-dateutil` wasn't installed.
- **Fix:** Replaced with Python's built-in `datetime.fromisoformat()` in [critic.py](src/parliament/ministers/critic.py).
