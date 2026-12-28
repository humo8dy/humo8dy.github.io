#!/usr/bin/env python3
"""Check essential portfolio content remains available without JavaScript."""
from __future__ import annotations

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
    if "Etisalat Tunisia — CS / IMS Support" not in fallback_html or "Etisalat Tunisia — CS / IMS Support" not in data:
        raise SystemExit("Etisalat Tunisia scope is not consistent between fallback and project data.")
    if "project-static-details" not in styles:
        raise SystemExit("Static project details do not have the dedicated fallback styles.")
    if 'src="/assets/js/data.js?' not in page or 'src="/assets/js/projects.js?' not in page:
        raise SystemExit("The interactive project data/controller scripts are not connected.")
    if 'renderProjects("all")' not in controller:
        raise SystemExit("Project filters no longer initialize the interactive project cards.")

    print(f"Validated {len(source_ids)} static project cards, expandable details, metadata and interactive enhancement hooks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
