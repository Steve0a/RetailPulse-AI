from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st


WALMART_BLUE = "#0053E2"
WALMART_YELLOW = "#FFC220"


def _format_last_processed(last_processed) -> str | None:
    if not last_processed:
        return None

    if isinstance(last_processed, datetime):
        return last_processed.strftime("%Y-%m-%d %I:%M %p")

    try:
        parsed = pd.to_datetime(last_processed, errors="coerce")
        if pd.isna(parsed):
            return None
        return parsed.strftime("%Y-%m-%d %I:%M %p")
    except Exception:
        return None


def show_data_status():
    reviews_df = st.session_state.get("reviews_df")
    processed_df = st.session_state.get("processed_reviews_df")
    data_source = st.session_state.get("data_source", "Not loaded")
    source_metadata = st.session_state.get("source_metadata", {})
    last_processed = source_metadata.get("last_processed_time")

    if not isinstance(reviews_df, pd.DataFrame) or reviews_df.empty:
        st.info("No reviews loaded yet. Start in Load Reviews.")
        return

    review_count = len(reviews_df)
    analysis_ready = isinstance(processed_df, pd.DataFrame) and not processed_df.empty
    ready_text = "Analysis ready" if analysis_ready else "Analysis not ready yet"
    processed_text = _format_last_processed(last_processed)

    details = [
        f"Current review set: {data_source}",
        f"Reviews loaded: {review_count}",
        ready_text,
    ]
    if processed_text:
        details.append(f"Last processed: {processed_text}")

    st.markdown(
        f"""
        <div style="background:#F8F9FC; border:1px solid #E8ECF5; border-left:6px solid {WALMART_BLUE}; padding:0.95rem 1rem; border-radius:14px; margin:0.5rem 0 1rem 0; color:#2f2f2f;">
            {' | '.join(details)}
        </div>
        """,
        unsafe_allow_html=True,
    )
