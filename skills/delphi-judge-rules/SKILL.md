---
name: delphi-judge-rules
description: Live distilled rules governing what moves the Delphi forecaster and passes the judge. Auto-updated by ReceiptDistiller.
---

# Delphi Judge Rules (Distilled)

## Last Updated: 2026-12-07T00:00:00Z
## Markets Covered: 0
## Submissions Analyzed: 0

### Rule: Source Format
- Screenshot + extracted text + note body → Primary format for X/Reddit/JS/paywalled sources
- Primary PDF/CSV attachment + note body → Preferred for macro/regulatory releases
- URL-only → Avoid (judge basic HTTP fetch fails on dynamic/social/paywalled sites)

### Rule: Hard Constraints
- Max 3 submissions per market, max 3 files per submission (never edit/retract)
- One-sided market stance (YES and NO on same market cancel out)
- Always pass deterministic `Idempotency-Key` on `POST /v1/submissions`

### Distilled Learnings (Auto-Appended)
<!-- DISTILLED_RULES_START -->
- *(Run `parliament distill-receipts` after your first judged submissions to populate live judge rationales here.)*
<!-- DISTILLED_RULES_END -->
