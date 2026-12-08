---
name: abyss-mcp
description: Autonomous deep research agent and Model Context Protocol (MCP) server created by KRMAAZHA. Use when conducting comprehensive multi-source online research, web intelligence gathering, competitive market analysis, or institutional ESG sustainability reporting. For advanced multi-agent newsroom workflows and Word (.docx) exports, see the abyss-pro skill.
---

# Abyss (abyss-mcp) — Autonomous Deep Research Agent & MCP Server

**Author:** KRMAAZHA  
**Email:** KRMAAZHA@GMAIL.COM  
**Community Package:** `abyss-mcp` (v1.0.0 / v0.16.0)  
**Commercial Pro Package:** `abyss-pro` (v2.1.0 — see `@skill:abyss-pro`)  
**MCP Marketplace:** [mcpmarket.com/server/abyss-mcp](https://mcpmarket.com)  
**Commercial Agensi Portal:** [agensi.io/agents/abyss-pro](https://agensi.io/agents/abyss-pro)  
**Repository:** [github.com/KRMAAZHA/abyss-mcp](https://github.com/KRMAAZHA/abyss-mcp)

---

## 🌟 Editions & Capabilities

| Capability | Abyss Free (`abyss-mcp`) | Abyss Pro v2.1 (`abyss-pro`) |
| :--- | :---: | :---: |
| **License** | Community Evaluation / MIT | Commercial Pro EULA ($49) |
| **Deep Research** | Standard web search & scraping | Multi-pass recursive query breakdown |
| **ESG Intelligence** | Markdown prompt wrapper | Boardroom ESG briefing with CapEx & subsidy maps |
| **Live Reasoning Traces** | Text summary | Auditable event bus with real-time step streaming |
| **Document Exports** | Markdown text | Physical Word (`.docx`), Markdown, JSON audit |
| **Context Compression** | None | Jev Algorithm DOM boilerplate noise cleaner |
| **Newsroom Pipeline** | Single researcher | Full newsroom team (Chief Editor, Fact-Checker) |

---

## Available MCP Tools

When connected as an MCP server, Abyss exposes the following tools to any MCP-compatible AI client (Claude Desktop, Cursor, Antigravity, Windsurf, VS Code):

### 1. `deep_research`
- **Description:** Runs an autonomous multi-step deep research process on a given topic, scraping relevant web content, extracting context, and compiling a structured, cited markdown report.
- **Parameters:**
  - `task` *(string, required)*: The research question or topic to investigate.
  - `report_type` *(string)*: `'research_report'` (summary), `'detailed_report'` (in-depth), `'resource_report'`, or `'deep'`.
  - `report_source` *(string)*: `'web'`, `'local'`, or `'hybrid'`.
  - `tone` *(string)*: `'Objective'`, `'Formal'`, `'Analytical'`, `'Persuasive'`.
  - `max_search_results` *(integer)*: Number of search results scraped per sub-query (default: 5).

### 2. `generate_esg_report`
- **Description:** Generates an institutional-grade ESG Sustainability & Market Intelligence Report complete with comparative analysis matrices, regional policy maps, top-15 company landscapes, consumer sentiment analysis, and inline data charts.
- **Parameters:**
  - `topic` *(string, required)*: Sector or sustainability theme (e.g., "gas power vs renewable microgrids and tiny house movement 2026").
  - `year` *(integer)*: Projection baseline year (default: 2026).

### 3. `quick_search`
- **Description:** Rapid web search across verified search indices returning titles, URLs, and snippets without running an entire multi-agent cycle.
- **Parameters:**
  - `query` *(string, required)*: The search query string.
  - `max_results` *(integer)*: Max results to return (default: 5).

### 4. `scrape_url`
- **Description:** Fetches and extracts clean, readable markdown content from any target web URL.
- **Parameters:**
  - `url` *(string, required)*: Target URL to scrape.

### 5. `list_saved_reports`
- **Description:** Lists all previously generated research reports (Markdown, Word .docx, and JSON traces).

### 6. `read_report`
- **Description:** Reads and returns the complete text of a saved report by filename.
- **Parameters:**
  - `filename` *(string, required)*: Filename in the `outputs/` directory.

---

## MCP Resources & Prompts

### Resources
- `abyss://system/info`: Metadata regarding Abyss MCP Server, version, and author KRMAAZHA (`KRMAAZHA@GMAIL.COM`).
- `abyss://reports/latest`: Dynamic stream of the most recently generated intelligence report.

### Prompts
- `esg_investor_briefing`: Prompt template configured for institutional ESG and sustainable infrastructure investor presentations.
- `competitive_market_analysis`: Prompt template for deep industry market share and competitor benchmarking.

---

## Client Configuration

### Claude Desktop (`claude_desktop_config.json`)
```json
{
  "mcpServers": {
    "abyss-mcp": {
      "command": "python",
      "args": ["-m", "abyss_mcp.server"],
      "env": {
        "OPENAI_API_KEY": "your-openai-key",
        "TAVILY_API_KEY": "your-tavily-key"
      }
    }
  }
}
```

### Cursor (`.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "abyss-mcp": {
      "command": "python",
      "args": ["-m", "abyss_mcp.server"]
    }
  }
}
```

### Antigravity / Agent IDE (`.mcp.json`)
```json
{
  "mcpServers": {
    "abyss-mcp": {
      "command": "python",
      "args": ["-m", "abyss_mcp.server"]
    }
  }
}
```

---

## Python SDK Usage

```python
from abyss_mcp import Abyss
import asyncio

async def main():
    agent = Abyss(
        query="Global energy transition trends in 2026",
        report_type="research_report"
    )
    await agent.conduct_research()
    report = await agent.write_report()
    print(report)

asyncio.run(main())
```
