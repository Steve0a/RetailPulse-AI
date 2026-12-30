# RetailPulse AI · Walmart customer experience

[**Open the interactive dashboard**](https://steve0a.github.io/RetailPulse-AI/) · [Full analysis and CSV upload](https://retailpulse-steve.streamlit.app/) · [Sample reviews](data/demo_walmart_reviews.csv)

**Which comments would you read first?** Two of four reviews tagged checkout gave one or two stars. One mentions long lines and another describes confusing self-checkout. A manager could observe queue times and how quickly shoppers get help before deciding what to change.

This independent portfolio demo uses **10 sample reviews**. It demonstrates the workflow. For my separate analysis of 198 public reviews, see [Walmart customer experience analysis](https://github.com/Steve0a/Walmart-cx-analysis).

## Explore the evidence

- Select a month or department to update the overview. Select a star rating or sentiment to narrow the review list.
- Check the two-star comments. The sporting goods review scored positive despite describing a shopper who could not find help.
- Open the Python app for trends, customer topics, alerts, department comparisons and staff mentions. Use **Analyze your data** for CSV or optional Google Maps retrieval with your own SerpAPI key. Use only non-sensitive data.

## How it works

| Measure | Demo result | Interpretation |
| --- | --- | --- |
| Average rating | 3.4 / 5 | Four ratings are one or two stars |
| Text sentiment | 6 positive, 2 neutral, 2 negative | VADER compound score on cleaned review text |
| Checkout | 4 tagged reviews | A keyword can match an unrelated context. Inspect the wording |

VADER scores at least 0.05 are positive and scores at or below −0.05 are negative. Department and topic tags can overlap. Staff mentions use spaCy and explicit role-name patterns. Verify names manually before interpreting comments. No employee performance conclusions are warranted.

## Run locally

With Python 3.12 in a virtual environment, run the following from the project root.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The first run needs network access for the VADER lexicon. The full app on Community Cloud may need to wake up. The [GitHub Pages overview](docs/index.html) is self-contained and runs independently. It contains a fixed snapshot of the demo. Refresh its scores and tags when the sample or analysis changes. Visitor uploads never update the public snapshot.

Steve Oduro-Amoyaw · Independent project, unaffiliated with Walmart.
