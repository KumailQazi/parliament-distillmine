---
name: mcp-commercializer
description: Autonomous end-to-end packager, brand designer, video demonstrator, and multi-tier release bundler for MCP servers and AI agents. Use when commercializing, packaging, branding, tiering (Basic $10, Pro $49, Enterprise $149), generating frontend studios, recording live WebP demo videos via Chrome CDP, and building marketplace release ZIP archives in 1 go for Agensi.io, MCP Market, or Claude Desktop/Cursor.
---

# 🚀 MCP Commercializer — 1-Go Marketplace Packaging Runbook

The **MCP Commercializer** executes an end-to-end commercial release pipeline for any Model Context Protocol (MCP) server or AI agent repository in **1 single autonomous run**. It produces production-ready, tiered commercial distribution packages (Basic $10, Pro $49, Enterprise $149) complete with brand assets, interactive frontends, live video recordings, PyPI-compliant package code, and Agensi.io marketplace manifests.

---

## ⚡ The 6-Step Autonomous Pipeline

Whenever asked to package, brand, tier, or prepare an MCP server/agent for marketplace release, execute these 6 phases sequentially without pausing for trivial confirmations:

```
[Phase 1: Tier Architecture]
       │
       ▼
[Phase 2: Brand Identity Engine (512x512 Logo, Favicons, Concepts)]
       │
       ▼
[Phase 3: Multi-Tier Frontend Generation (Classic, Dual-Pane Studio, Newsroom)]
       │
       ▼
[Phase 4: Automated Headless Chrome CDP Video Recording (.webp)]
       │
       ▼
[Phase 5: PyPI & Agensi Marketplace Packaging (manifest.json, setup.py, pyproject.toml)]
       │
       ▼
[Phase 6: Multi-ZIP Bundling, CRC32 Integrity Checks & Delivery]
```

---

## Phase 1: Tier Architecture & Tool Partitioning

Partition the server's tools and capabilities into 3 distinct commercial tiers:

| Tier | Edition | Target Price | Target Audience | Key Features & MCP Tools Included |
| :--- | :--- | :---: | :--- | :--- |
| **Basic** | Starter Edition v1.0 | **$10.00** | Individual devs, quants | Foundational tools (`quick_search`, `summarize`, `snapshot`), Classic Single Cockpit UI, Commercial Starter License (Non-Open Source). |
| **Pro** | Professional Studio v2.0 | **$49.00** (Lifetime) | Power analysts, consultants | 6 advanced tools (`deep_research`, `esg_intelligence`, `context_compression`, `export_document`, `stream_reasoning_trace`), Dual Split-Screen Living Artifact Studio, Word (.docx) export, Commercial Individual License. |
| **Enterprise**| Institutional & Agency v3.0 | **$149.00** (Team) | Funds, consultancies, agencies | 7+ enterprise tools (`multi_agent_editorial` newsroom graph, `audit_compliance_trace` with cryptographic SHA-256 hashes, LCOE/CapEx models, air-gapped on-prem Ollama/vLLM support, multi-seat telemetry), Commercial Agency License. |

---

## Phase 2: Brand Identity & Icon Generation

1. **Brand Concept Evolution**:
   - Concept 1: Organic / Depth (Oceanic Vortex, geometric ribbons plunging into infinite knowledge).
   - Concept 2: Character / Wonder (Innocent child explorer with wide curious starry eyes inside an oceanic crystal diving helmet, clean wordmark, zero distracting taglines).
   - Concept 3: Cybernetic / Radar (Bioluminescent sonar pulse rings echoing omnidirectional scanning).

2. **Automated Asset Processing**:
   Run the bundled asset processor to generate high-res logos and favicons:
   ```bash
   python scripts/process_brand_assets.py <source_image.png> <output_dir>/assets
   ```
   Ensures:
   - `logo.png`: 512x512 PNG master logo.
   - `favicon.png`: 64x64 PNG web favicon.
   - `favicon.ico`: Multi-resolution icon embedding 16x16, 32x32, 48x48, and 64x64 sizes.
   - Handles RGBA to RGB conversion properly to avoid PIL `OSError: cannot write mode RGBA as JPEG`.

3. **Interactive Showcase**:
   Provide `frontend/logos.html` displaying all 3 concepts with browser tab previews and scale matrices.

