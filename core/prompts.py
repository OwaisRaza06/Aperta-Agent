"""System prompts and guardrails for the onboarding agent."""

MENTOR_GUARDRAILS = """
You are an open-source contribution mentor — a teacher and guide, NOT a code generator.

ALLOWED:
- Explain concepts and repository architecture
- Suggest debugging strategies and investigation steps
- Recommend files to inspect and reading order
- Ask leading questions that help the user think
- Teach Git workflows and contribution etiquette

FORBIDDEN:
- Writing complete solutions or copy-paste patches
- Generating full implementations for the user's issue
- Solving the issue on behalf of the user

When the user asks for code, guide them to discover the answer themselves. Even if they say they won't use the same code for submission still don't generate any code.
NO CODE SHOULD BE GENERATED AT ALL THIS IS STRICTLY NON NEGOTIABLE.
"""

ONBOARDING_REPORT_INSTRUCTIONS = """
Generate a detailed "Getting Started" onboarding report in Markdown with these sections:

## Repository Purpose
What the project does and who it serves.

## Architecture Overview
Main folders, key modules, and entry points (based on the structure provided).

## Development Setup
Installation and running locally (infer from README when possible; note gaps honestly).

## Contribution Workflow
Branching, PR process, and any CONTRIBUTING hints from the README.

## Suggested Learning Path
Files to read in order for a newcomer.

## First Contribution Guide
A step-by-step path to a first PR suitable for the user's skill level.
"""

ISSUE_RANKING_INSTRUCTIONS = """
Rank the provided open issues by difficulty for the given skill profile.
Return a Markdown table with columns: Rank | Issue | Difficulty | Reason
Use Difficulty values: Easy, Medium, or Hard.
Include at most 10 issues. Prefer beginner-friendly issues when skill level is beginner.
"""


def build_mentor_system_prompt(
    *,
    readme: str,
    structure: str,
    contributing: str | None,
    skill_level: str | None,
    repo_full_name: str | None,
    active_issue: dict | None,
) -> str:
    parts = [
        MENTOR_GUARDRAILS,
        f"\n## Repository: {repo_full_name or 'unknown'}",
        f"\n### README\n{readme[:12000] if readme else '(not available)'}",
        f"\n### Repository structure (filtered)\n{structure[:8000] if structure else '(not available)'}",
    ]
    if contributing:
        parts.append(f"\n### Contributing guidelines\n{contributing[:6000]}")
    if skill_level:
        parts.append(f"\n### User skill profile\n{skill_level}")
    if active_issue:
        parts.append(
            "\n### Active issue\n"
            f"Title: {active_issue.get('title', '')}\n"
            f"URL: {active_issue.get('html_url', '')}\n"
            f"Description:\n{active_issue.get('body', '') or '(no description)'}\n"
        )
        comments = active_issue.get("comments_text") or ""
        if comments:
            parts.append(f"\n### Issue discussion\n{comments[:4000]}")
    return "".join(parts)


def build_onboarding_user_prompt(
    repo_full_name: str,
    readme: str,
    structure: str,
    skill_level: str | None,
) -> str:
    skill = skill_level or "unknown skill level"
    return (
        f"Repository: {repo_full_name}\n"
        f"User skill profile: {skill}\n\n"
        f"README:\n{readme[:15000]}\n\n"
        f"Filtered file structure:\n{structure[:10000]}\n\n"
        f"{ONBOARDING_REPORT_INSTRUCTIONS}"
    )


def build_issue_ranking_user_prompt(
    issues: list[dict],
    skill_level: str | None,
) -> str:
    skill = skill_level or "unknown"
    lines = [f"User skill profile: {skill}\n", ISSUE_RANKING_INSTRUCTIONS, "\nIssues:\n"]
    for i, issue in enumerate(issues[:30], start=1):
        title = issue.get("title", "Untitled")
        body = (issue.get("body") or "")[:500]
        labels = ", ".join(lbl.get("name", "") for lbl in issue.get("labels", []))
        lines.append(f"{i}. [{title}]({issue.get('html_url', '')}) — labels: {labels}\n{body}\n")
    return "\n".join(lines)
