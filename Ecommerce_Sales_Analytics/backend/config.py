"""Central configuration for the E-Commerce Sales Analytics backend."""

from __future__ import annotations

import os
from pathlib import Path

# Base paths
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent

DATASET_DIR = PROJECT_ROOT / "dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"

RAW_CSV_PATH = Path(
    os.getenv("ECOMMERCE_RAW_CSV", str(RAW_DATA_DIR / "ecommerce_sales_analytics.csv"))
)
PROCESSED_CSV_PATH = Path(
    os.getenv(
        "ECOMMERCE_PROCESSED_CSV",
        str(PROCESSED_DATA_DIR / "cleaned_ecommerce_sales.csv"),
    )
)

FRONTEND_DIR = PROJECT_ROOT / "frontend"
REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_CHARTS_DIR = REPORTS_DIR / "charts"

# Server settings
HOST = os.getenv("FLASK_HOST", "127.0.0.1")
PORT = int(os.getenv("FLASK_PORT", "5000"))
DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB CSV upload limit

# Dataset schema: all 12 required columns retained end-to-end
REQUIRED_COLUMNS: tuple[str, ...] = (
    "order_id",
    "order_date",
    "customer_id",
    "product_category",
    "region",
    "quantity",
    "unit_price",
    "discount",
    "payment_method",
    "delivery_days",
    "customer_rating",
    "revenue",
)

NUMERIC_COLUMNS: tuple[str, ...] = (
    "quantity",
    "unit_price",
    "discount",
    "delivery_days",
    "customer_rating",
    "revenue",
)

CATEGORICAL_COLUMNS: tuple[str, ...] = (
    "product_category",
    "region",
    "payment_method",
)

SAMPLE_PREVIEW_ROWS = 10

# Actual 10-row sample preview reference metadata (for schema/preview verification)
SAMPLE_PREVIEW_COLUMNS: tuple[str, ...] = (
    "order_id",
    "product_category",
    "region",
    "quantity",
    "revenue",
)
