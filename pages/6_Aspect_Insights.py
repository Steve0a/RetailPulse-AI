import pandas as pd
import plotly.express as px
import streamlit as st

from src.utils.processed_validators import PROCESSED_REVIEW_COLUMNS, validate_processed_reviews, get_primary_keyword_series
from src.components.ui import (
    render_page_footer_note,
    open_panel,
    render_context_strip,
    render_app_sidebar,
    apply_theme,
    info_banner,
    render_kpi_card,
    render_page_header,
        section_title,
)

st.set_page_config(page_title="Aspect Insights | RetailPulse AI", page_icon="🧩", layout="wide")

WALMART_BLUE = "#0053E2"
WALMART_GREEN = "#16A34A"
WALMART_YELLOW = "#EAB308"
WALMART_RED = "#EF4444"

DISPLAY_COLUMN_NAMES = {
    "review_text": "Customer Comment",
    "iso_date": "Review Date",
    "rating": "Star Rating",
    "sentiment_label": "Sentiment",
    "sentiment_score": "Sentiment Score",
}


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


def build_aspect_sentiment_table(df: pd.DataFrame) -> pd.DataFrame:
    exploded_df = df.copy().explode("aspect_tags")
    exploded_df = exploded_df.dropna(subset=["aspect_tags"])
    exploded_df = exploded_df[exploded_df["aspect_tags"].astype(str).str.strip() != ""]
    if exploded_df.empty:
        return pd.DataFrame(columns=["aspect_tags", "sentiment_label", "count"])
    summary = (
        exploded_df.groupby(["aspect_tags", "sentiment_label"]).size().reset_index(name="count").sort_values(["aspect_tags", "sentiment_label"])
    )
    return summary



def build_aspect_highlights(summary_df: pd.DataFrame) -> tuple[str, str]:
    if summary_df.empty:
        return "N/A", "N/A"
    negative_df = summary_df[summary_df["sentiment_label"] == "Negative"].sort_values("count", ascending=False)
    positive_df = summary_df[summary_df["sentiment_label"] == "Positive"].sort_values("count", ascending=False)
    return (
        negative_df.iloc[0]["aspect_tags"] if not negative_df.empty else "N/A",
        positive_df.iloc[0]["aspect_tags"] if not positive_df.empty else "N/A",
    )



def build_mentions_by_topic(summary_df: pd.DataFrame) -> pd.DataFrame:
    return summary_df.groupby("aspect_tags", as_index=False)["count"].sum().sort_values("count", ascending=False)



def build_topic_sentiment_overview(summary_df: pd.DataFrame) -> pd.DataFrame:
    return summary_df.groupby("sentiment_label", as_index=False)["count"].sum()



def build_topics_over_time(df: pd.DataFrame) -> pd.DataFrame:
    exploded_df = df.copy().explode("aspect_tags")
    exploded_df = exploded_df.dropna(subset=["aspect_tags", "parsed_date"])
    time_df = exploded_df.groupby("review_month").size().reset_index(name="topic_mentions").sort_values("review_month")
    return time_df



def build_aspect_breakdown_table(summary_df: pd.DataFrame) -> pd.DataFrame:
    pivot = summary_df.pivot(index="aspect_tags", columns="sentiment_label", values="count").fillna(0)
    for col in ["Positive", "Neutral", "Negative"]:
        if col not in pivot.columns:
            pivot[col] = 0
    pivot["Mentions"] = pivot[["Positive", "Neutral", "Negative"]].sum(axis=1)
    pivot["Sentiment Score"] = ((pivot["Positive"] - pivot["Negative"]) / pivot["Mentions"].replace(0, 1)).round(2)
    total = pivot["Mentions"].replace(0, 1)
    pivot["Positive %"] = ((pivot["Positive"] / total) * 100).round().astype(int)
    pivot["Neutral %"] = ((pivot["Neutral"] / total) * 100).round().astype(int)
    pivot["Negative %"] = ((pivot["Negative"] / total) * 100).round().astype(int)
    return pivot.reset_index().rename(columns={"aspect_tags": "Topic"}).sort_values("Mentions", ascending=False)



