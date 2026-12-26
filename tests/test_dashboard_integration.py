from pathlib import Path

import pytest

from dashboard.integration import build_dashboard_context
from src.ai_diagnosis import diagnose_incident
from src.recovery.recovery_workflow import RecoveryWorkflow
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
EXPECTED_TYPES = {
    "PARTIAL_LOAD",
    "DUPLICATE_BATCH",
    "PAYMENT_MISMATCH",
    "SCHEMA_DRIFT",
    "LATE_ARRIVING_DATA",
    "DATA_QUALITY_BREACH",
}


def raw_snapshot():
    return {
        path.name: path.read_bytes()
        for path in RAW_DIR.iterdir()
        if path.is_file()
    }


def test_dashboard_context_uses_deterministic_detector_and_prioritizer():
    before = raw_snapshot()
    context = build_dashboard_context(RAW_DIR)

    assert context["incident_source"].startswith("Deterministic live detection")
    assert set(context["incidents"]["incident_type"]) == EXPECTED_TYPES
    assert {"severity", "priority_score", "priority_rank", "evidence"}.issubset(
        context["incidents"].columns
    )
    assert context["observability"]["run_summary"]["total_runs"] == 6
    assert raw_snapshot() == before


def test_dashboard_diagnosis_supports_deterministic_fallback():
    context = build_dashboard_context(RAW_DIR)
    incident = context["incidents"].loc[
        context["incidents"]["incident_type"] == "DUPLICATE_BATCH"
    ].iloc[0].to_dict()

    diagnosis = diagnose_incident(incident, use_ai=False)

    assert diagnosis["incident_id"] == incident["incident_id"]
    assert diagnosis["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"
    assert diagnosis["fallback_reason"] == "AI_DISABLED"
    assert diagnosis["requires_human_approval"] is True
    assert diagnosis["evidence_refs"]


def test_dashboard_rejected_approval_blocks_simulation_and_preserves_raw(tmp_path):
    before = raw_snapshot()
    context = build_dashboard_context(RAW_DIR)
    incident = context["incidents"].loc[
        context["incidents"]["incident_type"] == "DUPLICATE_BATCH"
    ].iloc[0].to_dict()
    diagnosis = diagnose_incident(incident, use_ai=False)
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "simulation-output",
        db_path=tmp_path / "audit.sqlite3",
    )
    prepared = workflow.prepare_ai_recovery(incident, diagnosis, "dashboard-test")
    approval_index = prepared["approval_index"]
    workflow.reject_request(approval_index, "reviewer", "Not approved")

    with pytest.raises(PermissionError, match="approval"):
        workflow.run_deduplication(
            approval_index, RAW_DIR / "orders_batch.csv"
        )

    assert list((tmp_path / "simulation-output").iterdir()) == []
    assert raw_snapshot() == before


def test_streamlit_dashboard_startup_and_navigation():
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=30)
    app.run()
    assert not app.exception

    navigation = app.radio[0]
    for page in (
        "Pipeline Monitor",
        "Incident Center",
        "AI Diagnosis",
        "Recovery Center",
        "Audit History",
        "Input Package",
        "Overview",
    ):
        navigation.set_value(page).run()
        assert not app.exception, f"Dashboard raised an exception on {page}"
