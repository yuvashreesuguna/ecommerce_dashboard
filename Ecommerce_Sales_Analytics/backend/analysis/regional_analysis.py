"""Regional sales performance and region-by-category cross-tabulation."""

from __future__ import annotations

from typing import Any

import pandas as pd


def analyze_regions(df: pd.DataFrame) -> dict[str, Any]:
    """Compute regional metrics and revenue breakdown across categories."""
    if df.empty:
        return {"regions": [], "region_category_matrix": [], "top_region": None}

    total_revenue = float(df["revenue"].sum()) or 1.0
    reg_df = (
        df.groupby("region", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            avg_order_value=("revenue", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )

    regions = [
        {
            "region": row["region"],
            "revenue": round(float(row["revenue"]), 2),
            "revenue_share_pct": round(float(row["revenue"]) / total_revenue * 100.0, 2),
            "orders": int(row["orders"]),
            "units_sold": int(row["units_sold"]),
            "avg_order_value": round(float(row["avg_order_value"]), 2),
            "avg_delivery_days": round(float(row["avg_delivery_days"]), 2),
            "avg_rating": round(float(row["avg_rating"]), 2),
        }
        for _, row in reg_df.iterrows()
    ]

    matrix_df = (
        df.groupby(["region", "product_category"], as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "count"))
        .sort_values(["region", "revenue"], ascending=[True, False])
    )
    region_category_matrix = [
        {
            "region": row["region"],
            "product_category": row["product_category"],
            "revenue": round(float(row["revenue"]), 2),
            "orders": int(row["orders"]),
        }
        for _, row in matrix_df.iterrows()
    ]

    return {
        "regions": regions,
        "region_category_matrix": region_category_matrix,
        "top_region": regions[0]["region"] if regions else None,
    }
