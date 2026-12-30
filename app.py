import streamlit as st

from src.components.ui import (
    render_page_footer_note,
    render_app_sidebar,
    action_button_row,
    apply_theme,
    info_banner,
    render_kpi_card,
        render_step_card,
    section_title,
)

st.set_page_config(
    page_title="RetailPulse AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def render_homepage():
    st.markdown(
        """
        <section class="rp-hero">
            <div class="rp-hero-wrap">
                <div>
                    <div class="rp-title">RetailPulse AI</div>
                    <div class="rp-subtitle">Turn customer reviews into business insights using AI-powered retail analytics.</div>
                    <div class="rp-button-row">
                        <a class="rp-btn rp-btn-primary" href="/Data_Hub?demo=true" target="_self">✳ Start with Demo Reviews</a>
                        <a class="rp-btn rp-btn-secondary" href="/Data_Hub" target="_self">⬆ Upload Review File</a>
                    </div>
                </div>
                <div class="rp-hero-visual">
                    <div class="rp-visual-window">
                        <div class="rp-visual-top">
                            <div class="rp-skel" style="height:14px; width:78%; margin-top:6px;"></div>
                            <div class="rp-skel" style="height:14px; width:54%; margin-top:6px; justify-self:end;"></div>
                        </div>
                        <div class="rp-chart-grid">
                            <div class="rp-chart-panel">
                                <div class="rp-skel" style="height:12px; width:48%;"></div>
                                <div style="display:flex; gap:0.8rem; align-items:center; margin-top:0.8rem;">
                                    <div class="rp-donut"></div>
                                    <div style="flex:1; display:grid; gap:0.6rem;">
                                        <div class="rp-skel" style="height:12px; width:72%;"></div>
                                        <div class="rp-skel" style="height:12px; width:58%;"></div>
                                        <div class="rp-skel" style="height:12px; width:68%;"></div>
                                    </div>
                                </div>
                            </div>
                            <div class="rp-side-panel">
                                <div class="rp-skel" style="height:12px; width:52%;"></div>
                                <svg viewBox="0 0 220 90" style="width:100%; height:86px; margin-top:0.8rem;">
                                    <polyline fill="none" stroke="#0053E2" stroke-width="4" points="5,70 40,55 72,60 102,38 134,48 164,22 214,34" />
                                </svg>
                                <div class="rp-mini-grid">
                                    <div class="rp-mini-card"><div class="rp-skel" style="height:10px; width:60%;"></div><div class="rp-skel" style="height:26px; width:72%; margin-top:0.55rem;"></div></div>
                                    <div class="rp-mini-card"><div class="rp-skel" style="height:10px; width:58%;"></div><div class="rp-skel" style="height:26px; width:68%; margin-top:0.55rem;"></div></div>
                                    <div class="rp-mini-card"><div class="rp-skel" style="height:10px; width:54%;"></div><div class="rp-skel" style="height:26px; width:76%; margin-top:0.55rem;"></div></div>
                                    <div class="rp-mini-card"><div class="rp-skel" style="height:10px; width:52%;"></div><div class="rp-skel" style="height:26px; width:62%; margin-top:0.55rem;"></div></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="rp-step-grid">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3, gap="large")
    with col1:
        render_step_card(
            1,
            "Upload Reviews",
            "Upload a CSV file or connect Google Maps reviews so RetailPulse AI can prepare your customer feedback workspace.",
            "☁️",
            "blue",
            "<div style='display:flex; gap:0.8rem; align-items:center; justify-content:center; padding:0.4rem 0;'>"
            "<div style='width:76px;height:76px;border-radius:18px;background:#f2f7ff;border:1px solid #dfe9fb;display:flex;align-items:center;justify-content:center;font-size:1.8rem;'>📄</div>"
            "<div style='font-weight:800;color:#94A3B8;'>or</div>"
            "<div style='width:76px;height:76px;border-radius:18px;background:#fff7db;border:1px solid #fde6a4;display:flex;align-items:center;justify-content:center;font-size:1.8rem;'>📍</div>"
            "</div>"
            "<div style='display:flex;justify-content:space-between;font-weight:700;color:#334155;margin-top:0.4rem;'><span>CSV File</span><span>Google Maps</span></div>",
        )
    with col2:
        render_step_card(
            2,
            "AI Analysis",
            "RetailPulse AI organizes sentiment, customer topics, trends, and early signals into a clean decision-ready workflow.",
            "🤖",
            "yellow",
            "<div style='display:grid;grid-template-columns:110px 1fr;gap:0.8rem;align-items:center;'>"
            "<div style='width:96px;height:96px;border-radius:999px;background:conic-gradient(#22c55e 0 68%, #facc15 68% 88%, #ef4444 88% 100%);position:relative; margin:auto;'></div>"
            "<div style='display:grid;gap:0.5rem;'>"
            "<div style='display:flex;justify-content:space-between;'><span>Positive</span><strong>68%</strong></div>"
            "<div style='display:flex;justify-content:space-between;'><span>Neutral</span><strong>20%</strong></div>"
            "<div style='display:flex;justify-content:space-between;'><span>Negative</span><strong>12%</strong></div>"
            "</div></div>",
        )
    with col3:
        render_step_card(
            3,
            "Explore Insights",
            "Open dashboards, trends, sentiment views, alerts, and business recommendations built for store-level review analysis.",
            "📊",
            "blue",
            "<div style='display:grid;grid-template-columns:repeat(2,1fr);gap:0.6rem;'>"
            "<div class='rp-mini-card'><div style='font-size:0.78rem;color:#64748B;'>Total Reviews</div><div style='font-size:1.4rem;font-weight:800;color:#0A2A66;'>1,248</div></div>"
            "<div class='rp-mini-card'><div style='font-size:0.78rem;color:#64748B;'>Avg. Rating</div><div style='font-size:1.4rem;font-weight:800;color:#0A2A66;'>4.2</div></div>"
            "<div class='rp-mini-card'><div style='font-size:0.78rem;color:#64748B;'>Negative Reviews</div><div style='font-size:1.4rem;font-weight:800;color:#0A2A66;'>124</div></div>"
            "<div class='rp-mini-card'><div style='font-size:0.78rem;color:#64748B;'>Top Topics</div><div style='font-size:1.1rem;font-weight:800;color:#0A2A66;'>Staff</div></div>"
            "</div>",
        )
    st.markdown('</div>', unsafe_allow_html=True)

    info_banner(
        "AI-Powered. Data-Driven. Actionable.",
        "Make smarter decisions, improve customer experience, and drive results across your Walmart stores.",
    )


def main():
    apply_theme()
    render_app_sidebar('home')
    render_homepage()


if __name__ == "__main__":
    main()
