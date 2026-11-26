"""Core decoupled analytics and forecasting backend for MandiMitra."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error


def get_prices(
    df: pd.DataFrame,
    crop: str,
    state: str,
    market: str,
    days: int | None = 90,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Filter historical mandi prices and compute summary metrics.

    Returns:
        (filtered_df, stats_dict) where stats_dict contains:
        latest_price, avg_price, min_price, max_price, record_count, latest_date
    """
    subset = df[
        (df["commodity"] == crop)
        & (df["state"] == state)
        & (df["market"] == market)
    ].sort_values("date")

    if subset.empty:
        return subset, {
            "latest_price": None,
            "avg_price": None,
            "min_price": None,
            "max_price": None,
            "record_count": 0,
            "latest_date": None,
        }

    latest_date = subset["date"].max()
    if days is not None:
        cutoff = latest_date - pd.Timedelta(days=int(days) - 1)
        filtered = subset[subset["date"] >= cutoff].copy()
    else:
        filtered = subset.copy()

    filtered = filtered.sort_values("date").reset_index(drop=True)

    latest_row = filtered.iloc[-1]
    stats = {
        "latest_price": float(latest_row["modal_price"]),
        "avg_price": float(filtered["modal_price"].mean()),
        "min_price": float(filtered["modal_price"].min()),
        "max_price": float(filtered["modal_price"].max()),
        "record_count": int(len(filtered)),
        "latest_date": pd.Timestamp(latest_row["date"]),
    }
    return filtered, stats


def compare_markets(
    df: pd.DataFrame,
    crop: str,
    state: str,
) -> pd.DataFrame:
    """
    Rank all markets in a state for a given crop by their latest available modal_price,
    flagging the highest-paying market.
    """
    subset = df[(df["commodity"] == crop) & (df["state"] == state)].copy()
    if subset.empty:
        return pd.DataFrame(
            columns=["market", "district", "date", "modal_price", "min_price", "max_price", "is_highest"]
        )

    latest_per_market = (
        subset.sort_values("date")
        .groupby("market", as_index=False)
        .tail(1)
        .sort_values(["modal_price", "market"], ascending=[False, True])
        .reset_index(drop=True)
    )

    max_price = latest_per_market["modal_price"].max()
    latest_per_market["is_highest"] = latest_per_market["modal_price"] == max_price
    return latest_per_market[
        ["market", "district", "date", "modal_price", "min_price", "max_price", "is_highest"]
    ]


