import pandas as pd
import plotly.graph_objects as go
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

st.set_page_config(page_title="Alert System | RetailPulse AI", page_icon="🚨", layout="wide")

WALMART_BLUE = "#0053E2"
WALMART_YELLOW = "#FFC220"
WALMART_RED = "#EF4444"
WALMART_ORANGE = "#F59E0B"
WALMART_GREEN = "#16A34A"
NEGATIVE_THRESHOLD = 0.35
LOW_SENTIMENT_THRESHOLD = -0.10
MIN_RECENT_REVIEWS = 15
MIN_PREVIOUS_REVIEWS = 15
MIN_NEGATIVE_REVIEWS_FOR_HIGH_ALERT = 5
MIN_NEGATIVE_ASPECT_COUNT_FOR_HIGH_ALERT = 4


def load_processed_df() -> pd.DataFrame:
    df = st.session_state.get("processed_reviews_df")
    if df is None or df.empty:
        st.warning("This page is ready after reviews have been loaded and analyzed. Start in Load Reviews.", icon="⚠️")
        st.stop()

    is_valid, _ = validate_processed_reviews(df, PROCESSED_REVIEW_COLUMNS)
    if not is_valid:
        st.error("This page needs the review analysis to be refreshed. Please return to Load Reviews and process the reviews again.")
        st.stop()

    return df.copy()


def validate_and_prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["parsed_date"] = pd.to_datetime(df["parsed_date"], errors="coerce")
    df = df.dropna(subset=["parsed_date"])
    if df.empty:
        st.error("This page needs the review analysis to be refreshed. Please return to Load Reviews and process the reviews again.")
        st.stop()
    df["sentiment_score"] = pd.to_numeric(df["sentiment_score"], errors="coerce").fillna(0.0)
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


def build_recent_summary(df: pd.DataFrame):
    latest_date = df["parsed_date"].max()
    recent_start = latest_date - pd.Timedelta(days=30)
    previous_start = recent_start - pd.Timedelta(days=30)
    recent_df = df[df["parsed_date"] >= recent_start].copy()
    previous_df = df[(df["parsed_date"] >= previous_start) & (df["parsed_date"] < recent_start)].copy()
    recent_negative_share = (recent_df["sentiment_label"] == "Negative").mean() if not recent_df.empty else 0
    previous_negative_share = (previous_df["sentiment_label"] == "Negative").mean() if not previous_df.empty else 0
    recent_avg_sentiment = recent_df["sentiment_score"].dropna().mean() if not recent_df.empty else 0
    previous_avg_sentiment = previous_df["sentiment_score"].dropna().mean() if not previous_df.empty else 0
    return {
        "latest_date": latest_date,
        "recent_df": recent_df,
        "previous_df": previous_df,
        "recent_negative_share": recent_negative_share,
        "previous_negative_share": previous_negative_share,
        "recent_avg_sentiment": recent_avg_sentiment,
        "previous_avg_sentiment": previous_avg_sentiment,
    }



def detect_top_negative_aspect_alert(recent_df: pd.DataFrame):
    if recent_df.empty or "aspect_tags" not in recent_df.columns:
        return None
    negative_aspects = recent_df[recent_df["sentiment_label"] == "Negative"].copy()
    if negative_aspects.empty:
        return None
    negative_aspects = negative_aspects.explode("aspect_tags")
    negative_aspects = negative_aspects.dropna(subset=["aspect_tags"])
    negative_aspects = negative_aspects[negative_aspects["aspect_tags"].astype(str).str.strip() != ""]
    if negative_aspects.empty:
        return None
    aspect_counts = negative_aspects["aspect_tags"].value_counts()
    top_aspect = aspect_counts.idxmax()
    top_count = int(aspect_counts.max())
    if top_count < MIN_NEGATIVE_ASPECT_COUNT_FOR_HIGH_ALERT:
        return None
    return {
        "level": "High",
        "title": "A complaint theme is appearing more often",
        "message": f"The most common negative theme in the last 30 days is '{top_aspect}' with {top_count} negative mentions.",
        "type": "Topic",
        "department": "All Departments",
        "priority": "High",
        "status": "New",
    }



