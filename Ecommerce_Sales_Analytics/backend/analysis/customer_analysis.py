"""Customer segmentation, repeat purchase behavior, and rating analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd


def analyze_customers(df: pd.DataFrame, top_n: int = 10) -> dict[str, Any]:
    """Analyze customer spending, retention/repeat rates, and rating distribution."""
    if df.empty:
        return {
            "summary": {
                "unique_customers": 0,
                "repeat_customers": 0,
                "one_time_customers": 0,
                "repeat_purchase_rate_pct": 0.0,
                "avg_customer_lifetime_value": 0.0,
                "avg_orders_per_customer": 0.0,
            },
            "top_customers": [],
            "rating_distribution": [],
        }

    cust_df = (
        df.groupby("customer_id", as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            orders=("order_id", "count"),
            units_purchased=("quantity", "sum"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("total_revenue", ascending=False)
    )

    unique_customers = int(len(cust_df))
    repeat_customers = int((cust_df["orders"] > 1).sum())
    one_time_customers = unique_customers - repeat_customers
    repeat_rate = (repeat_customers / unique_customers * 100.0) if unique_customers else 0.0

    top_customers = [
        {
            "customer_id": str(row["customer_id"]),
            "total_revenue": round(float(row["total_revenue"]), 2),
            "orders": int(row["orders"]),
            "units_purchased": int(row["units_purchased"]),
            "avg_rating": round(float(row["avg_rating"]), 2),
        }
        for _, row in cust_df.head(top_n).iterrows()
    ]

    # Customer rating histogram (1 to 5 rounded buckets)
    rating_bins = [0.0, 1.5, 2.5, 3.5, 4.5, 5.1]
    rating_labels = ["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"]
    ratings = pd.cut(df["customer_rating"], bins=rating_bins, labels=rating_labels)
    rating_counts = ratings.value_counts().reindex(rating_labels, fill_value=0)
    total_orders = len(df) or 1
    rating_distribution = [
        {
            "rating_bucket": str(label),
            "count": int(count),
            "share_pct": round(int(count) / total_orders * 100.0, 2),
        }
        for label, count in rating_counts.items()
    ]

    return {
        "summary": {
            "unique_customers": unique_customers,
            "repeat_customers": repeat_customers,
            "one_time_customers": one_time_customers,
            "repeat_purchase_rate_pct": round(repeat_rate, 2),
            "avg_customer_lifetime_value": round(float(cust_df["total_revenue"].mean()), 2),
            "avg_orders_per_customer": round(float(cust_df["orders"].mean()), 2),
        },
        "top_customers": top_customers,
        "rating_distribution": rating_distribution,
    }
