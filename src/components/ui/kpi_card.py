import streamlit as st


def render_kpi_card(label: str, value: str, subtext: str = "", trend: str | None = None, icon: str | None = None):
    trend_html = f'<div class="rp-kpi-trend">{trend}</div>' if trend else ""
    icon_html = f'<div class="rp-kpi-icon">{icon}</div>' if icon else ""

    st.markdown(
        f"""
        <div class="rp-kpi-card">
            <div class="rp-kpi-header">
                <div class="rp-kpi-label">{label}</div>{icon_html}
            </div>
            <div class="rp-kpi-value">{value}</div>
            <div class="rp-kpi-subtext">{subtext}</div>{trend_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_step_card(step_number: int, title: str, description: str, icon: str, tone: str = "blue", inner_html: str = ""):
    safe_tone = "step-yellow" if tone == "yellow" else "step-blue"
    st.markdown(
        f"""
        <div class="rp-step-card {safe_tone}">
            <div class="rp-step-bubble">{step_number}</div>
            <div class="rp-step-icon">{icon}</div>
            <div class="rp-step-title">{title}</div>
            <div class="rp-step-text">{description}</div>
            <div class="rp-step-inner">{inner_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
