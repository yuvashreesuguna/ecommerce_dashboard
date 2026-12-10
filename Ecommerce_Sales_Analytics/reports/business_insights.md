# Business Insights & Recommendations Framework

> **Dataset Status**: Ready to populate live figures automatically once `dataset/raw/ecommerce_sales_analytics.csv` (5,000 rows) is loaded and `POST /api/reports/generate` (or **Generate Reports** in the UI) is triggered.

## Key Business Insights Framework

1. **Category Revenue & Margin Mix** (`/api/products`)
   - Identifies the top revenue-contributing category alongside high-volume categories with lower average unit prices or heavier discounting.
2. **Regional Performance & Logistics Disparities** (`/api/regions`)
   - Compares regional revenue share, AOV, and `avg_delivery_days` across `North`, `South`, `East`, and `West`, plus category demand per region (`region_category_matrix`).
3. **Discount Effectiveness & Margin Protection** (`/api/sales`)
   - Evaluates discounted vs. full-price order shares, total discount dollars (`discount_amount`), AOV by discount bracket, and Pearson correlations (`discount_revenue_correlation`, `discount_quantity_correlation`).
4. **Checkout & Payment Channel Behavior** (`/api/sales`)
   - Measures order volume, revenue share %, and AOV across payment methods (`Credit Card`, `Debit Card`, `UPI`, `COD`, etc.).
5. **Delivery SLA Impact on Customer Ratings** (`/api/delivery`)
   - Quantifies on-time SLA compliance (`<= 5 days`) and rating drop-off across `Express (0-2d)`, `Standard (3-5d)`, `Slow (6-10d)`, and `Delayed (10d+)` tiers.
6. **Customer Retention & VIP Concentration** (`/api/customers`)
   - Separates repeat buyers from one-time shoppers, computes average Customer Lifetime Value (CLV), and identifies the top 10 revenue-generating customers.

## Actionable Recommendations Matrix

| Focus Area | Recommended Action | Owner | Target KPI |
|---|---|---|---|
| **Category Merchandising** | Prioritize inventory depth and cross-sell bundles for top-revenue categories while reviewing pricing in high-discount categories. | Merchandising | Category revenue share & AOV |
| **Promotional Strategy** | Restrict steep discounts (>20%) where AOV declines without proportional quantity growth; shift to threshold-based cart offers. | Pricing & Growth | Discount bracket AOV & net revenue |
| **Regional Logistics** | Reallocate regional fulfillment stock and carrier SLAs in regions with above-average `delivery_days` or lower ratings. | Operations | On-time rate (`<=5d`) & `customer_rating` |
| **Checkout Optimization** | Streamline preferred high-AOV payment channels (`UPI`, `Credit Card`) and reduce friction or risk on `COD` orders. | Product / Checkout | Payment share & checkout AOV |
| **Retention & Loyalty** | Target one-time buyers with post-delivery win-back campaigns and offer loyalty perks to top-10 VIP customer cohorts. | CRM / Retention | Repeat purchase rate & CLV |
