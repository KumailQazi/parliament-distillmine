---
name: gig-scout
description: Cross-platform freelance job intelligence, duplicate posting discovery, direct employer uncovering, and scam risk audits for Upwork projects across 12+ platforms.
---

# 🛰️ GigScout — Cross-Platform Freelance Job Intelligence Skill

**Publisher:** KRMAAZHA (`KRMAAZHA@GMAIL.COM`)  
**Package:** `gig-scout` (v1.0.0)  
**Distribution:** Commercial Pro Tier via [Agensi.io](https://agensi.io/agents/gig-scout)  
**Server Entrypoint:** `gig_scout/server.py`  

---

## 📖 When to Use This Skill

Activate this skill whenever the user or task involves:
1. **Upwork Cross-Platform Search**: Checking if an Upwork job has been cross-posted on Freelancer.com, OnlineJobs.ph, PeoplePerHour, Guru, or LinkedIn.
2. **Finding Direct Employers**: Locating the direct company career page (Ashby, Lever, Greenhouse, Rippling, Y Combinator) to bypass Upwork's 10% fee and connect costs.
3. **Scam & Red Flag Auditing**: Evaluating whether a job has red flags: unverified payment, zero client spend, off-platform communication (Telegram/WhatsApp), or predatory rates ($3/hr for senior roles).
4. **Rate Arbitrage Analysis**: Comparing compensation rates between US freelance boards, Philippine remote staffing (OnlineJobs.ph), and direct tech hiring.
5. **Cross-Platform Reporting**: Compiling batch search findings into styled HTML tables or Markdown audit reports.

---

## 🛠️ MCP Tool Specifications

GigScout exposes 5 specialized tools:

| Tool | Purpose | Key Parameters | Output |
| :--- | :--- | :--- | :--- |
| **`fingerprint_project`** | Extracts canonical title, keywords, and platform queries | `title`, `description`, `budget_or_rate`, `client_location`, `skills` | Structured search query dictionary |
| **`search_cross_platform`** | Queries external job boards and aggregators | `title`, `distinctive_terms`, `platforms`, `max_results_per_platform` | Discovered external URLs and snippets |
| **`classify_match`** | Compares Upwork job with external posting | `original_title`, `candidate_title`, `candidate_platform`, `candidate_url` | Match status (`Found`, `Partial Match`, `Not Found`), confidence, score |
| **`audit_job_scam`** | Audits scam indicators and rate exploitation | `title`, `description`, `budget_or_rate`, `payment_verified`, `client_spent` | Risk level (`Low`, `Medium`, `High`, `Critical`), score, red flags |
| **`compile_intelligence_report`** | Generates HTML or Markdown dashboard | `projects`, `format` (`'html'` or `'markdown'`), `output_path` | Generated report path and summary counts |

---

## 🚀 Step-by-Step Investigative Runbook

### Step 1: Extract Project Fingerprints
```python
import sys
sys.path.insert(0, "/Users/imac/Documents/NewMcp/gig_scout")
import server
import asyncio

async def audit_job():
    # 1. Fingerprint
    fp = await server.fingerprint_project(
        title="Build Looker Dashboards from Airtable",
        description="Looking for an engineer to connect Airtable data into Looker Studio dashboards for manufacturing KPI tracking.",
        budget_or_rate="$2.5K fixed",
        client_location="United States"
    )
    print("Search queries generated for 10 platforms:", list(fp["search_queries"].keys()))

asyncio.run(audit_job())
```

### Step 2: Audit for Scam & Financial Risk
```python
    risk = await server.audit_job_scam(
        title="Senior AI Prompt Engineer",
        description="Contact via Telegram @recruiter_bot to purchase testing equipment.",
        budget_or_rate="$3/hr",
        payment_verified=False,
        client_spent="$0"
    )
    if risk["risk_level"] in ("High", "Critical"):
        print("ALERT: Job flagged as scam risk!", risk["red_flags"])
```

### Step 3: Classify Cross-Platform Matches
```python
    match = await server.classify_match(
        original_title="Build Looker Dashboards from Airtable",
        candidate_title="Data Dashboard in Looker Studio (MacDash)",
        candidate_platform="Freelancer.com",
        candidate_url="https://www.freelancer.com/projects/data-visualization/looker",
        original_budget="$2500",
        candidate_budget="$2000"
    )
    print(f"Classification: {match['classification']} (Confidence: {match['confidence']})")
```

### Step 4: Compile Batch Dashboard
```python
    report = await server.compile_intelligence_report(
        projects=[...],
        format="html",
        output_path="./outputs/CrossPlatform_Report.html"
    )
    print(f"Report compiled: {report['output_path']}")
```

---

## 🎯 Match Classification Matrix

- **`Found` (High Confidence)**: Identical or near-identical title, matching budget/rate range, same client company or location, identical role deliverables.
- **`Partial Match` (Medium Confidence)**: Similar technical stack or duplicate template reposted by a different client or agency intermediary.
- **`Not Found` (Low Confidence)**: No external matches found; likely exclusive to Upwork or overly generic.

