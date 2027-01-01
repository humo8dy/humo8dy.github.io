#!/usr/bin/env python3
"""Headless Chromium smoke tests for static CTF pages and in-page navigation."""
from __future__ import annotations

import argparse
import re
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
    "/ctfs/cybertalents/threat-hunting/safe-stage-2-retrieval-script/",
    "/ctfs/cybertalents/threat-hunting/powershell-event-log-hunter/",
    "/ctfs/cybertalents/threat-hunting/captcha-engineering/",
    "/ctfs/cybertalents/threat-hunting/ghosted/",
    "/ctfs/root-me/steganography/png-emd/",
    "/ctfs/root-me/network/wpa3-sae/",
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
    minimum_article_length = 120 if route.endswith(("/safe-stage-2-retrieval-script/", "/powershell-event-log-hunter/")) else 500
    if len(article_text) < minimum_article_length:
        raise AssertionError(f"Article body is unexpectedly short without JavaScript: {route}")
    if heading_count == 0 or toc_count == 0:
        raise AssertionError(f"Static article headings or TOC are missing: {route}")
    if "Open the source Markdown" in article_text or "could not be fetched" in article_text:
        raise AssertionError(f"Article incorrectly rendered a fetch fallback: {route}")
    first_heading = page.locator("#kb-markdown h2, #kb-markdown h3").first.inner_text().strip()
    hero_title = page.locator("#kb-writeup-title").inner_text().strip()
    normalized_heading = re.sub(r"\s+", " ", first_heading).casefold()
    normalized_title = re.sub(r"\s+", " ", hero_title).casefold()
    if normalized_heading == normalized_title or (
        normalized_heading.startswith(normalized_title)
        and normalized_heading[len(normalized_title):].strip()[:1] in {"—", "–", "-", ":", "|", "("}
    ):
        raise AssertionError(f"Write-up title is duplicated in the article body: {route}")
    if re.search(r"\$\s*<span class=[\"']arithmatex[\"']", page.locator("#kb-markdown").inner_html()):
        raise AssertionError(f"Math delimiters are visible around rendered formulas: {route}")
    if re.search(r"\bwriteups?\b", article_text, flags=re.I):
        raise AssertionError(f"Legacy Writeup terminology remains visible in {route}")
    if route.endswith("/safe-stage-2-retrieval-script/"):
        expected_variables = ("$base64Url", "$decodedUrl")
    elif route.endswith("/powershell-event-log-hunter/"):
        expected_variables = ("$logPath", "$env:USERPROFILE", "$_.Id", "$_.Message", "$($_.TimeCreated)", "$($_.Id)")
    else:
        expected_variables = ()
    if expected_variables:
        code_text = "\n".join(page.locator("#kb-markdown pre code").all_inner_texts())
        missing = [value for value in expected_variables if value not in code_text]
        if missing:
            raise AssertionError(f"PowerShell variables lost their leading dollar in {route}: {missing}")
        math_text = " ".join(page.locator("#kb-markdown .arithmatex").all_inner_texts())
        if any(value in math_text for value in expected_variables):
            raise AssertionError(f"PowerShell variables were parsed as math in {route}")
    if route.endswith("/wpa3-sae/"):
        if page.locator("#kb-markdown .arithmatex").count() < 8:
            raise AssertionError("WPA3-SAE equations were not rendered as MathJax spans.")
        visible_items = [value.casefold() for value in page.locator("#kb-markdown li").all_inner_texts()]
        if any(value.startswith(("category:", "points:")) for value in visible_items):
            raise AssertionError("WPA3 article repeats category/points metadata already displayed in the hero.")

    broken_targets = page.evaluate(
        """() => [...document.querySelectorAll('#kb-toc-list a[data-target-id]')]
          .filter(link => !document.getElementById(link.dataset.targetId))
          .map(link => link.dataset.targetId)"""
    )
    if broken_targets:
        raise AssertionError(f"Broken TOC targets in {route}: {broken_targets}")

    if route.endswith("/png-emd/") and page.locator(".arithmatex").count() == 0:
        raise AssertionError("PNG - EMD math markup was not generated.")
    if not route.endswith("/wpa3-sae/") and page.locator("#kb-markdown pre").count() == 0:
        raise AssertionError(f"Fenced code blocks were not rendered: {route}")

    context.close()
    return heading_count, toc_count, len(article_text)


