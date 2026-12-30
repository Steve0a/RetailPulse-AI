from datetime import datetime
import pandas as pd
import streamlit as st

from src.analysis import process_reviews
from src.loaders.csv_loader import CSVUploadError, load_csv_reviews
from src.loaders.demo_loader import load_demo_reviews
from src.utils.validators import validate_reviews_df
from src.components.ui import (
    render_progress_steps,
    render_info_notice,
    render_empty_state,
    render_app_sidebar,
    apply_theme,
    info_banner,
    render_kpi_card,
    render_page_header,
    section_title,
)

st.set_page_config(page_title="Load Reviews | RetailPulse AI", page_icon="🗂️", layout="wide")

DISPLAY_COLUMN_NAMES = {
    "review_text": "Customer Comment",
    "iso_date": "Review Date",
    "rating": "Star Rating",
    "sentiment_label": "How customers feel",
    "sentiment_score": "Tone score",
}


def initialize_state():
    st.session_state.setdefault("reviews_df", None)
    st.session_state.setdefault("processed_reviews_df", None)
    st.session_state.setdefault("data_source", "Not loaded")
    st.session_state.setdefault("source_metadata", {})


def clear_current_review_set():
    for key in ["reviews_df", "processed_reviews_df", "data_source", "source_metadata"]:
        if key in st.session_state:
            del st.session_state[key]
    initialize_state()
    st.success("The current review set has been cleared.")


def save_dataset(df: pd.DataFrame, source_label: str, source_metadata: dict | None = None):
    st.session_state["reviews_df"] = df
    st.session_state["data_source"] = source_label
    st.session_state["source_metadata"] = source_metadata or {}


def process_and_store_dataset():
    reviews_df = st.session_state.get("reviews_df")
    if reviews_df is None or reviews_df.empty:
        st.error("No reviews are ready yet. Please load reviews before starting the analysis.")
        return

    existing_processed = st.session_state.get("processed_reviews_df")
    if isinstance(existing_processed, pd.DataFrame) and not existing_processed.empty:
        st.info("An earlier review analysis is already available. It will be replaced with the new reviews.")

    try:
        with st.spinner("Reviewing customer feedback and preparing the analysis..."):
            processed_df = process_reviews(reviews_df)
        st.session_state["processed_reviews_df"] = processed_df
        metadata = st.session_state.get("source_metadata", {})
        metadata["last_processed_time"] = datetime.now().isoformat()
        st.session_state["source_metadata"] = metadata
        st.success("The review analysis is ready. You can now open the dashboard pages.", icon="✅")
    except Exception:
        st.session_state["processed_reviews_df"] = None
        st.error("The reviews were uploaded, but the analysis could not be completed. Please check the file and try again.")


def validate_and_process_loaded_df(df: pd.DataFrame, source_label: str, source_metadata: dict | None = None):
    errors = validate_reviews_df(df)
    if errors:
        for error in errors:
            st.error(error)
        return

    save_dataset(df, source_label, source_metadata=source_metadata)
    st.success(f"{source_label} was loaded successfully. The reviews are ready for analysis.")
    process_and_store_dataset()


def _rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})


def _get_date_range(df: pd.DataFrame) -> str:
    if not isinstance(df, pd.DataFrame) or df.empty or "iso_date" not in df.columns:
        return "-"
    parsed_dates = pd.to_datetime(df["iso_date"], errors="coerce").dropna()
    if parsed_dates.empty:
        return "-"
    return f"{parsed_dates.min().date()} to {parsed_dates.max().date()}"


def _get_average_rating(df: pd.DataFrame) -> str:
    if not isinstance(df, pd.DataFrame) or df.empty or "rating" not in df.columns:
        return "0.0"
    ratings = pd.to_numeric(df["rating"], errors="coerce").dropna()
    if ratings.empty:
        return "0.0"
    return f"{ratings.mean():.1f}"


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


