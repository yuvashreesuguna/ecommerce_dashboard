# 01. Project Overview & Business Information

## 1. Project Overview
**E-Commerce Sales Analytics** is a full-stack data engineering, analytical processing, and interactive visualization platform designed for a 5,000-row, 12-column transactional e-commerce dataset (`ecommerce_sales_analytics.csv`).

The system ingests raw transactional CSV data, validates and cleans all 12 columns without discarding records, standardizes formats and categories, engineers temporal and operational features, computes multi-domain analytics, and serves interactive dashboards and downloadable reports via a Flask REST API and Chart.js frontend.

## 2. Business Information
- **Industry Domain**: Multi-category Online Retail / E-Commerce Marketplace
- **Geographic Footprint**: Four primary sales regions (`North`, `South`, `East`, `West`)
- **Product Portfolio**: Diverse consumer categories (including `Beauty`, `Clothing`, `Electronics`, etc.)
- **Payment Ecosystem**: Multi-channel checkout (`Credit Card`, `Debit Card`, `UPI`, `COD`, etc.)
- **Primary Stakeholders**:
  - **Executive Leadership**: Tracks total revenue, order volume, average order value (AOV), and regional growth.
  - **Category & Merchandising Managers**: Monitor category revenue share, unit pricing, and promotional discount impact.
  - **Operations & Logistics Teams**: Track delivery lead times (`delivery_days`), on-time SLA rates (`<= 5 days`), and customer ratings.
  - **Customer Retention & CRM Teams**: Analyze repeat purchase rate, Customer Lifetime Value (CLV), and top VIP accounts.
- **Core Commercial Metric**:
  - Net realized order revenue (`revenue`) reflects `quantity × unit_price × (1 - discount_rate)` and serves as the primary top-line KPI.

## 3. Core Design Guarantees
1. **All 12 Columns Retained**: `order_id`, `order_date`, `customer_id`, `product_category`, `region`, `quantity`, `unit_price`, `discount`, `payment_method`, `delivery_days`, `customer_rating`, and `revenue` are preserved end-to-end.
2. **Full-Record Analytics**: All KPIs, trends, and statistical checks evaluate 100% of dataset records; the first 10 rows are used exclusively as a preview sample.
3. **Interactive Self-Service**: Dynamic filtering across category, region, payment method, and date range, plus paginated inspection and CSV export.
