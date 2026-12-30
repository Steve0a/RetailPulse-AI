import pandas as pd



def parse_review_dates(date_series: pd.Series) -> pd.Series:
    parsed_dates = pd.to_datetime(date_series, errors="coerce")
    return parsed_dates
