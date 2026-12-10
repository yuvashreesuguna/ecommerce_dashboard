"""Data cleaning utilities that preserve all 12 columns and clean full datasets."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.config import NUMERIC_COLUMNS, PROCESSED_CSV_PATH, REQUIRED_COLUMNS

UPPERCASE_CATEGORIES = {"upi", "cod", "emi"}

SPELLING_CORRECTIONS: dict[str, str] = {
    # Categories
    "beuty": "Beauty",
    "beautyy": "Beauty",
    "clothng": "Clothing",
    "cloths": "Clothing",
    "clothe": "Clothing",
    "electronic": "Electronics",
    "electornics": "Electronics",
    "electroncs": "Electronics",
    "home & kitchen": "Home",
    "home decor": "Home",
    "sport": "Sports",
    # Regions
    "noth": "North",
    "nort": "North",
    "sout": "South",
    "southh": "South",
    "esat": "East",
    "wset": "West",
    # Payment methods
    "cc": "Credit Card",
    "creditcard": "Credit Card",
    "credit_card": "Credit Card",
    "dc": "Debit Card",
    "debitcard": "Debit Card",
    "debit_card": "Debit Card",
    "u.p.i": "UPI",
    "u.p.i.": "UPI",
    "c.o.d": "COD",
    "c.o.d.": "COD",
    "cash on delivery": "COD",
    "netbanking": "Net Banking",
    "net_banking": "Net Banking",
}


def _clean_text_series(
    series: pd.Series, preserve_acronyms: bool = False
) -> tuple[pd.Series, int]:
    """Trim whitespace, fix common spelling variants, and standardize casing."""
    original = series.astype(str)
    cleaned = original.str.strip()
    cleaned = cleaned.replace({"": np.nan, "nan": np.nan, "None": np.nan, "null": np.nan})

    def _format_val(val: Any) -> Any:
        if pd.isna(val):
            return "Unknown"
        text = " ".join(str(val).split())
        lower = text.lower()
        if lower in SPELLING_CORRECTIONS:
            return SPELLING_CORRECTIONS[lower]
        if preserve_acronyms and lower in UPPERCASE_CATEGORIES:
            return text.upper()
        if text.isupper() and len(text) <= 4 and preserve_acronyms:
            return text
        return text.title()

    standardized = cleaned.map(_format_val)
    changed_count = int((original != standardized.astype(str)).sum())
    return standardized, changed_count


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw e-commerce records while retaining all 12 required columns.

    Handles missing values, exact and order_id duplicates, dtype mismatches,
    spelling/category inconsistencies, and numeric bound standardization.
    """
    working = df.copy()
    initial_rows = int(len(working))
    before_dtypes = {col: str(working[col].dtype) for col in REQUIRED_COLUMNS if col in working.columns}
    missing_before = {col: int(working[col].isna().sum()) for col in REQUIRED_COLUMNS if col in working.columns}

    # Keep all 12 required columns upfront (plus preserve column ordering)
    extra_cols = [c for c in working.columns if c not in REQUIRED_COLUMNS]
    ordered_cols = list(REQUIRED_COLUMNS) + extra_cols
    working = working[ordered_cols]

    # Standardize IDs
    for id_col in ("order_id", "customer_id"):
        working[id_col] = working[id_col].astype(str).str.strip()

    # Remove exact full-row duplicates first, then duplicate order_id entries
    exact_duplicates = int(working.duplicated(keep="first").sum())
    if exact_duplicates > 0:
        working = working.drop_duplicates(keep="first").reset_index(drop=True)

    duplicate_orders = int(working.duplicated(subset=["order_id"], keep="first").sum())
    if duplicate_orders > 0:
        working = working.drop_duplicates(subset=["order_id"], keep="first").reset_index(
            drop=True
        )

    # Parse dates
    working["order_date"] = pd.to_datetime(working["order_date"], errors="coerce")
    invalid_dates = int(working["order_date"].isna().sum())
    if invalid_dates > 0:
        fallback_date = working["order_date"].median()
        if pd.isna(fallback_date):
            fallback_date = pd.Timestamp("2024-01-01")
        working["order_date"] = working["order_date"].fillna(fallback_date)

    # Clean & standardize categorical columns (spelling + casing)
    standardized_counts: dict[str, int] = {}
    working["product_category"], standardized_counts["product_category"] = _clean_text_series(
        working["product_category"]
    )
    working["region"], standardized_counts["region"] = _clean_text_series(working["region"])
    working["payment_method"], standardized_counts["payment_method"] = _clean_text_series(
        working["payment_method"], preserve_acronyms=True
    )

    # Coerce numeric columns & impute missing values
    imputed_counts: dict[str, int] = {}
    for col in NUMERIC_COLUMNS:
        working[col] = pd.to_numeric(working[col], errors="coerce")
        missing_count = int(working[col].isna().sum())
        imputed_counts[col] = missing_count
        if missing_count > 0 and col != "revenue":
            cat_medians = working.groupby("product_category")[col].transform("median")
            overall_median = working[col].median()
            if pd.isna(overall_median):
                overall_median = 0.0
            working[col] = working[col].fillna(cat_medians).fillna(overall_median)

    # Enforce valid domain bounds
    working["quantity"] = working["quantity"].clip(lower=1).round().astype(int)
    working["unit_price"] = working["unit_price"].clip(lower=0.0).round(2)
    working["discount"] = working["discount"].clip(lower=0.0)
    working["delivery_days"] = working["delivery_days"].clip(lower=0).round().astype(int)
    working["customer_rating"] = working["customer_rating"].clip(lower=1.0, upper=5.0).round(2)

    # Compute revenue only where missing/NaN, preserving original observed revenue values
    if working["revenue"].isna().any():
        discount_frac = np.where(
            working["discount"] > 1.0,
            np.clip(working["discount"] / 100.0, 0.0, 1.0),
            np.clip(working["discount"], 0.0, 1.0),
        )
        computed_rev = working["quantity"] * working["unit_price"] * (1.0 - discount_frac)
        working["revenue"] = working["revenue"].fillna(computed_rev)

    working["revenue"] = working["revenue"].clip(lower=0.0).round(2)

    # Retain strictly the 12 core columns in cleaned output
    cleaned = working[list(REQUIRED_COLUMNS)].copy()
    after_dtypes = {col: str(cleaned[col].dtype) for col in REQUIRED_COLUMNS}
    missing_after = {col: int(cleaned[col].isna().sum()) for col in REQUIRED_COLUMNS}

    report: dict[str, Any] = {
        "initial_rows": initial_rows,
        "cleaned_rows": int(len(cleaned)),
        "columns_retained": len(cleaned.columns),
        "column_names": list(cleaned.columns),
        "exact_duplicates_removed": exact_duplicates,
        "duplicate_orders_removed": duplicate_orders,
        "invalid_dates_repaired": invalid_dates,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "imputed_numeric_counts": imputed_counts,
        "categories_standardized": standardized_counts,
        "before_dtypes": before_dtypes,
        "after_dtypes": after_dtypes,
    }
    return cleaned, report


def save_cleaned_dataset(
    df: pd.DataFrame,
    filepath: Path | str | None = None,
) -> Path:
    """Persist the cleaned 12-column dataset to CSV."""
    output_path = Path(filepath) if filepath else PROCESSED_CSV_PATH
    output_path.parent.mkdir(parents=True, exist_ok=True)
    export_df = df[list(REQUIRED_COLUMNS)].copy()
    if pd.api.types.is_datetime64_any_dtype(export_df["order_date"]):
        export_df["order_date"] = export_df["order_date"].dt.strftime("%Y-%m-%d")
    export_df.to_csv(output_path, index=False)
    return output_path
