import streamlit as st


def render_page_header(eyebrow: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="rp-page-header">
            <div class="rp-page-eyebrow">{eyebrow}</div>
            <div class="rp-page-title">{title}</div>
            <p class="rp-page-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