def render_source_cards():
    source = st.radio("Review source", ["Upload a CSV", "Try sample reviews"], horizontal=True)
    if source == "Upload a CSV":
        with st.container(border=True):
            st.markdown("### 📄 Upload CSV File")
            st.write("Choose a CSV file with up to 10,000 reviews (5 MB).")
            st.info("Supports CSV format with review text, rating, date, and reviewer information.")
            uploaded_file = st.file_uploader("Upload Walmart review CSV", type=["csv"], label_visibility="collapsed")
            if uploaded_file is not None:
                try:
                    with st.spinner("Loading review file..."):
                        df = load_csv_reviews(uploaded_file)
                    validate_and_process_loaded_df(df, "CSV Upload", source_metadata={"mode": "csv", "file_name": uploaded_file.name})
                except CSVUploadError as exc:
                    if str(exc) == "FILE_TOO_LARGE":
                        st.error("The file is too large to upload. Please use a CSV under 5 MB.")
                    elif str(exc) == "TOO_MANY_ROWS":
                        st.error("The file includes too many reviews at one time. Please upload 10,000 rows or fewer.")
                    else:
                        st.error("The file could not be read. Please upload a valid review CSV and try again.")
                except Exception:
                    st.error("The file could not be read. Please upload a valid review CSV and try again.")

    else:
        with st.container(border=True):
            st.markdown("### ⭐ Demo Mode")
            st.write("Load a sample Walmart review dataset to explore the app.")
            st.caption("10 sample reviews · No assigned store")
            if st.button("Load Demo Reviews", use_container_width=True, type="primary"):
                try:
                    with st.spinner("Loading demo reviews..."):
                        df = load_demo_reviews()
                    validate_and_process_loaded_df(df, "Demo Walmart Data", source_metadata={"mode": "demo"})
                except Exception:
                    st.error("The demo reviews could not be loaded right now. Please try again.")


def render_review_summary():
    reviews_df = st.session_state.get("reviews_df")
    processed_df = st.session_state.get("processed_reviews_df")
    review_count = len(reviews_df) if isinstance(reviews_df, pd.DataFrame) else 0
    data_source = st.session_state.get("data_source", "Not loaded")
    date_range = _get_date_range(reviews_df)
    avg_rating = _get_average_rating(reviews_df)

    if not review_count:
        return
    left, right = st.tabs(["Your reviews", "Latest comments"])
    with left:
        st.caption(data_source)
        k1, k2, k3 = st.columns(3, gap="small")
        with k1:
            render_kpi_card("Total Reviews", str(review_count), "Loaded into the app")
        with k2:
            render_kpi_card("Average Rating", avg_rating, "Across the current set")
        with k3:
            render_kpi_card("Date Range", date_range, "Review timeline")
        message = (
            "Your reviews are ready. Choose a page from the menu to explore them."
            if isinstance(processed_df, pd.DataFrame) and not processed_df.empty
            else "No reviews loaded yet. Choose a source above to get started."
        )
        st.info(message)

    with right:
        section_title("Latest reviews")
        preview_df = reviews_df.head(5) if isinstance(reviews_df, pd.DataFrame) and not reviews_df.empty else None
        if isinstance(preview_df, pd.DataFrame) and not preview_df.empty:
            display_df = _rename_display_columns(preview_df.copy())
            show_cols = [c for c in ["Customer Comment", "Star Rating", "Review Date"] if c in display_df.columns]
            st.dataframe(display_df[show_cols], use_container_width=True, hide_index=True)
        else:
            render_empty_state("💬", "No reviews to display", "Load reviews from any source to see a preview here.")


def render_bottom_banner():
    col1, col2 = st.columns([3.2, 1], gap="large")
    with col1:
        info_banner(
            "Your data is secure",
            "Your reviews are processed securely and are only used for analysis during this session.",
        )
    with col2:
        st.write("")
        if st.button("🗑️ Clear current review set", use_container_width=True):
            clear_current_review_set()


def _should_load_demo_from_query() -> bool:
    try:
        demo_param = st.query_params.get("demo")
        if demo_param is None:
            return False
        return str(demo_param).lower() == "true"
    except Exception:
        # Fallback for older Streamlit versions
        try:
            params = st.experimental_get_query_params()
            return params.get("demo", ["false"])[0].lower() == "true"
        except Exception:
            return False


def main():
    initialize_state()
    apply_theme()
    render_app_sidebar('load_reviews')
    
    # Handle demo loading from query params
    if _should_load_demo_from_query() and not st.session_state.get("demo_loaded_from_home", False):
        try:
            with st.spinner("Loading demo reviews..."):
                df = load_demo_reviews()
            validate_and_process_loaded_df(df, "Demo Walmart Data", source_metadata={"mode": "demo"})
            st.session_state["demo_loaded_from_home"] = True
        except Exception:
            st.error("The demo reviews could not be loaded right now. Please try again.")

    render_page_header(
        "Customer reviews",
        "Add your reviews",
        "Upload a file with review text, star ratings and dates, or explore the 10 sample reviews.",
    )
    render_source_cards()
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    render_review_summary()
    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("RetailPulse helps store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Project code on GitHub](https://github.com/Steve0a/RetailPulse-AI)")
