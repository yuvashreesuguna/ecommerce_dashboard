# 04. Dataset Documentation

## Dataset Overview
- **Domain**: E-Commerce Transactions
- **Format**: CSV (`ecommerce_sales_analytics.csv`)
- **Expected Scale**: 5,000 rows × 12 columns
- **Raw Path**: `dataset/raw/ecommerce_sales_analytics.csv`
- **Processed Path**: `dataset/processed/cleaned_ecommerce_sales.csv`

## Schema Definition (All 12 Columns Retained)

| # | Column Name | Data Type | Description | Validation / Cleaning Rule |
|---|---|---|---|---|
| 1 | `order_id` | String / Int | Unique order identifier | Trimmed; duplicate `order_id` rows deduplicated (first kept) |
| 2 | `order_date` | Date (`YYYY-MM-DD`) | Transaction date | Parsed to datetime; invalid dates repaired via median fallback |
| 3 | `customer_id` | String / Int | Unique customer identifier | Trimmed string |
| 4 | `product_category` | Categorical | Product category (e.g., Beauty, Clothing, Electronics) | Whitespace normalized, title-cased |
| 5 | `region` | Categorical | Geographic sales region (North, South, East, West) | Whitespace normalized, title-cased |
| 6 | `quantity` | Integer | Units purchased in order | Coerced to int, clipped `>= 1` |
| 7 | `unit_price` | Float | Price per unit | Coerced to float, clipped `>= 0.0`, rounded to 2 decimals |
| 8 | `discount` | Float | Applied discount (fraction `0–1` or percentage `0–100`) | Coerced to float, clipped `>= 0.0`; normalized in `discount_pct` |
| 9 | `payment_method` | Categorical | Checkout method (Card, UPI, COD, etc.) | Normalized casing preserving acronyms (`UPI`, `COD`, `EMI`) |
| 10 | `delivery_days` | Integer | Days from order to delivery | Coerced to int, clipped `>= 0` |
| 11 | `customer_rating` | Float | Post-order satisfaction score (`1.0–5.0`) | Coerced to float, clipped `[1.0, 5.0]`, rounded to 2 decimals |
| 12 | `revenue` | Float | Final order revenue | Preserved if present; computed from `quantity * unit_price * (1 - discount_frac)` only if missing |

## Sample Preview (First 10 Rows — Preview Only)

> **Note**: The table below reflects the 10-row sample preview metadata provided for schema verification. Full analytics process all 5,000 records across all 12 columns.

| order_id | product_category | region | quantity | revenue |
|---|---|---|---|---|
| 10001 | Beauty | South | 7 | 1883.20 |
| 10002 | Clothing | South | 7 | 304.10 |
| 10003 | Beauty | East | 3 | 644.35 |
| 10004 | Electronics | West | 5 | 2569.90 |
| 10005 | Clothing | West | 5 | 468.56 |
| 10006 | Electronics | West | 2 | 423.10 |
| 10007 | Clothing | South | 6 | 2608.45 |
| 10008 | Beauty | North | 6 | 1387.01 |
| 10009 | Clothing | South | 6 | 983.97 |
| 10010 | Clothing | West | 4 | 1025.39 |
