import streamlit as st


def open_chart_container(title: str, caption: str = ""):
    st.markdown(
        f"""
        <div class="rp-chart-card">
            <div class="rp-chart-title">{title}</div>
            <div class="rp-chart-caption">{caption}</div>
        """,
        unsafe_allow_html=True,
    )


def close_chart_container():
    st.markdown("</div>", unsafe_allow_html=True)