def check_interactive_page(browser, base_url: str, route: str) -> tuple[int, int]:
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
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
    current_nav = page.locator('.kb-top-nav a[aria-current="page"]')
    if current_nav.count() != 1 or current_nav.get_attribute("href") != "/ctfs/":
        raise AssertionError(f"CTF write-up should mark CTFs, not Home, as the active navigation item: {route}")
    has_code_blocks = page.locator("#kb-markdown pre").count() > 0
    if has_code_blocks:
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

    # Check the final TOC link updates the URL hash. At document bottom the
    # browser may clamp scroll position, so do not require that last heading
    # to remain the active scroll-spy item.
    last_id = toc_links.nth(toc_count - 1).get_attribute("data-target-id")
    toc_links.nth(toc_count - 1).click()
    page.wait_for_function(
        "(arg) => location.pathname === arg.path && location.hash === '#' + encodeURIComponent(arg.id)",
        arg={"path": page_path, "id": last_id},
    )

    # Exercise scroll-spy at a middle heading, where scrollIntoView is not
    # clamped by the document's lower boundary.
    spy_index = 0
    spy_id = toc_links.nth(spy_index).get_attribute("data-target-id")
    toc_links.nth(spy_index).click()
    page.wait_for_function(
        "(arg) => location.pathname === arg.path && location.hash === '#' + encodeURIComponent(arg.id)",
        arg={"path": page_path, "id": spy_id},
    )
    page.evaluate(
        """(id) => {
          window.scrollTo(0, 0);
          document.getElementById(id).scrollIntoView({ behavior: 'instant', block: 'start' });
        }""",
        spy_id,
    )
    page.evaluate("window.dispatchEvent(new Event('scroll'))")
    page.wait_for_function(
        "(id) => [...document.querySelectorAll('#kb-toc-list a[data-target-id]')].some(link => link.dataset.targetId === id && link.getAttribute('aria-current') === 'location')",
        arg=spy_id,
    )

    pagination_links = page.locator(".kb-prev-next a")
    if pagination_links.count() == 0:
        raise AssertionError(f"Write-up previous/next navigation is missing: {route}")
    for link in pagination_links.all():
        href = link.get_attribute("href") or ""
        if not href.startswith("/ctfs/"):
            raise AssertionError(f"Write-up previous/next link is not a local CTF route: {route}: {href}")
        linked_page = page.context.request.get(base_url.rstrip("/") + href)
        if linked_page.status != 200:
            raise AssertionError(f"Write-up previous/next route does not resolve: {route}: {href} -> {linked_page.status}")

    if has_code_blocks and page.locator("#kb-markdown .kb-copy-code").count() == 0:
        raise AssertionError(f"Code-copy controls were not initialized: {route}")
    if route.endswith("/captcha-engineering/"):
        powershell = page.locator("#kb-markdown pre code").filter(has_text="HostApplication").first.inner_text()
        required_lines = ("HostApplication=", "$U=", "$C=", "$B=", "&$B")
        if not all(line in powershell for line in required_lines) or powershell.count("\n") < 4:
            raise AssertionError("CAPTCHA Engineering PowerShell code lines were collapsed or lost.")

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
    filtered_response = page.goto(
        base_url.rstrip("/") + "/ctfs/?platform=CyberTalents",
        wait_until="domcontentloaded",
    )
    if filtered_response is None or filtered_response.status != 200:
        raise AssertionError("CyberTalents filter deep link did not return HTTP 200.")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 28",
        timeout=5000,
    )
    heading = page.locator("#kb-results-heading")
    if heading.inner_text() != "CyberTalents write-ups":
        raise AssertionError(f"Platform filter heading is incorrect: {heading.inner_text()}")
    if page.locator("#kb-visible-count").inner_text() != "28 / 31 WRITE-UPS":
        raise AssertionError("CyberTalents deep link count is incorrect.")

    def assert_category_chip_counts() -> None:
        distribution = page.locator("#kb-results a.kb-result").evaluate_all(
            """cards => cards.reduce((counts, card) => {
              const meta = card.querySelector(".kb-result-top span")?.textContent || "";
              const category = meta.split(" / ").slice(-1)[0];
              counts[category] = (counts[category] || 0) + 1;
              return counts;
            }, {})"""
        )
        chips = page.locator("#kb-filters .kb-filter").evaluate_all(
            """buttons => buttons.map(button => ({
              category: button.dataset.category,
              count: Number(button.querySelector("span")?.textContent || 0),
              hidden: button.hidden
            }))"""
        )
        total = sum(distribution.values())
        for chip in chips:
            expected = distribution.get(chip["category"], 0) if chip["category"] else total
            if chip["count"] != expected:
                raise AssertionError(
                    f"Category chip {chip['category']!r} shows {chip['count']}, expected {expected}."
                )
            if chip["category"] and chip["count"] == 0 and not chip["hidden"]:
                raise AssertionError(f"Zero-count category chip should be hidden under active filters: {chip['category']}")

    assert_category_chip_counts()
    search = page.locator("#kb-search")
    search.fill("FTK Imager")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length > 0",
        timeout=5000,
    )
    assert_category_chip_counts()
    chips = page.locator("#kb-filters .kb-filter").evaluate_all(
        "buttons => buttons.map(button => ({category: button.dataset.category, count: Number(button.querySelector('span')?.textContent || 0)}))"
    )
    selected_index = next(
        index for index, chip in enumerate(chips)
        if chip["category"] and chip["count"] > 0
    )
    selected_count = chips[selected_index]["count"]
    page.locator("#kb-filters .kb-filter").nth(selected_index).click()
    page.wait_for_function(
        "(expected) => document.querySelectorAll('#kb-results a.kb-result').length === expected",
        arg=selected_count,
        timeout=5000,
    )
    page.locator("#kb-filters .kb-filter").first.click()
    page.wait_for_function(
        "(expected) => document.querySelectorAll('#kb-results a.kb-result').length === expected",
        arg=chips[0]["count"],
        timeout=5000,
    )
    search.fill("x86-64 Assembly")
    page.wait_for_function(
        "Array.from(document.querySelectorAll('#kb-results a.kb-result')).some(card => card.textContent.includes('Silver ASM'))",
        timeout=5000,
    )
    if not heading.inner_text().startswith("Search results / CyberTalents"):
        raise AssertionError(f"Search/filter heading did not update: {heading.inner_text()}")
    if errors:
        raise AssertionError(f"Browser errors on the CTF explorer: {errors}")
    context.close()


