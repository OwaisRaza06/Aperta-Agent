"""Dashboard — skill profile, recommendations, repo analysis, issues."""

from __future__ import annotations

import streamlit as st

from core import github
from core.llm import generate_onboarding_report, rank_issues
from core.session import init_session_state


def _derive_skill_level(language: str, experience: str, git_knowledge: str, oss_exp: str) -> str:
    exp = experience.lower()
    if "beginner" in exp or "new" in exp:
        tier = "Beginner"
    elif "intermediate" in exp:
        tier = "Intermediate"
    else:
        tier = "Advanced"
    return f"{tier} {language} Developer (Git: {git_knowledge}, OSS: {oss_exp})"


def _skill_form() -> None:
    st.subheader("1. Skill evaluation")
    with st.form("skill_assessment"):
        language = st.selectbox(
            "Primary programming language",
            ["Python", "JavaScript", "TypeScript", "Java", "Go", "Rust", "C++", "Other"],
        )
        experience = st.selectbox(
            "Experience level",
            ["Beginner", "Intermediate", "Advanced"],
        )
        git_knowledge = st.selectbox(
            "Git knowledge",
            ["Never used Git", "Basic (clone, commit, push)", "Comfortable with branches & PRs"],
        )
        oss_exp = st.selectbox(
            "Open source experience",
            ["None", "Used OSS libraries only", "Submitted issues or small PRs"],
        )
        submitted = st.form_submit_button("Save skill profile")

    if submitted:
        profile = {
            "language": language,
            "experience": experience,
            "git_knowledge": git_knowledge,
            "oss_experience": oss_exp,
        }
        st.session_state.skill_profile = profile
        st.session_state.skill_level = _derive_skill_level(
            language, experience, git_knowledge, oss_exp
        )
        st.success(f"Profile saved: **{st.session_state.skill_level}**")

    if st.session_state.skill_level:
        st.info(f"Current profile: {st.session_state.skill_level}")


def _recommendations() -> None:
    st.subheader("2. Repository recommendations")
    profile = st.session_state.skill_profile
    if not profile:
        st.caption("Complete the skill evaluation to see curated repositories.")
        return

    if st.button("Find repositories for me", type="primary"):
        with st.spinner("Searching GitHub…"):
            try:
                st.session_state.recommended_repos = github.recommend_repositories(
                    profile["language"],
                    profile["experience"],
                )
            except Exception as exc:
                st.error(f"Recommendation search failed: {exc}")
                return

    repos = st.session_state.get("recommended_repos") or []
    for repo in repos:
        st.markdown(
            f"**[{repo.get('full_name')}]({repo.get('html_url')})** — "
            f"⭐ {repo.get('stargazers_count', 0)} · {repo.get('language') or '—'}"
        )
        if st.button("Analyze this repo", key=f"analyze_{repo.get('full_name')}"):
            st.session_state.pending_repo_url = repo.get("html_url", "")


def _ingest_repository() -> None:
    st.subheader("3. Analyze a repository")
    default_url = st.session_state.pop("pending_repo_url", "")
    repo_url = st.text_input(
        "GitHub repository URL",
        value=default_url,
        placeholder="https://github.com/owner/repository",
    )

    if st.button("Generate onboarding report", type="primary"):
        parsed = github.parse_github_url(repo_url)
        if not parsed:
            st.error("Enter a valid GitHub URL (https://github.com/owner/repo).")
            return

        owner, repo = parsed
        with st.spinner("Fetching repository and generating report…"):
            try:
                ctx = github.load_repo_context(owner, repo)
                report = generate_onboarding_report(
                    ctx["full_name"],
                    ctx["readme"],
                    ctx["structure"],
                    st.session_state.skill_level,
                )
                issues = github.get_open_issues(owner, repo)
                ranked = rank_issues(issues, st.session_state.skill_level)

                st.session_state.selected_repo = ctx
                st.session_state.repo_context = ctx
                st.session_state.onboarding_report = report
                st.session_state.open_issues = issues
                st.session_state.ranked_issues = ranked
            except ValueError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")


def _show_report_and_issues() -> None:
    report = st.session_state.get("onboarding_report")
    if not report:
        return

    st.subheader("4. Getting started report")
    repo = st.session_state.get("selected_repo") or {}
    st.markdown(f"Repository: **[{repo.get('full_name', '')}]({repo.get('html_url', '')})**")
    st.markdown(report)

    st.subheader("5. Issue difficulty ranking")
    ranked = st.session_state.get("ranked_issues")
    if ranked:
        st.markdown(ranked)

    issues = st.session_state.get("open_issues") or []
    if not issues:
        st.caption("No open issues to work on.")
        return

    st.markdown("**Work on an issue** (loads context into Chat):")
    for issue in issues[:15]:
        number = issue.get("number")
        title = issue.get("title", "Untitled")
        labels = ", ".join(lbl.get("name", "") for lbl in issue.get("labels", []))
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"#{number} **{title}** — _{labels}_")
        with col2:
            if st.button("Work on this", key=f"issue_{number}"):
                owner = repo["owner"]
                repo_name = repo["repo"]
                with st.spinner("Loading issue context…"):
                    try:
                        full_issue = github.get_issue_with_comments(
                            owner, repo_name, number
                        )
                        st.session_state.active_issue = full_issue
                        intro = (
                            f"I've selected issue #{number}: **{title}**. "
                            "Guide me step by step — don't write the full solution."
                        )
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": intro}
                        )
                        st.session_state.navigate_to_chat = True
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not load issue: {exc}")


def dashboard() -> None:
    init_session_state()
    st.title("Dashboard")
    st.markdown("Evaluate your skills, pick a repository, and get an onboarding report.")

    _skill_form()
    st.divider()
    _recommendations()
    st.divider()
    _ingest_repository()
    st.divider()
    _show_report_and_issues()
