#!/usr/bin/env python3
"""Responsive and metadata smoke tests for the public GitHub Pages routes."""
from __future__ import annotations

import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8765"
ROUTES = [
    ("/", 200, "website"),
    ("/experience/", 200, "website"),
    ("/projects/", 200, "website"),
    ("/case-studies/sccp-gt-inspector/", 200, "article"),
    ("/case-studies/msc-dt-generator/", 200, "article"),
    ("/ctfs/", 200, "website"),
    ("/ctfs/cybertalents/threat-hunting/captcha-engineering/", 200, "article"),
    ("/ctfs/cybertalents/threat-hunting/safe-stage-2-retrieval-script/", 200, "article"),
    ("/ctfs/cybertalents/threat-hunting/powershell-event-log-hunter/", 200, "article"),
    ("/ctfs/root-me/network/wpa3-sae/", 200, "article"),
    ("/contact/", 200, "website"),
    ("/__portfolio-responsive-404-check__/", 404, "website"),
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
    page.route(
        "https://fonts.googleapis.com/**",
        lambda route: route.fulfill(status=200, content_type="text/css", body=""),
    )
    page.route(
        "https://fonts.gstatic.com/**",
        lambda route: route.fulfill(status=200, content_type="font/woff2", body=b""),
    )
    page.route(
        "https://cdn.jsdelivr.net/**",
        lambda route: route.fulfill(
            status=200,
            content_type="application/javascript",
            body="window.MathJax = window.MathJax || {};",
        ),
    )


def inspect_metadata(page, route: str, expected_og_type: str, base_url: str) -> None:
    required = {
        "title": "head > title",
        "description": 'meta[name="description"]',
        "canonical": 'link[rel="canonical"]',
        "og:title": 'meta[property="og:title"]',
        "og:description": 'meta[property="og:description"]',
        "og:type": 'meta[property="og:type"]',
        "og:url": 'meta[property="og:url"]',
        "og:image": 'meta[property="og:image"]',
        "twitter:card": 'meta[name="twitter:card"]',
        "twitter:title": 'meta[name="twitter:title"]',
        "twitter:description": 'meta[name="twitter:description"]',
        "twitter:image": 'meta[name="twitter:image"]',
    }
    values = {}
    for label, selector in required.items():
        locator = page.locator(selector)
        count = locator.count()
        if count != 1:
            raise AssertionError(f"{route}: expected one {label} tag, found {count}.")
        if label == "title":
            values[label] = page.title().strip()
        elif label == "canonical":
            values[label] = locator.get_attribute("href") or ""
        else:
            values[label] = locator.get_attribute("content") or ""
        if not values[label]:
            raise AssertionError(f"{route}: {label} metadata is empty.")

    if values["og:type"] != expected_og_type:
        raise AssertionError(f"{route}: unexpected Open Graph type.")
    if values["og:url"] != values["canonical"]:
        raise AssertionError(f"{route}: canonical URL and og:url do not match.")
    if not values["canonical"].startswith("https://humo8dy.github.io/"):
        raise AssertionError(f"{route}: canonical URL is outside the portfolio domain.")
    expected_image = "https://humo8dy.github.io/assets/images/og-card.png"
    if values["og:image"] != expected_image or values["twitter:image"] != expected_image:
        raise AssertionError(f"{route}: Open Graph / Twitter image URL is not the canonical site image.")
    image_response = page.request.get(base_url + urlsplit(expected_image).path)
    if image_response.status != 200:
        raise AssertionError(f"{route}: Open Graph image does not resolve in the local site output.")
    if values["twitter:card"] != "summary_large_image":
        raise AssertionError(f"{route}: unexpected Twitter card type.")


def check_no_horizontal_overflow(page, route: str, width: int) -> None:
    dimensions = page.evaluate(
        """() => ({
          viewport: document.documentElement.clientWidth,
          root: document.documentElement.scrollWidth,
          body: document.body ? document.body.scrollWidth : 0
        })"""
    )
    if dimensions["root"] > width + 1 or dimensions["body"] > width + 1:
        offenders = page.evaluate(
            """() => [...document.body.querySelectorAll("*")]
              .map(element => {
                const rect = element.getBoundingClientRect();
                return {
                  tag: element.tagName.toLowerCase(),
                  id: element.id || "",
                  className: typeof element.className === "string" ? element.className : "",
                  left: Math.round(rect.left),
                  right: Math.round(rect.right),
                  width: Math.round(rect.width)
                };
              })
              .filter(item => item.width > 0 && (item.right > innerWidth + 2 || item.left < -2))
              .slice(0, 8)"""
        )
        raise AssertionError(
            f"{route} overflows at {width}px: root={dimensions['root']}, "
            f"body={dimensions['body']}, elements={offenders}"
        )


def check_primary_mobile_navigation(page, route: str) -> None:
    toggle = page.locator(".menu-toggle")
    if toggle.count() == 0:
        return
    if not toggle.is_visible():
        raise AssertionError(f"{route}: mobile navigation toggle is not visible.")
    size = toggle.bounding_box()
    if not size or min(size["width"], size["height"]) < 24:
        raise AssertionError(f"{route}: mobile navigation tap target is too small.")
    toggle.click()
    contact = page.locator('#primary-nav a[href="/contact/"]')
    if not contact.is_visible():
        raise AssertionError(f"{route}: Contact is not visible after opening mobile navigation.")
    toggle.click()


def check_projects_dialog(page, width: int, height: int) -> None:
    button = page.locator('button[data-project-id="sccp-gt-inspector"]').first
    if button.count() == 0:
        raise AssertionError("Projects: interactive SCCP detail button is missing.")
    button.click()
    dialog = page.locator("#project-dialog")
    dialog.wait_for(state="visible")
    bounds = dialog.bounding_box()
    if not bounds:
        raise AssertionError("Projects: SCCP dialog has no layout box.")
    edges = {
        "left": bounds["x"],
        "top": bounds["y"],
        "right": bounds["x"] + bounds["width"],
        "bottom": bounds["y"] + bounds["height"],
    }
    if edges["left"] < -1 or edges["top"] < -1 or edges["right"] > width + 1 or edges["bottom"] > height + 1:
        raise AssertionError(f"Projects: SCCP dialog is clipped at {width}px: {edges}.")
    demo_link = dialog.locator('a[href="/case-studies/sccp-gt-inspector/#live-demo"]')
    if demo_link.count() != 1 or not demo_link.is_visible():
        raise AssertionError("Projects: SCCP dialog is missing the live-demo link.")
    close = page.locator(".dialog-close")
    close_box = close.bounding_box()
    min_close_size = 44 if width <= 400 else 24
    if not close_box or min(close_box["width"], close_box["height"]) < min_close_size:
        raise AssertionError(f"Projects: dialog close control is too small at {width}px.")
    close.click()
    dialog.wait_for(state="hidden")

    msc_button = page.locator('button[data-project-id="msc-dt-generator"]').first
    if msc_button.count() != 1:
        raise AssertionError("Projects: MSC DT Generator detail button is missing.")
    msc_button.click()
    dialog.wait_for(state="visible")
    if dialog.locator("#dialog-title").inner_text().strip() != "MSC DT Generator":
        raise AssertionError("Projects: MSC DT Generator dialog title is incorrect.")
    for capability in ("Cell Definition", "Define Outer LACs", "Monthly Accounting", "Access Migration"):
        if capability not in dialog.inner_text():
            raise AssertionError(f"Projects: MSC dialog is missing {capability}.")
    case_link = dialog.locator('a[href="/case-studies/msc-dt-generator/"]')
    if case_link.count() != 1 or not case_link.is_visible():
        raise AssertionError("Projects: MSC dialog is missing its canonical case-study link.")
    close.click()
    dialog.wait_for(state="hidden")


def check_msc_case_study(page, width: int) -> None:
    heading = page.locator("h1.case-study-title").inner_text().replace("\\n", " ").replace("\n", " ").strip()
    if heading != "MSC DT Generator.":
        raise AssertionError("MSC case study: the current project title is missing.")
    for section_id in ("problem", "evolution", "capabilities", "workflow", "engineering", "limitations", "engineering-value"):
        if page.locator(f"#{section_id}").count() != 1:
            raise AssertionError(f"MSC case study: missing {section_id} section.")
    if page.locator("#capabilities .case-study-card").count() != 4:
        raise AssertionError("MSC case study: expected four owner-confirmed capability cards.")
    if "3G Cell Provisioning Batch Generator" not in page.locator("#evolution").inner_text():
        raise AssertionError("MSC case study: the original project evolution is not documented.")
    if "not been independently verified" not in page.locator("#limitations").inner_text():
        raise AssertionError("MSC case study: unverified implementation details are not disclosed.")


def check_old_case_study_redirect(page) -> None:
    response = page.request.get(BASE_URL + "/case-studies/3g-cell-provisioning/")
    if response.status != 200:
        raise AssertionError(f"Old case-study route: expected static redirect page, got HTTP {response.status}.")
    body = response.text()
    if 'http-equiv="refresh" content="0; url=/case-studies/msc-dt-generator/"' not in body:
        raise AssertionError("Old case-study route: meta refresh redirect is missing.")
    if '<link rel="canonical" href="https://humo8dy.github.io/case-studies/msc-dt-generator/">' not in body:
        raise AssertionError("Old case-study route: canonical URL does not point to MSC DT Generator.")
    if "case-study-main" in body:
        raise AssertionError("Old case-study route: stale full case-study copy remains.")


def check_sccp_demo(page, width: int) -> None:
    root = page.locator("#live-demo")
    if root.count() != 1:
        raise AssertionError("SCCP case study: browser demo is missing.")
    status = page.locator("#sccp-status")
    if not status.inner_text().startswith("VALID"):
        raise AssertionError("SCCP demo: built-in GTI 4 sample did not decode.")
    if "999*******34" not in page.locator("#sccp-groups").inner_text():
        raise AssertionError("SCCP demo: GT masking is not enabled by default.")
    if page.locator("#sccp-sample option").count() < 6:
        raise AssertionError("SCCP demo: expected four valid format samples and one malformed sample.")

    page.evaluate("""() => {
      window.__demoClipboard = "";
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: value => { window.__demoClipboard = value; return Promise.resolve(); } }
      });
    }""")
    # Trigger the case-study's pre-existing lazy image before observing demo interactions.
    preview_image = page.locator(".case-study-preview img")
    if preview_image.count():
        preview_image.scroll_into_view_if_needed()
        page.wait_for_function("""() => {
          const image = document.querySelector(".case-study-preview img");
          return image && image.complete && image.naturalWidth > 0;
        }""")
    page.locator("#live-demo").scroll_into_view_if_needed()
    page.wait_for_timeout(100)
    requests = []
    page.on("request", lambda request: requests.append(request.url))

    page.locator("#sccp-sample").select_option("broken")
    if not status.inner_text().startswith("INVALID") or "Truncated" not in status.inner_text():
        raise AssertionError("SCCP demo: malformed built-in sample did not report truncation.")
    page.locator("#sccp-sample").select_option("gti4")
    page.locator("#sccp-copy").click()
    page.wait_for_function("window.__demoClipboard.length > 0")
    copied = page.evaluate("window.__demoClipboard")
    if "999*******34" not in copied or "999001122334" in copied:
        raise AssertionError("SCCP demo: copy did not preserve default masking.")

    page.locator("#sccp-mask").uncheck()
    if "999001122334" not in page.locator("#sccp-groups").inner_text():
        raise AssertionError("SCCP demo: unmasked display toggle did not update the decoded GT.")
    page.locator("#sccp-copy").click()
    page.wait_for_function("window.__demoClipboard.includes('999001122334')")
    page.locator("#sccp-mask").check()
    if "999*******34" not in page.locator("#sccp-groups").inner_text():
        raise AssertionError("SCCP demo: re-enabled masking did not update the decoded GT.")

    page.locator("#sccp-hex").fill("<img src=x onerror=alert(1)>")
    page.locator("#sccp-inspect").click()
    if not status.inner_text().startswith("INVALID") or "Non-hex" not in status.inner_text():
        raise AssertionError("SCCP demo: XSS-looking input was not rejected as non-hex.")
    if root.locator("img").count():
        raise AssertionError("SCCP demo: untrusted input created an HTML image node.")
    if requests:
        raise AssertionError(f"SCCP demo: input interaction caused a network request: {requests}")
    stored = page.evaluate("JSON.stringify(Object.values(localStorage))")
    if "<img src=x" in stored or "999001122334" in stored:
        raise AssertionError("SCCP demo: pasted input or decoded GT was persisted.")

    page.reload(wait_until="domcontentloaded")
    if not page.locator("#sccp-status").inner_text().startswith("VALID"):
        raise AssertionError("SCCP demo: reload did not restore the safe built-in sample.")
    if page.locator("#sccp-hex").input_value() != "02 48 00 51 12 06 00 12 08 99 09 10 21 32 43":
        raise AssertionError("SCCP demo: pasted input was persisted across reload.")
    theme_toggle = page.locator(".theme-toggle")
    if theme_toggle.count():
        theme_toggle.click()
        if page.locator("html").get_attribute("data-theme") != "light":
            raise AssertionError("SCCP demo: Light theme toggle did not apply.")
        check_no_horizontal_overflow(page, "/case-studies/sccp-gt-inspector/ (Light)", width)

def main() -> int:
    server = subprocess.Popen(
        [sys.executable, str(ROOT / "scripts" / "site_preview_server.py")],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_server(server)
        checked = 0
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                redirect_page = browser.new_page()
                check_old_case_study_redirect(redirect_page)
                redirect_page.close()
                for width, height in VIEWPORTS:
                    for route, expected_status, expected_og_type in ROUTES:
                        page = browser.new_page(viewport={"width": width, "height": height})
                        mock_optional_cdn(page)
                        response = page.goto(BASE_URL + route, wait_until="domcontentloaded")
                        if response is None or response.status != expected_status:
                            actual = None if response is None else response.status
                            raise AssertionError(f"{route}: expected HTTP {expected_status}, got {actual}.")
                        page.wait_for_timeout(100)
                        inspect_metadata(page, route, expected_og_type, BASE_URL)
                        check_no_horizontal_overflow(page, route, width)
                        if width <= 400 and route in {"/", "/experience/", "/projects/", "/contact/", "/case-studies/sccp-gt-inspector/"}:
                            check_primary_mobile_navigation(page, route)
                        if route == "/case-studies/sccp-gt-inspector/":
                            check_sccp_demo(page, width)
                            check_no_horizontal_overflow(page, route, width)
                        if route == "/case-studies/msc-dt-generator/":
                            check_msc_case_study(page, width)
                            check_no_horizontal_overflow(page, route, width)
                        if route == "/projects/":
                            check_projects_dialog(page, width, height)
                            check_no_horizontal_overflow(page, route, width)
                        checked += 1
                        page.close()
                print(f"Responsive and head-metadata checks passed for {checked} page/viewport combinations.")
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
    raise SystemExit(main())
