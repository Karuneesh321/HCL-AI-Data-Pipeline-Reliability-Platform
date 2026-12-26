from src.ai_diagnosis.models import (
    Evidence,
    IncidentInput,
    DiagnosisResult,
)

RULES = {
    "PARTIAL_LOAD": (
        "Possible interruption during the load stage.",
        "Review failed load tasks and prepare an idempotent retry plan.",
        "Duplicate records or incomplete datasets.",
        "Compare source and target counts and inspect checkpoints."
    ),
    "DUPLICATE_BATCH": (
        "Possible non-idempotent batch retry.",
        "Identify duplicate keys and prepare a deduplication plan.",
        "Removal of legitimate records or inflated metrics.",
        "Inspect batch identifiers and retry history."
    ),
    "PAYMENT_RECONCILIATION_MISMATCH": (
        "Possible inconsistency between order and payment records.",
        "Investigate unmatched payments and prepare reconciliation.",
        "Incorrect financial reporting or duplicate adjustments.",
        "Compare order totals, payment totals and transaction references."
    ),
    "SCHEMA_DRIFT": (
        "Possible unexpected source schema modification.",
        "Compare schemas and prepare compatible mapping corrections.",
        "Data loss or downstream transformation failure.",
        "Inspect missing columns and incompatible data types."
    ),
    "LATE_ARRIVING_DATA": (
        "Possible delayed upstream data delivery.",
        "Investigate arrival times and prepare a controlled backfill.",
        "Incomplete reporting or duplicate records.",
        "Verify timestamps, watermarks and processing windows."
    ),
    "DQ_THRESHOLD_BREACH": (
        "Possible source data quality degradation.",
        "Review failed quality rules and prepare a quarantine plan.",
        "Invalid data propagation or rejection of legitimate records.",
        "Compare observed quality metrics with configured thresholds."
    ),
}

INCIDENT_ALIASES = {
    "DUPLICATE_BATCH_AFTER_RETRY": "DUPLICATE_BATCH",
    "PAYMENT_MISMATCH": "PAYMENT_RECONCILIATION_MISMATCH",
    "DATA_QUALITY_THRESHOLD_BREACH": "DQ_THRESHOLD_BREACH",
    "DATA_QUALITY_BREACH": "DQ_THRESHOLD_BREACH",
    "LATE_DATA": "LATE_ARRIVING_DATA",
}


def generate_fallback(
    incident: IncidentInput,
) -> DiagnosisResult:

    incident_type = (
        incident.incident_type.upper()
        .replace("-", "_")
        .replace(" ", "_")
    )

    incident_type = INCIDENT_ALIASES.get(
        incident_type, incident_type
    )

    refs = list(dict.fromkeys(
        item.evidence_id
        if isinstance(item, Evidence)
        else item
        for item in incident.evidence
    ))

    refs = [ref for ref in refs if ref.strip()]

    rule = RULES.get(incident_type)

    if not rule or not refs:
        rule = (
            "Needs investigation: insufficient evidence or unsupported incident type.",
            "Collect additional evidence for manual investigation.",
            "Incorrect recovery due to insufficient evidence.",
            "Inspect pipeline logs and validation results."
        )

    cause, action, risk, check = rule

    return DiagnosisResult(
        incident_id=incident.incident_id,
        summary=(
            f"Incident {incident.incident_id}: "
            f"{incident.incident_type}. "
            f"Pipeline status: {incident.pipeline_status}. "
            f"Affected records: {incident.affected_records}."
        ),
        evidence_refs=refs,
        likely_cause=cause,
        recommended_actions=[
            action,
            "Request human approval before state-changing recovery."
        ],
        risks=[risk],
        confidence="LOW",
        next_diagnostic_checks=[check],
        diagnosis_mode="DETERMINISTIC_FALLBACK",
        requires_human_approval=True
    )
