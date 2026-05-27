"""Home page — trending repositories."""

from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse

import pandas as pd
import streamlit as st

from core.github import get_trending_repos


@st.cache_data(ttl=3600, show_spinner=False)
def _load_trending():
    return get_trending_repos(limit=10)


def _parse_github_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _activity_score(repo: dict) -> int:
    """0–100 score from recency, stars, and open issues (for ProgressColumn)."""
    pushed = _parse_github_datetime(repo.get("pushed_at"))
    recency = 0.0
    if pushed:
        hours_ago = (datetime.now(timezone.utc) - pushed).total_seconds() / 3600
        recency = max(0.0, 100.0 - hours_ago * 4.0)

    stars = repo.get("stargazers_count") or 0
    star_component = min(40.0, (stars / 5000) * 40)

    issues = repo.get("open_issues_count") or 0
    issue_component = min(20.0, issues * 0.5)

    return int(min(100, recency * 0.4 + star_component + issue_component))


def _repo_tags(repo: dict, activity: int) -> list[str]:
    tags: list[str] = []
    if lang := repo.get("language"):
        tags.append(lang)
    if activity >= 70:
        tags.append("Hot")
    elif activity >= 45:
        tags.append("Active")
    else:
        tags.append("Emerging")
    if (repo.get("open_issues_count") or 0) >= 10:
        tags.append("Issues")
    if repo.get("has_discussions"):
        tags.append("Community")
    return tags[:4]


def _repos_to_dataframe(repos: list[dict]) -> pd.DataFrame:
    rows = []
    for repo in repos:
        full_name = repo.get("full_name", "")
        url = repo.get("html_url", "")
        activity = _activity_score(repo)
        rows.append(
            {
                "name": full_name,
                "url": url,
                "activity": activity,
                "last_updated": _parse_github_datetime(repo.get("pushed_at")),
                "tags": _repo_tags(repo, activity),
                "stars": repo.get("stargazers_count") or 0,
                "domain": urlparse(url).netloc.replace("www.", ""),
            }
        )
    return pd.DataFrame(rows)


def _filter_dataframe(df: pd.DataFrame, query: str) -> pd.DataFrame:
    if not query.strip():
        return df
    q = query.strip().lower()
    mask = (
        df["name"].str.lower().str.contains(q, na=False)
        | df["domain"].str.lower().str.contains(q, na=False)
        | df["tags"].apply(lambda tags: any(q in str(t).lower() for t in tags))
    )
    return df.loc[mask]


def _render_trending_table(repos: list[dict]) -> None:
    df = _repos_to_dataframe(repos)
    total = len(df)

    st.markdown(
        """
        <style>
        .trending-card {
            background: #ffffff;
            border: 1px solid #ececf3;
            border-radius: 16px;
            padding: 1.1rem 1.2rem 0.4rem 1.2rem;
            box-shadow: 0 10px 30px rgba(88, 28, 135, 0.08);
        }
        div[data-testid="stDataFrame"] {
            border: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        header_left, header_right = st.columns([1.4, 1])
        with header_left:
            st.markdown(
                f"### Repository Activity "
                f'<span style="background:#E8F1FF;color:#2563EB;padding:2px 10px;'
                f'border-radius:999px;font-size:0.78rem;font-weight:600;">'
                f"{total} Total</span>",
                unsafe_allow_html=True,
            )
            st.caption(
                "Top repositories from the last 24 hours — track momentum, "
                "language, and contribution potential."
            )
        with header_right:
            search = st.text_input(
                "Search",
                placeholder="Search repositories…",
                label_visibility="collapsed",
            )

        filtered = _filter_dataframe(df, search)

        st.dataframe(
            filtered,
            column_order=("name", "url", "activity", "last_updated", "tags", "stars"),
            column_config={
                "name": st.column_config.TextColumn(
                    "Repository",
                    help="Project name on GitHub",
                    width="medium",
                ),
                "url": st.column_config.LinkColumn(
                    "GitHub",
                    display_text="domain",
                    help="Open repository on GitHub",
                    width="small",
                ),
                "activity": st.column_config.ProgressColumn(
                    "Activity",
                    help="Blend of recent pushes, stars, and open issues",
                    format="%d%%",
                    min_value=0,
                    max_value=100,
                ),
                "last_updated": st.column_config.DateColumn(
                    "Last Updated",
                    format="MMMM D, YYYY",
                    width="medium",
                ),
                "tags": st.column_config.ListColumn(
                    "Topics",
                    help="Language and activity labels",
                    width="medium",
                ),
                "stars": st.column_config.NumberColumn(
                    "Stars",
                    format="⭐ %d",
                    width="small",
                ),
                "domain": None,
            },
            hide_index=True,
            use_container_width=True,
            selection_mode="multi-row",
            on_select="ignore",
        )

        st.caption(f"Showing {len(filtered)} of {total} repositories")


def home() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');

        .hero-title-wrap {
            width: 100%;
            display: flex;
            justify-content: center;
            align-items: center;
            text-align: center;
            margin: 0.6rem 0 1rem 0;
        }

        .hero-title {
            font-family: 'Press Start 2P', monospace;
            font-size: clamp(1.6rem, 4.2vw, 4.1rem);
            line-height: 1.06;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            background: linear-gradient(
                to bottom,
                #9BFF74 0 34%,
                #4EDB5A 34% 67%,
                #1A8D41 67% 100%
            );
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            filter:
                drop-shadow(0 2px 0 #0E4D26)
                drop-shadow(0 4px 0 #0A3A1D)
                drop-shadow(2px 0 0 #0E4D26)
                drop-shadow(-2px 0 0 #0E4D26)
                drop-shadow(0 0 10px rgba(68, 255, 122, 0.28));
            white-space: nowrap;
        }
        </style>
        <div class="hero-title-wrap">
            <div class="hero-title">APERTA-AGENT</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "Discover trending repositories and get guided from **zero knowledge** "
        "to your **first contribution**."
    )

    try:
        repos = _load_trending()
    except Exception as exc:
        st.error(f"Could not load trending repositories: {exc}")
        st.info(
            "Add a `GITHUB_TOKEN` in `.streamlit/secrets.toml` for higher rate limits."
        )
        return

    if not repos:
        st.warning("No repositories matched the trending criteria.")
        return

    _render_trending_table(repos)

    st.divider()
    st.markdown("**Next:** go to **Dashboard** to assess your skills and analyze a repository.")
