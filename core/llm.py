"""OpenRouter client for Mistral Nemo."""

from __future__ import annotations

from typing import Any

import requests
import streamlit as st

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "mistralai/mistral-nemo"


def _api_key() -> str | None:
    return st.secrets.get("OPENROUTER_API_KEY") or st.secrets.get("openrouter_api_key")


def chat_completion(
    messages: list[dict[str, str]],
    *,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.4,
    max_tokens: int = 4096,
) -> str:
    api_key = _api_key()
    if not api_key:
        raise ValueError(
            "OpenRouter API key missing. Add OPENROUTER_API_KEY to .streamlit/secrets.toml"
        )

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/aperta",
        "X-Title": "Open Source Onboarding Agent",
    }
    response = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def generate_onboarding_report(
    repo_full_name: str,
    readme: str,
    structure: str,
    skill_level: str | None,
) -> str:
    from core.prompts import build_onboarding_user_prompt

    user_prompt = build_onboarding_user_prompt(repo_full_name, readme, structure, skill_level)
    messages = [
        {
            "role": "system",
            "content": "You are an expert open-source mentor who writes clear onboarding guides.",
        },
        {"role": "user", "content": user_prompt},
    ]
    return chat_completion(messages, temperature=0.3, max_tokens=4096)


def rank_issues(issues: list[dict], skill_level: str | None) -> str:
    from core.prompts import build_issue_ranking_user_prompt

    if not issues:
        return "No open issues found for this repository."

    user_prompt = build_issue_ranking_user_prompt(issues, skill_level)
    messages = [
        {
            "role": "system",
            "content": "You help newcomers pick appropriate first issues in open source projects.",
        },
        {"role": "user", "content": user_prompt},
    ]
    return chat_completion(messages, temperature=0.2, max_tokens=2048)


def mentor_reply(
    system_prompt: str,
    chat_history: list[dict[str, str]],
    user_message: str,
) -> str:
    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for entry in chat_history:
        role = entry.get("role")
        content = entry.get("content")
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_message})
    return chat_completion(messages, temperature=0.5, max_tokens=2048)
