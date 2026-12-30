from __future__ import annotations

import streamlit as st

WALMART_BLUE = "#0053E2"
WALMART_BLUE_DARK = "#0A2A66"
WALMART_BLUE_SOFT = "#EAF2FF"
WALMART_YELLOW = "#FFC220"
WALMART_YELLOW_SOFT = "#E7F1FF"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F7F9FC"
TEXT = "#0F172A"
TEXT_MUTED = "#5B6475"
BORDER = "#E5EAF3"
SHADOW = "0 12px 34px rgba(15, 23, 42, 0.07)"
RADIUS_LG = "24px"
RADIUS_MD = "18px"
RADIUS_SM = "14px"


def _tokens_css() -> str:
    return f"""
    :root {{
        --rp-blue: {WALMART_BLUE};
        --rp-blue-dark: {WALMART_BLUE_DARK};
        --rp-blue-soft: {WALMART_BLUE_SOFT};
        --rp-yellow: {WALMART_YELLOW};
        --rp-yellow-soft: {WALMART_YELLOW_SOFT};
        --rp-surface: {SURFACE};
        --rp-surface-alt: {SURFACE_ALT};
        --rp-text: {TEXT};
        --rp-text-muted: {TEXT_MUTED};
        --rp-border: {BORDER};
        --rp-shadow: {SHADOW};
        --rp-radius-lg: {RADIUS_LG};
        --rp-radius-md: {RADIUS_MD};
        --rp-radius-sm: {RADIUS_SM};
    }}
    """



