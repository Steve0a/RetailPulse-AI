from __future__ import annotations

import html
import streamlit as st


def render_progress_steps(steps: list[dict]):
    items = []
    for index, step in enumerate(steps, start=1):
        active = ' active' if step.get('active') else ''
        badge = html.escape(str(step.get('number', index)))
        title = html.escape(step.get('title', ''))
        subtitle = html.escape(step.get('subtitle', ''))
        items.append(
            f'<div class="rp-progress-card{active}">' 
            f'<div class="rp-progress-row">'
            f'<div class="rp-progress-badge{active}">{badge}</div>'
            f'<div>'
            f'<div class="rp-progress-title">{title}</div>'
            f'<div class="rp-progress-subtitle">{subtitle}</div>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    st.markdown(f'<div class="rp-grid-3">{"".join(items)}</div>', unsafe_allow_html=True)



def render_info_notice(label: str, text: str, icon: str = 'i'):
    st.markdown(
        f'''
        <div class="rp-info-notice-wrap">
            <div class="rp-info-notice rp-card-soft">
                <div class="rp-info-notice-row">
                    <div class="rp-info-notice-icon">{html.escape(icon)}</div>
                    <div>
                        <div class="rp-info-notice-label">{html.escape(label)}</div>
                        <div class="rp-info-notice-text">{html.escape(text)}</div>
                    </div>
                </div>
            </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )



def render_empty_state(icon: str, title: str, text: str):
    st.markdown(
        f'''
        <div class="rp-empty-state rp-card-soft">
            <div class="rp-empty-icon">{html.escape(icon)}</div>
            <div class="rp-empty-title">{html.escape(title)}</div>
            <div class="rp-empty-text">{html.escape(text)}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )



def render_summary_note(title: str, text: str):
    st.markdown(
        f'''
        <div class="rp-summary-note rp-card-soft">
            <div class="rp-summary-note-title">{html.escape(title)}</div>
            <div class="rp-summary-note-text">{html.escape(text)}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )



def render_horizontal_metric_bar(label: str, value: str, width: float, value_suffix: str = '', tone: str = 'blue'):
    safe_width = max(0, min(float(width), 100))
    st.markdown(
        f'''
        <div class="rp-metric-row">
            <div class="rp-metric-label">{html.escape(str(label))}</div>
            <div class="rp-metric-track"><div class="rp-metric-fill tone-{html.escape(tone)}" style="width:{safe_width}%;"></div></div>
            <div class="rp-metric-value">{html.escape(str(value))}{html.escape(value_suffix)}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )



def render_sentiment_stack_bar(label: str, positive: float, neutral: float, negative: float, total_label: str):
    pos = max(0, min(float(positive), 100))
    neu = max(0, min(float(neutral), 100))
    neg = max(0, min(float(negative), 100))
    st.markdown(
        f'''
        <div class="rp-sentiment-row">
            <div class="rp-sentiment-label">{html.escape(str(label))}</div>
            <div class="rp-sentiment-track">
                <div class="rp-sentiment-fill positive" style="width:{pos}%;"></div>
                <div class="rp-sentiment-fill neutral" style="width:{neu}%;"></div>
                <div class="rp-sentiment-fill negative" style="width:{neg}%;"></div>
            </div>
            <div class="rp-sentiment-total">{html.escape(str(total_label))}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )



def render_page_footer_note(title: str, text: str):
    st.markdown(
        f'''
        <div class="rp-footer-note">
            <div class="rp-footer-note-title">{html.escape(title)}</div>
            <div class="rp-footer-note-text">{html.escape(text)}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )
