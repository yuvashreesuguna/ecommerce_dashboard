"""Delivery time distribution, speed tiers, and correlation with customer ratings."""

from __future__ import annotations

from typing import Any

import pandas as pd


def analyze_delivery(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze delivery duration metrics and rating impact across speed tiers."""
    if df.empty:
        return {
            "summary": {
                "avg_delivery_days": 0.0,
                "median_delivery_days": 0.0,
                "min_delivery_days": 0,
                "max_delivery_days": 0,
                "on_time_rate_pct": 0.0,
                "delivery_rating_correlation": 0.0,
            },
            "speed_tiers": [],
            "delivery_days_breakdown": [],
        }

    working = df.copy()
    if "delivery_speed_tier" not in working.columns:
        working["delivery_speed_tier"] = pd.cut(
            working["delivery_days"],
            bins=[-1, 2, 5, 10, float("inf")],
            labels=["Express (0-2d)", "Standard (3-5d)", "Slow (6-10d)", "Delayed (10d+)"],
        ).astype(str)

    tier_order = [
        "Express (0-2d)",
        "Standard (3-5d)",
        "Slow (6-10d)",
        "Delayed (10d+)",
    ]
    tier_df = (
        working.groupby("delivery_speed_tier", as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue=("revenue", "sum"),
            avg_rating=("customer_rating", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
        )
    )
    tier_map = {row["delivery_speed_tier"]: row for _, row in tier_df.iterrows()}
    total_orders = len(working) or 1
    speed_tiers = [
        {
            "tier": tier,
            "orders": int(tier_map[tier]["orders"]) if tier in tier_map else 0,
            "share_pct": round(int(tier_map[tier]["orders"]) / total_orders * 100.0, 2)
            if tier in tier_map
            else 0.0,
            "revenue": round(float(tier_map[tier]["revenue"]), 2) if tier in tier_map else 0.0,
            "avg_rating": round(float(tier_map[tier]["avg_rating"]), 2)
            if tier in tier_map
            else 0.0,
            "avg_delivery_days": round(float(tier_map[tier]["avg_delivery_days"]), 2)
            if tier in tier_map
            else 0.0,
        }
        for tier in tier_order
    ]

    days_df = (
        working.groupby("delivery_days", as_index=False)
        .agg(orders=("order_id", "count"), avg_rating=("customer_rating", "mean"))
        .sort_values("delivery_days")
    )
    delivery_days_breakdown = [
        {
            "delivery_days": int(row["delivery_days"]),
            "orders": int(row["orders"]),
            "avg_rating": round(float(row["avg_rating"]), 2),
        }
        for _, row in days_df.iterrows()
    ]

    corr = working["delivery_days"].corr(working["customer_rating"])
    corr_val = 0.0 if pd.isna(corr) else round(float(corr), 4)
    on_time = int((working["delivery_days"] <= 5).sum())

    return {
        "summary": {
            "avg_delivery_days": round(float(working["delivery_days"].mean()), 2),
            "median_delivery_days": round(float(working["delivery_days"].median()), 2),
            "min_delivery_days": int(working["delivery_days"].min()),
            "max_delivery_days": int(working["delivery_days"].max()),
            "on_time_rate_pct": round(on_time / total_orders * 100.0, 2),
            "delivery_rating_correlation": corr_val,
        },
        "speed_tiers": speed_tiers,
        "delivery_days_breakdown": delivery_days_breakdown,
    }
