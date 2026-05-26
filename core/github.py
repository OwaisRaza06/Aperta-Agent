"""GitHub REST API helpers."""

from __future__ import annotations

import base64
import re
from datetime import datetime, timedelta, timezone
from typing import Any
import requests
import streamlit as st

GITHUB_API = "https://api.github.com"
REPO_URL_PATTERN = re.compile(
    r"^https?://(?:www\.)?github\.com/(?P<owner>[^/]+)/(?P<repo>[^/#?]+)",
    re.IGNORECASE,
)


def _headers() -> dict[str, str]:
    token = st.secrets.get("GITHUB_TOKEN") or st.secrets.get("github_token")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(url: str, params: dict | None = None) -> Any:
    response = requests.get(url, headers=_headers(), params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def parse_github_url(url: str) -> tuple[str, str] | None:
    match = REPO_URL_PATTERN.match(url.strip())
    if not match:
        return None
    owner = match.group("owner")
    repo = match.group("repo").removesuffix(".git")
    return owner, repo


def get_trending_repos(limit: int = 10) -> list[dict]:
    """Top starred repos created or pushed in the last 24 hours."""
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%d")
    query = f"stars:>10 pushed:>={since}"
    data = _get(
        f"{GITHUB_API}/search/repositories",
        params={"q": query, "sort": "stars", "order": "desc", "per_page": limit},
    )
    return data.get("items", [])


def search_repositories(query: str, per_page: int = 3) -> list[dict]:
    data = _get(
        f"{GITHUB_API}/search/repositories",
        params={"q": query, "sort": "stars", "order": "desc", "per_page": per_page},
    )
    return data.get("items", [])


def recommend_repositories(language: str, experience: str) -> list[dict]:
    """Curate beginner-friendly repos for the user's profile."""
    lang = language.strip().lower()
    exp = experience.strip().lower()

    if exp in {"beginner", "new to programming"}:
        qualifier = "good-first-issues:>2 archived:false"
        stars = "stars:500..50000"
    elif exp in {"intermediate"}:
        qualifier = "help-wanted-issues:>0 archived:false"
        stars = "stars:1000..100000"
    else:
        qualifier = "help-wanted-issues:>0 archived:false"
        stars = "stars:5000..200000"

    query = f"language:{lang} {stars} {qualifier}"
    return search_repositories(query, per_page=3)


def get_repository(owner: str, repo: str) -> dict:
    return _get(f"{GITHUB_API}/repos/{owner}/{repo}")


def get_readme(owner: str, repo: str) -> str:
    try:
        data = _get(f"{GITHUB_API}/repos/{owner}/{repo}/readme")
        content = data.get("content", "")
        encoding = data.get("encoding", "base64")
        if encoding == "base64" and content:
            return base64.b64decode(content).decode("utf-8", errors="replace")
    except requests.HTTPError:
        pass
    return ""


def get_contributing(owner: str, repo: str) -> str | None:
    for path in ("CONTRIBUTING.md", ".github/CONTRIBUTING.md"):
        try:
            data = _get(f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}")
            if data.get("encoding") == "base64" and data.get("content"):
                return base64.b64decode(data["content"]).decode("utf-8", errors="replace")
        except requests.HTTPError:
            continue
    return None


def get_repo_file_paths(owner: str, repo: str) -> list[str]:
    """Recursive file tree via Git Trees API."""
    repo_meta = get_repository(owner, repo)
    branch = repo_meta.get("default_branch", "main")
    ref_data = _get(f"{GITHUB_API}/repos/{owner}/{repo}/git/ref/heads/{branch}")
    tree_sha = ref_data["object"]["sha"]
    tree_data = _get(
        f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{tree_sha}",
        params={"recursive": "1"},
    )
    paths: list[str] = []
    for item in tree_data.get("tree", []):
        if item.get("type") == "blob" and item.get("path"):
            paths.append(item["path"])
    return paths


def get_open_issues(owner: str, repo: str, per_page: int = 20) -> list[dict]:
    issues = _get(
        f"{GITHUB_API}/repos/{owner}/{repo}/issues",
        params={"state": "open", "per_page": per_page},
    )
    return [i for i in issues if "pull_request" not in i]


def get_issue_with_comments(owner: str, repo: str, issue_number: int) -> dict:
    issue = _get(f"{GITHUB_API}/repos/{owner}/{repo}/issues/{issue_number}")
    comments = _get(f"{GITHUB_API}/repos/{owner}/{repo}/issues/{issue_number}/comments")
    discussion = []
    for comment in comments:
        user = comment.get("user", {}).get("login", "unknown")
        body = comment.get("body", "")
        discussion.append(f"**{user}**: {body}")
    issue["comments_text"] = "\n\n".join(discussion)
    return issue


def load_repo_context(owner: str, repo: str) -> dict:
    from core.repo_filter import build_structure_summary, filter_paths

    full_name = f"{owner}/{repo}"
    paths = get_repo_file_paths(owner, repo)
    filtered = filter_paths(paths)
    readme = get_readme(owner, repo)
    contributing = get_contributing(owner, repo)
    structure = build_structure_summary(filtered)

    return {
        "owner": owner,
        "repo": repo,
        "full_name": full_name,
        "html_url": f"https://github.com/{full_name}",
        "readme": readme,
        "contributing": contributing,
        "structure": structure,
        "paths": filtered,
    }
