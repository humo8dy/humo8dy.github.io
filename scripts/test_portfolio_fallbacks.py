#!/usr/bin/env python3
"""Check essential portfolio content remains available without JavaScript."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    page = (ROOT / "projects/index.html").read_text(encoding="utf-8")
    data = (ROOT / "assets/js/data.js").read_text(encoding="utf-8")
    controller = (ROOT / "assets/js/projects.js").read_text(encoding="utf-8")
    styles = (ROOT / "assets/css/pages.css").read_text(encoding="utf-8")

    featured_start = page.find('<div class="project-featured-grid" id="featured-project-grid"')
    regular_start = page.find('<div class="projects-grid" id="projects-grid"')
    github_start = page.find('<section class="section-block page-shell github-section"')
    if min(featured_start, regular_start, github_start) < 0 or not featured_start < regular_start < github_start:
        raise SystemExit("Could not locate the static featured and regular project grids.")

    featured_html = page[featured_start:regular_start]
    regular_html = page[regular_start:github_start]
    fallback_html = featured_html + regular_html

    rendered_ids = set(re.findall(r'<article id="project-([^"]+)"', fallback_html))
    source_ids = set(re.findall(r'\bid:\s*"([^"]+)"', data))
    if not source_ids:
        raise SystemExit("No project IDs were found in assets/js/data.js.")
    if rendered_ids != source_ids:
        missing = sorted(source_ids - rendered_ids)
        extra = sorted(rendered_ids - source_ids)
        raise SystemExit(f"Static project cards do not match project data. Missing={missing}, extra={extra}.")

    details_count = fallback_html.count('class="project-static-details"')
    if details_count != len(source_ids):
        raise SystemExit(f"Expected {len(source_ids)} expandable static project details; found {details_count}.")
    if '<noscript>' not in page or "Interactive filters and project dialogs require JavaScript." not in page:
        raise SystemExit("The Projects page should explain its no-JavaScript fallback.")
    if "Regional CS / IMS Delivery &amp; Support" not in fallback_html or "telecom operators in Egypt and Tunisia" not in fallback_html or "telecom operators in Egypt and Tunisia" not in data:
        raise SystemExit("The aggregated, anonymized regional CS / IMS engagement card is missing.")
    if 'project-telecom-operator-cs-ims' not in fallback_html:
        raise SystemExit("The aggregated regional telecom project card is missing.")
    for customer_name in ("Orange Egypt", "Telecom Egypt", "Tunisie Telecom"):
        if customer_name in fallback_html or customer_name in data:
            raise SystemExit(f"An individual customer name remains in public project content: {customer_name}")
    if "project-static-details" not in styles:
        raise SystemExit("Static project details do not have the dedicated fallback styles.")
    if 'src="/assets/js/data.js?' not in page or 'src="/assets/js/projects.js?' not in page:
        raise SystemExit("The interactive project data/controller scripts are not connected.")
    if 'renderProjects("all")' not in controller:
        raise SystemExit("Project filters no longer initialize the interactive project cards.")
    if "visibleProjects.indexOf(project)" not in controller:
        raise SystemExit("Featured and regular project cards must share one sequential numbering source.")
    msc_data = re.search(r'\bid:\s*"msc-dt-generator",[\s\S]*?(?=\n  \]\};)', data)
    msc_card = re.search(r'<article id="project-msc-dt-generator"[\s\S]*?</article>', fallback_html)
    if not msc_data or not msc_card:
        raise SystemExit("MSC DT Generator is missing from the data source or static project-card fallback.")
    for capability in ("Cell Definition", "Define Outer LACs", "Monthly Accounting", "Access Migration"):
        if capability not in msc_data.group(0) or capability not in msc_card.group(0):
            raise SystemExit(f"MSC DT Generator is missing the owner-confirmed capability: {capability}")
    card_title = re.search(r'<h3>(.*?)</h3>', msc_card.group(0), flags=re.S)
    if "3g-cell-provisioning-generator" in data or not card_title or html.unescape(card_title.group(1)).strip() != "MSC DT Generator":
        raise SystemExit("The current project card title or data identity is stale.")
    if 'caseStudyLink: "/case-studies/msc-dt-generator/"' not in msc_data.group(0):
        raise SystemExit("MSC DT Generator data does not link to its canonical case study.")
    if "v1." in msc_data.group(0) or "VERSION" in msc_card.group(0):
        raise SystemExit("MSC DT Generator must not show an unverified version.")
    project_numbers = re.findall(r'<span class="project-accent">(\d+)</span>', fallback_html)
    if project_numbers != [f"{index:02d}" for index in range(1, len(source_ids) + 1)]:
        raise SystemExit(f"Project card numbering is not sequential and unique: {project_numbers}")

    experience = (ROOT / "experience/index.html").read_text(encoding="utf-8")
    tracks = re.search(r'<div class="tracks-grid">(.*?)</div>\s*<p class="tracks-note"', experience, flags=re.S)
    track_numbers = re.findall(r'class="track-code">(\d+)</span>', tracks.group(1) if tracks else "")
    if track_numbers != [f"{index:02d}" for index in range(1, 7)]:
        raise SystemExit(f"Education and training card numbering is not sequential: {track_numbers}")
    transition = "Career Transition &amp; Professional Development"
    if transition not in experience or "Oct 2024 – Mar 2025" not in experience:
        raise SystemExit("The approved career-transition entry is missing from the Experience timeline.")
    if "Short-term role outside core networks, followed by a focused job search and CTF practice." not in experience:
        raise SystemExit("The concise approved career-transition description is missing.")
    internship_note = "Ran Mar–Jun 2022, alongside the start of the Huawei core role."
    if internship_note not in experience:
        raise SystemExit("The Huawei internship/core-role date overlap is not explained factually.")
    if "Mar 2022 – Jun 2022" not in experience or "Mar 2022 – Sep 2024" not in experience:
        raise SystemExit("The Huawei internship and core-role date ranges must remain unchanged.")

    home = (ROOT / "index.html").read_text(encoding="utf-8")
    c08_caselet = re.search(
        r'<details class="timeline-details c08-caselet">(.*?)</details>',
        experience,
        flags=re.S,
    )
    if not c08_caselet:
        raise SystemExit("The structured legacy outage recovery caselet is missing.")
    for required_service_impact in (
        "more than 30 boards of different types",
        "approximately 90% of fixed traffic",
    ):
        if required_service_impact not in experience:
            raise SystemExit(f"The legacy outage impact is missing a confirmed detail: {required_service_impact}")
    for required_caselet_detail in (
        "replaced the failed board with a new one",
        "the backup supplied by the customer was also faulty",
        "faulty RAM and CPU cooling fans",
        "working components from another server",
        "Transferred that backup to the replacement server",
        "returned the environment to its previous operating state",
    ):
        if required_caselet_detail not in c08_caselet.group(1):
            raise SystemExit(f"The legacy outage caselet is missing a confirmed detail: {required_caselet_detail}")
    if "AFFECTED FIXED TRAFFIC RESTORED WITHIN 4 DAYS" not in home:
        raise SystemExit("Home must identify the restored traffic as fixed traffic.")

    # The same semantic category must not be repeated in the eyebrow and type rows.
    project_blocks = re.finditer(
        r'^    \{\s*\n\s+id: "([^"]+)"([\s\S]*?)(?=^    \},?$)',
        data,
        flags=re.MULTILINE,
    )
    duplicate_categories = []
    for project_match in project_blocks:
        project_id, block = project_match.groups()
        eyebrow_match = re.search(r'\beyebrow:\s*"([^"]+)"', block)
        type_match = re.search(r'\btype:\s*"([^"]+)"', block)
        if not eyebrow_match or not type_match:
            continue
        eyebrow_parts = {part.strip().casefold() for part in eyebrow_match.group(1).split("/")}
        type_parts = {part.strip().casefold() for part in type_match.group(1).split("/")}
        overlaps = sorted(eyebrow_parts & type_parts)
        if overlaps:
            duplicate_categories.append(f"{project_id}: {', '.join(overlaps)}")
    if duplicate_categories:
        raise SystemExit("Project eyebrow/type category duplication remains: " + "; ".join(duplicate_categories))
    home_sccp = re.search(
        r'<article\b[^>]*data-project="sccp-gt-inspector"[^>]*>([\s\S]*?)</article>',
        home,
    )
    sccp_project_card = re.search(
        r'<article id="project-sccp-gt-inspector"[^>]*>([\s\S]*?)</article>',
        fallback_html,
    )
    if not home_sccp or len(re.findall(r"TELECOM TOOLING", home_sccp.group(1))) != 1:
        raise SystemExit("The Home SCCP card must show TELECOM TOOLING once.")
    if not sccp_project_card or len(re.findall(r"TELECOM TOOLING", sccp_project_card.group(1))) != 1:
        raise SystemExit("The Projects SCCP card must show TELECOM TOOLING once.")
    if "CORE NETWORK / SS7 / SIGTRAN / C++17" not in sccp_project_card.group(1):
        raise SystemExit("The Projects SCCP card must retain its SS7 / SIGTRAN context.")
    if transition in home or "Oct 2024 – Mar 2025" in home or "home-experience-section" in home:
        raise SystemExit("The homepage should not repeat the full professional timeline.")
    if "architecture-evidence-section" in home or "ARCHITECTURE EVIDENCE" in home:
        raise SystemExit("The former homepage architecture evidence block should remain off Home.")
    if home.count('class="home-achievement-card reveal"') != 3:
        raise SystemExit("The homepage must show exactly three key achievement cards.")
    if home.count("C08") != 1 or len(re.findall(r"~\s*12|approximately\s+12", home, flags=re.I)) != 1:
        raise SystemExit("Home must mention the node count and C08 recovery once each.")
    if experience.count("C08") != 1 or len(re.findall(r"~\s*12|approximately\s+12", experience, flags=re.I)) != 1:
        raise SystemExit("Experience must mention the node count and C08 recovery once each.")
    for customer_name in ("Orange Egypt", "Telecom Egypt", "Tunisie Telecom"):
        if customer_name in home or customer_name in experience:
            raise SystemExit(f"An individual customer name remains in public content: {customer_name}")
    if "I use Arch btw" not in home:
        raise SystemExit("The exact Arch Linux line must remain on Home.")
    if '<div class="hero-console reveal" aria-label="Interactive technical profile">' not in home:
        raise SystemExit("The Home interactive technical profile console is missing.")
    for focus_tab in (
        'data-focus="core"',
        'data-focus="security"',
        'data-focus="systems"',
    ):
        if focus_tab not in home:
            raise SystemExit(f"The Home profile console is missing its {focus_tab} tab.")
    if 'id="focus-panel"' not in home or 'src="/assets/js/home.js' not in home:
        raise SystemExit("The Home profile console is missing its content panel or interaction script.")
    style_source = (ROOT / "assets/css/style.css").read_text(encoding="utf-8")
    if "grid-template-columns:minmax(0,1fr) minmax(360px,.82fr)" not in style_source:
        raise SystemExit("The desktop Home hero must restore its two-column profile-console layout.")
    if ".hero-console{width:min(620px,100%)" not in style_source:
        raise SystemExit("The responsive Home hero console layout is missing.")
    if experience.count("DUAL DEGREE") != 2:
        raise SystemExit("Both July 2021 B.Sc. cards must be labelled as a dual degree.")

    not_found = (ROOT / "404.html").read_text(encoding="utf-8")
    for route in ("/", "/experience/", "/projects/", "/ctfs/", "/contact/"):
        if f'href="{route}"' not in not_found:
            raise SystemExit(f"The custom 404 page is missing its {route} navigation link.")
    if "Download CV (PDF)" not in home or "Download CV (PDF)" not in not_found:
        raise SystemExit("Direct CV PDF links are missing from the homepage hero/footer or 404 page.")
    site_config = (ROOT / "assets/js/site-config.js").read_text(encoding="utf-8")
    if "noticePeriod" in site_config:
        raise SystemExit("The shared config must no longer publish a notice period.")
    if 'cvPdfPath: "/assets/Hussain_Mohamed_CV.pdf"' not in site_config:
        raise SystemExit("Shared site config must retain the stable public CV asset path.")
    for relative in ("index.html", "contact/index.html"):
        markup = (ROOT / relative).read_text(encoding="utf-8")
        if 'data-site-config="noticePeriod"' in markup or "noticePeriod" in markup:
            raise SystemExit(f"An old notice-period binding remains: {relative}")
        if "Open to discussing opportunities" not in markup:
            raise SystemExit(f"The updated availability wording is missing: {relative}")
        if "OPEN TO WORK" in markup or "Notice period:" in markup or "Notice:" in markup:
            raise SystemExit(f"Old availability or notice-period wording remains: {relative}")
        if 'data-site-config-href="cvPdfPath"' not in markup:
            raise SystemExit(f"CV link is not bound to the shared config: {relative}")

    for relative in ("index.html", "experience/index.html", "contact/index.html"):
        metadata_html = (ROOT / relative).read_text(encoding="utf-8")
        metadata_head = re.search(r"<head>(.*?)</head>", metadata_html, flags=re.S | re.I)
        if not metadata_head:
            raise SystemExit(f"Missing metadata head: {relative}")
        for meta_label, meta_pattern in (
            ("description", r'<meta name="description" content="([^"]+)"'),
            ("og:description", r'<meta property="og:description" content="([^"]+)"'),
            ("twitter:description", r'<meta name="twitter:description" content="([^"]+)"'),
        ):
            meta_match = re.search(meta_pattern, metadata_head.group(1), flags=re.S | re.I)
            if not meta_match:
                raise SystemExit(f"Missing {meta_label} metadata: {relative}")
            if re.search(r"Oct 2024|Mar 2025|career transition", meta_match.group(1), flags=re.I):
                raise SystemExit(f"Career-transition details must not appear in {meta_label}: {relative}")

    # Scan every public HTML page for unfinished editorial placeholders, not only the hero.
    placeholder_patterns = (
        re.compile(
            r"\[\s*(?:TODO|TBD|FIXME|PLACEHOLDER|REPLACE_ME|CHANGE_ME|INSERT_HERE|"
            r"YOUR_(?:NAME|EMAIL|URL))[^\]]*\]"
            r"|\b(?:TODO|TBD|FIXME|REPLACE_ME|CHANGE_ME|INSERT_HERE|"
            r"YOUR_(?:NAME|EMAIL|URL)|TBA|TBC)\b|Lorem(?: ipsum)?",
            re.IGNORECASE,
        ),
        re.compile(r"\bXXX\b"),
    )
    binary_suffixes = {
        ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp",
        ".woff", ".woff2", ".ttf", ".otf", ".zip", ".exe", ".dll", ".bin",
    }
    public_text_files = [
        path for path in ROOT.rglob("*")
        if path.is_file()
        and path.suffix.lower() not in binary_suffixes
        and path.relative_to(ROOT).as_posix() != "scripts/test_portfolio_fallbacks.py"
        and ".git" not in path.parts
    ]
    placeholder_findings: list[str] = []
    for source_path in public_text_files:
        try:
            source_text = source_path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if "\x00" in source_text:
            continue
        if source_path.suffix.lower() == ".html":
            source_text = re.sub(
                r"<script\b.*?</script>|<style\b.*?</style>",
                " ",
                source_text,
                flags=re.S | re.I,
            )
        for pattern in placeholder_patterns:
            match = pattern.search(source_text)
            if match:
                placeholder_findings.append(
                    f"{source_path.relative_to(ROOT)}: {match.group(0)!r}"
                )
                break
    if placeholder_findings:
        raise SystemExit(
            "Unresolved repository placeholders found:\n" + "\n".join(placeholder_findings[:30])
        )

    print(f"No unresolved placeholder markers found across {len(public_text_files)} repository text files.")

    descriptions: dict[str, str] = {}
    titles: dict[str, str] = {}
    required_meta = {
        "description": r'<meta name="description" content="([^"]+)"',
        "og:title": r'<meta property="og:title" content="([^"]+)"',
        "og:description": r'<meta property="og:description" content="([^"]+)"',
        "og:type": r'<meta property="og:type" content="([^"]+)"',
        "og:url": r'<meta property="og:url" content="([^"]+)"',
        "og:image": r'<meta property="og:image" content="([^"]+)"',
        "twitter:card": r'<meta name="twitter:card" content="([^"]+)"',
        "twitter:title": r'<meta name="twitter:title" content="([^"]+)"',
        "twitter:description": r'<meta name="twitter:description" content="([^"]+)"',
        "twitter:image": r'<meta name="twitter:image" content="([^"]+)"',
        "og:image:width": r'<meta property="og:image:width" content="([^"]+)"',
        "og:image:height": r'<meta property="og:image:height" content="([^"]+)"',
    }
    html_pages = [
        path for path in ROOT.rglob("*.html")
        if "scripts/templates" not in path.as_posix()
    ]
    linkedin_hrefs: list[str] = []
    for html_path in html_pages:
        source_html = html_path.read_text(encoding="utf-8")
        if re.search(r"\bnotice\s*period\b|noticePeriod|notice_period", source_html, flags=re.I) or re.search(
            r"\b1\s*month\b", source_html, flags=re.I
        ):
            raise SystemExit(
                f"Retired notice-period wording remains in HTML, metadata or structured data: {html_path.relative_to(ROOT)}"
            )
        primary_nav = re.search(
            r'<nav class="(?:top-nav|kb-top-nav)"[^>]*>(.*?)</nav>',
            source_html,
            flags=re.S | re.I,
        )
        if primary_nav and 'href="/contact/"' not in primary_nav.group(1):
            raise SystemExit(f"Primary navigation is missing Contact: {html_path.relative_to(ROOT)}")
        relative_html = html_path.relative_to(ROOT).as_posix()
        kofi_anchors = re.findall(r'<a[^>]*href="https://ko-fi[.]com/humo8dy"[^>]*>', source_html, flags=re.I)
        for kofi_anchor in kofi_anchors:
            if 'target="_blank"' not in kofi_anchor or 'rel="noopener noreferrer"' not in kofi_anchor:
                raise SystemExit(f"Ko-fi link must open externally with safe rel attributes: {relative_html}")
        if relative_html.startswith("ctfs/") and "index.html" in relative_html and (
            'href="https://ko-fi.com/humo8dy"' not in source_html
            or 'target="_blank"' not in source_html
            or 'rel="noopener noreferrer"' not in source_html
        ):
            raise SystemExit(f"Generated CTF page is missing its external Ko-fi footer link: {relative_html}")
        linkedin_hrefs.extend(
            re.findall(r"""href=["']([^"']*linkedin\.com/in/[^"']*)["']""", source_html, flags=re.I)
        )
        for image_match in re.finditer(r"<img\b([^>]*)>", source_html, flags=re.S | re.I):
            attributes = image_match.group(1)
            alt_match = re.search(r"""\balt=["']([^"']*)["']""", attributes, flags=re.I)
            if alt_match is None:
                raise SystemExit(f"Image is missing an alt attribute: {html_path.relative_to(ROOT)}")
            if not alt_match.group(1).strip() and not re.search(
                r"""(?:aria-hidden=["']true["']|role=["']presentation["'])""",
                attributes,
                flags=re.I,
            ):
                raise SystemExit(f"Non-decorative image has empty alt text: {html_path.relative_to(ROOT)}")
        for anchor_match in re.finditer(r"<a\b([^>]*)>(.*?)</a>", source_html, flags=re.S | re.I):
            attributes, contents = anchor_match.groups()
            if "<svg" not in contents.lower():
                continue
            text_contents = re.sub(r"<svg\b.*?</svg>", "", contents, flags=re.S | re.I)
            text_contents = re.sub(r"<[^>]+>", "", text_contents).strip()
            accessible_name = re.search(r"""(?:aria-label|title)=["'][^"']+["']""", attributes, flags=re.I)
            if not text_contents and not accessible_name:
                raise SystemExit(f"Icon-only link lacks an accessible name: {html_path.relative_to(ROOT)}")
        head = re.search(r"<head>(.*?)</head>", source_html, flags=re.S | re.I)
        if not head:
            raise SystemExit(f"Page has no head metadata block: {html_path.relative_to(ROOT)}")
        title_match = re.search(r"<title>(.*?)</title>", head.group(1), flags=re.S | re.I)
        if not title_match or not title_match.group(1).strip():
            raise SystemExit(f"Missing or empty page title: {html_path.relative_to(ROOT)}")
        title_value = html.unescape(re.sub(r"\s+", " ", title_match.group(1)).strip())
        if title_value in titles:
            raise SystemExit(f"Page titles are not unique: {titles[title_value]} and {html_path.relative_to(ROOT)}")
        titles[title_value] = html_path.relative_to(ROOT).as_posix()
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', head.group(1), flags=re.S | re.I)
        if not canonical or not canonical.group(1).startswith("https://humo8dy.github.io/"):
            raise SystemExit(f"Missing or invalid canonical URL: {html_path.relative_to(ROOT)}")
        og_url = re.search(r'<meta property="og:url" content="([^"]+)"', head.group(1), flags=re.S | re.I)
        if not og_url or og_url.group(1) != canonical.group(1):
            raise SystemExit(f"Canonical URL and og:url do not match: {html_path.relative_to(ROOT)}")
        for name, pattern in required_meta.items():
            match = re.search(pattern, head.group(1), flags=re.S | re.I)
            if not match:
                raise SystemExit(f"Missing {name} metadata: {html_path.relative_to(ROOT)}")
            value = match.group(1).strip()
            if not value:
                raise SystemExit(f"Empty {name} metadata: {html_path.relative_to(ROOT)}")
            if name == "og:image" and value != "https://humo8dy.github.io/assets/images/og-card.png":
                raise SystemExit(f"Unexpected Open Graph image: {html_path.relative_to(ROOT)}")
            if name == "description":
                if value in descriptions:
                    raise SystemExit(
                        f"Meta descriptions are not unique: {descriptions[value]} and {html_path.relative_to(ROOT)}"
                    )
                descriptions[value] = html_path.relative_to(ROOT).as_posix()

    kofi_url = "https://ko-fi.com/humo8dy"
    for relative in ("index.html", "experience/index.html", "projects/index.html", "contact/index.html"):
        footer_page = (ROOT / relative).read_text(encoding="utf-8")
        link_start = footer_page.find('<a class="social-icon-link" href="https://ko-fi.com/humo8dy"')
        link_end = footer_page.find("</a>", link_start) + 4 if link_start >= 0 else -1
        kofi_link = footer_page[link_start:link_end] if link_start >= 0 and link_end >= 4 else ""
        if not kofi_link or 'target="_blank"' not in kofi_link or 'rel="noopener noreferrer"' not in kofi_link:
            raise SystemExit(f"Portfolio footer is missing an accessible external Ko-fi icon: {relative}")
        if 'aria-label="Support on Ko-fi"' not in kofi_link or "<svg" not in kofi_link:
            raise SystemExit(f"Portfolio Ko-fi footer icon is missing its accessible SVG: {relative}")
    ctf_index = (ROOT / "ctfs/index.html").read_text(encoding="utf-8")
    ctf_template = (ROOT / "scripts/templates/ctf-writeup-page.html").read_text(encoding="utf-8")
    for relative, markup in (("ctfs/index.html", ctf_index), ("CTF write-up template", ctf_template)):
        if kofi_url not in markup or 'target="_blank"' not in markup or 'rel="noopener noreferrer"' not in markup:
            raise SystemExit(f"CTF support link is missing or not external: {relative}")
    contact_html = (ROOT / "contact/index.html").read_text(encoding="utf-8")
    if len(re.findall(r'class="contact-social-card"', contact_html)) != 6:
        raise SystemExit("Contact grid must retain its six-card balanced layout.")
    if "Support my work." not in contact_html or "SCCP GT Inspector and CTF knowledge base on Ko-fi." not in contact_html:
        raise SystemExit("Contact is missing the short Ko-fi support explanation.")
    if 'href="https://ko-fi.com/humo8dy" target="_blank" rel="noopener noreferrer" aria-label="Support my open-source tools and CTF write-ups on Ko-fi"' not in contact_html:
        raise SystemExit("Contact Ko-fi CTA must use the exact external target and accessible label.")
    case_study = (ROOT / "case-studies/sccp-gt-inspector/index.html").read_text(encoding="utf-8")
    if "Support future updates." not in case_study or "If SCCP GT Inspector helps with your MTP3/SCCP inspection workflow" not in case_study:
        raise SystemExit("The SCCP case study is missing its contextual Ko-fi support CTA.")
    if 'href="https://ko-fi.com/humo8dy" target="_blank" rel="noopener noreferrer" aria-label="Support SCCP GT Inspector development on Ko-fi"' not in case_study:
        raise SystemExit("SCCP case-study Ko-fi CTA must use the exact external target and accessible label.")
    if "IF THIS WRITE-UP HELPED YOU, YOU CAN" not in ctf_template or "SUPPORT MORE OF THEM ON KO-FI" not in ctf_template:
        raise SystemExit("CTF write-up footer is missing the helpful-reader support sentence.")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    canonical_case = "https://humo8dy.github.io/case-studies/msc-dt-generator/"
    if "<lastmod>2027-01-01</lastmod>" not in sitemap or canonical_case not in sitemap or "https://humo8dy.github.io/case-studies/3g-cell-provisioning/" in sitemap:
        raise SystemExit("Sitemap is missing the MSC DT Generator canonical route or still lists the old route.")
    old_case = (ROOT / "case-studies/3g-cell-provisioning/index.html").read_text(encoding="utf-8")
    if 'http-equiv="refresh" content="0; url=/case-studies/msc-dt-generator/"' not in old_case or f'<link rel="canonical" href="{canonical_case}">' not in old_case:
        raise SystemExit("The former 3G case-study URL is not a clean redirect to the MSC DT Generator canonical route.")
    if 'window.location.replace("/case-studies/msc-dt-generator/")' not in old_case or "case-study-main" in old_case:
        raise SystemExit("The old case-study URL must redirect without retaining a second full case-study copy.")
    msc_case = (ROOT / "case-studies/msc-dt-generator/index.html").read_text(encoding="utf-8")
    if f'<link rel="canonical" href="{canonical_case}">' not in msc_case or "MSC DT Generator" not in msc_case:
        raise SystemExit("The MSC DT Generator case study is missing its canonical metadata or title.")
    if "validation and preview behavior" not in msc_case or "not been independently verified" not in msc_case:
        raise SystemExit("The MSC case study must explicitly bound unverified validation and preview claims.")

    expected_linkedin = "https://www.linkedin.com/in/hussain-mohamed-eg/"
    incorrect_linkedin = sorted({href for href in linkedin_hrefs if href != expected_linkedin})
    if incorrect_linkedin:
        raise SystemExit(f"Unexpected LinkedIn destinations: {incorrect_linkedin}")
    if len(linkedin_hrefs) != 5:
        raise SystemExit(f"Expected five LinkedIn links across the site footer/contact surfaces; found {len(linkedin_hrefs)}.")
    print(
        f"Validated {len(source_ids)} project cards, sequential experience numbering, "
        f"career-transition and dual-degree entries, custom 404 links, metadata for {len(html_pages)} pages, "
        f"{len(linkedin_hrefs)} canonical LinkedIn links, image alt text, and icon-link labels."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
