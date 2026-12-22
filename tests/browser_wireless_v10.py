#!/usr/bin/env python3
"""Real browser, WebSocket and loopback bridge integration; no vehicle hardware."""
import asyncio
import queue
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from websockets.asyncio.server import serve as ws_serve
from server import Telemetry, make_handler
from wireless import AccessStore, BridgeClient, stream


def main():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as temp:
        bridge = Telemetry("bench")
        bridge.state = "CONNECTED"
        bridge.supported = {"speed", "rpm"}
        bridge.values = {"speed": (0, time.time()), "rpm": (3210, time.time())}
        http = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(bridge))
        http_thread = threading.Thread(target=http.serve_forever, daemon=True)
        http_thread.start()
        access_path = Path(temp) / "access.sqlite"
        ready = queue.Queue()
        worker = {}

        async def ws_main():
            access = AccessStore(access_path)
            token = access.enroll("browser-test", 1)
            worker["loop"] = asyncio.get_running_loop()
            worker["stop"] = asyncio.Event()
            async with ws_serve(lambda ws: stream(ws, access, BridgeClient(http.server_port), rate=10),
                                "127.0.0.1", 0) as server:
                ready.put((server.sockets[0].getsockname()[1], token))
                await worker["stop"].wait()
            access.close()

        ws_thread = threading.Thread(target=lambda: asyncio.run(ws_main()), daemon=True)
        ws_thread.start()
        port, token = ready.get(timeout=10)
        revoker = AccessStore(access_path)
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path="/snap/bin/chromium", headless=True,
                                                     args=["--no-sandbox"])
                try:
                    page = browser.new_page(viewport={"width": 1280, "height": 720})
                    page.goto(root.joinpath("FK8_R_Telemetry.html").as_uri())
                    page.locator('button[data-page="integrations"]').click()
                    page.locator("#wsURL").fill(f"ws://127.0.0.1:{port}")
                    page.locator("#wsToken").fill(token)
                    page.locator("#wsConnect").click()
                    page.wait_for_function("document.querySelector('#sourceText').textContent.includes('AUTH WS')", timeout=5000)
                    assert page.locator("#rpm").inner_text() == "3,210"
                    assert page.locator("#speed").inner_text() == "0"
                    revoker.revoke("browser-test")
                    page.wait_for_function("document.querySelector('#sourceText').textContent.includes('AUTH REJECTED')", timeout=5000)
                    assert page.locator("#rpm").inner_text() == "—"
                    page.close()
                finally:
                    browser.close()
            print("Authenticated browser stream and revocation passed")
        finally:
            worker["loop"].call_soon_threadsafe(worker["stop"].set)
            ws_thread.join(timeout=5)
            revoker.close()
            http.shutdown()
            http.server_close()
            http_thread.join(timeout=5)


if __name__ == "__main__":
    main()
