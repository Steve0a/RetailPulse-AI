import pandas as pd
from src.utils.validators import standardize_reviews_df

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024
MAX_CSV_ROWS = 10000


class CSVUploadError(Exception):
    pass


def load_csv_reviews(uploaded_file) -> pd.DataFrame:
    uploaded_file.seek(0, 2)
    file_size = uploaded_file.tell()
    uploaded_file.seek(0)

    if file_size > MAX_UPLOAD_SIZE_BYTES:
        raise CSVUploadError("FILE_TOO_LARGE")

    df = pd.read_csv(uploaded_file)

    if len(df) > MAX_CSV_ROWS:
        raise CSVUploadError("TOO_MANY_ROWS")

    return standardize_reviews_df(df, default_source="CSV Upload")
