# 05. Function-Level Documentation

## `backend/config.py`
Defines path constants (`RAW_CSV_PATH`, `PROCESSED_CSV_PATH`, `FRONTEND_DIR`, `REPORTS_DIR`), server settings (`HOST`, `PORT`, `DEBUG`), `REQUIRED_COLUMNS` (all 12 columns), `NUMERIC_COLUMNS`, `CATEGORICAL_COLUMNS`, and `SAMPLE_PREVIEW_ROWS = 10`.

## `backend/preprocessing/`
### `data_loading.py`
- `COLUMN_METADATA`: Structured definitions of all 12 columns, expected Pandas dtypes, logical types, and business meanings.
- `load_raw_dataset(filepath=None) -> pd.DataFrame`: Reads raw CSV using UTF-8 / UTF-8-SIG / Latin-1 fallback, normalizes header aliases, and verifies all 12 `REQUIRED_COLUMNS` exist.
- `load_processed_dataset(filepath=None) -> pd.DataFrame`: Reads `cleaned_ecommerce_sales.csv` and parses `order_date`.
- `get_sample_preview(df, n=10) -> list[dict]`: Returns the first `n` rows as JSON-safe dicts without modifying or truncating `df`.
- `inspect_dataset(filepath=None, preview_rows=10) -> dict`: Milestone 1 inspection helper returning shape, observed dtypes, null counts, 10-row sample preview, and `COLUMN_METADATA`.

### `data_cleaning.py`
- `clean_dataset(df) -> tuple[pd.DataFrame, dict]`: Removes exact duplicate rows and duplicate `order_id` entries, parses `order_date`, corrects spelling/casing inconsistencies (`SPELLING_CORRECTIONS`), imputes missing numeric values by category median, enforces domain bounds, preserves all 12 columns, and records `before_dtypes`, `after_dtypes`, and missing value counts before/after.
- `save_cleaned_dataset(df, filepath=None) -> Path`: Saves the cleaned 12-column DataFrame to `dataset/processed/cleaned_ecommerce_sales.csv`.

### `data_validation.py`
- `investigate_outliers(df) -> dict`: Computes min, Q1, median, Q3, max, IQR bounds, IQR outlier counts/percentages, and `|z| > 3` counts across numeric columns.
- `validate_dataset(df) -> dict`: Validates column completeness, row count, null counts, duplicate `order_id` count, numeric range constraints, and outlier statistics.

### `data_transformation.py`
- `add_analytical_features(df) -> pd.DataFrame`: Adds `ENGINEERED_FEATURES` (`order_year`, `order_month`, `order_month_label`, `order_quarter`, `day_of_week`, `is_weekend`, `discount_rate`, `discount_pct`, `gross_amount`, `discount_amount`, `effective_unit_revenue`, `delivery_speed_tier`, `is_on_time_delivery`, `rating_tier`, `order_value_tier`, `revenue_zscore`, `delivery_days_zscore`) while retaining all 12 base columns.
- `run_preprocessing_pipeline(raw_path=None, processed_path=None) -> tuple[pd.DataFrame, dict]`: Orchestrates loading, raw validation, cleaning, cleaned validation, CSV export, outlier investigation, and feature enrichment.

## `backend/analysis/`
- `__init__.py`: Exports `generate_reports(df, reports_dir=None)` to generate `analysis_report.md`, `business_insights.md`, and Pillow PNG charts in `reports/charts/`.
- `sales_analysis.py`: `compute_kpis(df)`, `analyze_sales(df)` (monthly trends, payment methods, day-of-week, discount brackets).
- `customer_analysis.py`: `analyze_customers(df, top_n=10)` (unique/repeat/one-time counts, repeat rate, CLV, top customers, rating distribution).
- `product_analysis.py`: `analyze_products(df)` (category revenue, share %, orders, units, avg price/discount/rating/delivery).
- `regional_analysis.py`: `analyze_regions(df)` (regional performance + `region x product_category` matrix).
- `delivery_analysis.py`: `analyze_delivery(df)` (SLA summary, on-time rate `<= 5d`, delivery-rating correlation, speed tiers, per-day breakdown).

## `backend/api/dashboard_api.py`
- `GET /api/health` — Service liveness check.
- `GET /api/schema` — Milestone 1 schema metadata, column meanings, and observed dtypes.
- `GET /api/preprocessing` — Milestone 3 cleaning audit, outlier investigation, and engineered features.
- `GET /api/status` — Raw/processed CSV readiness, row counts, and 12-column schema info.
- `POST /api/pipeline/run` — Runs preprocessing pipeline on `dataset/raw/ecommerce_sales_analytics.csv`.
- `POST /api/upload` — Accepts CSV upload, saves to `dataset/raw/`, runs pipeline, returns summary and 10-row preview.
- `POST /api/reports/generate` — Generates `reports/analysis_report.md`, `reports/business_insights.md`, and PNG charts.
- `GET /api/filters` — Distinct categories, regions, payment methods, and date bounds.
- `GET /api/dashboard` — Full multi-domain payload (`sales`, `customers`, `products`, `regions`, `delivery`) + 10-row `sample_preview`.
- `GET /api/preview` — 10-row sample preview across all 12 columns.
- `GET /api/records` — Paginated 12-column records browser (`page`, `per_page`).
- `GET /api/export` — Streams filtered 12-column cleaned CSV download.
- `GET /api/sales`, `/api/customers`, `/api/products`, `/api/regions`, `/api/delivery` — Domain-specific endpoints.
