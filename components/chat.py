"""AI mentor chat — teaches without writing full solutions."""

import streamlit as st

from core.llm import mentor_reply
from core.prompts import build_mentor_system_prompt
from core.session import init_session_state


def chat() -> None:
    init_session_state()

    st.title("Clarus - AI Mentor")
    st.markdown(
        "Clarus explains concepts and guides investigation — "
        "it will **not** paste complete solutions."
    )

    ctx = st.session_state.get("repo_context")
    if not ctx:
        st.warning(
            "No repository loaded yet. Analyze a repository on the **Dashboard** first."
        )
    else:
        st.caption(f"Repository context: **{ctx.get('full_name')}**")

    active = st.session_state.get("active_issue")
    if active:
        st.info(f"Active issue: #{active.get('number')} — {active.get('title')}")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask your mentor…"):
        st.session_state.chat_history.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        system_prompt = build_mentor_system_prompt(
            readme=(ctx or {}).get("readme", ""),
            structure=(ctx or {}).get("structure", ""),
            contributing=(ctx or {}).get("contributing"),
            skill_level=st.session_state.get("skill_level"),
            repo_full_name=(ctx or {}).get("full_name"),
            active_issue=active,
        )

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                try:
                    reply = mentor_reply(
                        system_prompt,
                        st.session_state.chat_history[:-1],
                        prompt,
                    )
                except ValueError as exc:
                    reply = str(exc)
                except Exception as exc:
                    reply = f"Something went wrong: {exc}"
            st.markdown(reply)

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
