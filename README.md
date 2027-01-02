# RetailPulse AI · Walmart customer experience

[**Open the interactive dashboard**](https://steve0a.github.io/RetailPulse-AI/) · [Full analysis and CSV upload](https://retailpulse-steve.streamlit.app/) · [Sample reviews](data/demo_walmart_reviews.csv)

**520 of 1,000 reviews gave one or two stars.** Among 290 comments tagged Checkout, 166 gave one or two stars. Open a bar to check the comments before choosing a service improvement.

The supplied Google Maps review snapshot covers Walmart Supercenter #4553, Kansas City, MO, from November 2011 to December 2026. It represents the selected reviews only. Ratings describe the whole visit. Automated text labels can misread complaints and sarcasm. One review can match several topics.

## Explore the evidence

- Filter by department and month. Select a chart mark, then a comment to read the full text.
- Compare ratings, feedback, topics, staff references and trends in the full report. Alerts compare two consecutive windows ending at the latest review.
- Average rating is 2.61/5. VADER classified 512 comments as positive, 68 as neutral and 420 as negative, with thresholds of ±0.05.
- Staff detection requires both a dictionary match and context. It misses some names and can misidentify a customer. Verify each reference before drawing conclusions.

## Run locally

With Python 3.12 in a virtual environment, run the following from the project root.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The full report may need to wake up. The GitHub Pages dashboard runs independently. To refresh both, update the public CSV and run `python -m src.presentation` before committing the CSV and docs/reviews.js. Remove private information before publication. Visitor uploads stay separate.

Required CSV fields are review_text, rating and iso_date. Optional store_name, store_number, city and address identify a store. Optional review_url, image_url and video_url enable Google links when supplied.

Independent project, unaffiliated with Walmart.
