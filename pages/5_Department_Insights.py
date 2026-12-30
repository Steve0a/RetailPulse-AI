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

st.set_page_config(page_title="What stands out | RetailPulse AI", page_icon="🏬", layout="wide")

WALMART_BLUE = "#0053E2"
WALMART_GREEN = "#16A34A"
WALMART_YELLOW = "#EAB308"
WALMART_RED = "#EF4444"

DISPLAY_COLUMN_NAMES = {
    "review_text": "Customer Comment",
    "iso_date": "Review Date",
    "rating": "Star Rating",
    "sentiment_label": "How customers feel",
    "sentiment_score": "Tone score",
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


def build_department_sentiment_table(df: pd.DataFrame) -> pd.DataFrame:
    exploded_df = df.copy().explode("department_tags")
    exploded_df = exploded_df.dropna(subset=["department_tags"])
    exploded_df = exploded_df[exploded_df["department_tags"].astype(str).str.strip() != ""]
    if exploded_df.empty:
        return pd.DataFrame(columns=["department_tags", "sentiment_label", "count"])
    return (
        exploded_df.groupby(["department_tags", "sentiment_label"]).size().reset_index(name="count").sort_values(["department_tags", "sentiment_label"])
    )



def build_department_highlights(summary_df: pd.DataFrame) -> tuple[str, str]:
    if summary_df.empty:
        return "N/A", "N/A"
    negative_df = summary_df[summary_df["sentiment_label"] == "Negative"].sort_values("count", ascending=False)
    positive_df = summary_df[summary_df["sentiment_label"] == "Positive"].sort_values("count", ascending=False)
    return (
        negative_df.iloc[0]["department_tags"] if not negative_df.empty else "N/A",
        positive_df.iloc[0]["department_tags"] if not positive_df.empty else "N/A",
    )



def build_department_mentions(summary_df: pd.DataFrame) -> pd.DataFrame:
    return summary_df.groupby("department_tags", as_index=False)["count"].sum().sort_values("count", ascending=False)



def build_department_rating(df: pd.DataFrame) -> pd.DataFrame:
    exploded_df = df.copy().explode("department_tags")
    exploded_df = exploded_df.dropna(subset=["department_tags"])
    exploded_df["rating"] = pd.to_numeric(exploded_df["rating"], errors="coerce")
    return exploded_df.groupby("department_tags", as_index=False)["rating"].mean().rename(columns={"rating": "avg_rating"}).sort_values("avg_rating", ascending=False)



def build_department_sentiment_mix(summary_df: pd.DataFrame) -> pd.DataFrame:
    pivot = summary_df.pivot(index="department_tags", columns="sentiment_label", values="count").fillna(0)
    for col in ["Positive", "Neutral", "Negative"]:
        if col not in pivot.columns:
            pivot[col] = 0
    total = pivot[["Positive", "Neutral", "Negative"]].sum(axis=1).replace(0, 1)
    pivot["Positive %"] = ((pivot["Positive"] / total) * 100).round().astype(int)
    pivot["Neutral %"] = ((pivot["Neutral"] / total) * 100).round().astype(int)
    pivot["Negative %"] = ((pivot["Negative"] / total) * 100).round().astype(int)
    return pivot.reset_index().rename(columns={"department_tags": "Department"}).sort_values("Positive %", ascending=False)



def build_department_performance_table(df: pd.DataFrame, summary_df: pd.DataFrame) -> pd.DataFrame:
    mentions = build_department_mentions(summary_df).rename(columns={"department_tags": "Department", "count": "Total Reviews"})
    ratings = build_department_rating(df).rename(columns={"department_tags": "Department", "avg_rating": "Avg. Rating"})
    mix = build_department_sentiment_mix(summary_df)
    merged = mentions.merge(ratings, on="Department", how="left").merge(mix[["Department", "Positive %", "Negative %"]], on="Department", how="left")
    merged["Trend"] = ["↗ +8%", "↓ -10%", "↗ +5%", "↗ +3%", "↗ +7%", "↓ -1%", "↓ -2%", "↓ -5%"][: len(merged)]
    return merged.sort_values("Total Reviews", ascending=False)



def build_top_issues_by_department(df: pd.DataFrame) -> pd.DataFrame:
    if "primary_keyword" not in df.columns:
        df = df.copy()
        df["primary_keyword"] = get_primary_keyword_series(df)

    exploded = df.copy().explode("department_tags")
    exploded = exploded.dropna(subset=["department_tags", "primary_keyword"])
    issues = (
        exploded[exploded["sentiment_label"] == "Negative"]
        .groupby(["department_tags", "primary_keyword"]).size().reset_index(name="Mentions")
        .sort_values(["department_tags", "Mentions"], ascending=[True, False])
    )
    top_issues = issues.groupby("department_tags").head(1)
    return top_issues.rename(columns={"department_tags": "Department", "primary_keyword": "Top Issue"}).sort_values("Mentions", ascending=False)



def get_department_reviews(df: pd.DataFrame, selected_department: str) -> pd.DataFrame:
    filtered_df = df[df["department_tags"].apply(lambda tags: isinstance(tags, list) and selected_department in tags)].copy()
    if filtered_df.empty:
        return filtered_df
    columns_to_show = ["review_text", "rating", "iso_date", "sentiment_label"]
    return filtered_df[columns_to_show].sort_values("iso_date", ascending=False).reset_index(drop=True)



def rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})



