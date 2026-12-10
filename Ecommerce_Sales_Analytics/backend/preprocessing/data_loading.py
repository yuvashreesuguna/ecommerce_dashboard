"""Dataset loading utilities for raw and processed e-commerce CSV files."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.config import (  # noqa: E402
    PROCESSED_CSV_PATH,
    RAW_CSV_PATH,
    REQUIRED_COLUMNS,
    SAMPLE_PREVIEW_ROWS,
)

COLUMN_ALIASES: dict[str, str] = {
    "order id": "order_id",
    "order_id": "order_id",
    "order date": "order_date",
    "order_date": "order_date",
    "customer id": "customer_id",
    "customer_id": "customer_id",
    "category": "product_category",
    "product category": "product_category",
    "product_category": "product_category",
    "region": "region",
    "qty": "quantity",
    "quantity": "quantity",
    "unit price": "unit_price",
    "unit_price": "unit_price",
    "discount": "discount",
    "payment method": "payment_method",
    "payment_method": "payment_method",
    "delivery days": "delivery_days",
    "delivery_days": "delivery_days",
    "customer rating": "customer_rating",
    "customer_rating": "customer_rating",
    "rating": "customer_rating",
    "revenue": "revenue",
}


def _normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize header whitespace and map known aliases while keeping all columns."""
    renamed: dict[str, str] = {}
    existing_targets = set()
    for col in df.columns:
        cleaned = str(col).strip()
        lower_key = cleaned.lower().replace("-", " ")
        snake_key = lower_key.replace(" ", "_")
        target = COLUMN_ALIASES.get(lower_key) or COLUMN_ALIASES.get(snake_key) or snake_key
        if target in existing_targets:
            renamed[col] = snake_key
        else:
            renamed[col] = target
            existing_targets.add(target)
    return df.rename(columns=renamed)


def _read_csv_with_fallback(path: Path) -> pd.DataFrame:
    """Read a CSV file trying UTF-8, UTF-8-SIG, and Latin-1 encodings."""
    last_error: Exception | None = None
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    return pd.read_csv(path)


def load_raw_dataset(filepath: Path | str | None = None) -> pd.DataFrame:
    """Load the full raw e-commerce CSV dataset retaining all 12 columns and all rows."""
    path = Path(filepath) if filepath else RAW_CSV_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at '{path}'. "
            "Place 'ecommerce_sales_analytics.csv' in dataset/raw/ or upload it via the UI."
        )

    df = _read_csv_with_fallback(path)
    df = _normalize_column_names(df)
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}. "
            f"Expected all 12 columns: {list(REQUIRED_COLUMNS)}."
        )
    return df


def load_processed_dataset(filepath: Path | str | None = None) -> pd.DataFrame:
    """Load the cleaned processed CSV dataset with parsed dates."""
    path = Path(filepath) if filepath else PROCESSED_CSV_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Processed dataset not found at '{path}'. Run the preprocessing pipeline first."
        )

    df = _read_csv_with_fallback(path)
    if "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    return df


def get_sample_preview(
    df: pd.DataFrame,
    n: int = SAMPLE_PREVIEW_ROWS,
) -> list[dict[str, Any]]:
    """Return the first n rows as a preview without altering or discarding full records."""
    if df.empty:
        return []
    preview_df = df.head(n).copy()
    if "order_date" in preview_df.columns and pd.api.types.is_datetime64_any_dtype(
        preview_df["order_date"]
    ):
        preview_df["order_date"] = preview_df["order_date"].dt.strftime("%Y-%m-%d")
    return preview_df.where(pd.notnull(preview_df), None).to_dict(orient="records")


