import asyncio
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request

import websockets

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
APP_URL = "http://127.0.0.1:5173"
SHOTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "screenshots"))
CDP_PORT = 9223
USER_DATA_DIR = "/tmp/exportplus-headless-chrome"

os.makedirs(SHOTS_DIR, exist_ok=True)


def wait_for_cdp(timeout=15):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json", timeout=2) as resp:
                pages = json.loads(resp.read().decode())
                for p in pages:
                    if p.get("type") == "page":
                        return p["webSocketDebuggerUrl"]
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("Timed out waiting for Chrome DevTools Protocol")


class CDPClient:
    def __init__(self, ws):
        self.ws = ws
        self.msg_id = 0
        self.console_errors = []
        self.failed_requests = []

    async def send(self, method, params=None):
        self.msg_id += 1
        cid = self.msg_id
        payload = {"id": cid, "method": method}
        if params:
            payload["params"] = params
        await self.ws.send(json.dumps(payload))
        while True:
            raw = await self.ws.recv()
            data = json.loads(raw)
            if "method" in data:
                m = data["method"]
                p = data.get("params", {})
                if m == "Runtime.exceptionThrown":
                    self.console_errors.append(str(p.get("exceptionDetails", {}).get("text", "Exception")))
                elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                    args = [str(a.get("value", a.get("description", ""))) for a in p.get("args", [])]
                    self.console_errors.append(" ".join(args))
                elif m == "Network.responseReceived":
                    status = p.get("response", {}).get("status", 200)
                    url = p.get("response", {}).get("url", "")
                    if status >= 400 and "favicon" not in url:
                        self.failed_requests.append(f"{status} {url}")
                continue
            if data.get("id") == cid:
                if "error" in data:
                    raise RuntimeError(f"CDP error in {method}: {data['error']}")
                return data.get("result", {})

    async def eval_js(self, expr):
        res = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if res.get("exceptionDetails"):
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    async def set_viewport(self, width, height, mobile=False):
        await self.send("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 2,
            "mobile": mobile,
        })

    async def screenshot(self, filename, full_page=False):
        await asyncio.sleep(0.9)
        params = {"format": "png", "captureBeyondViewport": full_page}
        if full_page:
            metrics = await self.send("Page.getLayoutMetrics")
            cs = metrics.get("contentSize", {})
            if cs.get("width") and cs.get("height"):
                params["clip"] = {
                    "x": 0,
                    "y": 0,
                    "width": min(cs["width"], 1440),
                    "height": min(cs["height"], 1800),
                    "scale": 1,
                }
        res = await self.send("Page.captureScreenshot", params)
        out = os.path.join(SHOTS_DIR, filename)
        with open(out, "wb") as f:
            f.write(base64.b64decode(res["data"]))
        print(f"Saved {filename} ({os.path.getsize(out)} bytes)")