def _layout_css() -> str:
    return """
    .stApp {
        background: linear-gradient(180deg, #fbfcff 0%, #f6f8fc 100%);
        color: var(--rp-text);
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2rem;
        max-width: 1320px;
    }
    h1, h2, h3 {
        color: var(--rp-blue-dark);
        letter-spacing: -0.02em;
    }
    p, li, label, div[data-testid="stMarkdownContainer"] p {
        color: var(--rp-text-muted);
    }
    .rp-panel-shell {
        margin-bottom: 0.35rem;
    }
    .rp-panel-header {
        display: flex;
        flex-direction: column;
        gap: 0.18rem;
        padding: 0 0.1rem;
    }
    .rp-panel-title {
        font-size: 1.02rem;
        font-weight: 800;
        color: var(--rp-blue-dark) !important;
        line-height: 1.3;
    }
    .rp-panel-subtitle {
        font-size: 0.9rem;
        color: var(--rp-text-muted) !important;
        line-height: 1.45;
    }
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stVerticalBlockBorderWrapper"]) {
        width: 100%;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 22px !important;
        border: 1px solid var(--rp-border) !important;
        background: rgba(255,255,255,0.96) !important;
        box-shadow: var(--rp-shadow) !important;
        padding: 0.2rem 0.25rem !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        padding: 0.45rem 0.55rem 0.55rem 0.55rem !important;
    }
    .rp-card-soft {
        background: rgba(255,255,255,0.96);
        border: 1px solid var(--rp-border);
        border-radius: 22px;
        box-shadow: var(--rp-shadow);
    }
    .rp-flex-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }
    .rp-grid-3 {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem;
        margin: 1rem 0 1.2rem 0;
    }
    .rp-text-strong {
        color: var(--rp-blue-dark) !important;
        font-weight: 700;
    }
    .rp-muted-small {
        color: var(--rp-text-muted) !important;
        font-size: 0.9rem;
    }
    .rp-list-note {
        display: grid;
        gap: 0.9rem;
        color: #475569;
        line-height: 1.6;
    }
    .rp-progress-card {
        background: rgba(255,255,255,0.96);
        border: 1px solid var(--rp-border);
        border-radius: 18px;
        padding: 1rem 1.05rem;
        box-shadow: var(--rp-shadow);
    }
    .rp-progress-card.active {
        border-color: rgba(0,83,226,0.35);
        background: #f8fbff;
    }
    .rp-progress-row, .rp-info-notice-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }
    .rp-progress-badge, .rp-info-notice-icon {
        width: 38px;
        height: 38px;
        border-radius: 999px;
        background: #E9EEF8;
        color: #475569;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        flex: 0 0 auto;
    }
    .rp-progress-badge.active, .rp-info-notice-icon {
        background: var(--rp-blue);
        color: white;
    }
    .rp-progress-title, .rp-info-notice-label, .rp-summary-note-title, .rp-empty-title, .rp-footer-note-title {
        color: var(--rp-blue-dark) !important;
        font-weight: 800;
    }
    .rp-progress-subtitle, .rp-info-notice-text, .rp-summary-note-text, .rp-empty-text, .rp-footer-note-text {
        color: var(--rp-text-muted) !important;
    }
    .rp-info-notice-wrap {
        display: flex;
        justify-content: flex-end;
        margin-bottom: 0.35rem;
    }
    .rp-info-notice {
        padding: 0.9rem 1rem;
        min-width: 240px;
        max-width: 320px;
    }
    .rp-empty-state {
        min-height: 190px;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 1.2rem;
    }
    .rp-empty-icon {
        font-size: 3rem;
        margin-bottom: 0.4rem;
    }
    .rp-summary-note {
        margin: 0.7rem 0 1.1rem 0;
        background: #F8FBFF;
        padding: 1rem 1.1rem;
    }
    .rp-summary-note-text, .rp-footer-note-text {
        margin-top: 0.55rem;
        line-height: 1.65;
    }
    .rp-metric-row, .rp-sentiment-row {
        display: grid;
        grid-template-columns: 120px 1fr 56px;
        gap: 0.8rem;
        align-items: center;
        padding: 0.42rem 0;
    }
    .rp-metric-label, .rp-sentiment-label {
        font-weight: 600;
        color: var(--rp-blue-dark) !important;
    }
    .rp-metric-track, .rp-sentiment-track {
        background: #EEF2F8;
        border-radius: 999px;
        overflow: hidden;
    }
    .rp-metric-track {
        height: 8px;
    }
    .rp-metric-fill {
        height: 100%;
        border-radius: 999px;
        background: var(--rp-blue);
    }
    .rp-metric-fill.tone-green { background: #22C55E; }
    .rp-metric-fill.tone-yellow { background: var(--rp-yellow); }
    .rp-metric-fill.tone-red { background: #EF4444; }
    .rp-metric-value, .rp-sentiment-total {
        font-weight: 700;
        color: #334155;
    }
    .rp-sentiment-track {
        height: 10px;
        display: flex;
    }
    .rp-sentiment-fill.positive { background: #22C55E; }
    .rp-sentiment-fill.neutral { background: var(--rp-yellow); }
    .rp-sentiment-fill.negative { background: #EF4444; }
    .rp-footer-note {
        border-top: 1px solid #EEF2F8;
        margin-top: 0.75rem;
        padding-top: 0.9rem;
    }
    @media (max-width: 1100px) {
        .rp-context-strip, .rp-grid-3 {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    @media (max-width: 700px) {
        .rp-context-strip, .rp-grid-3 {
            grid-template-columns: 1fr;
        }
    }
    """