COLUMN_METADATA: tuple[dict[str, str], ...] = (
    {
        "position": "1",
        "column": "order_id",
        "pandas_dtype": "int64 / object (string)",
        "logical_type": "Identifier",
        "business_meaning": "Unique identifier for each e-commerce order transaction; used for deduplication and order-level counts.",
    },
    {
        "position": "2",
        "column": "order_date",
        "pandas_dtype": "object -> datetime64[ns]",
        "logical_type": "Date",
        "business_meaning": "Calendar date when the order was placed; drives monthly, quarterly, and day-of-week sales trends.",
    },
    {
        "position": "3",
        "column": "customer_id",
        "pandas_dtype": "object (string) / int64",
        "logical_type": "Identifier",
        "business_meaning": "Unique customer account identifier; enables repeat purchase rate, cohort/VIP ranking, and CLV analysis.",
    },
    {
        "position": "4",
        "column": "product_category",
        "pandas_dtype": "object (categorical)",
        "logical_type": "Categorical",
        "business_meaning": "Merchandise category (e.g., Beauty, Clothing, Electronics); measures category revenue mix and demand.",
    },
    {
        "position": "5",
        "column": "region",
        "pandas_dtype": "object (categorical)",
        "logical_type": "Categorical",
        "business_meaning": "Geographic sales region (e.g., North, South, East, West); highlights regional demand and logistics gaps.",
    },
    {
        "position": "6",
        "column": "quantity",
        "pandas_dtype": "int64",
        "logical_type": "Discrete Numeric",
        "business_meaning": "Number of units purchased in the order; measures order volume and basket size.",
    },
    {
        "position": "7",
        "column": "unit_price",
        "pandas_dtype": "float64",
        "logical_type": "Continuous Numeric (Currency)",
        "business_meaning": "Pre-discount price of a single unit; reflects product price positioning across categories.",
    },
    {
        "position": "8",
        "column": "discount",
        "pandas_dtype": "float64",
        "logical_type": "Continuous Numeric (Rate/Percent)",
        "business_meaning": "Promotional discount applied to the order; used to evaluate discount ROI and margin impact.",
    },
    {
        "position": "9",
        "column": "payment_method",
        "pandas_dtype": "object (categorical)",
        "logical_type": "Categorical",
        "business_meaning": "Checkout payment channel (e.g., Card, UPI, COD); reveals customer payment preferences and AOV differences.",
    },
    {
        "position": "10",
        "column": "delivery_days",
        "pandas_dtype": "int64",
        "logical_type": "Discrete Numeric (Duration)",
        "business_meaning": "Fulfillment lead time in days from order placement to delivery; tracks SLA speed and on-time rate.",
    },
    {
        "position": "11",
        "column": "customer_rating",
        "pandas_dtype": "float64",
        "logical_type": "Numeric Score (1.0 - 5.0)",
        "business_meaning": "Post-order customer satisfaction rating; correlated with delivery speed and category quality.",
    },
    {
        "position": "12",
        "column": "revenue",
        "pandas_dtype": "float64",
        "logical_type": "Continuous Numeric (Currency)",
        "business_meaning": "Net realized revenue for the order; primary top-line KPI across sales, product, customer, and regional reports.",
    },
)


def inspect_dataset(filepath: Path | str | None = None, preview_rows: int = SAMPLE_PREVIEW_ROWS) -> dict[str, Any]:
    """Milestone 1 helper: load CSV with Pandas, inspect shape/dtypes, and return first 10 rows."""
    df = load_raw_dataset(filepath)
    observed_dtypes = {col: str(df[col].dtype) for col in df.columns}
    null_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": list(df.columns),
        "observed_dtypes": observed_dtypes,
        "null_counts": null_counts,
        "sample_preview": get_sample_preview(df, preview_rows),
        "column_metadata": list(COLUMN_METADATA),
    }


if __name__ == "__main__":
    import sys

    project_root = Path(__file__).resolve().parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    print("=== Milestone 1: Dataset Understanding ===")
    try:
        raw_df = load_raw_dataset()
        print(f"Loaded dataset shape: {raw_df.shape[0]} rows x {raw_df.shape[1]} columns\n")
        print("--- First 10 Rows (Sample Preview) ---")
        print(raw_df.head(SAMPLE_PREVIEW_ROWS).to_string(index=False))
        print("\n--- Observed Pandas Data Types & Null Counts ---")
        for meta in COLUMN_METADATA:
            col = meta["column"]
            dtype = str(raw_df[col].dtype)
            nulls = int(raw_df[col].isna().sum())
            print(f"{meta['position']:>2}. {col:<18} | dtype={dtype:<10} | nulls={nulls:<4} | {meta['business_meaning']}")
    except FileNotFoundError as exc:
        print(f"[Waiting for CSV] {exc}\n")
        print("--- Expected 12-Column Schema, Data Types & Business Meaning ---")
        for meta in COLUMN_METADATA:
            print(
                f"{meta['position']:>2}. {meta['column']:<18} | {meta['pandas_dtype']:<26} | "
                f"{meta['logical_type']:<28} | {meta['business_meaning']}"
            )