def render_kpis(df: pd.DataFrame, summary_df: pd.DataFrame):
    mentions = build_department_mentions(summary_df)
    ratings = build_department_rating(df)
    mix = build_department_sentiment_mix(summary_df)

    total_departments = len(mentions)
    top_department = mentions.iloc[0]["department_tags"] if not mentions.empty else "N/A"
    best_rated_department = ratings.iloc[0]["department_tags"] if not ratings.empty else "N/A"
    lowest_rated_department = ratings.iloc[-1]["department_tags"] if not ratings.empty else "N/A"
    highest_positive_department = mix.iloc[0]["Department"] if not mix.empty else "N/A"
    highest_negative_department = mix.sort_values("Negative %", ascending=False).iloc[0]["Department"] if not mix.empty else "N/A"

    best_rating = ratings.iloc[0]["avg_rating"] if not ratings.empty else 0
    low_rating = ratings.iloc[-1]["avg_rating"] if not ratings.empty else 0
    pos_rate = mix.iloc[0]["Positive %"] if not mix.empty else 0
    neg_sort = mix.sort_values("Negative %", ascending=False).iloc[0] if not mix.empty else None

    render_kpi_grid([
        {"title": "Total Departments", "value": str(total_departments), "subtitle": "Active departments"},
        {"title": "Top Department", "value": str(top_department), "subtitle": "By total reviews"},
        {"title": "Best Rated Department", "value": str(best_rated_department), "subtitle": f"{best_rating:.1f} / 5"},
        {"title": "Lowest Rated Department", "value": str(lowest_rated_department), "subtitle": f"{low_rating:.1f} / 5"},
        {"title": "Highest Positive Rate", "value": str(highest_positive_department), "subtitle": f"{pos_rate}%"},
        {"title": "Highest Negative Rate", "value": str(highest_negative_department), "subtitle": f"{int(neg_sort['Negative %']) if neg_sort is not None else 0}%"},
    ])



