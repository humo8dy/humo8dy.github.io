#!/usr/bin/env python3
"""Generate complete static CTF write-up pages from the local Markdown mirror.

Usage:
    python3 -m pip install -r requirements-ctf.txt
    python3 scripts/build_ctf_kb.py
    python3 scripts/build_ctf_kb.py --check
"""
from __future__ import annotations

import argparse
import html
import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit

import bleach
import markdown

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets" / "data" / "ctf-manifest.json"
TEMPLATE = ROOT / "scripts" / "templates" / "ctf-writeup-page.html"
SITE_URL = "https://humo8dy.github.io"
EXPLORER_INDEX = ROOT / "ctfs" / "index.html"

ALLOWED_TAGS = {
    "a", "abbr", "b", "blockquote", "br", "caption", "code", "del", "details",
    "div", "em", "figcaption", "figure", "h1", "h2", "h3", "h4", "h5", "h6",
    "hr", "i", "img", "input", "kbd", "li", "ol", "p", "pre", "s", "small",
    "span", "strong", "sub", "summary", "sup", "table", "tbody", "td", "th",
    "thead", "tfoot", "tr", "ul",
}
ALLOWED_PROTOCOLS = {"http", "https", "mailto", "tel"}
BASE_ATTRIBUTES = {
    "a": {"href", "title", "id"},
    "abbr": {"title"},
    "code": {"class"},
    "div": {"class", "id"},
    "h1": {"id", "class"},
    "h2": {"id", "class"},
    "h3": {"id", "class"},
    "h4": {"id", "class"},
    "h5": {"id", "class"},
    "h6": {"id", "class"},
    "img": {"src", "alt", "title", "width", "height", "class"},
    "input": {"type", "checked", "disabled", "class"},
    "li": {"class"},
    "ol": {"start", "type"},
    "p": {"class"},
    "pre": {"class"},
    "span": {"class", "id"},
    "table": {"class"},
    "td": {"align", "colspan", "rowspan"},
    "th": {"align", "colspan", "rowspan"},
}

FLAG_BRACES = re.compile(
    r"\b(?:flag|ctf|cybertalents|htb|thm|root[ \t-]?me|sae)[ \t]*\{[^}\r\n]{0,240}\}",
    re.I,
)
FLAG_ASSIGNMENT = re.compile(
    r"(\b(?:flag|secret)[ \t]*(?:is|:|=)[ \t]*)(?:\x60[^\x60\r\n]*\x60|\"[^\"\r\n]*\"|'[^'\r\n]*')",
    re.I,
)
MATH_PATTERN = re.compile(r"(\$\$[\s\S]+?\$\$|\$[^$\r\n]+\$|\\\(|\\\[)", re.M)


def slugify(value: str, separator: str = "-") -> str:
    value = unicodedata.normalize("NFKD", str(value))
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.lower()
    value = re.sub(r"[^\w\- ]", "", value, flags=re.UNICODE)
    value = re.sub(r"[\s_-]+", separator, value).strip(separator)
    return value or "section"


def safe_route(value: str) -> PurePosixPath:
    route = PurePosixPath(value.lstrip("/"))
    if not route.parts or route.parts[0] != "ctfs" or ".." in route.parts:
        raise ValueError(f"Unsafe write-up route: {value!r}")
    return route


def safe_relative_content_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe content path: {value!r}")
    if not path.parts or path.parts[0] != "ctfs":
        raise ValueError(f"Content path must be under ctfs/: {value!r}")
    return path


def redact_flags(source: str) -> str:
    source = FLAG_BRACES.sub("flag{REDACTED}", source)
    source = FLAG_ASSIGNMENT.sub(lambda match: match.group(1) + "\x60[REDACTED]\x60", source)
    source = re.sub(
        r"(\bflag[ \t]*:[ \t]*)(?!intentionally hidden|not included|redacted)([A-Za-z0-9_{}-]{8,})",
        r"\1[REDACTED]",
        source,
        flags=re.I,
    )
    return source


def normalize_list_spacing(source: str) -> str:
    """Allow list blocks to interrupt paragraphs consistently across Markdown sources."""
    output: list[str] = []
    in_fence = False
    fence_marker = ""
    list_marker = re.compile(r"^\s{0,3}(?:[-*+]\s+|\d+[.)]\s+)")
    for line in source.splitlines():
        fence = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            output.append(line)
            continue
        if not in_fence and list_marker.match(line) and output and output[-1].strip():
            previous = output[-1].lstrip()
            if not list_marker.match(output[-1]) and not previous.startswith((">", "|")):
                output.append("")
        output.append(line)
    return "\n".join(output)


