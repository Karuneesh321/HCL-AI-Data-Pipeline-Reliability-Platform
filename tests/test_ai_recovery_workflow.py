
import pytest

from src.recovery.recovery_workflow import RecoveryWorkflow


@pytest.fixture
def incident():
    return {
        "incident_id": "INC-AI-001",
        "run_id": "RUN-AI-001",
        "incident_type": "DUPLICATE_BATCH",
        "pipeline_status": "FAILED",
        "affected_records": 20,
        "business_impact_amount": 5000.0,
        "pipeline_criticality": 4,
        "evidence": ["duplicate_order_ids"],
    }


@pytest.fixture
def diagnosis():
    return {
        "incident_id": "INC-AI-001",
        "summary": "Duplicate batch detected.",
        "evidence_refs": ["duplicate_order_ids"],
        "likely_cause": "Possible non-idempotent batch retry.",
        "recommended_actions": [
            "Identify duplicate keys and prepare a deduplication plan."
        ],
        "risks": ["Legitimate records could be removed."],
        "confidence": "HIGH",
        "next_diagnostic_checks": ["Inspect retry history."],
        "diagnosis_mode": "DETERMINISTIC_FALLBACK",
        "requires_human_approval": True,
        "fallback_reason": "AI_DISABLED",
    }


def test_ai_recovery_creates_pending_approval(
    tmp_path, incident, diagnosis
):
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    result = workflow.prepare_ai_recovery(
        incident, diagnosis, "Ankit"
    )

    assert result["status"] == "PENDING_HUMAN_REVIEW"
    assert result["requires_human_approval"] is True
    assert result["approval_index"] == 0

    record = workflow.approval_manager.approval_records[0]
    assert record["status"] == "PENDING"


def test_ai_recovery_does_not_auto_approve(
    tmp_path, incident, diagnosis
):
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    result = workflow.prepare_ai_recovery(
        incident, diagnosis, "Ankit"
    )

    assert not workflow.approval_manager.is_approved(
        result["approval_index"]
    )


def test_ai_recovery_creates_audit_history(
    tmp_path, incident, diagnosis
):
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    workflow.prepare_ai_recovery(
        incident, diagnosis, "Ankit"
    )

    history = workflow.audit_logger.get_incident_history(
        incident["incident_id"]
    )

    assert len(history) == 2
    assert history[0]["action_type"] == "AI_DIAGNOSIS_RECEIVED"
    assert history[1]["action_type"] == "APPROVAL_REQUEST"


def test_human_can_approve_ai_recovery(
    tmp_path, incident, diagnosis
):
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    result = workflow.prepare_ai_recovery(
        incident, diagnosis, "Ankit"
    )

    workflow.approve_request(
        result["approval_index"],
        "Team Leader",
    )

    assert workflow.approval_manager.is_approved(
        result["approval_index"]
    )


def test_invalid_ai_diagnosis_is_rejected(
    tmp_path, incident, diagnosis
):
    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    diagnosis["requires_human_approval"] = False

    with pytest.raises(PermissionError):
        workflow.prepare_ai_recovery(
            incident, diagnosis, "Ankit"
        )
