# 07. Data Flow Documentation

## End-to-End Pipeline Flow

```
[dataset/raw/ecommerce_sales_analytics.csv]  (or POST /api/upload)
                    │
                    ▼
    1. data_loading.load_raw_dataset()
       - Encoding fallback (utf-8 / utf-8-sig / latin-1)
       - Header normalization & 12-column check
                    │
                    ▼
    2. data_validation.validate_dataset()
       - Null, duplicate, and range audit
                    │
                    ▼
    3. data_cleaning.clean_dataset()
       - Deduplicate order_id
       - Parse order_date, standardize categories/regions/payments
       - Impute missing values & enforce domain bounds
       - Retain all 12 columns in exact schema order
                    │
                    ▼
    4. data_cleaning.save_cleaned_dataset()
       ──► [dataset/processed/cleaned_ecommerce_sales.csv]
                    │
                    ▼
    5. data_transformation.add_analytical_features()
       - Derive order_month, quarter, day_of_week,
         discount_pct, delivery_speed_tier, rating_tier
                    │
                    ▼
    6. backend/analysis/* (on full filtered DataFrame)
       ├── sales_analysis.py
       ├── customer_analysis.py
       ├── product_analysis.py
       ├── regional_analysis.py
       └── delivery_analysis.py
                    │
                    ▼
    7. backend/api/dashboard_api.py
       - Returns full aggregated analytics + 10-row sample_preview
       - Supports paginated /api/records & /api/export CSV download
                    │
                    ▼
    8. frontend/ (index.html + dashboard.js + charts.js + filters.js)
       - Renders 8 KPI cards, 7 Chart.js visualizations,
         category & VIP tables, 10-row preview, and record browser
```
