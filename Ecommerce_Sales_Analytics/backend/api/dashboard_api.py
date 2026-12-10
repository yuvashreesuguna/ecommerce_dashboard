"""REST API endpoints for dataset status, preprocessing, filtering, and analytics."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pandas as pd
from flask import Blueprint, Response, current_app, jsonify, request

from backend.analysis import (
    analyze_customers,
    analyze_delivery,
    analyze_products,
    analyze_regions,
    analyze_sales,
    generate_reports,
    run_full_eda,
)
from backend.config import (
    PROCESSED_CSV_PATH,
    RAW_CSV_PATH,
    REPORTS_DIR,
    REQUIRED_COLUMNS,
    SAMPLE_PREVIEW_ROWS,
)
from backend.preprocessing import (
    COLUMN_METADATA,
    ENGINEERED_FEATURES,
    add_analytical_features,
    get_sample_preview,
    investigate_outliers,
    load_processed_dataset,
    run_preprocessing_pipeline,
)

dashboard_bp = Blueprint("dashboard_api", __name__, url_prefix="/api")

_DATASET_CACHE: dict[str, Any] = {
    "mtime": None,
    "df": None,
    "last_pipeline_summary": None,
}


def clear_dataset_cache() -> None:
    """Reset the in-memory cached DataFrame."""
    _DATASET_CACHE["mtime"] = None
    _DATASET_CACHE["df"] = None
    _DATASET_CACHE["last_pipeline_summary"] = None


def _get_raw_path() -> Path:
    return Path(current_app.config.get("RAW_CSV_PATH", RAW_CSV_PATH))


def _get_processed_path() -> Path:
    return Path(current_app.config.get("PROCESSED_CSV_PATH", PROCESSED_CSV_PATH))


def _load_active_dataset() -> tuple[pd.DataFrame | None, dict[str, Any]]:
    """Load the enriched dataset from processed CSV, running preprocessing if raw CSV exists."""
    raw_path = _get_raw_path()
    processed_path = _get_processed_path()

    # Auto-process if raw CSV exists and processed CSV is missing or stale
    if raw_path.exists():
        raw_mtime = raw_path.stat().st_mtime
        proc_mtime = processed_path.stat().st_mtime if processed_path.exists() else -1.0
        if not processed_path.exists() or raw_mtime > proc_mtime:
            enriched_df, summary = run_preprocessing_pipeline(raw_path, processed_path)
            _DATASET_CACHE["mtime"] = processed_path.stat().st_mtime
            _DATASET_CACHE["df"] = enriched_df
            _DATASET_CACHE["last_pipeline_summary"] = summary
            return enriched_df, {"dataset_ready": True, "source": "pipeline_run"}

    if not processed_path.exists():
        return None, {
            "dataset_ready": False,
            "message": (
                "No dataset found. Add 'ecommerce_sales_analytics.csv' to "
                "dataset/raw/ or upload a CSV file from the dashboard."
            ),
            "expected_raw_path": str(raw_path),
            "expected_processed_path": str(processed_path),
        }

    current_mtime = processed_path.stat().st_mtime
    if _DATASET_CACHE["df"] is not None and _DATASET_CACHE["mtime"] == current_mtime:
        return _DATASET_CACHE["df"], {"dataset_ready": True, "source": "cache"}

    cleaned_df = load_processed_dataset(processed_path)
    enriched_df = add_analytical_features(cleaned_df)
    _DATASET_CACHE["mtime"] = current_mtime
    _DATASET_CACHE["df"] = enriched_df
    return enriched_df, {"dataset_ready": True, "source": "processed_csv"}


def _apply_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Filter dataset by query parameters without mutating the cached DataFrame."""
    filtered = df
    category = request.args.get("category", "").strip()
    region = request.args.get("region", "").strip()
    payment_method = request.args.get("payment_method", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    if category and category.lower() != "all":
        filtered = filtered[filtered["product_category"] == category]
    if region and region.lower() != "all":
        filtered = filtered[filtered["region"] == region]
    if payment_method and payment_method.lower() != "all":
        filtered = filtered[filtered["payment_method"] == payment_method]
    if start_date:
        start_ts = pd.to_datetime(start_date, errors="coerce")
        if pd.notnull(start_ts):
            filtered = filtered[filtered["order_date"] >= start_ts]
    if end_date:
        end_ts = pd.to_datetime(end_date, errors="coerce")
        if pd.notnull(end_ts):
            filtered = filtered[filtered["order_date"] <= end_ts]

    applied = {
        "category": category or "All",
        "region": region or "All",
        "payment_method": payment_method or "All",
        "start_date": start_date or None,
        "end_date": end_date or None,
    }
    return filtered, applied


@dashboard_bp.get("/health")
def health_check() -> tuple[Response, int]:
    """Lightweight service health endpoint."""
    return jsonify({"status": "ok", "service": "ecommerce-sales-analytics"}), 200


@dashboard_bp.get("/schema")
def get_schema() -> tuple[Response, int]:
    """Return Milestone 1 schema documentation: all 12 columns, types, and business meaning."""
    df, meta = _load_active_dataset()
    observed_dtypes = (
        {col: str(df[col].dtype) for col in REQUIRED_COLUMNS if col in df.columns}
        if df is not None
        else {}
    )
    return (
        jsonify(
            {
                "dataset_ready": bool(meta.get("dataset_ready")),
                "column_count": len(REQUIRED_COLUMNS),
                "columns": list(REQUIRED_COLUMNS),
                "observed_dtypes": observed_dtypes,
                "column_metadata": list(COLUMN_METADATA),
            }
        ),
        200,
    )


@dashboard_bp.get("/preprocessing")
def get_preprocessing_audit() -> tuple[Response, int]:
    """Return Milestone 3 preprocessing summary, outlier investigation, and engineered features."""
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"dataset_ready": False, "message": meta.get("message")}), 200

    summary = _DATASET_CACHE.get("last_pipeline_summary") or {}
    return (
        jsonify(
            {
                "dataset_ready": True,
                "row_count": int(len(df)),
                "retained_columns": list(REQUIRED_COLUMNS),
                "engineered_features": list(ENGINEERED_FEATURES),
                "cleaning_report": summary.get("cleaning_report"),
                "outlier_investigation": summary.get("outlier_investigation")
                or investigate_outliers(df[list(REQUIRED_COLUMNS)]),
            }
        ),
        200,
    )