def check_mobile_explorer(browser, base_url: str) -> None:
    """Exercise CTF search and filters at a phone viewport and check touch targets."""
    context = browser.new_context(viewport={"width": 390, "height": 844})
    page = context.new_page()
    mock_optional_cdn(page)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    response = page.goto(base_url.rstrip("/") + "/ctfs/", wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError("Mobile CTF explorer did not return HTTP 200.")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 31",
        timeout=5000,
    )

    search = page.locator("#kb-search")
    select = page.locator("#kb-platform")
    category_select = page.locator("#kb-category")
    for label, control in (("search", search), ("platform selector", select), ("category selector", category_select)):
        box = control.bounding_box()
        if not box or box["height"] < 44 or box["width"] > 390:
            raise AssertionError(f"Mobile CTF {label} control has an unusable size: {box}")

    page.wait_for_function(
        "Array.from(document.querySelectorAll('#kb-platform option')).some(option => option.textContent.trim() === 'Root-Me')",
        timeout=5000,
    )
    select.select_option(label="Root-Me")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 3",
        timeout=5000,
    )
    page.wait_for_function(
        "Array.from(document.querySelectorAll('#kb-category option')).some(option => option.textContent.trim() === 'Network')",
        timeout=5000,
    )
    category_select.select_option(label="Network")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 2",
        timeout=5000,
    )
    select.select_option(label="All platforms")
    category_select.select_option(label="All categories")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 31",
        timeout=5000,
    )

    visible_filters = page.locator("#kb-filters .kb-filter:visible")
    if visible_filters.count() == 0:
        raise AssertionError("Mobile CTF category/platform filters are missing.")
    for control in visible_filters.all():
        box = control.bounding_box()
        if not box or box["height"] < 44:
            raise AssertionError(f"Mobile CTF filter is below a 44px touch target: {box}")

    search.fill("FTK Imager")
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length > 0",
        timeout=5000,
    )
    filtered_count = page.locator("#kb-results a.kb-result").count()
    if filtered_count == 0 or filtered_count >= 31:
        raise AssertionError(f"Mobile CTF search did not narrow the result set: {filtered_count}")

    category_filters = page.locator('#kb-filters .kb-filter[data-category]:visible')
    if category_filters.count():
        category_filters.first.click()
        page.wait_for_timeout(100)
        if page.locator("#kb-results a.kb-result").count() > filtered_count:
            raise AssertionError("Mobile CTF category filter unexpectedly expanded the search result set.")

    search.fill("")
    page.locator("#kb-filters .kb-filter").first.click()
    page.wait_for_function(
        "document.querySelectorAll('#kb-results a.kb-result').length === 31",
        timeout=5000,
    )
    if page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"):
        raise AssertionError("Mobile CTF explorer overflows horizontally at 390px.")
    if errors:
        raise AssertionError(f"Browser errors on mobile CTF explorer: {errors}")
    context.close()


def check_mobile_navigation(browser, base_url: str, route: str, ctf: bool = False) -> None:
    """Verify the responsive menu exposes every navigation link and closes accessibly."""
    context = browser.new_context(viewport={"width": 390, "height": 844})
    page = context.new_page()
    mock_optional_cdn(page)
    page_errors: list[str] = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError(f"Mobile navigation route did not return HTTP 200: {route}")

    toggle_selector = ".kb-menu-toggle" if ctf else ".menu-toggle"
    nav_selector = ".kb-top-nav" if ctf else ".top-nav"
    toggle = page.locator(toggle_selector)
    nav = page.locator(nav_selector)
    toggle.wait_for(state="visible", timeout=5000)
    if nav.is_visible():
        raise AssertionError(f"Mobile navigation should start closed: {route}")

    if nav.locator('a[href="/contact/"]').count() != 1:
        raise AssertionError(f"Contact must appear in the primary navigation: {route}")
    toggle_size = toggle.evaluate(
        "element => { const r = element.getBoundingClientRect(); return {width:r.width, height:r.height}; }"
    )
    if toggle_size["width"] < 44 or toggle_size["height"] < 44:
        raise AssertionError(f"Mobile navigation toggle is below a 44px touch target: {route}: {toggle_size}")
    link_count = nav.locator("a").count()
    if link_count < 4:
        raise AssertionError(f"Expected the full navigation to be present on {route}; found {link_count} links.")

    toggle.click()
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.classList.contains('is-open')",
        arg=nav_selector,
    )
    if not nav.is_visible() or nav.locator("a:visible").count() != link_count:
        raise AssertionError(f"Not all navigation links are visible after opening the mobile menu: {route}")
    contact_link = nav.locator('a[href="/contact/"]')
    if not contact_link.is_visible():
        raise AssertionError(f"Contact is not visible inside the opened mobile menu: {route}")
    small_links = nav.locator("a").evaluate_all(
        "items => items.filter(item => item.getBoundingClientRect().height < 44).map(item => ({text:item.textContent.trim(), height:item.getBoundingClientRect().height}))"
    )
    if small_links:
        raise AssertionError(f"Mobile navigation contains undersized touch targets: {route}: {small_links}")
    clipped_links = nav.locator("a").evaluate_all(
        "items => items.filter(item => item.scrollWidth > item.clientWidth + 1 || item.scrollHeight > item.clientHeight + 1).map(item => ({text:item.textContent.trim(), clientWidth:item.clientWidth, scrollWidth:item.scrollWidth, clientHeight:item.clientHeight, scrollHeight:item.scrollHeight}))"
    )
    if clipped_links:
        raise AssertionError(f"Mobile navigation link text is clipped at 390px: {route}: {clipped_links}")
    if toggle.get_attribute("aria-expanded") != "true":
        raise AssertionError(f"Mobile menu did not update aria-expanded on open: {route}")

    page.keyboard.press("Escape")
    page.wait_for_function(
        "(selector) => !document.querySelector(selector)?.classList.contains('is-open')",
        arg=nav_selector,
    )
    if nav.is_visible() or toggle.get_attribute("aria-expanded") != "false":
        raise AssertionError(f"Mobile menu did not close accessibly with Escape: {route}")

    if page_errors:
        raise AssertionError(f"Browser errors on mobile navigation route {route}: {page_errors}")
    context.close()


