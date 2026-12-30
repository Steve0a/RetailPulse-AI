import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.entities import get_spacy_model_status_message, is_spacy_available
from src.utils.processed_validators import PROCESSED_REVIEW_COLUMNS, validate_processed_reviews
from src.components.ui import (
    open_panel,
    render_context_strip,
    render_app_sidebar,
    apply_theme,
    info_banner,
    render_kpi_card,
    render_page_header,
)

st.set_page_config(page_title="People Mentioned in Reviews | RetailPulse AI", page_icon="🧑‍💼", layout="wide")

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
        st.warning("This page is ready after reviews have been loaded and analyzed. Start in Load Reviews.")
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


def build_people_sentiment_table(df: pd.DataFrame) -> pd.DataFrame:
    exploded_df = df.copy().explode("staff_mentions")
    exploded_df = exploded_df.dropna(subset=["staff_mentions"])
    exploded_df = exploded_df[exploded_df["staff_mentions"].astype(str).str.strip() != ""]
    if exploded_df.empty:
        return pd.DataFrame(columns=["staff_mentions", "sentiment_label", "count"])
    return (
        exploded_df.groupby(["staff_mentions", "sentiment_label"]).size().reset_index(name="count").sort_values(["staff_mentions", "sentiment_label"])
    )



def build_most_mentioned_people(summary_df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    if summary_df.empty:
        return pd.DataFrame(columns=["staff_mentions", "total_mentions"])
    return (
        summary_df.groupby("staff_mentions", as_index=False)["count"]
        .sum()
        .rename(columns={"count": "total_mentions"})
        .sort_values("total_mentions", ascending=False)
        .head(top_n)
    )



def build_sentiment_by_staff(summary_df: pd.DataFrame) -> pd.DataFrame:
    top_people = build_most_mentioned_people(summary_df, top_n=10)["staff_mentions"].tolist()
    pivot = summary_df[summary_df["staff_mentions"].isin(top_people)].pivot(index="staff_mentions", columns="sentiment_label", values="count").fillna(0)
    for col in ["Positive", "Neutral", "Negative"]:
        if col not in pivot.columns:
            pivot[col] = 0
    total = pivot[["Positive", "Neutral", "Negative"]].sum(axis=1).replace(0, 1)
    pivot["Positive %"] = ((pivot["Positive"] / total) * 100).round().astype(int)
    pivot["Neutral %"] = ((pivot["Neutral"] / total) * 100).round().astype(int)
    pivot["Negative %"] = ((pivot["Negative"] / total) * 100).round().astype(int)
    pivot["Mentions"] = total.astype(int)
    return pivot.reset_index().sort_values("Mentions", ascending=False)



def build_mentions_over_time(df: pd.DataFrame) -> pd.DataFrame:
    exploded = df.copy().explode("staff_mentions")
    exploded = exploded.dropna(subset=["staff_mentions", "parsed_date"])
    return exploded.groupby("review_month").size().reset_index(name="staff_mentions_count").sort_values("review_month")



def get_reviews_for_name(df: pd.DataFrame, selected_name: str) -> pd.DataFrame:
    filtered_df = df[df["staff_mentions"].apply(lambda names: isinstance(names, list) and selected_name in names)].copy()
    if filtered_df.empty:
        return filtered_df
    columns_to_show = ["review_text", "rating", "iso_date", "sentiment_label"]
    return filtered_df[columns_to_show].sort_values("iso_date", ascending=False).reset_index(drop=True)



def rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})



