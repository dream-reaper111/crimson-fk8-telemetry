#!/usr/bin/env python3
"""Real Chromium checks for V10 controls and responsive default rendering."""
from pathlib import Path

from playwright.sync_api import sync_playwright


URL = Path(__file__).resolve().parents[1].joinpath("FK8_R_Telemetry.html").as_uri()


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path="/snap/bin/chromium", headless=True,
                                             args=["--no-sandbox"])
        try:
            checked = []
            for width, height in ((800, 480), (1024, 600), (1280, 720), (1920, 1080),
                                  (2560, 1440), (3440, 1440), (600, 1024)):
                page = browser.new_page(viewport={"width": width, "height": height})
                page.goto(URL)
                page.wait_for_function("document.querySelector('#sourceText').textContent === 'SIMULATED'")
                assert page.locator("#nightView").is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, height)
                if width == 1280:
                    pages = page.locator("button[data-page]")
                    assert pages.count() == 16
                    for index in range(pages.count()):
                        pages.nth(index).click()
                        assert page.locator("#sceneTitle").inner_text()
                    page.locator("#powerBtn").click()
                    assert page.locator("#powerBtn").inner_text() == "POWER LOW"
                    page.locator("#powerBtn").click()
                    page.locator("#displaySettings summary").click()
                    page.locator("#brightness").fill("70")
                    assert page.locator("#brightnessValue").inner_text() == "70%"
                    page.locator("#theme").select_option("day")
                    assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()") == "#e5e8ec"
                    page.locator("#sourceBtn").click()
                    page.wait_for_timeout(500)
                    assert page.locator("#speed").inner_text() == "—"
                    assert "SIMULATED" not in page.locator("#sourceText").inner_text()
                checked.append(f"{width}x{height}")
                page.close()
            print("Browser controls and responsive layouts passed: " + ", ".join(checked))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
