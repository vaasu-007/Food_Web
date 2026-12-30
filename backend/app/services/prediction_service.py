import os
from datetime import date, timedelta
import joblib
from fastapi import HTTPException, status

from app.config import settings
from app.ml.demand import MIN_HISTORY, forecast
from app.schemas.prediction import (
    ExpiryPredictionRequest,
    ExpiryPredictionResponse,
    DemandPredictionRequest,
    DemandPredictionResponse,
    DailyForecastItem,
)

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _load_model_if_exists(path: str):
    if path and os.path.exists(path):
        return joblib.load(path)
    return None


def predict_expiry_risk(payload: ExpiryPredictionRequest) -> ExpiryPredictionResponse:
    """Rule based: what share of this batch will be left unused at expiry?"""
    days_left = (payload.expiry_date - date.today()).days
    sellable_days = days_left + 1 if days_left >= 0 else 0

    if days_left < 0:
        score = 1.0
    elif payload.avg_daily_consumption > 0:
        left_over = payload.quantity - payload.avg_daily_consumption * sellable_days
        score = max(0.0, left_over) / payload.quantity
    else:
        # No consumption rate, so only the date can be judged.
        score = 0.88 if days_left <= 1 else 0.54 if days_left <= 5 else 0.18

    if days_left < 0:
        category, action = "High", "Past expiry date. Do not sell or donate."
    elif score >= 0.5 or days_left <= 1:
        category, action = "High", "Use first, or offer the eligible surplus for donation now."
    elif score >= 0.2 or days_left <= 3:
        category, action = "Medium", "Monitor closely and plan how to use the surplus."
    else:
        category, action = "Low", "Continue standard storage and FIFO rotation."

    return ExpiryPredictionResponse(
        model_status="rule_based",
        is_mock_prediction=False,
        disclaimer="Estimate from dates and consumption rate. Not a food safety certification.",
        expiry_risk_category=category,
        risk_score=round(score, 2),
        estimated_remaining_shelf_life_days=max(0, days_left),
        recommended_action=action,
    )


def predict_7day_demand(payload: DemandPredictionRequest) -> DemandPredictionResponse:
    bundle = _load_model_if_exists(settings.DEMAND_MODEL_PATH)
    history = payload.historical_sales

    if bundle is not None and len(history) >= MIN_HISTORY:
        values = forecast(bundle["model"], history, payload.start_date)
        is_mock = bundle["synthetic"]
        model_status = "demo_model" if is_mock else "ml_model_loaded"
        disclaimer = (
            "Model trained on SYNTHETIC data. Do not use for purchasing."
            if is_mock else "Forecast from past sales. Check before ordering."
        )
    else:
        if not history:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="historical_sales is required: one value per day, oldest first.",
            )
        recent = history[-MIN_HISTORY:]
        values = [sum(recent) / len(recent)] * 7
        is_mock, model_status = False, "moving_average"
        disclaimer = "Simple average of recent daily sales, not a trained model."

    daily = []
    for offset, value in enumerate(values):
        f_date = payload.start_date + timedelta(days=offset)
        daily.append(
            DailyForecastItem(
                forecast_date=f_date,
                day_of_week=DAY_NAMES[f_date.weekday()],
                predicted_demand=round(value, 2),
            )
        )

    total_demand = round(sum(d.predicted_demand for d in daily), 2)
    shortage_qty = round(max(0.0, total_demand - payload.available_inventory), 2)

    return DemandPredictionResponse(
        model_status=model_status,
        is_mock_prediction=is_mock,
        disclaimer=disclaimer,
        product_id=payload.product_id,
        total_7day_forecasted_demand=total_demand,
        available_inventory=payload.available_inventory,
        shortage_warning=shortage_qty > 0,
        shortage_quantity=shortage_qty,
        daily_forecast=daily,
    )
