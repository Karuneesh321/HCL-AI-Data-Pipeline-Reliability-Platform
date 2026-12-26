
import pytest

from src.recovery.audit_logger import RecoveryAuditLogger


def test_log_recovery_event(tmp_path):
    logger = RecoveryAuditLogger(
        tmp_path / "test_audit.db"
    )

    audit_id = logger.log_event(
        incident_id="INC001",
        run_id="RUN001",
        action_type="RECOVERY_SIMULATION",
        performed_by="Ankit",
        status="COMPLETED",
        details={"records_recovered": 10},
    )

    assert audit_id == 1


def test_get_incident_history(tmp_path):
    logger = RecoveryAuditLogger(
        tmp_path / "test_audit.db"
    )

    logger.log_event(
        incident_id="INC002",
        action_type="APPROVAL",
        performed_by="Team Leader",
        status="APPROVED",
    )

    history = logger.get_incident_history("INC002")

    assert len(history) == 1
    assert history[0]["status"] == "APPROVED"


def test_multiple_events_are_persisted(tmp_path):
    db_path = tmp_path / "test_audit.db"

    logger = RecoveryAuditLogger(db_path)

    logger.log_event(
        "INC003", "REQUEST", "Ankit", "PENDING"
    )

    logger.log_event(
        "INC003", "APPROVAL", "Leader", "APPROVED"
    )

    # Create a new logger to verify database persistence.
    new_logger = RecoveryAuditLogger(db_path)

    history = new_logger.get_incident_history("INC003")

    assert len(history) == 2


def test_missing_incident_id_is_rejected(tmp_path):
    logger = RecoveryAuditLogger(
        tmp_path / "test_audit.db"
    )

    with pytest.raises(ValueError):
        logger.log_event(
            incident_id="",
            action_type="REQUEST",
            performed_by="Ankit",
            status="PENDING",
        )


def test_get_all_events(tmp_path):
    logger = RecoveryAuditLogger(
        tmp_path / "test_audit.db"
    )

    logger.log_event(
        "INC004", "SIMULATION", "Ankit", "COMPLETED"
    )

    assert len(logger.get_all_events()) == 1
