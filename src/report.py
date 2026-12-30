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


def takeaway(df, page):
    title = st.session_state.get("chart_" + page)
    field, mode = CHARTS.get(title, ("Date", "stars"))
    rated = df.dropna(subset=["Stars"])
    if field in GROUPS:
        counts = grouped(df, field)
        if len(counts):
            name = counts.index[0]
            rows = df[df[GROUPS[field]].apply(lambda tags: name in tags)]
            n = len(rows)
            subject = f"{name} appears in {n} of {len(df)} reviews."
            if field == "Staff":
                return (
                    subject,
                    "The stars rate the whole visit. Check what the shopper actually said about the person.",
                )
            return subject, rating_note(rows)
    if field == MONTH:
        months = grouped(df, MONTH)
        if len(months):
            last = months.iloc[-1]
            n = int(last["Reviews"])
            label = pd.Timestamp(months.index[-1] + "-01").strftime("%B %Y")
            return f"{label} has {n} review{'s' if n!=1 else ''}.", rating_note(
                df[df[MONTH] == months.index[-1]]
            )
    if field == "Feedback" or mode == "mix":
        mismatch = rated[
            (rated.Stars.le(2) & rated.Feedback.eq("Positive"))
            | (rated.Stars.ge(4) & rated.Feedback.eq("Negative"))
        ]
        if len(mismatch):
            row = mismatch.iloc[0]
            return (
                f"One {row.Stars:g}-star review was marked {row.Feedback.lower()}.",
                "Read the original wording to see what the software may have missed.",
            )
        return (
            f"{df.Feedback.eq('Positive').sum()} of {len(df)} comments were marked positive.",
            rating_note(df),
        )
    checkout = df[df.department_tags.apply(lambda tags: "Checkout" in tags)]
    if (
        page == "Overview"
        and field == "Date"
        and len(checkout) >= 2
        and len(checkout.Stars.dropna()) == len(checkout)
    ):
        low = checkout[checkout.Stars.le(2)]
        if len(low):
            words = " ".join(low.review_text.astype(str)).lower()
            note = "Read the low ratings to see where shoppers needed help."
            if "long lines" in words and "self-checkout area was confusing" in words:
                note = "Shoppers mentioned long lines and confusing self-checkout."
            return (
                f"{len(low)} of {len(checkout)} reviews tagged Checkout gave one or two stars.",
                note,
            )
    if len(rated):
        return (
            rating_note(rated),
            f"{rated.Stars.ge(4).sum()} of {len(rated)} ratings were four stars or higher.",
        )
    return "No star ratings are available.", "Read the comments for more detail."


def rating_note(rows):
    stars = rows.Stars.dropna()
    if not len(stars):
        return "No star ratings were recorded."
    if len(stars) == 1:
        return f"The only rating was {stars.iloc[0]:g} out of 5."
    return f"The average was {stars.mean():.2f} out of 5 across {len(stars)} ratings."


@st.fragment
def comments(df, page):
    with st.expander(
        f"Read customer comments ({len(df):,})", icon=":material/chat_bubble_outline:"
    ):
        with st.popover("Search and sort", icon=":material/tune:"):
            query = st.text_input("Search comments", key="filter_search").strip()
            order = st.selectbox(
                "Sort comments",
                ["Newest first", "Lowest rating", "Highest rating"],
                key="filter_sort",
            )
        rows = df[
            df.review_text.astype(str).str.contains(query, case=False, regex=False)
        ]
        rows = rows.sort_values(
            "Date" if order == "Newest first" else "Stars",
            ascending=order == "Lowest rating",
            kind="stable",
        )
        n = len(rows)
        if query:
            st.caption(f"Matching “{query}”")
        if not n:
            st.caption("No matching comments. Change the search above.")
            return
        state = st.session_state
        signature = (page, query, order, tuple(rows.index), state.get("data_source"))
        if state.get("filter_scope") != signature:
            state.filter_scope = signature
            state.filter_index = 0

        def move(step):
            state.filter_index = (state.filter_index + step) % n

        i = state.filter_index
        row = rows.iloc[i]
        date = row.Date.strftime("%b %d, %Y") if pd.notna(row.Date) else "Undated"
        tags = row[GROUPS.get(page, "department_tags")]
        meta = " · ".join(tags + [date])
        stars = "Unrated"
        if pd.notna(row.Stars):
            k = int(row.Stars)
            stars = (
                f'<span aria-label="{row.Stars:g} out of 5">{"★"*k}<i>{"★"*(5-k)}</i></span>'
                if k == row.Stars
                else f"{row.Stars:g} / 5"
            )
        st.html(
            f'<div class="rpquote"><div>{stars} &nbsp; {escape(meta)}</div><blockquote>“{escape(str(row.review_text))}”</blockquote></div>'
        )
        with st.container(
            horizontal=True, vertical_alignment="center", key="reviewsteps"
        ):
            st.caption(f"{i+1} of {n}")
            if n > 1:
                for label, icon, step in [
                    ("Previous comment", "chevron_left", -1),
                    ("Next comment", "chevron_right", 1),
                ]:
                    st.button(
                        label,
                        icon=f":material/{icon}:",
                        help=label,
                        key="review_" + icon,
                        on_click=move,
                        args=(step,),
                    )