def demote_top_level_headings(source: str) -> str:
    """Keep the page title as the sole H1; Markdown H1s become article H2s."""
    output: list[str] = []
    in_fence = False
    fence_marker = ""
    for line in source.splitlines():
        fence = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            output.append(line)
            continue
        if not in_fence:
            line = re.sub(r"^( {0,3})#(?!#)(\s+)", r"\1##\2", line)
        output.append(line)
    return "\n".join(output)


def allowed_attribute(tag: str, name: str, value: str | None) -> bool:
    if name in BASE_ATTRIBUTES.get(tag, set()):
        return True
    if name.startswith("aria-"):
        return True
    if name.startswith("data-") and name in {"data-footnote-ref", "data-footnote-backref"}:
        return True
    return False


class LinkRewriter(HTMLParser):
    """Keep rendered Markdown safe and resolve source-relative media and links."""

    def __init__(self, entry: dict):
        super().__init__(convert_charrefs=True)
        self.entry = entry
        self.output: list[str] = []

    def rewrite_link(self, value: str) -> str:
        value = value.strip()
        if not value or value.startswith(("#", "/", "mailto:", "tel:")):
            return value
        parts = urlsplit(value)
        if parts.scheme or parts.netloc:
            return value
        absolute = urljoin(self.entry["rawMarkdownUrl"], value)
        parsed = urlsplit(absolute)
        if parsed.netloc.lower() == "raw.githubusercontent.com":
            path = quote(unquote(parsed.path), safe="/")
            path = path.replace("/humo8dy/CTF/main/", "/humo8dy/CTF/blob/main/", 1)
            return urlunsplit(("https", "github.com", path, parsed.query, parsed.fragment))
        return value

    def rewrite_image(self, value: str) -> str:
        value = value.strip()
        if not value:
            return value
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or value.startswith("/"):
            return value
        content_path = safe_relative_content_path(self.entry["contentPath"])
        relative = PurePosixPath(unquote(parts.path))
        if ".." in relative.parts:
            return urljoin(self.entry["rawMarkdownUrl"], value)
        local = content_path.parent / relative
        absolute_path = ROOT / Path(local.as_posix())
        if absolute_path.is_file():
            path = "/" + quote(local.as_posix(), safe="/")
            return urlunsplit(("", "", path, parts.query, parts.fragment))
        return urljoin(self.entry["rawMarkdownUrl"], value)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        rewritten: list[tuple[str, str | None]] = []
        for name, value in attrs:
            if value is not None and tag == "a" and name == "href":
                value = self.rewrite_link(value)
            elif value is not None and tag == "img" and name == "src":
                value = self.rewrite_image(value)
            rewritten.append((name, value))
        if tag == "img":
            existing = {name for name, _ in rewritten}
            if "loading" not in existing:
                rewritten.append(("loading", "lazy"))
            if "decoding" not in existing:
                rewritten.append(("decoding", "async"))
        if tag == "a":
            href = next((value for name, value in rewritten if name == "href"), None)
            if href and href.startswith(("https://", "http://")):
                rewritten = [(name, value) for name, value in rewritten if name not in {"target", "rel"}]
                rewritten.extend([("target", "_blank"), ("rel", "noopener noreferrer")])
        attr_text = "".join(
            f' {name}="{html.escape(value, quote=True)}"' if value is not None else f" {name}"
            for name, value in rewritten
        )
        self.output.append(f"<{tag}{attr_text}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        self.output.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        self.output.append(html.escape(data, quote=False))

    def handle_entityref(self, name: str) -> None:
        self.output.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self.output.append(f"&#{name};")

    def get_html(self) -> str:
        return "".join(self.output)


def rewrite_rendered_html(rendered: str, entry: dict) -> str:
    cleaned = bleach.clean(
        rendered,
        tags=ALLOWED_TAGS,
        attributes=allowed_attribute,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
        strip_comments=True,
    )
    parser = LinkRewriter(entry)
    parser.feed(cleaned)
    parser.close()
    return parser.get_html()


def toc_nodes_to_html(nodes: list[dict]) -> str:
    pieces: list[str] = []
    for node in nodes:
        node_id = html.escape(str(node.get("id", "")), quote=True)
        name = html.escape(html.unescape(str(node.get("name", ""))))
        level = int(node.get("level", 2))
        pieces.append(
            f'<a href="#{node_id}" data-target-id="{node_id}" data-level="{level}">{name}</a>'
        )
        children = node.get("children") or []
        if children:
            pieces.append('<div class="kb-toc-children">')
            pieces.append(toc_nodes_to_html(children))
            pieces.append("</div>")
    return "".join(pieces)


def render_markdown(source: str, entry: dict) -> tuple[str, str, bool]:
    source = redact_flags(source.replace("\r\n", "\n").replace("\r", "\n"))
    source = demote_top_level_headings(normalize_list_spacing(source))
    parser = markdown.Markdown(
        extensions=[
            "extra",
            "sane_lists",
            "toc",
            "pymdownx.superfences",
            "pymdownx.highlight",
            "pymdownx.tasklist",
            "pymdownx.arithmatex",
            "pymdownx.details",
            "pymdownx.mark",
            "pymdownx.tilde",
            "pymdownx.magiclink",
        ],
        extension_configs={
            "toc": {"permalink": False, "slugify": slugify, "toc_depth": "2-6"},
            "pymdownx.highlight": {
                "use_pygments": True,
                "guess_lang": False,
                "noclasses": False,
                "pygments_style": "monokai",
                "pygments_lang_class": True,
            },
            "pymdownx.superfences": {"preserve_tabs": True},
            "pymdownx.tasklist": {"custom_checkbox": True, "clickable_checkbox": False},
            "pymdownx.arithmatex": {"generic": True},
        },
        output_format="html5",
    )
    rendered = rewrite_rendered_html(parser.convert(source), entry)
    toc_html = toc_nodes_to_html(parser.toc_tokens)

    math_lines: list[str] = []
    in_fence = False
    fence_marker = ""
    for line in source.splitlines():
        fence = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue
        if not in_fence:
            math_lines.append(line)
    math_source = re.sub(r"\x60[^\x60]*\x60", "", "\n".join(math_lines))
    has_math = bool(MATH_PATTERN.search(math_source))
    return rendered, toc_html or '<span class="kb-muted">No section headings</span>', has_math


def render_meta(entry: dict) -> str:
    values = [("PLATFORM", entry.get("platformLabel", "")), ("CATEGORY", entry.get("category", ""))]
    for key, label in (("difficulty", "DIFFICULTY"), ("points", "POINTS"), ("date", "DATE")):
        if entry.get(key) not in (None, ""):
            values.append((label, str(entry[key])))
    for tag in entry.get("tags", []):
        if tag.casefold() not in {
            str(entry.get("platformLabel", "")).casefold(),
            str(entry.get("category", "")).casefold(),
            str(entry.get("difficulty", "")).casefold(),
        }:
            values.append(("TAG", str(tag)))
    return "".join(
        '<span class="kb-meta-item"><strong>' + html.escape(label) + "</strong>" + html.escape(value) + "</span>"
        for label, value in values if value
    )


def render_page(template: str, entry: dict, previous: dict | None, following: dict | None) -> str:
    content_path = safe_relative_content_path(entry["contentPath"])
    source_file = ROOT / Path(content_path.as_posix())
    if not source_file.is_file():
        raise FileNotFoundError(f"Missing Markdown source: {entry['contentPath']}")
    article_html, toc_html, has_math = render_markdown(source_file.read_text(encoding="utf-8"), entry)

    title = str(entry["title"])
    platform = str(entry.get("platformLabel", "CTF"))
    category = str(entry.get("category", "Challenge"))
    description = re.sub(r"\s+", " ", str(entry.get("summary") or f"{title}: {platform} {category} challenge write-up by Hussain Mohamed.").strip())
    if len(description) > 180:
        description = description[:177].rsplit(" ", 1)[0] + "..."
    route = str(entry["route"])
    if not route.startswith("/") or not route.endswith("/"):
        raise ValueError(f"Write-up routes must begin and end with /: {route}")
    canonical = SITE_URL + route
    title_escaped = html.escape(title)
    title_attr = html.escape(f"{title} — {platform} / {category} | humo8dy", quote=True)
    description_attr = html.escape(description, quote=True)
    canonical_attr = html.escape(canonical, quote=True)
    raw_attr = html.escape(str(entry.get("rawUrl") or ""), quote=True)

    math_script = ""
    if has_math:
        math_script = r"""
  <script>
    window.MathJax = {
      tex: {
        inlineMath: [['\\(', '\\)'], ['$', '$']],
        displayMath: [['\\[', '\\]'], ['$$', '$$']],
        processEscapes: true
      },
      options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }
    };
  </script>
  <script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>"""
    crumbs = (
        '<a href="/">Home</a><span class="kb-crumb-sep">›</span>'
        '<a href="/ctfs/">CTFs</a><span class="kb-crumb-sep">›</span>'
        f'<span>{html.escape(platform)}</span><span class="kb-crumb-sep">›</span>'
        f'<a href="/ctfs/?category={html.escape(str(entry.get("category", "")), quote=True)}">{html.escape(category)}</a>'
        '<span class="kb-crumb-sep">›</span>'
        f'<span class="kb-breadcrumb-current">{title_escaped}</span>'
    )
    previous_html = f'<a href="{html.escape(previous["route"], quote=True)}">← {html.escape(previous["title"])}</a>' if previous else ""
    next_html = f'<a href="{html.escape(following["route"], quote=True)}">{html.escape(following["title"])} →</a>' if following else ""

    replacements = {
        "{{WRITEUP_PAGE_TITLE}}": title_attr,
        "{{WRITEUP_TITLE}}": title_escaped,
        "{{WRITEUP_DESCRIPTION}}": description_attr,
        "{{WRITEUP_CANONICAL}}": canonical_attr,
        "{{WRITEUP_RAW_URL}}": raw_attr,
        "{{WRITEUP_KICKER}}": html.escape(f"{platform} / {category}").upper(),
        "{{WRITEUP_BREADCRUMBS}}": crumbs,
        "{{WRITEUP_META}}": render_meta(entry),
        "{{WRITEUP_PREVIOUS}}": previous_html,
        "{{WRITEUP_NEXT}}": next_html,
        "{{WRITEUP_TOC}}": toc_html,
        "{{WRITEUP_CONTENT}}": article_html,
        "{{WRITEUP_MATH_SCRIPT}}": math_script,
        "{{WRITEUP_OG_TITLE}}": title_attr,
        "{{WRITEUP_OG_DESCRIPTION}}": description_attr,
        "{{WRITEUP_OG_URL}}": canonical_attr,
        "{{WRITEUP_ID}}": html.escape(str(entry["id"]), quote=True),
    }
    page = template
    for placeholder, value in replacements.items():
        page = page.replace(placeholder, value)
    unresolved = re.findall(r"\{\{[A-Z0-9_]+\}\}", page)
    if unresolved:
        raise ValueError(f"Unresolved template placeholders for {entry['id']}: {unresolved}")
    return page


def render_sitemap(writeups: list[dict]) -> str:
    routes = ["/", "/experience/", "/projects/", "/ctfs/", "/contact/", "/case-studies/sccp-gt-inspector/", "/case-studies/3g-cell-provisioning/", *[str(entry["route"]) for entry in writeups]]
    lastmod = "2026-12-31"
    locations = "".join(
        "  <url><loc>" + html.escape(SITE_URL + route) + "</loc><lastmod>" + lastmod + "</lastmod></url>\n"
        for route in routes
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + locations + "</urlset>\n"



def sync_inline_manifest(manifest: dict, check: bool) -> None:
    current = EXPLORER_INDEX.read_text(encoding="utf-8")
    pattern = re.compile(
        r'(<script id="kb-inline-manifest" type="application/json">).*?(</script>)',
        re.DOTALL,
    )
    payload = json.dumps(manifest, ensure_ascii=False, indent=2).replace("</", "<\\/")
    updated, count = pattern.subn(lambda match: match.group(1) + payload + match.group(2), current, count=1)
    if count != 1:
        raise SystemExit("Could not locate the inline CTF manifest in ctfs/index.html.")
    if check:
        if updated != current:
            raise SystemExit("The inline CTF explorer manifest is stale.")
    else:
        EXPLORER_INDEX.write_text(updated, encoding="utf-8")

def sync_static_explorer_cards(manifest: dict, check: bool) -> None:
    current = EXPLORER_INDEX.read_text(encoding="utf-8")
    cards: list[str] = []
    for index, entry in enumerate(manifest.get("writeups", []), start=1):
        route = html.escape(str(entry["route"]), quote=True)
        title = html.escape(str(entry["title"]))
        platform = html.escape(str(entry.get("platformLabel") or entry.get("platform") or "CTF"))
        category = html.escape(str(entry.get("category") or "Challenge"))
        summary = html.escape(str(entry.get("summary") or f"A {entry.get('category', 'CTF')} challenge write-up from the {entry.get('platformLabel', 'CTF')} collection."))
        chips: list[str] = []
        if entry.get("difficulty"):
            chips.append('<span class="kb-chip kb-chip-difficulty">' + html.escape(str(entry["difficulty"])) + "</span>")
        if entry.get("points"):
            chips.append('<span class="kb-chip">' + html.escape(str(entry["points"])) + " points</span>")
        tools = list(dict.fromkeys(
            str(tool).strip() for tool in (entry.get("tools") or []) if str(tool).strip()
        ))[:2]
        seen = {
            str(entry.get("platformLabel") or entry.get("platform") or "").casefold(),
            str(entry.get("category") or "").casefold(),
            str(entry.get("difficulty") or "").casefold(),
        }
        tool_keys = {tool.casefold() for tool in tools}
        tag_count = 0
        for tag in entry.get("tags", []):
            normalized_tag = str(tag).casefold()
            if normalized_tag not in seen and normalized_tag not in tool_keys and tag_count < 3:
                chips.append('<span class="kb-chip">' + html.escape(str(tag)) + "</span>")
                seen.add(normalized_tag)
                tag_count += 1
        for tool in tools:
            normalized_tool = tool.casefold()
            if normalized_tool not in seen:
                chips.append('<span class="kb-chip kb-chip-tool">' + html.escape(tool) + "</span>")
                seen.add(normalized_tool)
        cards.append(
            '<a class="kb-result" href="' + route + '">'
            '<div class="kb-result-top"><span>' + platform + " / " + category + "</span>"
            '<span>' + str(index).zfill(2) + "</span></div>"
            "<h3>" + title + "</h3>"
            '<p class="kb-result-desc">' + summary + "</p>"
            '<div class="kb-chips">' + "".join(chips) + "</div>"
            '<div class="kb-result-foot"><span>STANDALONE WRITE-UP</span><b>OPEN NOTES ↗</b></div>'
            "</a>"
        )

    marker = '<div class="kb-results" id="kb-results"'
    start = current.find(marker)
    if start < 0:
        raise SystemExit("Could not locate the static CTF results container.")
    content_start = current.find(">", start)
    if content_start < 0:
        raise SystemExit("The static CTF results container is malformed.")
    content_start += 1
    content_end = current.find("</div>\n      </div>\n    </section>", content_start)
    if content_end < 0:
        raise SystemExit("Could not locate the end of the static CTF results container.")
    updated = current[:content_start] + "\n" + "\n".join(cards) + "\n        " + current[content_end:]
    if check:
        if updated != current:
            raise SystemExit("The static CTF explorer cards are stale.")
    else:
        EXPLORER_INDEX.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated write-up routes and sitemap without writing files.")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    template = TEMPLATE.read_text(encoding="utf-8")
    writeups = manifest.get("writeups", [])
    if not writeups:
        raise SystemExit("The CTF manifest contains no write-ups.")

    seen_ids: set[str] = set()
    seen_routes: set[str] = set()
    ordered = sorted(writeups, key=lambda item: (str(item.get("category", "")).casefold(), str(item.get("title", "")).casefold()))
    previous_next: dict[str, tuple[dict | None, dict | None]] = {}
    platform_groups: dict[str, list[dict]] = {}
    for entry in ordered:
        writeup_id = str(entry["id"])
        if writeup_id in seen_ids:
            raise SystemExit(f"Duplicate write-up id: {writeup_id}")
        seen_ids.add(writeup_id)
        route = safe_route(str(entry["route"]))
        route_key = route.as_posix().rstrip("/")
        if route_key in seen_routes:
            raise SystemExit(f"Duplicate route in manifest: {route_key}")
        seen_routes.add(route_key)
        safe_relative_content_path(str(entry["contentPath"]))
        platform_key = str(entry.get("platformLabel") or entry.get("platform") or "").casefold()
        platform_groups.setdefault(platform_key, []).append(entry)

    for platform_entries in platform_groups.values():
        for index, entry in enumerate(platform_entries):
            writeup_id = str(entry["id"])
            previous_next[writeup_id] = (
                platform_entries[index - 1] if index else None,
                platform_entries[index + 1] if index + 1 < len(platform_entries) else None,
            )

    generated = 0
    for entry in writeups:
        route = safe_route(str(entry["route"]))
        target = ROOT / Path(route.as_posix()) / "index.html"
        previous, following = previous_next[str(entry["id"])]
        page = render_page(template, entry, previous, following)
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != page:
                raise SystemExit(f"Generated page is stale or missing: {route.as_posix()}/index.html")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page, encoding="utf-8")
        generated += 1

    sync_inline_manifest(manifest, args.check)
    sync_static_explorer_cards(manifest, args.check)

    sitemap = ROOT / "sitemap.xml"
    sitemap_content = render_sitemap(writeups)
    if args.check:
        if not sitemap.is_file() or sitemap.read_text(encoding="utf-8") != sitemap_content:
            raise SystemExit("sitemap.xml is stale or missing.")
    else:
        sitemap.write_text(sitemap_content, encoding="utf-8")

    print(f"{'Checked' if args.check else 'Generated'} {generated} static CTF write-up routes and sitemap.xml.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