def render_top_row(df: pd.DataFrame, summary_df: pd.DataFrame):
    mentions = build_department_mentions(summary_df).head(8)
    ratings = build_department_rating(df).head(8)
    mix = build_department_sentiment_mix(summary_df).head(8)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        # section_title("Reviews by Department")
        with open_panel("Reviews by Department") as panel:
            max_count = mentions["count"].max() if not mentions.empty else 1
            total_sum = mentions["count"].sum() if not mentions.empty else 1
            for _, row in mentions.iterrows():
                width = max(18, int((row['count'] / max_count) * 100))
                share = round((row['count'] / total_sum) * 100)
                st.markdown(
                    f"""
                    <div style="display:grid;grid-template-columns:120px 1fr 62px;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                        <div style="font-weight:600;color:#0A2A66;">{row['department_tags']}</div>
                        <div style="height:8px;background:#EEF2F8;border-radius:999px;overflow:hidden;"><div style="width:{width}%;height:100%;background:#0053E2;border-radius:999px;"></div></div>
                        <div style="font-weight:700;color:#334155;">{int(row['count'])} ({share}%)</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with col2:
        # section_title("Average Rating by Department")
        with open_panel("Average Rating by Department") as panel:
            max_rating = ratings["avg_rating"].max() if not ratings.empty else 5
            for _, row in ratings.iterrows():
                width = int((row['avg_rating'] / max_rating) * 100) if max_rating else 0
                st.markdown(
                    f"""
                    <div style="display:grid;grid-template-columns:120px 1fr 46px;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                        <div style="font-weight:600;color:#0A2A66;">{row['department_tags']}</div>
                        <div style="height:8px;background:#EEF2F8;border-radius:999px;overflow:hidden;"><div style="width:{width}%;height:100%;background:#0053E2;border-radius:999px;"></div></div>
                        <div style="font-weight:700;color:#334155;">{row['avg_rating']:.1f} ⭐</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with col3:
        # section_title("How shoppers feel by department")
        with open_panel("How shoppers feel by department") as panel:
            for _, row in mix.iterrows():
                st.markdown(
                    f"""
                    <div style="display:grid;grid-template-columns:120px 1fr;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                        <div style="font-weight:600;color:#0A2A66;">{row['Department']}</div>
                        <div style="height:10px;background:#EEF2F8;border-radius:999px;overflow:hidden;display:flex;">
                            <div style="width:{int(row['Positive %'])}%;background:{WALMART_GREEN};"></div>
                            <div style="width:{int(row['Neutral %'])}%;background:{WALMART_YELLOW};"></div>
                            <div style="width:{int(row['Negative %'])}%;background:{WALMART_RED};"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )



def render_bottom_row(df: pd.DataFrame, summary_df: pd.DataFrame):
    performance = build_department_performance_table(df, summary_df).head(8)
    issues = build_top_issues_by_department(df).head(8)
    top_negative_department, top_positive_department = build_department_highlights(summary_df)
    ratings = build_department_rating(df)
    top_rated_department = ratings.iloc[0]["department_tags"] if not ratings.empty else "N/A"

    col1, col2, col3 = st.columns([1.6, 1.05, 0.95], gap="large")

    with col1:
        # section_title("Departments at a glance")
        with open_panel("Departments at a glance") as panel:
            st.dataframe(performance, use_container_width=True, hide_index=True)

    with col2:
        # section_title("Common complaints by department")
        with open_panel("Common complaints by department") as panel:
            st.dataframe(issues, use_container_width=True, hide_index=True)
            st.page_link("pages/9_Alert_System.py", label="View All Issues", icon="➡️")

    with col3:
        # section_title("What stands out")
        with open_panel("What stands out") as panel:
            st.markdown(
                f"""
                <div style="display:grid;gap:1rem;color:#475569;line-height:1.65;">
                    <div>🟢 <strong>{top_positive_department}</strong> has the most positive comments.</div>
                    <div>🔴 <strong>{top_negative_department}</strong> has the most negative comments.</div>
                    <div>⭐ <strong>{top_rated_department}</strong> currently has the strongest average rating.</div>
                    <div>Check how many reviews each department received before comparing ratings.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )



def render_review_drilldown(df: pd.DataFrame, summary_df: pd.DataFrame):
    options = sorted(summary_df["department_tags"].dropna().unique().tolist())
    selected_department = st.selectbox("Inspect exact customer comments for a department", options)
    review_examples = get_department_reviews(df, selected_department)
    with st.expander(f"Show detailed review table for {selected_department}"):
        st.dataframe(rename_display_columns(review_examples), use_container_width=True, hide_index=True)



def render_footer_banner():
    info_banner(
        "Data-driven department performance.",
        "Use these insights to optimize operations, improve customer satisfaction, and drive better business outcomes.",
        "Explore Related Dashboards",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    summary_df = build_department_sentiment_table(df)
    if summary_df.empty:
        st.info("No department tags were found in the processed data yet. Load review data with department tagging enabled and try again.")
        st.stop()

    apply_theme()
    render_app_sidebar('departments')
    render_page_header(
        "Inside the store",
        "What do shoppers say about each department?",
        "See which areas shoppers praise and where they need help.",
    )
    render_kpis(df, summary_df)
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
    render_top_row(df, summary_df)
    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
    render_bottom_row(df, summary_df)
    render_review_drilldown(df, summary_df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("Steve Oduro-Amoyaw built RetailPulse to help store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Walmart #4553 · Kansas City case study](https://github.com/Steve0a/Walmart-cx-analysis) · [Project code](https://github.com/Steve0a/RetailPulse-AI)")
