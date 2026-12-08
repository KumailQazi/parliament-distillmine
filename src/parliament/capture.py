"""Basic-Fetch Bypass packager: captures timestamped PNG screenshots and extracted text files."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlparse

from parliament.memory import ParliamentMemory
from parliament.models import FeedbackEvent

BROWSER_REQUIRED_DOMAINS = (
    "x.com",
    "twitter.com",
    "reddit.com",
    "www.reddit.com",
    "t.me",
    "linkedin.com",
    "substack.com",
)


def needs_browser_capture(url: str) -> bool:
    domain = urlparse(url).netloc.lower()
    return any(d in domain for d in BROWSER_REQUIRED_DOMAINS)


def capture_evidence_artifacts(
    url: str,
    excerpt_text: str,
    artifacts_dir: Path,
    market_address: str,
    memory: Optional[ParliamentMemory] = None,
) -> List[Path]:
    """Produce up to 2 local files (PNG screenshot + Markdown/TXT extract) for judge readability."""
    slug = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
    out_dir = artifacts_dir / market_address[:16] / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    attachments: List[Path] = []

    # 1. Always write a clean, dated primary-text extract (.txt)
    txt_path = out_dir / "source_extract.txt"
    timestamp = datetime.now(timezone.utc).isoformat()
    txt_path.write_text(
        f"SOURCE_URL: {url}\nCAPTURED_AT_UTC: {timestamp}\n\n{excerpt_text.strip()}\n",
        encoding="utf-8",
    )
    attachments.append(txt_path)

    # 2. Attempt Playwright PNG screenshot (showing URL + timestamp banner)
    png_path = out_dir / "evidence_capture.png"
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(1500)
            # Inject a clean non-intrusive URL + UTC timestamp banner at top of viewport
            page.evaluate(
                """([u, ts]) => {
                    const bar = document.createElement('div');
                    bar.textContent = `EVIDENCE CAPTURE | ${ts} | ${u}`;
                    bar.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:999999;background:#111;color:#0f0;font:12px monospace;padding:6px 10px;';
                    document.body.prepend(bar);
                }""",
                [url, timestamp],
            )
            page.screenshot(path=str(png_path), full_page=False)
            browser.close()
        attachments.append(png_path)
    except Exception as exc:
        if memory is not None:
            memory.log_feedback(
                FeedbackEvent(
                    event_type="judge_fetch_fail",
                    market_id=market_address,
                    source_url=url,
                    error_message=str(exc),
                    suggested_fix="Run `uv run playwright install chromium` or provide headless-accessible mirror.",
                    severity="major",
                )
            )

    return attachments[:3]