def _sidebar_css() -> str:
    return """
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f7f9fd 100%);
        border-right: 1px solid var(--rp-border);
    }
    [data-testid="stSidebarNavItems"] {
        display: none !important;
    }
    [data-testid="stSidebarNav"] {
        padding-top: 0.75rem;
    }
    [data-testid="stSidebarNav"] ul {
        gap: 0.25rem;
    }
    [data-testid="stSidebarNav"] a {
        border-radius: 16px;
        color: #25314d;
        padding: 0.72rem 0.9rem;
        font-weight: 600;
        margin: 0.16rem 0;
    }
    [data-testid="stSidebarNav"] a:hover {
        background: #eef4ff;
        color: var(--rp-blue);
    }
    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: var(--rp-blue-soft);
        color: var(--rp-blue);
        box-shadow: inset 0 0 0 1px rgba(0,83,226,0.08);
    }
    .rp-sidebar-brand {
        background: linear-gradient(135deg, var(--rp-blue) 0%, #2b77f3 100%);
        border-radius: 0 0 22px 22px;
        padding: 1.3rem 1.1rem 1.15rem 1.1rem;
        margin: -1rem -1rem 1rem -1rem;
        color: white;
        box-shadow: 0 14px 32px rgba(0, 83, 226, 0.18);
    }
    .rp-brand-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }
    .rp-brand-mark {
        width: 40px;
        height: 40px;
        border-radius: 14px;
        background: rgba(255,255,255,0.18);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    }
    .rp-brand-title {
        color: white !important;
        font-size: 1.5rem;
        font-weight: 800;
        line-height: 1;
        margin: 0;
    }
    .rp-brand-subtitle {
        color: rgba(255,255,255,0.88) !important;
        font-size: 0.92rem;
        margin-top: 0.35rem;
    }
    .rp-status-card {
        background: rgba(255,255,255,0.96);
        border: 1px solid var(--rp-border);
        border-radius: 18px;
        padding: 1rem;
        box-shadow: var(--rp-shadow);
        margin-top: 1rem;
    }
    .rp-status-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: var(--rp-blue-dark) !important;
        margin-bottom: 0.9rem;
    }
    .rp-status-icon {
        width: 58px;
        height: 58px;
        border-radius: 999px;
        background: #eef4ff;
        color: var(--rp-blue);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.45rem;
        margin-bottom: 0.8rem;
    }
    .rp-status-number {
        font-size: 2rem;
        font-weight: 800;
        color: var(--rp-blue-dark) !important;
        line-height: 1;
    }
    .rp-status-label {
        color: #18a957 !important;
        font-weight: 700;
        margin-top: 0.25rem;
    }
    .rp-status-muted {
        font-size: 0.9rem;
        color: var(--rp-text-muted) !important;
        margin-top: 0.6rem;
    }
    .rp-status-stat-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
        margin-bottom: 0.9rem;
    }
    .rp-status-stack {
        display: grid;
        gap: 0.8rem;
    }
    .rp-status-item-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #7B8798 !important;
        font-weight: 700;
        margin-bottom: 0.24rem;
    }
    .rp-status-item-value {
        color: var(--rp-blue-dark) !important;
        font-size: 0.95rem;
        font-weight: 700;
        line-height: 1.4;
        word-break: break-word;
    }
    .rp-readiness-chip {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 999px;
        padding: 0.28rem 0.62rem;
        font-size: 0.82rem;
        font-weight: 800;
    }
    .rp-readiness-chip.ready {
        background: #EAF9F0;
        color: #15803D !important;
    }
    .rp-readiness-chip.pending {
        background: #E7F1FF;
        color: #A16207 !important;
    }
    """



def _analytics_css() -> str:
    return """
    .rp-context-strip {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 1rem;
        background: rgba(255,255,255,0.96);
        border: 1px solid var(--rp-border);
        border-radius: 22px;
        padding: 1rem 1.1rem;
        box-shadow: var(--rp-shadow);
        margin: 0.1rem 0 1rem 0;
    }
    .rp-context-item {
        min-width: 0;
    }
    .rp-context-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #7B8798 !important;
        font-weight: 700;
        margin-bottom: 0.38rem;
    }
    .rp-context-value {
        color: var(--rp-blue-dark) !important;
        font-size: 1.02rem;
        font-weight: 800;
        line-height: 1.25;
        word-break: break-word;
    }
    .rp-context-subtext {
        color: var(--rp-text-muted) !important;
        font-size: 0.84rem;
        margin-top: 0.24rem;
    }
    .rp-context-chip {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 999px;
        padding: 0.28rem 0.65rem;
        font-size: 0.82rem;
        font-weight: 800;
        width: fit-content;
    }
    .rp-context-chip.ready {
        background: #EAF9F0;
        color: #15803D !important;
    }
    .rp-context-chip.pending {
        background: #E7F1FF;
        color: #A16207 !important;
    }
    .rp-context-chip.not-ready {
        background: #FEECEC;
        color: #B91C1C !important;
    }
    .rp-section-title {
        font-size: 1.08rem;
        font-weight: 800;
        color: var(--rp-blue-dark) !important;
        margin: 0.4rem 0 0.75rem 0;
    }
    .rp-banner {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        border-radius: 22px;
        padding: 1.2rem 1.3rem;
        background: linear-gradient(180deg, #fbfdff 0%, #f4f8ff 100%);
        border: 1px solid #dbe7fb;
        box-shadow: var(--rp-shadow);
        margin-top: 1rem;
    }
    .rp-banner-title {
        color: var(--rp-blue-dark) !important;
        font-size: 1.05rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .rp-banner-text {
        color: var(--rp-text-muted) !important;
        font-size: 0.98rem;
    }
    """



