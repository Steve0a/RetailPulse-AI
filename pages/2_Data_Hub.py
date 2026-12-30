from datetime import datetime
import pandas as pd
import streamlit as st

from src.analysis import process_reviews
from src.loaders.csv_loader import CSVUploadError, load_csv_reviews
from src.loaders.demo_loader import load_demo_reviews
from src.loaders import serpapi_loader as maps

# Streamlit may keep the previous loader in memory during a rolling update.
if not hasattr(maps, "STORE_COORDINATES"):
    from importlib import reload
    reload(maps)

from src.utils.validators import validate_reviews_df
from src.components.ui import (
    render_progress_steps,
    render_info_notice,
    render_empty_state,
    render_app_sidebar,
    apply_theme,
    info_banner,
    render_kpi_card,
    render_page_header,
    section_title,
)

st.set_page_config(page_title="Load Reviews | RetailPulse AI", page_icon="🗂️", layout="wide")

DISPLAY_COLUMN_NAMES = {
    "review_text": "Customer Comment",
    "iso_date": "Review Date",
    "rating": "Star Rating",
    "sentiment_label": "How customers feel",
    "sentiment_score": "Tone score",
}


def initialize_state():
    st.session_state.setdefault("reviews_df", None)
    st.session_state.setdefault("processed_reviews_df", None)
    st.session_state.setdefault("data_source", "Not loaded")
    st.session_state.setdefault("source_metadata", {})


def clear_current_review_set():
    for key in ["reviews_df", "processed_reviews_df", "data_source", "source_metadata"]:
        if key in st.session_state:
            del st.session_state[key]
    initialize_state()
    st.success("The current review set has been cleared.")


def save_dataset(df: pd.DataFrame, source_label: str, source_metadata: dict | None = None):
    st.session_state["reviews_df"] = df
    st.session_state["data_source"] = source_label
    st.session_state["source_metadata"] = source_metadata or {}


def process_and_store_dataset():
    reviews_df = st.session_state.get("reviews_df")
    if reviews_df is None or reviews_df.empty:
        st.error("No reviews are ready yet. Please load reviews before starting the analysis.")
        return

    existing_processed = st.session_state.get("processed_reviews_df")
    if isinstance(existing_processed, pd.DataFrame) and not existing_processed.empty:
        st.info("An earlier review analysis is already available. It will be replaced with the new reviews.")

    try:
        with st.spinner("Reviewing customer feedback and preparing the analysis..."):
            processed_df = process_reviews(reviews_df)
        st.session_state["processed_reviews_df"] = processed_df
        metadata = st.session_state.get("source_metadata", {})
        metadata["last_processed_time"] = datetime.now().isoformat()
        st.session_state["source_metadata"] = metadata
        st.success("The review analysis is ready. You can now open the dashboard pages.", icon="✅")
    except Exception:
        st.session_state["processed_reviews_df"] = None
        st.error("The reviews were uploaded, but the analysis could not be completed. Please check the file and try again.")


def validate_and_process_loaded_df(df: pd.DataFrame, source_label: str, source_metadata: dict | None = None):
    errors = validate_reviews_df(df)
    if errors:
        for error in errors:
            st.error(error)
        return

    save_dataset(df, source_label, source_metadata=source_metadata)
    st.success(f"{source_label} was loaded successfully. The reviews are ready for analysis.")
    process_and_store_dataset()


def _rename_display_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in DISPLAY_COLUMN_NAMES.items() if k in df.columns})


def _get_date_range(df: pd.DataFrame) -> str:
    if not isinstance(df, pd.DataFrame) or df.empty or "iso_date" not in df.columns:
        return "-"
    parsed_dates = pd.to_datetime(df["iso_date"], errors="coerce").dropna()
    if parsed_dates.empty:
        return "-"
    return f"{parsed_dates.min().date()} to {parsed_dates.max().date()}"


