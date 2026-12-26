from src.ai_diagnosis.safety_validator import validate_safety
from src.ai_diagnosis.models import (
    IncidentInput,
    DiagnosisResult,
)
from src.ai_diagnosis.fallback import generate_fallback
from src.ai_diagnosis.gemini_client import GeminiDiagnosisClient
from src.ai_diagnosis.response_validator import validate_response


def diagnose_incident(
    incident: dict | IncidentInput,
    use_ai: bool = True,
    client=None,
) -> dict:

    if not isinstance(incident, IncidentInput):
        incident = IncidentInput.model_validate(incident)

    if not use_ai:
        result = generate_fallback(incident)
        output = result.model_dump(mode="json")
        output["fallback_reason"] = "AI_DISABLED"
        return output

    try:
        ai_client = (
            client if client is not None
            else GeminiDiagnosisClient()
        )

        raw_response = ai_client.diagnose(incident)

        validated = validate_response(
            raw_response, incident
        )

        validate_safety(validated)

        result = DiagnosisResult(
            **validated.model_dump(),
            diagnosis_mode="GEMINI",
            requires_human_approval=True
        )

        output = result.model_dump(mode="json")
        output["fallback_reason"] = None

        return output

    except Exception as exc:
        result = generate_fallback(incident)

        output = result.model_dump(mode="json")
        output["fallback_reason"] = type(exc).__name__

        return output
