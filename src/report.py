"""Shared interactive report panels for the eight Streamlit pages."""

from html import escape
from src.presentation import DOCS, payload, script_json

import pandas as pd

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
    "Customer experience": ("Feedback", "count"),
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
    "Overview": [1, 0],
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
    st.title("Customer reviews" if page=="Overview" and st.session_state.get("data_source")=="CSV Upload" else TITLES[page], anchor=False)


def about():
    with st.expander("About this project"):
        st.write(
            "RetailPulse is an independent Walmart portfolio demo. Ratings come from shoppers. Software estimates how the comments sound and can miss sarcasm or complaints."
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
    st.caption(f"{len(df):,} reviews{period}")
    st.html('<div class="rpBadge" id="rpSource"></div>')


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
            options = sorted(values, reverse=field in ("Stars", MONTH, "Year"))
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


def chart(df, title):
    field, mode = CHARTS.get(title, ("period", "count"))
    key = {"Stars":"r", "Feedback":"t", "Departments":"tags", "Topics":"topics",
           "Staff":"staff", MONTH:"month"}.get(field, "period")
    bundle = payload(df, st.session_state.data_source == "Demo Walmart Data")
    css = (DOCS / "pulse.css").read_text(encoding="utf-8")
    js = (DOCS / "pulse.js").read_text(encoding="utf-8")
    st.html(f"""<div id="rpChart" data-source="{escape(script_json(bundle))}"></div><style>{css}</style>
    <script>
    {js};
    (()=>{{
      const data=JSON.parse(document.currentScript.parentElement.querySelector("#rpChart").dataset.source), rows=data.rows
      window.rpRows=rows
      const badge=document.getElementById("rpSource")
      if(badge)Pulse.badge(badge,data.meta)
      Pulse.chart(document.getElementById("rpChart"),rows,"{key}","{mode}",{script_json(DEPARTMENT_ICONS)})
      document.querySelectorAll('.rpmetrics>div').forEach((b,i)=>{{
        b.tabIndex=0;b.setAttribute('role','button')
        b.onclick=()=>Pulse.show(2>i?rows:rows.filter(r=>r.t===Pulse.tones[i-2]),b.firstChild.textContent)
        b.onkeydown=e=>{{if(e.key==='Enter'||e.key===' '){{e.preventDefault();b.click()}}}}
      }})
      document.querySelectorAll('.rpquote').forEach(b=>{{
        b.tabIndex=0;b.setAttribute('role','button')
      }})
      if(!window.rpBound){{
        window.rpBound=true
        const open=e=>{{
          const quote=e.target.closest('.rpquote')
          if(quote){{const r=window.rpRows.find(x=>x.id===Number(quote.dataset.id));if(r)Pulse.read(r)}}
        }}
        document.addEventListener('click',open)
        document.addEventListener('keydown',e=>{{if(e.key==='Enter'&&e.target.matches('.rpquote'))open(e)}})
      }}
    }})()
    </script>""", unsafe_allow_javascript=True)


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
                "Select a group to read the matching comments."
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
    if page != "Overview" and (field == "Feedback" or mode == "mix"):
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
        and field == "Stars"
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
            f'<div class="rpquote" tabindex="0" role="button" data-id="{row.name}"><div>{stars} &nbsp; {escape(meta)}</div><blockquote>“{escape(str(row.review_text))}”</blockquote></div>'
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
        source(df)
        if page == "Overview":
            metrics(df)
        if alerts:
            alerts(df)
        elif page != "Overview":
            with st.container(key="reportbody"):
                charts(df, page)
                details(df, page)
        else:
            with st.container(key="reportbody"):
                graph, context = st.columns([1.65, 1], gap="small")
                with graph:
                    charts(df, page)
                with context:
                    details(df, page)
    if page == "Overview":
        about()

