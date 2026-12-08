---
name: multi-llm-evidence-sprint
description: Comprehensive workflow for executing Multi-LLM Evidence Sprints, cross-checking empirical claims across frontier models, and generating 15-point concordance verification matrices.
---

# Multi-LLM Evidence Sprint Workflow

This skill formalizes the Multi-LLM Evidence Sprint methodology developed for evaluating digital strategy claims and academic market intelligence (pioneered in collaboration with OEB Global Council themes).

---

## 1. Core Principles

1. **Independent Evaluation**: Never feed one model's verdict as ground truth to another. Query each model or heuristic independently with identical source artifacts.
2. **Deterministic Evidence Anchoring**: Claims must cite verifiable primary URLs (institutional portals, official procurement gazettes).
3. **Transparent Concordance**: All disagreements between models must be surfaced in an auditable concordance matrix.

---

## 2. The 15-Point Concordance Scoring Rubric

Each extracted institutional record is evaluated across five dimensions:

| Dimension | Max Points | Criteria |
| :--- | :---: | :--- |
| **1. Domain Authenticity** | 3 | Institutional URL belongs to official registrar (.ac.uk, .edu, .edu.au, .ac.in, etc.) |
| **2. Live Portal Validation** | 4 | Dedicated LMS endpoint responds with active login, SAML SSO, or institutional branding |
| **3. Trap Disambiguation** | 3 | Explicitly passed HTML5, Business Model, Fine Art, and Incident Report filters |
| **4. Procurement Recency** | 3 | Evidence dated within last 36 months, or verified ongoing active academic year catalog |
| **5. Model Consensus** | 2 | Agreement across frontier models (Claude, Grok, Gemini, GPT-4) |
| **Total** | **15** | **13-15: Confirmed \| 9-12: Ambiguous/Partial \| <9: Disproved** |

---

## 3. Sprint Execution Steps

### Step 1: Ingestion & Record Normalization
- Ingest raw candidates from web scraping or crawler exports.
- Normalize institution names against World Bank country codes and international HE directories.

### Step 2: Automated Trap Filtering
- Run regex and semantic filters against source snippets to detect false-positive keywords.

### Step 3: Endpoint Probing & SSL Check
- Validate HTTP response code (200/302) on institutional LMS vanity subdomains.

### Step 4: Multi-Model Independent Review
- Run prompt evaluations across candidate records:
  - *Claude*: Strict structural and provenance audit.
  - *Grok*: Real-time web index corroboration and news cross-checking.
  - *Gemini*: Deep document semantic grounding.

### Step 5: Matrix Synthesis & Concordance Reporting
- Generate the final verification matrix with row verdicts (`VERIFIED`, `FALSE_POSITIVE`, `PARTIAL`).
- Compile into client deliverables:
  - Markdown Summary (`nebula1_verified_report.md`)
  - Structured Datasets (`dataset.json`, `dataset.csv`)
  - Executive Briefing (`report.docx`, `report.pdf`)