def check_custom_404(browser, base_url: str) -> None:
    """Verify the custom 404 document and its mobile Contact navigation."""
    context = browser.new_context(viewport={"width": 390, "height": 844})
    page = context.new_page()
    mock_optional_cdn(page)
    response = page.goto(base_url.rstrip("/") + "/__portfolio_missing_route__/", wait_until="domcontentloaded")
    if response is None or response.status != 404:
        raise AssertionError("A missing route must return HTTP 404.")
    if "Page not found" not in page.locator("main").inner_text():
        raise AssertionError("The custom 404 page did not render its expected message.")
    nav = page.locator(".kb-top-nav")
    if nav.locator('a[href="/contact/"]').count() != 1:
        raise AssertionError("The custom 404 navigation is missing Contact.")
    toggle = page.locator(".kb-menu-toggle")
    toggle.wait_for(state="visible", timeout=5000)
    size = toggle.evaluate(
        "element => { const r = element.getBoundingClientRect(); return {width:r.width, height:r.height}; }"
    )
    if size["width"] < 44 or size["height"] < 44:
        raise AssertionError(f"Custom 404 menu toggle is below a 44px touch target: {size}")
    if page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
        raise AssertionError("Custom 404 page overflows horizontally at 390px.")
    toggle.click()
    if not nav.locator('a[href="/contact/"]').is_visible():
        raise AssertionError("Contact is not reachable in the custom 404 mobile menu.")
    context.close()


