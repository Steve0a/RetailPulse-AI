import re
import pandas as pd



def clean_review_text(text: str) -> str:
    if pd.isna(text):
        return ""

    text = str(text)
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^A-Za-z0-9\s'\-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
