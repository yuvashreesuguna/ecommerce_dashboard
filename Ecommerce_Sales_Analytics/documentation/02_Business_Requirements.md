# 02. Business Requirements, Objectives & Analysis Questions

## 1. Functional Requirements
1. **Dataset Ingestion & Schema Validation**
   - Load CSV files retaining all 12 required columns and all rows (5,000+ records).
   - Detect missing columns, null values, duplicate records (`order_id` and exact row duplicates), invalid data types, and numeric outliers.
2. **Data Cleaning, Standardization & Feature Engineering**
   - Correct spelling inconsistencies and normalize categorical values (`product_category`, `region`, `payment_method`).
   - Standardize date formats (`YYYY-MM-DD`) and discount representation (`discount_pct`).
   - Persist cleaned 12-column output to `dataset/processed/cleaned_ecommerce_sales.csv`.
   - Derive analytical features (`order_month`, `order_quarter`, `day_of_week`, `is_weekend`, `gross_amount`, `discount_amount`, `delivery_speed_tier`, `rating_tier`, `order_value_tier`, and standardized z-scores).
3. **Multi-Domain Analytical Engine**
   - Compute KPIs and breakdowns across Sales, Customers, Products, Regions, and Delivery SLAs.
4. **REST API & Interactive Dashboard**
   - Serve full-dataset aggregations, a 10-row sample preview, a paginated all-records browser, preprocessing audit metrics, and filtered CSV export.

## 2. Non-Functional Requirements
- **Data Integrity**: Zero silent truncation of records; missing numeric values imputed cleanly without dropping valid transactions.
- **Responsiveness**: In-memory caching keyed by processed CSV `mtime` for rapid filter updates.
- **Resilience**: Graceful empty-state UI and API status reporting when `ecommerce_sales_analytics.csv` is not yet loaded.

## 3. Business Objectives
1. **Maximize Top-Line Revenue**: Identify seasonal peaks, high-performing categories, and regional revenue leaders.
2. **Optimize Discounting Strategy**: Balance promotional discounts against Average Order Value (AOV) and gross margin impact.
3. **Improve Fulfillment Speed & Satisfaction**: Quantify the relationship between `delivery_days` and `customer_rating` to reduce delayed shipments.
4. **Increase Customer Retention**: Measure repeat buyer share and prioritize high-CLV customer segments.

## 4. Key Analysis Questions Mapped to Modules

| Analysis Question | Target Module | API Endpoint |
|---|---|---|
| What are total revenue, orders, units sold, and AOV, and how do they trend monthly and by day of week? | `sales_analysis.py` | `GET /api/sales` |
| Which discount brackets generate the highest order volume vs. AOV? | `sales_analysis.py` | `GET /api/sales` |
| Which payment methods drive the largest share of revenue and highest AOV? | `sales_analysis.py` | `GET /api/sales` |
| Which product categories lead in revenue, units sold, pricing, and satisfaction? | `product_analysis.py` | `GET /api/products` |
| How do regions compare in revenue, AOV, delivery speed, and category mix? | `regional_analysis.py` | `GET /api/regions` |
| What percentage of customers make repeat purchases, and who are the top 10 VIP customers? | `customer_analysis.py` | `GET /api/customers` |
| How strongly do longer delivery days degrade customer ratings, and what is the on-time SLA rate (`<= 5 days`)? | `delivery_analysis.py` | `GET /api/delivery` |
