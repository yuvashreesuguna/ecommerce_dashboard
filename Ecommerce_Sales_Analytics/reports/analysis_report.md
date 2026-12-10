# E-Commerce Sales Analysis Report

> **Dataset Status**: Awaiting `dataset/raw/ecommerce_sales_analytics.csv` (5,000 rows × 12 columns).  
> Once you place `ecommerce_sales_analytics.csv` in `dataset/raw/` (or upload it via the UI) and click **Generate Reports** (or call `POST /api/reports/generate`), this file and `reports/charts/*.png` automatically update with full 5,000-row metrics and visualizations.

## 1. Schema & Pipeline Scope
- **Total Expected Records**: 5,000 rows
- **Retained Columns (12)**: `order_id`, `order_date`, `customer_id`, `product_category`, `region`, `quantity`, `unit_price`, `discount`, `payment_method`, `delivery_days`, `customer_rating`, `revenue`
- **Sample Preview Policy**: Only the first 10 rows are used for preview display; 100% of records are retained and aggregated across all analytical tables and charts.

## 2. Sample Preview (First 10 Rows from Specification)

| Order ID | Product Category | Region | Quantity | Revenue |
|---:|---|---|---:|---:|
| 10001 | Beauty | South | 7 | 1,883.20 |
| 10002 | Clothing | South | 7 | 304.10 |
| 10003 | Beauty | East | 3 | 644.35 |
| 10004 | Electronics | West | 5 | 2,569.90 |
| 10005 | Clothing | West | 5 | 468.56 |
| 10006 | Electronics | West | 2 | 423.10 |
| 10007 | Clothing | South | 6 | 2,608.45 |
| 10008 | Beauty | North | 6 | 1,387.01 |
| 10009 | Clothing | South | 6 | 983.97 |
| 10010 | Clothing | West | 4 | 1,025.39 |

## 3. Visualizations Generated Upon Dataset Ingestion
- **Interactive Dashboard (`frontend/index.html` + Chart.js 4)**:
  1. Monthly Revenue & Order Trend (`monthlyTrendChart`)
  2. Revenue by Product Category (`categoryRevenueChart`)
  3. Regional Revenue & Avg Order Value (`regionalRevenueChart`)
  4. Payment Method Share (`paymentMethodChart`)
  5. Delivery Speed Tiers & Customer Rating (`deliveryRatingChart`)
  6. Discount Bracket Impact (`discountImpactChart`)
  7. Customer Rating Distribution (`ratingDistChart`)
- **Static Report Charts (`reports/charts/*.png` via Pillow)**:
  - `category_revenue.png`, `regional_revenue.png`, `monthly_revenue.png`, `payment_methods.png`, `delivery_tiers.png`

## 4. Analytical Sections Populated Automatically
1. **Executive Summary** (`compute_kpis`): Total Revenue, Orders, Units Sold, Unique Customers, Repeat Rate, AOV, Avg Discount %, Avg Delivery Days, Avg Customer Rating.
2. **Product Category Performance** (`analyze_products`): Revenue, share %, order count, units sold, average rating.
3. **Regional Performance** (`analyze_regions`): Revenue, orders, AOV, average delivery days, average rating, `region x product_category` matrix.
4. **Payment & Discount Analysis** (`analyze_sales`): Payment shares, discount brackets (`0%`, `1-10%`, `11-20%`, `21-30%`, `31%+`), discount correlations.
5. **Delivery SLA & Satisfaction** (`analyze_delivery`): On-time rate (`<= 5 days`), speed tiers (`Express`, `Standard`, `Slow`, `Delayed`), delivery-to-rating correlation.
