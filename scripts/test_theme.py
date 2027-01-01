#!/usr/bin/env python3
"""Browser regression tests for the persistent dark/light theme."""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8765"
ROUTES = [
    "/", "/experience/", "/projects/",
    "/case-studies/sccp-gt-inspector/",
    "/case-studies/msc-dt-generator/",
    "/ctfs/",
    "/ctfs/cybertalents/threat-hunting/powershell-event-log-hunter/",
    "/ctfs/root-me/network/wpa3-sae/",
    "/contact/", "/__theme-test-404__/",
]
VIEWPORTS = [(360, 800), (390, 844), (1440, 960)]


def wait_for_server(process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("The local Pages preview server exited before becoming ready.")
        try:
            with urllib.request.urlopen(BASE_URL, timeout=1):
                return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.2)
    raise TimeoutError("The local Pages preview server did not start.")


def mock_optional_cdn(page) -> None:
    page.route("https://fonts.googleapis.com/**", lambda route: route.fulfill(status=200, content_type="text/css", body=""))
    page.route("https://fonts.gstatic.com/**", lambda route: route.fulfill(status=200, content_type="font/woff2", body=b""))
    page.route("https://cdn.jsdelivr.net/**", lambda route: route.fulfill(status=200, content_type="application/javascript", body="window.MathJax = window.MathJax || {};"))


def check_overflow(page, route: str, width: int, theme: str) -> None:
    values = page.evaluate("() => ({root:document.documentElement.scrollWidth,body:document.body.scrollWidth})")
    if values["root"] > width + 1 or values["body"] > width + 1:
        raise AssertionError(f"{route} {theme} overflows at {width}px: {values}")


def check_toggle(page, route: str) -> None:
    button = page.locator(".theme-toggle")
    if button.count() != 1 or not button.is_visible():
        raise AssertionError(f"{route}: expected exactly one visible theme toggle.")
    if button.get_attribute("aria-label") != "Switch to light theme" or button.get_attribute("aria-pressed") != "false":
        raise AssertionError(f"{route}: dark-theme accessible state is incorrect.")
    order = page.evaluate("""() => {
      const init=document.querySelector('script[src*="theme-init.js"]');
      const css=document.querySelector('link[href*="theme.css"]');
      return Boolean(init && css && init.compareDocumentPosition(css) & Node.DOCUMENT_POSITION_FOLLOWING);
    }""")
    if not order:
        raise AssertionError(f"{route}: synchronous theme bootstrap is not before the theme stylesheet.")


def check_mobile_menu(page, route: str) -> None:
    toggle = page.locator(".menu-toggle, .kb-menu-toggle").first
    if toggle.count() == 0:
        return
    if not toggle.is_visible():
        raise AssertionError(f"{route}: mobile navigation toggle is hidden.")
    toggle.click()
    nav = page.locator(".top-nav.is-open, .kb-top-nav.is-open")
    if not nav.is_visible():
        raise AssertionError(f"{route}: mobile navigation did not open.")
    toggle.click()
    if nav.is_visible():
        raise AssertionError(f"{route}: mobile navigation did not close.")


def check_generated_writeup_coverage() -> int:
    manifest = json.loads((ROOT / "assets" / "data" / "ctf-manifest.json").read_text(encoding="utf-8"))
    routes = [str(item["route"]) for item in manifest.get("writeups", [])]
    if len(routes) != 31:
        raise AssertionError(f"Expected 31 generated write-up routes, found {len(routes)}.")
    for route in routes:
        page = ROOT / route.strip("/") / "index.html"
        if not page.is_file():
            raise AssertionError(f"Generated write-up page is missing: {route}")
        source = page.read_text(encoding="utf-8")
        required = ("/assets/js/theme-init.js", "/assets/css/theme.css", "/assets/js/theme.js")
        if any(asset not in source for asset in required):
            raise AssertionError(f"Generated write-up is missing theme assets: {route}")
        if source.index("/assets/js/theme-init.js") > source.index("/assets/css/style.css"):
            raise AssertionError(f"Theme bootstrap is not before stylesheets: {route}")
    return len(routes)


