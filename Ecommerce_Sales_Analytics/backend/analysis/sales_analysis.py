"""Sales KPIs, temporal revenue trends, payment methods, and discount impact."""

from __future__ import annotations

from typing import Any

import pandas as pd


def compute_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute top-level e-commerce KPIs across the full filtered dataset."""
    if df.empty:
        return {
            "total_revenue": 0.0,
            "total_orders": 0,
            "total_units_sold": 0,
            "unique_customers": 0,
            "average_order_value": 0.0,
            "average_discount_pct": 0.0,
            "average_delivery_days": 0.0,
            "average_customer_rating": 0.0,
        }

    total_revenue = float(df["revenue"].sum())
    total_orders = int(len(df))
    discount_col = "discount_pct" if "discount_pct" in df.columns else "discount"

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_units_sold": int(df["quantity"].sum()),
        "unique_customers": int(df["customer_id"].nunique()),
        "average_order_value": round(total_revenue / total_orders, 2) if total_orders else 0.0,
        "average_discount_pct": round(float(df[discount_col].mean()), 2),
        "average_delivery_days": round(float(df["delivery_days"].mean()), 2),
        "average_customer_rating": round(float(df["customer_rating"].mean()), 2),
    }


def analyze_sales(df: pd.DataFrame) -> dict[str, Any]:
    """Return monthly trends, day-of-week trends, payment split, and discount impact."""
    if df.empty:
        return {
            "kpis": compute_kpis(df),
            "monthly_trend": [],
            "payment_methods": [],
            "day_of_week": [],
            "discount_brackets": [],
            "discount_summary": {
                "discounted_orders": 0,
                "full_price_orders": 0,
                "discounted_order_share_pct": 0.0,
                "total_discount_amount": 0.0,
                "discount_revenue_correlation": 0.0,
                "discount_quantity_correlation": 0.0,
            },
        }

    working = df.copy()
    if "order_month" not in working.columns:
        working["order_date"] = pd.to_datetime(working["order_date"], errors="coerce")
        working["order_month"] = working["order_date"].dt.to_period("M").astype(str)
    if "day_of_week" not in working.columns:
        working["day_of_week"] = pd.to_datetime(
            working["order_date"], errors="coerce"
        ).dt.day_name()
    discount_col = "discount_pct" if "discount_pct" in working.columns else "discount"

    monthly = (
        working.groupby("order_month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count"),
            units=("quantity", "sum"),
            avg_order_value=("revenue", "mean"),
        )
        .sort_values("order_month")
    )
    monthly_trend = [
        {
            "month": row["order_month"],
            "revenue": round(float(row["revenue"]), 2),
            "orders": int(row["orders"]),
            "units": int(row["units"]),
            "avg_order_value": round(float(row["avg_order_value"]), 2),
        }
        for _, row in monthly.iterrows()
    ]

    total_rev = float(working["revenue"].sum()) or 1.0
    payment_df = (
        working.groupby("payment_method", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "count"),
            avg_order_value=("revenue", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )
    payment_methods = [
        {
            "payment_method": row["payment_method"],
            "revenue": round(float(row["revenue"]), 2),
            "revenue_share_pct": round(float(row["revenue"]) / total_rev * 100.0, 2),
            "orders": int(row["orders"]),
            "avg_order_value": round(float(row["avg_order_value"]), 2),
        }
        for _, row in payment_df.iterrows()
    ]

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    dow_df = (
        working.groupby("day_of_week", as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "count"))
    )
    dow_map = {row["day_of_week"]: row for _, row in dow_df.iterrows()}
    day_of_week = [
        {
            "day": day,
            "revenue": round(float(dow_map[day]["revenue"]), 2) if day in dow_map else 0.0,
            "orders": int(dow_map[day]["orders"]) if day in dow_map else 0,
        }
        for day in day_order
    ]

    # Discount bracket analysis
    bins = [-0.01, 0.0, 10.0, 20.0, 30.0, 100.0]
    labels = ["0% (No Discount)", "1-10%", "11-20%", "21-30%", "31%+"]
    working["discount_bucket"] = pd.cut(working[discount_col], bins=bins, labels=labels)
    disc_df = (
        working.groupby("discount_bucket", observed=False, as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue=("revenue", "sum"),
            avg_order_value=("revenue", "mean"),
            avg_quantity=("quantity", "mean"),
        )
    )
    discount_brackets = [
        {
            "bracket": str(row["discount_bucket"]),
            "orders": int(row["orders"]),
            "revenue": round(float(row["revenue"]), 2) if pd.notnull(row["revenue"]) else 0.0,
            "avg_order_value": round(float(row["avg_order_value"]), 2)
            if pd.notnull(row["avg_order_value"])
            else 0.0,
            "avg_quantity": round(float(row["avg_quantity"]), 2)
            if pd.notnull(row["avg_quantity"])
            else 0.0,
        }
        for _, row in disc_df.iterrows()
    ]

    disc_series = pd.to_numeric(working[discount_col], errors="coerce").fillna(0.0)
    discounted_orders = int((disc_series > 0).sum())
    full_price_orders = int(len(working) - discounted_orders)
    total_disc_amt = (
        float(working["discount_amount"].sum())
        if "discount_amount" in working.columns
        else float((working["quantity"] * working["unit_price"] * (disc_series / 100.0)).sum())
    )
    rev_corr = disc_series.corr(working["revenue"])
    qty_corr = disc_series.corr(working["quantity"])

    return {
        "kpis": compute_kpis(working),
        "monthly_trend": monthly_trend,
        "payment_methods": payment_methods,
        "day_of_week": day_of_week,
        "discount_brackets": discount_brackets,
        "discount_summary": {
            "discounted_orders": discounted_orders,
            "full_price_orders": full_price_orders,
            "discounted_order_share_pct": round(
                discounted_orders / len(working) * 100.0, 2
            ),
            "total_discount_amount": round(total_disc_amt, 2),
            "discount_revenue_correlation": 0.0
            if pd.isna(rev_corr)
            else round(float(rev_corr), 4),
            "discount_quantity_correlation": 0.0
            if pd.isna(qty_corr)
            else round(float(qty_corr), 4),
        },
    }
