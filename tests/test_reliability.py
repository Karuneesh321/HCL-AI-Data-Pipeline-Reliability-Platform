
import pytest

from src.ingestion import load_inputs
from src.reliability import (
    detect_incidents,
    detect_duplicate_orders,
    reconcile_payments,
    validate_order_quality,
)


def test_six_incidents_are_detected():
    bundle = load_inputs()
    incidents = detect_incidents(bundle)

    assert len(incidents) == 6


def test_duplicate_order_detection():
    bundle = load_inputs()
    result = detect_duplicate_orders(bundle["orders_batch"])

    assert result["total_duplicate_order_ids"] == 20
    assert result["extra_duplicate_records"] == 20


def test_duplicate_incident_uses_recovery_compatible_type():
    bundle = load_inputs()
    incidents = detect_incidents(bundle)

    duplicate_incidents = [
        incident for incident in incidents
        if incident["incident_type"] == "DUPLICATE_BATCH"
    ]

    assert len(duplicate_incidents) == 1
    assert duplicate_incidents[0]["affected_records"] == 20
    assert duplicate_incidents[0]["pipeline_status"] == "WARNING"


def test_payment_reconciliation():
    bundle = load_inputs()
    result = reconcile_payments(
        bundle["orders_batch"],
        bundle["payments_batch"]
    )

    assert result["total_orders_checked"] == 350
    assert result["mismatched_orders"] == 10
    assert result["total_difference"] == pytest.approx(250.0)


def test_order_data_quality():
    bundle = load_inputs()
    result = validate_order_quality(bundle["orders_batch"])

    assert result["checked_count"] == 520
    assert result["failed_count"] == 20
    assert result["valid_count"] == 500
    assert result["status"] == "FAIL"
