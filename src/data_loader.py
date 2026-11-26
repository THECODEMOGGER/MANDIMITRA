"""Data loading, cleaning, and realistic fallback seed generation for MandiMitra."""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO, Union

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "date",
    "state",
    "district",
    "market",
    "commodity",
    "min_price",
    "max_price",
    "modal_price",
]

# Maps common AGMARKNET 2.0 / data.gov.in column header variations to our canonical schema
COLUMN_ALIASES = {
    "arrival_date": "date",
    "price_date": "date",
    "reported_date": "date",
    "date": "date",
    "state": "state",
    "state_name": "state",
    "district": "district",
    "district_name": "district",
    "market": "market",
    "market_name": "market",
    "mandi": "market",
    "commodity": "commodity",
    "crop": "commodity",
    "min_price": "min_price",
    "min_x0020_price": "min_price",
    "min_price_rs_quintal": "min_price",
    "max_price": "max_price",
    "max_x0020_price": "max_price",
    "max_price_rs_quintal": "max_price",
    "modal_price": "modal_price",
    "modal_x0020_price": "modal_price",
    "modal_price_rs_quintal": "modal_price",
}

DEFAULT_DATA_PATH = Path("data/processed/mandi_prices.csv")


def _normalize_col_name(col: str) -> str:
    cleaned = (
        str(col)
        .strip()
        .lower()
        .replace("(rs./quintal)", "")
        .replace("(rs/quintal)", "")
        .replace(".", "")
        .replace("/", "_")
        .replace("-", "_")
        .replace(" ", "_")
    )
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_")