def run() -> int:
    generated_routes = check_generated_writeup_coverage()
    server = subprocess.Popen([sys.executable, str(ROOT / "scripts" / "site_preview_server.py")], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_for_server(server)
        screenshots = ROOT / "artifacts" / "theme-evidence"
        screenshots.mkdir(parents=True, exist_ok=True)
        checked = 0
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                for width, height in VIEWPORTS:
                    for route in ROUTES:
                        context = browser.new_context(viewport={"width": width, "height": height})
                        page = context.new_page()
                        mock_optional_cdn(page)
                        response = page.goto(BASE_URL + route, wait_until="domcontentloaded")
                        expected = 404 if route == "/__theme-test-404__/" else 200
                        if response is None or response.status != expected:
                            raise AssertionError(f"{route}: expected HTTP {expected}.")
                        page.wait_for_selector(".theme-toggle", state="visible")
                        check_toggle(page, route)
                        if page.locator("html").get_attribute("data-theme") != "dark":
                            raise AssertionError(f"{route}: first visit did not default to dark.")
                        if page.evaluate("getComputedStyle(document.documentElement).colorScheme") != "dark":
                            raise AssertionError(f"{route}: dark color-scheme is not active.")
                        check_overflow(page, route, width, "dark")
                        screenshot_routes = {"/", "/projects/", "/case-studies/sccp-gt-inspector/", "/case-studies/msc-dt-generator/", "/ctfs/", "/ctfs/cybertalents/threat-hunting/powershell-event-log-hunter/", "/ctfs/root-me/network/wpa3-sae/"}
                        if width in (390, 1440) and route in screenshot_routes:
                            slug = route.strip("/").replace("/", "-") or "home"
                            page.screenshot(path=str(screenshots / f"{slug}-{width}-dark.png"), full_page=True)
                        if width <= 400:
                            check_mobile_menu(page, route)

                        button = page.locator(".theme-toggle")
                        page.evaluate("document.activeElement && document.activeElement.blur()")
                        for _ in range(20):
                            page.keyboard.press("Tab")
                            if page.evaluate("document.activeElement && document.activeElement.classList.contains('theme-toggle')"):
                                break
                        else:
                            raise AssertionError(f"{route}: theme toggle is not reachable by keyboard.")
                        focus_style = button.evaluate("(e)=>({width:getComputedStyle(e).outlineWidth,style:getComputedStyle(e).outlineStyle})")
                        if focus_style["width"] == "0px" or focus_style["style"] == "none":
                            raise AssertionError(f"{route}: keyboard focus ring is not visible.")
                        page.keyboard.press("Enter")
                        if page.locator("html").get_attribute("data-theme") != "light":
                            raise AssertionError(f"{route}: keyboard activation did not switch to light.")
                        if button.get_attribute("aria-label") != "Switch to dark theme" or button.get_attribute("aria-pressed") != "true":
                            raise AssertionError(f"{route}: light-theme accessible state is incorrect.")
                        if page.evaluate("getComputedStyle(document.documentElement).colorScheme") != "light":
                            raise AssertionError(f"{route}: light color-scheme is not active.")
                        meta_color = page.locator('meta[name="theme-color"]').get_attribute("content")
                        if meta_color != "#f5f8f6":
                            raise AssertionError(f"{route}: light theme-color metadata is incorrect.")
                        check_overflow(page, route, width, "light")
                        if width <= 400:
                            check_mobile_menu(page, route)

                        if route.endswith("/powershell-event-log-hunter/") or route.endswith("/wpa3-sae/"):
                            if page.locator(".kb-code-block").count():
                                code_bg = page.locator(".kb-code-block").first.evaluate("(e)=>getComputedStyle(e).backgroundColor")
                                if code_bg not in {"rgb(16, 24, 32)", "rgb(16, 24, 32)"}:
                                    raise AssertionError(f"{route}: code block lost its dark readable backing in light mode: {code_bg}")
                        if route == "/ctfs/root-me/network/wpa3-sae/" and page.locator(".arithmatex").count() < 8:
                            raise AssertionError("WPA3-SAE math markup is missing in light mode.")

                        if route == "/projects/":
                            opener = page.locator('button[data-project-id="sccp-gt-inspector"]').first
                            opener.wait_for(state="visible")
                            opener.click()
                            dialog = page.locator("#project-dialog")
                            dialog.wait_for(state="visible")
                            if not dialog.is_visible():
                                raise AssertionError("SCCP dialog did not open in light mode.")
                            bounds = dialog.bounding_box()
                            if not bounds or bounds["x"] < -1 or bounds["y"] < -1 or bounds["x"] + bounds["width"] > width + 1 or bounds["y"] + bounds["height"] > height + 1:
                                raise AssertionError(f"SCCP dialog is clipped in light mode at {width}px: {bounds}")
                            page.locator(".dialog-close").click()
                            dialog.wait_for(state="hidden")
                            msc_opener = page.locator('button[data-project-id="msc-dt-generator"]').first
                            msc_opener.click()
                            dialog.wait_for(state="visible")
                            if dialog.locator("#dialog-title").inner_text().strip() != "MSC DT Generator":
                                raise AssertionError("MSC DT Generator dialog title is incorrect in light mode.")
                            if not dialog.locator('a[href="/case-studies/msc-dt-generator/"]').is_visible():
                                raise AssertionError("MSC DT Generator case-study link is missing in light mode.")
                            page.locator(".dialog-close").click()
                            dialog.wait_for(state="hidden")
                            check_overflow(page, route, width, "light")
                        if route == "/ctfs/":
                            search = page.locator("#kb-search")
                            search.fill("powershell")
                            page.wait_for_function("document.querySelectorAll('#kb-results .kb-result').length > 0")
                            search.fill("")
                            category = page.locator('.kb-filter[data-category]:not([data-category=""])').first
                            if category.count():
                                category.click()
                                if "is-active" not in (category.get_attribute("class") or ""):
                                    raise AssertionError("CTF category filter did not activate in light mode.")
                        if width in (390, 1440) and route in screenshot_routes:
                            slug = route.strip("/").replace("/", "-") or "home"
                            page.screenshot(path=str(screenshots / f"{slug}-{width}-light.png"), full_page=True)

                        page.reload(wait_until="domcontentloaded")
                        if page.locator("html").get_attribute("data-theme") != "light":
                            raise AssertionError(f"{route}: light preference did not persist after reload.")
                        if route == "/":
                            page.goto(BASE_URL + "/experience/", wait_until="domcontentloaded")
                            if page.locator("html").get_attribute("data-theme") != "light":
                                raise AssertionError("Light preference did not persist across page navigation.")
                            page.goto(BASE_URL + "/", wait_until="domcontentloaded")
                        page.locator(".theme-toggle").click()
                        if page.locator("html").get_attribute("data-theme") != "dark":
                            raise AssertionError(f"{route}: toggle did not return to dark.")
                        page.evaluate("localStorage.removeItem('humo8dy-theme')")
                        page.reload(wait_until="domcontentloaded")
                        if page.locator("html").get_attribute("data-theme") != "dark":
                            raise AssertionError(f"{route}: clearing storage did not restore dark default.")
                        checked += 1
                        context.close()

                reduced = browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
                page = reduced.new_page()
                page.goto(BASE_URL + "/", wait_until="domcontentloaded")
                duration = page.locator(".theme-toggle").evaluate("(e)=>getComputedStyle(e).transitionDuration")
                if duration not in {"0s", "0.01ms", "1e-05s"}:
                    raise AssertionError(f"Reduced-motion theme toggle still transitions: {duration}")
                page.locator(".theme-toggle").click()
                if page.locator("html").get_attribute("data-theme") != "light":
                    raise AssertionError("Reduced-motion theme switching failed.")
                reduced.close()

                unavailable = browser.new_context(viewport={"width": 390, "height": 844})
                unavailable.add_init_script("Object.defineProperty(window, 'localStorage', {get(){throw new Error('blocked')}});")
                blocked_page = unavailable.new_page()
                blocked_page.goto(BASE_URL + "/", wait_until="domcontentloaded")
                if blocked_page.locator("html").get_attribute("data-theme") != "dark":
                    raise AssertionError("Storage failure did not safely fall back to dark.")
                blocked_page.locator(".theme-toggle").click()
                if blocked_page.locator("html").get_attribute("data-theme") != "light":
                    raise AssertionError("Theme toggle failed when localStorage was unavailable.")
                unavailable.close()

                sync_context = browser.new_context(viewport={"width": 390, "height": 844})
                first_tab = sync_context.new_page()
                second_tab = sync_context.new_page()
                first_tab.goto(BASE_URL + "/", wait_until="domcontentloaded")
                second_tab.goto(BASE_URL + "/contact/", wait_until="domcontentloaded")
                first_tab.locator(".theme-toggle").click()
                second_tab.wait_for_function("document.documentElement.dataset.theme === 'light'")
                sync_context.close()
                print(f"Theme checks passed for {checked} route/viewport combinations; generated write-up coverage: {generated_routes}; screenshots: {screenshots}")
            finally:
                browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
