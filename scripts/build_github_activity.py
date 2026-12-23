#!/usr/bin/env python3
"""Build a public-only GitHub activity snapshot for the portfolio using stdlib."""
from __future__ import annotations
import json
import os
import re
import sys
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

def request_json(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "humo8dy-portfolio-activity-builder",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            return json.loads(response.read().decode("utf-8")), response.headers.get("Link")
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"GitHub API HTTP {error.code}: {detail}") from error
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not reach GitHub API: {error}") from error

def next_link(link_header):
    if not link_header:
        return None
    for part in link_header.split(","):
        if 'rel="next"' in part:
            match = re.search(r"<([^>]+)>", part)
            if match:
                return match.group(1)
    return None

def paged(url, max_pages=20):
    items = []
    current = url
    pages = 0
    while current and pages < max_pages:
        payload, link = request_json(current)
        if not isinstance(payload, list):
            raise RuntimeError(f"Expected a GitHub API list at {current}")
        items.extend(item for item in payload if isinstance(item, dict))
        current = next_link(link)
        pages += 1
    return items, bool(current)

def main():
    today = date.today()
    period_end = today
    period_start = period_end - timedelta(days=364)
    query = urlencode({"type": "owner", "sort": "updated", "per_page": 100})
    repos, repo_list_truncated = paged(f"{API}/users/{USERNAME}/repos?{query}", max_pages=5)
    owned_public = [r for r in repos if r.get("private") is False and r.get("fork") is False]

    languages_total = Counter()
    daily_commits = Counter()
    truncated_repositories = []
    for repo in owned_public:
        languages_url = repo.get("languages_url")
        if languages_url:
            lang_data, _ = request_json(languages_url)
            if isinstance(lang_data, dict):
                for name, byte_count in lang_data.items():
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
        commits, was_truncated = paged(f"{API}/repos/{full_name}/commits?{params}", max_pages=10)
        if was_truncated:
            truncated_repositories.append(full_name)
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

    recent = sorted(owned_public, key=lambda r: r.get("updated_at") or "", reverse=True)[:6]
    repositories = [{
        "name": r.get("name", ""),
        "description": r.get("description"),
        "url": r.get("html_url", ""),
        "language": r.get("language"),
        "stars": int(r.get("stargazers_count") or 0),
        "updatedAt": r.get("updated_at"),
    } for r in recent]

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
            "stars": sum(int(r.get("stargazers_count") or 0) for r in owned_public),
            "forks": sum(int(r.get("forks_count") or 0) for r in owned_public),
            "publicCommits": int(sum(daily_commits.values())),
        },
        "contributions": contributions,
        "languages": languages,
        "repositories": repositories,
        "coverage": {
            "repositoryListTruncated": repo_list_truncated,
            "truncatedRepositories": sorted(set(truncated_repositories)),
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated {OUTPUT.relative_to(ROOT)}: {len(owned_public)} repositories, {sum(daily_commits.values())} public commits, {len(languages)} languages.")
    if repo_list_truncated:
        print("Warning: repository listing reached the pagination limit.", file=sys.stderr)
    if truncated_repositories:
        print("Warning: commit history reached the page limit for: " + ", ".join(sorted(set(truncated_repositories))), file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