def clean_mandi_dataframe(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names, parse dates safely, normalize strings, and drop invalid rows."""
    df = raw_df.copy()

    rename_map = {}
    for col in df.columns:
        norm = _normalize_col_name(col)
        if norm in COLUMN_ALIASES:
            rename_map[col] = COLUMN_ALIASES[norm]
    df = df.rename(columns=rename_map)

    if "district" not in df.columns and "market" in df.columns:
        df["district"] = df["market"]

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Uploaded CSV is missing required columns: {', '.join(missing_cols)}. "
            f"Expected columns: {', '.join(REQUIRED_COLUMNS)}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    # Parse ISO YYYY-MM-DD strictly first so pandas 3.x never swaps month/day,
    # then fall back to Indian DD/MM/YYYY or DD-Mon-YYYY formats from AGMARKNET CSVs.
    date_str = df["date"].astype(str).str.strip()
    parsed_dates = pd.to_datetime(date_str, format="%Y-%m-%d", errors="coerce")
    fallback_mask = parsed_dates.isna()
    if fallback_mask.any():
        parsed_dates.loc[fallback_mask] = pd.to_datetime(
            date_str.loc[fallback_mask],
            errors="coerce",
            format="mixed",
            dayfirst=True,
        )
    df["date"] = parsed_dates

    for text_col in ["state", "district", "market", "commodity"]:
        df[text_col] = (
            df[text_col]
            .astype(str)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
            .str.title()
        )

    for price_col in ["min_price", "max_price", "modal_price"]:
        df[price_col] = pd.to_numeric(df[price_col], errors="coerce")

    df = df.dropna(subset=["date", "state", "market", "commodity", "modal_price"])
    df = df[df["modal_price"] > 0].copy()

    df["min_price"] = df["min_price"].fillna((df["modal_price"] * 0.92).round(0))
    df["max_price"] = df["max_price"].fillna((df["modal_price"] * 1.08).round(0))

    df = (
        df.groupby(["date", "state", "district", "market", "commodity"], as_index=False)
        .agg({"min_price": "mean", "max_price": "mean", "modal_price": "mean"})
        .sort_values(["state", "commodity", "market", "date"])
        .reset_index(drop=True)
    )

    for price_col in ["min_price", "max_price", "modal_price"]:
        df[price_col] = df[price_col].round(0).astype(int)

    return df


def generate_seed_dataset(
    output_path: Path = DEFAULT_DATA_PATH,
    num_days: int = 400,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate and persist a realistic 400-day agricultural price dataset (₹/quintal)."""
    rng = np.random.default_rng(seed)
    end_date = pd.Timestamp.today().normalize()
    dates = pd.date_range(end=end_date, periods=num_days, freq="D")

    crop_profiles = {
        "Potato": {
            "base": 1450.0,
            "amp": 360.0,
            "peak_month": 10.5,
            "noise": 24.0,
            "spread": 130.0,
        },
        "Onion": {
            "base": 2350.0,
            "amp": 680.0,
            "peak_month": 11.0,
            "noise": 42.0,
            "spread": 210.0,
        },
        "Maize": {
            "base": 2300.0,
            "amp": 220.0,
            "peak_month": 3.5,
            "noise": 18.0,
            "spread": 110.0,
        },
    }

    state_markets = {
        "Bihar": {
            "Patna": ("Patna", 1.05),
            "Muzaffarpur": ("Muzaffarpur", 1.01),
            "Gaya": ("Gaya", 0.98),
            "Bhagalpur": ("Bhagalpur", 1.03),
            "Purnia": ("Purnia", 0.96),
        },
        "Uttar Pradesh": {
            "Lucknow": ("Lucknow", 1.04),
            "Varanasi": ("Varanasi", 1.02),
            "Agra": ("Agra", 0.95),
            "Kanpur": ("Kanpur", 1.00),
            "Gorakhpur": ("Gorakhpur", 1.03),
        },
    }

    rows = []
    day_of_year = dates.dayofyear.to_numpy()

    for state, markets in state_markets.items():
        state_shift = 1.00 if state == "Bihar" else 0.98
        for commodity, profile in crop_profiles.items():
            peak_doy = profile["peak_month"] * 30.4
            seasonal = profile["amp"] * np.cos(2 * np.pi * (day_of_year - peak_doy) / 365.0)
            slow_drift = np.linspace(-60.0, 85.0, num_days)

            regional_shock = np.zeros(num_days)
            for i in range(1, num_days):
                regional_shock[i] = 0.88 * regional_shock[i - 1] + rng.normal(0, profile["noise"])

            for market, (district, mult) in markets.items():
                local_shock = np.zeros(num_days)
                for i in range(1, num_days):
                    local_shock[i] = 0.78 * local_shock[i - 1] + rng.normal(
                        0, profile["noise"] * 0.55
                    )

                specialty_bonus = 0.0
                if market == "Purnia" and commodity == "Maize":
                    specialty_bonus = 115.0
                elif market == "Patna" and commodity == "Onion":
                    specialty_bonus = 140.0
                elif market == "Bhagalpur" and commodity == "Potato":
                    specialty_bonus = 95.0
                elif market == "Varanasi" and commodity == "Onion":
                    specialty_bonus = 110.0

                modal = (
                    (profile["base"] + seasonal + slow_drift + regional_shock)
                    * mult
                    * state_shift
                    + local_shock
                    + specialty_bonus
                )
                modal = np.clip(modal, 550.0, None)

                spread = profile["spread"] + rng.uniform(-25.0, 25.0, size=num_days)
                min_p = np.clip(modal - spread * 0.55, 450.0, modal - 20.0)
                max_p = modal + spread * 0.60

                modal_r = (np.round(modal / 10.0) * 10).astype(int)
                min_r = (np.round(min_p / 10.0) * 10).astype(int)
                max_r = (np.round(max_p / 10.0) * 10).astype(int)

                for idx in range(num_days):
                    rows.append(
                        {
                            "date": dates[idx].strftime("%Y-%m-%d"),
                            "state": state,
                            "district": district,
                            "market": market,
                            "commodity": commodity,
                            "min_price": int(min_r[idx]),
                            "max_price": int(max_r[idx]),
                            "modal_price": int(modal_r[idx]),
                        }
                    )

    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return clean_mandi_dataframe(df)


def load_mandi_data(
    csv_source: Union[Path, str, BinaryIO, None] = None,
    default_path: Path = DEFAULT_DATA_PATH,
) -> tuple[pd.DataFrame, str]:
    """
    Load mandi price data from an uploaded file or local CSV.
    Automatically generates and saves a realistic 400-day seed dataset if absent.
    """
    if csv_source is not None:
        raw_df = pd.read_csv(csv_source)
        cleaned = clean_mandi_dataframe(raw_df)
        return cleaned, "Uploaded AGMARKNET CSV"

    path = Path(default_path)
    if path.exists() and path.stat().st_size > 0:
        raw_df = pd.read_csv(path)
        cleaned = clean_mandi_dataframe(raw_df)
        return cleaned, f"Local CSV ({path.as_posix()})"

    cleaned = generate_seed_dataset(output_path=path)
    return cleaned, f"Auto-Generated Realistic Seed ({path.as_posix()})"