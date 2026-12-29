#!/usr/bin/env python3
"""Mirror Markdown sources (and referenced relative images) from the humo8dy/CTF repository.

This runs at sync/build time only. Published pages load local files and never call
the GitHub API. Any challenge flags are redacted before files are written.
"""
from __future__ import annotations

import argparse
import base64
import html
import os
import json
import re
import sys
import time
import urllib.parse
from urllib.error import HTTPError, URLError
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets" / "data" / "ctf-manifest.json"
USER_AGENT = "humo8dy-ctf-kb-sync/1.1"
FLAG_BRACES = re.compile(r"\b(?:flag|ctf|cybertalents|htb|thm|root[\s-]?me|sae)\s*\{[^}\r\n]{0,240}\}", re.I)
FLAG_ASSIGNMENT = re.compile(
    r"(\b(?:flag|secret)\s*(?:is|:|=)\s*)(?:`([^`\r\n]*)`|\"([^\"\r\n]*)\"|'([^'\r\n]*)')",
    re.I,
)
MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[\"']([^\"']*)[\"'])?\)")
HTML_IMAGE = re.compile(r"<img\b([^>]*)/?>", re.I)



# These screenshot paths are referenced by two legacy write-ups but are not
# present in the public humo8dy/CTF source tree. Do not publish broken embeds.
MISSING_SOURCE_IMAGE_PATHS = {
    *(f"Cybertalents/Digital Forensics/Invisible/screenshots/{name}" for name in (
        "01_challenge_description.png",
        "02_extraction.png",
        "03_pslist.png",
        "04_cmdline.png",
        "05_foremost_pdf.png",
        "06_pdfimages.png",
        "07_flag.png",
    )),
    "Cybertalents/Digital Forensics/fisherman/image_9af0a8.png",
    "Cybertalents/Digital Forensics/fisherman/image_9ae19e.png",
}


def remove_known_missing_images(markdown: str, source_url: str) -> str:
    removed = []

    def replace(match: re.Match[str]) -> str:
        source = match.group(2)
        absolute = urllib.parse.urljoin(source_url, source)
        parsed = urllib.parse.urlparse(absolute)
        path = urllib.parse.unquote(parsed.path).lstrip("/")
        source_prefix = "humo8dy/CTF/main/"
        if path.startswith(source_prefix):
            path = path[len(source_prefix):]
        if parsed.netloc == "raw.githubusercontent.com" and path in MISSING_SOURCE_IMAGE_PATHS:
            removed.append(match.group(1) or "screenshot")
            return ""
        return match.group(0)

    markdown = MD_IMAGE.sub(replace, markdown)
    if removed:
        note = (
            "\n> **Media note:** The original screenshot assets referenced by this write-up "
            "are absent from the public humo8dy/CTF source tree. Broken image embeds have "
            "been omitted; the written analysis and command output are preserved. "
            "No replacement screenshots have been fabricated.\n"
        )
        marker = "\n---\n"
        position = markdown.find(marker)
        if position >= 0:
            insert_at = position + len(marker)
            markdown = markdown[:insert_at] + note + markdown[insert_at:]
        else:
            markdown = markdown.rstrip() + "\n\n" + note
    return markdown

_SOURCE_REF: str | None = None


