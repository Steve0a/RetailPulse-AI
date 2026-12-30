import pandas as pd
import requests

from src.utils.validators import standardize_reviews_df

SERPAPI_URL = "https://serpapi.com/search.json"
REQUEST_TIMEOUT_SECONDS = 20


class SerpAPILoaderError(Exception):
    pass


def fetch_google_maps_reviews(api_key: str, place_id: str, max_reviews: int = 50) -> pd.DataFrame:
    params = {
        "engine": "google_maps_reviews",
        "place_id": place_id,
        "api_key": api_key,
        "hl": "en",
        "sort_by": "newestFirst",
    }

    try:
        response = requests.get(SERPAPI_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()
    except requests.Timeout as exc:
        raise SerpAPILoaderError("REQUEST_TIMEOUT") from exc
    except requests.RequestException as exc:
        raise SerpAPILoaderError("REQUEST_FAILED") from exc
    except ValueError as exc:
        raise SerpAPILoaderError("INVALID_RESPONSE") from exc

    reviews = payload.get("reviews", []) or payload.get("reviews_results", [])
    rows = []

    for review in reviews[:max_reviews]:
        user_info = review.get("user") or {}
        rows.append(
            {
                "review_text": review.get("snippet") or review.get("extracted_snippet") or review.get("text") or "",
                "rating": review.get("rating"),
                "iso_date": review.get("iso_date") or review.get("date"),
                "reviewer_name": user_info.get("name") or review.get("user_name") or "Anonymous",
                "source": "Google Maps via SerpAPI",
            }
        )

    df = pd.DataFrame(rows)
    return standardize_reviews_df(df, default_source="Google Maps via SerpAPI")
