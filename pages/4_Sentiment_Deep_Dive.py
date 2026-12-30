import pandas as pd
import plotly.express as px
import streamlit as st

from src.utils.processed_validators import PROCESSED_REVIEW_COLUMNS, validate_processed_reviews, get_primary_keyword_series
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

st.set_page_config(page_title="Sentiment Deep Dive | RetailPulse AI", page_icon="💬", layout="wide")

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


def standardize_sentiment_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["sentiment_score"] = pd.to_numeric(df["sentiment_score"], errors="coerce")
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


def build_sentiment_distribution_chart(df: pd.DataFrame):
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
    fig.update_traces(textinfo="percent")
    fig.update_layout(
        margin=dict(t=10, l=10, r=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#0A2A66"),
    )
    return fig



def build_sentiment_over_time_chart(df: pd.DataFrame):
    time_df = (
        df.dropna(subset=["parsed_date", "sentiment_score"])
        .groupby("review_month", as_index=False)["sentiment_score"]
        .mean()
        .sort_values("review_month")
    )
    fig = px.line(
        time_df,
        x="review_month",
        y="sentiment_score",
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
    return fig, time_df



def build_sentiment_by_rating_view(df: pd.DataFrame):
    summary = (
        df.dropna(subset=["rating"]).groupby(["rating", "sentiment_label"]).size().reset_index(name="count")
    )
    pivot = summary.pivot(index="rating", columns="sentiment_label", values="count").fillna(0).sort_index(ascending=False)
    return pivot



def build_department_sentiment_table(df: pd.DataFrame):
    if "department" not in df.columns:
        return pd.DataFrame()
    dept_summary = (
        df.groupby(["department", "sentiment_label"]).size().reset_index(name="count")
        .pivot(index="department", columns="sentiment_label", values="count")
        .fillna(0)
    )
    for col in ["Positive", "Neutral", "Negative"]:
        if col not in dept_summary.columns:
            dept_summary[col] = 0
    dept_summary["Score"] = df.groupby("department")["sentiment_score"].mean().round(2)
    total = dept_summary[["Positive", "Neutral", "Negative"]].sum(axis=1).replace(0, 1)
    dept_summary["Positive %"] = ((dept_summary["Positive"] / total) * 100).round().astype(int)
    dept_summary["Neutral %"] = ((dept_summary["Neutral"] / total) * 100).round().astype(int)
    dept_summary["Negative %"] = ((dept_summary["Negative"] / total) * 100).round().astype(int)
    return dept_summary.reset_index().sort_values("Positive %", ascending=False).head(5)



def rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})



def render_kpis(df: pd.DataFrame):
    total_reviews = len(df)
    positive_reviews = int((df["sentiment_label"] == "Positive").sum())
    negative_reviews = int((df["sentiment_label"] == "Negative").sum())
    neutral_reviews = int((df["sentiment_label"] == "Neutral").sum())
    average_sentiment_score = round(df["sentiment_score"].dropna().mean(), 2) if not df["sentiment_score"].dropna().empty else 0.0
    average_rating = round(df["rating"].dropna().mean(), 1) if not df["rating"].dropna().empty else 0.0

    cols = st.columns(5, gap="medium")
    with cols[0]:
        render_kpi_card("Overall Sentiment Score", f"{average_sentiment_score}", "Out of 1 (VADER Compound)")
    with cols[1]:
        render_kpi_card("Positive Sentiment", f"{round((positive_reviews/total_reviews)*100) if total_reviews else 0}%", f"{positive_reviews} reviews")
    with cols[2]:
        render_kpi_card("Neutral Sentiment", f"{round((neutral_reviews/total_reviews)*100) if total_reviews else 0}%", f"{neutral_reviews} reviews")
    with cols[3]:
        render_kpi_card("Negative Sentiment", f"{round((negative_reviews/total_reviews)*100) if total_reviews else 0}%", f"{negative_reviews} reviews")
    with cols[4]:
        render_kpi_card("Average Rating", f"{average_rating}", "Out of 5")