def _homepage_css() -> str:
    return """
    .rp-hero {
        background: var(--rp-surface);
        border-radius: 30px;
        padding: 2.5rem 2.4rem;
        box-shadow: var(--rp-shadow);
        border: 1px solid rgba(229,234,243,0.9);
        margin-bottom: 1.5rem;
    }
    .rp-hero-wrap {
        display: grid;
        grid-template-columns: 1.15fr 0.85fr;
        gap: 1.75rem;
        align-items: center;
    }
    .rp-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        border-radius: 999px;
        background: var(--rp-yellow-soft);
        color: #7a5600 !important;
        padding: 0.42rem 0.8rem;
        font-size: 0.86rem;
        font-weight: 700;
        margin-bottom: 1rem;
    }
    .rp-title {
        font-size: clamp(2.6rem, 5vw, 4.4rem);
        line-height: 0.95;
        font-weight: 900;
        color: var(--rp-blue-dark) !important;
        margin: 0 0 0.8rem 0;
    }
    .rp-subtitle {
        font-size: 1.35rem;
        line-height: 1.45;
        color: var(--rp-text-muted) !important;
        max-width: 700px;
        margin-bottom: 1.4rem;
    }
    .rp-button-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.9rem;
        margin-top: 0.35rem;
    }
    .rp-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.92rem 1.28rem;
        border-radius: 16px;
        font-weight: 700;
        text-decoration: none;
        border: 1px solid var(--rp-border);
        transition: all 180ms ease;
    }
    .rp-btn-primary {
        background: linear-gradient(135deg, var(--rp-blue) 0%, #2b77f3 100%);
        color: white !important;
        box-shadow: 0 12px 28px rgba(0,83,226,0.18);
        border-color: rgba(0,83,226,0.05);
    }
    .rp-btn-secondary {
        background: white;
        color: var(--rp-blue-dark) !important;
    }
    .rp-hero-visual {
        min-height: 320px;
        border-radius: 26px;
        background: linear-gradient(180deg, #f3f7ff 0%, #eef4ff 100%);
        border: 1px solid #dbe6fb;
        position: relative;
        overflow: hidden;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.6);
    }
    .rp-visual-window {
        position: absolute;
        inset: 1.2rem;
        border-radius: 22px;
        background: white;
        border: 1px solid #dfe7f7;
        box-shadow: 0 12px 26px rgba(15,23,42,0.05);
    }
    .rp-visual-top {
        height: 54px;
        border-bottom: 1px solid #eef2f8;
        display: grid;
        grid-template-columns: 1.3fr 1fr;
        gap: 0.9rem;
        padding: 0.9rem 1rem;
    }
    .rp-skel, .rp-mini-card { border-radius: 12px; }
    .rp-skel { background: #eef3fb; }
    .rp-chart-grid {
        display: grid;
        grid-template-columns: 1.1fr 0.9fr;
        gap: 1rem;
        padding: 1rem;
    }
    .rp-chart-panel, .rp-side-panel {
        background: #fbfcff;
        border: 1px solid #edf1f8;
        border-radius: 18px;
        padding: 1rem;
        min-height: 205px;
    }
    .rp-donut {
        width: 110px;
        height: 110px;
        border-radius: 999px;
        background: conic-gradient(var(--rp-blue) 0 56%, var(--rp-yellow) 56% 78%, #d9e2f7 78% 100%);
        position: relative;
        margin-top: 0.8rem;
    }
    .rp-donut:after {
        content: '';
        position: absolute;
        inset: 24px;
        border-radius: 999px;
        background: white;
    }
    .rp-mini-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.7rem;
        margin-top: 0.9rem;
    }
    .rp-mini-card {
        border: 1px solid #ebf0f8;
        background: white;
        padding: 0.75rem;
        min-height: 72px;
    }
    .rp-step-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1.2rem;
        margin: 1.15rem 0 1.45rem 0;
    }
    .rp-step-card {
        background: white;
        border-radius: 26px;
        padding: 1.4rem 1.4rem 1.2rem 1.4rem;
        border: 1.5px solid var(--rp-border);
        box-shadow: var(--rp-shadow);
        height: 100%;
        position: relative;
    }
    .rp-step-card.step-blue { border-color: rgba(0,83,226,0.45); }
    .rp-step-card.step-yellow { border-color: rgba(255,194,32,0.55); }
    @media (max-width: 980px) {
        .rp-hero-wrap, .rp-chart-grid, .rp-step-grid {
            grid-template-columns: 1fr;
        }
    }
    """



