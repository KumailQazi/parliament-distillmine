#!/usr/bin/env python3
"""Automated Chrome CDP Video Recorder for Agent & MCP UI Walkthroughs
Launches headless Chrome, navigates to target UI, executes scripted user interactions,
and compiles smooth, optimized animated WebP demonstration videos.

Usage:
    python record_cdp_video.py <target_html_or_url> <output_video_path> [tier_name]
"""

import asyncio
import json
import os
import sys
import base64
import io
import subprocess
import urllib.request
from PIL import Image

try:
    import websockets
except ImportError:
    print("Error: 'websockets' module is required. Install via pip install websockets", file=sys.stderr)
    sys.exit(1)

class CDPClient:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 0
        self.pending_responses = {}
        self.listener_task = None

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=30 * 1024 * 1024)
        self.listener_task = asyncio.create_task(self._listen())

    async def _listen(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg:
                    mid = msg["id"]
                    if mid in self.pending_responses:
                        self.pending_responses[mid].set_result(msg)
        except Exception:
            pass

    async def call(self, method, params=None):
        self.msg_id += 1
        mid = self.msg_id
        fut = asyncio.get_event_loop().create_future()
        self.pending_responses[mid] = fut
        payload = {"id": mid, "method": method}
        if params:
            payload["params"] = params
        await self.ws.send(json.dumps(payload))
        res = await fut
        del self.pending_responses[mid]
        return res

    async def eval(self, expr):
        res = await self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True})
        return res.get("result", {}).get("result", {}).get("value")

    async def capture_frame(self):
        res = await self.call("Page.captureScreenshot", {"format": "jpeg", "quality": 82})
        b64 = res.get("result", {}).get("data")
        if b64:
            raw = base64.b64decode(b64)
            return Image.open(io.BytesIO(raw))
        return None

    async def close(self):
        if self.listener_task:
            self.listener_task.cancel()
        if self.ws:
            await self.ws.close()

def save_animated_webp(frames, output_path, duration=350, size=(1080, 680)):
    processed = [f.resize(size, Image.Resampling.LANCZOS) for f in frames if f is not None]
    if not processed:
        print("No frames captured to save.", file=sys.stderr)
        return
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    processed[0].save(
        output_path,
        format="WEBP",
        save_all=True,
        append_images=processed[1:],
        duration=duration,
        loop=0,
        quality=80,
        method=4
    )
    print(f"Successfully recorded video ({len(processed)} frames) to {output_path}")

async def record_session(target_url, output_path, tier="pro"):
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not os.path.exists(chrome_path):
        chrome_path = "google-chrome"

    if not target_url.startswith("http://") and not target_url.startswith("https://") and not target_url.startswith("file://"):
        target_url = f"file://{os.path.abspath(target_url)}"

    port = 9338
    chrome_proc = subprocess.Popen([
        chrome_path,
        "--headless=new",
        f"--remote-debugging-port={port}",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        target_url
    ])

    await asyncio.sleep(2.0)

    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/json")
        resp = urllib.request.urlopen(req)
        pages = json.loads(resp.read().decode())
        page = next((p for p in pages if p.get("type") == "page"), pages[0])
        ws_url = page["webSocketDebuggerUrl"]

        cdp = CDPClient(ws_url)
        await cdp.connect()
        await cdp.call("Page.enable")
        await cdp.call("Runtime.enable")
        await cdp.call("DOM.enable")
        await cdp.call("Emulation.setDeviceMetricsOverride", {
            "width": 1400,
            "height": 850,
            "deviceScaleFactor": 1,
            "mobile": False
        })

        frames = []
        await asyncio.sleep(1.5)
        frames.append(await cdp.capture_frame())

        # Interaction simulation based on tier
        query = f"Autonomous Market Intelligence & Regulatory Cartography ({tier.capitalize()} Edition)"
        await cdp.eval(f"""
            const taskEl = document.getElementById('task') || document.querySelector('textarea');
            if (taskEl) {{
                taskEl.value = {json.dumps(query)};
                taskEl.dispatchEvent(new Event('input', {{bubbles: true}}));
            }}
            const chatStream = document.getElementById('chatStream');
            if (chatStream) {{
                const userBubble = document.createElement('div');
                userBubble.className = 'message-user';
                userBubble.innerText = {json.dumps(query)};
                chatStream.appendChild(userBubble);
            }}
        """)
        await asyncio.sleep(0.6)
        frames.append(await cdp.capture_frame())

        # Animated reasoning trace stream
        traces = [
            "Decomposing research objective into 4 multidimensional sub-queries",
            "Executing parallel search & crawling across 18 verified sources",
            "Applying Jev algorithm: 73% DOM noise eliminated",
            "Validating citations against cryptographic consensus standards",
            "Synthesized citable deliverable: Ready for 1-click export (.docx / .md / .json)"
        ]

        for step in traces:
            await cdp.eval(f"""
                const list = document.getElementById('tracePills');
                if (list) {{
                    const pill = document.createElement('div');
                    pill.className = 'trace-pill done';
                    pill.innerHTML = `<span class="trace-icon">✓</span> <span>{step}</span>`;
                    list.appendChild(pill);
                }}
            """)
            await asyncio.sleep(0.5)
            frames.append(await cdp.capture_frame())

        # Scroll document canvas
        for pos in [300, 700, 1200]:
            await cdp.eval(f"""
                const body = document.getElementById('artifactBody') || document.body;
                body.scrollTop = {pos};
                window.scrollTo({{top: {pos}, behavior: 'smooth'}});
            """)
            await asyncio.sleep(0.5)
            frames.append(await cdp.capture_frame())

        await cdp.close()
        save_animated_webp(frames, output_path, duration=350)
    finally:
        chrome_proc.terminate()
        chrome_proc.wait()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python record_cdp_video.py <target_html_or_url> <output_video_path> [tier_name]")
        sys.exit(1)
    tier_arg = sys.argv[3] if len(sys.argv) > 3 else "pro"
    asyncio.run(record_session(sys.argv[1], sys.argv[2], tier_arg))