def details(df, page, alerts=None):
    with st.container(key="details"):
        lead, note = takeaway(df, page)
        st.html(
            f'<div class="rplead"><strong>{escape(lead)}</strong><div>{escape(note)}</div></div>'
        )
        comments(df, page)
        with st.expander("View underlying data", icon=":material/table_chart:"):
            tables = {
                "Matching reviews": df[
                    [
                        "iso_date",
                        "Stars",
                        "review_text",
                        "Feedback",
                        "sentiment_score",
                        "department_tags",
                        "aspect_tags",
                        "staff_mentions",
                    ]
                ].rename(
                    columns={
                        "iso_date": "Date",
                        "review_text": "Comment",
                        "Feedback": "How it reads",
                        "sentiment_score": "Tone score",
                        "department_tags": "Departments",
                        "aspect_tags": "Topics",
                        "staff_mentions": "Staff",
                    }
                )
            }
            field, mode = CHARTS.get(
                st.session_state.get("chart_" + page), ("Date", "stars")
            )
            default = {
                "Overview": "Departments",
                "Trends": MONTH,
                "Feedback": "Stars",
                "Alerts": MONTH,
            }.get(page, page)
            fields = [field, default]
            if page in ("Departments", "Overview", "Trends", "Topics"):
                fields.append("Topics")
            for f in dict.fromkeys(fields):
                if f in ("Date", "Upload"):
                    continue
                table = grouped(df, f).reset_index()
                if f == "Stars":
                    table = table.drop(columns="Avg. stars")
                if f == "Feedback":
                    table = table.drop(columns=list(TONES))
                tables["By " + f.lower()] = table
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
                    tables["Topics in negative comments by department"] = (
                        pairs.rename_axis(["Department", "Topic"]).reset_index(
                            name="Reviews"
                        )
                    )
            if page in ("Trends", "Topics", "Staff"):
                tag = "Staff" if page == "Staff" else "Topics"
                counts = (
                    df.explode(GROUPS[tag])
                    .groupby([GROUPS[tag], MONTH])
                    .size()
                    .unstack(fill_value=0)
                )
                if not counts.empty:
                    if len(counts.columns) > 1:
                        prior = counts.iloc[:, :-1].mean(axis=1)
                        counts["Last month vs. earlier average (%)"] = (
                            (counts.iloc[:, -1] / prior.where(prior > 0) - 1) * 100
                        ).round(1)
                    tables[tag + " by month"] = counts.rename_axis(tag).reset_index()
            if alerts:
                for key in ("priority", "type"):
                    tables["Alerts by " + key] = (
                        pd.Series([a[key] for a in alerts])
                        .value_counts()
                        .rename_axis(key.title())
                        .reset_index(name="Alerts")
                    )
            options = list(tables)
            chosen = (
                st.selectbox("Choose a table", options, index=1)
                if len(options) > 1
                else options[0]
            )
            st.dataframe(tables[chosen], hide_index=True, width="stretch")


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
        items = alerts(df) if alerts else None
        charts(df, page)
        details(df, page, items)
    about()
