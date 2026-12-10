"""Schema, data-quality validation, and IQR/Z-score outlier investigation."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.config import NUMERIC_COLUMNS, REQUIRED_COLUMNS


def investigate_outliers(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Inspect numeric columns for statistical outliers via IQR and |z| > 3 rules."""
    if df.empty:
        return {}

    findings: dict[str, dict[str, Any]] = {}
    row_count = len(df)
    for col in NUMERIC_COLUMNS:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue

        q1 = float(series.quantile(0.25))
        median = float(series.median())
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        iqr_outliers = int(((series < lower_bound) | (series > upper_bound)).sum())

        mean = float(series.mean())
        std = float(series.std(ddof=0))
        if std > 0:
            z_scores = np.abs((series - mean) / std)
            z_outliers = int((z_scores > 3.0).sum())
        else:
            z_outliers = 0

        findings[col] = {
            "min": round(float(series.min()), 2),
            "q1": round(q1, 2),
            "median": round(median, 2),
            "q3": round(q3, 2),
            "max": round(float(series.max()), 2),
            "mean": round(mean, 2),
            "iqr": round(iqr, 2),
            "iqr_lower_bound": round(lower_bound, 2),
            "iqr_upper_bound": round(upper_bound, 2),
            "iqr_outlier_count": iqr_outliers,
            "iqr_outlier_pct": round(iqr_outliers / row_count * 100.0, 2),
            "zscore_outlier_count": z_outliers,
        }
    return findings


def validate_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Validate column completeness, nulls, duplicates, domain bounds, and outliers."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        return {
            "is_valid": False,
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
            "missing_columns": missing_columns,
            "errors": [f"Missing required columns: {missing_columns}"],
            "warnings": [],
            "outlier_investigation": {},
        }

    errors: list[str] = []
    warnings: list[str] = []

    row_count = int(len(df))
    if row_count == 0:
        errors.append("Dataset contains 0 rows.")

    null_counts = {col: int(df[col].isna().sum()) for col in REQUIRED_COLUMNS}
    total_nulls = sum(null_counts.values())
    if total_nulls > 0:
        warnings.append(f"Dataset contains {total_nulls} null values across columns.")

    duplicate_orders = int(df["order_id"].duplicated().sum()) if row_count > 0 else 0
    if duplicate_orders > 0:
        warnings.append(f"Found {duplicate_orders} duplicate order_id entries.")

    range_checks: dict[str, int] = {}
    if row_count > 0:
        for col in NUMERIC_COLUMNS:
            series = pd.to_numeric(df[col], errors="coerce")
            if col == "quantity":
                invalid = int((series < 1).sum())
            elif col == "customer_rating":
                invalid = int(((series < 1.0) | (series > 5.0)).sum())
            else:
                invalid = int((series < 0).sum())
            range_checks[col] = invalid
            if invalid > 0:
                warnings.append(f"Column '{col}' has {invalid} out-of-range values.")

    return {
        "is_valid": len(errors) == 0,
        "row_count": row_count,
        "column_count": int(len(REQUIRED_COLUMNS)),
        "retained_columns": list(REQUIRED_COLUMNS),
        "null_counts": null_counts,
        "duplicate_orders": duplicate_orders,
        "out_of_range_counts": range_checks,
        "outlier_investigation": investigate_outliers(df),
        "errors": errors,
        "warnings": warnings,
    }
