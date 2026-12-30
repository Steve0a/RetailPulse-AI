import pandas as pd
import plotly.express as px
import streamlit as st

from src.components.dashboard_helpers import get_primary_metrics, get_top_aspects, build_executive_summary
from src.utils.processed_validators import PROCESSED_REVIEW_COLUMNS, validate_processed_reviews
from src.components.ui import (
    render_summary_note,
    render_horizontal_metric_bar,
    open_panel,
    render_kpi_grid,
    render_context_strip,
    render_app_sidebar,
    apply_theme,
    info_banner,
    render_kpi_card,
    render_page_header,
        section_title,
)

st.set_page_config(page_title="Executive Dashboard | RetailPulse AI", page_icon="📊", layout="wide")

WALMART_BLUE = "#0053E2"
WALMART_YELLOW = "#FFC220"
WALMART_GREEN = "#16A34A"
WALMART_RED = "#EF4444"
WALMART_GRAY = "#94A3B8"


def load_processed_df() -> pd.DataFrame:
    df = st.session_state.get("processed_reviews_df")
    if df is None or df.empty:
        st.warning("No processed Walmart review data was found. Please load Walmart review data in the Data Hub first.")
        st.stop()

    is_valid, _ = validate_processed_reviews(df, PROCESSED_REVIEW_COLUMNS)
    if not is_valid:
        st.error("This page needs the review analysis to be refreshed. Please return to Load Reviews and process the reviews again.")
        st.stop()

    return df.copy()


def _last_updated_text() -> str:
    metadata = st.session_state.get("source_metadata", {}) or {}
    last_processed_time = metadata.get("last_processed_time")
    if not last_processed_time:
        return "Just now"
    try:
        dt = pd.to_datetime(last_processed_time)
        return dt.strftime("%b %d, %Y %I:%M %p")
    except Exception:
        return "Recently updated"