@dashboard_bp.get("/status")
def dataset_status() -> tuple[Response, int]:
    """Return raw/processed CSV availability, row counts, and 12-column schema info."""
    raw_path = _get_raw_path()
    processed_path = _get_processed_path()

    df, meta = _load_active_dataset()
    status_payload: dict[str, Any] = {
        "dataset_ready": bool(meta.get("dataset_ready")),
        "raw_csv_exists": raw_path.exists(),
        "processed_csv_exists": processed_path.exists(),
        "raw_csv_path": str(raw_path),
        "processed_csv_path": str(processed_path),
        "required_columns": list(REQUIRED_COLUMNS),
        "required_column_count": len(REQUIRED_COLUMNS),
        "sample_preview_rows": SAMPLE_PREVIEW_ROWS,
        "total_records": int(len(df)) if df is not None else 0,
        "last_pipeline_summary": _DATASET_CACHE.get("last_pipeline_summary"),
    }
    if not status_payload["dataset_ready"]:
        status_payload["message"] = meta.get("message")
    return jsonify(status_payload), 200


@dashboard_bp.post("/pipeline/run")
def trigger_pipeline() -> tuple[Response, int]:
    """Run the preprocessing pipeline on the raw CSV in dataset/raw/."""
    raw_path = _get_raw_path()
    processed_path = _get_processed_path()
    if not raw_path.exists():
        return (
            jsonify(
                {
                    "error": "Raw dataset not found.",
                    "expected_path": str(raw_path),
                }
            ),
            404,
        )

    try:
        enriched_df, summary = run_preprocessing_pipeline(raw_path, processed_path)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    _DATASET_CACHE["mtime"] = processed_path.stat().st_mtime
    _DATASET_CACHE["df"] = enriched_df
    _DATASET_CACHE["last_pipeline_summary"] = summary
    return jsonify({"status": "completed", "summary": summary}), 200


