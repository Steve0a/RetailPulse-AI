from __future__ import annotations

import pandas as pd
import streamlit as st

NAV_ITEMS = [
    ("dashboard", "pages/3_Executive_Dashboard.py", "Dashboard", "📊"),
    ("sentiment", "pages/4_Sentiment_Deep_Dive.py", "How customers feel", "😊"),
    ("customer_topics", "pages/6_Aspect_Insights.py", "What people talk about", "🏷️"),
    ("departments", "pages/5_Department_Insights.py", "Departments", "🛒"),
    ("staff_mentions", "pages/7_Staff_Mentions.py", "Staff feedback", "👥"),
    ("trends", "pages/8_Trend_Monitor.py", "Trends", "📈"),
    ("alerts", "pages/9_Alert_System.py", "Alerts", "🔔"),
    ("load_reviews", "pages/2_Data_Hub.py", "Find a store or upload reviews", "☁️"),
]


def _ensure_sidebar_state_defaults():
    st.session_state.setdefault("reviews_df", None)
    st.session_state.setdefault("processed_reviews_df", None)
    st.session_state.setdefault("data_source", "No reviews loaded yet")
    st.session_state.setdefault("source_metadata", {})



def _last_updated_text() -> str:
    metadata = st.session_state.get("source_metadata", {}) or {}
    last_processed_time = metadata.get("last_processed_time")
    if not last_processed_time:
        return "Load reviews to get started"
    try:
        dt = pd.to_datetime(last_processed_time)
        return dt.strftime("%b %d, %Y %I:%M %p")
    except Exception:
        return "Recently updated"



def _analysis_readiness_text() -> tuple[str, str]:
    processed_df = st.session_state.get("processed_reviews_df")
    if isinstance(processed_df, pd.DataFrame) and not processed_df.empty:
        return "Ready", "Analysis available"
    reviews_df = st.session_state.get("reviews_df")
    if isinstance(reviews_df, pd.DataFrame) and not reviews_df.empty:
        return "Pending", "Process reviews in Load Reviews"
    return "Not ready", "Load reviews to begin"



def clear_current_review_set():
    for key in ["reviews_df", "processed_reviews_df", "data_source", "source_metadata"]:
        if key in st.session_state:
            del st.session_state[key]
    _ensure_sidebar_state_defaults()



def render_app_sidebar(active_page: str):
    _ensure_sidebar_state_defaults()

    reviews_df = st.session_state.get("reviews_df")
    processed_df = st.session_state.get("processed_reviews_df")
    reviews_loaded = len(reviews_df) if isinstance(reviews_df, pd.DataFrame) else 0
    source_label = st.session_state.get("data_source", "No reviews loaded yet")
    readiness_label, readiness_subtext = _analysis_readiness_text()

    with st.sidebar:
        st.markdown(
            """
            <div class="rp-sidebar-brand">
                <div class="rp-brand-row">
                    <div class="rp-brand-mark">✳</div>
                    <div>
                        <div class="rp-brand-title">RetailPulse AI</div>
                        <div class="rp-brand-subtitle">Walmart customer reviews</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="rp-sidebar-nav-wrap">', unsafe_allow_html=True)
        for key, page_path, label, icon in NAV_ITEMS:
            st.page_link(page_path, label=label)
        st.markdown("</div>", unsafe_allow_html=True)

        st.divider()
        st.caption(f"{reviews_loaded} reviews · {source_label}")
        if source_label != "Demo Walmart Data":
            if st.button("Return to sample reviews", key=f"reset_{active_page}"):
                clear_current_review_set()
                st.switch_page("app.py")
        st.page_link("https://steve0a.github.io/RetailPulse-AI/", label="Quick overview ↗")
