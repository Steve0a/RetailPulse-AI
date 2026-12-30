import pandas as pd



def get_primary_metrics(df: pd.DataFrame) -> dict:
    total_reviews = len(df)
    avg_rating = round(df["rating"].dropna().mean(), 2) if "rating" in df.columns else 0
    sentiment_field = "sentiment_score" if "sentiment_score" in df.columns else "sentiment_compound" if "sentiment_compound" in df.columns else None
    avg_sentiment = round(df[sentiment_field].dropna().mean(), 3) if sentiment_field else 0
    negative_share = 0
    positive_share = 0
    neutral_share = 0
    if "sentiment_label" in df.columns and total_reviews > 0:
        sentiment_counts = df["sentiment_label"].value_counts()
        positive_share = round((sentiment_counts.get("Positive", 0) / total_reviews) * 100, 1)
        negative_share = round((sentiment_counts.get("Negative", 0) / total_reviews) * 100, 1)
        neutral_share = round((sentiment_counts.get("Neutral", 0) / total_reviews) * 100, 1)

    return {
        "total_reviews": total_reviews,
        "avg_rating": avg_rating,
        "avg_sentiment": avg_sentiment,
        "positive_share": positive_share,
        "negative_share": negative_share,
        "neutral_share": neutral_share,
    }



def explode_tag_counts(df: pd.DataFrame, column_name: str) -> pd.Series:
    if column_name not in df.columns:
        return pd.Series(dtype="int64")

    exploded = df[column_name].explode().dropna()
    if exploded.empty:
        return pd.Series(dtype="int64")
    return exploded.value_counts()



def get_top_aspects(df: pd.DataFrame) -> dict:
    if "aspect_tags" not in df.columns or "sentiment_label" not in df.columns:
        return {
            "top_complaint_aspect": "N/A",
            "top_praised_aspect": "N/A",
            "negative_aspects": {},
            "positive_aspects": {},
        }

    negative_counts = explode_tag_counts(df[df["sentiment_label"] == "Negative"], "aspect_tags")
    positive_counts = explode_tag_counts(df[df["sentiment_label"] == "Positive"], "aspect_tags")

    return {
        "top_complaint_aspect": negative_counts.index[0] if not negative_counts.empty else "N/A",
        "top_praised_aspect": positive_counts.index[0] if not positive_counts.empty else "N/A",
        "negative_aspects": negative_counts.to_dict(),
        "positive_aspects": positive_counts.to_dict(),
    }



def build_executive_summary(df: pd.DataFrame) -> str:
    metrics = get_primary_metrics(df)
    aspects = get_top_aspects(df)

    sentiment_direction = "mostly positive" if metrics["avg_sentiment"] >= 0.05 else "mixed" if metrics["avg_sentiment"] > -0.05 else "mostly negative"

    return (
        f"RetailPulse AI reviewed {metrics['total_reviews']} customer reviews and found the overall tone to be {sentiment_direction}. "
        f"The average rating is {metrics['avg_rating']} and the average VADER sentiment score is {metrics['avg_sentiment']}. "
        f"The most common complaint theme is {aspects['top_complaint_aspect']}, while the most praised theme is {aspects['top_praised_aspect']}. "
        f"Negative reviews account for {metrics['negative_share']}% of all reviews in the current dataset."
    )