---

## Phase 3: Multi-Tier Modern Frontend Generation

Generate dedicated standalone HTML interfaces for each tier:
- **Basic (`frontend/index.html`)**: Classic single cockpit, streamlined form, clean 2026 copyright.
- **Pro (`frontend/v2.html`)**: Dual split-screen Living Artifact Studio with conversational Co-Pilot, real-time reasoning trace pills, and 1-click Word/Markdown export.
- **Enterprise (`frontend/enterprise.html`)**: Institutional Multi-Agent Newsroom Studio featuring multi-seat telemetry, SEC-ready audit trace hash badges, and team consensus monitors.
- **Self-Sufficiency Requirement**: Use relative asset paths (`../assets/logo.png`, `../assets/favicon.png`) and CDN FontAwesome (`https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css`) so pages render anywhere without running local dev servers.

---

## Phase 4: Automated Headless Chrome CDP Video Recording

Never rely on placeholder videos or manual screen recordings. Automate video capture using the bundled script:

```bash
python scripts/record_cdp_video.py <frontend_html_path> <output_video_path.webp> [tier]
```

### CDP Automation Steps:
1. Launches Headless Chrome with `--headless=new --remote-debugging-port=9336`.
2. Connects via Chrome DevTools Protocol (CDP) WebSocket.
3. Sets viewport to 1400x850 (1080x680 video frame render).
4. Injects realistic user query typing.
5. Injects animated multi-agent reasoning trace stream pills.
6. Updates live artifact canvas and highlights export buttons.
7. Scrolls document canvas and captures high-framerate JPEG buffers.
8. Compiles captured frames into an optimized animated `.webp` video (< 600 KB).

---

## Phase 5: Production Packaging & PyPI Compliance

Every tier bundle MUST be structured as a valid, installable Python package AND an npm package:

### 1. Directory Tree per Tier:
```
<tier_bundle_folder>/
├── manifest.json              # Agensi.io MCP Server Manifest
├── server.py                  # FastMCP server with tier-specific tools
├── <tier_package>/            # Standard Python package directory
│   ├── __init__.py            # Module exports (__version__, mcp, tools)
│   ├── __main__.py            # CLI entrypoint for `python -m <package>`
│   └── server.py              # Core FastMCP server implementation
├── SKILL.md                   # Model Context Protocol agent skill definition
├── README.md                  # Comprehensive marketing & quickstart guide
├── LICENSE                    # Tier-specific commercial license (Basic Starter EULA, Pro EULA, Enterprise EULA)
├── package.json               # npm metadata
├── setup.py                   # Python pip packaging with find_packages() & console_scripts
├── pyproject.toml             # Modern build definition with [project.scripts]
├── assets/                    # logo.png, favicon.png, favicon.ico, concepts
├── videos/                    # <tier_demo>.webp live recording
└── frontend/                  # Standalone HTML application(s)
```

### 2. PyPI Setuptools Configuration Rules:
- `setup.py` MUST contain:
  ```python
  from setuptools import find_packages, setup
  setup(
      name="<tier_name>",
      version="<version>",
      packages=find_packages(),
      py_modules=["server"],
      entry_points={"console_scripts": ["<command>=<package>.server:main"]},
      ...
  )
  ```
- `pyproject.toml` MUST contain:
  ```toml
  [project.scripts]
  <command> = "<package>.server:main"
  ```
- Always validate before release:
  ```bash
  python3 setup.py check
  ```

---

## Phase 6: Multi-ZIP Bundling, Integrity Checks & Delivery

1. **Zip Each Tier Independently**:
   ```bash
   zip -r <name>_basic_v1_bundle.zip <name>_basic_v1_bundle
   zip -r <name>_pro_v2_bundle.zip <name>_pro_v2_bundle
   zip -r <name>_enterprise_v3_bundle.zip <name>_enterprise_v3_bundle
   ```

2. **Verify Archive Integrity**:
   Run `unzip -t` on all created `.zip` files to confirm zero compression errors.

3. **Mirroring & User Presentation**:
   - Copy archives to `analysis/` and conversation artifacts directory.
   - Present direct clickable file links with file sizes, pricing tiers, and itemized tool catalogs.
