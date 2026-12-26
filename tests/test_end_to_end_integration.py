from pathlib import Path

import pandas as pd
import pytest

from src.ai_diagnosis import diagnose_incident
from src.ingestion import load_inputs
from src.observability.monitor import build_observability_report
from src.recovery.recovery_planner import generate_recovery_plan
from src.recovery.recovery_workflow import RecoveryWorkflow
from src.reliability import detect_incidents


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


def _raw_snapshot():
    return {
        path.name: path.read_bytes()
        for path in RAW_DIR.iterdir()
        if path.is_file()
    }


def _incident_and_diagnosis(incident_type):
    bundle = load_inputs(RAW_DIR)
    incidents = detect_incidents(bundle)
    incident = next(
        item for item in incidents
        if item["incident_type"] == incident_type
    )
    diagnosis = diagnose_incident(incident, use_ai=False)
    return incident, diagnosis


def test_pipeline_detects_diagnoses_and_plans_all_six_incidents(tmp_path):
    bundle = load_inputs(RAW_DIR)
    report = build_observability_report(bundle)
    assert len(report["run_reports"]) == 6

    incidents = detect_incidents(bundle)
    expected_types = {
        "PARTIAL_LOAD",
        "DUPLICATE_BATCH",
        "PAYMENT_MISMATCH",
        "SCHEMA_DRIFT",
        "LATE_ARRIVING_DATA",
        "DATA_QUALITY_BREACH",
    }
    assert {item["incident_type"] for item in incidents} == expected_types

    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "outputs",
        db_path=tmp_path / "audit.sqlite3",
    )
    for incident in incidents:
        diagnosis = diagnose_incident(incident, use_ai=False)
        assert diagnosis["incident_id"] == incident["incident_id"]
        assert diagnosis["requires_human_approval"] is True
        assert diagnosis["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"

        prepared = workflow.prepare_ai_recovery(
            incident, diagnosis, requested_by="integration-test"
        )
        assert prepared["recovery_plan"]["status"] == "PENDING_REVIEW"
        assert prepared["status"] == "PENDING_HUMAN_REVIEW"
        assert prepared["requires_human_approval"] is True
        assert not workflow.approval_manager.is_approved(
            prepared["approval_index"]
        )


@pytest.mark.parametrize(
    "input_type, expected_type",
    [
        ("PAYMENT_RECONCILIATION_MISMATCH", "PAYMENT_MISMATCH"),
        ("DQ_THRESHOLD_BREACH", "DATA_QUALITY_BREACH"),
    ],
)
def test_recovery_planner_accepts_legacy_incident_aliases(
    input_type, expected_type
):
    incident = {
        "incident_id": "INC-ALIAS",
        "run_id": "RUN-ALIAS",
        "incident_type": input_type,
        "pipeline_status": "WARNING",
        "affected_records": 1,
        "business_impact_amount": 0.0,
        "pipeline_criticality": 3,
        "evidence": [{"evidence_id": "EV-ALIAS"}],
    }
    assert generate_recovery_plan(incident)["incident_type"] == expected_type


def test_approved_duplicate_simulation_is_verified_and_audited(tmp_path):
    raw_before = _raw_snapshot()
    incident, diagnosis = _incident_and_diagnosis("DUPLICATE_BATCH")
    source = RAW_DIR / "orders_batch.csv"
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "recovery",
        db_path=tmp_path / "audit.sqlite3",
    )
    prepared = workflow.prepare_ai_recovery(incident, diagnosis, "tester")
    approval_index = prepared["approval_index"]

    with pytest.raises(PermissionError, match="approval"):
        workflow.run_deduplication(approval_index, source)

    workflow.approve_request(approval_index, "reviewer")
    simulation = workflow.run_deduplication(approval_index, source)
    verification = workflow.verify_recovery(
        approval_index, simulation, "DEDUPLICATION"
    )

    assert verification["status"] == "PASSED"
    clean = pd.read_csv(simulation["clean_output"])
    assert clean["order_id"].duplicated().sum() == 0
    history = workflow.audit_logger.get_incident_history(incident["incident_id"])
    assert [event["action_type"] for event in history] == [
        "AI_DIAGNOSIS_RECEIVED",
        "APPROVAL_REQUEST",
        "HUMAN_APPROVAL",
        "DEDUPLICATION_SIMULATION",
        "RECOVERY_VERIFICATION",
    ]
    assert _raw_snapshot() == raw_before


def test_approved_quarantine_independently_verifies_clean_output(tmp_path):
    raw_before = _raw_snapshot()
    incident, diagnosis = _incident_and_diagnosis("DATA_QUALITY_BREACH")
    source = RAW_DIR / "orders_batch.csv"
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "recovery",
        db_path=tmp_path / "audit.sqlite3",
    )
    prepared = workflow.prepare_ai_recovery(incident, diagnosis, "tester")
    workflow.approve_request(prepared["approval_index"], "reviewer")

    simulation = workflow.run_quarantine(prepared["approval_index"], source)
    verification = workflow.verify_recovery(
        prepared["approval_index"], simulation, "QUARANTINE"
    )

    clean = pd.read_csv(simulation["clean_output"])
    quantity = pd.to_numeric(clean["quantity"], errors="coerce")
    unit_price = pd.to_numeric(clean["unit_price"], errors="coerce")
    order_date = pd.to_datetime(clean["order_date"], errors="coerce", utc=True)
    invalid_clean = (
        clean["order_id"].isna()
        | clean["customer_id"].isna()
        | clean["product_id"].isna()
        | quantity.isna()
        | (quantity <= 0)
        | unit_price.isna()
        | (unit_price < 0)
        | order_date.isna()
    )

    assert simulation["records_before"] == (
        simulation["records_after"] + simulation["records_quarantined"]
    )
    assert simulation["invalid_records_remaining"] == int(invalid_clean.sum()) == 0
    assert verification["status"] == "PASSED"
    assert pd.read_csv(simulation["quarantine_output"]).shape[0] == simulation[
        "records_quarantined"
    ]
    history = workflow.audit_logger.get_incident_history(incident["incident_id"])
    assert any(event["action_type"] == "QUARANTINE_SIMULATION" for event in history)
    assert any(event["action_type"] == "RECOVERY_VERIFICATION" for event in history)
    assert _raw_snapshot() == raw_before


def test_rejected_approval_never_runs_recovery(tmp_path):
    raw_before = _raw_snapshot()
    incident, diagnosis = _incident_and_diagnosis("DUPLICATE_BATCH")
    source = RAW_DIR / "orders_batch.csv"
    output_dir = tmp_path / "recovery"
    workflow = RecoveryWorkflow(
        output_dir=output_dir,
        db_path=tmp_path / "audit.sqlite3",
    )
    prepared = workflow.prepare_ai_recovery(incident, diagnosis, "tester")
    approval_index = prepared["approval_index"]
    workflow.reject_request(approval_index, "reviewer", "Rejected in test")

    with pytest.raises(PermissionError, match="approval"):
        workflow.run_deduplication(approval_index, source)

    assert list(output_dir.iterdir()) == []
    history = workflow.audit_logger.get_incident_history(incident["incident_id"])
    assert history[-1]["status"] == "REJECTED"
    assert history[-1]["details"]["reason"] == "Rejected in test"
    assert not any(
        event["action_type"].endswith("_SIMULATION") for event in history
    )
    assert _raw_snapshot() == raw_before