def build_word_cloud_terms(df: pd.DataFrame) -> pd.Series:
    terms = get_primary_keyword_series(df)
    return terms[terms.str.strip() != ""].value_counts().head(18)



def get_aspect_reviews(df: pd.DataFrame, selected_aspect: str) -> pd.DataFrame:
    filtered_df = df[df["aspect_tags"].apply(lambda tags: isinstance(tags, list) and selected_aspect in tags)].copy()
    if filtered_df.empty:
        return filtered_df
    columns_to_show = ["review_text", "rating", "iso_date", "sentiment_label"]
    return filtered_df[columns_to_show].sort_values("iso_date", ascending=False).reset_index(drop=True)



def rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})



def render_kpis(summary_df: pd.DataFrame):
    mentions_by_topic = build_mentions_by_topic(summary_df)
    total_topics = len(mentions_by_topic)
    total_mentions = int(summary_df["count"].sum())
    top_topic = mentions_by_topic.iloc[0]["aspect_tags"] if not mentions_by_topic.empty else "N/A"

    sentiment_overview = build_topic_sentiment_overview(summary_df)
    overview_map = {row["sentiment_label"]: row["count"] for _, row in sentiment_overview.iterrows()}
    positive = int(overview_map.get("Positive", 0))
    negative = int(overview_map.get("Negative", 0))
    neutral = int(overview_map.get("Neutral", 0))
    total = max(positive + negative + neutral, 1)

    cols = st.columns(6, gap="medium")
    with cols[0]:
        render_kpi_card("Total Topics Identified", str(total_topics), "Across all reviews")
    with cols[1]:
        render_kpi_card("Total Topic Mentions", str(total_mentions), f"In {st.session_state.get('processed_reviews_df').shape[0]} reviews")
    with cols[2]:
        render_kpi_card("Top Topic", str(top_topic), f"{int(mentions_by_topic.iloc[0]['count']) if not mentions_by_topic.empty else 0} mentions")
    with cols[3]:
        render_kpi_card("Positive Topic Rate", f"{round((positive/total)*100)}%", "Across all topics")
    with cols[4]:
        render_kpi_card("Negative Topic Rate", f"{round((negative/total)*100)}%", "Across all topics")
    with cols[5]:
        render_kpi_card("Neutral Topic Rate", f"{round((neutral/total)*100)}%", "Across all topics")



