from __future__ import annotations

import pandas as pd
import streamlit as st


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



def _analysis_status() -> tuple[str, str]:
    processed_df = st.session_state.get("processed_reviews_df")
    if isinstance(processed_df, pd.DataFrame) and not processed_df.empty:
        return "Ready", "Analysis available"
    reviews_df = st.session_state.get("reviews_df")
    if isinstance(reviews_df, pd.DataFrame) and not reviews_df.empty:
        return "Pending", "Waiting for analysis"
    return "Not ready", "No processed review set"



def render_context_strip():
    reviews_df = st.session_state.get("reviews_df")
    reviews_loaded = len(reviews_df) if isinstance(reviews_df, pd.DataFrame) else 0
    source_label = st.session_state.get("data_source", "No reviews loaded yet")
    status_label, status_subtext = _analysis_status()
    chip_class = "ready" if status_label == "Ready" else "pending" if status_label == "Pending" else "not-ready"

    st.markdown(
        f"""
        <div class="rp-context-strip">
            <div class="rp-context-item">
                <div class="rp-context-label">Current review source</div>
                <div class="rp-context-value">{source_label}</div>
            </div>
            <div class="rp-context-item">
                <div class="rp-context-label">Reviews loaded</div>
                <div class="rp-context-value">{reviews_loaded}</div>
            </div>
            <div class="rp-context-item">
                <div class="rp-context-label">Analysis status</div>
                <div class="rp-context-chip {chip_class}">{status_label}</div>
                <div class="rp-context-subtext">{status_subtext}</div>
            </div>
            <div class="rp-context-item">
                <div class="rp-context-label">Last updated</div>
                <div class="rp-context-value">{_last_updated_text()}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