@dashboard_bp.post("/upload")
def upload_dataset() -> tuple[Response, int]:
    """Accept a CSV upload, store it in dataset/raw/, and run the full preprocessing pipeline."""
    if "file" not in request.files:
        return jsonify({"error": "No file field provided in multipart form data."}), 400

    uploaded = request.files["file"]
    if not uploaded or not uploaded.filename:
        return jsonify({"error": "Empty filename."}), 400
    if not uploaded.filename.lower().endswith(".csv"):
        return jsonify({"error": "Only .csv files are supported."}), 400

    raw_path = _get_raw_path()
    processed_path = _get_processed_path()
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    uploaded.save(raw_path)

    try:
        enriched_df, summary = run_preprocessing_pipeline(raw_path, processed_path)
    except Exception as exc:
        if raw_path.exists():
            raw_path.unlink(missing_ok=True)
        return jsonify({"error": f"Dataset validation failed: {exc}"}), 400

    _DATASET_CACHE["mtime"] = processed_path.stat().st_mtime
    _DATASET_CACHE["df"] = enriched_df
    _DATASET_CACHE["last_pipeline_summary"] = summary

    preview_df = enriched_df[list(REQUIRED_COLUMNS)]
    return (
        jsonify(
            {
                "status": "uploaded_and_processed",
                "total_records": int(len(enriched_df)),
                "columns_retained": len(REQUIRED_COLUMNS),
                "summary": summary,
                "sample_preview": get_sample_preview(preview_df, SAMPLE_PREVIEW_ROWS),
            }
        ),
        200,
    )


@dashboard_bp.get("/filters")
def get_filter_options() -> tuple[Response, int]:
    """Return available filter values derived from the complete processed dataset."""
    df, meta = _load_active_dataset()
    if df is None:
        return (
            jsonify(
                {
                    "dataset_ready": False,
                    "categories": [],
                    "regions": [],
                    "payment_methods": [],
                    "min_date": None,
                    "max_date": None,
                    "message": meta.get("message"),
                }
            ),
            200,
        )

    valid_dates = df["order_date"].dropna()
    return (
        jsonify(
            {
                "dataset_ready": True,
                "categories": sorted(df["product_category"].dropna().unique().tolist()),
                "regions": sorted(df["region"].dropna().unique().tolist()),
                "payment_methods": sorted(df["payment_method"].dropna().unique().tolist()),
                "min_date": valid_dates.min().strftime("%Y-%m-%d")
                if not valid_dates.empty
                else None,
                "max_date": valid_dates.max().strftime("%Y-%m-%d")
                if not valid_dates.empty
                else None,
            }
        ),
        200,
    )


@dashboard_bp.get("/dashboard")
def get_dashboard() -> tuple[Response, int]:
    """Return complete analytics across all records plus a 10-row sample preview."""
    df, meta = _load_active_dataset()
    if df is None:
        return (
            jsonify(
                {
                    "dataset_ready": False,
                    "message": meta.get("message"),
                    "expected_raw_path": meta.get("expected_raw_path"),
                    "required_columns": list(REQUIRED_COLUMNS),
                }
            ),
            200,
        )

    filtered_df, applied_filters = _apply_filters(df)
    preview_source = filtered_df[list(REQUIRED_COLUMNS)]

    payload = {
        "dataset_ready": True,
        "filters_applied": applied_filters,
        "record_summary": {
            "total_records": int(len(df)),
            "filtered_records": int(len(filtered_df)),
            "column_count": len(REQUIRED_COLUMNS),
            "columns": list(REQUIRED_COLUMNS),
            "sample_preview_count": min(SAMPLE_PREVIEW_ROWS, int(len(filtered_df))),
        },
        "sample_preview": get_sample_preview(preview_source, SAMPLE_PREVIEW_ROWS),
        "sales": analyze_sales(filtered_df),
        "customers": analyze_customers(filtered_df),
        "products": analyze_products(filtered_df),
        "regions": analyze_regions(filtered_df),
        "delivery": analyze_delivery(filtered_df),
    }
    return jsonify(payload), 200


