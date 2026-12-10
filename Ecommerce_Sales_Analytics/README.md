# E-Commerce Sales Analytics

Full-stack data preprocessing, multi-domain analytics, REST API, and interactive Chart.js dashboard for analyzing a 5,000-row, 12-column e-commerce sales dataset.

## Dataset Schema (All 12 Columns Retained)
1. `order_id`
2. `order_date`
3. `customer_id`
4. `product_category`
5. `region`
6. `quantity`
7. `unit_price`
8. `discount`
9. `payment_method`
10. `delivery_days`
11. `customer_rating`
12. `revenue`

All 12 columns and all dataset records are preserved end-to-end. The first 10 rows are used only as a sample preview in the UI and `/api/preview` endpoint.

## Project Structure

```text
Ecommerce_Sales_Analytics/
├── dataset/
│   ├── raw/                     # Place ecommerce_sales_analytics.csv here
│   └── processed/               # Cleaned 12-column CSV written here
├── backend/
│   ├── app.py                   # Flask app serving API + frontend
│   ├── config.py                # Paths, server settings, 12-column schema
│   ├── requirements.txt
│   ├── preprocessing/           # Loading, cleaning, validation, transformation
│   ├── analysis/                # Sales, customer, product, regional, delivery
│   └── api/                     # Flask REST API blueprint
├── frontend/
│   ├── index.html               # Dashboard UI
│   ├── css/style.css
│   ├── js/
│   │   ├── filters.js
│   │   ├── charts.js
│   │   └── dashboard.js
│   └── assets/
├── documentation/               # 01–08 technical & business docs
└── reports/                     # Analysis report, business insights, charts/
```

## Quick Start

1. **Install dependencies** (or use an environment with `backend/requirements.txt` installed):
   ```bash
   pip install -r backend/requirements.txt
   ```
2. **Add your dataset**:
   - Copy your CSV file to `Ecommerce_Sales_Analytics/dataset/raw/ecommerce_sales_analytics.csv`, **or**
   - Upload it directly from the web dashboard after starting the server.
3. **Run the application** from `Ecommerce_Sales_Analytics/`:
   ```bash
   python backend/app.py
   ```
4. **Open the dashboard**:
   Navigate to `http://127.0.0.1:5000` in your browser.

## Key API Endpoints
- `GET /api/status` — Check raw/processed CSV readiness and row counts
- `POST /api/upload` — Upload a CSV file and execute the preprocessing pipeline
- `POST /api/pipeline/run` — Process `dataset/raw/ecommerce_sales_analytics.csv`
- `GET /api/dashboard` — Full analytics payload + 10-row `sample_preview`
- `GET /api/records` — Paginated 12-column dataset browser
- `GET /api/export` — Download filtered cleaned CSV (all 12 columns)
