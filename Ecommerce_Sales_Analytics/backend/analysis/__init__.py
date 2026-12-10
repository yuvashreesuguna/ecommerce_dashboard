"""Analysis package covering sales, customer, product, regional, and delivery metrics."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from PIL import Image, ImageDraw

from backend.config import REPORTS_DIR, REQUIRED_COLUMNS
from .customer_analysis import analyze_customers
from .delivery_analysis import analyze_delivery
from .product_analysis import analyze_products
from .regional_analysis import analyze_regions
from .sales_analysis import analyze_sales, compute_kpis

__all__ = [
    "compute_kpis",
    "analyze_sales",
    "analyze_customers",
    "analyze_products",
    "analyze_regions",
    "analyze_delivery",
    "run_full_eda",
    "generate_reports",
]


def run_full_eda(df: pd.DataFrame) -> dict[str, Any]:
    """Run all 6 Milestone 4 EDA dimensions on the full filtered dataset."""
    sales = analyze_sales(df)
    return {
        "sales_analysis": sales,
        "customer_analysis": analyze_customers(df),
        "product_category_analysis": analyze_products(df),
        "regional_analysis": analyze_regions(df),
        "delivery_analysis": analyze_delivery(df),
        "discount_and_payment_analysis": {
            "payment_methods": sales["payment_methods"],
            "discount_brackets": sales["discount_brackets"],
            "discount_summary": sales["discount_summary"],
        },
    }


def _render_bar_chart_png(
    title: str,
    labels: list[str],
    values: list[float],
    output_path: Path,
    bar_color: tuple[int, int, int] = (99, 102, 241),
) -> Path:
    """Render a clean PNG bar chart using Pillow."""
    width, height = 840, 440
    img = Image.new("RGB", (width, height), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    draw.text((28, 20), title, fill=(241, 245, 249))
    chart_left, chart_top, chart_right, chart_bottom = 70, 65, width - 35, height - 75
    draw.line((chart_left, chart_top, chart_left, chart_bottom), fill=(71, 85, 105), width=2)
    draw.line((chart_left, chart_bottom, chart_right, chart_bottom), fill=(71, 85, 105), width=2)

    if labels and values:
        max_val = max(values) or 1.0
        n = len(labels)
        slot_w = (chart_right - chart_left) / max(n, 1)
        bar_w = max(14, min(72, int(slot_w * 0.6)))
        usable_h = chart_bottom - chart_top - 20

        for i, (label, val) in enumerate(zip(labels, values)):
            bar_h = int((val / max_val) * usable_h) if max_val > 0 else 0
            x0 = int(chart_left + i * slot_w + (slot_w - bar_w) / 2)
            y0 = chart_bottom - bar_h
            x1 = x0 + bar_w
            draw.rectangle((x0, y0, x1, chart_bottom), fill=bar_color)
            draw.text((x0, max(chart_top, y0 - 16)), f"{val:,.0f}", fill=(203, 213, 225))
            short_label = str(label)[:12]
            draw.text((x0, chart_bottom + 12), short_label, fill=(148, 163, 184))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    return output_path


def generate_reports(
    df: pd.DataFrame,
    reports_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Generate analysis_report.md, business_insights.md, and PNG charts from active data."""
    target_dir = Path(reports_dir) if reports_dir else REPORTS_DIR
    charts_dir = target_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    eda = run_full_eda(df)
    sales = eda["sales_analysis"]
    customers = eda["customer_analysis"]
    products = eda["product_category_analysis"]
    regions = eda["regional_analysis"]
    delivery = eda["delivery_analysis"]

    kpis = sales["kpis"]
    categories = products["categories"]
    reg_list = regions["regions"]
    monthly = sales["monthly_trend"]
    payments = sales["payment_methods"]
    discounts = sales["discount_brackets"]
    tiers = delivery["speed_tiers"]

    chart_paths = {
        "category_revenue": str(
            _render_bar_chart_png(
                "Revenue by Product Category ($)",
                [c["product_category"] for c in categories],
                [c["revenue"] for c in categories],
                charts_dir / "category_revenue.png",
                (99, 102, 241),
            )
        ),
        "regional_revenue": str(
            _render_bar_chart_png(
                "Revenue by Region ($)",
                [r["region"] for r in reg_list],
                [r["revenue"] for r in reg_list],
                charts_dir / "regional_revenue.png",
                (6, 182, 212),
            )
        ),
        "monthly_revenue": str(
            _render_bar_chart_png(
                "Monthly Revenue Trend ($)",
                [m["month"] for m in monthly[-12:]],
                [m["revenue"] for m in monthly[-12:]],
                charts_dir / "monthly_revenue.png",
                (16, 185, 129),
            )
        ),
        "payment_methods": str(
            _render_bar_chart_png(
                "Revenue by Payment Method ($)",
                [p["payment_method"] for p in payments],
                [p["revenue"] for p in payments],
                charts_dir / "payment_methods.png",
                (245, 158, 11),
            )
        ),
        "delivery_tiers": str(
            _render_bar_chart_png(
                "Orders by Delivery Speed Tier",
                [t["tier"] for t in tiers],
                [float(t["orders"]) for t in tiers],
                charts_dir / "delivery_tiers.png",
                (139, 92, 246),
            )
        ),
    }

    cat_rows_md = "\n".join(
        f"| {c['product_category']} | {c['orders']:,} | {c['units_sold']:,} | "
        f"${c['revenue']:,.2f} | {c['revenue_share_pct']}% | {c['avg_rating']} |"
        for c in categories
    )
    reg_rows_md = "\n".join(
        f"| {r['region']} | {r['orders']:,} | ${r['revenue']:,.2f} | "
        f"${r['avg_order_value']:,.2f} | {r['avg_delivery_days']} d | {r['avg_rating']} |"
        for r in reg_list
    )
    pay_rows_md = "\n".join(
        f"| {p['payment_method']} | {p['orders']:,} | ${p['revenue']:,.2f} | "
        f"{p['revenue_share_pct']}% | ${p['avg_order_value']:,.2f} |"
        for p in payments
    )
    disc_rows_md = "\n".join(
        f"| {d['bracket']} | {d['orders']:,} | ${d['revenue']:,.2f} | "
        f"${d['avg_order_value']:,.2f} | {d['avg_quantity']} |"
        for d in discounts
    )
    tier_rows_md = "\n".join(
        f"| {t['tier']} | {t['orders']:,} | {t['share_pct']}% | "
        f"{t['avg_delivery_days']} d | {t['avg_rating']} |"
        for t in tiers
    )

    disc_sum = sales["discount_summary"]
    cust_sum = customers["summary"]
    deliv_sum = delivery["summary"]

    analysis_md = f"""# E-Commerce Sales Analysis Report

## 1. Executive Summary
- **Records Analyzed**: {kpis['total_orders']:,} rows ({len(REQUIRED_COLUMNS)} columns retained)
- **Total Revenue**: ${kpis['total_revenue']:,.2f}
- **Total Units Sold**: {kpis['total_units_sold']:,}
- **Unique Customers**: {kpis['unique_customers']:,} (Repeat rate: {cust_sum['repeat_purchase_rate_pct']}%)
- **Average Order Value (AOV)**: ${kpis['average_order_value']:,.2f}
- **Average Discount**: {kpis['average_discount_pct']}% (Discounted order share: {disc_sum['discounted_order_share_pct']}%)
- **Average Delivery Days**: {kpis['average_delivery_days']} days (On-time <=5d: {deliv_sum['on_time_rate_pct']}%)
- **Average Customer Rating**: {kpis['average_customer_rating']} / 5

## 2. Product Category Performance
![Category Revenue](charts/category_revenue.png)

| Category | Orders | Units | Revenue | Share | Avg Rating |
|---|---:|---:|---:|---:|---:|
{cat_rows_md}

## 3. Regional Performance
![Regional Revenue](charts/regional_revenue.png)

| Region | Orders | Revenue | AOV | Avg Delivery | Avg Rating |
|---|---:|---:|---:|---:|---:|
{reg_rows_md}

## 4. Payment Method & Discount Bracket Analysis
![Payment Methods](charts/payment_methods.png)

| Payment Method | Orders | Revenue | Share | AOV |
|---|---:|---:|---:|---:|
{pay_rows_md}

| Discount Bracket | Orders | Revenue | AOV | Avg Qty |
|---|---:|---:|---:|---:|
{disc_rows_md}

## 5. Delivery SLA & Customer Satisfaction
![Delivery Speed Tiers](charts/delivery_tiers.png)

- **Delivery-to-Rating Correlation**: `{deliv_sum['delivery_rating_correlation']}`
- **Median Delivery Days**: `{deliv_sum['median_delivery_days']}` days (Range: {deliv_sum['min_delivery_days']}–{deliv_sum['max_delivery_days']} days)

| Speed Tier | Orders | Share | Avg Days | Avg Rating |
|---|---:|---:|---:|---:|
{tier_rows_md}
"""
    analysis_path = target_dir / "analysis_report.md"
    analysis_path.write_text(analysis_md, encoding="utf-8")

    top_cat = products["top_category"] or "N/A"
    top_reg = regions["top_region"] or "N/A"
    top_pay = payments[0]["payment_method"] if payments else "N/A"

    insights_md = f"""# Business Insights & Actionable Recommendations

## Key Business Insights
1. **Category Leadership**: `{top_cat}` leads total revenue across {kpis['total_orders']:,} analyzed orders.
2. **Regional Strength**: `{top_reg}` generates the highest regional revenue; compare regional AOV and `avg_delivery_days` to spot fulfillment bottlenecks.
3. **Checkout Channel Preference**: `{top_pay}` is the highest-grossing payment method.
4. **Customer Retention**: Repeat purchase rate is **{cust_sum['repeat_purchase_rate_pct']}%** ({cust_sum['repeat_customers']:,} repeat vs. {cust_sum['one_time_customers']:,} one-time customers), with an average CLV of **${cust_sum['avg_customer_lifetime_value']:,.2f}**.
5. **Discount Impact**: {disc_sum['discounted_order_share_pct']}% of orders carry a discount (total discount amount: ${disc_sum['total_discount_amount']:,.2f}; discount-to-revenue correlation: `{disc_sum['discount_revenue_correlation']}`).
6. **Delivery SLA Impact**: On-time delivery (`<= 5 days`) stands at **{deliv_sum['on_time_rate_pct']}%**, with a delivery-to-rating correlation of **{deliv_sum['delivery_rating_correlation']}**.

## Actionable Recommendations
| Focus Area | Recommendation | Owner | Target KPI |
|---|---|---|---|
| **Category Mix** | Expand inventory & cross-sell bundles around `{top_cat}` while auditing margins on lower-AOV categories. | Merchandising | Category revenue share & AOV |
| **Promotional ROI** | Cap deep discounts (>20%) on categories where AOV drops without proportional unit-volume lift. | Pricing & Growth | Discount bracket AOV & net revenue |
| **Logistics SLA** | Prioritize carrier optimization in regions exceeding the {kpis['average_delivery_days']}d average to lift `<=5d` on-time rate above {deliv_sum['on_time_rate_pct']}%. | Operations | On-time rate % & `customer_rating` |
| **Customer Loyalty** | Launch targeted second-order incentives for one-time buyers and VIP perks for top 10 revenue accounts. | CRM / Retention | Repeat purchase rate & CLV |
"""
    insights_path = target_dir / "business_insights.md"
    insights_path.write_text(insights_md, encoding="utf-8")

    return {
        "analysis_report": str(analysis_path),
        "business_insights": str(insights_path),
        "charts": chart_paths,
    }
