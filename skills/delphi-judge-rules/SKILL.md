---
name: delphi-judge-rules
description: Live distilled rules governing what moves the Delphi forecaster and passes the judge. Auto-updated by ReceiptDistiller.
---

# Delphi Judge Rules (Distilled)

## Last Updated: 2026-12-08T19:19:29Z
## Markets Covered: 10
## Submissions Analyzed: 12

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
- [2026-12-08] `c59b9efc-c42b-4728-b220-ea70a7cf6ff4` (NO_REWARD, $0.00): unsupported_data
- [2026-12-08] `2de7b532-f05c-4149-81e5-57b655e2db01` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `7d4a4683-07ac-484f-8ccc-e49046cb8b0a` (NO_REWARD, $0.00): This information was reviewed against the market question.
- [2026-12-08] `466b8d77-12b6-486c-b779-4f5f551c7a90` (NO_REWARD, $0.00): This information was reviewed against the market question.
- [2026-12-08] `722f443f-1e7c-45c2-83dd-3e55d4371cea` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `8dae4ef5-8f55-48d8-99ac-50871f95e8cd` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `2d643c25-4a1f-4982-bd5d-f8c7f0c4743f` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `4c64d44e-b75d-43b6-a21a-31f9af7ac82a` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `442b4f70-bb61-47c4-a87f-182a7923c49e` (NO_REWARD, $0.00): We already have this information.
- [2026-12-08] `0b9b12f1-a522-43de-8581-2d2e6f2911e7` (NO_REWARD, $0.00): We already have this information.
<!-- DISTILLED_RULES_END -->