def check_responsive_layout(browser, base_url: str, route: str, width: int) -> None:
    """Check primary content stays within the viewport at phone and tablet widths."""
    context = browser.new_context(viewport={"width": width, "height": 900})
    page = context.new_page()
    mock_optional_cdn(page)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError(f"Responsive route did not return HTTP 200 at {width}px: {route}")

    if route == "/projects/":
        page.wait_for_function(
            "document.querySelectorAll('#featured-project-grid .project-accent, #projects-grid .project-accent').length === 8",
            timeout=5000,
        )
        numbers = page.locator("#featured-project-grid .project-accent, #projects-grid .project-accent").all_inner_texts()
        if numbers != [f"{index:02d}" for index in range(1, 9)]:
            raise AssertionError(f"Dynamic project numbers are not unique and sequential: {numbers}")
        page.wait_for_function(
            "document.querySelectorAll('#github-heatmap .contribution-cell:not(.is-outside-range)').length === 365",
            timeout=5000,
        )
        period = page.locator("#github-period").inner_text()
        if not re.fullmatch(r"\d{2} [A-Z][a-z]{2} \d{4} — \d{2} [A-Z][a-z]{2} \d{4}", period):
            raise AssertionError(f"Project heatmap range is not using the site date format: {period}")
        snapshot = page.locator("#github-updated").inner_text()
        if not re.search(r"\d{2} [A-Z][a-z]{2} \d{4}$", snapshot):
            raise AssertionError(f"Project snapshot date is not using the site date format: {snapshot}")

    metrics = page.evaluate(
        """() => {
          const selectors = [
            "main", "main h1", ".topbar", ".kb-topbar-inner", ".hero",
            ".page-intro", ".home-achievements-grid", ".projects-grid",
            ".project-featured-grid", ".timeline", ".tracks-grid",
            ".contact-layout-refined", ".kb-shell", ".kb-explorer",
            ".kb-sidebar", ".kb-main-panel", ".kb-results", ".kb-article-layout"
          ];
          const offenders = [];
          for (const selector of selectors) {
            for (const element of document.querySelectorAll(selector)) {
              if (!element.getClientRects().length) continue;
              const rect = element.getBoundingClientRect();
              if (rect.left < -1 || rect.right > window.innerWidth + 1) {
                offenders.push({selector, left: rect.left, right: rect.right});
              }
            }
          }
          const overflowNodes = [...document.querySelectorAll("body *")]
            .filter(element => element.getClientRects().length)
            .map(element => {
              const rect = element.getBoundingClientRect();
              return {element, rect, style: getComputedStyle(element)};
            })
            .filter(item => item.rect.left < -1 || item.rect.right > window.innerWidth + 1)
            .slice(0, 20)
            .map(item => ({
              tag: item.element.tagName,
              id: item.element.id,
              className: typeof item.element.className === "string" ? item.element.className : "",
              left: Math.round(item.rect.left * 10) / 10,
              right: Math.round(item.rect.right * 10) / 10,
              position: item.style.position,
              overflowX: item.style.overflowX
            }));
          const textCandidates = [...document.querySelectorAll(
            "main h1, main h2, main h3, .top-nav a, .kb-top-nav a, .dialog-kicker"
          )].filter(element => element.getClientRects().length);
          const clippedText = textCandidates.filter(element => {
            const style = getComputedStyle(element);
            const clipsX = ["hidden", "clip"].includes(style.overflowX) || style.textOverflow === "ellipsis";
            const clipsY = ["hidden", "clip"].includes(style.overflowY);
            return (clipsX && element.scrollWidth > element.clientWidth + 1) ||
              (clipsY && element.scrollHeight > element.clientHeight + 1);
          }).map(element => ({
            tag: element.tagName,
            text: element.textContent.trim().slice(0, 100),
            clientWidth: element.clientWidth,
            scrollWidth: element.scrollWidth,
            clientHeight: element.clientHeight,
            scrollHeight: element.scrollHeight
          }));
          const heading = document.querySelector("main h1");
          const headingStyle = heading ? getComputedStyle(heading) : null;
          return {
            viewport: window.innerWidth,
            documentWidth: document.documentElement.scrollWidth,
            bodyWidth: document.body.scrollWidth,
            offenders,
            overflowNodes,
            clippedText,
            headingSize: headingStyle ? parseFloat(headingStyle.fontSize) : 0,
            headingOpacity: headingStyle ? parseFloat(headingStyle.opacity) : 0
          };
        }"""
    )
    if metrics["documentWidth"] > width + 1 or metrics["bodyWidth"] > width + 1:
        raise AssertionError(f"Horizontal page overflow at {width}px on {route}: {metrics}")
    if metrics["offenders"]:
        raise AssertionError(f"Primary content exceeds the viewport at {width}px on {route}: {metrics['offenders']}")
    if metrics["clippedText"]:
        raise AssertionError(f"Important text is clipped at {width}px on {route}: {metrics['clippedText']}")
    if metrics["headingSize"] < 28:
        raise AssertionError(f"Primary heading is not immediately readable at {width}px on {route}: {metrics}")
    if width <= 400:
        touch_selectors = []
        if route in {"/", "/experience/"}:
            touch_selectors.append(".console-tab")
        if route == "/projects/":
            touch_selectors.extend([".filter-btn:visible", ".command-trigger", ".project-inspect:visible", ".project-open:visible"])
        if route == "/contact/":
            touch_selectors.append(".contact-primary-actions .button:visible")
        if route in {"/", "/experience/", "/projects/", "/contact/"}:
            touch_selectors.append(".menu-toggle")
        for selector in touch_selectors:
            for control in page.locator(selector).all():
                if not control.is_visible():
                    continue
                box = control.bounding_box()
                if not box or box["height"] < 44 or box["width"] < 24:
                    raise AssertionError(f"Mobile control is below the required tap target at {width}px on {route}: {selector}: {box}")
    if width <= 400 and route.startswith("/ctfs/") and route != "/ctfs/":
        for selector in (".kb-toc-list a", ".kb-prev-next a", ".kb-raw-link"):
            controls = page.locator(selector)
            for control in controls.all():
                if not control.is_visible():
                    continue
                box = control.bounding_box()
                if not box or box["height"] < 44:
                    raise AssertionError(f"Mobile write-up control is below a 44px target at {width}px on {route}: {selector}: {box}")
        for image in page.locator(".kb-markdown img").all():
            box = image.bounding_box()
            if box and (box["width"] > width or box["x"] < -1 or box["x"] + box["width"] > width + 1):
                raise AssertionError(f"Write-up image exceeds the {width}px viewport on {route}: {box}")
    if route == "/":
        availability_badge = page.locator(".hero-availability-panel .availability-badge")
        if availability_badge.count() != 1 or availability_badge.inner_text().strip() != "Open to discussing opportunities":
            raise AssertionError(f"Homepage availability badge is incorrect at {width}px.")
        home_text = page.locator("body").inner_text()
        if "OPEN TO WORK" in home_text or "Notice period:" in home_text or "Notice:" in home_text:
            raise AssertionError("Homepage still displays the retired availability or notice-period wording.")
        if page.locator('[data-site-config="noticePeriod"]').count() or page.evaluate("window.SITE_CONFIG?.noticePeriod !== undefined"):
            raise AssertionError("Homepage still exposes a notice-period configuration or binding.")
        footer_text = page.locator(".footer-availability").inner_text()
        if "Open to discussing opportunities" not in footer_text or "Notice" in footer_text:
            raise AssertionError("Homepage footer availability wording is incorrect.")
        kofi_link = page.locator('.social-icon-bar a[href="https://ko-fi.com/humo8dy"]')
        if kofi_link.count() != 1 or not kofi_link.is_visible():
            raise AssertionError(f"Homepage Ko-fi footer link is not rendered at {width}px.")
        if kofi_link.get_attribute("target") != "_blank" or kofi_link.get_attribute("rel") != "noopener noreferrer":
            raise AssertionError("Homepage Ko-fi link must be a safe plain outbound link.")
        kofi_link.scroll_into_view_if_needed()
        link_rect = kofi_link.evaluate(
            "element => { const r = element.getBoundingClientRect(); return {left:r.left, right:r.right, width:r.width, height:r.height}; }"
        )
        if link_rect["width"] <= 0 or link_rect["height"] <= 0 or link_rect["left"] < 0 or link_rect["right"] > width + 1:
            raise AssertionError(f"Homepage Ko-fi link is clipped or outside the viewport at {width}px: {link_rect}")
    if route == "/contact/":
        availability_badge = page.locator(".availability-panel .availability-badge")
        if availability_badge.count() != 1 or availability_badge.inner_text().strip() != "Open to discussing opportunities":
            raise AssertionError(f"Contact availability badge is incorrect at {width}px.")
        contact_text = page.locator("body").inner_text()
        if "OPEN TO WORK" in contact_text or "Notice period:" in contact_text or "Notice:" in contact_text:
            raise AssertionError("Contact still displays the retired availability or notice-period wording.")
        if page.locator('[data-site-config="noticePeriod"]').count() or page.evaluate("window.SITE_CONFIG?.noticePeriod !== undefined"):
            raise AssertionError("Contact still exposes a notice-period configuration or binding.")
        footer_text = page.locator(".footer-availability").inner_text()
        if "Open to discussing opportunities" not in footer_text or "Notice" in footer_text:
            raise AssertionError("Contact footer availability wording is incorrect.")
        contact_heading = page.locator("#contact-title")
        style = contact_heading.evaluate(
            "element => ({opacity: getComputedStyle(element).opacity, filter: getComputedStyle(element).filter})"
        )
        if float(style["opacity"]) < 0.95 or style["filter"] not in ("none", "blur(0px)"):
            raise AssertionError(f"Contact heading initially renders blurred at {width}px: {style}")
    if errors:
        raise AssertionError(f"Browser errors at {width}px on {route}: {errors}")
    context.close()