def render_top_panels(df: pd.DataFrame):
    time_chart, time_df = build_sentiment_over_time_chart(df)
    rating_view = build_sentiment_by_rating_view(df)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        # section_title("Sentiment Distribution")
        with open_panel("Sentiment Distribution"):
            st.plotly_chart(build_sentiment_distribution_chart(df), use_container_width=True, config={"displayModeBar": False})
            st.info("Most customers had positive experiences. Keep up the great work!")

    with col2:
        # section_title("Sentiment Over Time")
        with open_panel("Sentiment Over Time"):
            st.plotly_chart(time_chart, use_container_width=True, config={"displayModeBar": False})
            if not time_df.empty:
                best_row = time_df.loc[time_df["sentiment_score"].idxmax()]
                worst_row = time_df.loc[time_df["sentiment_score"].idxmin()]
                c1, c2, c3 = st.columns(3)
                c1.metric("Best Month", str(best_row["review_month"]), f"{best_row['sentiment_score']:.2f}")
                c2.metric("Worst Month", str(worst_row["review_month"]), f"{worst_row['sentiment_score']:.2f}")
                c3.metric("Trend", "Improving" if best_row["sentiment_score"] >= worst_row["sentiment_score"] else "Mixed")

    with col3:
        # section_title("Sentiment by Rating")
        with open_panel("Sentiment by Rating"):
            if not rating_view.empty:
                for rating, row in rating_view.iterrows():
                    total = int(row.sum()) if row.sum() else 1
                    pos = int((row.get("Positive", 0) / total) * 100)
                    neu = int((row.get("Neutral", 0) / total) * 100)
                    neg = 100 - pos - neu
                    st.markdown(
                        f"""
                        <div style="display:grid;grid-template-columns:24px 1fr 34px;gap:0.8rem;align-items:center;padding:0.4rem 0;">
                            <div style="font-weight:800;color:#0A2A66;">{int(rating)}★</div>
                            <div style="height:10px;background:#EEF2F8;border-radius:999px;overflow:hidden;display:flex;">
                                <div style="width:{pos}%;background:{WALMART_GREEN};"></div>
                                <div style="width:{neu}%;background:{WALMART_YELLOW};"></div>
                                <div style="width:{neg}%;background:{WALMART_RED};"></div>
                            </div>
                            <div style="font-weight:700;color:#334155;">{int(total)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            st.info("Higher ratings are strongly associated with positive sentiment.")



def render_bottom_panels(df: pd.DataFrame):
    department_table = build_department_sentiment_table(df)
    primary_keywords = get_primary_keyword_series(df)
    positive_words = primary_keywords[df["sentiment_label"] == "Positive"].replace("", pd.NA).dropna().astype(str).value_counts().head(5)
    negative_words = primary_keywords[df["sentiment_label"] == "Negative"].replace("", pd.NA).dropna().astype(str).value_counts().head(5)
    avg_sentiment = round(df["sentiment_score"].dropna().mean(), 2) if not df["sentiment_score"].dropna().empty else 0.0

    col1, col2, col3, col4 = st.columns(4, gap="large")

    with col1:
        # section_title("Sentiment by Department")
        with open_panel("Sentiment by Department"):
            if not department_table.empty:
                show_df = department_table[["department", "Positive %", "Neutral %", "Negative %", "Score"]].rename(
                    columns={"department": "Department"}
                )
                st.dataframe(show_df, use_container_width=True, hide_index=True)
            st.page_link("pages/5_Department_Insights.py", label="View Department Insights", icon="➡️")

    with col2:
        # section_title("Top Positive Words")
        with open_panel("Top Positive Words"):
            for word, count in positive_words.items():
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;align-items:center;padding:0.4rem 0;border-bottom:1px solid #F1F5F9;'><span style='font-weight:600;color:#0A2A66;'>{word}</span><span style='background:#DCFCE7;color:#15803D;padding:0.22rem 0.55rem;border-radius:999px;font-weight:700;'>{count}</span></div>",
                    unsafe_allow_html=True,
                )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Positive Words", icon="➡️")

    with col3:
        # section_title("Top Negative Words")
        with open_panel("Top Negative Words"):
            for word, count in negative_words.items():
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;align-items:center;padding:0.4rem 0;border-bottom:1px solid #F1F5F9;'><span style='font-weight:600;color:#0A2A66;'>{word}</span><span style='background:#FEE2E2;color:#DC2626;padding:0.22rem 0.55rem;border-radius:999px;font-weight:700;'>{count}</span></div>",
                    unsafe_allow_html=True,
                )
            st.page_link("pages/6_Aspect_Insights.py", label="View All Negative Words", icon="➡️")

    with col4:
        # section_title("Sentiment Insights")
        with open_panel("Sentiment Insights"):
            st.markdown(
                f"""
                <div style="display:grid;gap:0.9rem;color:#475569;line-height:1.6;">
                    <div>🟢 Positive sentiment remains the strongest part of the review mix.</div>
                    <div>🟡 Neutral sentiment is stable across the current review set.</div>
                    <div>🔴 Negative sentiment is mostly linked to wait time and stock availability patterns.</div>
                    <div>📈 Current average sentiment score: <strong>{avg_sentiment}</strong>.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )



def render_footer_banner():
    info_banner(
        "AI-Powered Sentiment Analysis",
        "We use advanced NLP and VADER sentiment scoring to understand customer emotions and provide actionable insights.",
        "Learn More About Sentiment",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    df = standardize_sentiment_columns(df)
    apply_theme()
    render_app_sidebar('sentiment')
    render_page_header(
        "Store review sentiment",
        "Sentiment Analysis",
        "Deep dive into customer sentiment and emotional feedback.",
    )
    render_kpis(df)
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
    render_top_panels(df)
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    render_bottom_panels(df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