@dashboard_bp.get("/preview")
def get_preview() -> tuple[Response, int]:
    """Return first 10 rows (all 12 columns) as a preview alongside total record count."""
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"dataset_ready": False, "message": meta.get("message")}), 200

    filtered_df, _ = _apply_filters(df)
    preview_df = filtered_df[list(REQUIRED_COLUMNS)]
    return (
        jsonify(
            {
                "dataset_ready": True,
                "total_records": int(len(df)),
                "filtered_records": int(len(filtered_df)),
                "columns": list(REQUIRED_COLUMNS),
                "sample_preview": get_sample_preview(preview_df, SAMPLE_PREVIEW_ROWS),
            }
        ),
        200,
    )


@dashboard_bp.get("/records")
def get_paginated_records() -> tuple[Response, int]:
    """Return paginated records retaining all 12 columns."""
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"dataset_ready": False, "message": meta.get("message")}), 200

    filtered_df, _ = _apply_filters(df)
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", default=25, type=int)))
    total = int(len(filtered_df))
    start = (page - 1) * per_page
    end = start + per_page

    page_df = filtered_df[list(REQUIRED_COLUMNS)].iloc[start:end].copy()
    if "order_date" in page_df.columns and pd.api.types.is_datetime64_any_dtype(
        page_df["order_date"]
    ):
        page_df["order_date"] = page_df["order_date"].dt.strftime("%Y-%m-%d")

    records = page_df.where(pd.notnull(page_df), None).to_dict(orient="records")
    return (
        jsonify(
            {
                "dataset_ready": True,
                "page": page,
                "per_page": per_page,
                "total_records": total,
                "total_pages": (total + per_page - 1) // per_page if total else 0,
                "columns": list(REQUIRED_COLUMNS),
                "records": records,
            }
        ),
        200,
    )


@dashboard_bp.get("/export")
def export_filtered_csv() -> Response:
    """Download the filtered 12-column cleaned dataset as CSV."""
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"error": meta.get("message")}), 404  # type: ignore[return-value]

    filtered_df, _ = _apply_filters(df)
    export_df = filtered_df[list(REQUIRED_COLUMNS)].copy()
    if "order_date" in export_df.columns and pd.api.types.is_datetime64_any_dtype(
        export_df["order_date"]
    ):
        export_df["order_date"] = export_df["order_date"].dt.strftime("%Y-%m-%d")

    buf = io.StringIO()
    export_df.to_csv(buf, index=False)
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=cleaned_ecommerce_sales_filtered.csv"
        },
    )


def _domain_endpoint(analyzer_fn: Any) -> tuple[Response, int]:
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"dataset_ready": False, "message": meta.get("message")}), 200
    filtered_df, applied = _apply_filters(df)
    return (
        jsonify(
            {
                "dataset_ready": True,
                "filters_applied": applied,
                "filtered_records": int(len(filtered_df)),
                "data": analyzer_fn(filtered_df),
            }
        ),
        200,
    )


@dashboard_bp.post("/reports/generate")
def generate_reports_endpoint() -> tuple[Response, int]:
    """Generate Markdown reports and PNG charts from the currently loaded dataset."""
    df, meta = _load_active_dataset()
    if df is None:
        return jsonify({"error": meta.get("message")}), 404
    reports_dir = Path(current_app.config.get("REPORTS_DIR", REPORTS_DIR))
    generated = generate_reports(df, reports_dir=reports_dir)
    return jsonify({"status": "generated", "outputs": generated}), 200


@dashboard_bp.get("/eda")
def get_full_eda() -> tuple[Response, int]:
    """Return all 6 Milestone 4 EDA dimensions in one structured payload."""
    return _domain_endpoint(run_full_eda)


@dashboard_bp.get("/sales")
def get_sales_analysis() -> tuple[Response, int]:
    return _domain_endpoint(analyze_sales)


@dashboard_bp.get("/customers")
def get_customer_analysis() -> tuple[Response, int]:
    return _domain_endpoint(analyze_customers)


@dashboard_bp.get("/products")
def get_product_analysis() -> tuple[Response, int]:
    return _domain_endpoint(analyze_products)


@dashboard_bp.get("/regions")
def get_regional_analysis() -> tuple[Response, int]:
    return _domain_endpoint(analyze_regions)


@dashboard_bp.get("/delivery")
def get_delivery_analysis() -> tuple[Response, int]:
    return _domain_endpoint(analyze_delivery)
