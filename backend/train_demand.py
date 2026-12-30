"""Train the demand model.

  python train_demand.py --db                  # sales table in DATABASE_URL
  python train_demand.py --csv sales.csv       # product_id,sale_date,quantity_sold
  python train_demand.py --demo                # SYNTHETIC data, pipeline check only

Days with no row between a product's first and last sale count as zero sales.
The model is saved only if it beats the best simple baseline by 5% or more.
"""
import argparse
import sys
from datetime import timedelta

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from app.config import settings
from app.ml.demand import MIN_HISTORY, _features, forecast, level_of

HOLDOUT = 28


def synthetic() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    days = pd.date_range("2025-01-01", periods=365)
    rows = []
    for pid in range(1, 21):
        base = rng.uniform(5, 80)
        week = 1 + rng.uniform(0.1, 0.5) * (days.weekday >= 4)
        sales = rng.poisson(base * week)
        rows += [(pid, d, q) for d, q in zip(days, sales)]
    return pd.DataFrame(rows, columns=["product_id", "sale_date", "quantity_sold"])


def load(args) -> pd.DataFrame:
    if args.demo:
        return synthetic()
    if args.csv:
        return pd.read_csv(args.csv)
    from app.database import engine
    return pd.read_sql("SELECT product_id, sale_date, quantity_sold FROM sales", engine)


def daily_series(df: pd.DataFrame):
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    for _, g in df.groupby("product_id"):
        s = g.groupby("sale_date")["quantity_sold"].sum().asfreq("D", fill_value=0)
        if len(s) >= MIN_HISTORY * 2 + HOLDOUT:
            yield s


def fit(series, cut: int):
    X, y = [], []
    for s in series:
        v = s.values.astype(float)
        for i in range(MIN_HISTORY, len(v) - cut):
            level = level_of(list(v[:i]))
            X.append(_features(list(v[:i]), s.index[i].date(), level))
            y.append(v[i] / level)
    model = HistGradientBoostingRegressor(
        loss="absolute_error", learning_rate=0.03, max_iter=300,
        max_leaf_nodes=15, min_samples_leaf=30, random_state=42,
    )
    return model.fit(X, y)


def evaluate(model, series) -> dict:
    """WAPE over four non-overlapping 7-day forecasts in the unseen last 28 days."""
    err = {"model": 0.0, "avg_28d": 0.0, "same_weekday": 0.0}
    total = 0.0
    for s in series:
        v = [float(q) for q in s.values]
        for start in range(len(v) - HOLDOUT, len(v), 7):
            hist, actual = v[:start], np.array(v[start:start + 7])
            preds = {
                "model": forecast(model, hist, s.index[start].date()),
                "avg_28d": [np.mean(hist[-28:])] * 7,
                "same_weekday": [np.mean(hist[-28:][d::7]) for d in range(7)],
            }
            for name, p in preds.items():
                err[name] += np.abs(actual - np.array(p)).sum()
            total += actual.sum()
    return {k: e / max(total, 1e-6) for k, e in err.items()}


def main():
    p = argparse.ArgumentParser()
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--db", action="store_true")
    src.add_argument("--csv")
    src.add_argument("--demo", action="store_true")
    p.add_argument("--min-gain", type=float, default=0.05)
    args = p.parse_args()

    series = list(daily_series(load(args)))
    if not series:
        sys.exit(f"Not enough data: need a product with {MIN_HISTORY * 2 + HOLDOUT}+ days of sales.")

    scores = evaluate(fit(series, HOLDOUT), series)
    for name, score in scores.items():
        print(f"{name:13s} WAPE {score:.2%}")
    best_baseline = min(scores["avg_28d"], scores["same_weekday"])
    if scores["model"] > best_baseline * (1 - args.min_gain):
        sys.exit("NOT SAVED: model does not beat the simple baseline by the required margin.")

    joblib.dump(
        {"model": fit(series, 0), "synthetic": args.demo, "scores": scores},
        settings.DEMAND_MODEL_PATH,
    )
    print("Saved", settings.DEMAND_MODEL_PATH, "(SYNTHETIC DATA)" if args.demo else "")


if __name__ == "__main__":
    main()
