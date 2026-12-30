import pandas as pd
import plotly.express as px
import streamlit as st

from src.utils.processed_validators import PROCESSED_REVIEW_COLUMNS, validate_processed_reviews
from src.components.ui import (
    render_page_footer_note,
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

st.set_page_config(page_title="Trend Monitor | RetailPulse AI", page_icon="📈", layout="wide")

WALMART_BLUE = "#0053E2"
WALMART_GREEN = "#16A34A"
WALMART_YELLOW = "#EAB308"
WALMART_RED = "#EF4444"
WALMART_PURPLE = "#9333EA"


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


def validate_and_prepare_dates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["parsed_date"] = pd.to_datetime(df["parsed_date"], errors="coerce")
    df = df.dropna(subset=["parsed_date"])
    if df.empty:
        st.error("We could not prepare the review timeline for this page. Please return to Load Reviews and process the reviews again.")
        st.stop()
    df["year"] = df["parsed_date"].dt.year
    df["year_month"] = df["review_month"].fillna("Unknown").astype(str)
    return df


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


def render_filter_row(df: pd.DataFrame) -> pd.DataFrame:
    available_years = sorted(df["year"].dropna().unique().tolist())
    filter_options = ["All Years"] + [int(year) for year in available_years]

    c1, c2, c3, c4 = st.columns([1.1, 1, 1.1, 1], gap="medium")
    with c1:
        selected_year = st.selectbox("Date Range", filter_options, index=0)
    with c2:
        st.selectbox("Granularity", ["Monthly"], index=0)
    with c3:
        st.selectbox("Compare With", ["Previous Period"], index=0)
    with c4:
        st.button("Export Trends Report", use_container_width=True)

    if selected_year == "All Years":
        return df
    return df[df["year"] == selected_year].copy()



def build_review_volume_series(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("year_month", as_index=False).size().rename(columns={"size": "review_count"})



def build_rating_series(df: pd.DataFrame) -> pd.DataFrame:
    rating_df = df.copy()
    rating_df["rating"] = pd.to_numeric(rating_df["rating"], errors="coerce")
    return rating_df.dropna(subset=["rating"]).groupby("year_month", as_index=False)["rating"].mean().rename(columns={"rating": "average_rating"})



def build_sentiment_mix_series(df: pd.DataFrame) -> pd.DataFrame:
    mix_df = df.groupby(["year_month", "sentiment_label"]).size().reset_index(name="count")
    totals = mix_df.groupby("year_month")["count"].transform("sum").replace(0, 1)
    mix_df["share"] = (mix_df["count"] / totals * 100).round(1)
    return mix_df



def build_topic_trend_table(df: pd.DataFrame) -> pd.DataFrame:
    exploded = df.copy().explode("aspect_tags")
    exploded = exploded.dropna(subset=["aspect_tags"])
    exploded = exploded[exploded["aspect_tags"].astype(str).str.strip() != ""]
    topic_counts = exploded.groupby(["aspect_tags", "year_month"]).size().reset_index(name="mentions")
    if topic_counts.empty:
        return pd.DataFrame()
    latest_month = sorted(topic_counts["year_month"].unique())[-1]
    current = topic_counts[topic_counts["year_month"] == latest_month].groupby("aspect_tags", as_index=False)["mentions"].sum()
    prior = topic_counts[topic_counts["year_month"] != latest_month].groupby("aspect_tags", as_index=False)["mentions"].mean().rename(columns={"mentions": "prior_mentions"})
    merged = current.merge(prior, on="aspect_tags", how="left").fillna(0)
    merged["pct_change"] = ((merged["mentions"] - merged["prior_mentions"]) / merged["prior_mentions"].replace(0, 1) * 100).round().astype(int)
    merged["Trend"] = merged["pct_change"].apply(lambda x: "↗" if x >= 0 else "↘")
    return merged.sort_values("mentions", ascending=False).head(5)



def build_topic_sentiment_table(df: pd.DataFrame) -> pd.DataFrame:
    exploded = df.copy().explode("aspect_tags")
    exploded = exploded.dropna(subset=["aspect_tags"])
    exploded = exploded[exploded["aspect_tags"].astype(str).str.strip() != ""]
    summary = exploded.groupby(["aspect_tags", "sentiment_label"]).size().reset_index(name="count")
    if summary.empty:
        return pd.DataFrame()
    pivot = summary.pivot(index="aspect_tags", columns="sentiment_label", values="count").fillna(0)
    for col in ["Positive", "Neutral", "Negative"]:
        if col not in pivot.columns:
            pivot[col] = 0
    total = pivot[["Positive", "Neutral", "Negative"]].sum(axis=1).replace(0, 1)
    pivot["Positive %"] = ((pivot["Positive"] / total) * 100).round().astype(int)
    pivot["Neutral %"] = ((pivot["Neutral"] / total) * 100).round().astype(int)
    pivot["Negative %"] = ((pivot["Negative"] / total) * 100).round().astype(int)
    # Generate trend arrows dynamically based on positive %
    pivot["Trend"] = pivot["Positive %"].apply(lambda x: "↗" if x >= 50 else "↘")
    return pivot.reset_index().rename(columns={"aspect_tags": "Topic"}).sort_values("Positive %", ascending=False).head(5)



def render_kpis(df: pd.DataFrame):
    volume_series = build_review_volume_series(df)
    rating_series = build_rating_series(df)
    topic_table = build_topic_trend_table(df)

    total_reviews = len(df)
    avg_rating = round(pd.to_numeric(df["rating"], errors="coerce").dropna().mean(), 1) if "rating" in df.columns else 0.0
    positive_pct = round((df["sentiment_label"] == "Positive").mean() * 100) if len(df) else 0
    negative_pct = round((df["sentiment_label"] == "Negative").mean() * 100) if len(df) else 0
    topics_identified = len(topic_table) if not topic_table.empty else 0

    render_kpi_grid([
        {"title": "Total Reviews Over Time", "value": str(total_reviews), "subtitle": "All time"},
        {"title": "Average Rating Trend", "value": f"{avg_rating}", "subtitle": "Out of 5"},
        {"title": "Positive Sentiment Trend", "value": f"↑ {positive_pct}%", "subtitle": "Current share"},
        {"title": "Negative Sentiment Trend", "value": f"↓ {negative_pct}%", "subtitle": "Current share"},
        {"title": "New Topics Identified", "value": str(topics_identified), "subtitle": "Active trending topics"},
    ])


def render_topic_kpis(df: pd.DataFrame):
    """Render KPI cards specifically for topic/aspect analysis"""
    exploded = df.copy().explode("aspect_tags")
    exploded = exploded.dropna(subset=["aspect_tags"])
    exploded = exploded[exploded["aspect_tags"].astype(str).str.strip() != ""]
    
    if exploded.empty:
        return
    
    # Total topics identified
    total_topics = len(exploded["aspect_tags"].unique())
    
    # Total topic mentions
    total_mentions = len(exploded)
    
    # Top topic
    top_topic_counts = exploded["aspect_tags"].value_counts()
    top_topic = top_topic_counts.index[0] if len(top_topic_counts) > 0 else "N/A"
    top_topic_count = int(top_topic_counts.iloc[0]) if len(top_topic_counts) > 0 else 0
    
    # Sentiment distribution
    sentiment_counts = exploded["sentiment_label"].value_counts()
    total_for_pct = len(exploded)
    positive_pct = round((sentiment_counts.get("Positive", 0) / total_for_pct * 100)) if total_for_pct > 0 else 0
    negative_pct = round((sentiment_counts.get("Negative", 0) / total_for_pct * 100)) if total_for_pct > 0 else 0
    neutral_pct = round((sentiment_counts.get("Neutral", 0) / total_for_pct * 100)) if total_for_pct > 0 else 0
    
    render_kpi_grid([
        {"title": "Total Topics Identified", "value": str(total_topics), "subtitle": "Across all reviews"},
        {"title": "Total Topic Mentions", "value": str(total_mentions), "subtitle": f"In {len(df)} reviews"},
        {"title": "Top Topic", "value": str(top_topic), "subtitle": f"{top_topic_count} mentions"},
        {"title": "Positive Topic Rate", "value": f"{positive_pct}%", "subtitle": "Across all topics"},
        {"title": "Negative Topic Rate", "value": f"{negative_pct}%", "subtitle": "Across all topics"},
        {"title": "Neutral Topic Rate", "value": f"{neutral_pct}%", "subtitle": "Across all topics"},
    ])



def render_charts(df: pd.DataFrame):
    volume_series = build_review_volume_series(df)
    rating_series = build_rating_series(df)
    sentiment_mix = build_sentiment_mix_series(df)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        # section_title("Reviews Volume Over Time")
        with open_panel("Reviews Volume Over Time") as panel:
            fig = px.line(volume_series, x="year_month", y="review_count", markers=True, color_discrete_sequence=[WALMART_BLUE])
            fig.update_traces(line=dict(width=4), marker=dict(size=8), fill="tozeroy")
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="", font=dict(color="#0A2A66"))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/8_Trend_Monitor.py", label="View Volume Details", icon="➡️")

    with col2:
        # section_title("Average Rating Over Time")
        with open_panel("Average Rating Over Time") as panel:
            fig = px.line(rating_series, x="year_month", y="average_rating", markers=True, color_discrete_sequence=[WALMART_YELLOW])
            fig.update_traces(line=dict(width=4), marker=dict(size=8), fill="tozeroy")
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="", font=dict(color="#0A2A66"))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/8_Trend_Monitor.py", label="View Rating Details", icon="➡️")

    with col3:
        # section_title("Sentiment Trend Over Time")
        with open_panel("Sentiment Trend Over Time") as panel:
            fig = px.line(
                sentiment_mix,
                x="year_month",
                y="share",
                color="sentiment_label",
                markers=True,
                color_discrete_map={"Positive": WALMART_GREEN, "Neutral": WALMART_YELLOW, "Negative": WALMART_RED},
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=7))
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="", font=dict(color="#0A2A66"))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/4_Sentiment_Deep_Dive.py", label="View Sentiment Trends", icon="➡️")



