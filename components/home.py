"""Home page — trending repositories."""

import streamlit as st

from core.github import get_trending_repos


@st.cache_data(ttl=3600, show_spinner=False)
def _load_trending():
    return get_trending_repos(limit=10)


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

    st.subheader("Trending repositories (last 24 hours)")
    st.caption("Highly starred repos created or updated in the past day.")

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

    rows = []
    for repo in repos:
        rows.append(
            {
                "Repository": repo.get("full_name", ""),
                "Stars": repo.get("stargazers_count", 0),
                "Language": repo.get("language") or "—",
                "URL": repo.get("html_url", ""),
            }
        )

    st.dataframe(
        rows,
        column_config={
            "URL": st.column_config.LinkColumn("GitHub"),
        },
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.markdown("**Next:** go to **Dashboard** to assess your skills and analyze a repository.")