def _get_average_rating(df: pd.DataFrame) -> str:
    if not isinstance(df, pd.DataFrame) or df.empty or "rating" not in df.columns:
        return "0.0"
    ratings = pd.to_numeric(df["rating"], errors="coerce").dropna()
    if ratings.empty:
        return "0.0"
    return f"{ratings.mean():.1f}"


def _last_updated_text() -> str:
    metadata = st.session_state.get("source_metadata", {}) or {}
    last_processed_time = metadata.get("last_processed_time")
    if not last_processed_time:
        return "Load reviews to get started"
    try:
        dt = pd.to_datetime(last_processed_time)
        return dt.strftime("%b %d, %Y %I:%M %p")
    except Exception:
        return "Recently updated"


def render_progress_row():
    render_progress_steps([
        {"number": 1, "title": "Choose a review source", "subtitle": "Select where your reviews come from", "active": True},
        {"number": 2, "title": "Load reviews", "subtitle": "Upload or fetch your reviews"},
        {"number": 3, "title": "Process & analyze", "subtitle": "AI analyzes and prepares insights"},
    ])


def render_top_notice():
    reviews_df = st.session_state.get("reviews_df")
    if isinstance(reviews_df, pd.DataFrame) and not reviews_df.empty:
        count = len(reviews_df)
        label = f"{count} reviews loaded"
        text = f"Current source: {st.session_state.get('data_source', 'Loaded')}"
    else:
        label = "No reviews loaded yet"
        text = "Load reviews to get started"
    render_info_notice(label, text)