def get_forecast(
    df: pd.DataFrame,
    crop: str,
    state: str,
    market: str,
    horizon: int = 7,
) -> dict[str, Any]:
    """
    Build lag & rolling features, validate via a strict chronological 80/20 split
    against a Naive Baseline (lag_7: next week price = today's price), and produce
    a 7-day iterative forecast with ± MAE uncertainty bounds.
    """
    subset = df[
        (df["commodity"] == crop)
        & (df["state"] == state)
        & (df["market"] == market)
    ].sort_values("date")

    if len(subset) < 20:
        return {
            "success": False,
            "error": "Need at least 20 historical daily records for reliable forecasting.",
            "history_df": subset[["date", "modal_price"]].copy(),
            "forecast_df": pd.DataFrame(
                columns=["date", "predicted_price", "lower_bound", "upper_bound"]
            ),
            "metrics": {},
        }

    # Align to a continuous daily calendar so lag_1 and lag_7 represent true 1-day and 7-day lags
    daily = (
        subset.set_index("date")[["modal_price"]]
        .asfreq("D")
        .ffill()
        .dropna()
        .reset_index()
    )

    # Feature engineering (strictly backward-looking — zero target leakage)
    daily["lag_1"] = daily["modal_price"].shift(1)
    daily["lag_7"] = daily["modal_price"].shift(7)
    daily["rolling_mean_7"] = daily["modal_price"].shift(1).rolling(window=7).mean()
    daily["month"] = daily["date"].dt.month

    model_df = daily.dropna(subset=["lag_1", "lag_7", "rolling_mean_7"]).reset_index(drop=True)
    feature_cols = ["lag_1", "lag_7", "rolling_mean_7", "month"]

    if len(model_df) < 15:
        return {
            "success": False,
            "error": "Insufficient continuous observations after lag feature creation.",
            "history_df": daily[["date", "modal_price"]].tail(30).copy(),
            "forecast_df": pd.DataFrame(
                columns=["date", "predicted_price", "lower_bound", "upper_bound"]
            ),
            "metrics": {},
        }

    # Strict chronological train/test split: first 80% dates train, last 20% dates test
    split_idx = max(int(len(model_df) * 0.8), 10)
    if split_idx >= len(model_df) - 1:
        split_idx = len(model_df) - 2

    train_df = model_df.iloc[:split_idx]
    test_df = model_df.iloc[split_idx:]

    X_train, y_train = train_df[feature_cols], train_df["modal_price"]
    X_test, y_test = test_df[feature_cols], test_df["modal_price"]

    # Train Linear Regression model
    lr_model = LinearRegression()
    lr_model.fit(X_train, y_train)
    y_pred_test = lr_model.predict(X_test)

    # Evaluate Linear Regression vs Naive Baseline (y_pred = lag_7 -> "next week price = today's price")
    model_mae = float(mean_absolute_error(y_test, y_pred_test))
    naive_lag7_mae = float(mean_absolute_error(y_test, test_df["lag_7"]))
    naive_lag1_mae = float(mean_absolute_error(y_test, test_df["lag_1"]))

    # Refit on full available history for the forward-looking 7-day forecast
    lr_full = LinearRegression()
    lr_full.fit(model_df[feature_cols], model_df["modal_price"])

    # Iterative multi-step forecast
    price_buffer = daily["modal_price"].tolist()
    last_date = pd.Timestamp(daily["date"].iloc[-1])

    # Guardrail: ensure uncertainty band is at least ₹15/qtl if synthetic/flat test MAE is tiny
    band_mae = max(model_mae, 15.0)

    forecast_rows = []
    for step in range(1, horizon + 1):
        next_date = last_date + pd.Timedelta(days=step)
        lag_1_val = price_buffer[-1]
        lag_7_val = price_buffer[-7]
        rolling_7_val = float(np.mean(price_buffer[-7:]))
        month_val = next_date.month

        X_next = pd.DataFrame(
            [[lag_1_val, lag_7_val, rolling_7_val, month_val]],
            columns=feature_cols,
        )
        pred = float(lr_full.predict(X_next)[0])
        pred = max(pred, 100.0)

        # Slightly widen uncertainty over longer horizon while anchoring to test MAE
        step_band = band_mae * (1.0 + 0.06 * (step - 1))
        lower = max(pred - step_band, 50.0)
        upper = pred + step_band

        forecast_rows.append(
            {
                "date": next_date,
                "predicted_price": round(pred, 1),
                "lower_bound": round(lower, 1),
                "upper_bound": round(upper, 1),
            }
        )
        price_buffer.append(pred)

    forecast_df = pd.DataFrame(forecast_rows)
    history_30 = daily[["date", "modal_price"]].tail(30).reset_index(drop=True)

    current_price = float(daily["modal_price"].iloc[-1])
    end_forecast_price = float(forecast_df["predicted_price"].iloc[-1])
    pct_change = ((end_forecast_price - current_price) / current_price) * 100.0

    if pct_change >= 1.5:
        direction = "up"
    elif pct_change <= -1.5:
        direction = "down"
    else:
        direction = "stable"

    metrics = {
        "model_name": "Linear Regression (lag_1, lag_7, rolling_mean_7, month)",
        "model_mae": round(model_mae, 2),
        "baseline_mae": round(naive_lag7_mae, 2),
        "baseline_lag1_mae": round(naive_lag1_mae, 2),
        "outperformed_baseline": bool(model_mae < naive_lag7_mae),
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "split_date": pd.Timestamp(test_df["date"].iloc[0]).strftime("%d %b %Y"),
        "direction": direction,
        "pct_change": round(pct_change, 2),
        "forecast_min": round(float(forecast_df["lower_bound"].min()), 0),
        "forecast_max": round(float(forecast_df["upper_bound"].max()), 0),
        "forecast_end": round(end_forecast_price, 0),
    }

    return {
        "success": True,
        "error": None,
        "history_df": history_30,
        "forecast_df": forecast_df,
        "metrics": metrics,
    }