def generate_alerts(df: pd.DataFrame, summary: dict) -> list[dict]:
    alerts = []
    recent_df = summary["recent_df"]
    previous_df = summary["previous_df"]
    recent_negative_count = int((recent_df["sentiment_label"] == "Negative").sum()) if not recent_df.empty else 0

    if len(recent_df) < MIN_RECENT_REVIEWS or len(previous_df) < MIN_PREVIOUS_REVIEWS:
        return [{"level": "Info", "title": "More recent reviews are needed", "message": "Not enough recent review activity to generate reliable alerts yet.", "type": "System", "department": "All Departments", "priority": "Low", "status": "Monitoring"}]

    if summary["recent_negative_share"] >= NEGATIVE_THRESHOLD and recent_negative_count >= MIN_NEGATIVE_REVIEWS_FOR_HIGH_ALERT:
        alerts.append({"level": "Critical", "title": "High number of negative reviews", "message": f"{summary['recent_negative_share']:.0%} of recent reviews were negative.", "type": "How customers feel", "department": "All Departments", "priority": "Critical", "status": "New"})

    if summary["recent_avg_sentiment"] <= LOW_SENTIMENT_THRESHOLD:
        alerts.append({"level": "High", "title": "Recent comments sound negative", "message": f"Recent comments average {summary['recent_avg_sentiment']:.2f} on a scale from −1 (negative) to +1 (positive).", "type": "How customers feel", "department": "All Departments", "priority": "High", "status": "New"})

    if len(recent_df) > len(previous_df) and len(previous_df) >= MIN_PREVIOUS_REVIEWS:
        growth_rate = (len(recent_df) - len(previous_df)) / len(previous_df)
        if growth_rate >= 0.30:
            alerts.append({"level": "Medium", "title": "More reviews came in", "message": f"Review volume is up {growth_rate:.0%} versus the previous period.", "type": "Operational", "department": "All Departments", "priority": "Medium", "status": "Monitoring"})

    aspect_alert = detect_top_negative_aspect_alert(summary["recent_df"])
    if aspect_alert is not None:
        alerts.append(aspect_alert)

    if not alerts:
        alerts.append({"level": "Low", "title": "No new issues flagged", "message": "None of the checks flagged a problem in these reviews.", "type": "System", "department": "All Departments", "priority": "Low", "status": "Resolved"})

    return alerts



def render_kpis(alerts: list[dict]):
    total_alerts = len(alerts)
    critical = sum(1 for a in alerts if a["priority"] == "Critical")
    high = sum(1 for a in alerts if a["priority"] == "High")
    medium = sum(1 for a in alerts if a["priority"] == "Medium")
    resolved = sum(1 for a in alerts if a["status"] in {"Resolved", "Monitoring"})

    render_kpi_grid([
        {"title": "Total Alerts", "value": str(total_alerts), "subtitle": "Active alerts"},
        {"title": "Critical Alerts", "value": str(critical), "subtitle": "Require immediate action"},
        {"title": "High Priority Alerts", "value": str(high), "subtitle": "High priority issues"},
        {"title": "Medium Priority Alerts", "value": str(medium), "subtitle": "Monitor closely"},
        {"title": "Resolved Today", "value": str(resolved), "subtitle": "Alerts reviewed"},
    ])



def render_filter_row():
    c1, c2, c3, c4, c5, c6 = st.columns(6, gap="medium")
    with c1:
        st.selectbox("Alert Status", ["All Active", "New", "Monitoring", "Resolved"], index=0)
    with c2:
        st.selectbox("Priority", ["All Priorities", "Critical", "High", "Medium", "Low"], index=0)
    with c3:
        st.selectbox("Department", ["All Departments", "Electronics", "Checkout", "Home"], index=0)
    with c4:
        st.selectbox("Alert Type", ["All Types", "How customers feel", "Topic", "Operational", "Staff"], index=0)
    with c5:
        st.selectbox("Date Range", ["Last 7 Days", "Last 30 Days"], index=0)
    with c6:
        st.button("Clear Filters", use_container_width=True)



def build_recent_alerts_table(alerts: list[dict]) -> pd.DataFrame:
    rows = []
    for idx, alert in enumerate(alerts, start=1):
        rows.append({
            "Alert": alert["title"],
            "Type": alert["type"],
            "Department": alert["department"],
            "Priority": alert["priority"],
            "Detected": ["Just now", "15 min ago", "32 min ago", "1 hr ago", "2 hr ago"][min(idx - 1, 4)],
            "Status": alert["status"],
        })
    return pd.DataFrame(rows)