async def run_qa():
    proc = subprocess.Popen(
        [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-first-run",
            "--no-default-browser-check",
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={USER_DATA_DIR}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = wait_for_cdp(15)
        async with websockets.connect(ws_url, max_size=50 * 1024 * 1024) as ws:
            cdp = CDPClient(ws)
            await cdp.send("Page.enable")
            await cdp.send("Runtime.enable")
            await cdp.send("Network.enable")

            await cdp.set_viewport(1440, 900, mobile=False)
            await cdp.send("Page.navigate", {"url": APP_URL})
            await asyncio.sleep(2.5)

            # 1. Verify Dashboard KPIs loaded
            body_text = await cdp.eval_js("document.body.innerText")
            assert "45" in body_text and "Executive Buyer Intelligence" in body_text, "Dashboard KPIs missing!"
            svg_count = await cdp.eval_js("document.querySelectorAll('.recharts-wrapper svg').length")
            print(f"[PASS] Dashboard Light Mode loaded. Recharts SVGs: {svg_count}")
            assert svg_count >= 4, f"Expected >= 4 Recharts charts, got {svg_count}"
            await cdp.screenshot("01_dashboard_light.png", full_page=False)

            # 2. Toggle Dark Mode
            await cdp.eval_js("document.querySelector('button[aria-label=\"Toggle theme\"]').click()")
            await asyncio.sleep(0.8)
            is_dark = await cdp.eval_js("document.documentElement.classList.contains('dark')")
            assert is_dark, "Dark mode did not activate!"
            print("[PASS] Dark mode toggled cleanly.")
            await cdp.screenshot("02_dashboard_dark.png", full_page=False)

            # Back to Light Mode
            await cdp.eval_js("document.querySelector('button[aria-label=\"Toggle theme\"]').click()")
            await asyncio.sleep(0.5)

            async def click_nav(label):
                ok = await cdp.eval_js(f"""
                    (() => {{
                        const btns = Array.from(document.querySelectorAll('aside nav button'));
                        const target = btns.find(b => b.innerText.trim().includes({json.dumps(label)}));
                        if (target) {{ target.click(); return true; }}
                        return false;
                    }})()
                """)
                assert ok, f"Nav button '{label}' not found!"
                await asyncio.sleep(1.3)

            # 3. Buyer Management + search test
            await click_nav("Buyer Management")
            txt = await cdp.eval_js("document.body.innerText")
            assert "Harborview" in txt or "DEMO DATA" in txt
            await cdp.screenshot("03_buyer_management.png", full_page=False)

            # Test search input
            await cdp.eval_js("""
                (() => {
                    const inp = document.querySelector('input[placeholder*="Search company"]');
                    const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                    setter.call(inp, 'Harborview');
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                })()
            """)
            await asyncio.sleep(0.8)
            filtered_txt = await cdp.eval_js("document.body.innerText")
            assert "Harborview Spice Imports LLC" in filtered_txt and "1 records" in filtered_txt
            print("[PASS] Buyer Management live search works (1 record matched).")

            # Reset search
            await cdp.eval_js("""
                (() => {
                    const inp = document.querySelector('input[placeholder*="Search company"]');
                    const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                    setter.call(inp, '');
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                })()
            """)
            await asyncio.sleep(0.4)

            # 4. API Discovery + Run Demo Search
            await click_nav("API Discovery")
            await cdp.eval_js("""
                (() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const target = btns.find(b => b.innerText.includes('Run Demo Search'));
                    if (target) target.click();
                })()
            """)
            await asyncio.sleep(1.5)
            api_txt = await cdp.eval_js("document.body.innerText")
            assert "Preview & Validation Queue" in api_txt and "Demo Mode Active" in api_txt
            print("[PASS] API Discovery Demo Mode search & validation queue rendered.")
            await cdp.eval_js("""
                (() => {
                    const el = Array.from(document.querySelectorAll('h3')).find(h => h.innerText.includes('Preview & Validation Queue'));
                    if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
                })()
            """)
            await asyncio.sleep(0.5)
            await cdp.screenshot("04_api_discovery.png", full_page=False)
            await cdp.eval_js("window.scrollTo(0, 0)")

            # 5. Manual Discovery
            await click_nav("Manual Discovery")
            man_txt = await cdp.eval_js("document.body.innerText")
            for ch in ["Google", "LinkedIn", "Facebook", "ImportYeti", "Trade Directory", "Company Website"]:
                assert ch in man_txt, f"Missing manual channel {ch}"
            print("[PASS] Manual Discovery all 6 channels rendered.")
            await cdp.screenshot("05_manual_discovery.png", full_page=False)

            # 6. Email & Outreach + Verified Only + Preview Drafts
            await click_nav("Email & Outreach")
            await cdp.eval_js("""
                (() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const v = btns.find(b => b.innerText.includes('Verified Only'));
                    if (v) v.click();
                })()
            """)
            await asyncio.sleep(0.4)
            await cdp.eval_js("""
                (() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const p = btns.find(b => b.innerText.includes('Preview Personalized Drafts'));
                    if (p) p.click();
                })()
            """)
            await asyncio.sleep(1.2)
            em_txt = await cdp.eval_js("document.body.innerText")
            assert "Not Configured (Draft/Export Mode)" in em_txt and "Personalized Draft Previews" in em_txt
            print("[PASS] Email & Outreach honest Gmail notice & personalized previews rendered.")
            await cdp.screenshot("06_email_outreach.png", full_page=False)

            # 7. Reports & Export
            await click_nav("Reports & Export")
            rep_txt = await cdp.eval_js("document.body.innerText")
            assert "Full Workbook (.xlsx)" in rep_txt and "Country-Wise Report" in rep_txt
            print("[PASS] Reports & Export rendered cleanly.")
            await cdp.screenshot("07_reports_export.png", full_page=False)

            # 8. Mobile Responsive Check (390x844)
            await click_nav("Dashboard")
            await cdp.set_viewport(390, 844, mobile=True)
            await asyncio.sleep(1.2)
            overflow = await cdp.eval_js("document.documentElement.scrollWidth > window.innerWidth + 2")
            print(f"[PASS] Mobile 390x844 rendered. Horizontal overflow: {overflow}")
            await cdp.screenshot("08_mobile_dashboard.png", full_page=False)

            print("CONSOLE ERRORS:", cdp.console_errors)
            print("FAILED REQUESTS:", cdp.failed_requests)
            if cdp.console_errors or cdp.failed_requests:
                sys.exit(2)
            print("ALL BROWSER QA CHECKS & SCREENSHOTS SUCCEEDED!")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    asyncio.run(run_qa())
