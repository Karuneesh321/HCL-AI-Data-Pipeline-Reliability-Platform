
import pytest

from src.recovery.approval_manager import ApprovalManager


def test_approval_workflow():
    manager = ApprovalManager()

    request = manager.request_approval(
        "INC-02",
        "Deduplicate staging batch",
        "Ankit",
    )

    assert request["status"] == "PENDING"

    approved = manager.approve(0, "Team Leader")

    assert approved["status"] == "APPROVED"
    assert manager.is_approved(0)


def test_rejection_workflow():
    manager = ApprovalManager()

    manager.request_approval(
        "INC-06",
        "Quarantine invalid records",
        "Ankit",
    )

    rejected = manager.reject(
        0,
        "Team Leader",
        "Validation criteria need review",
    )

    assert rejected["status"] == "REJECTED"
    assert not manager.is_approved(0)


def test_pending_request_is_not_approved():
    manager = ApprovalManager()

    manager.request_approval(
        "INC-01",
        "Replay staging batch",
        "Ankit",
    )

    assert not manager.is_approved(0)


def test_cannot_approve_twice():
    manager = ApprovalManager()

    manager.request_approval("INC-02", "Deduplicate", "Ankit")
    manager.approve(0, "Team Leader")

    with pytest.raises(ValueError):
        manager.approve(0, "Another User")
