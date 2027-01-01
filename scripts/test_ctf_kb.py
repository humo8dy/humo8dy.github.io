#!/usr/bin/env python3
"""Structural and rendering regression checks for the CTF Knowledge Base."""
from __future__ import annotations

import html

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


def html_escape_for_test(value: str) -> str:
    import html
    return html.escape(value)

from build_ctf_kb import is_duplicate_title_heading, normalize_writeup_terminology, redact_flags as redact_build_flags, render_markdown
import sync_ctf_sources

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets/data/ctf-manifest.json"
EXPLORER = ROOT / "ctfs/index.html"
WRITEUP_SCRIPT = ROOT / "assets/js/ctf-writeup.js"
EXPLORER_SCRIPT = ROOT / "assets/js/ctf-kb.js"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.toc_targets: list[str] = []
        self.article_text: list[str] = []
        self.article_scripts = 0
        self.article_headings = 0
        self.article_pre = 0
        self.images: list[str] = []
        self.canonical: str | None = None
        self.h1_count = 0
        self._inside_article = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "a" and values.get("data-target-id"):
            self.toc_targets.append(values["data-target-id"])
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href")
        if tag == "h1":
            self.h1_count += 1
        if tag == "article" and values.get("class") and "kb-article" in values["class"].split():
            self._inside_article = True
        if self._inside_article:
            if tag == "script":
                self.article_scripts += 1
            if tag in {"h2", "h3", "h4", "h5", "h6"}:
                self.article_headings += 1
            if tag == "pre":
                self.article_pre += 1
        if tag == "img" and values.get("src"):
            self.images.append(values["src"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._inside_article:
            self._inside_article = False

    def handle_data(self, data: str) -> None:
        if self._inside_article:
            self.article_text.append(data)


def test_markdown_features() -> None:
    # Flag redaction must never consume the opening backticks of a following
    # fenced block when "flag:" is followed by a blank line.
    flag_fence = (
        "The plaintext flag:\n\n"
        "```text\n"
        "flag{example-value}\n"
        "```\n"
    )
    for label, redact in (
        ("source sync", sync_ctf_sources.redact_flags),
        ("static page renderer", redact_build_flags),
    ):
        redacted_flag_fence = redact(flag_fence)
        if redacted_flag_fence.count("```") != 2 or "```text" not in redacted_flag_fence:
            raise SystemExit(f"{label} flag redaction damaged a following Markdown code fence.")
        validate_fenced_code_blocks(redacted_flag_fence, f"{label} flag-redaction fixture")

    source = """# Renderer fixture

## Analysis & output

A paragraph followed immediately by a list:
- first item
  - nested item
- second item

| Field | Value |
| --- | --- |
| Mode | test |

- [ ] unchecked task
- [x] checked task

Inline formula: $x^2$.

```python
print("renderer works")
```

[relative helper](./helper.py)

<script>alert("unsafe")</script>
"""
    entry = {
        "contentPath": "ctfs/content/test/fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/fixture.md",
    }
    rendered, toc, has_math = render_markdown(source, entry)
    required_html = {
        "code block": "<pre",
        "table": "<table",
        "task list": 'type="checkbox"',
        "nested list": "<ul>",
        "relative source link": "https://github.com/humo8dy/CTF/blob/main/Test/helper.py",
        "MathJax marker": "arithmatex",
    }
    for label, needle in required_html.items():
        if needle not in rendered:
            raise SystemExit(f"Markdown renderer fixture is missing {label}.")
    if not has_math:
        raise SystemExit("MathJax detection did not recognize inline math.")
    if "<script" in rendered.lower():
        raise SystemExit("Untrusted script markup survived the HTML sanitizer.")
    if not toc or "renderer-fixture" not in toc:
        raise SystemExit("Markdown renderer fixture did not generate a TOC.")
    if "&amp;amp;" in toc or "Analysis &amp; output" not in toc:
        raise SystemExit("Markdown TOC labels are incorrectly escaped.")


    wpa_fixture = """# WPA3 - SAE (Root-Me)

## Challenge Info

* **Category:** Network / Simultaneous Authentication of Equals
* **Points:** 90
* **File:** \x60ch33.zip\x60

## SAE handshake overview

1. Recover the secret value:
   \x24\x24
   x = y \bmod q
   \x24\x24

* Rotate the value:
  \x24\x24
  r = x \bmod 32
  \x24\x24
"""
    wpa_entry = {
        "title": "WPA3 - SAE",
        "platformLabel": "Root-Me",
        "category": "Network",
        "points": 90,
        "summary": "A unique summary for the WPA3 rendering fixture.",
        "contentPath": "ctfs/content/test/wpa3-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/wpa3-fixture.md",
    }
    wpa_rendered, _, wpa_has_math = render_markdown(wpa_fixture, wpa_entry)
    if 'id="wpa3-sae-root-me"' in wpa_rendered:
        raise SystemExit("The page hero title was duplicated as the first article heading.")
    if "<strong>Category:</strong>" in wpa_rendered or "<strong>Points:</strong>" in wpa_rendered:
        raise SystemExit("Page metadata is duplicated inside the article's Challenge Info section.")
    if "<strong>File:</strong>" not in wpa_rendered:
        raise SystemExit("Unique Challenge Info fields must remain in the article.")
    if not wpa_has_math or "arithmatex" not in wpa_rendered:
        raise SystemExit("Inline math nested inside an ordered-list item was not rendered.")
    if re.search(r"\$\s*<span class=[\"']arithmatex[\"']", wpa_rendered):
        raise SystemExit("List math retained visible outer dollar delimiters.")
    if normalize_writeup_terminology("Writeup") != "Write-up":
        raise SystemExit("Write-up terminology normalization did not run.")
    prefix_metadata_fixture = """# CyberTalents - Sample Challenge Write-up

**Platform:** CyberTalents
**Category:** Threat Hunting
**Points:** 20
**Evidence**: evidence.zip

## Overview

The evidence is unique article content and must remain.
"""
    prefix_metadata_entry = {
        "title": "Sample Challenge",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "points": 20,
        "summary": "A unique summary for the prefix metadata fixture.",
        "contentPath": "ctfs/content/test/prefix-metadata.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/prefix-metadata.md",
    }
    prefix_rendered, _, _ = render_markdown(prefix_metadata_fixture, prefix_metadata_entry)
    for duplicate_label in ("Platform", "Category", "Points"):
        if f"<strong>{duplicate_label}</strong>" in prefix_rendered:
            raise SystemExit(f"Page metadata is duplicated before the first article heading: {duplicate_label}")
    if "<strong>Evidence</strong>" not in prefix_rendered:
        raise SystemExit("Unique prefix evidence metadata should remain in the article.")

    ghosted_metadata_fixture = """# CyberTalents - Threat Hunting: "Ghosted" Writeup

**Author:** Example
**Category:** Threat Hunting / Digital Forensics
**Platform:** CyberTalents
**Artifact Format:** AccessData AD1 Custom Content Image
**Difficulty:** Easy

## 1. Executive Summary

A unique investigation body must remain.
"""
    ghosted_entry = {
        "title": "Ghosted",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "difficulty": "Easy",
        "summary": "A unique Ghosted summary for the metadata fixture.",
        "contentPath": "ctfs/content/test/ghosted-metadata-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/ghosted-metadata-fixture.md",
    }
    ghosted_rendered, _, _ = render_markdown(ghosted_metadata_fixture, ghosted_entry)
    for repeated_label in ("Category:", "Platform:", "Difficulty:"):
        if f"<strong>{repeated_label}</strong>" in ghosted_rendered:
            raise SystemExit(f"Ghosted-style repeated metadata was not removed: {repeated_label}")
    if "<strong>Author:</strong>" not in ghosted_rendered or "<strong>Artifact Format:</strong>" not in ghosted_rendered:
        raise SystemExit("Unique author and artifact-format metadata must remain in the article.")
    if "CyberTalents - Threat Hunting" in ghosted_rendered:
        raise SystemExit("The platform-prefixed Ghosted title remained in the article.")

    overview_metadata_fixture = """# Drop Challenge

## Challenge Overview

* **Platform:** CyberTalents Labs
* **Challenge:** Drop
* **Category:** Machines / Drupal
* **Difficulty Level:** Medium
* **Points:** 100
* **Vulnerability:** CVE-2018-7600
"""
    overview_metadata_entry = {
        "title": "Drop",
        "platformLabel": "CyberTalents",
        "category": "Machines",
        "difficulty": "Medium",
        "points": 100,
        "summary": "A unique Drop summary for the metadata fixture.",
        "contentPath": "ctfs/content/test/drop-metadata-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/drop-metadata-fixture.md",
    }
    overview_rendered, _, _ = render_markdown(overview_metadata_fixture, overview_metadata_entry)
    for repeated_label in ("Platform:", "Category:", "Difficulty Level:", "Points:"):
        if f"<strong>{repeated_label}</strong>" in overview_rendered:
            raise SystemExit(f"Overview-style repeated metadata was not removed: {repeated_label}")
    if "<strong>Challenge:</strong>" not in overview_rendered or "<strong>Vulnerability:</strong>" not in overview_rendered:
        raise SystemExit("Unique challenge-name and vulnerability fields must remain in the overview.")

    duplicate_heading_cases = [
        (
            "CyberTalents - Fisherman CTF Write-up",
            {"title": "fisherman", "platformLabel": "CyberTalents", "category": "Digital Forensics"},
        ),
        (
            'CyberTalents: "D00r" Malware Reverse Engineering Write-up',
            {"title": "D00r", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            "Write-up: CyberTalents Reverse Engineering - r0t4t0r",
            {"title": "r0t4t0r", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            'CyberTalents - Threat Hunting: "Ghosted" Write-up',
            {"title": "Ghosted", "platformLabel": "CyberTalents", "category": "Threat Hunting"},
        ),
        (
            "CyberTalents — Ghosted (Threat Hunting / Easy) Writeup",
            {"title": "Ghosted", "platformLabel": "CyberTalents", "category": "Threat Hunting", "difficulty": "Easy"},
        ),
        (
            "Root-Me - Network Write-up",
            {"title": "Network", "platformLabel": "Root-Me", "category": "Network"},
        ),
        (
            "CAPTCHA Engineering — Threat Hunting Write-up",
            {"title": "CAPTCHA Engineering", "platformLabel": "CyberTalents", "category": "Threat Hunting"},
        ),
        (
            "Ezez Keygen — Full Challenge Write-up",
            {"title": "Ezez Keygen", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            "Black Inc. — CyberTalents Web Security Write-up",
            {"title": "Black Inc.", "platformLabel": "CyberTalents", "category": "Web"},
        ),
        (
            "PNG - EMD (exploiting modification direction)",
            {"title": "PNG - EMD", "platformLabel": "Root-Me", "category": "Steganography"},
        ),
    ]
    for duplicate_heading, duplicate_entry in duplicate_heading_cases:
        if not is_duplicate_title_heading(duplicate_heading, duplicate_entry):
            raise SystemExit(f"Platform-prefixed duplicate title was not recognized: {duplicate_heading}")
    if is_duplicate_title_heading("Challenge Overview", {"title": "Fisherman", "platformLabel": "CyberTalents", "category": "Digital Forensics"}):
        raise SystemExit("A genuine article section heading was incorrectly classified as a duplicate title.")


    summary_fixture = """# Summary Fixture

A short summary sentence that also appears in the page hero.

## Details

This writeup documents the investigation.
"""
    summary_entry = {
        "title": "Summary Fixture",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "summary": "A short summary sentence that also appears in the page hero.",
        "contentPath": "ctfs/content/test/summary-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/summary-fixture.md",
    }
    summary_rendered, _, _ = render_markdown(summary_fixture, summary_entry)
    if "A short summary sentence" in summary_rendered:
        raise SystemExit("A summary repeated between the hero and article was not removed.")
    if "This write-up documents the investigation." not in summary_rendered:
        raise SystemExit("Visible Writeup terminology was not standardized in article prose.")
    inline_code = chr(96) + "writeup.md" + chr(96)
    original = "The " + inline_code + " source stays unchanged."
    if normalize_writeup_terminology(original) != original:
        raise SystemExit("Terminology normalization changed a source filename inside inline code.")



def validate_fenced_code_blocks(source: str, label: str) -> None:
    """Fail fast when Markdown contains an unclosed or malformed fenced block."""
    open_marker: str | None = None
    open_length = 0
    open_line = 0

    for line_number, line in enumerate(source.splitlines(), start=1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if not marker:
            continue

        fence = marker.group(1)
        remainder = marker.group(2)
        if open_marker is None:
            open_marker = fence[0]
            open_length = len(fence)
            open_line = line_number
            continue

        closing = re.fullmatch(r" {0,3}(" + re.escape(open_marker) + r"{"+str(open_length)+r",})[ \\t]*", line)
        if closing:
            open_marker = None
            open_length = 0
            open_line = 0

    if open_marker is not None:
        raise SystemExit(
            f"Unclosed Markdown code fence in {label}; opened on line {open_line}."
        )



def test_literal_dollar_code_rendering() -> None:
    source = """# Literal dollar rendering fixture

The MFT name is `$MFT` and the profile variable is `$env:USERPROFILE`.

| Kind | Literal example |
| --- | --- |
| Environment | `$env:USERPROFILE` |

- The current pipeline object is `$_`.
- The home variable is `$HOME`.

```powershell
$base64Url = "$env:USERPROFILE"
$decodedUrl = $base64Url
Write-Host $decodedUrl
```

The recovered element is $PWE = a + b$.
A literal price can be written as \\$5.
A regex anchor remains `^PowerShell#!/usr/bin/env python3
"""Structural and rendering regression checks for the CTF Knowledge Base."""
from __future__ import annotations

import html

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


def html_escape_for_test(value: str) -> str:
    import html
    return html.escape(value)

from build_ctf_kb import is_duplicate_title_heading, normalize_writeup_terminology, redact_flags as redact_build_flags, render_markdown
import sync_ctf_sources

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets/data/ctf-manifest.json"
EXPLORER = ROOT / "ctfs/index.html"
WRITEUP_SCRIPT = ROOT / "assets/js/ctf-writeup.js"
EXPLORER_SCRIPT = ROOT / "assets/js/ctf-kb.js"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.toc_targets: list[str] = []
        self.article_text: list[str] = []
        self.article_scripts = 0
        self.article_headings = 0
        self.article_pre = 0
        self.images: list[str] = []
        self.canonical: str | None = None
        self.h1_count = 0
        self._inside_article = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "a" and values.get("data-target-id"):
            self.toc_targets.append(values["data-target-id"])
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href")
        if tag == "h1":
            self.h1_count += 1
        if tag == "article" and values.get("class") and "kb-article" in values["class"].split():
            self._inside_article = True
        if self._inside_article:
            if tag == "script":
                self.article_scripts += 1
            if tag in {"h2", "h3", "h4", "h5", "h6"}:
                self.article_headings += 1
            if tag == "pre":
                self.article_pre += 1
        if tag == "img" and values.get("src"):
            self.images.append(values["src"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._inside_article:
            self._inside_article = False

    def handle_data(self, data: str) -> None:
        if self._inside_article:
            self.article_text.append(data)


def test_markdown_features() -> None:
    # Flag redaction must never consume the opening backticks of a following
    # fenced block when "flag:" is followed by a blank line.
    flag_fence = (
        "The plaintext flag:\n\n"
        "```text\n"
        "flag{example-value}\n"
        "```\n"
    )
    for label, redact in (
        ("source sync", sync_ctf_sources.redact_flags),
        ("static page renderer", redact_build_flags),
    ):
        redacted_flag_fence = redact(flag_fence)
        if redacted_flag_fence.count("```") != 2 or "```text" not in redacted_flag_fence:
            raise SystemExit(f"{label} flag redaction damaged a following Markdown code fence.")
        validate_fenced_code_blocks(redacted_flag_fence, f"{label} flag-redaction fixture")

    source = """# Renderer fixture

## Analysis & output

A paragraph followed immediately by a list:
- first item
  - nested item
- second item

| Field | Value |
| --- | --- |
| Mode | test |

- [ ] unchecked task
- [x] checked task

Inline formula: $x^2$.

```python
print("renderer works")
```

[relative helper](./helper.py)

<script>alert("unsafe")</script>
"""
    entry = {
        "contentPath": "ctfs/content/test/fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/fixture.md",
    }
    rendered, toc, has_math = render_markdown(source, entry)
    required_html = {
        "code block": "<pre",
        "table": "<table",
        "task list": 'type="checkbox"',
        "nested list": "<ul>",
        "relative source link": "https://github.com/humo8dy/CTF/blob/main/Test/helper.py",
        "MathJax marker": "arithmatex",
    }
    for label, needle in required_html.items():
        if needle not in rendered:
            raise SystemExit(f"Markdown renderer fixture is missing {label}.")
    if not has_math:
        raise SystemExit("MathJax detection did not recognize inline math.")
    if "<script" in rendered.lower():
        raise SystemExit("Untrusted script markup survived the HTML sanitizer.")
    if not toc or "renderer-fixture" not in toc:
        raise SystemExit("Markdown renderer fixture did not generate a TOC.")
    if "&amp;amp;" in toc or "Analysis &amp; output" not in toc:
        raise SystemExit("Markdown TOC labels are incorrectly escaped.")


    wpa_fixture = """# WPA3 - SAE (Root-Me)

## Challenge Info

* **Category:** Network / Simultaneous Authentication of Equals
* **Points:** 90
* **File:** \x60ch33.zip\x60

## SAE handshake overview

1. Recover the secret value:
   \x24\x24
   x = y \bmod q
   \x24\x24

* Rotate the value:
  \x24\x24
  r = x \bmod 32
  \x24\x24
"""
    wpa_entry = {
        "title": "WPA3 - SAE",
        "platformLabel": "Root-Me",
        "category": "Network",
        "points": 90,
        "summary": "A unique summary for the WPA3 rendering fixture.",
        "contentPath": "ctfs/content/test/wpa3-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/wpa3-fixture.md",
    }
    wpa_rendered, _, wpa_has_math = render_markdown(wpa_fixture, wpa_entry)
    if 'id="wpa3-sae-root-me"' in wpa_rendered:
        raise SystemExit("The page hero title was duplicated as the first article heading.")
    if "<strong>Category:</strong>" in wpa_rendered or "<strong>Points:</strong>" in wpa_rendered:
        raise SystemExit("Page metadata is duplicated inside the article's Challenge Info section.")
    if "<strong>File:</strong>" not in wpa_rendered:
        raise SystemExit("Unique Challenge Info fields must remain in the article.")
    if not wpa_has_math or "arithmatex" not in wpa_rendered:
        raise SystemExit("Inline math nested inside an ordered-list item was not rendered.")
    if re.search(r"\$\s*<span class=[\"']arithmatex[\"']", wpa_rendered):
        raise SystemExit("List math retained visible outer dollar delimiters.")
    if normalize_writeup_terminology("Writeup") != "Write-up":
        raise SystemExit("Write-up terminology normalization did not run.")
    prefix_metadata_fixture = """# CyberTalents - Sample Challenge Write-up

**Platform:** CyberTalents
**Category:** Threat Hunting
**Points:** 20
**Evidence**: evidence.zip

## Overview

The evidence is unique article content and must remain.
"""
    prefix_metadata_entry = {
        "title": "Sample Challenge",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "points": 20,
        "summary": "A unique summary for the prefix metadata fixture.",
        "contentPath": "ctfs/content/test/prefix-metadata.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/prefix-metadata.md",
    }
    prefix_rendered, _, _ = render_markdown(prefix_metadata_fixture, prefix_metadata_entry)
    for duplicate_label in ("Platform", "Category", "Points"):
        if f"<strong>{duplicate_label}</strong>" in prefix_rendered:
            raise SystemExit(f"Page metadata is duplicated before the first article heading: {duplicate_label}")
    if "<strong>Evidence</strong>" not in prefix_rendered:
        raise SystemExit("Unique prefix evidence metadata should remain in the article.")

    ghosted_metadata_fixture = """# CyberTalents - Threat Hunting: "Ghosted" Writeup

**Author:** Example
**Category:** Threat Hunting / Digital Forensics
**Platform:** CyberTalents
**Artifact Format:** AccessData AD1 Custom Content Image
**Difficulty:** Easy

## 1. Executive Summary

A unique investigation body must remain.
"""
    ghosted_entry = {
        "title": "Ghosted",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "difficulty": "Easy",
        "summary": "A unique Ghosted summary for the metadata fixture.",
        "contentPath": "ctfs/content/test/ghosted-metadata-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/ghosted-metadata-fixture.md",
    }
    ghosted_rendered, _, _ = render_markdown(ghosted_metadata_fixture, ghosted_entry)
    for repeated_label in ("Category:", "Platform:", "Difficulty:"):
        if f"<strong>{repeated_label}</strong>" in ghosted_rendered:
            raise SystemExit(f"Ghosted-style repeated metadata was not removed: {repeated_label}")
    if "<strong>Author:</strong>" not in ghosted_rendered or "<strong>Artifact Format:</strong>" not in ghosted_rendered:
        raise SystemExit("Unique author and artifact-format metadata must remain in the article.")
    if "CyberTalents - Threat Hunting" in ghosted_rendered:
        raise SystemExit("The platform-prefixed Ghosted title remained in the article.")

    overview_metadata_fixture = """# Drop Challenge

## Challenge Overview

* **Platform:** CyberTalents Labs
* **Challenge:** Drop
* **Category:** Machines / Drupal
* **Difficulty Level:** Medium
* **Points:** 100
* **Vulnerability:** CVE-2018-7600
"""
    overview_metadata_entry = {
        "title": "Drop",
        "platformLabel": "CyberTalents",
        "category": "Machines",
        "difficulty": "Medium",
        "points": 100,
        "summary": "A unique Drop summary for the metadata fixture.",
        "contentPath": "ctfs/content/test/drop-metadata-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/drop-metadata-fixture.md",
    }
    overview_rendered, _, _ = render_markdown(overview_metadata_fixture, overview_metadata_entry)
    for repeated_label in ("Platform:", "Category:", "Difficulty Level:", "Points:"):
        if f"<strong>{repeated_label}</strong>" in overview_rendered:
            raise SystemExit(f"Overview-style repeated metadata was not removed: {repeated_label}")
    if "<strong>Challenge:</strong>" not in overview_rendered or "<strong>Vulnerability:</strong>" not in overview_rendered:
        raise SystemExit("Unique challenge-name and vulnerability fields must remain in the overview.")

    duplicate_heading_cases = [
        (
            "CyberTalents - Fisherman CTF Write-up",
            {"title": "fisherman", "platformLabel": "CyberTalents", "category": "Digital Forensics"},
        ),
        (
            'CyberTalents: "D00r" Malware Reverse Engineering Write-up',
            {"title": "D00r", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            "Write-up: CyberTalents Reverse Engineering - r0t4t0r",
            {"title": "r0t4t0r", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            'CyberTalents - Threat Hunting: "Ghosted" Write-up',
            {"title": "Ghosted", "platformLabel": "CyberTalents", "category": "Threat Hunting"},
        ),
        (
            "CyberTalents — Ghosted (Threat Hunting / Easy) Writeup",
            {"title": "Ghosted", "platformLabel": "CyberTalents", "category": "Threat Hunting", "difficulty": "Easy"},
        ),
        (
            "Root-Me - Network Write-up",
            {"title": "Network", "platformLabel": "Root-Me", "category": "Network"},
        ),
        (
            "CAPTCHA Engineering — Threat Hunting Write-up",
            {"title": "CAPTCHA Engineering", "platformLabel": "CyberTalents", "category": "Threat Hunting"},
        ),
        (
            "Ezez Keygen — Full Challenge Write-up",
            {"title": "Ezez Keygen", "platformLabel": "CyberTalents", "category": "Malware Reverse Engineering"},
        ),
        (
            "Black Inc. — CyberTalents Web Security Write-up",
            {"title": "Black Inc.", "platformLabel": "CyberTalents", "category": "Web"},
        ),
        (
            "PNG - EMD (exploiting modification direction)",
            {"title": "PNG - EMD", "platformLabel": "Root-Me", "category": "Steganography"},
        ),
    ]
    for duplicate_heading, duplicate_entry in duplicate_heading_cases:
        if not is_duplicate_title_heading(duplicate_heading, duplicate_entry):
            raise SystemExit(f"Platform-prefixed duplicate title was not recognized: {duplicate_heading}")
    if is_duplicate_title_heading("Challenge Overview", {"title": "Fisherman", "platformLabel": "CyberTalents", "category": "Digital Forensics"}):
        raise SystemExit("A genuine article section heading was incorrectly classified as a duplicate title.")


    summary_fixture = """# Summary Fixture

A short summary sentence that also appears in the page hero.

## Details

This writeup documents the investigation.
"""
    summary_entry = {
        "title": "Summary Fixture",
        "platformLabel": "CyberTalents",
        "category": "Threat Hunting",
        "summary": "A short summary sentence that also appears in the page hero.",
        "contentPath": "ctfs/content/test/summary-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/summary-fixture.md",
    }
    summary_rendered, _, _ = render_markdown(summary_fixture, summary_entry)
    if "A short summary sentence" in summary_rendered:
        raise SystemExit("A summary repeated between the hero and article was not removed.")
    if "This write-up documents the investigation." not in summary_rendered:
        raise SystemExit("Visible Writeup terminology was not standardized in article prose.")
    inline_code = chr(96) + "writeup.md" + chr(96)
    original = "The " + inline_code + " source stays unchanged."
    if normalize_writeup_terminology(original) != original:
        raise SystemExit("Terminology normalization changed a source filename inside inline code.")



def validate_fenced_code_blocks(source: str, label: str) -> None:
    """Fail fast when Markdown contains an unclosed or malformed fenced block."""
    open_marker: str | None = None
    open_length = 0
    open_line = 0

    for line_number, line in enumerate(source.splitlines(), start=1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if not marker:
            continue

        fence = marker.group(1)
        remainder = marker.group(2)
        if open_marker is None:
            open_marker = fence[0]
            open_length = len(fence)
            open_line = line_number
            continue

        closing = re.fullmatch(r" {0,3}(" + re.escape(open_marker) + r"{"+str(open_length)+r",})[ \\t]*", line)
        if closing:
            open_marker = None
            open_length = 0
            open_line = 0

    if open_marker is not None:
        raise SystemExit(
            f"Unclosed Markdown code fence in {label}; opened on line {open_line}."
        )

.
"""
    entry = {
        "contentPath": "ctfs/content/test/literal-dollar-fixture.md",
        "rawMarkdownUrl": "https://raw.githubusercontent.com/humo8dy/CTF/main/Test/literal-dollar-fixture.md",
    }
    rendered, _, has_math = render_markdown(source, entry)
    for literal in (
        "<code>$MFT</code>",
        "<code>$env:USERPROFILE</code>",
        "<code>$_</code>",
        "<code>$HOME</code>",
        "<code>^PowerShell$</code>",
    ):
        if literal not in rendered:
            raise SystemExit(f"Literal dollar fixture lost inline code: {literal}")
    pre_blocks = re.findall(r"<pre\b[^>]*>(.*?)</pre>", rendered, flags=re.S)
    code_text = html.unescape(re.sub(r"<[^>]+>", "", "\n".join(pre_blocks)))
    for variable in ("$base64Url", "$decodedUrl", "$env:USERPROFILE"):
        if variable not in code_text:
            raise SystemExit(f"Fenced PowerShell code lost its leading dollar: {variable}")
    math_spans = re.findall(
        r'<span class=["\']arithmatex["\'][^>]*>(.*?)</span>',
        rendered,
        flags=re.S,
    )
    math_text = " ".join(html.unescape(span) for span in math_spans)
    if "PWE" not in math_text or not has_math:
        raise SystemExit("The legitimate PWE math fixture was not rendered.")
    for literal in ("$base64Url", "$decodedUrl", "$env:USERPROFILE", "$MFT", "$HOME"):
        if literal in math_text:
            raise SystemExit(f"A literal code variable was parsed as math: {literal}")
    plain_text = html.unescape(re.sub(r"<[^>]+>", " ", rendered))
    if "$5" not in plain_text:
        raise SystemExit("An escaped literal currency dollar was not preserved.")

def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    writeups = manifest.get("writeups", [])
    if not writeups:
        raise SystemExit("No write-ups found in manifest.")

    explorer_html = EXPLORER.read_text(encoding="utf-8")
    inline = re.search(
        r'<script id="kb-inline-manifest" type="application/json">(.*?)</script>',
        explorer_html,
        flags=re.S,
    )
    if not inline:
        raise SystemExit("The CTF explorer does not contain its inline manifest.")
    inline_manifest = json.loads(inline.group(1))
    if inline_manifest != manifest:
        raise SystemExit("The CTF explorer inline manifest is out of sync.")
    static_cards = re.findall(r'<a class="kb-result" href="([^"]+)">', explorer_html)
    if len(static_cards) != len(writeups):
        raise SystemExit(f"Expected {len(writeups)} static CTF cards; found {len(static_cards)}.")
    card_html_by_route = {}
    for card_html in re.findall(r'<a class="kb-result"[^>]*>.*?</a>', explorer_html, flags=re.S):
        href = re.search(r'<a class="kb-result" href="([^"]+)"', card_html)
        if not href:
            raise SystemExit("A static CTF card is missing its route.")
        route = html.unescape(href.group(1))
        card_html_by_route[route] = card_html
        chip_labels = [
            html.unescape(label).strip().casefold()
            for label in re.findall(r'<span class="kb-chip(?:\s+[^"]+)?">([^<]*)</span>', card_html)
        ]
        if len(chip_labels) != len(set(chip_labels)):
            raise SystemExit(f"Static CTF card contains duplicate metadata chips: {route}")

    for entry in writeups:
        card_html = card_html_by_route.get(entry["route"], "")
        actual_tools = [
            html.unescape(tool).strip().casefold()
            for tool in re.findall(r'<span class="kb-chip kb-chip-tool">([^<]*)</span>', card_html)
        ]
        expected_tools = list(dict.fromkeys(
            str(tool).strip().casefold()
            for tool in (entry.get("tools") or [])
            if str(tool).strip()
        ))[:2]
        if actual_tools != expected_tools:
            raise SystemExit(f"Static CTF card tool chips are stale: {entry['id']}")
    for entry in writeups:
        if entry["route"] not in static_cards:
            raise SystemExit(f"Static CTF card is missing: {entry['id']}")
        if entry.get("summary") and html_escape_for_test(entry["summary"]) not in explorer_html:
            raise SystemExit(f"Static CTF card summary is stale: {entry['id']}")
    if "<base " in explorer_html.lower():
        raise SystemExit("The CTF explorer must not use a root base URL.")

    seen_ids: set[str] = set()
    seen_routes: set[str] = set()
    platform_by_route = {
        entry["route"]: str(entry.get("platformLabel") or entry.get("platform") or "").casefold()
        for entry in writeups
    }
    for entry in writeups:
        if entry["id"] in seen_ids:
            raise SystemExit(f"Duplicate id: {entry['id']}")
        if entry["route"] in seen_routes:
            raise SystemExit(f"Duplicate route: {entry['route']}")
        seen_ids.add(entry["id"])
        seen_routes.add(entry["route"])

        page_path = ROOT / entry["route"].lstrip("/") / "index.html"
        source_path = ROOT / entry["contentPath"]
        if not page_path.is_file() or not source_path.is_file():
            raise SystemExit(f"Missing generated page or Markdown source: {entry['id']}")
        page = page_path.read_text(encoding="utf-8")
        source = source_path.read_text(encoding="utf-8")
        validate_fenced_code_blocks(source, entry["contentPath"])

        if entry.get("slug") in {"safe-stage-2-retrieval-script", "powershell-event-log-hunter"}:
            if not re.search(r"(?m)^```powershell\s*$", source):
                raise SystemExit(f"PowerShell script is not fenced as code: {entry['contentPath']}")
            if entry["slug"] == "safe-stage-2-retrieval-script":
                expected_variables = ("$base64Url", "$decodedUrl")
            else:
                expected_variables = (
                    "$logPath", "$env:USERPROFILE", "$_.Id", "$_.Message",
                    "$($_.TimeCreated)", "$($_.Id)",
                )
            code_blocks = re.findall(r"<pre\b[^>]*>(.*?)</pre>", page, flags=re.S)
            code_text = html.unescape(re.sub(r"<[^>]+>", "", "\n".join(code_blocks)))
            missing_variables = [value for value in expected_variables if value not in code_text]
            if missing_variables:
                raise SystemExit(
                    f"PowerShell variables lost their leading dollar in {entry['contentPath']}: "
                    + ", ".join(missing_variables)
                )
            math_spans_for_variables = re.findall(
                r'<span class=["\']arithmatex["\'][^>]*>(.*?)</span>',
                page,
                flags=re.S,
            )
            math_text_for_variables = " ".join(
                html.unescape(value) for value in math_spans_for_variables
            )
            if any(value in math_text_for_variables for value in expected_variables):
                raise SystemExit(
                    f"PowerShell variables were parsed as math in {entry['contentPath']}"
                )

        if entry["id"] == "cybertalents-sky-fall":
            if len(re.findall(r"^#\s+", source, flags=re.M)) != 1:
                raise SystemExit("Sky Fall source must contain exactly one top-level article title.")
            if len(re.findall(r"^## Challenge Overview\s*$", source, flags=re.M)) != 1:
                raise SystemExit("Sky Fall source must not repeat its Challenge Overview section.")
            if "* \x60FlagFall\x60#" in source:
                raise SystemExit("Sky Fall source contains a concatenated duplicate article boundary.")
        if entry["id"] == "root-me-ftp-authentication":
            if re.search(r"(?i)cdts3500|SFLAN1|SF05SAF", source + page):
                raise SystemExit("Root-Me FTP credentials must stay redacted in source and rendered HTML.")
            if "   * **Hex:**" in source or "   * **ASCII:**" in source or "* <strong>Hex:</strong>" in page:
                raise SystemExit("Root-Me FTP trace details contain malformed nested Markdown list items.")
            if "[REDACTED_PASSWORD]" not in source or "[REDACTED_PASSWORD]" not in page:
                raise SystemExit("Root-Me FTP must use the standard redacted-password placeholder.")
            if "USER [REDACTED_USERNAME]" not in source or "230 [REDACTED_USERNAME] logged on." not in source:
                raise SystemExit("Root-Me FTP username and server-response redactions must use [REDACTED_USERNAME].")
            if "USER [REDACTED_PASSWORD]" in source or "230 [REDACTED_PASSWORD] logged on." in source:
                raise SystemExit("Root-Me FTP username redactions must not be labelled as passwords.")
            for incomplete in (
                "the challenge specifically asks for the **FTP** password.",
                "Credential-bearing endpoint details are omitted.",
            ):
                if incomplete in source + page:
                    raise SystemExit("Root-Me FTP still contains the clipped redaction wording.")
            if "Its credentials are redacted because they are unrelated to the FTP authentication question." not in source:
                raise SystemExit("Root-Me FTP decoy explanation is not complete and grammatical.")
            if "I filtered the capture to the FTP control session and omitted endpoint details that could expose authentication data." not in source:
                raise SystemExit("Root-Me FTP endpoint explanation is not complete and grammatical.")
            code_sample = re.search(r"\x60\x60\x60python\s*(.*?)\x60\x60\x60", source, flags=re.S)
            code_records = re.findall(r'"Record (\d+)"', code_sample.group(1) if code_sample else "")
            if code_records != ["9"]:
                raise SystemExit(f"Root-Me FTP verification must exclude credential-bearing records: {code_records}")
        if entry["id"] == "cybertalents-captcha-engineering":
            if "strongly indicated that the victim did not type" in source + page:
                raise SystemExit("CAPTCHA Engineering still overstates what the missing PSReadLine folder proves.")
            if "This absence alone did not identify where the command was entered" not in source:
                raise SystemExit("CAPTCHA Engineering must distinguish missing PSReadLine history from RunMRU evidence.")
            if "   * **File** ->" in source or "* <strong>File</strong> -&gt;" in page:
                raise SystemExit("CAPTCHA Engineering still has a raw asterisk before the FTK Imager menu path.")
            if "   - **File** -> **Add Evidence Item**" not in source:
                raise SystemExit("CAPTCHA Engineering FTK Imager menu path is not formatted as a nested list item.")
        hero_title = re.search(r'<h1 id="kb-writeup-title">(.+?)</h1>', page, flags=re.S)
        article = re.search(
            r'<div class="kb-markdown" id="kb-markdown">(.*?)<div class="kb-article-end">',
            page,
            flags=re.S,
        )
        first_heading = re.search(r"<h[2-6]\b[^>]*>(.*?)</h[2-6]>", article.group(1), flags=re.S) if article else None
        if article:
            hero_meta = {
                label.strip().casefold(): re.sub(
                    r"\s+", " ", html.unescape(value).strip()
                ).casefold()
                for label, value in re.findall(
                    r'<span class="kb-meta-item"><strong>([^<]+)</strong>(.*?)</span>',
                    page,
                    flags=re.S,
                )
            }
            repeated_metadata = []
            metadata_pattern = re.compile(
                r"<(?:p|li)\b[^>]*>\s*<strong>([^<]+)</strong>\s*(.*?)</(?:p|li)>",
                flags=re.S | re.I,
            )
            for label, value in metadata_pattern.findall(article.group(1)):
                key = html.unescape(re.sub(r"<[^>]+>", "", label)).strip().rstrip(":").casefold()
                key = {
                    "difficulty level": "difficulty",
                    "platform name": "platform",
                    "challenge category": "category",
                }.get(key, key)
                expected = hero_meta.get(key)
                actual = re.sub(
                    r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value)).strip()
                ).casefold()
                if not expected:
                    continue
                suffix = actual[len(expected):] if actual.startswith(expected) else ""
                if actual == expected or (
                    suffix and (suffix[0].isspace() or suffix[0] in {"/", "—", "–", "-", "(", ":"})
                ):
                    repeated_metadata.append(key)
            if repeated_metadata:
                labels = ", ".join(sorted(set(repeated_metadata)))
                raise SystemExit(f"Repeated hero metadata in {page_path}: {labels}")

            hero_summary = re.search(
                r'<p class="kb-writeup-summary" id="kb-writeup-summary">(.*?)</p>',
                page,
                flags=re.S,
            )
            first_article_paragraph = re.search(r"<p\b[^>]*>(.*?)</p>", article.group(1), flags=re.S)
            if hero_summary and first_article_paragraph:
                summary_text = re.sub(
                    r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", hero_summary.group(1))).strip()
                ).casefold()
                paragraph_text = re.sub(
                    r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", first_article_paragraph.group(1))).strip()
                ).casefold()
                if summary_text and summary_text == paragraph_text:
                    raise SystemExit(f"Hero description is duplicated in the article: {page_path}")

            visible_article = re.sub(
                r"<(?:pre|code)\b[^>]*>.*?</(?:pre|code)>",
                " ",
                article.group(1),
                flags=re.S | re.I,
            )
            visible_article = html.unescape(re.sub(r"<[^>]+>", " ", visible_article))
            if re.search(r"\bwriteups?\b", visible_article, flags=re.I):
                raise SystemExit(f"Legacy Writeup terminology remains visible in {page_path}")
        if hero_title and first_heading:
            heading_text = html.unescape(re.sub(r"<[^>]+>", "", first_heading.group(1))).strip()
            if is_duplicate_title_heading(heading_text, entry):
                raise SystemExit(f"Duplicate hero/article title in {page_path}: {heading_text}")
        if entry["id"] == "root-me-wpa3-sae":
            if article and re.search(r"\$\s*<span class=[\"']arithmatex[\"']", article.group(1)):
                raise SystemExit("WPA3-SAE still exposes literal dollar math delimiters.")
            if article and (
                "<strong>Category:</strong>" in article.group(1)
                or "<strong>Points:</strong>" in article.group(1)
            ):
                raise SystemExit("WPA3-SAE repeats category/points metadata already shown in its hero.")
        if re.search(r"\$\s*<span class=[\"\']arithmatex[\"\']", page):
            raise SystemExit(f"List-contained math retained literal dollar delimiters: {page_path}")
        math_spans = re.findall(
            r'<span class=["\']arithmatex["\'][^>]*>(.*?)</span>',
            page,
            flags=re.S,
        )
        if any("$" in html.unescape(math_span) for math_span in math_spans):
            raise SystemExit(f"Literal dollar delimiters remain inside math output: {page_path}")
        if "{{WRITEUP_" in page:
            raise SystemExit(f"Unresolved template placeholder: {page_path}")
        if "Loading the write-up" in page or "Open the source Markdown" in page:
            raise SystemExit(f"Write-up is not statically rendered: {page_path}")
        if "/assets/js/ctf-kb.js" in page or "contentPath" in page:
            raise SystemExit(f"Write-up still depends on client-side Markdown loading: {page_path}")
        inspector = PageInspector()
        inspector.feed(page)
        if inspector.h1_count != 1:
            raise SystemExit(f"Expected one page H1 in {page_path}; found {inspector.h1_count}")
        if inspector.canonical != "https://humo8dy.github.io" + entry["route"]:
            raise SystemExit(f"Missing or incorrect canonical URL: {page_path}")
        if not inspector.article_text or not "".join(inspector.article_text).strip():
            raise SystemExit(f"Empty article body: {page_path}")
        if not inspector.article_headings:
            raise SystemExit(f"No rendered article headings: {page_path}")
        if inspector.article_scripts:
            raise SystemExit(f"Script element found inside article body: {page_path}")
        if re.search(r"(?m)^\s*(?:```|~~~)", source) and inspector.article_pre == 0:
            raise SystemExit(f"Fenced code blocks were not rendered: {page_path}")
        missing_targets = sorted(set(inspector.toc_targets) - inspector.ids)
        if missing_targets:
            raise SystemExit(f"Broken TOC targets in {page_path}: {missing_targets}")
        if len(inspector.toc_targets) != len(set(inspector.toc_targets)):
            raise SystemExit(f"Duplicate TOC targets in {page_path}")
        navigation = re.search(r'<div class="kb-prev-next"[^>]*>(.*?)</div>', page, flags=re.S)
        if navigation:
            for href in re.findall(r'<a href="([^"]+)"', navigation.group(1)):
                destination_platform = platform_by_route.get(href)
                current_platform = platform_by_route[entry["route"]]
                if destination_platform and destination_platform != current_platform:
                    raise SystemExit(f"Cross-platform previous/next link in {page_path}: {href}")
        for image in inspector.images:
            parsed = urlsplit(image)
            if parsed.scheme or parsed.netloc:
                continue
            if image.startswith("/"):
                local_image = ROOT / unquote(parsed.path.lstrip("/"))
                if not local_image.is_file():
                    raise SystemExit(f"Broken local image in {page_path}: {image}")

    writeup_script = WRITEUP_SCRIPT.read_text(encoding="utf-8")
    for required in ("event.preventDefault()", "scrollIntoView", "data-target-id", "replaceState", "is-active"):
        if required not in writeup_script:
            raise SystemExit(f"Missing TOC behavior in ctf-writeup.js: {required}")
    explorer_script = EXPLORER_SCRIPT.read_text(encoding="utf-8")
    if "entry.tools" not in explorer_script:
        raise SystemExit("CTF explorer search does not include tool metadata.")
    if 'id="kb-results-heading"' not in explorer_html or "kb-results-heading" not in explorer_script:
        raise SystemExit("The CTF explorer heading must reflect active filter and search state.")
    test_markdown_features()
    test_literal_dollar_code_rendering()

    if not (ROOT / "robots.txt").is_file() or not (ROOT / "sitemap.xml").is_file():
        raise SystemExit("robots.txt or sitemap.xml is missing.")

    print(f"Validated all {len(writeups)} generated write-up pages for title/description/metadata duplication, terminology, math delimiters, TOC anchors, code blocks, Markdown features, and local images.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
