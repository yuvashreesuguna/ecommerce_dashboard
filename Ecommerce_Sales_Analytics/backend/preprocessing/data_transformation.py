"""Data standardization, feature engineering, and full preprocessing pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.config import PROCESSED_CSV_PATH, RAW_CSV_PATH
from .data_cleaning import clean_dataset, save_cleaned_dataset
from .data_loading import load_raw_dataset
from .data_validation import investigate_outliers, validate_dataset

ENGINEERED_FEATURES: tuple[str, ...] = (
    "order_year",
    "order_month",
    "order_month_label",
    "order_quarter",
    "day_of_week",
    "is_weekend",
    "discount_rate",
    "discount_pct",
    "gross_amount",
    "discount_amount",
    "effective_unit_revenue",
    "delivery_speed_tier",
    "is_on_time_delivery",
    "rating_tier",
    "order_value_tier",
    "revenue_zscore",
    "delivery_days_zscore",
)


def add_analytical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize derived scales and engineer analytical features while retaining all 12 columns."""
    enriched = df.copy()
    enriched["order_date"] = pd.to_datetime(enriched["order_date"], errors="coerce")

    # Temporal features
    enriched["order_year"] = enriched["order_date"].dt.year
    enriched["order_month"] = enriched["order_date"].dt.to_period("M").astype(str)
    enriched["order_month_label"] = enriched["order_date"].dt.strftime("%b %Y")
    enriched["order_quarter"] = (
        enriched["order_year"].astype(str) + "-Q" + enriched["order_date"].dt.quarter.astype(str)
    )
    enriched["day_of_week"] = enriched["order_date"].dt.day_name()
    enriched["is_weekend"] = enriched["order_date"].dt.day_of_week >= 5

    # Discount standardization (0-1 rate & 0-100 pct)
    discount_vals = pd.to_numeric(enriched["discount"], errors="coerce").fillna(0.0)
    is_percentage = float(discount_vals.max()) > 1.0 if len(discount_vals) > 0 else False
    discount_fraction = np.where(
        is_percentage,
        np.clip(discount_vals / 100.0, 0.0, 1.0),
        np.clip(discount_vals, 0.0, 1.0),
    )
    enriched["discount_rate"] = np.round(discount_fraction, 4)
    enriched["discount_pct"] = np.round(discount_fraction * 100.0, 2)

    # Financial features
    gross = enriched["quantity"] * enriched["unit_price"]
    enriched["gross_amount"] = np.round(gross, 2)
    enriched["discount_amount"] = np.round(gross * discount_fraction, 2)
    enriched["effective_unit_revenue"] = np.round(
        np.where(enriched["quantity"] > 0, enriched["revenue"] / enriched["quantity"], 0.0),
        2,
    )

    # Operational & satisfaction segments
    enriched["delivery_speed_tier"] = pd.cut(
        enriched["delivery_days"],
        bins=[-1, 2, 5, 10, float("inf")],
        labels=["Express (0-2d)", "Standard (3-5d)", "Slow (6-10d)", "Delayed (10d+)"],
    ).astype(str)
    enriched["is_on_time_delivery"] = enriched["delivery_days"] <= 5

    enriched["rating_tier"] = pd.cut(
        enriched["customer_rating"],
        bins=[0.0, 2.5, 3.8, 5.1],
        labels=["Low (<=2.5)", "Moderate (2.6-3.8)", "High (>3.8)"],
    ).astype(str)

    enriched["order_value_tier"] = pd.cut(
        enriched["revenue"],
        bins=[-0.01, 250.0, 1000.0, float("inf")],
        labels=["Low (<=$250)", "Medium ($250-$1000)", "High (>$1000)"],
    ).astype(str)

    # Standardized z-scores for numeric anomaly comparison
    for src_col, z_col in (
        ("revenue", "revenue_zscore"),
        ("delivery_days", "delivery_days_zscore"),
    ):
        std = float(enriched[src_col].std(ddof=0)) if len(enriched) > 0 else 0.0
        mean = float(enriched[src_col].mean()) if len(enriched) > 0 else 0.0
        enriched[z_col] = np.round((enriched[src_col] - mean) / std, 4) if std > 0 else 0.0

    return enriched


def run_preprocessing_pipeline(
    raw_path: Path | str | None = None,
    processed_path: Path | str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load raw CSV, validate, clean, save cleaned 12-column CSV, and return enriched DataFrame."""
    raw_df = load_raw_dataset(raw_path or RAW_CSV_PATH)
    raw_validation = validate_dataset(raw_df)

    cleaned_df, cleaning_report = clean_dataset(raw_df)
    cleaned_validation = validate_dataset(cleaned_df)
    output_path = save_cleaned_dataset(cleaned_df, processed_path or PROCESSED_CSV_PATH)

    enriched_df = add_analytical_features(cleaned_df)
    summary = {
        "raw_validation": raw_validation,
        "cleaning_report": cleaning_report,
        "cleaned_validation": cleaned_validation,
        "outlier_investigation": investigate_outliers(cleaned_df),
        "engineered_features": list(ENGINEERED_FEATURES),
        "processed_path": str(output_path),
    }
    return enriched_df, summary
