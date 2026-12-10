# 06. Data Connectivity

## Storage & Ingestion Architecture
The application uses a local file-backed CSV pipeline with zero external database setup required:

1. **Raw Source**: `Ecommerce_Sales_Analytics/dataset/raw/ecommerce_sales_analytics.csv`
2. **Processed Store**: `Ecommerce_Sales_Analytics/dataset/processed/cleaned_ecommerce_sales.csv`
3. **In-Memory Cache**: `_DATASET_CACHE` in `backend/api/dashboard_api.py` caches the enriched Pandas DataFrame keyed by the processed CSV's filesystem `mtime`.

## Automatic Synchronization
- Whenever an API request hits `_load_active_dataset()`, the backend checks:
  - If `raw` CSV exists and `processed` CSV is missing or older than `raw`, it automatically executes `run_preprocessing_pipeline()`.
  - If `processed` CSV has a newer `mtime` than the cached DataFrame, it reloads and re-enriches the DataFrame.
  - If neither CSV exists yet, the API returns `dataset_ready: false` with actionable setup instructions rather than failing with a 500 error.

## Frontend-to-Backend Connectivity
- Flask serves `frontend/index.html` at `/` and static CSS/JS files directly on the same origin (`http://127.0.0.1:5000`), avoiding cross-origin friction.
- `Flask-CORS` is enabled on the app so external frontend dev servers can also query `/api/*` endpoints.
- Interactive controls in `frontend/js/filters.js` serialize filter state into URL query parameters (`category`, `region`, `payment_method`, `start_date`, `end_date`) consumed uniformly by `/api/dashboard`, `/api/records`, and `/api/export`.
