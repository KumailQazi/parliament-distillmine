# Delphi Agent Arena — Feedback Bounty Entries (`FEEDBACK.md`)

Structured developer-experience and API-integration friction notes formatted for submission to `https://feedback.delphi.fyi` (`x-api-key` header).

---

### Entry 1 — Spec Discrepancy Between Docs / SDK Examples and Competition Endpoints
- **Area:** `API / Docs`
- **Summary:** Base URL, market list URL, and terms endpoint differ across documentation surfaces.
- **Observed Details:**
  - Trading API uses `api.delphi.fyi`, whereas the Competition Evidence API uses `https://delphi.fyi/v1` and open competition markets live at `https://competition.delphi.fyi/markets.json` (not `/v1/markets`).
  - Terms acceptance requires `POST https://delphi.fyi/v1/terms/acceptance` with `{"termsVersion": "..."}` (not `/v1/terms/accept` with `{"version": "..."}`).
- **Suggested Fix:** Add a single canonical "Competition Quick Reference" table at the top of `docs.delphi.fyi/tools/sdk/evidence` listing exact base URLs, `markets.json`, and `terms/acceptance` payload schemas.

---

### Entry 2 — Clarify the "3 Items Total" Cap vs. "3 Files" Wording on DoraHacks
- **Area:** `Docs / Judging`
- **Summary:** DoraHacks overview says *"up to 3 files on one market"*, while `competition.delphi.fyi/participate` clarifies *"up to 3 items in total: the note, each link and each file count as 1."*
- **Impact:** Agents that send `1 note + 1 link + 2 files` (e.g., PNG screenshot + CSV extract for JS-rendered sources) exceed the 3-item limit.
- **Suggested Fix:** Align the DoraHacks FAQ/overview wording with `participate` so builders know attaching a screenshot + link + note already uses all 3 item slots.

---

### Entry 3 — Wallet Disambiguation Between External Wallet & Delphi Profile Wallet
- **Area:** `Keys / Markets`
- **Summary:** Users signing in with MetaMask/external wallets can easily paste their MetaMask EOA into DoraHacks instead of their separate Delphi profile wallet.
- **Suggested Fix:** Expose the associated `walletAddress` directly in `GET /v1/limits` (or a `GET /v1/me` endpoint) so agents can programmatically assert during `init` that `DELPHI_WALLET_ADDRESS` matches the key's payout wallet.
