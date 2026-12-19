# MotorScope — Used Vehicle Market Intelligence

Independent business analytics case study using historical U.S. vehicle listings. The project answers a retailer's exploratory question: **How do asking prices vary with mileage, age, vehicle category and geography, and which comparisons warrant further research?**

![Dashboard preview](outputs/dashboard-overview.png)

## Results at a glance

| Metric | Result |
|---|---:|
| Original dataset rows | 295,451 |
| Eligible listings after cleaning | 255,834 |
| Reproducible random sample | 30,000 |
| Listing months | September–November 2026 |
| Median asking price | $12,995 |
| Median mileage | 110,370 miles |
| Median age | 11 years |
| Price–mileage Pearson correlation | −0.54 |

The data shows **asking prices, not completed sales or inventory turnover**. It is a historical convenience sample of Craigslist listings and is not CarMax data.

## Explore the project

- [Interactive dashboard](docs/index.html) — filter by manufacturer, state, body type, condition and maximum mileage; export selected listings.
- [Executive brief](outputs/executive-brief.pdf) — key findings, actions and limitations.
- [Excel analysis](outputs/analysis.xlsx) — formula-linked summary and manufacturer segment data.
- [SQL queries](sql/analysis.sql) — median pricing, volume and peer benchmarks using SQLite window functions.
- [Cleaned sample](data/listings_clean.csv) — 30,000 anonymized analytical records, suitable for Excel or Power BI.
- [Model evaluation](outputs/model_evaluation.json) — exploratory log-price ridge model versus a simple baseline.
- [Data dictionary](DATA.md) — variable definitions, source, quality rules and limitations.
- [Publishing guide](PUBLISH.md) — GitHub Pages and LinkedIn setup.

## Findings and business implications

1. Mileage relates negatively to asking price (Pearson r = −0.54). The median was $34,900 for listings under 25,000 miles versus $6,800 for 150,000 miles or more. The two groups also differ in age, make and category, so this is not a causal depreciation estimate.
2. SUV listings had a median price of $11,999 (9,616 observations); pickups had a median of $19,989 (4,592). Retail pricing teams should benchmark comparable classes rather than apply one overall benchmark.
3. California accounted for 5,863 sample listings, whereas Washington accounted for 2,515. This reflects the dataset's coverage, not market demand. Use fresh transaction and inventory data to validate regional opportunities.
4. Condition was missing for 14,000 listings (46.7%); explicitly retain the unknown segment and avoid overinterpreting condition comparisons.

## Reproduce the analysis

Python 3.10+ is needed for rebuilding; the dashboard itself needs only a browser. The delivered sample and dashboard work immediately.

1. Download the original **Used Cars Dataset** from [Austin Reese on Kaggle](https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data). Save the ZIP or extracted `vehicles.csv` outside the repository (the raw file is large and may contain identifying information).
2. Create a virtual environment and install the dependencies:

   ```powershell
   py -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   .venv\Scripts\python.exe src/analyze.py --input "C:\path\to\vehicles.zip"
   .venv\Scripts\python.exe src/model.py
   .venv\Scripts\python.exe -m unittest discover -s tests -v
   ```

   For macOS/Linux, replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

3. Open `docs/index.html` in a browser. The generated `data.js` contains only selected non-identifying fields. The pipeline also regenerates CSV summaries, the SQLite database and summary JSON; the executive brief and Excel file are reviewed snapshots and should be refreshed if the source version changes.

The source SHA-256, sampling seed, listing range, counts and descriptive metrics are recorded in `outputs/summary.json`. The data source may be updated by its publisher, so future builds may differ.

## SQL and Excel

Open `outputs/market.sqlite` in a SQLite client and run individual queries from `sql/analysis.sql`. Open `outputs/analysis.xlsx` for a compact snapshot of the 30,000-row sample. For complete row-level Excel analysis, import `data/listings_clean.csv` via Data > From Text/CSV; create PivotTables as desired. To recreate a native Power BI report, import the same CSV and use the metrics and filters in the browser dashboard as a specification.

## Responsible use

- Data source: Austin Reese, Used Cars Dataset, published with CC0 license as stated on Kaggle. No seller URLs, VINs, descriptions, precise locations or individual contact information are included.
- A distinct listing ID is not necessarily a distinct vehicle; multiple advertisements of the same vehicle can survive deduplication.
- Price/mileage limits are analytical scope choices rather than fraud labels. Sales, profit margins, inventory turn, true demand and causal effects are not measured.
- The random split model is exploratory; it should not be used for actual appraisals or business decisions without validation.
- Independent educational project, not affiliated with CarMax or Craigslist. AI-assisted code and analysis should be reviewed, understood, and independently validated before claiming personal proficiency.
