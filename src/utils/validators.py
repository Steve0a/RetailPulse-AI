import pandas as pd

STANDARD_COLUMNS = ["review_text", "rating", "iso_date", "reviewer_name", "source"]

COLUMN_ALIASES = {
    "review_text": ["review_text", "review", "review_texts", "text", "content", "comment", "comments"],
    "rating": ["rating", "stars", "star_rating", "score", "review_rating"],
    "iso_date": ["iso_date", "date", "review_date", "time", "published_at", "published_date"],
    "reviewer_name": ["reviewer_name", "reviewer", "user", "author", "author_name", "name"],
    "source": ["source", "platform", "channel"],
}


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    lower_map = {str(col).strip().lower(): col for col in df.columns}
    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_map:
                renamed[lower_map[alias]] = target
                break
    return df.rename(columns=renamed)


def standardize_reviews_df(df: pd.DataFrame, default_source: str = "Unknown") -> pd.DataFrame:
    df = normalize_column_names(df.copy())

    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = None

    df["review_text"] = df["review_text"].fillna("").astype(str).str.strip()
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["iso_date"] = pd.to_datetime(df["iso_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["reviewer_name"] = df["reviewer_name"].fillna("Anonymous").astype(str).str.strip()
    df["source"] = df["source"].fillna(default_source).astype(str).str.strip()

    return df[STANDARD_COLUMNS + [c for c in ("store_name","store_number","city","address","review_url","image_url","video_url") if c in df]]


def validate_reviews_df(df: pd.DataFrame) -> list[str]:
    errors = []

    if df.empty:
        return ["No reviews were found. Please load a review file or connect to Google Maps and try again."]

    missing_fields = [col for col in STANDARD_COLUMNS if col not in df.columns]
    if missing_fields:
        errors.append("The review file is missing some required information. Please use a valid review file and try again.")

    if (df["review_text"].astype(str).str.strip() == "").all():
        errors.append("The review file does not contain customer comments. Please upload a file with review text and try again.")

    if df["rating"].isna().all():
        errors.append("The review file does not include usable ratings. Please check the file and try again.")

    invalid_rating_count = df[~df["rating"].between(1, 5, inclusive="both") & df["rating"].notna()].shape[0]
    if invalid_rating_count > 0:
        errors.append("Some ratings are outside the expected 1 to 5 range. Please review the file and try again.")

    if df["iso_date"].isna().all():
        errors.append("The review dates could not be read. Please check the file and try again.")

    return errors

