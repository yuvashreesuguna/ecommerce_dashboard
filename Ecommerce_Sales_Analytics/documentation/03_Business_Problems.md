# 03. Business Problems

## Problem Statements & Analytical Solutions

### Problem 1: Unclear Revenue Drivers & Temporal Volatility
- **Challenge**: Without structured time-series and category aggregation, leadership cannot distinguish seasonal demand spikes from structural category growth.
- **Analytical Resolution**: `analyze_sales()` and `analyze_products()` compute monthly revenue/order trajectories, day-of-week demand curves, and category revenue shares across all 5,000 orders.

### Problem 2: Margin Erosion from Unchecked Discounting
- **Challenge**: Aggressive discounts may boost unit volume while reducing net realized revenue per order.
- **Analytical Resolution**: `analyze_sales()` segments orders into five discount brackets (`0%`, `1-10%`, `11-20%`, `21-30%`, `31%+`) and tracks order count, total revenue, AOV, and average basket quantity side-by-side.

### Problem 3: Regional Performance & Fulfillment Imbalances
- **Challenge**: Certain regions may underperform in AOV or suffer slower shipping times, lowering repeat purchases in high-potential categories.
- **Analytical Resolution**: `analyze_regions()` evaluates regional revenue share, AOV, average delivery days, and average rating, alongside a `region x product_category` revenue matrix.

### Problem 4: Delivery Delays Degrading Customer Ratings
- **Challenge**: Slow or delayed deliveries directly hurt post-purchase satisfaction, risking churn and poor reviews.
- **Analytical Resolution**: `analyze_delivery()` computes on-time SLA compliance (`<= 5 days`), categorizes shipments into four speed tiers (`Express`, `Standard`, `Slow`, `Delayed`), and measures Pearson correlation between `delivery_days` and `customer_rating`.

### Problem 5: Low Visibility into Customer Retention & VIP Concentration
- **Challenge**: Treating all buyers identically obscures whether revenue depends heavily on one-time shoppers or loyal repeat buyers.
- **Analytical Resolution**: `analyze_customers()` separates one-time vs. repeat customers, calculates repeat purchase rate and average Customer Lifetime Value (CLV), and ranks the top 10 revenue-generating customers.
