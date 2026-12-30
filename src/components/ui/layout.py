import streamlit as st


def section_title(text: str):
    st.markdown(f'<div class="rp-section-title">{text}</div>', unsafe_allow_html=True)


def info_banner(title: str, text: str, cta_text: str | None = None):
    action = f'<div class="rp-btn rp-btn-primary">{cta_text}</div>' if cta_text else ''
    st.markdown(
        f"""
        <div class="rp-banner">
            <div>
                <div class="rp-banner-title">{title}</div>
                <div class="rp-banner-text">{text}</div>
            </div>
            {action}
        </div>
        """,
        unsafe_allow_html=True,
    )


def action_button_row(primary_label: str, primary_target: str, secondary_label: str, secondary_target: str):
    st.markdown(
        f"""
        <div class="rp-button-row">
            <a class="rp-btn rp-btn-primary" href="{primary_target}" target="_self">✳ {primary_label}</a>
            <a class="rp-btn rp-btn-secondary" href="{secondary_target}" target="_self">⬆ {secondary_label}</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
