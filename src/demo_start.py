import streamlit as st


@st.cache_data(show_spinner=False)
def demo(version):
    from src.loaders.demo_loader import load_demo_reviews
    from src.analysis import process_reviews

    reviews = load_demo_reviews()
    return reviews, process_reviews(reviews)


def ensure_demo():
    if st.session_state.get("processed_reviews_df") is not None:
        return
    if st.session_state.get("reviews_df") is not None:
        return
    try:
        with st.spinner("Preparing Walmart reviews…"):
            reviews, results = demo("reviews-v3")
    except Exception:
        st.warning("The review analysis could not start. You can still explore the public dashboard.")
        st.link_button("Open review explorer", "https://steve0a.github.io/RetailPulse-AI/")
        st.stop()
    st.session_state.update(reviews_df=reviews, processed_reviews_df=results,
                            data_source="Demo Walmart Data",
                            source_metadata={"mode": "demo", "last_processed_time": "Sample data"})

