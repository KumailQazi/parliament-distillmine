---
name: he-lms-detection
description: High-precision methodology for detecting Higher Education Learning Management Systems (Canvas, Brightspace, Moodle, Blackboard) and Enterprise AI Copilot installations while eliminating false positive scraper traps.
---

# Higher Education LMS & AI Copilot Detection Protocol

This skill provides an exhaustive, production-grade protocol for identifying, verifying, and categorizing LMS and Enterprise AI Copilot installations across universities worldwide.

---

## 1. The 4 Scraper Traps (Disambiguation Rules)

Standard keyword search for "Canvas" or "Copilot" produces a high false-positive rate (up to 40% in initial scrapes). Every data candidate must pass these disambiguation filters:

### Trap 1: HTML5 Canvas & Web Graphics
- **Symptom**: Web pages, JavaScript libraries, or course descriptions discussing `<canvas>` HTML elements or graphic rendering.
- **Filter**: Discard any match where the context references DOM nodes, 2D/3D context, WebGL, or front-end graphics libraries.

### Trap 2: Business Model Canvas & Frameworks
- **Symptom**: Syllabi, course modules, or business school assignments referencing the "Business Model Canvas", "Value Proposition Canvas", or "Lean Canvas" (Alexander Osterwalder framework).
- **Filter**: Discard hits where "canvas" is preceded or followed by "business model", "value proposition", "lean", "strategy", or "framework".

### Trap 3: Fine Art & Painting
- **Symptom**: Art and design course catalogs referring to physical oil/acrylic painting on canvas.
- **Filter**: Discard hits where canvas is associated with studio art, painting supplies, textile materials, or gallery exhibitions.

### Trap 4: Third-Party Breach News & Cross-Institutional Mentions
- **Symptom**: Institutional news articles discussing LMS outages, vendor acquisitions, or breaches at *other* universities (e.g. Radboud University's security bulletin stating *"Radboud University not affected by the Canvas hack"*).
- **Filter**: The institution must be the *licensee*, not the reporter. Cross-reference the domain to confirm direct deployment.

---

## 2. Institutional Endpoint Probing (Tier 1 Evidence)

Before declaring an institution has an active LMS, check for live dedicated portals and SSO endpoints:

### Canvas by Instructure
- Hosted Subdomain: `https://<institution-slug>.instructure.com`
- Vanity Domain: `https://canvas.<institution-domain>` (e.g., `canvas.ox.ac.uk`, `canvas.bham.ac.uk`, `canvas.sydney.edu.au`)
- SSO / Login Path: `https://<institution-domain>/login/canvas` or `https://canvas.<institution-domain>/login/saml`

### Brightspace by D2L
- Hosted Subdomain: `https://<institution-slug>.brightspace.com`
- Vanity Domain: `https://brightspace.<institution-domain>` or `https://learn.<institution-domain>`

### Moodle
- Common Endpoints: `https://moodle.<institution-domain>`, `https://vle.<institution-domain>`

### Blackboard Learn / Ultra
- Common Endpoints: `https://<institution-slug>.blackboard.com`, `https://bb.<institution-domain>`

---

## 3. Evidence Tiering & Grading

| Tier | Category | Required Evidence | Confidence |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Live Infrastructure** | Active login portal, SAML SSO redirection, or dedicated vanity domain with valid SSL | 98–100% |
| **Tier 2** | **Institutional Procurement** | Official Board of Trustees minutes, tender award notice, or university press release announcing contract | 90–95% |
| **Tier 3** | **Vendor Directory** | Instructure / Microsoft official case study or EDUCAUSE Core Data Service entry | 80–89% |
| **Unverified** | **News / Mention** | Uncorroborated third-party blog post or general article without domain proof | < 50% (Do not include) |

---

## 4. Enterprise Copilot Disambiguation

Enterprise AI deployments require distinguishing between consumer/free accounts and formal university-wide licensing:
- **Enterprise M365 Copilot**: Requires tenant-level Azure AD/Entra ID license for faculty/staff (A3/A5 license add-on). Verify via university IT knowledgebase articles (e.g., *"How to access Microsoft 365 Copilot with your university credentials"*).
- **Canvas Copilot**: In-LMS AI assistant provided natively by Instructure. Verify via course syllabus references, LMS release notes, or Canvas pilot announcements.
