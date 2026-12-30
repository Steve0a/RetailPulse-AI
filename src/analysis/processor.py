import pandas as pd

from src.analysis.preprocess import clean_review_text
from src.analysis.sentiment import get_vader_scores, get_sentiment_label
from src.analysis.tagging import tag_departments, tag_aspects
from src.analysis.entities import extract_person_entities
from src.analysis.dates import parse_review_dates

RAW_REQUIRED_COLUMNS = ["review_text", "rating", "iso_date", "reviewer_name", "source"]
PROCESSED_REQUIRED_COLUMNS = [
    "review_text",
    "rating",
    "iso_date",
    "reviewer_name",
    "source",
    "sentiment_label",
    "sentiment_score",
    "sentiment_compound",
    "department_tags",
    "aspect_tags",
    "staff_mentions",
    "parsed_date",
    "review_month",
]


def _ensure_list_like(value):
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if value is None:
        return []
    try:
        if pd.isna(value):
            return []
    except TypeError:
        pass
    return []


def _derive_primary_keyword(row: pd.Series) -> str:
    for column in ["aspect_tags", "department_tags", "staff_mentions"]:
        value = row.get(column)
        if isinstance(value, (list, tuple)) and value:
            return str(value[0])
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def process_reviews(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        raise ValueError("Input reviews are empty or missing.")

    missing_columns = [col for col in RAW_REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    processed_df = df.copy()
    processed_df["review_text"] = processed_df["review_text"].fillna("").astype(str)
    processed_df["rating"] = pd.to_numeric(processed_df["rating"], errors="coerce")
    processed_df["iso_date"] = processed_df["iso_date"].fillna("").astype(str)
    processed_df["reviewer_name"] = processed_df["reviewer_name"].fillna("").astype(str)
    processed_df["source"] = processed_df["source"].fillna("").astype(str)

    processed_df["clean_review_text"] = processed_df["review_text"].apply(clean_review_text)

    sentiment_scores = processed_df["clean_review_text"].apply(get_vader_scores)
    compound_values = sentiment_scores.apply(lambda score: score.get("compound", 0.0))

    processed_df["sentiment_neg"] = sentiment_scores.apply(lambda score: score.get("neg", 0.0))
    processed_df["sentiment_neu"] = sentiment_scores.apply(lambda score: score.get("neu", 0.0))
    processed_df["sentiment_pos"] = sentiment_scores.apply(lambda score: score.get("pos", 0.0))
    processed_df["sentiment_score"] = compound_values
    processed_df["sentiment_compound"] = compound_values
    processed_df["sentiment_label"] = compound_values.apply(get_sentiment_label)

    processed_df["department_tags"] = processed_df["clean_review_text"].apply(tag_departments).apply(_ensure_list_like)
    processed_df["aspect_tags"] = processed_df["clean_review_text"].apply(tag_aspects).apply(_ensure_list_like)
    processed_df["staff_mentions"] = processed_df["review_text"].apply(extract_person_entities).apply(_ensure_list_like)
    processed_df["primary_keyword"] = processed_df.apply(_derive_primary_keyword, axis=1)

    processed_df["parsed_date"] = parse_review_dates(processed_df["iso_date"])
    processed_df["review_month"] = processed_df["parsed_date"].dt.to_period("M").astype(str)
    processed_df.loc[processed_df["parsed_date"].isna(), "review_month"] = "Unknown"

    for col in PROCESSED_REQUIRED_COLUMNS:
        if col not in processed_df.columns:
            if col in ["department_tags", "aspect_tags", "staff_mentions"]:
                processed_df[col] = [[] for _ in range(len(processed_df))]
            elif col in ["sentiment_score", "sentiment_compound"]:
                processed_df[col] = 0.0
            elif col == "sentiment_label":
                processed_df[col] = "Neutral"
            elif col == "parsed_date":
                processed_df[col] = pd.NaT
            elif col == "review_month":
                processed_df[col] = "Unknown"
            else:
                processed_df[col] = ""

    processed_df["department_tags"] = processed_df["department_tags"].apply(_ensure_list_like)
    processed_df["aspect_tags"] = processed_df["aspect_tags"].apply(_ensure_list_like)
    processed_df["staff_mentions"] = processed_df["staff_mentions"].apply(_ensure_list_like)
    processed_df["sentiment_score"] = pd.to_numeric(processed_df["sentiment_score"], errors="coerce").fillna(0.0)
    processed_df["sentiment_compound"] = processed_df["sentiment_score"]
    processed_df["parsed_date"] = pd.to_datetime(processed_df["parsed_date"], errors="coerce")
    processed_df["review_month"] = processed_df["review_month"].fillna("Unknown").astype(str)

    return processed_df
