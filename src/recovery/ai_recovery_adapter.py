
from copy import deepcopy

from src.recovery.recovery_planner import generate_recovery_plan


class AIRecoveryAdapter:
    """Safely connect AI diagnosis output to recovery planning."""

    REQUIRED_FIELDS = {
        "incident_id",
        "summary",
        "evidence_refs",
        "likely_cause",
        "recommended_actions",
        "risks",
        "confidence",
        "next_diagnostic_checks",
        "diagnosis_mode",
        "requires_human_approval",
    }

    VALID_MODES = {"GEMINI", "DETERMINISTIC_FALLBACK"}
    VALID_CONFIDENCE = {"HIGH", "MEDIUM", "LOW"}

    def prepare_recovery(self, incident, diagnosis):
        if not isinstance(incident, dict):
            raise ValueError("Incident must be a dictionary.")

        if not isinstance(diagnosis, dict):
            raise ValueError("Diagnosis must be a dictionary.")

        missing = self.REQUIRED_FIELDS - diagnosis.keys()
        if missing:
            raise ValueError(
                f"Missing diagnosis fields: {sorted(missing)}"
            )

        if diagnosis["incident_id"] != incident.get("incident_id"):
            raise ValueError("Incident ID mismatch.")

        if diagnosis["requires_human_approval"] is not True:
            raise PermissionError(
                "AI diagnosis must require human approval."
            )

        if diagnosis["diagnosis_mode"] not in self.VALID_MODES:
            raise ValueError("Unsupported diagnosis mode.")

        if diagnosis["confidence"] not in self.VALID_CONFIDENCE:
            raise ValueError("Invalid diagnosis confidence.")

        for field in (
            "summary",
            "likely_cause",
        ):
            if not isinstance(diagnosis[field], str) or not diagnosis[field].strip():
                raise ValueError(f"{field} must be a non-empty string.")

        for field in (
            "evidence_refs",
            "recommended_actions",
            "risks",
            "next_diagnostic_checks",
        ):
            value = diagnosis[field]
            if not isinstance(value, list):
                raise ValueError(f"{field} must be a list.")
            if not all(
                isinstance(item, str) and item.strip()
                for item in value
            ):
                raise ValueError(
                    f"{field} must contain non-empty strings."
                )

        # Keep the original incident unchanged.
        enriched_incident = deepcopy(incident)
        enriched_incident["ai_diagnosis"] = deepcopy(diagnosis)

        # Existing deterministic planner remains responsible
        # for selecting the recovery plan.
        recovery_plan = generate_recovery_plan(incident)

        return {
            "incident_id": incident["incident_id"],
            "run_id": incident["run_id"],
            "diagnosis_mode": diagnosis["diagnosis_mode"],
            "likely_cause": diagnosis["likely_cause"],
            "confidence": diagnosis["confidence"],
            "recommended_actions": deepcopy(
                diagnosis["recommended_actions"]
            ),
            "risks": deepcopy(diagnosis["risks"]),
            "evidence_refs": deepcopy(diagnosis["evidence_refs"]),
            "requires_human_approval": True,
            "recovery_plan": recovery_plan["recovery_plan"],
            "status": "PENDING_HUMAN_REVIEW",
            "enriched_incident": enriched_incident,
        }
