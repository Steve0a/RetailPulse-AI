"""One display format for the live report and the public snapshot."""
import json
from pathlib import Path
import pandas as pd

DOCS = Path(__file__).resolve().parents[1] / "docs"


def payload(df, bundled=False):
    def unique(column):
        if column in df:
            values = df[column].dropna().astype(str).unique()
            if len(values) == 1:
                return values[0]
        return ""

    meta = dict(name=unique("store_name"), number=unique("store_number"),
                address=unique("address"), city=unique("city"),
                source="Google Maps reviews" if bundled else "Uploaded reviews")
    if not meta["name"]:
        meta["name"] = "Walmart" if bundled else "Customer reviews"
    rows = []
    for idx, r in df.sort_values("parsed_date", ascending=False).fillna(
            {c:"" for c in ["review_url","image_url","video_url"] if c in df}).iterrows():
        item = dict(id=int(idx), q=str(r.review_text), d=r.parsed_date.strftime("%Y-%m-%d")
                    if pd.notna(r.parsed_date) else "", r=float(r.rating)
                    if pd.notna(r.rating) and 1 <= r.rating <= 5 else None,
                    tags=r.department_tags, topics=r.aspect_tags, staff=r.staff_mentions,
                    t=r.sentiment_label.title())
        for key, col in [("link","review_url"),("image","image_url"),("video","video_url"),("period","period")]:
            if r.get(col):
                item[key] = str(r[col])
        rows.append(item)
    return dict(rows=rows, meta=meta)


def script_json(obj):
    return json.dumps(obj, allow_nan=False, separators=(",",":")).replace("<",r"\u003c")


if __name__ == "__main__":
    from src.analysis import process_reviews
    from src.loaders.demo_loader import load_demo_reviews
    data = payload(process_reviews(load_demo_reviews()), True)
    (DOCS / "reviews.js").write_text("window.reviews="+script_json(data)+";\n", encoding="utf-8")