def render_top_row(summary_df: pd.DataFrame, df: pd.DataFrame):
    mentions_by_topic = build_mentions_by_topic(summary_df).head(8)
    sentiment_overview = build_topic_sentiment_overview(summary_df)
    time_df = build_topics_over_time(df)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        # section_title("Top Topics by Mentions")
        with open_panel("Top Topics by Mentions") as panel:
            max_count = mentions_by_topic["count"].max() if not mentions_by_topic.empty else 1
            for _, row in mentions_by_topic.iterrows():
                width = max(18, int((row['count'] / max_count) * 100))
                st.markdown(
                    f"""
                    <div style="display:grid;grid-template-columns:120px 1fr 34px;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                        <div style="font-weight:600;color:#0A2A66;">{row['aspect_tags']}</div>
                        <div style="height:8px;background:#EEF2F8;border-radius:999px;overflow:hidden;"><div style="width:{width}%;height:100%;background:#0053E2;border-radius:999px;"></div></div>
                        <div style="font-weight:700;color:#334155;">{int(row['count'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Topics", icon="➡️")

    with col2:
        # section_title("Topic Sentiment Overview")
        with open_panel("Topic Sentiment Overview") as panel:
            fig = px.pie(
                sentiment_overview,
                names="sentiment_label",
                values="count",
                hole=0.56,
                color="sentiment_label",
                color_discrete_map={"Positive": WALMART_GREEN, "Neutral": WALMART_YELLOW, "Negative": WALMART_RED},
            )
            fig.update_traces(textinfo="percent")
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#0A2A66"))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/4_Sentiment_Deep_Dive.py", label="View Sentiment by Topic", icon="➡️")

    with col3:
        # section_title("Topics Over Time (Mentions)")
        with open_panel("Topics Over Time (Mentions)") as panel:
            fig = px.line(time_df, x="review_month", y="topic_mentions", markers=True, color_discrete_sequence=[WALMART_BLUE])
            fig.update_traces(line=dict(width=4), marker=dict(size=8), fill="tozeroy")
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="", font=dict(color="#0A2A66"))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/8_Trend_Monitor.py", label="View Topic Trends", icon="➡️")



def render_bottom_row(summary_df: pd.DataFrame, df: pd.DataFrame):
    breakdown_df = build_aspect_breakdown_table(summary_df).head(8)
    word_terms = build_word_cloud_terms(df)
    top_complaint_aspect, top_praised_aspect = build_aspect_highlights(summary_df)

    col1, col2, col3 = st.columns([1.6, 1.05, 0.95], gap="large")

    with col1:
        # section_title("Top Topics Breakdown")
        with open_panel("Top Topics Breakdown") as panel:
            st.dataframe(
                breakdown_df[["Topic", "Mentions", "Positive %", "Neutral %", "Negative %", "Sentiment Score"]],
                use_container_width=True,
                hide_index=True,
            )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Topics Breakdown", icon="➡️")

    with col2:
        # section_title("Topic Word Cloud")
        with open_panel("Topic Word Cloud") as panel:
            cloud_html = "".join(
                [
                    f"<span style='font-size:{16 + min(int(v), 30)}px;color:{WALMART_BLUE if i % 3 == 0 else '#4F8EE8' if i % 3 == 1 else '#38BDF8'};font-weight:{700 if v > word_terms.median() else 500};margin:0.2rem 0.45rem;display:inline-block;'>{k}</span>"
                    for i, (k, v) in enumerate(word_terms.items())
                ]
            )
            st.markdown(
                f"<div style='border:1px solid #E2E8F0;border-radius:1rem;background:#F8FAFC;padding:1rem;min-height:270px;display:flex;align-items:center;justify-content:center;text-align:center;line-height:2.2;flex-wrap:wrap;gap:0.5rem;'>"
                f"{cloud_html}</div>",
                unsafe_allow_html=True,
            )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Topic Words", icon="➡️")

    with col3:
        # section_title("Sample Topic Insights")
        with open_panel("Sample Topic Insights") as panel:
            st.markdown(
                f"""
                <div style="display:grid;gap:1rem;color:#475569;line-height:1.65;">
                    <div>🟢 <strong>{top_praised_aspect}</strong> receives the highest number of positive mentions.</div>
                    <div>🔴 <strong>{top_complaint_aspect}</strong> is the top negative topic affecting customer experience.</div>
                    <div>🔵 Frequently mentioned themes often overlap with staffing, checkout, and product availability.</div>
                    <div>🟡 Monitor operational topics closely when negative topic rates start rising.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Insights", icon="➡️")



def render_review_drilldown(df: pd.DataFrame, summary_df: pd.DataFrame):
    aspect_options = sorted(summary_df["aspect_tags"].dropna().unique().tolist())
    selected_aspect = st.selectbox("Inspect exact customer comments for a topic", aspect_options)
    review_examples = get_aspect_reviews(df, selected_aspect)
    with st.expander(f"Show detailed review table for {selected_aspect}"):
        st.dataframe(rename_display_columns(review_examples), use_container_width=True, hide_index=True)



def render_footer_banner():
    info_banner(
        "Understand what matters most to your customers.",
        "Use these insights to improve customer experience and drive business results.",
        "Explore Related Dashboards",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    summary_df = build_aspect_sentiment_table(df)
    if summary_df.empty:
        st.info("No aspect tags were found in the processed data yet. Load review data with aspect tagging enabled and try again.")
        st.stop()

    apply_theme()
    render_app_sidebar('customer_topics')
    render_page_header(
        "Theme-level view",
        "Customer Topics",
        "Discover what customers are talking about and the key themes in their reviews.",
    )
    render_kpis(summary_df)
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
    render_top_row(summary_df, df)
    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
    render_bottom_row(summary_df, df)
    render_review_drilldown(df, summary_df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
