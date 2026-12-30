import streamlit as st


def render_page_header(eyebrow: str, title: str, subtitle: str):
    meta = st.session_state.get("source_metadata") or {}
    number = str(meta.get("store_number") or "")
    store = ""
    if number.isascii() and number.isdigit():
        store = f'<div class="rp-store">Walmart Store #{number}</div>'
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
