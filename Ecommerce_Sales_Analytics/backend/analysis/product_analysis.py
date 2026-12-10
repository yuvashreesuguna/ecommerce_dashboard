"""Product category revenue, pricing, volume, discount, and rating analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd


def analyze_products(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze performance metrics grouped by product_category."""
    if df.empty:
        return {"categories": [], "top_category": None}

    discount_col = "discount_pct" if "discount_pct" in df.columns else "discount"
    total_revenue = float(df["revenue"].sum()) or 1.0

    cat_df = (
        df.groupby("product_category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            avg_unit_price=("unit_price", "mean"),
            avg_discount_pct=(discount_col, "mean"),
            avg_rating=("customer_rating", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )

    categories = [
        {
            "product_category": row["product_category"],
            "revenue": round(float(row["revenue"]), 2),
            "revenue_share_pct": round(float(row["revenue"]) / total_revenue * 100.0, 2),
            "orders": int(row["orders"]),
            "units_sold": int(row["units_sold"]),
            "avg_unit_price": round(float(row["avg_unit_price"]), 2),
            "avg_discount_pct": round(float(row["avg_discount_pct"]), 2),
            "avg_rating": round(float(row["avg_rating"]), 2),
            "avg_delivery_days": round(float(row["avg_delivery_days"]), 2),
        }
        for _, row in cat_df.iterrows()
    ]

    return {
        "categories": categories,
        "top_category": categories[0]["product_category"] if categories else None,
    }
