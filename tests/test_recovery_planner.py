
import pytest

from src.recovery.recovery_planner import generate_recovery_plan


@pytest.fixture
def sample_incident():
    return {
        "incident_id": "INC-02",
        "run_id": "RUN-INC-02",
        "incident_type": "DUPLICATE_BATCH",
        "pipeline_status": "FAILED",
        "affected_records": 20,
        "business_impact_amount": 1500.0,
        "pipeline_criticality": 4,
        "evidence": [
            {
                "evidence_id": "EV-01",
                "source_file": "orders_batch.csv",
                "description": "Duplicate order IDs detected",
                "observed_value": 20,
                "expected_value": 0,
            }
        ],
    }


def test_duplicate_recovery_plan(sample_incident):
    result = generate_recovery_plan(sample_incident)

    assert result["incident_id"] == "INC-02"
    assert result["recovery_plan"]["status"] == "PENDING_REVIEW"
    assert len(result["recovery_plan"]["actions"]) == 2


def test_all_six_incident_types():
    incident_types = [
        "PARTIAL_LOAD",
        "DUPLICATE_BATCH",
        "PAYMENT_MISMATCH",
        "SCHEMA_DRIFT",
        "LATE_ARRIVING_DATA",
        "DATA_QUALITY_BREACH",
    ]

    for incident_type in incident_types:
        incident = {
            "incident_id": "INC-TEST",
            "run_id": "RUN-TEST",
            "incident_type": incident_type,
            "pipeline_status": "FAILED",
            "affected_records": 10,
            "business_impact_amount": 1000.0,
            "pipeline_criticality": 3,
            "evidence": [{"evidence_id": "EV-01"}],
        }

        result = generate_recovery_plan(incident)

        assert result["recovery_plan"]["actions"]


def test_missing_evidence_rejected(sample_incident):
    sample_incident["evidence"] = []

    with pytest.raises(ValueError):
        generate_recovery_plan(sample_incident)


def test_unknown_incident_rejected(sample_incident):
    sample_incident["incident_type"] = "UNKNOWN"

    with pytest.raises(ValueError):
        generate_recovery_plan(sample_incident)







@pytest.mark.parametrize(
    "input_type, expected_type",
    [
        ("PAYMENT_RECONCILIATION_MISMATCH", "PAYMENT_MISMATCH"),
        ("DQ_THRESHOLD_BREACH", "DATA_QUALITY_BREACH"),
    ],
)
def test_incident_type_aliases(input_type, expected_type):
    incident = {
        "incident_id": "INC-ALIAS",
        "run_id": "RUN-ALIAS",
        "incident_type": input_type,
        "pipeline_status": "FAILED",
        "affected_records": 10,
        "business_impact_amount": 1000.0,
        "pipeline_criticality": 3,
        "evidence": [{"evidence_id": "EV-01"}],
    }

    result = generate_recovery_plan(incident)

    assert result["recovery_plan"]["status"] == "PENDING_REVIEW"
    assert result["incident_type"] == expected_type