def render_kpis(df: pd.DataFrame, staff_df: pd.DataFrame):
    total_mentions = int(staff_df["Mentions"].sum()) if not staff_df.empty else 0
    total_reviews = len(df)
    positive_mentions = int(staff_df["Positive"].sum()) if "Positive" in staff_df.columns else 0
    neutral_mentions = int(staff_df["Neutral"].sum()) if "Neutral" in staff_df.columns else 0
    negative_mentions = int(staff_df["Negative"].sum()) if "Negative" in staff_df.columns else 0
    total = max(positive_mentions + neutral_mentions + negative_mentions, 1)
    avg_rating = round(pd.to_numeric(df["rating"], errors="coerce").dropna().mean(), 1) if "rating" in df.columns else 0.0

    cols = st.columns(5, gap="medium")
    with cols[0]:
        render_kpi_card("Total Staff Mentions", str(total_mentions), f"In {total_reviews} reviews")
    with cols[1]:
        render_kpi_card("Positive Mentions", f"{round((positive_mentions/total)*100)}%", f"{positive_mentions} mentions")
    with cols[2]:
        render_kpi_card("Neutral Mentions", f"{round((neutral_mentions/total)*100)}%", f"{neutral_mentions} mentions")
    with cols[3]:
        render_kpi_card("Negative Mentions", f"{round((negative_mentions/total)*100)}%", f"{negative_mentions} mentions")
    with cols[4]:
        render_kpi_card("Staff Average Rating", f"{avg_rating} / 5", "Out of 5")



def render_top_row(df: pd.DataFrame, staff_df: pd.DataFrame):
    mention_counts = staff_df[["staff_mentions", "Mentions"]].head(10)
    time_df = build_mentions_over_time(df)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        with open_panel("Top Staff by Mentions") as panel:
            if mention_counts.empty:
                st.info("No staff mentions have been detected yet.")
            else:
                max_count = mention_counts["Mentions"].max()
                for _, row in mention_counts.iterrows():
                    width = max(18, int((row['Mentions'] / max_count) * 100))
                    st.markdown(
                        f"""
                        <div style="display:grid;grid-template-columns:120px 1fr 30px;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                            <div style="font-weight:600;color:#0A2A66;">{row['staff_mentions']}</div>
                            <div style="height:8px;background:#EEF2F8;border-radius:999px;overflow:hidden;"><div style="width:{width}%;height:100%;background:#0053E2;border-radius:999px;"></div></div>
                            <div style="font-weight:700;color:#334155;">{int(row['Mentions'])}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with col2:
        with open_panel("How shoppers describe staff") as panel:
            if staff_df.empty:
                st.info("No comments about staff yet.")
            else:
                for _, row in staff_df.head(10).iterrows():
                    st.markdown(
                        f"""
                        <div style="display:grid;grid-template-columns:120px 1fr;gap:0.8rem;align-items:center;padding:0.42rem 0;">
                            <div style="font-weight:600;color:#0A2A66;">{row['staff_mentions']}</div>
                            <div style="height:10px;background:#EEF2F8;border-radius:999px;overflow:hidden;display:flex;">
                                <div style="width:{int(row['Positive %'])}%;background:{WALMART_GREEN};"></div>
                                <div style="width:{int(row['Neutral %'])}%;background:{WALMART_YELLOW};"></div>
                                <div style="width:{int(row['Negative %'])}%;background:{WALMART_RED};"></div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with col3:
        with open_panel("Mentions Over Time") as panel:
            if time_df.empty:
                st.info("No historical staff mention activity is available yet.")
            else:
                fig = px.line(time_df, x="review_month", y="staff_mentions_count", markers=True, color_discrete_sequence=[WALMART_BLUE])
                fig.update_traces(line=dict(width=4), marker=dict(size=8), fill="tozeroy")
                fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="", font=dict(color="#0A2A66"))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.page_link("pages/8_Trend_Monitor.py", label="See changes over time", icon="➡️")



