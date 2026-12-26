from pathlib import Path

import pandas as pd
import pytest

from src.ingestion import InputPackageError, compare_columns, load_inputs
from src.severity import classify_severity, prioritize_incidents

ROOT = Path(__file__).resolve().parents[1]


def test_all_eight_input_files_load():
    bundle = load_inputs(ROOT / "data" / "raw")
    assert bundle["ingestion_report"]["files_loaded"] == 8
    assert len(bundle["orders_batch"]) >= 500
    assert len(bundle["payments_batch"]) >= 300
    assert bundle["ingestion_report"]["raw_files_modified"] is False


def test_synthetic_scenarios_are_present():
    bundle = load_inputs(ROOT / "data" / "raw")
    orders = bundle["orders_batch"]
    payments = bundle["payments_batch"]
    assert orders["order_id"].duplicated().sum() == 20
    assert (orders["quantity"] < 0).sum() == 12
    assert orders["customer_id"].isna().sum() + orders["customer_id"].eq("").sum() >= 8
    assert payments["order_id"].duplicated().sum() >= 8


def test_compare_columns_reports_schema_difference():
    result = compare_columns(["order_id", "unit_cost"], ["order_id", "unit_price"])
    assert result == {"added_columns": ["unit_cost"], "missing_columns": ["unit_price"]}


def test_missing_required_input_column_raises(tmp_path):
    # Copy the package and deliberately damage only the temporary test copy.
    source = ROOT / "data" / "raw"
    for file in source.iterdir():
        (tmp_path / file.name).write_bytes(file.read_bytes())
    orders = pd.read_csv(tmp_path / "orders_batch.csv").drop(columns=["unit_price"])
    orders.to_csv(tmp_path / "orders_batch.csv", index=False)
    with pytest.raises(InputPackageError, match="unit_price"):
        load_inputs(tmp_path)


def test_severity_classification_is_deterministic():
    severity, reason = classify_severity({
        "pipeline_status": "FAILED",
        "affected_records": 180,
        "business_impact_amount": 18500,
    })
    assert severity == "CRITICAL"
    assert "critical" in reason.lower()


def test_prioritization_ranks_high_impact_first():
    incidents = pd.DataFrame([
        {"incident_id": "INC-LOW", "pipeline_status": "WARNING", "affected_records": 2, "business_impact_amount": 100, "pipeline_criticality": 1},
        {"incident_id": "INC-HIGH", "pipeline_status": "FAILED", "affected_records": 180, "business_impact_amount": 18500, "pipeline_criticality": 5},
    ])
    ranked = prioritize_incidents(incidents)
    assert ranked.iloc[0]["incident_id"] == "INC-HIGH"
    assert ranked.iloc[0]["priority_rank"] == 1
    assert ranked.iloc[0]["priority_score"] > ranked.iloc[1]["priority_score"]