def check_msc_dt_generator_project(browser, base_url: str) -> None:
    """Verify the current MSC project card, source-free dialog, filter and canonical case study."""
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    mock_optional_cdn(page)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    response = page.goto(base_url.rstrip("/") + "/projects/", wait_until="domcontentloaded")
    if response is None or response.status != 200:
        raise AssertionError("Projects page did not return HTTP 200 for MSC DT Generator.")

    card = page.locator("#project-msc-dt-generator")
    card.wait_for(state="visible", timeout=5000)
    inspect_button = card.locator('button[data-project-id="msc-dt-generator"]')
    inspect_button.wait_for(state="visible", timeout=5000)
    card_text = card.inner_text()
    if "MSC DT Generator" not in card_text or "PRIVATE / INTERNAL TOOL" not in card_text:
        raise AssertionError(f"MSC DT Generator card title or status is missing: {card_text}")
    for capability in ("Cell Definition", "Define Outer LACs", "Monthly Accounting", "Access Migration"):
        if capability not in card_text:
            raise AssertionError(f"MSC DT Generator card is missing the confirmed capability: {capability}")
    if card.locator('a[href*="github.com"]').count():
        raise AssertionError("Private MSC DT Generator card must not expose a GitHub repository link.")

    page.locator('[data-filter="software-engineering"]').click()
    card.wait_for(state="visible", timeout=5000)
    if page.locator('[data-count-for="software-engineering"]').inner_text() != "03":
        raise AssertionError("Software Engineering filter count should include MSC DT Generator.")

    inspect_button.click()
    dialog = page.locator("#project-dialog")
    page.wait_for_function("document.querySelector('#project-dialog')?.open === true", timeout=3000)
    kicker = dialog.locator(".dialog-kicker").inner_text()
    kicker_segments = [part.strip().casefold() for part in kicker.split("/") if part.strip()]
    if len(kicker_segments) != len(set(kicker_segments)):
        raise AssertionError(f"Project dialog eyebrow repeats a category segment: {kicker}")
    if dialog.locator(".project-flow-diagram-compact > li").count() != 4:
        raise AssertionError("MSC DT Generator dialog must show the four-stage generic workflow.")
    dialog_text = dialog.inner_text()
    for expected in ("Cell Definition", "Define Outer LACs", "Monthly Accounting", "Access Migration", "engineer review"):
        if expected.casefold() not in dialog_text.casefold():
            raise AssertionError(f"MSC DT Generator dialog is missing confirmed scope or review context: {expected}")
    if "not been independently verified" not in dialog_text:
        raise AssertionError("MSC DT Generator dialog must disclose unverified implementation details.")
    dialog_links = dialog.locator(".dialog-links a").evaluate_all("(links) => links.map(link => link.getAttribute('href'))")
    if any("github.com" in str(href).lower() for href in dialog_links):
        raise AssertionError(f"Private MSC DT Generator dialog exposes a GitHub link: {dialog_links}")
    if dialog_links != ["/case-studies/msc-dt-generator/"]:
        raise AssertionError(f"MSC DT Generator dialog should expose only its internal case-study route: {dialog_links}")

    dialog.locator(".dialog-close").click()
    sccp_button = page.locator('#featured-project-grid button[data-project-id="sccp-gt-inspector"]')
    sccp_button.wait_for(state="visible", timeout=5000)
    sccp_button.click()
    page.wait_for_function("document.querySelector('#project-dialog')?.open === true", timeout=3000)
    sccp_kicker = dialog.locator(".dialog-kicker").inner_text()
    sccp_segments = [part.strip().casefold() for part in sccp_kicker.split("/") if part.strip()]
    if len(sccp_segments) != len(set(sccp_segments)):
        raise AssertionError(f"SCCP project dialog eyebrow repeats a category segment: {sccp_kicker}")
    if "OPEN SOURCE" not in sccp_kicker or "CORE NETWORK" not in sccp_kicker:
        raise AssertionError(f"SCCP project dialog lost its distinct eyebrow context: {sccp_kicker}")
    dialog.locator(".dialog-close").click()

    case_response = page.goto(base_url.rstrip("/") + "/case-studies/msc-dt-generator/", wait_until="domcontentloaded")
    if case_response is None or case_response.status != 200:
        raise AssertionError("MSC DT Generator case-study route did not return HTTP 200.")
    if page.locator("h1.case-study-title").inner_text().replace("\\n", " ").replace("\n", " ").strip() != "MSC DT Generator.":
        raise AssertionError("MSC DT Generator case-study title is missing.")
    if page.locator(".case-study-flow > li").count() != 4:
        raise AssertionError("MSC DT Generator case study must show four generic workflow stages.")
    if page.locator("#capabilities .case-study-card").count() != 4:
        raise AssertionError("MSC DT Generator case study must show four confirmed capability cards.")
    case_links = page.locator("a").evaluate_all("(links) => links.map(link => link.getAttribute('href'))")
    if any("github.com" in str(href).lower() for href in case_links):
        raise AssertionError("Private MSC DT Generator case study must not expose a GitHub repository URL.")
    case_text = page.locator("body").inner_text().lower()
    for phrase in ("customer-specific logs", "real cell values", "credentials", "live network execution"):
        if phrase in case_text:
            raise AssertionError(f"Unexpected operational detail appears in the MSC case study: {phrase}")
    if errors:
        raise AssertionError(f"Browser errors on MSC DT Generator project: {errors}")
    print("PASS MSC DT Generator: filter, source-free dialog, four generic workflow stages and canonical case-study route.")
    context.close()


