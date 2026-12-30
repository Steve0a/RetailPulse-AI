"""Shared report navigation. Page links retain the active review set."""

import streamlit as st

NAV_ITEMS = [
    ("pages/3_Executive_Dashboard.py", "Overview", "dashboard"),
    ("pages/4_Sentiment_Deep_Dive.py", "Feedback", "chat_bubble"),
    ("pages/5_Department_Insights.py", "Departments", "storefront"),
    ("pages/6_Aspect_Insights.py", "Topics", "sell"),
    ("pages/7_Staff_Mentions.py", "Staff", "group"),
    ("pages/8_Trend_Monitor.py", "Trends", "show_chart"),
    ("pages/9_Alert_System.py", "Alerts", "notifications"),
    ("pages/2_Data_Hub.py", "Upload", "upload_file"),
]


def render_app_sidebar(active_page=None):
    st.markdown(
        """<div class="rphead"><div class="rplogo"><svg viewBox="-20 -20 40 40" width="34" height="34" aria-hidden="true"><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(0)"/><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(60)"/><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(120)"/><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(180)"/><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(240)"/><rect x="-2.3" y="-19" width="4.6" height="12" fill="#ffc220" rx="2.3" transform="rotate(300)"/></svg>RetailPulse</div>
    <a href="https://steve0a.github.io/RetailPulse-AI/">Quick overview ↗</a></div>""",
        unsafe_allow_html=True,
    )
    with st.container(horizontal=True, key="route"):
        for path, label, icon in NAV_ITEMS:
            st.page_link(path, label=label, icon=f":material/{icon}:", width="content")
