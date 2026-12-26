"""Load and normalize the Day 06 CSV/JSON input package.

The loader only reads source files. It never mutates or overwrites raw inputs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_DIR = PROJECT_ROOT / "data" / "raw"

CSV_SCHEMAS: dict[str, list[str]] = {
    "pipeline_runs": ["run_id", "pipeline_name", "start_time", "end_time", "status", "source_count", "processed_count", "rejected_count", "loaded_count"],
    "pipeline_tasks": ["run_id", "task_id", "task_name", "task_status", "duration_seconds", "rows_read", "rows_written"],
    "pipeline_logs": ["timestamp", "run_id", "stage", "severity", "error_code", "message"],
    "orders_batch": ["order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price", "discount", "source_system"],
    "payments_batch": ["payment_id", "order_id", "amount", "payment_status", "payment_time"],
    "inventory_snapshot": ["product_id", "snapshot_date", "available_quantity", "warehouse_id"],
    "data_quality_results": ["run_id", "rule_name", "checked_count", "failed_count", "status"],
}

NUMERIC_COLUMNS: dict[str, list[str]] = {
    "pipeline_runs": ["source_count", "processed_count", "rejected_count", "loaded_count"],
    "pipeline_tasks": ["duration_seconds", "rows_read", "rows_written"],
    "orders_batch": ["quantity", "unit_price", "discount"],
    "payments_batch": ["amount"],
    "inventory_snapshot": ["available_quantity"],
    "data_quality_results": ["checked_count", "failed_count"],
}
DATETIME_COLUMNS: dict[str, list[str]] = {
    "pipeline_runs": ["start_time", "end_time"],
    "pipeline_logs": ["timestamp"],
    "orders_batch": ["order_date"],
    "payments_batch": ["payment_time"],
    "inventory_snapshot": ["snapshot_date"],
}


class InputPackageError(ValueError):
    """Raised when required input files or required columns are missing."""


def _read_csv(path: Path, dataset_name: str) -> tuple[pd.DataFrame, list[str]]:
    if not path.is_file():
        raise InputPackageError(f"Missing required input file: {path.name}")
    frame = pd.read_csv(path, dtype_backend="numpy_nullable")
    expected = CSV_SCHEMAS[dataset_name]
    missing = [column for column in expected if column not in frame.columns]
    if missing:
        raise InputPackageError(
            f"{path.name} is missing required columns: {', '.join(missing)}. "
            "Preserve the original file and investigate schema drift before adapting it."
        )
    if frame.empty:
        raise InputPackageError(f"Required input file is empty: {path.name}")

    warnings: list[str] = []
    extras = [column for column in frame.columns if column not in expected]
    if extras:
        warnings.append(f"{path.name} contains unexpected columns: {', '.join(extras)}")

    # Normalize string-like identifiers without changing source files.
    for column in frame.select_dtypes(include=["string", "object"]).columns:
        frame[column] = frame[column].astype("string").str.strip()

    for column in NUMERIC_COLUMNS.get(dataset_name, []):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
        invalid_count = int(frame[column].isna().sum())
        if invalid_count:
            warnings.append(f"{path.name}.{column}: {invalid_count} value(s) could not be parsed as numeric")

    for column in DATETIME_COLUMNS.get(dataset_name, []):
        frame[column] = pd.to_datetime(frame[column], errors="coerce", utc=True)
        invalid_count = int(frame[column].isna().sum())
        if invalid_count:
            warnings.append(f"{path.name}.{column}: {invalid_count} value(s) could not be parsed as datetime")

    return frame, warnings


def load_inputs(input_dir: str | Path | None = None) -> dict[str, Any]:
    """Load all eight required input files into normalized in-memory objects.

    Returns a dictionary containing seven pandas DataFrames, the JSON config,
    and an ingestion report. No source file is written or modified.
    """
    base_dir = Path(input_dir).resolve() if input_dir else DEFAULT_INPUT_DIR
    datasets: dict[str, Any] = {}
    warnings: list[str] = []

    for dataset_name in CSV_SCHEMAS:
        frame, frame_warnings = _read_csv(base_dir / f"{dataset_name}.csv", dataset_name)
        datasets[dataset_name] = frame
        warnings.extend(frame_warnings)

    config_path = base_dir / "pipeline_config.json"
    if not config_path.is_file():
        raise InputPackageError("Missing required input file: pipeline_config.json")
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InputPackageError(f"pipeline_config.json is not valid JSON: {exc}") from exc
    if not isinstance(config, dict):
        raise InputPackageError("pipeline_config.json must contain a JSON object")

    datasets["pipeline_config"] = config
    datasets["ingestion_report"] = {
        "input_directory": str(base_dir),
        "files_loaded": len(CSV_SCHEMAS) + 1,
        "row_counts": {name: int(datasets[name].shape[0]) for name in CSV_SCHEMAS},
        "warnings": warnings,
        "raw_files_modified": False,
    }
    return datasets


def compare_columns(actual_columns: list[str], expected_columns: list[str]) -> dict[str, list[str]]:
    """Return a simple schema-drift report without modifying either schema."""
    actual = set(actual_columns)
    expected = set(expected_columns)
    return {
        "added_columns": sorted(actual - expected),
        "missing_columns": sorted(expected - actual),
    }