def _review_cards_css():
    return """
    .rp-page-header {margin: .75rem 0 1.1rem}
    .rp-page-eyebrow {color:#0053e2;font-size:.77rem;font-weight:750;letter-spacing:.085em;text-transform:uppercase}
    .rp-page-title {font-size:clamp(1.8rem,3.7vw,2.55rem);font-weight:760;letter-spacing:-.04em;line-height:1.2;color:#0a2a56}
    .rp-store {font-weight:600;color:#164f9f;font-size:.91rem;text-decoration:none}
    .rp-store:hover {text-decoration:underline}
    .rp-kpi-card,.rp-step-card,.rp-summary-note,.rp-card-soft,.rp-progress-card,.rp-banner,
    [class*="st-key-rpChart"] {
        border:0!important;border-radius:18px;background:white;
        padding:1.1rem;box-shadow:0 3px 16px #1738640c,0 1px 3px #17386409;
        min-width:0;
    }
    .rp-kpi-header{display:flex;align-items:center;gap:.55rem;min-height:34px}
    .rp-kpi-header:before,.rp-panel-title:before{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;background:#0053e2;box-shadow:0 0 0 5px #e6f0ff;margin:0 6px;flex-shrink:0}
    .rp-panel-title:before{margin-right:14px}
    .rp-kpi-label{color:#3a5576;font-size:.91rem;font-weight:620}
    .rp-kpi-value{font-size:clamp(1.55rem,2.5vw,2rem);font-weight:740;color:#102e55;font-variant-numeric:tabular-nums;letter-spacing:-.03em;overflow-wrap:anywhere}
    .rp-kpi-subtext{color:#536883;font-size:.84rem}
    .rp-summary-note,.rp-banner,.rp-info-notice{background:linear-gradient(110deg,#e5f0ff,#f9fcff);border:none;border-radius:16px}
    .rp-readiness-chip.pending,.rp-context-chip.pending{background:#e7f1ff;color:#104a91!important}
    .rp-sentiment-fill.neutral,.rp-metric-fill.tone-yellow{background:#7086a4}
    @media (prefers-reduced-motion:no-preference) {
        @keyframes rpArrive {from {opacity:.15;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
        @keyframes rpPulse {50%{box-shadow:0 0 0 6px #e1edff,0 0 15px #0053e255}}
        .rp-kpi-card,.rp-step-card,.rp-summary-note,.rp-card-soft,.rp-progress-card,[class*="st-key-rpChart"] {
            animation:rpArrive .36s ease-out;transition:transform .25s ease,box-shadow .25s ease
        }
        .rp-kpi-card:hover,.rp-step-card:hover,.rp-summary-note:hover,.rp-card-soft:hover,.rp-progress-card:hover,
        [class*="st-key-rpChart"]:is(:hover,:focus-within){transform:translateY(-3px);box-shadow:0 9px 26px #0053e21a,0 0 0 1px #0053e221}
        .rp-kpi-card:hover .rp-kpi-header:before,.rp-panel-title:hover:before{animation:rpPulse 1.7s ease 2}
    }
    """


def apply_theme():
    css = "\n".join([
        _tokens_css(),
        _layout_css(),
        _sidebar_css(),
        _analytics_css(),
        _homepage_css(),
        _review_cards_css(),
    ])
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