def render_feedback_lists(df: pd.DataFrame, staff_df: pd.DataFrame):
    positive_reviews = df[df["sentiment_label"] == "Positive"].copy().head(5)
    negative_reviews = df[df["sentiment_label"] == "Negative"].copy().head(5)
    summary_table = staff_df[["staff_mentions", "Mentions", "Positive %", "Negative %"]].copy().head(10)
    summary_table["Avg Rating"] = summary_table["staff_mentions"].map(
        df.explode("staff_mentions").groupby("staff_mentions")["rating"].mean().round(1).to_dict()
    )

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        with open_panel("Top Positive Staff Feedback") as panel:
            if positive_reviews.empty:
                st.info("No positive staff feedback is available yet.")
            else:
                for _, row in positive_reviews.iterrows():
                    mention = row["staff_mentions"][0] if isinstance(row.get("staff_mentions"), list) and row.get("staff_mentions") else "Staff mention"
                    quote = str(row.get("review_text", ""))[:90] + ("..." if len(str(row.get("review_text", ""))) > 90 else "")
                    st.markdown(
                        f"<div style='padding:0.45rem 0;border-bottom:1px solid #F1F5F9;'><div style='color:#166534;font-weight:600;'>“{quote}”</div><div style='font-size:0.88rem;color:#15803D;font-weight:700;margin-top:0.28rem;'>{mention}</div></div>",
                        unsafe_allow_html=True,
                    )

    with col2:
        with open_panel("Top Negative Staff Feedback") as panel:
            if negative_reviews.empty:
                st.info("No negative staff feedback is available yet.")
            else:
                for _, row in negative_reviews.iterrows():
                    mention = row["staff_mentions"][0] if isinstance(row.get("staff_mentions"), list) and row.get("staff_mentions") else "Staff mention"
                    quote = str(row.get("review_text", ""))[:90] + ("..." if len(str(row.get("review_text", ""))) > 90 else "")
                    st.markdown(
                        f"<div style='padding:0.45rem 0;border-bottom:1px solid #F1F5F9;'><div style='color:#991B1B;font-weight:600;'>“{quote}”</div><div style='font-size:0.88rem;color:#DC2626;font-weight:700;margin-top:0.28rem;'>{mention}</div></div>",
                        unsafe_allow_html=True,
                    )

    with col3:
        with open_panel("What shoppers wrote about staff") as panel:
            if summary_table.empty:
                st.info("No staff performance data is available yet.")
            else:
                st.dataframe(summary_table, use_container_width=True, hide_index=True)



def render_caution_note():
    st.info("Names are detected automatically from review text and may include employees, customers, or other people mentioned in reviews.")



def render_review_drilldown(df: pd.DataFrame, staff_df: pd.DataFrame):
    people_options = sorted(staff_df["staff_mentions"].dropna().astype(str).unique().tolist())
    if not people_options:
        st.info("No staff mention details are available for drilldown.")
        return

    selected_name = st.selectbox("Inspect exact customer comments for a staff mention", people_options)
    review_examples = get_reviews_for_name(df, selected_name)
    with st.expander(f"Show detailed review table for {selected_name}"):
        if review_examples.empty:
            st.info("No review examples were found for this staff mention.")
        else:
            st.dataframe(rename_display_columns(review_examples), use_container_width=True, hide_index=True)



def render_footer_banner():
    info_banner(
        "People drive experience.",
        "Recognize top-performing staff and support areas that need improvement.",
        "Explore Related Dashboards",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    if not is_spacy_available():
        apply_theme()
        render_app_sidebar('staff_mentions')
        render_page_header(
        "Store team",
        "What do customers say about staff?",
            "Name detection is currently unavailable. Other review insights are still available.",
        )
        st.info(get_spacy_model_status_message() or "Name detection is currently unavailable. Other review insights are still available.")
        st.stop()

    df = load_processed_df()
    summary_df = build_people_sentiment_table(df)
    if summary_df.empty:
        apply_theme()
        render_app_sidebar('staff_mentions')
        render_page_header(
        "Store team",
        "What do customers say about staff?",
            "No names were detected in the current review set yet.",
        )
        st.info("No names were detected in the review set yet. Other review insights are still available.")
        st.stop()

    staff_df = build_sentiment_by_staff(summary_df)

    apply_theme()
    render_app_sidebar('staff_mentions')
    render_page_header(
        "Store team",
        "What do customers say about staff?",
        "Names are picked out automatically. Check the original comments for context.",
    )
    render_caution_note()
    render_kpis(df, staff_df)
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
    render_top_row(df, staff_df)
    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
    render_feedback_lists(df, staff_df)
    render_review_drilldown(df, staff_df)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("Steve Oduro-Amoyaw built RetailPulse to help store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Walmart #4553 · Kansas City case study](https://github.com/Steve0a/Walmart-cx-analysis) · [Project code](https://github.com/Steve0a/RetailPulse-AI)")
