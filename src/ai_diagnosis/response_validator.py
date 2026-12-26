from src.ai_diagnosis.models import (
    Evidence,
    IncidentInput,
    DiagnosisResponse,
)


class DiagnosisValidationError(ValueError):
    pass


def validate_response(
    raw_response: str,
    incident: IncidentInput,
) -> DiagnosisResponse:

    try:
        diagnosis = DiagnosisResponse.model_validate_json(
            raw_response
        )

    except Exception as exc:
        raise DiagnosisValidationError(
            "Invalid structured JSON response"
        ) from exc

    if diagnosis.incident_id != incident.incident_id:
        raise DiagnosisValidationError(
            "Incident ID mismatch"
        )

    allowed_refs = {
        item.evidence_id
        if isinstance(item, Evidence)
        else item
        for item in incident.evidence
    }

    unknown_refs = (
        set(diagnosis.evidence_refs) - allowed_refs
    )

    if unknown_refs:
        raise DiagnosisValidationError(
            "Unsupported evidence references"
        )

    if allowed_refs and not diagnosis.evidence_refs:
        raise DiagnosisValidationError(
            "Missing supporting evidence"
        )

    if not allowed_refs:
        if diagnosis.confidence != "LOW":
            raise DiagnosisValidationError(
                "Insufficient evidence for confidence"
            )

        if "needs investigation" not in (
            diagnosis.likely_cause.lower()
        ):
            raise DiagnosisValidationError(
                "Insufficient evidence requires investigation"
            )

    return diagnosis
