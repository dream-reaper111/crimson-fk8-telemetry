#!/usr/bin/env python3
"""Chromium digital twin interaction and responsive screenshot verification."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path="/snap/bin/chromium", headless=True,
                                             args=["--no-sandbox", "--enable-unsafe-swiftshader"])
        try:
            checked = []
            for width, height in ((800, 480), (1280, 720), (1920, 1080), (600, 1024)):
                page = browser.new_page(viewport={"width": width, "height": height})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto((ROOT / "FK8_R_Telemetry.html").as_uri())
                page.locator('button[data-page="home"]').click()
                page.locator("#displaySettings summary").click()
                assert page.locator("#vehicleProfileSelect option").count() == 6
                page.locator("#vehicleProfileSelect").select_option("fl5")
                assert "EXPERIMENTAL" in page.locator("#vehicleProfileState").inner_text()
                page.locator("#vehicleProfileSelect").select_option("fk8-2017-2019")
                page.locator("#displaySettings summary").click()
                page.locator("#viewTwin").click()
                page.wait_for_timeout(250)
                assert page.locator("#twinControls").is_visible()
                assert page.locator("#twinStatus").is_visible()
                available = page.evaluate("window.crimsonTwin.available")
                if available:
                    assert page.evaluate("document.querySelector('#twinCanvas').width > 0")
                    assert page.evaluate("document.querySelector('#twinCanvas').getContext('webgl').getError() === 0")
                else:
                    assert "FALLBACK" in page.locator("#twinStatus").inner_text()
                page.locator("#twinExplode").click()
                page.locator("#twinTransparent").click()
                page.locator("#twinLayer").select_option("engine")
                assert page.locator("#twinExplode").evaluate("e=>e.classList.contains('active')")
                assert page.locator("#twinTransparent").evaluate("e=>e.classList.contains('active')")
                assert page.locator("#twinLayer").input_value() == "engine"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                assert not errors, errors
                if (width, height) in ((1280, 720), (600, 1024)):
                    page.screenshot(path=str(OUT / f"v11-twin-{width}x{height}.png"))
                checked.append(f"{width}x{height}:{'WebGL' if available else 'fallback'}")
                page.close()
            fallback = browser.new_page(viewport={"width": 800, "height": 480})
            fallback.add_init_script("""const original=HTMLCanvasElement.prototype.getContext;
                HTMLCanvasElement.prototype.getContext=function(type,...args){
                    return type==='webgl'?null:original.call(this,type,...args)};""")
            fallback.goto((ROOT / "FK8_R_Telemetry.html").as_uri())
            fallback.locator('button[data-page="home"]').click()
            fallback.locator("#viewTwin").click()
            assert fallback.evaluate("window.crimsonTwin.available === false")
            assert "FALLBACK" in fallback.locator("#twinStatus").inner_text()
            assert fallback.evaluate("document.querySelector('#sceneCanvas').width > 0")
            fallback.close()
            checked.append("forced 2D fallback")
            route = browser.new_page(viewport={"width": 1280, "height": 720})
            route.goto((ROOT / "FK8_R_Telemetry.html").as_uri())
            route.locator('button[data-page="gps"]').click()
            fixture = b'{"type":"FeatureCollection","features":[{"type":"Feature","properties":{"timestamps":[100,101,102],"accuracy_m":[3,4,3]},"geometry":{"type":"LineString","coordinates":[[-105,39,1500],[-104.999,39.001,1501],[-104.998,39.002,1502]]}}]}'
            route.locator("#routeReplayFile").set_input_files({"name":"local.geojson","mimeType":"application/geo+json","buffer":fixture})
            route.wait_for_function("document.querySelector('#routeReplayStatus').textContent.includes('3 POINTS')")
            assert route.evaluate("window.crimsonRoutePlayback.preview.length === 3")
            route.locator("#routeReplayPosition").fill("2")
            assert route.locator("#routeReplayPosition").input_value() == "2"
            route.locator("#routeReplayPlay").click()
            assert route.locator("#routeReplayPlay").inner_text() == "Pause"
            route.locator("#routeReplayPlay").click()
            route.screenshot(path=str(OUT / "v11-route-1280x720.png"), full_page=True)
            route.locator("#routeCompareFile").set_input_files({"name":"bad.geojson","mimeType":"application/geo+json","buffer":b"{}"})
            assert "REJECTED" in route.locator("#routeReplayStatus").inner_text()
            route.close()
            checked.append("local route import/playback")
            print("Digital twin browser checks passed: " + ", ".join(checked))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