def build_sentiment_chart(df: pd.DataFrame):
    sentiment_counts = df["sentiment_label"].value_counts().reset_index()
    sentiment_counts.columns = ["sentiment_label", "count"]

    fig = px.pie(
        sentiment_counts,
        names="sentiment_label",
        values="count",
        hole=0.56,
        color="sentiment_label",
        color_discrete_map={
            "Positive": WALMART_GREEN,
            "Neutral": WALMART_YELLOW,
            "Negative": WALMART_RED,
        },
    )
    fig.update_traces(textinfo="percent", hovertemplate="%{label}: %{value}<extra></extra>")
    fig.update_layout(
        margin=dict(t=10, l=10, r=10, b=10),
        legend=dict(orientation="v"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#0A2A66"),
    )
    return fig



def build_rating_chart(df: pd.DataFrame):
    rating_counts = (
        pd.to_numeric(df["rating"], errors="coerce")
        .dropna()
        .astype(int)
        .value_counts()
        .sort_index()
        .reset_index()
    )
    rating_counts.columns = ["rating", "count"]
    rating_counts["rating_label"] = rating_counts["rating"].astype(str) + "★"

    fig = px.bar(
        rating_counts,
        x="rating_label",
        y="count",
        text="count",
        color_discrete_sequence=[WALMART_BLUE],
    )
    fig.update_traces(marker_line_width=0, textposition="outside")
    fig.update_layout(
        margin=dict(t=10, l=10, r=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="",
        yaxis_title="",
        font=dict(color="#0A2A66"),
    )
    return fig



def build_volume_chart(df: pd.DataFrame):
    volume_df = (
        df.dropna(subset=["parsed_date"])
        .groupby("review_month")
        .size()
        .reset_index(name="review_count")
        .sort_values("review_month")
    )

    fig = px.line(
        volume_df,
        x="review_month",
        y="review_count",
        markers=True,
        color_discrete_sequence=[WALMART_BLUE],
    )
    fig.update_traces(line=dict(width=4), marker=dict(size=8), fill="tozeroy")
    fig.update_layout(
        margin=dict(t=10, l=10, r=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="",
        yaxis_title="",
        font=dict(color="#0A2A66"),
    )
    return fig



def render_primary_kpis(df: pd.DataFrame):
    metrics = get_primary_metrics(df)
    positive_count = int((df["sentiment_label"] == "Positive").sum())
    negative_count = int((df["sentiment_label"] == "Negative").sum())
    neutral_count = int((df["sentiment_label"] == "Neutral").sum())

    cols = st.columns(5, gap="medium")
    with cols[0]:
        render_kpi_card("Total Reviews", str(metrics["total_reviews"]), "All time")
    with cols[1]:
        render_kpi_card("Average Rating", str(metrics["avg_rating"]), "Out of 5")
    with cols[2]:
        render_kpi_card("Positive Reviews", f"{metrics['positive_share']}%", f"{positive_count} reviews")
    with cols[3]:
        render_kpi_card("Negative Reviews", f"{metrics['negative_share']}%", f"{negative_count} reviews")
    with cols[4]:
        render_kpi_card("Neutral Reviews", f"{metrics['neutral_share']}%", f"{neutral_count} reviews")



def render_mid_panels(df: pd.DataFrame):
    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        with open_panel("How do customers feel?"):
            st.plotly_chart(build_sentiment_chart(df), use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/4_Sentiment_Deep_Dive.py", label="Read more about how customers feel", icon="➡️")

    with col2:
        with open_panel("How many stars did shoppers give?"):
            st.plotly_chart(build_rating_chart(df), use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/4_Sentiment_Deep_Dive.py", label="Compare stars and comments", icon="➡️")

    with col3:
        with open_panel("Reviews over time"):
            st.plotly_chart(build_volume_chart(df), use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/8_Trend_Monitor.py", label="See changes over time", icon="➡️")



def render_list_card(title: str, items: list[tuple[str, int]], positive: bool = True, link_target: str = "pages/6_Aspect_Insights.py", link_label: str = "Explore topics"):
    with open_panel(title):
        if not items:
            st.write("No aspect data is available yet.")
        else:
            for label, value in items:
                badge_bg = "#DCFCE7" if positive else "#FEE2E2"
                badge_text = "#15803D" if positive else "#DC2626"
                icon = "🟢" if positive else "🔴"
                left, right = st.columns([0.78, 0.22])
                with left:
                    st.markdown(f"**{icon} {label}**")
                with right:
                    st.markdown(
                        f'<span style="display:inline-block;background:{badge_bg};color:{badge_text};padding:0.22rem 0.55rem;border-radius:999px;font-weight:700;font-size:0.88rem;">{value}</span>',
                        unsafe_allow_html=True,
                    )
                st.markdown("---")

        st.markdown("<div style='margin-top:0.75rem;'></div>", unsafe_allow_html=True)
        st.page_link(link_target, label=link_label, icon="➡️")


def render_department_mentions(df: pd.DataFrame):
    dept_counts = (
        df["department_tags"].explode().dropna().value_counts().head(5).to_dict()
        if "department_tags" in df.columns else {}
    )
    max_value = max(dept_counts.values()) if dept_counts else 1
    with open_panel("Which departments come up most?"):
        if not dept_counts:
            st.write("No department mention data is available yet.")
        else:
            for label, value in dept_counts.items():
                progress = round(value / max_value, 2)
                st.markdown(f"**{label}** · {value}")
                st.progress(progress)
                st.markdown("<div style='margin-bottom:0.5rem;'></div>", unsafe_allow_html=True)

        st.markdown("<div style='margin-top:0.75rem;'></div>", unsafe_allow_html=True)
        st.page_link("pages/5_Department_Insights.py", label="Compare departments", icon="➡️")



def render_summary_and_lists(df: pd.DataFrame):
    aspects = get_top_aspects(df)
    executive_summary = build_executive_summary(df)

    render_summary_note("Store summary", executive_summary)

    positive_items = [(k, int(v)) for k, v in aspects["positive_aspects"].items()][:5]
    negative_items = [(k, int(v)) for k, v in aspects["negative_aspects"].items()][:5]

    col1, col2, col3 = st.columns(3, gap="large")
    with col1:
        render_list_card("What shoppers liked", positive_items, positive=True)
    with col2:
        render_list_card("What shoppers disliked", negative_items, positive=False)
    with col3:
        render_department_mentions(df)



def render_alert_banner(df: pd.DataFrame):
    aspects = get_top_aspects(df)
    topic = aspects["top_complaint_aspect"]
    count = aspects["negative_aspects"].get(topic, 0)
    if count:
        st.caption(f"{topic} appears in {count} negative review{'s' if count != 1 else ''}. Read the comments before deciding what to change.")
        st.page_link("pages/9_Alert_System.py", label="See what needs attention")



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    apply_theme()
    render_app_sidebar('dashboard')
    render_page_header(
        "Store overview",
        "What customers say",
        "Independent Walmart demo · Sample reviews only" if st.session_state.get("data_source") == "Demo Walmart Data" else "Read the ratings and comments together.",
    )
    render_primary_kpis(df)
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
    render_mid_panels(df)
    st.markdown("<div style='height:0.3rem;'></div>", unsafe_allow_html=True)
    render_summary_and_lists(df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)
    render_alert_banner(df)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("Steve Oduro-Amoyaw built RetailPulse to help store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Walmart #4553 · Kansas City case study](https://github.com/Steve0a/Walmart-cx-analysis) · [Project code](https://github.com/Steve0a/RetailPulse-AI)")