def check_accessibility_smoke(browser, base_url: str) -> None:
    """Smoke-test image labels, icon links, keyboard focus and reduced motion."""
    routes = [
        "/",
        "/experience/",
        "/projects/",
        "/ctfs/",
        "/contact/",
        "/case-studies/sccp-gt-inspector/",
        "/case-studies/msc-dt-generator/",
        "/ctfs/cybertalents/threat-hunting/ghosted/",
    ]
    for route in routes:
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            reduced_motion="reduce",
        )
        page = context.new_page()
        mock_optional_cdn(page)
        response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
        if response is None or response.status != 200:
            raise AssertionError(f"Accessibility route did not return HTTP 200: {route}")
        issues = page.evaluate(
            """() => {
              const images = [...document.images].filter(image => {
                const alt = image.getAttribute("alt");
                return alt === null || (
                  !alt.trim() &&
                  image.getAttribute("aria-hidden") !== "true" &&
                  image.getAttribute("role") !== "presentation"
                );
              }).map(image => image.currentSrc || image.src);
              const iconLinks = [...document.querySelectorAll("a")].filter(link =>
                link.querySelector("svg") &&
                !link.innerText.trim() &&
                !link.getAttribute("aria-label") &&
                !link.getAttribute("title") &&
                !link.querySelector("img[alt]")
              ).map(link => link.outerHTML.slice(0, 180));
              const reveal = document.querySelector(".reveal");
              const revealStyle = reveal ? getComputedStyle(reveal) : null;
              return {
                images,
                iconLinks,
                reducedMotion: matchMedia("(prefers-reduced-motion: reduce)").matches,
                scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
                animationDuration: revealStyle ? revealStyle.animationDuration : "0s",
                transitionDuration: revealStyle ? revealStyle.transitionDuration : "0s"
              };
            }"""
        )
        if issues["images"]:
            raise AssertionError(f"Images lack meaningful alt text on {route}: {issues['images']}")
        if issues["iconLinks"]:
            raise AssertionError(f"Icon-only links lack accessible names on {route}: {issues['iconLinks']}")
        if not issues["reducedMotion"] or issues["scrollBehavior"] != "auto":
            raise AssertionError(f"Reduced-motion preference is not respected on {route}: {issues}")
        if max(float(issues["animationDuration"].split(",")[0].replace("ms", "")) if "ms" in issues["animationDuration"] else float(issues["animationDuration"].split(",")[0].replace("s", "")) * 1000,
               float(issues["transitionDuration"].split(",")[0].replace("ms", "")) if "ms" in issues["transitionDuration"] else float(issues["transitionDuration"].split(",")[0].replace("s", "")) * 1000) > 0.1:
            raise AssertionError(f"Entrance motion is not reduced on {route}: {issues}")
        page.keyboard.press("Tab")
        focus = page.evaluate(
            """() => {
              const style = getComputedStyle(document.activeElement);
              return {tag: document.activeElement.tagName, outlineStyle: style.outlineStyle, outlineWidth: style.outlineWidth};
            }"""
        )
        if focus["outlineStyle"] == "none" or float(focus["outlineWidth"].replace("px", "")) < 1:
            raise AssertionError(f"Keyboard focus indicator is not visible on {route}: {focus}")
        print(f"PASS accessibility smoke: {route}")
        context.close()