def render_tables_and_insights(df: pd.DataFrame):
    trend_topics = build_topic_trend_table(df)
    sentiment_topics = build_topic_sentiment_table(df)

    col1, col2, col3 = st.columns([1.05, 1.15, 0.9], gap="large")

    with col1:
        # section_title("Top Trending Topics")
        with open_panel("Top Trending Topics") as panel:
            if not trend_topics.empty:
                display_df = trend_topics.rename(
                    columns={
                        "aspect_tags": "Topic",
                        "mentions": "Current Period Mentions",
                        "prior_mentions": "Previous Period Avg",
                        "pct_change": "% vs Previous Period",
                    }
                )
                st.dataframe(display_df, use_container_width=True, hide_index=True)
            st.page_link("pages/6_Aspect_Insights.py", label="View All Trending Topics", icon="➡️")

    with col2:
        # section_title("Trending Topics by Sentiment (Current Period)")
        with open_panel("Trending Topics by Sentiment") as panel:
            if not sentiment_topics.empty:
                st.dataframe(sentiment_topics, use_container_width=True, hide_index=True)
            st.page_link("pages/6_Aspect_Insights.py", label="View Detailed Breakdown", icon="➡️")

    with col3:
        # section_title("Trend Insights")
        with open_panel("Trend Insights") as panel:
            st.markdown(
                """
                <div style="display:grid;gap:1rem;color:#475569;line-height:1.65;">
                    <div>🟢 Positive sentiment continues to trend upward across the review set.</div>
                    <div>🔴 Negative sentiment remains concentrated around wait time and stock issues.</div>
                    <div>👥 Staff-related mentions are growing and should be monitored alongside service quality.</div>
                    <div>🟣 Product and checkout topics remain important trend drivers this period.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link("pages/8_Trend_Monitor.py", label="View All Insights", icon="➡️")



def render_footer_banner():
    info_banner(
        "Key Observation",
        "Customer experience is improving overall. Focus on reducing wait time and out-of-stock issues to further boost satisfaction.",
        "View Alerts Related to Trends",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    df = validate_and_prepare_dates(df)

    apply_theme()
    render_app_sidebar('trends')
    render_page_header(
        "Time-based review trends",
        "Trends",
        "Track customer feedback trends over time and uncover patterns.",
    )
    render_kpis(df)
    render_topic_kpis(df)
    filtered_df = render_filter_row(df)
    if filtered_df.empty:
        st.info("No data is available for the selected year filter.")
        st.stop()
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)
    render_charts(filtered_df)
    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
    render_tables_and_insights(filtered_df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
