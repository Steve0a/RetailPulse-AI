import pandas as pd

PROCESSED_REVIEW_COLUMNS = [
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


def validate_processed_reviews(df, required_columns=None):
    required_columns = required_columns or PROCESSED_REVIEW_COLUMNS

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return False, list(required_columns)

    missing_columns = [col for col in required_columns if col not in df.columns]
    return len(missing_columns) == 0, missing_columns


def get_primary_keyword_series(df: pd.DataFrame) -> pd.Series:
    if df is None or not isinstance(df, pd.DataFrame):
        return pd.Series([], dtype="string")

    if "primary_keyword" in df.columns:
        return df["primary_keyword"].fillna("").astype(str)

    if "aspect_tags" in df.columns:
        return df["aspect_tags"].apply(
            lambda tags: str(tags[0]).strip() if isinstance(tags, (list, tuple)) and len(tags) else ""
        ).astype(str)

    if "department_tags" in df.columns:
        return df["department_tags"].apply(
            lambda tags: str(tags[0]).strip() if isinstance(tags, (list, tuple)) and len(tags) else ""
        ).astype(str)

    return pd.Series([""] * len(df), index=df.index, dtype="string")
