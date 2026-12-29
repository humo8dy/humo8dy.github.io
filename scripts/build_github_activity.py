#!/usr/bin/env python3
"""Build a complete public-only GitHub activity snapshot using the REST API.

No GraphQL contribution scope is required. The heatmap counts commits authored
by the account in its own non-fork public repositories during the rolling year.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "data" / "github-activity.json"
USERNAME = "humo8dy"
API = "https://api.github.com"
MAX_PAGES = 20
RETRIES = 3


def request_json(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "humo8dy-portfolio-activity-builder",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(RETRIES + 1):
        try:
            with urlopen(Request(url, headers=headers), timeout=30) as response:
                return json.loads(response.read().decode("utf-8")), response.headers.get("Link")
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:500]
            retry_after = error.headers.get("Retry-After")
            reset_at = error.headers.get("X-RateLimit-Reset")
            rate_limited = error.code in (403, 429) and (
                retry_after or "rate limit" in detail.lower()
                or error.headers.get("X-RateLimit-Remaining") == "0"
            )
            if rate_limited and attempt < RETRIES:
                wait = int(retry_after) if retry_after and retry_after.isdigit() else 30
                if reset_at and error.headers.get("X-RateLimit-Remaining") == "0":
                    wait = max(wait, int(reset_at) - int(time.time()) + 2)
                if wait > 120:
                    raise RuntimeError(
                        f"GitHub API rate limit is exhausted; reset in approximately {wait}s. "
                        "The previous snapshot was left untouched."
                    ) from error
                print(f"GitHub API rate limit/secondary limit; retrying in {wait}s.", file=sys.stderr)
                time.sleep(max(1, wait))
                continue
            raise RuntimeError(f"GitHub API HTTP {error.code}: {detail}") from error
        except (URLError, TimeoutError) as error:
            if attempt < RETRIES:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"Could not reach GitHub API after retries: {error}") from error

    raise RuntimeError(f"GitHub API request failed after retries: {url}")


def next_link(link_header: str | None):
    if not link_header:
        return None
    for part in link_header.split(","):
        if 'rel="next"' in part:
            match = re.search(r"<([^>]+)>", part)
            if match:
                return match.group(1)
    return None


def paged(url: str):
    """Read every page; never publish a silently truncated snapshot."""
    items = []
    current = url
    pages = 0
    while current:
        if pages >= MAX_PAGES:
            raise RuntimeError(
                f"Pagination exceeded the safety limit ({MAX_PAGES} pages). "
                "No partial snapshot was written."
            )
        payload, link = request_json(current)
        if not isinstance(payload, list):
            raise RuntimeError(f"Expected a GitHub API list at {current}")
        items.extend(item for item in payload if isinstance(item, dict))
        current = next_link(link)
        pages += 1
    return items


def main():
    today = datetime.now(timezone.utc).date()
    period_end = today
    period_start = period_end - timedelta(days=364)

    repo_query = urlencode({"type": "owner", "sort": "updated", "per_page": 100})
    all_repos = paged(f"{API}/users/{USERNAME}/repos?{repo_query}")
    owned_public = [
        repo for repo in all_repos
        if repo.get("private") is False and repo.get("fork") is False
    ]

    languages_total = Counter()
    daily_commits = Counter()
    for repo in owned_public:
        languages_url = repo.get("languages_url")
        if languages_url:
            language_data, _ = request_json(languages_url)
            if not isinstance(language_data, dict):
                raise RuntimeError(f"Expected language byte totals for {repo.get('full_name')}")
            for name, byte_count in language_data.items():
                if isinstance(byte_count, int) and byte_count > 0:
                    languages_total[name] += byte_count

        pushed_at = repo.get("pushed_at") or ""
        if pushed_at[:10] < period_start.isoformat():
            continue

        full_name = repo.get("full_name")
        if not full_name:
            continue
        params = urlencode({
            "author": USERNAME,
            "since": period_start.isoformat() + "T00:00:00Z",
            "until": period_end.isoformat() + "T23:59:59Z",
            "per_page": 100,
        })
        commits = paged(f"{API}/repos/{full_name}/commits?{params}")
        for item in commits:
            info = item.get("commit") or {}
            author = info.get("author") or {}
            stamp = author.get("date") or (info.get("committer") or {}).get("date")
            if isinstance(stamp, str) and len(stamp) >= 10:
                day = stamp[:10]
                if period_start.isoformat() <= day <= period_end.isoformat():
                    daily_commits[day] += 1

    byte_total = sum(languages_total.values())
    languages = [
        {"name": name, "bytes": count, "percent": round(count * 100 / byte_total, 2)}
        for name, count in languages_total.most_common()
    ] if byte_total else []

    recent = sorted(
        owned_public, key=lambda repo: repo.get("pushed_at") or "", reverse=True
    )[:6]
    repositories = [{
        "name": repo.get("name", ""),
        "description": (repo.get("description") or ("Personal portfolio website." if repo.get("name") == "humo8dy.github.io" else "Public repository without a description.")).replace("challnges", "challenges"),
        "url": repo.get("html_url", ""),
        "language": repo.get("language"),
        "stars": int(repo.get("stargazers_count") or 0),
        "updatedAt": repo.get("updated_at"),
    } for repo in recent]

    contributions = []
    for offset in range((period_end - period_start).days + 1):
        day = (period_start + timedelta(days=offset)).isoformat()
        contributions.append({"date": day, "count": int(daily_commits.get(day, 0))})

    payload = {
        "schemaVersion": 1,
        "status": "ready",
        "username": USERNAME,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "periodStart": period_start.isoformat(),
        "periodEnd": period_end.isoformat(),
        "summary": {
            "publicRepos": len(owned_public),
            "stars": sum(int(repo.get("stargazers_count") or 0) for repo in owned_public),
            "forks": sum(int(repo.get("forks_count") or 0) for repo in owned_public),
            "publicCommits": int(sum(daily_commits.values())),
        },
        "contributions": contributions,
        "languages": languages,
        "repositories": repositories,
        "coverage": {
            "repositoryListTruncated": False,
            "truncatedRepositories": [],
            "commitSource": "Public commits authored by the account in owned, non-fork public repositories.",
            "languageBasis": "GitHub repository language byte totals.",
        },
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)
    print(
        f"Generated {OUTPUT.relative_to(ROOT)}: "
        f"{len(owned_public)} public repositories, "
        f"{payload['summary']['publicCommits']} public commits, "
        f"{len(languages)} languages across {len(contributions)} days."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        print("The last known-good snapshot was preserved.", file=sys.stderr)
        raise SystemExit(1)
