# FoodWeb models

- Expiry risk: rule, not ML. score = unused share of the batch at expiry, at the given daily consumption.
  It looks at one batch only and ignores older batches of the same product.
- Demand: gradient boosting on recent sales, saved only if it beats a simple average by 5% or more.
  Needs 112+ days of daily sales for at least one product to train, 28 days of history to predict.
  `historical_sales` = one value per day (0 for no sales), oldest first, ending the day before `start_date`.

Run: `pip install -r requirements.txt`, record sales via POST /api/sales, then `python train_demand.py --db`.
`--demo` uses synthetic data and responses are flagged as such.

Shipped model: trained on YAZ restaurant data (Stuttgart, 2013-2015; from the `ddop2` package, file yaz_sales.csv),
with `--min-gain 0.02`. WAPE on the last 28 days: model 29.8%, 28-day average 30.7%, same weekday 32.5%.
It is not trained on your sales. Retrain with your own data before relying on it.
