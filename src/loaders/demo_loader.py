import pandas as pd
from src.utils.validators import standardize_reviews_df


def load_demo_reviews(path: str = "data/demo_walmart_reviews.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    return standardize_reviews_df(df, default_source="Demo Walmart Data")
