from __future__ import annotations

import streamlit as st


def open_panel(title: str, subtitle: str | None = None):
    subtitle_html = f'<div class="rp-panel-subtitle">{subtitle}</div>' if subtitle else ''
    panel = st.container(key="rpChart-" + "".join(c for c in title if c.isalnum()))
    with panel:
        st.markdown(
            f"""
            <div class="rp-panel-shell">
                <div class="rp-panel-header">
                    <div class="rp-panel-title">{title}</div>{subtitle_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return st.container()



def close_panel():
    return None



def render_panel(title: str, content_function, subtitle: str | None = None):
    panel = open_panel(title, subtitle)
    with panel:
        content_function()
    close_panel()
