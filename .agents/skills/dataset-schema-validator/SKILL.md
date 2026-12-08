---
name: dataset-schema-validator
description: Automated validation, deduplication, schema enforcement, and data cleaning for institutional LMS and market intelligence datasets.
---

# Dataset Schema & Quality Validator

This skill provides deterministic verification and validation routines for structured datasets (`.csv`, `.json`) produced by data extraction workflows.

---

## 1. Required Schema Specification

Every row in an institutional verification dataset must satisfy:

```json
{
  "institution_name": "string (required, min 3 chars)",
  "country": "string (required, ISO 3166-1 alpha-2 or standard English name)",
  "world_bank_income_group": "string (High income | Upper middle income | Lower middle income | Low income)",
  "lms_primary": "string (Canvas | Brightspace | Moodle | Blackboard | Other)",
  "lms_portal_url": "string (valid URL with https://)",
  "copilot_status": "string (Confirmed | Pilot | In Discussion | None Detected)",
  "copilot_tier": "string (Enterprise M365 Copilot | Canvas Native Copilot | None)",
  "evidence_source_url": "string (valid URL)",
  "evidence_tier": "string (Tier 1 | Tier 2 | Tier 3)",
  "concordance_score": "integer (0 to 15)",
  "verification_verdict": "string (VERIFIED | FALSE_POSITIVE | PARTIAL)",
  "verified_at": "string (ISO 8601 date string)"
}
```

---

## 2. Validation Checklist

Before delivering or committing any dataset:

1. **No Null or Empty Critical Keys**: `institution_name`, `country`, `lms_primary`, and `verification_verdict` must never be empty.
2. **URL Formatting**: All URLs must include valid protocols (`https://`) and valid institutional domains.
3. **Deduplication**: No duplicate entries for the same institution name or same LMS domain.
4. **Numeric Bounds**: `concordance_score` must fall between 0 and 15 inclusive.
5. **JSON & CSV Parity**: The CSV export and JSON export must have identical row counts and matching column names.

---

## 3. Python Verification Script

To execute rapid automated validation on the workspace dataset:

```bash
python scripts/validate_dataset.py --input nebula1_verification_dataset.json
```