def resolve_source_ref(max_attempts: int = 5) -> str:
    """Resolve main once and pin all files in a sync run to one immutable commit."""
    global _SOURCE_REF
    if _SOURCE_REF:
        return _SOURCE_REF

    api_url = (
        "https://api.github.com/repos/humo8dy/CTF/branches/main?sync="
        + str(time.time_ns())
    )
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Cache-Control": "no-cache, no-store, max-age=0",
        "Pragma": "no-cache",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(api_url, headers=headers)
    retryable_statuses = {408, 425, 429, 500, 502, 503, 504}
    last_error: Exception | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))
            commit_sha = payload.get("commit", {}).get("sha")
            if not isinstance(commit_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
                raise ValueError("GitHub did not return a valid CTF main commit SHA.")
            _SOURCE_REF = commit_sha
            print(f"Syncing humo8dy/CTF at immutable commit {_SOURCE_REF}.")
            return _SOURCE_REF
        except HTTPError as error:
            last_error = error
            if error.code not in retryable_statuses or attempt == max_attempts:
                raise
            retry_after = error.headers.get("Retry-After", "") if error.headers else ""
            try:
                delay = min(30.0, max(1.0, float(retry_after)))
            except (TypeError, ValueError):
                delay = min(16.0, 2.0 ** (attempt - 1))
        except (URLError, TimeoutError) as error:
            last_error = error
            if attempt == max_attempts:
                raise
            delay = min(16.0, 2.0 ** (attempt - 1))

        print(
            f"Transient source-ref lookup failure ({attempt}/{max_attempts}): "
            f"{last_error}. Retrying in {delay:g}s.",
            file=sys.stderr,
        )
        time.sleep(delay)

    raise RuntimeError("Could not resolve the CTF source commit.") from last_error


def request_bytes(url: str, max_attempts: int = 5) -> bytes:
    """Fetch source bytes from GitHub's Contents API at one immutable commit."""
    parsed = urllib.parse.urlparse(url)
    source_prefix = "/humo8dy/CTF/main/"
    if (
        parsed.scheme != "https"
        or parsed.netloc.lower() != "raw.githubusercontent.com"
        or not parsed.path.startswith(source_prefix)
    ):
        raise ValueError(f"Refusing to fetch a non-source URL: {url}")

    source_path = urllib.parse.unquote(parsed.path[len(source_prefix):])
    api_path = urllib.parse.quote(source_path, safe="/")
    api_url = (
        "https://api.github.com/repos/humo8dy/CTF/contents/"
        + api_path
        + "?ref="
        + resolve_source_ref()
    )
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(api_url, headers=headers)
    retryable_statuses = {408, 425, 429, 500, 502, 503, 504}
    last_error: Exception | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if payload.get("encoding") != "base64" or not isinstance(payload.get("content"), str):
                raise ValueError(f"Unexpected GitHub Contents API response for {source_path}")
            return base64.b64decode(payload["content"], validate=False)
        except HTTPError as error:
            last_error = error
            if error.code not in retryable_statuses or attempt == max_attempts:
                raise
            retry_after = error.headers.get("Retry-After", "") if error.headers else ""
            try:
                delay = min(30.0, max(1.0, float(retry_after)))
            except (TypeError, ValueError):
                delay = min(16.0, 2.0 ** (attempt - 1))
        except (URLError, TimeoutError) as error:
            last_error = error
            if attempt == max_attempts:
                raise
            delay = min(16.0, 2.0 ** (attempt - 1))

        print(
            f"Transient GitHub source fetch failure ({attempt}/{max_attempts}) for "
            f"{source_path}: {last_error}. Retrying in {delay:g}s.",
            file=sys.stderr,
        )
        time.sleep(delay)

    raise RuntimeError(f"Source fetch failed after {max_attempts} attempts: {source_path}") from last_error


def repair_legacy_flag_fence(markdown: str, writeup_id: str) -> str:
    """Normalize a known malformed legacy flag-code suffix in old write-ups."""
    pattern = re.compile(
        r"\n\x60\[REDACTED\]\x60\x60text\s*\nflag\{REDACTED\}\s*\x60{3}\s*$",
        re.I,
    )
    repaired, count = pattern.subn(
        "\n\x60\x60\x60text\nflag{REDACTED}\n\x60\x60\x60",
        markdown,
        count=1,
    )
    if count:
        print(f"Repaired malformed legacy flag code block in {writeup_id}.")
    return repaired


def redact_flags(markdown: str) -> str:
    markdown = FLAG_BRACES.sub("flag{REDACTED}", markdown)

    def replace_assignment(match: re.Match[str]) -> str:
        prefix = match.group(1)
        value = next((item for item in match.groups()[1:] if item is not None), "")
        if re.search(r"redacted|hidden|withheld|not included|not shown|placeholder|^\*{3,}$|^x{3,}$", value, re.I):
            return prefix + "`[REDACTED]`"
        return prefix + "`[REDACTED]`"

    markdown = FLAG_ASSIGNMENT.sub(replace_assignment, markdown)
    markdown = re.sub(r"(\bflag\s*:\s*)(?!intentionally hidden|not included|redacted)([A-Za-z0-9_{}-]{8,})", r"\1[REDACTED]", markdown, flags=re.I)
    return markdown


def mirror_relative_images(markdown: str, source_url: str, destination: Path, dry_run: bool) -> str:
    destination.mkdir(parents=True, exist_ok=True)

    def local_image(source: str) -> str:
        source = source.strip()
        if not source or source.startswith("#") or source.startswith(("data:", "http://", "https://")):
            return source
        absolute = urllib.parse.urljoin(source_url, source)
        parsed = urllib.parse.urlparse(absolute)
        name = Path(urllib.parse.unquote(parsed.path)).name
        if not name:
            return source
        target = destination / name
        if not dry_run and not target.exists():
            try:
                target.write_bytes(request_bytes(absolute))
            except Exception as error:
                print(
                    f"Warning: could not mirror image {absolute}: {error}. "
                    "Keeping the upstream image URL.",
                    file=sys.stderr,
                )
                return absolute
        return name

    def md_replace(match: re.Match[str]) -> str:
        alt, source = match.group(1), match.group(2)
        title = match.group(3)
        replacement = local_image(source)
        suffix = f' "{title}"' if title else ""
        return f"![{alt}]({replacement}{suffix})"

    markdown = MD_IMAGE.sub(md_replace, markdown)

    def html_replace(match: re.Match[str]) -> str:
        attrs = match.group(1)
        source_match = re.search(r"\bsrc\s*=\s*([\"'])(.*?)\1", attrs, re.I)
        if not source_match:
            return match.group(0)
        replacement = local_image(source_match.group(2))
        return match.group(0).replace(source_match.group(2), replacement, 1)

    return HTML_IMAGE.sub(html_replace, markdown)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Report source URLs without writing files.")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    total = 0
    for entry in manifest.get("writeups", []):
        source_url = entry["rawMarkdownUrl"]
        target = ROOT / entry["contentPath"]
        if args.dry_run:
            print(f"Would sync {source_url}")
            total += 1
            continue
        raw = request_bytes(source_url).decode("utf-8-sig")
        safe = redact_flags(raw)
        safe = repair_legacy_flag_fence(safe, entry["id"])
        safe = remove_known_missing_images(safe, source_url)
        safe = mirror_relative_images(safe, source_url, target.parent, args.dry_run)
        if entry["id"] == "cybertalents-fisherman":
            source_fences = [
                f"{number}:{line!r}"
                for number, line in enumerate(raw.splitlines(), start=1)
                if "```" in line
            ]
            output_fences = [
                f"{number}:{line!r}"
                for number, line in enumerate(safe.splitlines(), start=1)
                if "```" in line
            ]
            print(
                f"[sync-debug] fisherman source path={entry['sourcePath']!r} "
                f"source bytes={len(raw.encode('utf-8'))} output bytes={len(safe.encode('utf-8'))}"
            )
            print(f"[sync-debug] source fences={source_fences!r}")
            print(f"[sync-debug] output fences={output_fences!r}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(safe, encoding="utf-8")
        total += 1

    print(f"{'Would sync' if args.dry_run else 'Synced'} {total} Markdown sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
