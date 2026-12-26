"""Deterministic incident severity classification and prioritisation."""
from __future__ import annotations

import math
from typing import Any, Iterable

import pandas as pd

DEFAULT_THRESHOLDS: dict[str, float] = {
    "critical_min_affected_records": 100,
    "critical_min_business_impact_amount": 10000,
    "high_min_affected_records": 50,
    "high_min_business_impact_amount": 5000,
    "medium_min_affected_records": 10,
    "medium_min_business_impact_amount": 1000,
}
SEVERITY_WEIGHTS = {"CRITICAL": 40.0, "HIGH": 30.0, "MEDIUM": 20.0, "LOW": 10.0}


def _number(value: Any, default: float = 0.0) -> float:
    try:
        number = float(value)
        return number if math.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def classify_severity(
    incident: dict[str, Any], thresholds: dict[str, float] | None = None
) -> tuple[str, str]:
    """Return (severity, rule explanation) using deterministic thresholds."""
    limits = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    affected = _number(incident.get("affected_records"))
    impact = _number(incident.get("business_impact_amount"))
    pipeline_status = str(incident.get("pipeline_status", "UNKNOWN")).strip().upper()

    if (
        (pipeline_status == "FAILED" and affected >= limits["critical_min_affected_records"])
        or impact >= limits["critical_min_business_impact_amount"]
    ):
        return "CRITICAL", "Failed pipeline with at least the critical affected-record threshold, or financial impact at/above the critical threshold."
    if (
        pipeline_status == "FAILED"
        or affected >= limits["high_min_affected_records"]
        or impact >= limits["high_min_business_impact_amount"]
    ):
        return "HIGH", "Pipeline failed, or affected records/financial impact reached the high threshold."
    if (
        affected >= limits["medium_min_affected_records"]
        or impact >= limits["medium_min_business_impact_amount"]
    ):
        return "MEDIUM", "Affected records or financial impact reached the medium threshold."
    return "LOW", "No configured medium, high or critical threshold was reached."


def calculate_priority_score(incident: dict[str, Any], severity: str) -> float:
    """Return a transparent 0–100 ranking score.

    Formula: severity weight (40) + affected-record contribution (30) +
    financial-impact contribution (20) + pipeline-criticality contribution (10).
    Each contribution is capped at its maximum.
    """
    affected = max(0.0, _number(incident.get("affected_records")))
    impact = max(0.0, _number(incident.get("business_impact_amount")))
    criticality = min(5.0, max(1.0, _number(incident.get("pipeline_criticality"), 1.0)))
    score = (
        SEVERITY_WEIGHTS.get(severity.upper(), SEVERITY_WEIGHTS["LOW"])
        + min(30.0, affected * 0.1)
        + min(20.0, impact / 500.0)
        + criticality * 2.0
    )
    return round(min(100.0, score), 2)


def prioritize_incidents(
    incidents: pd.DataFrame | Iterable[dict[str, Any]],
    thresholds: dict[str, float] | None = None,
) -> pd.DataFrame:
    """Add severity, explanation and priority score; sort highest priority first."""
    frame = incidents.copy() if isinstance(incidents, pd.DataFrame) else pd.DataFrame(list(incidents))
    if frame.empty:
        return frame.assign(severity=pd.Series(dtype="string"), severity_reason=pd.Series(dtype="string"), priority_score=pd.Series(dtype="float64"))

    required = {"incident_id", "affected_records", "business_impact_amount", "pipeline_status", "pipeline_criticality"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Incident input is missing required fields: {', '.join(missing)}")

    results = frame.apply(lambda row: classify_severity(row.to_dict(), thresholds), axis=1)
    frame["severity"] = [result[0] for result in results]
    frame["severity_reason"] = [result[1] for result in results]
    frame["priority_score"] = [calculate_priority_score(row.to_dict(), row["severity"]) for _, row in frame.iterrows()]
    frame = frame.sort_values(
        by=["priority_score", "severity", "affected_records"],
        ascending=[False, True, False],
        kind="stable",
    ).reset_index(drop=True)
    frame["priority_rank"] = range(1, len(frame) + 1)
    return frame
