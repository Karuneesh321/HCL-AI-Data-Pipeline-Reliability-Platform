
import pytest

from src.recovery.ai_recovery_adapter import AIRecoveryAdapter


@pytest.fixture
def incident():
    return {
        "incident_id": "INC001",
        "run_id": "RUN001",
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
        "incident_id": "INC001",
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


def test_prepare_recovery_success(incident, diagnosis):
    adapter = AIRecoveryAdapter()

    result = adapter.prepare_recovery(incident, diagnosis)

    assert result["incident_id"] == "INC001"
    assert result["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"
    assert result["requires_human_approval"] is True
    assert result["status"] == "PENDING_HUMAN_REVIEW"
    assert len(result["recovery_plan"]["actions"]) == 2


def test_original_incident_remains_unchanged(incident, diagnosis):
    adapter = AIRecoveryAdapter()
    original = incident.copy()

    adapter.prepare_recovery(incident, diagnosis)

    assert incident == original
    assert "ai_diagnosis" not in incident


def test_incident_id_mismatch_rejected(incident, diagnosis):
    adapter = AIRecoveryAdapter()
    diagnosis["incident_id"] = "INC999"

    with pytest.raises(ValueError):
        adapter.prepare_recovery(incident, diagnosis)


def test_human_approval_cannot_be_disabled(incident, diagnosis):
    adapter = AIRecoveryAdapter()
    diagnosis["requires_human_approval"] = False

    with pytest.raises(PermissionError):
        adapter.prepare_recovery(incident, diagnosis)


def test_missing_diagnosis_field_rejected(incident, diagnosis):
    adapter = AIRecoveryAdapter()
    del diagnosis["likely_cause"]

    with pytest.raises(ValueError):
        adapter.prepare_recovery(incident, diagnosis)


def test_invalid_diagnosis_mode_rejected(incident, diagnosis):
    adapter = AIRecoveryAdapter()
    diagnosis["diagnosis_mode"] = "UNKNOWN"

    with pytest.raises(ValueError):
        adapter.prepare_recovery(incident, diagnosis)
