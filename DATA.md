# Data dictionary and methodology

Source: [Austin Reese, Used Cars Dataset](https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data), labeled CC0 on Kaggle. Downloaded dataset version is identified by SHA-256 in outputs/summary.json. The sample covers September–November 2026.

| Field | Meaning |
|---|---|
| manufacturer | Seller-supplied manufacturer, normalized lowercase |
| state | Listing state code, uppercase |
| body_type | Seller-supplied vehicle category; unknown if blank |
| condition | Seller-supplied condition; unknown if blank |
| model_year | Seller-supplied model year |
| age | Listing calendar year minus model year |
| mileage | Odometer reading (miles) |
| price | Asking price in USD, not sale price |
| listing_month | Historical posting month |
| mileage_band | Fixed bands: <25k, 25–<50k, 50–<75k, 75–<100k, 100–<150k, 150k+ |
| age_band | Fixed age bands: 0–3, 4–7, 8–12, 13–20, 21+ years |

**Sequential exclusions:** duplicate listing IDs; price outside $1,500–$100,000; odometer outside 1–300,000 miles; missing/invalid posting date/model year, model year before 1980 or later than posting year, age not in 0–50; missing manufacturer or invalid state-code format. Label missing optional fields as unknown. Use a fixed seed (2027) to select up to 30,000 eligible listings without replacement. This is a random sample of the cleaned convenience dataset, not a probability sample of all American car sales. The exact counts appear in summary.json.

**Comparison rules:** use median (less sensitive to extreme prices) and sample counts; dashboard comparison groups require at least 20 listings. Peer benchmark groups require at least 30 and match manufacturer, body type, age band, mileage band and condition; model/trim, title history and precise location are not controlled. Do not call a listing undervalued without additional evidence.

**Model:** deterministic 80/20 row split; log price, log mileage, age, and one-hot manufacturer/state/body/condition; standardized with training statistics; ridge penalty 10, intercept unpenalized. Report holdout dollar MAE, RMSE, R² vs training-median baseline. Repeated listings of a vehicle may appear in both sets. No forecasting or appraisals.
