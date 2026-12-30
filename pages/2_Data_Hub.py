import pandas as pd
import streamlit as st

from src.report import about, metrics, prepare, reset, source, start
from src.loaders.csv_loader import CSVUploadError, load_csv_reviews
from src.utils.validators import validate_reviews_df
from src.demo_start import demo

start("Upload")
with st.container(key="source"):
    st.subheader("Choose a review set", anchor=False)
    mode = st.radio(
        "Source",
        ["Upload a CSV", "Sample reviews"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if mode == "Upload a CSV":
        st.write(
            "Use columns named review_text, rating and iso_date. Reviewer names are optional."
        )
        st.caption("Up to 10,000 rows and 5 MB. Use non-sensitive data only.")
        file = st.file_uploader(
            "Review file", type=["csv"], label_visibility="collapsed"
        )
        if file and st.button(
            "Use these reviews", icon=":material/check:", type="primary"
        ):
            try:
                file.seek(0)
                df = load_csv_reviews(file)
                errors = validate_reviews_df(df)
                if errors:
                    for error in errors:
                        st.error(error.split(" or connect to Google Maps")[0])
                else:
                    from src.analysis import process_reviews

                    with st.spinner("Preparing reviews…"):
                        processed = process_reviews(df)
                    if processed.empty:
                        raise ValueError()
                    reset()
                    st.session_state.update(
                        reviews_df=df,
                        processed_reviews_df=processed,
                        data_source="CSV Upload",
                        source_metadata={"mode": "csv"},
                    )
            except CSVUploadError as e:
                st.error("Keep the file under 5 MB and 10,000 rows.")
            except Exception:
                st.error(
                    "Could not process this CSV. Check the column names, dates and ratings. Your previous reviews are unchanged."
                )
    else:
        st.caption("Explore 10 sample Walmart reviews without uploading a file.")
        if st.button("Use sample reviews", icon=":material/check:", type="primary"):
            df, processed = demo("role-tags-v2")
            reset()
            st.session_state.update(
                reviews_df=df,
                processed_reviews_df=processed,
                data_source="Demo Walmart Data",
                source_metadata={"mode": "demo"},
            )
    if st.session_state.get("processed_reviews_df") is not None:
        st.page_link(
            "pages/3_Executive_Dashboard.py",
            label="Open overview",
            icon=":material/arrow_forward:",
        )
        if st.session_state.data_source != "Demo Walmart Data" and st.button(
            "Clear uploaded reviews", icon=":material/delete_outline:"
        ):
            for k in (
                "reviews_df",
                "processed_reviews_df",
                "data_source",
                "source_metadata",
            ):
                st.session_state.pop(k, None)
            reset()
            st.switch_page("pages/3_Executive_Dashboard.py")
if st.session_state.get("processed_reviews_df") is not None:
    df = prepare(st.session_state.processed_reviews_df)
    source(df)
    metrics(df)
    st.subheader("Latest comments", anchor=False)
    st.dataframe(
        df.sort_values("Date", ascending=False)[["iso_date", "Stars", "review_text"]]
        .head(5)
        .rename(columns={"iso_date": "Date", "review_text": "Comment"}),
        hide_index=True,
        width="stretch",
    )
about()
