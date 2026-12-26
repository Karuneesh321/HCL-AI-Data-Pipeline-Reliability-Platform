"""Adapters that connect dashboard views to the existing backend interfaces."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.ingestion import load_inputs
from src.observability import build_observability_report
from src.reliability import detect_incidents
from src.severity import prioritize_incidents


INCIDENT_TITLES = {
    "PARTIAL_LOAD": "Partial pipeline load",
    "DUPLICATE_BATCH": "Duplicate batch after retry",
    "PAYMENT_MISMATCH": "Payment reconciliation mismatch",
    "SCHEMA_DRIFT": "Schema drift",
    "LATE_ARRIVING_DATA": "Late-arriving data",
    "DATA_QUALITY_BREACH": "Data-quality threshold breach",
}


def build_dashboard_context(
    input_dir: str | Path | None = None,
    bundle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Load real synthetic inputs and return observability plus live incidents."""
    if bundle is None:
        bundle = load_inputs(input_dir)

    observability = build_observability_report(bundle)
    detected = detect_incidents(bundle)
    threshold_config = bundle["pipeline_config"].get("expected_thresholds", {})
    severity_thresholds = threshold_config.get("severity", {})

    incidents = prioritize_incidents(detected, severity_thresholds)
    if not incidents.empty:
        incidents["title"] = incidents["incident_type"].map(INCIDENT_TITLES).fillna(
            incidents["incident_type"].str.replace("_", " ").str.title()
        )
        incidents["evidence_count"] = incidents["evidence"].map(
            lambda evidence: len(evidence) if isinstance(evidence, list) else 0
        )
        incidents["summary"] = incidents["evidence"].map(
            lambda evidence: "; ".join(
                str(item.get("description", ""))
                for item in evidence
                if isinstance(item, dict) and item.get("description")
            )
            if isinstance(evidence, list)
            else "No evidence description was provided."
        )

    return {
        "bundle": bundle,
        "observability": observability,
        "incidents": incidents,
        "incident_source": "Deterministic live detection from synthetic inputs",
    }
