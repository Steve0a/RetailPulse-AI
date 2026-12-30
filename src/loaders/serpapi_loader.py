"""Session-only Walmart searches. Never expose SerpAPI URLs in error messages."""
import re
import pandas as pd
import requests
from src.utils.validators import standardize_reviews_df

STORE_COORDINATES = True
SERPAPI_URL = "https://serpapi.com/search.json"


class SerpAPILoaderError(Exception):
    pass


def _get(key, **params):
    if not key.strip():
        raise SerpAPILoaderError("Enter your SerpAPI key.")
    try:
        r = requests.get(SERPAPI_URL, params=dict(params, api_key=key.strip(), hl="en"),
                         timeout=20, allow_redirects=False)
        if r.status_code in (401, 403):
            raise SerpAPILoaderError("Check your SerpAPI key and account permissions.")
        if r.status_code == 429:
            raise SerpAPILoaderError("Search limit reached. Check your SerpAPI allowance.")
        r.raise_for_status()
        result = r.json()
    except (requests.RequestException, ValueError):
        raise SerpAPILoaderError("Search failed. Check your connection and try again.") from None
    if not isinstance(result, dict) or result.get("error"):
        raise SerpAPILoaderError("No usable result. Check the location, key and remaining searches.")
    return result


def find_stores(key, number="", region="", country=""):
    number = number.strip().lstrip("#")
    if number and not re.fullmatch("[0-9]{1,8}", number):
        raise SerpAPILoaderError("Use digits for the store number.")
    if not any((number, region.strip(), country.strip())):
        raise SerpAPILoaderError("Enter a store number or location.")
    query = " ".join(filter(None, ["Walmart", "store #" + number if number else "",
                                  region.strip(), country.strip()]))
    result = _get(key, engine="google_maps", type="search", q=query)
    matches = {}
    for item in [result.get("place_results")] + (result.get("local_results") or []):
        if not isinstance(item, dict):
            continue
        title = item.get("title") or ""
        pid = item.get("place_id") or item.get("data_id")
        if not pid or not re.search(r"wal[ -]?mart", title, re.I):
            continue
        matches[pid] = {"id": pid, "title": title, "address": item.get("address") or "",
                        "number": number, "gps": item.get("gps_coordinates") or {}}
    return list(matches.values())


def fetch_google_maps_reviews(api_key: str, place_id: str, max_reviews: int = 50) -> pd.DataFrame:
    limit = min(100, max(1, int(max_reviews)))
    field = "data_id" if place_id.startswith("0x") else "place_id"
    params = {field: place_id, "engine": "google_maps_reviews", "sort_by": "newestFirst"}
    seen, tokens, rows = set(), set(), []
    for page in range(3):
        payload = _get(api_key, **params, num=min(60, limit - len(rows)))
        for item in payload.get("reviews") or payload.get("reviews_results") or []:
            snippet = item.get("snippet") or item.get("text") or ""
            if not snippet:
                extracted = item.get("extracted_snippet") or {}
                snippet = extracted.get("original", "") if isinstance(extracted, dict) else extracted
            if not isinstance(snippet, str) or not snippet.strip():
                continue
            date = item.get("iso_date") or item.get("iso_date_of_last_edit")
            uid = item.get("review_id") or (date, snippet, item.get("rating"))
            if uid in seen:
                continue
            seen.add(uid)
            rows.append(dict(review_text=snippet, rating=item.get("rating"), iso_date=date,
                             reviewer_name="Anonymous", source="Google Maps via SerpAPI"))
            if len(rows) >= limit:
                break
        token = (payload.get("serpapi_pagination") or {}).get("next_page_token")
        if len(rows) >= limit or not token or token in tokens:
            break
        tokens.add(token)
        params["next_page_token"] = token
    if not rows:
        raise SerpAPILoaderError("No written reviews found for this location.")
    return standardize_reviews_df(pd.DataFrame(rows), default_source="Google Maps via SerpAPI")
