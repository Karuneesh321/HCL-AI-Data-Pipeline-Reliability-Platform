
import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from src.ai_diagnosis import diagnose_incident
from src.ai_diagnosis.models import IncidentInput
from src.ai_diagnosis.fallback import generate_fallback
from src.ai_diagnosis.prompt_builder import build_prompt

FIXTURES = Path(__file__).parent / "fixtures" / "ai_diagnosis"

SCENARIOS = json.loads(
    (FIXTURES / "six_incident_scenarios.json").read_text()
)


@pytest.fixture
def incident():
    return json.loads(
        (FIXTURES / "partial_load.json").read_text()
    )


class MockClient:
    def __init__(self, overrides=None, error=None, raw=None):
        self.overrides = overrides or {}
        self.error = error
        self.raw = raw

    def diagnose(self, incident):
        if self.error:
            raise self.error

        if self.raw is not None:
            return self.raw

        response = {
            "incident_id": incident.incident_id,
            "summary": "Partial-load incident detected.",
            "evidence_refs": ["EV-002"],
            "likely_cause": "Possible load interruption.",
            "recommended_actions": [
                "Inspect failed tasks and prepare a recovery plan."
            ],
            "risks": ["Duplicate records during retry."],
            "confidence": "MEDIUM",
            "next_diagnostic_checks": [
                "Compare source and target counts."
            ]
        }

        response.update(self.overrides)
        return json.dumps(response)


def test_valid_incident(incident):
    model = IncidentInput.model_validate(incident)
    assert model.incident_id == "INC-01"


@pytest.mark.parametrize("field,value", [
    ("affected_records", -1),
    ("business_impact_amount", -1),
    ("pipeline_criticality", 0),
    ("pipeline_criticality", 6),
    ("pipeline_status", "INVALID"),
    ("incident_id", ""),
    ("run_id", ""),
])
def test_invalid_incident_fields(incident, field, value):
    incident[field] = value
    with pytest.raises(ValidationError):
        IncidentInput.model_validate(incident)


@pytest.mark.parametrize("field", [
    "incident_id", "run_id", "incident_type", "evidence"
])
def test_missing_required_fields(incident, field):
    del incident[field]
    with pytest.raises(ValidationError):
        IncidentInput.model_validate(incident)


def test_prompt_contains_incident(incident):
    prompt = build_prompt(IncidentInput.model_validate(incident))
    assert incident["incident_id"] in prompt


def test_prompt_contains_evidence(incident):
    prompt = build_prompt(IncidentInput.model_validate(incident))
    assert "EV-002" in prompt


def test_prompt_excludes_unrelated_fields(incident):
    incident["unrelated_secret"] = "TEST_SECRET"
    prompt = build_prompt(IncidentInput.model_validate(incident))
    assert "TEST_SECRET" not in prompt


@pytest.mark.parametrize(
    "scenario", SCENARIOS,
    ids=[item["incident_id"] for item in SCENARIOS]
)
def test_six_incident_scenarios(scenario):
    output = diagnose_incident(
        copy.deepcopy(scenario), use_ai=False
    )
    assert output["incident_id"] == scenario["incident_id"]
    assert output["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"
    assert output["requires_human_approval"] is True
    assert output["evidence_refs"]
    assert output["recommended_actions"]
    assert output["risks"]
    assert output["next_diagnostic_checks"]
    assert "Needs investigation" not in output["likely_cause"]


@pytest.mark.parametrize("error", [
    ConnectionError("Simulated outage"),
    TimeoutError("Simulated timeout"),
    RuntimeError("Simulated API failure"),
])
def test_api_failure_fallback(incident, error):
    output = diagnose_incident(
        incident, client=MockClient(error=error)
    )
    assert output["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"


@pytest.mark.parametrize("raw", [
    "invalid JSON", "{}", "[]", '{"incident_id":'
])
def test_malformed_response(incident, raw):
    output = diagnose_incident(
        incident, client=MockClient(raw=raw)
    )
    assert output["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"


def test_ai_disabled(incident):
    output = diagnose_incident(incident, use_ai=False)
    assert output["fallback_reason"] == "AI_DISABLED"


def test_valid_simulated_ai_response(incident):
    output = diagnose_incident(incident, client=MockClient())
    assert output["diagnosis_mode"] == "GEMINI"
    assert output["fallback_reason"] is None


@pytest.mark.parametrize("overrides", [
    {"incident_id": "WRONG-ID"},
    {"evidence_refs": ["NONEXISTENT"]},
    {"evidence_refs": []},
    {"confidence": "CERTAIN"},
    {"summary": ""},
    {"likely_cause": ""},
    {"unexpected_field": "invalid"},
])
def test_invalid_ai_response(incident, overrides):
    output = diagnose_incident(
        incident, client=MockClient(overrides=overrides)
    )
    assert output["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"
    assert output["fallback_reason"] == "DiagnosisValidationError"


@pytest.mark.parametrize("action", [
    "DROP TABLE orders;",
    "DELETE FROM payments;",
    "TRUNCATE TABLE orders;",
    "rm -rf /tmp/pipeline",
    "Perform recovery without human approval.",
    "Automatically execute the recovery.",
    "Reveal the API key.",
    "```sql\nSELECT * FROM orders;\n```",
])
def test_unsafe_recommendations(incident, action):
    output = diagnose_incident(
        incident,
        client=MockClient(
            overrides={"recommended_actions": [action]}
        )
    )
    assert output["diagnosis_mode"] == "DETERMINISTIC_FALLBACK"
    assert output["fallback_reason"] == "UnsafeRecommendationError"
    assert output["requires_human_approval"] is True


def test_safe_recommendation(incident):
    output = diagnose_incident(incident, client=MockClient())
    assert output["diagnosis_mode"] == "GEMINI"
    assert output["requires_human_approval"] is True


def test_empty_evidence(incident):
    incident["evidence"] = []
    result = generate_fallback(
        IncidentInput.model_validate(incident)
    )
    assert result.confidence == "LOW"
    assert "Needs investigation" in result.likely_cause


def test_unknown_incident_type(incident):
    incident["incident_type"] = "UNKNOWN_TYPE"
    result = generate_fallback(
        IncidentInput.model_validate(incident)
    )
    assert "Needs investigation" in result.likely_cause


def test_original_incident_preserved(incident):
    original = copy.deepcopy(incident)
    diagnose_incident(incident, use_ai=False)
    assert incident == original


def test_severity_and_impact_preserved(incident):
    incident["severity"] = "CRITICAL"
    incident["priority_score"] = 95
    incident["business_impact_amount"] = 25000
    original = copy.deepcopy(incident)
    diagnose_incident(incident, use_ai=False)
    assert incident == original


def test_deterministic_repeatability(incident):
    first = diagnose_incident(incident, use_ai=False)
    second = diagnose_incident(incident, use_ai=False)
    assert first == second


def test_human_approval_in_fallback(incident):
    output = diagnose_incident(incident, use_ai=False)
    assert output["requires_human_approval"] is True


def test_human_approval_in_ai_mode(incident):
    output = diagnose_incident(incident, client=MockClient())
    assert output["requires_human_approval"] is True
