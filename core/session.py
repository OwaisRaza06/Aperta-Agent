"""Initialize Streamlit session state keys."""

import streamlit as st

DEFAULTS = {
    "skill_profile": None,
    "skill_level": None,
    "selected_repo": None,
    "repo_analysis": None,
    "onboarding_report": None,
    "ranked_issues": None,
    "active_issue": None,
    "chat_history": [],
    "repo_context": None,
}


def init_session_state() -> None:
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value if not isinstance(value, list) else []
