#!/usr/bin/env python3
"""
Merge projects.json (user-curated) with live GitHub repository metadata.
Skips GitHub API lookups for internal/private projects marked with "private": true.
"""

import json
import os
import sys
import time
import urllib.request

TOKEN = os.environ.get("GITHUB_TOKEN", "")


def gh_get(url: str, retries: int = 3) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "farras-projects-panel",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.load(resp)
        except Exception as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(1.0 * (attempt + 1))
    assert last_err is not None
    raise last_err


def main() -> None:
    with open("projects.json", encoding="utf-8") as f:
        projects = json.load(f)

    for project in projects:
        repo = project.get("repo", "").strip()
        repo = repo.replace("https://github.com/", "").replace("http://github.com/", "").rstrip("/")
        project["repo"] = repo

        if project.get("private"):
            project.setdefault("stars", 0)
            project.setdefault("languages", {})
            project.setdefault("pushed_at", None)
            continue

        try:
            info = gh_get(f"https://api.github.com/repos/{repo}")
            project["stars"] = info.get("stargazers_count", 0)
            project["pushed_at"] = info.get("pushed_at")
            if not project.get("description"):
                project["description"] = info.get("description") or ""
            project["languages"] = gh_get(f"https://api.github.com/repos/{repo}/languages")
        except Exception as exc:
            print(f"warn: could not fetch {repo}: {exc}", file=sys.stderr)
            project.setdefault("stars", 0)
            project.setdefault("languages", {})
            project.setdefault("pushed_at", None)

    with open("merged.json", "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=2)
    print(f"merged {len(projects)} projects")


if __name__ == "__main__":
    main()