def choose_store(stores, example=False):
    import math
    import pydeck as pdk

    pins = []
    for idx, store in enumerate(stores):
        coords = store.get("gps") or {}
        try:
            lat, lon = float(coords["latitude"]), float(coords["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        if -85 <= lat <= 85 and -180 <= lon <= 180:
            pins.append(dict(lat=lat, lon=lon, index=idx, name=store["title"],
                             address=store["address"], label=str(idx + 1)))

    revision = "example" + "-".join(x["number"] for x in stores) if example else st.session_state.get("store_revision", 0)
    field = f"store_choice_{revision}"
    if pins:
        st.caption("Pick a blue dot or choose an address below. Check the address before loading reviews.")
        ys = [p["lat"] for p in pins]
        xs = [p["lon"] for p in pins]
        span = max(max(xs)-min(xs), (max(ys)-min(ys))*2, 0.04)
        view = pdk.ViewState(latitude=(min(ys)+max(ys))/2, longitude=(min(xs)+max(xs))/2,
                             zoom=max(0, min(13, math.log2(148/span))))
        dots = pdk.Layer("ScatterplotLayer", pins, id="stores", get_position="[lon, lat]",
                         get_radius=1, radius_min_pixels=14, radius_max_pixels=14, get_fill_color=[0,83,226],
                         pickable=True, auto_highlight=True, highlight_color=[0,48,145,240],
                         stroked=True, get_line_color=[255,255,255], line_width_min_pixels=2)
        numbers = pdk.Layer("TextLayer", pins, id="numbers", get_position="[lon, lat]",
                            get_text="label", get_size=13, get_color=[255,255,255], pickable=False)
        deck = pdk.Deck(layers=[dots, numbers], initial_view_state=view, map_style="light",
                        map_provider="carto", tooltip={"text": "{name}\n{address}"})
        event = st.pydeck_chart(deck, height=350, key=f"store_map_{revision}",
                                on_select="rerun", selection_mode="single-object")
        indices = event.selection.get("indices", {}).get("stores", [])
        current = indices[0] if indices else None
        if current != st.session_state.get(f"last_pin_{revision}"):
            st.session_state[f"last_pin_{revision}"] = current
            if isinstance(current, int) and 0 <= current < len(pins):
                st.session_state[field] = pins[current]["index"]
        st.caption("Map numbers match the list below. They are not Walmart store numbers.")
    if len(pins) < len(stores):
        st.caption("Some locations have no map coordinates. All matches are listed below.")
    choice = st.selectbox("Store address", list(range(len(stores))), index=None, key=field,
                          placeholder="Choose a store",
                          format_func=lambda i: f"{i+1}. {stores[i]['title']} · {stores[i]['address'] or 'Address unavailable'}")
    if choice is not None:
        store = stores[choice]
        st.text(store["title"] + " · " + (store["address"] or "Address unavailable"))
        return store
    return None


def use_example_store():
    location = st.session_state.example_location
    st.session_state.lookup_number = location["number"]
    st.session_state.lookup_region = location["address"]
    st.session_state.lookup_country = "United States"
    st.session_state.maps_results = (None, [])


def render_source_cards():
    source = st.radio("Review source", ["Find a store", "Upload a CSV", "Try sample reviews"], horizontal=True)
    if source == "Find a store":
        with st.container(border=True):
            st.markdown("### Which Walmart do you want to check?")
            from urllib.parse import urlencode
            location = st.text_input("ZIP code, city or store number", placeholder="64152 or Kansas City, MO", max_chars=110).strip()
            if location:
                term = "Walmart near " + location
                if location.startswith("#") or (location.isdigit() and len(location) < 5):
                    term = "Walmart store #" + location.lstrip("#")
                st.link_button("See stores on Google Maps ↗", "https://www.google.com/maps/search/?" + urlencode({"api": "1", "query": term}), type="primary")
            st.caption("Choose a store in Google Maps and open Reviews. No API key needed. This does not change the sample dashboard.")
            st.session_state.pop("example_location", None)
            if not location or location in ("64133", "64138", "64055", "4553", "1094", "1014"):
                st.markdown("#### Kansas City area map")
                samples = [
                    ("4553", "11601 E US Highway 40, Kansas City, MO 64133", 39.04514, -94.44292),
                    ("1094", "10300 E Highway 350, Raytown, MO 64138", 38.9838, -94.4593),
                    ("1014", "4000 S Bolger Rd, Independence, MO 64055", 39.04622, -94.36633),
                ]
                locations = [dict(number=n, title="Walmart #" + n, address=a,
                                  gps=dict(latitude=y, longitude=x)) for n,a,y,x in samples]
                if location:
                    locations = [x for x in locations if location in (x["number"], x["address"][-5:])]
                demo_store = choose_store(locations, example=True)
                if demo_store:
                    url = "https://www.google.com/maps/search/?" + urlencode({"api": "1", "query": "Walmart " + demo_store["address"]})
                    st.link_button("Read this store’s reviews on Google Maps ↗", url)
                    st.session_state.example_location = demo_store
            else:
                st.caption("For other locations, use the Google Maps link above.")
            with st.expander("Optional · Import reviews into RetailPulse with SerpAPI"):
                if st.session_state.get("example_location"):
                    st.button("Use the selected store", on_click=use_example_store)
                st.caption("Enter a store number or a location. Confirm the address before fetching reviews.")
                key = st.text_input("Your SerpAPI key", type="password", key="maps_key",
                                    help="Used by the app server for searches in this session. Never share your key publicly.")
                st.link_button("Get a free SerpAPI key ↗", "https://serpapi.com/manage-api-key")
                number = st.text_input("Store number", placeholder="e.g. 4553", max_chars=9, key="lookup_number")
                region = st.text_input("City, state or province", placeholder="Kansas City, Missouri", max_chars=100, key="lookup_region")
                country = st.text_input("Country", placeholder="United States", max_chars=64, key="lookup_country")
                search = (number.strip(), region.strip(), country.strip())
                if st.session_state.get('maps_results', (None, []))[1]:
                    if st.button('Back to the Kansas City map'):
                        st.session_state.pop('maps_results', None)
                        st.rerun()
                if st.button("Find stores", type="primary"):
                    st.session_state.store_revision = st.session_state.get("store_revision", 0) + 1
                    st.session_state.pop("example_location", None)
                    st.session_state.pop("maps_results", None)
                    try:
                        with st.spinner("Finding stores…"):
                            stores = maps.find_stores(key, *search)
                        st.session_state.maps_results = (search, stores)
                    except maps.SerpAPILoaderError as exc:
                        st.error(str(exc))
                previous, stores = st.session_state.get("maps_results", (None, []))
                selected = None
                if previous == search:
                    if stores:
                        selected = choose_store(stores)
                    else:
                        st.info("No Walmart found. Try adding a city or a postal code.")
                with st.expander("Already have a Google Place ID?"):
                    manual = st.text_input("Place ID", max_chars=240).strip()
                if selected and manual:
                    st.info("Clear the Place ID to use the selected location.")
                if selected or manual:
                    limit = st.select_slider("Newest written reviews", options=[10, 25, 50, 100], value=25)
                    st.caption("One search for stores and up to three review requests. Only written reviews returned by Maps are included. Text analysis is intended for English.")
                    if st.button("Analyze reviews", type="primary", disabled=bool(selected and manual)):
                        pid = selected["id"] if selected else manual
                        try:
                            with st.spinner("Retrieving written reviews…"):
                                reviews = maps.fetch_google_maps_reviews(key, pid, limit)
                            label = selected["address"] or selected["title"] if selected else "Google Maps"
                            from html import escape
                            if validate_reviews_df(reviews):
                                st.error("The returned reviews lack usable dates or ratings. Try another location.")
                                return
                            validate_and_process_loaded_df(reviews, "Google Maps · " + escape(label),
                                source_metadata={"mode": "serpapi", "place_id": pid,
                                                 "store_number": number if manual and number.isascii() and number.isdigit() else "", "requested_number": number, "max_reviews": limit})
                            if st.session_state.get("source_metadata", {}).get("place_id") == pid and st.session_state.get("processed_reviews_df") is not None:
                                st.switch_page("pages/3_Executive_Dashboard.py")
                        except maps.SerpAPILoaderError as exc:
                            st.error(str(exc))

    elif source == "Upload a CSV":
        with st.container(border=True):
            st.markdown("### 📄 Upload CSV File")
            st.write("Upload a CSV file containing your Walmart store reviews.")
            st.info("Supports CSV format with review text, rating, date, and reviewer information.")
            store_csv = st.text_input("Store number (optional)", max_chars=8, placeholder="Single store only", key="store_csv")
            if store_csv and not (store_csv.isascii() and store_csv.isdigit()):
                st.info("Enter digits only. This upload will otherwise have no store number.")
                store_csv = ""
            uploaded_file = st.file_uploader("Upload Walmart review CSV", type=["csv"], label_visibility="collapsed")
            if uploaded_file is not None:
                try:
                    with st.spinner("Loading review file..."):
                        df = load_csv_reviews(uploaded_file)
                    validate_and_process_loaded_df(df, "CSV Upload", source_metadata={"mode": "csv", "file_name": uploaded_file.name, "store_number": store_csv})
                except CSVUploadError as exc:
                    if str(exc) == "FILE_TOO_LARGE":
                        st.error("The file is too large to upload. Please use a CSV under 5 MB.")
                    elif str(exc) == "TOO_MANY_ROWS":
                        st.error("The file includes too many reviews at one time. Please upload 10,000 rows or fewer.")
                    else:
                        st.error("The file could not be read. Please upload a valid review CSV and try again.")
                except Exception:
                    st.error("The file could not be read. Please upload a valid review CSV and try again.")

    else:
        with st.container(border=True):
            st.markdown("### ⭐ Demo Mode")
            st.write("Load a sample Walmart review dataset to explore the app.")
            st.caption("10 sample reviews · No assigned store")
            if st.button("Load Demo Reviews", use_container_width=True, type="primary"):
                try:
                    with st.spinner("Loading demo reviews..."):
                        df = load_demo_reviews()
                    validate_and_process_loaded_df(df, "Demo Walmart Data", source_metadata={"mode": "demo"})
                except Exception:
                    st.error("The demo reviews could not be loaded right now. Please try again.")


def render_review_summary():
    reviews_df = st.session_state.get("reviews_df")
    processed_df = st.session_state.get("processed_reviews_df")
    review_count = len(reviews_df) if isinstance(reviews_df, pd.DataFrame) else 0
    data_source = st.session_state.get("data_source", "Not loaded")
    date_range = _get_date_range(reviews_df)
    avg_rating = _get_average_rating(reviews_df)

    if not review_count:
        return
    left, right = st.tabs(["Your reviews", "Latest comments"])
    with left:
        st.caption(data_source)
        k1, k2, k3 = st.columns(3, gap="small")
        with k1:
            render_kpi_card("Total Reviews", str(review_count), "Loaded into the app")
        with k2:
            render_kpi_card("Average Rating", avg_rating, "Across the current set")
        with k3:
            render_kpi_card("Date Range", date_range, "Review timeline")
        message = (
            "Your reviews are ready. Choose a page from the menu to explore them."
            if isinstance(processed_df, pd.DataFrame) and not processed_df.empty
            else "No reviews loaded yet. Choose a source above to get started."
        )
        st.info(message)

    with right:
        section_title("Latest reviews")
        preview_df = reviews_df.head(5) if isinstance(reviews_df, pd.DataFrame) and not reviews_df.empty else None
        if isinstance(preview_df, pd.DataFrame) and not preview_df.empty:
            display_df = _rename_display_columns(preview_df.copy())
            show_cols = [c for c in ["Customer Comment", "Star Rating", "Review Date"] if c in display_df.columns]
            st.dataframe(display_df[show_cols], use_container_width=True, hide_index=True)
        else:
            render_empty_state("💬", "No reviews to display", "Load reviews from any source to see a preview here.")


def render_bottom_banner():
    col1, col2 = st.columns([3.2, 1], gap="large")
    with col1:
        info_banner(
            "Your data is secure",
            "Your reviews are processed securely and are only used for analysis during this session.",
        )
    with col2:
        st.write("")
        if st.button("🗑️ Clear current review set", use_container_width=True):
            clear_current_review_set()


def _should_load_demo_from_query() -> bool:
    try:
        demo_param = st.query_params.get("demo")
        if demo_param is None:
            return False
        return str(demo_param).lower() == "true"
    except Exception:
        # Fallback for older Streamlit versions
        try:
            params = st.experimental_get_query_params()
            return params.get("demo", ["false"])[0].lower() == "true"
        except Exception:
            return False


def main():
    initialize_state()
    apply_theme()
    render_app_sidebar('load_reviews')
    
    # Handle demo loading from query params
    if _should_load_demo_from_query() and not st.session_state.get("demo_loaded_from_home", False):
        try:
            with st.spinner("Loading demo reviews..."):
                df = load_demo_reviews()
            validate_and_process_loaded_df(df, "Demo Walmart Data", source_metadata={"mode": "demo"})
            st.session_state["demo_loaded_from_home"] = True
        except Exception:
            st.error("The demo reviews could not be loaded right now. Please try again.")

    render_page_header(
        "Customer reviews",
        "Find or add reviews",
        "Search for a Walmart, upload a file or explore the sample reviews.",
    )
    render_source_cards()
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    render_review_summary()
    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    with st.expander("About this project"):
        st.write("Steve Oduro-Amoyaw built RetailPulse to help store teams understand what shoppers liked and what needs attention.")
        st.caption("The demo uses 10 sample reviews. A computer estimates how people feel from their words. Check the original comments, especially when the stars tell a different story.")
        st.markdown("[Walmart #4553 · Kansas City case study](https://github.com/Steve0a/Walmart-cx-analysis) · [Project code](https://github.com/Steve0a/RetailPulse-AI)")
