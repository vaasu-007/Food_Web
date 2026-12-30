"""Demand features and forecasting, shared by training and serving."""
from datetime import date, timedelta
import numpy as np

MIN_HISTORY = 28


def _features(history: list[float], target: date, level: float) -> list[float]:
    h = np.asarray(history[-MIN_HISTORY:], dtype=float) / level
    return [
        target.weekday(),
        h[-1], h[-7], h[-14],
        h[-7:].mean(), h.std(),
        h[[-7, -14, -21, -28]].mean(),  # same weekday, last 4 weeks
    ]


def level_of(history: list[float]) -> float:
    """28-day average; dividing by it lets one model serve any product or unit."""
    return max(float(np.mean(history[-MIN_HISTORY:])), 1e-6)


def forecast(model, history: list[float], start: date, days: int = 7) -> list[float]:
    """history = one value per day, oldest first, ending the day before start."""
    if len(history) < MIN_HISTORY:
        raise ValueError(f"Need at least {MIN_HISTORY} days of history.")
    h, out = list(history), []
    for i in range(days):
        level = level_of(h)
        x = [_features(h, start + timedelta(days=i), level)]
        value = max(0.0, float(model.predict(x)[0]) * level)
        out.append(value)
        h.append(value)
    return out