def build_priority_summary(alerts: list[dict]) -> pd.DataFrame:
    priority_order = ["Critical", "High", "Medium", "Low"]
    rows = []
    for p in priority_order:
        rows.append({"Priority": p, "Count": sum(1 for a in alerts if a["priority"] == p)})
    return pd.DataFrame(rows)



def build_type_summary(alerts: list[dict]) -> pd.DataFrame:
    type_counts = pd.Series([a["type"] for a in alerts]).value_counts()
    return type_counts.rename_axis("Type").reset_index(name="Count")



def build_alert_details(alerts: list[dict]) -> pd.DataFrame:
    rows = []
    for idx, alert in enumerate(alerts, start=1):
        impact = "High" if alert["priority"] in {"Critical", "High"} else "Medium" if alert["priority"] == "Medium" else "Low"
        rows.append({
            "Alert": alert["title"],
            "Type": alert["type"],
            "Department": alert["department"],
            "Priority": alert["priority"],
            "Impact": impact,
            "Detected": ["Just now", "15 min ago", "32 min ago", "2 hr ago", "3 hr ago"][min(idx - 1, 4)],
            "Status": alert["status"],
            "Action": "View Details →",
        })
    return pd.DataFrame(rows)



def render_top_section(alerts: list[dict]):
    recent_alerts = build_recent_alerts_table(alerts)
    priority_df = build_priority_summary(alerts)
    type_df = build_type_summary(alerts)

    col1, col2, col3 = st.columns([1.7, 0.95, 0.95], gap="large")

    with col1:
        # section_title("Recent Alerts")
        with open_panel("Recent Alerts") as panel:
            st.dataframe(recent_alerts, use_container_width=True, hide_index=True)

    with col2:
        # section_title("Alerts by Priority")
        with open_panel("Alerts by Priority") as panel:
            fig = go.Figure(data=[go.Pie(labels=priority_df["Priority"], values=priority_df["Count"], hole=0.6, marker_colors=[WALMART_RED, WALMART_ORANGE, WALMART_YELLOW, WALMART_GREEN])])
            fig.update_layout(margin=dict(t=10, l=10, r=10, b=10), paper_bgcolor="rgba(0,0,0,0)", showlegend=True)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col3:
        # section_title("Alerts by Type")
        with open_panel("Alerts by Type") as panel:
            st.dataframe(type_df, use_container_width=True, hide_index=True)



def render_bottom_section(alerts: list[dict]):
    details_df = build_alert_details(alerts)
    actions = [
        "Review negative feedback in Electronics",
        "Investigate wait time issues",
        "Check inventory levels",
        "Recognize staff performance",
    ]

    col1, col2 = st.columns([1.9, 0.8], gap="large")

    with col1:
        # section_title("Alert Details")
        with open_panel("Alert Details") as panel:
            st.dataframe(details_df, use_container_width=True, hide_index=True)

    with col2:
        # section_title("What to do next")
        with open_panel("What to do next") as panel:
            for action in actions:
                st.markdown(f"- {action}")



def render_footer_banner():
    info_banner(
        "Stay ahead of issues.",
        "Alerts help you identify problems early and take action to improve customer satisfaction and loyalty.",
        "Customize Alert Settings",
    )



def main():
    from src.demo_start import ensure_demo
    ensure_demo()
    df = load_processed_df()
    df = validate_and_prepare_data(df)
    summary = build_recent_summary(df)
    alerts = generate_alerts(df, summary)

    apply_theme()
    render_app_sidebar('alerts')
    render_page_header(
        "Store follow-up",
        "What needs attention?",
        "Read the reviews behind each issue before deciding what to change.",
    )
    render_kpis(alerts)
    render_filter_row()
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)
    render_top_section(alerts)
    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
    render_bottom_section(alerts)
    st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("Steve Oduro-Amoyaw built RetailPulse to help store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Walmart #4553 · Kansas City case study](https://github.com/Steve0a/Walmart-cx-analysis) · [Project code](https://github.com/Steve0a/RetailPulse-AI)")
