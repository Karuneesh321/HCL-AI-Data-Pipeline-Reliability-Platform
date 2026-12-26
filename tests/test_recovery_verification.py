
import pytest

from src.recovery.recovery_verification import RecoveryVerifier


def test_deduplication_verification_passes():
    verifier = RecoveryVerifier()

    result = verifier.verify_deduplication({
        "records_before": 4,
        "records_after": 3,
        "duplicates_removed": 1,
        "remaining_duplicates": 0,
    })

    assert result["status"] == "PASSED"


def test_deduplication_verification_fails():
    verifier = RecoveryVerifier()

    result = verifier.verify_deduplication({
        "records_before": 4,
        "records_after": 3,
        "duplicates_removed": 1,
        "remaining_duplicates": 2,
    })

    assert result["status"] == "FAILED"


def test_quarantine_verification_passes():
    verifier = RecoveryVerifier()

    result = verifier.verify_quarantine({
        "records_before": 3,
        "records_after": 1,
        "records_quarantined": 2,
        "invalid_records_remaining": 0,
    })

    assert result["status"] == "PASSED"


def test_quarantine_verification_fails():
    verifier = RecoveryVerifier()

    result = verifier.verify_quarantine({
        "records_before": 3,
        "records_after": 2,
        "records_quarantined": 1,
        "invalid_records_remaining": 1,
    })

    assert result["status"] == "FAILED"


def test_missing_field_is_rejected():
    verifier = RecoveryVerifier()

    with pytest.raises(ValueError):
        verifier.verify_deduplication({
            "records_before": 4,
            "records_after": 3,
        })