def check_social_previews(browser, base_url: str) -> None:
    """Verify share-card metadata is present on the public portfolio and write-up routes."""
    routes = [
        "/",
        "/experience/",
        "/projects/",
        "/contact/",
        "/case-studies/sccp-gt-inspector/",
        "/case-studies/msc-dt-generator/",
        "/ctfs/",
        "/ctfs/cybertalents/threat-hunting/ghosted/",
        "/ctfs/root-me/network/wpa3-sae/",
    ]
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    mock_optional_cdn(page)
    for route in routes:
        response = page.goto(base_url.rstrip("/") + route, wait_until="domcontentloaded")
        if response is None or response.status != 200:
            raise AssertionError(f"Social-preview route did not return HTTP 200: {route}")
        for selector in (
            'meta[name="description"]',
            'meta[property="og:title"]',
            'meta[property="og:description"]',
            'meta[name="twitter:title"]',
            'meta[name="twitter:description"]',
        ):
            value = page.locator(selector).get_attribute("content")
            if not value or not value.strip():
                raise AssertionError(f"Missing or empty description/social metadata ({selector}): {route}")
        image = page.locator('meta[property="og:image"]').get_attribute("content")
        card = page.locator('meta[name="twitter:card"]').get_attribute("content")
        twitter_image = page.locator('meta[name="twitter:image"]').get_attribute("content")
        width = page.locator('meta[property="og:image:width"]').get_attribute("content")
        height = page.locator('meta[property="og:image:height"]').get_attribute("content")
        if not image or not image.endswith("/assets/images/og-card.png"):
            raise AssertionError(f"Open Graph image is missing or incorrect: {route}")
        if card != "summary_large_image" or twitter_image != image:
            raise AssertionError(f"Twitter large-image metadata is incomplete: {route}")
        if width != "1200" or height != "630":
            raise AssertionError(f"Open Graph image dimensions are incorrect: {route}")
    context.close()



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    args = parser.parse_args()

    server = subprocess.Popen(
        [sys.executable, "scripts/site_preview_server.py"],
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
            check_mobile_explorer(browser, args.base_url)
            print("PASS mobile CTF explorer: search, filters and 44px touch targets at 390px.")
            check_custom_404(browser, args.base_url)
            print("PASS /ctfs/: 31 static cards, CyberTalents=28 filter deep link and dynamic headings.")
            responsive_routes = [
                "/", "/experience/", "/projects/", "/ctfs/", "/contact/",
                "/case-studies/sccp-gt-inspector/",
                "/case-studies/msc-dt-generator/",
                "/ctfs/cybertalents/threat-hunting/captcha-engineering/",
                "/ctfs/root-me/network/wpa3-sae/",
                "/ctfs/cybertalents/threat-hunting/safe-stage-2-retrieval-script/",
                "/ctfs/cybertalents/threat-hunting/powershell-event-log-hunter/",
            ]
            for route in responsive_routes:
                for width in (360, 390, 768):
                    check_responsive_layout(browser, args.base_url, route, width)
                    print(f"PASS responsive layout {width}px: {route}")
            for route in ["/", "/experience/", "/projects/", "/contact/", "/case-studies/sccp-gt-inspector/", "/case-studies/msc-dt-generator/"]:
                check_mobile_navigation(browser, args.base_url, route)
                print(f"PASS mobile portfolio navigation: {route}")
            for route in ["/ctfs/", "/ctfs/cybertalents/threat-hunting/ghosted/", "/ctfs/root-me/network/wpa3-sae/"]:
                check_mobile_navigation(browser, args.base_url, route, ctf=True)
                print(f"PASS mobile CTF navigation: {route}")
            check_msc_dt_generator_project(browser, args.base_url)
            check_accessibility_smoke(browser, args.base_url)
            check_social_previews(browser, args.base_url)
            print("PASS social preview metadata: portfolio pages, CTF explorer and generated write-up.")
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
