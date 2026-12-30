import streamlit as st


def render_page_header(eyebrow: str, title: str, subtitle: str):
    meta = st.session_state.get("source_metadata") or {}
    number = str(meta.get("store_number") or "")
    store = ""
    if number.isascii() and number.isdigit():
        store = f'<div class="rp-store">Walmart Store #{number}</div>'
    elif st.session_state.get("data_source") == "Demo Walmart Data":
        store = '<a class="rp-store" href="https://github.com/Steve0a/Walmart-cx-analysis" target="_blank" rel="noopener">Separate case study · Walmart #4553 · Kansas City, MO ↗</a>'
    st.markdown(
        f"""
        <div class="rp-page-header">
            <div class="rp-page-eyebrow">{eyebrow}</div>
            <div class="rp-page-title">{title}</div>
            <p class="rp-page-subtitle">{subtitle}</p>{store}
        </div>
        """,
        unsafe_allow_html=True,
    )
