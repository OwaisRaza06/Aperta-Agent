import streamlit as st

from components.chat import chat
from components.dashboard import dashboard
from components.home import home
from core.session import init_session_state

st.set_page_config(
    page_title="Open Source Onboarding Agent",
    page_icon="🌱",
    layout="wide",
)

home_page = st.Page(home, title='Home', icon="🏠")
dashboard_page = st.Page(dashboard, title='Dashboard', icon="📊")
chat_page = st.Page(chat, title='Chat', icon="💬")

init_session_state()

if st.session_state.pop("navigate_to_chat", False):
    st.session_state["_nav_page"] = "Chat"

page = st.navigation(
    # "Navigate",
    # ["Home", "Dashboard", "Chat"],
    # pages=["Home", "Dashboard", "Chat"].index(
    #     st.session_state.get("_nav_page", "Home")
    # ),
    pages=[home_page, dashboard_page, chat_page],
    position='top'
)

page.run()

st.session_state["_nav_page"] = page

# st.sidebar.markdown("---")
# st.sidebar.caption("Mentor mode: guidance only, no full solutions.")

# if page == "Home":
#     home()
# elif page == "Dashboard":
#     dashboard()
# else:
#     chat()
