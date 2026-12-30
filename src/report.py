"""Shared interactive report panels for the eight Streamlit pages."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.components.ui.sidebar import render_app_sidebar
from src.components.ui.theme import apply_theme
from src.demo_start import ensure_demo

TONES = {"Positive": "#27846a", "Neutral": "#8292a6", "Negative": "#bb4841"}
BLUE = "#2864c6"
GROUPS = {
    "Departments": "department_tags",
    "Topics": "aspect_tags",
    "Staff": "staff_mentions",
}
MONTH = "Month"
CHARTS = {
    "Stars by review": ("Date", "stars"),
    "Reviews by star rating": ("Stars", "count"),
    "How the comments sound": ("Feedback", "count"),
    "Words vs. star ratings": ("Stars", "mix"),
    "Reviews by month": (MONTH, "count"),
    "Average rating by month": (MONTH, "average"),
    "Customer feedback by month": (MONTH, "mix"),
}
for title in GROUPS:
    singular = {"Departments": "department", "Topics": "topic", "Staff": "staff name"}[
        title
    ]
    for label, mode in [
        ("Reviews by ", "count"),
        ("Average rating by ", "average"),
        ("Feedback by ", "mix"),
    ]:
        CHARTS[label + singular] = (title, mode)

VIEWS = {
    "Overview": [0, 5, 4, 7, 8, 1, 3, 10, 12],
    "Feedback": [2, 3, 6, 9, 12],
    "Departments": [7, 8, 9, 5, 10],
    "Topics": [10, 12, 11, 4, 6],
    "Staff": [13, 15, 14, 4, 6],
    "Trends": [4, 5, 6, 12, 9],
    "Alerts": [6, 4, 5, 12],
}
TITLES = {
    "Overview": "Walmart customer reviews",
    "Feedback": "How do customers feel?",
    "Departments": "What shoppers say about each department",
    "Topics": "What do shoppers talk about?",
    "Staff": "Staff mentioned in reviews",
    "Trends": "How reviews change over time",
    "Alerts": "What needs attention?",
    "Upload": "Add your reviews",
}


def start(page):
    st.set_page_config(
        page_title=f"{page} | RetailPulse",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    apply_theme()
    render_app_sidebar(page)
    st.title(TITLES[page], anchor=False)


def about():
    with st.expander("About this project"):
        st.write(
            "RetailPulse is an independent Walmart portfolio demo. The sample has 10 reviews. Ratings come from shoppers. Software estimates how the comments sound and can miss sarcasm or complaints."
        )
        st.caption(
            "One review can mention several departments or topics. Verify names and tags against the original comments."
        )
        st.markdown(
            "[View the project on GitHub](https://github.com/Steve0a/RetailPulse-AI)"
        )


def prepare(df):
    df = df.copy().reset_index(drop=True)
    df["Date"] = pd.to_datetime(
        df["parsed_date"], errors="coerce", utc=True
    ).dt.tz_localize(None)
    df[MONTH] = df["Date"].dt.strftime("%Y-%m")
    df["Stars"] = pd.to_numeric(df["rating"], errors="coerce")
    df["Feedback"] = df["sentiment_label"].astype(str).str.title()
    for col in GROUPS.values():
        df[col] = df[col].apply(
            lambda tags: (
                list(dict.fromkeys(str(t).strip() for t in tags if str(t).strip()))
                if isinstance(tags, (tuple, list))
                else []
            )
        )
    return df


def source(df):
    dates = df["Date"].dropna()
    period = (
        f" · {dates.min():%b %d, %Y} – {dates.max():%b %d, %Y}" if len(dates) else ""
    )
    kind = (
        "sample" if st.session_state.data_source == "Demo Walmart Data" else "uploaded"
    )
    st.caption(f"{len(df):,} {kind} reviews{period}")


def reset():
    for k in list(st.session_state):
        if k.startswith("filter_"):
            del st.session_state[k]


def slices(df, page):
    controls = {
        "Departments": "All departments",
        MONTH: "All months",
        "Stars": "All ratings",
        "Feedback": "All feedback",
    }
    if page in ("Topics", "Staff"):
        controls[page] = "All topics" if page == "Topics" else "All names"
    if page == "Alerts":
        controls = {"Departments": "All departments", "Topics": "All topics"}
    if page == "Trends":
        df["Year"] = df["Date"].dt.strftime("%Y")
        controls = {"Year": "All years", **controls}
    mask = pd.Series(True, index=df.index)
    with st.container(horizontal=True, vertical_alignment="bottom", key="slices"):
        for field, placeholder in controls.items():
            col = GROUPS.get(field, field)
            values = df[col].explode().dropna().unique()
            options = sorted(values, reverse=field == "Stars")
            if field == "Feedback":
                options = [v for v in TONES if v in options]

            def display(v, field=field):
                if field == MONTH:
                    return pd.Timestamp(v + "-01").strftime("%b %Y")
                if field == "Stars":
                    return f"{v:g} star" + ("s" if v != 1 else "")
                return str(v)

            choice = st.selectbox(
                field,
                options,
                index=None,
                placeholder=placeholder,
                format_func=display,
                label_visibility="collapsed",
                key="filter_" + field,
            )
            if choice is not None:
                mask &= (
                    df[col].apply(lambda tags: choice in tags)
                    if field in GROUPS
                    else df[col].eq(choice)
                )
        st.button("Reset", icon=":material/restart_alt:", on_click=reset)
    return df[mask].copy()


def metrics(df):
    avg = df.Stars.mean()
    items = [
        ("Reviews", f"{len(df):,}", ""),
        ("Average rating", f"{avg:.1f}" if pd.notna(avg) else "—", "/ 5"),
    ]
    for tone in TONES:
        n = int(df.Feedback.eq(tone).sum())
        items.append((tone, f"{n/len(df):.0%}", f"{n} of {len(df)}"))
    html = "".join(
        f"<div><span>{k}</span><b>{v}</b><small>{s}</small></div>" for k, v, s in items
    )
    st.markdown(f'<div class="rpmetrics">{html}</div>', unsafe_allow_html=True)


def grouped(df, field):
    col = GROUPS.get(field, field)
    rows = df.explode(col).dropna(subset=[col])
    counts = rows.groupby(col).size()
    if field in GROUPS:
        counts = counts.sort_values(ascending=False, kind="stable")
    elif field == "Feedback":
        counts = counts.reindex(TONES, fill_value=0)
    elif field == "Stars":
        counts = counts.reindex(
            sorted(set(counts.index) | set(range(1, 6))), fill_value=0
        )
    result = counts.to_frame("Reviews")
    result["Avg. stars"] = rows.groupby(col).Stars.mean().round(2)
    for tone in TONES:
        result[tone] = (
            rows.Feedback.eq(tone)
            .groupby(rows[col])
            .sum()
            .reindex(counts.index, fill_value=0)
        )
    return result.rename_axis(field)


def chart(df, title):
    field, mode = CHARTS[title]
    horizontal = field in GROUPS or field == "Feedback"
    fig = go.Figure()
    if mode == "stars":
        rows = df.dropna(subset=["Stars", "Date"]).sort_values("Date").tail(30)
        if rows.empty:
            st.caption("No dated ratings match these filters.")
            return
        labels = rows.Date.dt.strftime("%b %d").tolist()
        fig.add_bar(
            x=list(range(len(rows))),
            y=rows.Stars.tolist(),
            marker_color=BLUE,
            customdata=rows.Date.dt.strftime("%b %d, %Y").tolist(),
            hovertemplate="%{customdata} · %{y} / 5<extra></extra>",
        )
        step = max(1, (len(rows) + 9) // 10)
        fig.update_xaxes(
            tickmode="array",
            tickvals=list(range(len(rows)))[::step],
            ticktext=labels[::step],
        )
        if len(df) > 30:
            st.caption("Showing the latest 30 dated ratings.")
    else:
        table = grouped(df, field)
        if len(table) > 10 and horizontal:
            st.caption("Showing the 10 most mentioned. The full list is below.")
            table = table.head(10)
        if table.empty:
            st.caption("No matching mentions in these reviews.")
            return
        labels = [escape(str(x)) for x in table.index]
        if field == MONTH:
            labels = [pd.Timestamp(x + "-01").strftime("%b %Y") for x in labels]
        if field == "Stars":
            labels = [f"{x:g} ★" for x in table.index]
        series = (
            list(TONES)
            if mode == "mix"
            else ["Avg. stars" if mode == "average" else "Reviews"]
        )
        for name in series:
            values = table[name].tolist()
            color = (
                [TONES.get(label, BLUE) for label in labels]
                if field == "Feedback"
                else TONES.get(name, BLUE)
            )
            if mode == "average" and field == MONTH:
                fig.add_scatter(
                    x=labels,
                    y=values,
                    mode="lines+markers+text",
                    line_color=BLUE,
                    marker_size=9,
                    text=values,
                    textposition="top center",
                    name=name,
                )
            else:
                axis = "x" if horizontal else "y"
                fig.add_bar(
                    x=values if horizontal else labels,
                    y=labels if horizontal else values,
                    orientation="h" if horizontal else "v",
                    name=name,
                    marker_color=color,
                    text=(
                        [v if pd.notna(v) and v else "" for v in values]
                        if len(labels) <= 14
                        else None
                    ),
                    textposition="inside" if mode == "mix" else "outside",
                    cliponaxis=False,
                    hovertemplate="%{"
                    + ("y" if horizontal else "x")
                    + "} · "
                    + name
                    + " %{"
                    + axis
                    + "}<extra></extra>",
                )
        if horizontal:
            fig.update_yaxes(autorange="reversed", type="category")
        else:
            fig.update_xaxes(type="category")
    scale = dict(rangemode="tozero", gridcolor="#e6ebf0", zerolinecolor="#dfe4e9")
    if mode in ("average", "stars"):
        scale.update(range=[0, 5.55], dtick=1)
    else:
        scale.update(tickformat="d", dtick=1 if len(df) <= 10 else None)
    (fig.update_xaxes if horizontal else fig.update_yaxes)(**scale)
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        template="plotly_white",
        barmode="stack" if mode == "mix" else "group",
        bargap=0.43,
        showlegend=mode == "mix",
        legend=dict(orientation="h", y=1.04, yanchor="bottom"),
        height=max(302, 54 * len(labels) + 76) if horizontal else 318,
        font=dict(family="IBM Plex Sans, Arial, sans-serif", size=13, color="#405269"),
        margin=dict(l=10, r=40, b=16, t=26),
        dragmode=False,
    )
    fig.update_xaxes(automargin=True, fixedrange=True)
    fig.update_yaxes(automargin=True, fixedrange=True)
    st.plotly_chart(
        fig, theme=None, config={"displayModeBar": False, "scrollZoom": False}
    )


def charts(df, page):
    choices = [list(CHARTS)[i] for i in VIEWS[page]]
    key = "chart_" + page

    def move(step):
        current = st.session_state[key]
        st.session_state[key] = choices[(choices.index(current) + step) % len(choices)]

    with st.container(key="chartbox"):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(key="chartpick"):
                title = st.selectbox(
                    "Choose a chart", choices, key=key, label_visibility="collapsed"
                )
            with st.container(
                horizontal=True, width=166, vertical_alignment="center", key="steps"
            ):
                st.caption(f"{choices.index(title)+1} of {len(choices)}")
                for direction, icon, step in [
                    ("Previous chart", "chevron_left", -1),
                    ("Next chart", "chevron_right", 1),
                ]:
                    st.button(
                        direction,
                        icon=f":material/{icon}:",
                        help=direction,
                        key=icon,
                        on_click=move,
                        args=(step,),
                    )
        field, mode = CHARTS[title]
        if field in GROUPS:
            st.caption(
                "One review can appear in more than one group. Ratings apply to the whole review."
            )
        elif mode == "mix" or field == "Feedback":
            st.caption(
                "The colors show how the software read each comment. Compare the words with the stars."
            )
        else:
            st.caption(
                "Hover or tap for details. Use the filters above to narrow the results."
            )
        chart(df, title)


def breakdown(df, page):
    field = {
        "Alerts": MONTH,
        "Trends": MONTH,
        "Feedback": "Stars",
        "Overview": "Departments",
    }.get(page, page)
    table = grouped(df, field)
    with st.container(key="summary"):
        st.subheader(
            {
                "Staff": "Names in the comments",
                "Topics": "What shoppers mention",
                "Departments": "Department comparison",
                "Stars": "How words and ratings compare",
                MONTH: "Monthly comparison",
            }[field],
            anchor=False,
        )
        if not table.empty:
            st.dataframe(table.reset_index(), hide_index=True, width="stretch")
        else:
            st.caption("No matching mentions.")
        if page in ("Overview", "Departments", "Trends", "Staff", "Topics"):
            tag = "Staff" if page == "Staff" else "Topics"
            if page == "Departments":
                complaints = (
                    df[df.Feedback.eq("Negative")]
                    .explode("department_tags")
                    .explode("aspect_tags")
                )
                pairs = (
                    complaints.groupby(["department_tags", "aspect_tags"])
                    .size()
                    .sort_values(ascending=False)
                )
                if len(pairs):
                    with st.expander("Topics in negative comments by department"):
                        st.dataframe(
                            pairs.rename_axis(["Department", "Topic"]).reset_index(
                                name="Reviews"
                            ),
                            hide_index=True,
                            width="stretch",
                        )
            topics = grouped(df, tag)
            if not topics.empty:
                for tone, label in [
                    ("Positive", "Positive comments"),
                    ("Negative", "Negative comments"),
                ]:
                    top = topics[tone].nlargest(5)
                    summary = " · ".join(f"{t} ({n})" for t, n in top.items() if n)
                    if summary:
                        st.caption(label)
                        st.write(escape(summary).replace("[", "\\["))
            if page in ("Trends", "Topics", "Staff"):
                exploded = df.explode(GROUPS[tag])
                counts = exploded.groupby([GROUPS[tag], MONTH]).size().unstack(fill_value=0)
                if not counts.empty:
                    with st.expander(f"{tag} by month"):
                        counts.index.name = tag
                        if len(counts.columns) > 1:
                            prior = counts.iloc[:, :-1].mean(axis=1)
                            counts["Change vs. earlier average"] = (
                                (counts.iloc[:, -1] / prior.where(prior > 0) - 1) * 100
                            ).round(1)
                            st.caption(
                                "Change is a percentage for the last month shown. Missing values mean no earlier mentions."
                            )
                        st.dataframe(counts, width="stretch")


def comments(df, page):
    with st.container(key="notes"):
        st.subheader("Customer comments", anchor=False)
        with st.container(horizontal=True, vertical_alignment="bottom"):
            query = st.text_input(
                "Search comments",
                placeholder="Search comments",
                label_visibility="collapsed",
                key="filter_search",
            )
            order = st.selectbox(
                "Sort comments",
                ["Newest first", "Lowest rating", "Highest rating"],
                label_visibility="collapsed",
                key="filter_sort",
            )
        rows = df[
            df.review_text.astype(str).str.contains(
                query.strip(), case=False, regex=False
            )
        ]
        rows = rows.sort_values(
            "Date" if order == "Newest first" else "Stars",
            ascending=order == "Lowest rating",
        )
        total = len(rows)
        if not total:
            st.caption(
                "No comments match your search. Try another word or reset the filters."
            )
            return
        first = 0
        if total > 5:
            first = st.selectbox(
                "Comments",
                list(range(0, total, 5)),
                format_func=lambda i: f"{i+1}–{min(i+5,total)} of {total}",
                key="filter_comments",
            )
        st.caption(f"Showing {first+1}–{min(first+5,total)} of {total}")
        for _, row in rows.iloc[first : first + 5].iterrows():
            date = row.Date.strftime("%b %d, %Y") if pd.notna(row.Date) else "Undated"
            rating = f"{row.Stars:g} / 5" if pd.notna(row.Stars) else "Unrated"
            tags = row[GROUPS.get(page, "department_tags")]
            meta = " · ".join([date, rating, row.Feedback] + tags)
            st.markdown(
                f'<div class="rpnote"><small>{escape(meta)}</small>{escape(str(row.review_text))}</div>',
                unsafe_allow_html=True,
            )
        with st.expander("All matching reviews"):
            cols = {
                "iso_date": "Date",
                "rating": "Stars",
                "review_text": "Comment",
                "Feedback": "How it reads",
                "sentiment_score": "Tone score",
                "department_tags": "Departments",
                "aspect_tags": "Topics",
                "staff_mentions": "Staff",
            }
            st.dataframe(
                rows[list(cols)].rename(columns=cols), hide_index=True, width="stretch"
            )


def report(page, alerts=None):
    start(page)
    ensure_demo()
    data = prepare(st.session_state.processed_reviews_df)
    source(data)
    df = slices(data, page)
    if page == "Staff":
        df = df[df.staff_mentions.map(bool)]
        st.caption(
            "Only reviews with a possible name appear here. Check the wording before drawing conclusions about anyone."
        )
    if page == "Topics":
        df = df[df.aspect_tags.map(bool)]
    if page in ("Trends", "Alerts"):
        df = df.dropna(subset=["Date"])
    if df.empty:
        st.write("No matching reviews. Reset the filters or try another review set.")
    else:
        metrics(df)
        if alerts:
            alerts(df)
        charts(df, page)
        breakdown(df, page)
        comments(df, page)
    about()
