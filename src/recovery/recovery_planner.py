
"""
Recovery Planner
Creates evidence-aware, safe recovery plans for six incident types.

Recovery actions are recommendations only. This module never executes them.
"""

from typing import Any


RECOVERY_PLANS = {
    "PARTIAL_LOAD": {
        "title": "Partial Pipeline Load Recovery",
        "actions": [
            {
                "action": "Inspect the incomplete target batch",
                "purpose": "Identify records already loaded.",
                "precondition": "Run metadata and target counts are available.",
                "expected_result": "Exact partial-load scope is identified.",
                "risk": "Incomplete evidence may cause an incorrect restart.",
                "rollback": "No changes; retain the existing target.",
                "approval_required": False,
            },
            {
                "action": "Prepare a clean staging replay",
                "purpose": "Replay only missing records.",
                "precondition": "Missing records are identified and staged.",
                "expected_result": "A complete candidate batch is prepared.",
                "risk": "Incorrect batch boundaries may cause duplicates.",
                "rollback": "Discard temporary staging output.",
                "approval_required": True,
            },
        ],
    },
    "DUPLICATE_BATCH": {
        "title": "Duplicate Batch Recovery",
        "actions": [
            {
                "action": "Identify duplicate business keys",
                "purpose": "Find repeated order IDs.",
                "precondition": "Order data and business key are available.",
                "expected_result": "Duplicate records are identified.",
                "risk": "Incorrect keys may remove valid records.",
                "rollback": "Preserve original input data.",
                "approval_required": False,
            },
            {
                "action": "Deduplicate staging output",
                "purpose": "Keep one valid record per order ID.",
                "precondition": "Deduplication policy is approved.",
                "expected_result": "No duplicate order IDs remain.",
                "risk": "Conflicting records require investigation.",
                "rollback": "Discard cleaned output and regenerate it.",
                "approval_required": True,
            },
        ],
    },
    "PAYMENT_MISMATCH": {
        "title": "Payment Reconciliation Recovery",
        "actions": [
            {
                "action": "Reconcile payment references",
                "purpose": "Identify missing, duplicate and mismatched payments.",
                "precondition": "Orders and payment records are available.",
                "expected_result": "Reconciliation exceptions are listed.",
                "risk": "Incorrect reference matching may misclassify payments.",
                "rollback": "Keep source records unchanged.",
                "approval_required": False,
            },
            {
                "action": "Prepare payment exception report",
                "purpose": "Separate unresolved payment records for review.",
                "precondition": "Reconciliation results are validated.",
                "expected_result": "Exceptions are documented.",
                "risk": "Unresolved payments may affect revenue reporting.",
                "rollback": "Regenerate the report from original inputs.",
                "approval_required": True,
            },
        ],
    },
    "SCHEMA_DRIFT": {
        "title": "Schema Drift Recovery",
        "actions": [
            {
                "action": "Compare source and expected schemas",
                "purpose": "Identify changed, missing or added columns.",
                "precondition": "Source schema and schema contract are available.",
                "expected_result": "Schema differences are documented.",
                "risk": "Incorrect mapping may produce invalid values.",
                "rollback": "Keep original schema contract unchanged.",
                "approval_required": False,
            },
            {
                "action": "Prepare compatible staging mapping",
                "purpose": "Map compatible fields without changing raw data.",
                "precondition": "A reviewed mapping is available.",
                "expected_result": "Compatible staging data is prepared.",
                "risk": "Data type conversion may lose information.",
                "rollback": "Discard staging output.",
                "approval_required": True,
            },
        ],
    },
    "LATE_ARRIVING_DATA": {
        "title": "Late-Arriving Data Recovery",
        "actions": [
            {
                "action": "Identify records before the watermark",
                "purpose": "Find late-arriving events.",
                "precondition": "Last successful watermark is available.",
                "expected_result": "Late records are identified.",
                "risk": "Incorrect watermark may miss records.",
                "rollback": "No source changes.",
                "approval_required": False,
            },
            {
                "action": "Prepare controlled backfill",
                "purpose": "Process only eligible late records.",
                "precondition": "Backfill range and duplicate checks are approved.",
                "expected_result": "Backfill candidate output is ready.",
                "risk": "Uncontrolled replay may duplicate records.",
                "rollback": "Discard temporary backfill output.",
                "approval_required": True,
            },
        ],
    },
    "DATA_QUALITY_BREACH": {
        "title": "Data Quality Recovery",
        "actions": [
            {
                "action": "Identify invalid records",
                "purpose": "Find invalid dates, missing keys and negative quantities.",
                "precondition": "Data quality validation results are available.",
                "expected_result": "Invalid records are classified.",
                "risk": "Incorrect rules may quarantine valid records.",
                "rollback": "Preserve original input records.",
                "approval_required": False,
            },
            {
                "action": "Quarantine invalid staging records",
                "purpose": "Separate invalid records from clean output.",
                "precondition": "Quarantine criteria are reviewed and approved.",
                "expected_result": "Invalid records are isolated.",
                "risk": "Valid records could be excluded if rules are incorrect.",
                "rollback": "Rebuild clean and quarantine outputs from raw inputs.",
                "approval_required": True,
            },
        ],
    },
}


def generate_recovery_plan(incident: dict[str, Any]) -> dict[str, Any]:
    """
    Generate a recovery plan using the shared incident contract.
    Does not execute any recovery operation.
    """

    required_fields = [
        "incident_id",
        "run_id",
        "incident_type",
        "pipeline_status",
        "affected_records",
        "business_impact_amount",
        "pipeline_criticality",
        "evidence",
    ]

    missing = [field for field in required_fields if field not in incident]

    if missing:
        raise ValueError(f"Missing incident fields: {missing}")

    if not isinstance(incident["evidence"], list) or not incident["evidence"]:
        raise ValueError("Incident evidence must be a non-empty list.")

    if incident["affected_records"] < 0:
        raise ValueError("affected_records cannot be negative.")

    if incident["business_impact_amount"] < 0:
        raise ValueError("business_impact_amount cannot be negative.")

    if not 1 <= incident["pipeline_criticality"] <= 5:
        raise ValueError("pipeline_criticality must be between 1 and 5.")

    incident_type = incident["incident_type"].upper()

    incident_type_aliases = {
        "PAYMENT_RECONCILIATION_MISMATCH": "PAYMENT_MISMATCH",
        "DQ_THRESHOLD_BREACH": "DATA_QUALITY_BREACH",
    }

    incident_type = incident_type_aliases.get(incident_type, incident_type)

    if incident_type not in RECOVERY_PLANS:
        raise ValueError(f"Unsupported incident type: {incident_type}")

    template = RECOVERY_PLANS[incident_type]

    return {
        "incident_id": incident["incident_id"],
        "run_id": incident["run_id"],
        "incident_type": incident_type,
        "recovery_plan": {
            "title": template["title"],
            "status": "PENDING_REVIEW",
            "actions": [action.copy() for action in template["actions"]],
        },
    }
