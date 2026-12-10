"""Unit and integration tests covering Milestones 1 through 7."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.analysis import (  # noqa: E402
    analyze_customers,
    analyze_delivery,
    analyze_products,
    analyze_regions,
    analyze_sales,
    generate_reports,
    run_full_eda,
)
from backend.api.dashboard_api import clear_dataset_cache  # noqa: E402
from backend.app import create_app  # noqa: E402
from backend.config import REQUIRED_COLUMNS  # noqa: E402
from backend.preprocessing import (  # noqa: E402
    clean_dataset,
    inspect_dataset,
    investigate_outliers,
    run_preprocessing_pipeline,
)


def _create_sample_5000_csv(path: Path) -> None:
    """Create a temporary 5,000-row, 12-column CSV matching the actual sample rows."""
    rng = np.random.default_rng(123)
    sample_first_10 = [
        (10001, "Beauty", "South", 7, 1883.20),
        (10002, "Clothing", "South", 7, 304.10),
        (10003, "Beauty", "East", 3, 644.35),
        (10004, "Electronics", "West", 5, 2569.90),
        (10005, "Clothing", "West", 5, 468.56),
        (10006, "Electronics", "West", 2, 423.10),
        (10007, "Clothing", "South", 6, 2608.45),
        (10008, "Beauty", "North", 6, 1387.01),
        (10009, "Clothing", "South", 6, 983.97),
        (10010, "Clothing", "West", 4, 1025.39),
    ]
    categories = ["Beauty", "Clothing", "Electronics", "Home", "Sports"]
    regions = ["North", "South", "East", "West"]
    payments = ["Credit Card", "UPI", "Debit Card", "COD"]
    dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")

    rows = []
    for i in range(5000):
        if i < 10:
            oid, cat, reg, qty, rev = sample_first_10[i]
            price = round(rev / qty, 2)
            disc = 0.0
        else:
            oid = 10001 + i
            cat = str(rng.choice(categories))
            reg = str(rng.choice(regions))
            qty = int(rng.integers(1, 10))
            price = round(float(rng.uniform(20.0, 500.0)), 2)
            disc = float(rng.choice([0, 5, 10, 15, 20, 25]))
            rev = round(qty * price * (1.0 - disc / 100.0), 2)
        rows.append(
            {
                "order_id": oid,
                "order_date": str(pd.Timestamp(rng.choice(dates)).date()),
                "customer_id": f"CUST-{int(rng.integers(1, 1500)):04d}",
                "product_category": cat,
                "region": reg,
                "quantity": qty,
                "unit_price": price,
                "discount": disc,
                "payment_method": str(rng.choice(payments)),
                "delivery_days": int(rng.integers(1, 14)),
                "customer_rating": round(float(rng.uniform(1.5, 5.0)), 1),
                "revenue": rev,
            }
        )
    pd.DataFrame(rows).to_csv(path, index=False)


class TestEcommerceAnalytics(unittest.TestCase):
    def setUp(self) -> None:
        clear_dataset_cache()

    def test_dirty_data_cleaning_and_outlier_audit(self) -> None:
        dirty = pd.DataFrame(
            [
                {
                    "order_id": " 1001 ",
                    "order_date": "2024-02-01",
                    "customer_id": "C1",
                    "product_category": "beuty",
                    "region": "noth",
                    "quantity": 2,
                    "unit_price": 100.0,
                    "discount": 10.0,
                    "payment_method": "u.p.i.",
                    "delivery_days": 3,
                    "customer_rating": 4.5,
                    "revenue": 180.0,
                },
                {
                    "order_id": "1001",  # duplicate order_id
                    "order_date": "2024-02-01",
                    "customer_id": "C1",
                    "product_category": "Beauty",
                    "region": "North",
                    "quantity": 2,
                    "unit_price": 100.0,
                    "discount": 10.0,
                    "payment_method": "UPI",
                    "delivery_days": 3,
                    "customer_rating": 4.5,
                    "revenue": 180.0,
                },
                {
                    "order_id": "1002",
                    "order_date": "invalid-date",
                    "customer_id": "C2",
                    "product_category": "electornics",
                    "region": "West",
                    "quantity": None,
                    "unit_price": 500.0,
                    "discount": 0.0,
                    "payment_method": "creditcard",
                    "delivery_days": 20,
                    "customer_rating": 6.0,  # out of range -> clipped to 5.0
                    "revenue": None,  # computed from qty * unit_price
                },
            ]
        )

        cleaned, report = clean_dataset(dirty)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(tuple(cleaned.columns), REQUIRED_COLUMNS)
        self.assertEqual(report["duplicate_orders_removed"], 1)
        self.assertEqual(report["invalid_dates_repaired"], 1)
        self.assertEqual(cleaned.loc[0, "product_category"], "Beauty")
        self.assertEqual(cleaned.loc[0, "region"], "North")
        self.assertEqual(cleaned.loc[0, "payment_method"], "UPI")
        self.assertEqual(cleaned.loc[1, "product_category"], "Electronics")
        self.assertEqual(cleaned.loc[1, "payment_method"], "Credit Card")
        self.assertEqual(cleaned.loc[1, "customer_rating"], 5.0)
        self.assertEqual(sum(report["missing_values_after"].values()), 0)

        outliers = investigate_outliers(cleaned)
        self.assertIn("revenue", outliers)
        self.assertIn("iqr_outlier_count", outliers["revenue"])

    def test_full_5000_pipeline_analysis_api_and_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            raw_csv = tmp / "ecommerce_sales_analytics.csv"
            processed_csv = tmp / "cleaned_ecommerce_sales.csv"
            reports_dir = tmp / "reports"

            _create_sample_5000_csv(raw_csv)

            # Milestone 1 inspection
            m1 = inspect_dataset(raw_csv)
            self.assertEqual(m1["row_count"], 5000)
            self.assertEqual(m1["column_count"], 12)
            self.assertEqual(len(m1["sample_preview"]), 10)
            self.assertEqual(len(m1["column_metadata"]), 12)

            # Milestone 3 pipeline
            enriched, summary = run_preprocessing_pipeline(raw_csv, processed_csv)
            self.assertEqual(len(enriched), 5000)
            self.assertEqual(summary["cleaning_report"]["columns_retained"], 12)
            self.assertIn("revenue_zscore", enriched.columns)
            self.assertIn("is_weekend", enriched.columns)

            # Milestone 4 domain modules & consolidated EDA
            sales_out = analyze_sales(enriched)
            self.assertEqual(sales_out["kpis"]["total_orders"], 5000)
            self.assertIn("discount_summary", sales_out)
            self.assertGreater(analyze_customers(enriched)["summary"]["unique_customers"], 0)
            self.assertEqual(len(analyze_products(enriched)["categories"]), 5)
            self.assertEqual(len(analyze_regions(enriched)["regions"]), 4)
            self.assertEqual(len(analyze_delivery(enriched)["speed_tiers"]), 4)
            eda_out = run_full_eda(enriched)
            self.assertIn("discount_and_payment_analysis", eda_out)

            # Flask API integration
            clear_dataset_cache()
            app = create_app(
                {
                    "TESTING": True,
                    "RAW_CSV_PATH": raw_csv,
                    "PROCESSED_CSV_PATH": processed_csv,
                    "REPORTS_DIR": reports_dir,
                }
            )
            client = app.test_client()

            with client.get("/") as res:
                self.assertEqual(res.status_code, 200)
                self.assertIn(b"monthlyTrendChart", res.data)
                self.assertIn(b"generate-reports-btn", res.data)
            for asset in ("/css/style.css", "/js/filters.js", "/js/charts.js", "/js/dashboard.js"):
                with client.get(asset) as asset_res:
                    self.assertEqual(asset_res.status_code, 200)
            self.assertEqual(client.get("/api/health").status_code, 200)
            self.assertEqual(len(client.get("/api/schema").get_json()["column_metadata"]), 12)

            prep = client.get("/api/preprocessing").get_json()
            self.assertTrue(prep["dataset_ready"])
            self.assertEqual(prep["row_count"], 5000)
            self.assertIn("revenue", prep["outlier_investigation"])

            eda_res = client.get("/api/eda")
            self.assertEqual(eda_res.status_code, 200)
            self.assertIn("discount_and_payment_analysis", eda_res.get_json()["data"])

            dash = client.get("/api/dashboard").get_json()
            self.assertEqual(dash["record_summary"]["total_records"], 5000)
            self.assertEqual(len(dash["sample_preview"]), 10)
            self.assertEqual(str(dash["sample_preview"][0]["order_id"]), "10001")

            # Validate dashboard KPIs directly against raw Pandas aggregations
            kpis = dash["sales"]["kpis"]
            self.assertAlmostEqual(kpis["total_revenue"], round(float(enriched["revenue"].sum()), 2), places=2)
            self.assertEqual(kpis["total_units_sold"], int(enriched["quantity"].sum()))
            self.assertEqual(kpis["unique_customers"], int(enriched["customer_id"].nunique()))
            self.assertAlmostEqual(
                kpis["average_order_value"],
                round(float(enriched["revenue"].mean()), 2),
                places=2,
            )

            # Validate filtered dashboard math
            beauty_south = enriched[
                (enriched["product_category"] == "Beauty") & (enriched["region"] == "South")
            ]
            filtered_dash = client.get("/api/dashboard?category=Beauty&region=South").get_json()
            self.assertEqual(filtered_dash["record_summary"]["filtered_records"], len(beauty_south))
            self.assertAlmostEqual(
                filtered_dash["sales"]["kpis"]["total_revenue"],
                round(float(beauty_south["revenue"].sum()), 2),
                places=2,
            )

            export_res = client.get("/api/export?category=Beauty")
            self.assertEqual(export_res.status_code, 200)
            exported_df = pd.read_csv(io.BytesIO(export_res.data))
            self.assertEqual(tuple(exported_df.columns), REQUIRED_COLUMNS)
            self.assertTrue((exported_df["product_category"] == "Beauty").all())

            # Report & 5 PNG chart generation
            rep_res = client.post("/api/reports/generate")
            self.assertEqual(rep_res.status_code, 200)
            outputs = rep_res.get_json()["outputs"]
            self.assertTrue(Path(outputs["analysis_report"]).exists())
            self.assertTrue(Path(outputs["business_insights"]).exists())
            self.assertEqual(len(outputs["charts"]), 5)
            for chart_path in outputs["charts"].values():
                self.assertTrue(Path(chart_path).exists())
            self.assertIn(
                "Actionable Recommendations",
                Path(outputs["business_insights"]).read_text(encoding="utf-8"),
            )

            # Direct generate_reports call smoke check
            direct = generate_reports(enriched, reports_dir=reports_dir)
            self.assertTrue(Path(direct["analysis_report"]).exists())


if __name__ == "__main__":
    unittest.main()
