#!/usr/bin/env python3
"""Headless Chromium smoke tests for static CTF pages and in-page navigation."""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROUTES = [
    "/ctfs/cybertalents/threat-hunting/captcha-engineering/",
    "/ctfs/cybertalents/threat-hunting/ghosted/",
    "/ctfs/root-me/steganography/png-emd/",
]


def wait_for_server(base_url: str, process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("The local HTTP server exited before becoming ready.")
        try:
            with urllib.request.urlopen(base_url, timeout=1):
                return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.2)
    raise TimeoutError("The local GitHub Pages preview did not start.")


def mock_optional_cdn(page) -> None:
    """Keep the test deterministic; local content and UI code remain real."""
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


def check_static_render(browser, base_url: str, route: str) -> tuple[int, int, int]:
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    mock_optional_cdn(page)
    response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError(f"Static page did not return HTTP 200: {route}")

    article_text = page.locator("#kb-markdown").inner_text().strip()
    heading_count = page.locator("#kb-markdown h2, #kb-markdown h3, #kb-markdown h4, #kb-markdown h5, #kb-markdown h6").count()
    toc_count = page.locator("#kb-toc-list a[data-target-id]").count()
    if len(article_text) < 500:
        raise AssertionError(f"Article body is unexpectedly short without JavaScript: {route}")
    if heading_count == 0 or toc_count == 0:
        raise AssertionError(f"Static article headings or TOC are missing: {route}")
    if "Open the source Markdown" in article_text or "could not be fetched" in article_text:
        raise AssertionError(f"Article incorrectly rendered a fetch fallback: {route}")

    broken_targets = page.evaluate(
        """() => [...document.querySelectorAll('#kb-toc-list a[data-target-id]')]
          .filter(link => !document.getElementById(link.dataset.targetId))
          .map(link => link.dataset.targetId)"""
    )
    if broken_targets:
        raise AssertionError(f"Broken TOC targets in {route}: {broken_targets}")

    if route.endswith("/png-emd/") and page.locator(".arithmatex").count() == 0:
        raise AssertionError("PNG - EMD math markup was not generated.")
    if page.locator("#kb-markdown pre").count() == 0:
        raise AssertionError(f"Fenced code blocks were not rendered: {route}")

    context.close()
    return heading_count, toc_count, len(article_text)


def check_interactive_page(browser, base_url: str, route: str) -> tuple[int, int]:
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    mock_optional_cdn(page)
    page_errors: list[str] = []
    console_errors: list[str] = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on(
        "console",
        lambda message: console_errors.append(message.text)
        if message.type == "error"
        else None,
    )

    response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError(f"Write-up route did not return HTTP 200: {route}")
    page.wait_for_selector("#kb-markdown .kb-code-block .kb-copy-code", timeout=5000)

    toc_links = page.locator("#kb-toc-list a[data-target-id]")
    toc_count = toc_links.count()
    heading_count = page.locator("#kb-markdown h2[id], #kb-markdown h3[id], #kb-markdown h4[id], #kb-markdown h5[id], #kb-markdown h6[id]").count()
    if toc_count == 0 or toc_count != heading_count:
        raise AssertionError(
            f"TOC/heading count mismatch in {route}: {toc_count} links, {heading_count} headings"
        )

    page_path = urlsplit(page.url).path
    first_id = toc_links.nth(0).get_attribute("data-target-id")
    toc_links.nth(0).click()
    page.wait_for_function(
        "(arg) => location.pathname === arg.path && location.hash === '#' + encodeURIComponent(arg.id)",
        arg={"path": page_path, "id": first_id},
    )

    nested = page.locator('#kb-toc-list a[data-level="3"]')
    if nested.count():
        nested_id = nested.first.get_attribute("data-target-id")
        nested.first.click()
        page.wait_for_function(
            "(arg) => location.pathname === arg.path && location.hash === '#' + encodeURIComponent(arg.id)",
            arg={"path": page_path, "id": nested_id},
        )

    last_id = toc_links.nth(toc_count - 1).get_attribute("data-target-id")
    toc_links.nth(toc_count - 1).click()
    page.wait_for_function(
        "(arg) => location.pathname === arg.path && location.hash === '#' + encodeURIComponent(arg.id)",
        arg={"path": page_path, "id": last_id},
    )
    page.wait_for_function(
        "(id) => [...document.querySelectorAll('#kb-toc-list a[data-target-id]')].some(link => link.dataset.targetId === id && link.classList.contains('is-active'))",
        arg=last_id,
    )

    # Trigger scroll independently of a TOC click to exercise the scroll spy.
    page.evaluate(
        """(id) => {
          window.scrollTo(0, 0);
          document.getElementById(id).scrollIntoView({ behavior: 'instant', block: 'start' });
        }""",
        last_id,
    )
    page.wait_for_function(
        "(id) => [...document.querySelectorAll('#kb-toc-list a[data-target-id]')].some(link => link.dataset.targetId === id && link.getAttribute('aria-current') === 'location')",
        arg=last_id,
    )

    if page.locator("#kb-markdown .kb-copy-code").count() == 0:
        raise AssertionError(f"Code-copy controls were not initialized: {route}")

    if page_errors or console_errors:
        raise AssertionError(
            f"Browser errors on {route}: page errors={page_errors}; console errors={console_errors}"
        )

    context.close()
    return heading_count, toc_count


def check_explorer(browser, base_url: str) -> None:
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    mock_optional_cdn(page)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    response = page.goto(base_url.rstrip("/") + "/ctfs/", wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError("CTF explorer did not return HTTP 200.")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 31",
        timeout=5000,
    )
    search = page.locator("#kb-search")
    search.fill("FTK Imager")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length > 0",
        timeout=5000,
    )
    search.fill("x86-64 Assembly")
    page.wait_for_function(
        "Array.from(document.querySelectorAll('#kb-results a.kb-result')).some(card => card.textContent.includes('Silver ASM'))",
        timeout=5000,
    )
    if errors:
        raise AssertionError(f"Browser errors on the CTF explorer: {errors}")
    context.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    args = parser.parse_args()

    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8765", "--bind", "127.0.0.1"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_server(args.base_url.rstrip("/") + "/", server)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            for route in DEFAULT_ROUTES:
                heading_count, toc_count, text_length = check_static_render(browser, args.base_url, route)
                interactive_headings, interactive_toc = check_interactive_page(browser, args.base_url, route)
                print(
                    f"PASS {route}: static article={text_length} chars, "
                    f"headings={heading_count}, TOC={toc_count}; "
                    f"interactive headings={interactive_headings}, TOC={interactive_toc}"
                )
            check_explorer(browser, args.base_url)
            print("PASS /ctfs/: 31 static cards, FTK Imager search, x86-64 Assembly search.")
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
