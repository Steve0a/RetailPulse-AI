import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.report import BLUE, report

NEGATIVE_THRESHOLD = 0.35
LOW_SENTIMENT_THRESHOLD = -0.10
MIN_RECENT_REVIEWS = 15
MIN_PREVIOUS_REVIEWS = 15
MIN_NEGATIVE_REVIEWS_FOR_HIGH_ALERT = 5
MIN_NEGATIVE_ASPECT_COUNT_FOR_HIGH_ALERT = 4


def build_recent_summary(df: pd.DataFrame, days):
    latest_date = df["parsed_date"].max()
    recent_start = (
        latest_date.normalize() + pd.Timedelta(days=1) - pd.Timedelta(days=days)
    )
    previous_start = recent_start - pd.Timedelta(days=days)
    recent_df = df[df["parsed_date"] >= recent_start].copy()
    previous_df = df[
        (df["parsed_date"] >= previous_start) & (df["parsed_date"] < recent_start)
    ].copy()
    recent_negative_share = (
        (recent_df["sentiment_label"] == "Negative").mean()
        if not recent_df.empty
        else 0
    )
    previous_negative_share = (
        (previous_df["sentiment_label"] == "Negative").mean()
        if not previous_df.empty
        else 0
    )
    recent_avg_sentiment = (
        recent_df["sentiment_score"].dropna().mean() if not recent_df.empty else 0
    )
    previous_avg_sentiment = (
        previous_df["sentiment_score"].dropna().mean() if not previous_df.empty else 0
    )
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
    negative_aspects = negative_aspects[
        negative_aspects["aspect_tags"].astype(str).str.strip() != ""
    ]
    if negative_aspects.empty:
        return None
    aspect_counts = negative_aspects["aspect_tags"].value_counts()
    top_aspect = aspect_counts.idxmax()
    top_count = int(aspect_counts.max())
    if top_count < MIN_NEGATIVE_ASPECT_COUNT_FOR_HIGH_ALERT:
        return None
    return {
        "level": "High",
        "title": "Several complaints mention the same topic",
        "message": f"The most common negative theme in the selected period is '{top_aspect}' with {top_count} negative mentions.",
        "type": "Topic",
        "department": "All Departments",
        "priority": "High",
        "status": "New",
    }


def generate_alerts(df: pd.DataFrame, summary: dict) -> list[dict]:
    alerts = []
    recent_df = summary["recent_df"]
    previous_df = summary["previous_df"]
    recent_negative_count = (
        int((recent_df["sentiment_label"] == "Negative").sum())
        if not recent_df.empty
        else 0
    )

    if len(recent_df) < MIN_RECENT_REVIEWS or len(previous_df) < MIN_PREVIOUS_REVIEWS:
        return [
            {
                "level": "Info",
                "title": "More recent reviews are needed",
                "message": "Not enough recent review activity to generate reliable alerts yet.",
                "type": "System",
                "department": "All Departments",
                "priority": "Low",
                "status": "Monitoring",
            }
        ]

    if (
        summary["recent_negative_share"] >= NEGATIVE_THRESHOLD
        and recent_negative_count >= MIN_NEGATIVE_REVIEWS_FOR_HIGH_ALERT
    ):
        alerts.append(
            {
                "level": "Critical",
                "title": "High number of negative reviews",
                "message": f"{summary['recent_negative_share']:.0%} of recent reviews were negative.",
                "type": "How customers feel",
                "department": "All Departments",
                "priority": "Critical",
                "status": "New",
            }
        )

    if summary["recent_avg_sentiment"] <= LOW_SENTIMENT_THRESHOLD:
        alerts.append(
            {
                "level": "High",
                "title": "Recent comments sound negative",
                "message": f"Recent comments average {summary['recent_avg_sentiment']:.2f} on a scale from −1 (negative) to +1 (positive).",
                "type": "How customers feel",
                "department": "All Departments",
                "priority": "High",
                "status": "New",
            }
        )

    if len(recent_df) > len(previous_df) and len(previous_df) >= MIN_PREVIOUS_REVIEWS:
        growth_rate = (len(recent_df) - len(previous_df)) / len(previous_df)
        if growth_rate >= 0.30:
            alerts.append(
                {
                    "level": "Medium",
                    "title": "More reviews came in",
                    "message": f"Review volume is up {growth_rate:.0%} versus the previous period.",
                    "type": "Operational",
                    "department": "All Departments",
                    "priority": "Medium",
                    "status": "Monitoring",
                }
            )

    aspect_alert = detect_top_negative_aspect_alert(summary["recent_df"])
    if aspect_alert is not None:
        alerts.append(aspect_alert)

    if not alerts:
        alerts.append(
            {
                "level": "Low",
                "title": "No new issues flagged",
                "message": "None of the checks flagged a problem in these reviews.",
                "type": "System",
                "department": "All Departments",
                "priority": "Low",
                "status": "Resolved",
            }
        )

    return alerts


def alerts(df):
    with st.container(key="signals"):
        with st.container(horizontal=True):
            days = st.selectbox(
                "Comparison window",
                [30, 7],
                format_func=lambda n: f"Last {n} days",
                key="filter_window",
            )
            summary = build_recent_summary(df, days)
            items = generate_alerts(df, summary)
            for k in ("priority", "type", "status"):
                options = sorted({item[k] for item in items})
                if len(options) < 2:
                    continue
                chosen = st.selectbox(k.title(), options, index=None,
                                      placeholder="All", key="filter_" + k)
                if chosen:
                    items = [item for item in items if item[k] == chosen]
        periods = [summary["previous_df"], summary["recent_df"]]
        labels = [f"Previous {days} days", f"Last {days} days"]
        counts = [len(rows) for rows in periods]
        kind = "Sample" if st.session_state.data_source == "Demo Walmart Data" else "Uploaded"
        st.caption(f"{kind} reviews through {summary['latest_date']:%b %d, %Y}")
        fig = go.Figure(go.Bar(x=labels, y=counts, text=counts, textposition="outside",
                               marker_color=["#8292a6", BLUE], hovertemplate="%{x} · %{y} reviews<extra></extra>"))
        fig.update_layout(height=235, margin=dict(t=20,b=25,l=20,r=15), bargap=.62,
                          plot_bgcolor="white", paper_bgcolor="white", dragmode=False)
        fig.update_yaxes(range=[0,max(counts+[MIN_RECENT_REVIEWS])*1.25],gridcolor="#e6ebf0",fixedrange=True)
        fig.update_xaxes(fixedrange=True)
        st.plotly_chart(fig,theme=None,config={"displayModeBar":False})
        for item in items:
            st.markdown("**" + item["title"] + "**")
            if item["level"] == "Info":
                st.caption(f"Each period needs at least {MIN_RECENT_REVIEWS} reviews to check for changes.")
            else:
                st.write(item["message"])
            if item["type"] != "System":
                st.caption(f"{item['priority']} priority · {item['type']} · {item['status']}")
        with st.expander("View underlying data", icon=":material/table_chart:"):
            st.dataframe(pd.DataFrame({
                "Period": labels, "Reviews": counts,
                "Negative comments": [int(rows.Feedback.eq("Negative").sum()) for rows in periods],
                "Average stars": [rows.Stars.mean() for rows in periods],
            }),hide_index=True,width="stretch")
            if len(items)>1:
                st.dataframe(pd.DataFrame(items)[["title","priority","type","status"]],hide_index=True,width="stretch")


report("Alerts", alerts)
