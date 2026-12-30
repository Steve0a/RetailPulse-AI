"""Shared interactive report panels for the eight Streamlit pages."""

from html import escape
from base64 import b64encode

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

# Each chart has one home in the report.
VIEWS = {
    "Overview": [0, 1],
    "Feedback": [2, 3],
    "Departments": [8, 7, 9],
    "Topics": [12, 10, 11],
    "Staff": [13, 15, 14],
    "Trends": [5, 4, 6],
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


# Inline paths keep the department key legible without loading an icon font.
DEPARTMENT_ICONS = {
    "Checkout": "M2 4h3l3 12h11l3-9H6 M11 20a1 1 0 1 1-2 0 1 1 0 1 1 2 0 M20 20a1 1 0 1 1-2 0 1 1 0 1 1 2 0",
    "Grocery": "M12 8C2 2 1 15 7 21Q9 23 12 21Q15 23 17 21C23 15 22 2 12 8 M12 8q0-6 6-6-1 5-6 5M12 8l-3-5",
    "Pharmacy": "M9 3h6v6h6v6h-6v6H9v-6H3V9h6Z",
    "Electronics": "M3 4h18v13H3Z M12 17v4 M7 21h10",
    "Pickup": "M3 7l9-4 9 4v11l-9 4-9-4Z M3 7l9 4 9-4 M12 11v11 M8 5l9 4v4",
    "Sporting Goods": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M2 12h20M12 2v20M5 5q8 7 0 14M19 5q-8 7 0 14",
    "Customer Service": "M3 15v-4a9 9 0 0 1 18 0v6q0 4-5 4h-4 M3 11h4v7H3Z M21 11h-4v7h4",
    "Restrooms": "M8 4a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0M3 14V9h7v5M5 12v9M8 12v9M19 4a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0M16 9h3l3 7h-9ZM16 16v5M19 16v5",
    "General Merchandise": "M4 8h16l1 13H3ZM8 11V6a4 4 0 0 1 8 0v5",
}


def feedback_donut(table):
    counts = table["Reviews"].astype(int)
    total = int(counts.sum())
    if not total:
        st.caption("No comments with feedback labels.")
        return
    # The legend stays in the same order even when a filter leaves one category.
    running = 0
    stops, legend = [], []
    for tone, color in TONES.items():
        n = int(counts[tone])
        stops.append(f"{color} {100*running/total}% {100*(running+n)/total}%")
        running += n
        pct = f"{100*n/total:.1f}".removesuffix(".0")
        legend.append(f'<div title="{n} of {total}"><i style="background:{color}"></i>'
                      f'<span>{tone}</span><b>{pct}%</b><small>{n} of {total}</small></div>')
    st.html(f'''<div class="rpshare">
        <div class="rpring" style="background:conic-gradient({','.join(stops)})">
        <div><strong>{total:,}</strong>review{'s' if total!=1 else ''}</div></div>
        <div class="rpsharekey">{''.join(legend)}</div></div>''')


def rating_trend(df):
    rated = df.dropna(subset=["Date", "Stars"])
    if rated.empty:
        st.caption("No dated ratings match these filters.")
        return
    # Leave gaps for months without ratings rather than drawing inferred changes.
    points = rated.set_index("Date")["Stars"].resample("MS").agg(["mean", "count"])
    dates = points.index
    labels = [f"{v:.1f}" if pd.notna(v) else "" for v in points["mean"]]
    fig = go.Figure(go.Scatter(
        x=dates, y=points["mean"].tolist(), connectgaps=False,
        mode="lines+markers+text" if len(points)<=8 else "lines+markers",
        line=dict(color=BLUE,width=3), marker=dict(size=10,color=BLUE,line=dict(width=2,color="white")),
        text=labels,textposition="top center",textfont=dict(color="#12375e",size=14),
        customdata=[f"{n} rating{'s' if n!=1 else ''}" for n in points["count"]],
        hovertemplate="%{x|%b %Y} · %{y:.2f} / 5<br>%{customdata}<extra></extra>",
        cliponaxis=False
    ))
    fig.update_layout(template="plotly_white",height=228,margin=dict(l=26,r=22,t=22,b=34),
                      font=dict(family="IBM Plex Sans, Arial, sans-serif",size=13,color="#405269"),
                      dragmode=False,showlegend=False)
    fig.update_yaxes(range=[0,5.5],dtick=1,gridcolor="#e6ebf0",zerolinecolor="#dfe4e9",fixedrange=True)
    pad=max(pd.Timedelta(days=12),(dates[-1]-dates[0])*0.06)
    fig.update_xaxes(type="date",range=[dates[0]-pad,dates[-1]+pad],showgrid=False,
                     tickmode="array",tickvals=dates[::max(1,(len(dates)+5)//6)],
                     tickformat="%b<br>%Y", fixedrange=True)
    st.plotly_chart(fig, theme=None,config={"displayModeBar":False,"scrollZoom":False})


def department_plot(table, mode):
    average = mode == "average"
    mix = mode == "mix"
    maximum = 5 if average else max(1, table["Reviews"].max())
    body = []
    if average:
        ticks = "".join(f"<span>{k}</span>" for k in range(6))
        body.append(f'<div class="rpdept rpscale"><span>Average stars</span><div>{ticks}</div><b>/ 5</b></div>')
    if mix:
        body.append('<div class="rplegend">' + ''.join(
            f'<span><i style="background:{color}"></i>{tone}</span>'
            for tone, color in TONES.items()) + '</div>')
    for name, row in table.iterrows():
        path = DEPARTMENT_ICONS.get(name, DEPARTMENT_ICONS["General Merchandise"])
        n = int(row["Reviews"])
        val = row["Avg. stars"] if average else n
        value = ("—" if pd.isna(val) else f"{val:.2f}") if average else str(n)
        tip = f"{n} review" + ("s" if n != 1 else "")
        segments = []
        if mix:
            for tone, color in TONES.items():
                count = int(row[tone])
                tip += f" · {tone} {count}"
                if count:
                    segments.append(f'<i style="width:{100*count/maximum}%;background:{color}">{count}</i>')
        elif pd.notna(val):
            if average:
                segments.append(f'<i style="left:{100*val/5}%"></i>')
                tip += f" · {value} out of 5"
            else:
                segments.append(f'<i style="width:{100*val/maximum}%;background:{BLUE}"></i>')
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="#1456ba" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>'
        icon = b64encode(svg.encode()).decode()
        body.append(f'''<div class="rpdept" title="{tip}" aria-label="{escape(str(name))}, {tip}" role="img" tabindex="0">
          <img alt="" width="18" height="18" src="data:image/svg+xml;base64,{icon}">
          <span>{escape(str(name))}</span><div class="{"rpdots" if average else "rprail"}">{''.join(segments)}</div><b>{value}</b>
        </div>''')
    st.html('<div class="rpdepartments">' + ''.join(body) + '</div>')


def topic_feedback(table):
    """Use a common count scale so equally frequent mentions look equally strong."""
    peak = max(1, int(table[list(TONES)].max().max()))
    rows = ['<div class="topicrow topichead"><span>Topic</span>'
            '<span>Positive</span><span>Neutral</span><span>Negative</span><span>Total</span></div>']
    for name, row in table.iterrows():
        cells = []
        for tone, color in TONES.items():
            n = int(row[tone])
            shade = round(10 + 24*n/peak) if n else 0
            cells.append(f'<span class="topiccell" style="background:{color}{round(shade*2.55):02x}" '
                         f'title="{escape(str(name))} · {n} {tone.lower()}">{n if n else "–"}</span>')
        rows.append(f'<div class="topicrow"><span>{escape(str(name))}</span>'
                    + ''.join(cells) + f'<b>{int(row["Reviews"])}</b></div>')
    st.html('<div class="topicmap">' + ''.join(rows) + '</div>')


def topic_treemap(table):
    counts = table["Reviews"].astype(int).tolist()
    labels = [str(name) for name in table.index]
    short = {"Checkout Experience":"Checkout", "Store Organization":"Store layout",
             "Stock Availability":"Stock", "Pickup & Delivery":"Pickup & delivery"}
    colors = ["#194e9b" if n==max(counts) else "#3266b2" if n>max(counts)/2
              else "#c6defb" if n>1 else "#e2eefc" for n in counts]
    fig = go.Figure(go.Treemap(
        labels=[escape(short.get(t,t)).replace("Pickup &amp; delivery", "Pickup &amp;<br>delivery") for t in labels],
        parents=[""]*len(labels), values=counts,
        customdata=[escape(t) for t in labels],
        marker=dict(colors=colors, line=dict(color="white",width=2)),
        pathbar=dict(visible=False),tiling=dict(pad=3, packing="binary"),
        texttemplate="<b>%{label}</b><br>%{value}",
        textposition="middle center",
        textfont=dict(size=16, color=["white" if n>max(counts)/2 else "#12375e" for n in counts]),
        hovertemplate="%{customdata}<br>Reviews mentioning this topic · %{value}<extra></extra>"
    ))
    fig.update_layout(height=248, margin=dict(l=0,r=0,t=0,b=0),
                      font=dict(family="IBM Plex Sans, Arial, sans-serif"))
    st.plotly_chart(fig,theme=None,config={"displayModeBar":False,"scrollZoom":False})


def chart(df, title):
    field, mode = CHARTS[title]
    if field == "Topics" and mode in ("mix", "count"):
        table = grouped(df, field)
        if table.empty:
            return st.caption("No topic mentions match these filters.")
        return topic_feedback(table) if mode == "mix" else topic_treemap(table)
    if field == "Feedback":
        return feedback_donut(grouped(df, field))
    if field == MONTH and mode == "average":
        return rating_trend(df)
    horizontal = field in GROUPS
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
        if field == "Departments":
            department_plot(table, mode)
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
            color = TONES.get(name, BLUE)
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
        height=max(232, 30 * len(labels) + 64) if horizontal else 228,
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
        if field == "Topics" and mode == "mix":
            st.caption("Counts reflect the tone of each whole review. A dash means none.")
        elif field == "Topics" and mode == "count":
            st.caption("Larger tiles mean more reviews mention the topic. One review can mention several topics.")
        elif field in ("Departments", "Topics"):
            st.caption(
                "One review can appear in more than one group. Ratings apply to the whole review."
            )
        elif mode == "mix" or field == "Feedback":
            st.caption(
                "The colors show how the software read each comment. Compare the words with the stars."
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
            if field == "Topics" and mode == "mix":
                negative = int(counts.iloc[0]["Negative"])
                return subject, f"{negative} of those {n} reviews were marked negative." if n>1 else f"The review was marked {rows.iloc[0].Feedback.lower()}."
            if field == "Topics" and mode == "count":
                return subject, f"{int(counts['Reviews'].sum())} topic mentions across {len(df)} reviews."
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
                f"{len(low)} of {len(checkout)} Checkout reviews gave 1–2 stars.",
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
    with st.container(key="visible_comments"):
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


def details(df, page):
    with st.container(key="details" if page == "Overview" else "finding"):
        lead, note = takeaway(df, page)
        st.html(
            f'<div class="rplead"><strong>{escape(lead)}</strong><div>{escape(note)}</div></div>'
        )
        if page == "Overview":
            comments(df, page)


def underlying(df, page):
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
        fields = [field] if field != "Date" else []
        if page == "Feedback" and field != "Stars":
            fields.append("Stars")
        for f in fields:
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
        if page in ("Topics", "Staff"):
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
        if page != "Alerts":
            source(df)
        if page == "Overview":
            metrics(df)
        if alerts:
            alerts(df)
        elif page != "Overview":
            with st.container(key="reportbody"):
                charts(df, page)
                details(df, page)
            underlying(df, page)
        else:
            with st.container(key="reportbody"):
                graph, context = st.columns([1.65, 1], gap="small")
                with graph:
                    charts(df, page)
                with context:
                    details(df, page)
            underlying(df, page)
    if page == "Overview":
        about()
