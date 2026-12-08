---
name: abyss-pro
description: Comprehensive operational workflows, MCP tool specifications, and multi-agent execution guides for Abyss Pro v2.1.0. Use when running autonomous deep web research, multi-agent newsroom investigations, institutional ESG sustainability briefings, Jev DOM context compression, and physical document exports (.docx, .md, .json).
---

# 👑 Abyss Pro (v2.1) — Autonomous Deep Research & Living Artifact Studio Skill

**Publisher:** KRMAAZHA (`KRMAAZHA@GMAIL.COM`)  
**Package:** `abyss-pro` (v2.1.0)  
**Distribution:** Commercial Pro Tier ($49 Lifetime / $149 Agency) via [Agensi.io](https://agensi.io/agents/abyss-pro)  
**Server Entrypoint:** `abyss/abyss_pro_v2_bundle/server.py`  

---

## 📖 When to Use This Skill

Activate this skill whenever the task involves:
1. **Autonomous Deep Research**: Multi-query recursive search, concurrent source scraping, and cited markdown synthesis.
2. **Institutional ESG & Cleantech Intelligence**: Boardroom-ready ESG briefings with Levelized Cost of Electricity (LCOE) benchmarks, CapEx models, and federal/regional subsidy maps (IRA, Fit-for-55).
3. **Multi-Agent Newsroom Workflows**: Coordinated journalism pipelines featuring Chief Editor, Lead Researcher, Fact-Checker, Copy Editor, and Executive Publisher.
4. **Live Reasoning Telemetry**: Monitoring autonomous agent thinking pills, decomposition stages, and claim verification status.
5. **Living Document Exports**: Generating physical Microsoft Word (`.docx`) with parsed headings and lists, Markdown (`.md`), and JSON audit trails.
6. **Jev DOM Filtering & Context Budgeting**: Sanitizing messy HTML/web scrapes, removing boilerplate noise (`<script>`, `<style>`, `<nav>`, `<footer>`), and budgeting tokens before LLM ingestion.

---

## 🛠️ MCP Tool Specifications

Abyss Pro exposes 6 commercial tools with strict Pydantic v2 validation:

| Tool | Primary Purpose | Key Parameters | Output |
| :--- | :--- | :--- | :--- |
| **`deep_research`** | Recursive multi-agent autonomous deep research | `task`, `report_type`, `tone`, `max_search_results` | Exhaustive cited Markdown report |
| **`esg_intelligence`** | Institutional ESG sustainability & CapEx briefing | `sector`, `year` (default: 2026) | Boardroom ESG briefing dossier |
| **`stream_reasoning_trace`** | Real-time agent thinking pills and step status | `task_id` (or `'latest'`) | JSON payload with active trace steps |
| **`export_document`** | Physical generation of Word, Markdown, and JSON | `format` (`'docx'`, `'md'`, `'json'`, `'all'`), `output_dir`, `content`, `task_id` | Map of verified physical filesystem paths |
| **`multi_agent_editorial`** | LangGraph-aligned newsroom team investigation | `topic` | Investigative special report with audit score |
| **`context_compression`** | Jev Algorithm DOM sanitization and condensation | `raw_text`, `target_tokens` (default: 4000) | Cleaned high-signal text + noise reduction % |

---

## 🚀 Execution Workflows

### Workflow 1: End-to-End Deep Research & Word (.docx) Export

When a user asks for a comprehensive research deliverable:

```python
import sys
sys.path.insert(0, "/Users/imac/Documents/NewMcp/abyss/abyss_pro_v2_bundle")
import server
import asyncio

async def conduct_and_export():
    # 1. Run deep research
    report = await server.deep_research(
        task="Next-generation sodium-ion battery commercialization in 2026",
        report_type="detailed_report",
        tone="Analytical",
        max_search_results=8
    )
    
    # 2. Check live reasoning telemetry
    traces = await server.stream_reasoning_trace(task_id="latest")
    task_id = traces["task_id"]
    print(f"Research completed in {traces['step_count']} steps.")
    
    # 3. Export to Word, Markdown, and JSON audit log
    export_result = await server.export_document(
        format="all",
        output_dir="./outputs",
        content=report,
        task_id=task_id
    )
    print("Exported files:", export_result["files"])

asyncio.run(conduct_and_export())
```

---

### Workflow 2: Institutional ESG Sustainability Briefing

To generate an investor-grade ESG briefing:

```python
# Generate briefing for clean hydrogen vs battery storage
briefing = await server.esg_intelligence(
    sector="clean hydrogen vs long-duration battery storage",
    year=2026
)

# Stream audit trace
audit_trace = await server.stream_reasoning_trace(task_id="latest")

# Physically export formatted Word document for boardroom presentation
export = await server.export_document(
    format="docx",
    output_dir="./exports/esg_reports",
    content=briefing,
    task_id=audit_trace["task_id"]
)
```

---

### Workflow 3: Multi-Agent Newsroom Investigation

For high-profile investigations requiring fact-checking and editorial thesis framing:

```python
# Execute newsroom pipeline
dossier = await server.multi_agent_editorial(
    topic="AI Data Center Power Demands: Nuclear SMR vs Geothermal Microgrids"
)

# Inspect fact-checking and editorial steps
trace = await server.stream_reasoning_trace(task_id="latest")
for step in trace["active_traces"]:
    print(f"[{step['agent']}] {step['action']} -> {step['status']}")
```

---

### Workflow 4: Web Scraping DOM Sanitization (Jev Algorithm)

Before passing raw web extracts to an LLM:

```python
raw_html = "<nav>...</nav><main><p>High value content...</p></main><footer>...</footer>"

# Sanitize DOM and budget tokens
clean_content = await server.context_compression(
    raw_text=raw_html,
    target_tokens=2500
)
# Automatically eliminates up to 73% noise (scripts, styles, ads, navigation)
```

---

## ⚙️ Environment Configuration

Set the following in `.env` or pass to the MCP client:

```ini
# Agensi Commercial License Key (or leave unset for Evaluation Mode)
ABYSS_LICENSE_KEY="ABYSS-PRO-XXXX-XXXX"

# LLM & Search API Keys
OPENAI_API_KEY="sk-..."
TAVILY_API_KEY="tvly-..."

# Server Settings
ABYSS_TRANSPORT="stdio"
ABYSS_OUTPUT_DIR="./outputs"
```

### License Tiers
- **Commercial Pro ($49)**: Full unwatermarked recursive research, Word (`.docx`) exports, unlimited queries, and full newsroom investigations.
- **Evaluation Mode (Free)**: Standard research queries (up to 5), Markdown (`.md`) and JSON exports, and watermarked newsroom previews.
