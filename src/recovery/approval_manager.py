
"""
Human Approval Manager
Controls authorization before recovery simulations.
"""

from datetime import datetime, timezone
from typing import Any


class ApprovalManager:

    def __init__(self):
        self.approval_records: list[dict[str, Any]] = []

    def request_approval(
        self,
        incident_id: str,
        action: str,
        requested_by: str,
    ) -> dict[str, Any]:

        if not incident_id or not action or not requested_by:
            raise ValueError("Incident ID, action and requester are required.")

        record = {
            "incident_id": incident_id,
            "action": action,
            "requested_by": requested_by,
            "approved_by": None,
            "status": "PENDING",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        self.approval_records.append(record)

        return record.copy()

    def approve(
        self,
        approval_index: int,
        approved_by: str,
    ) -> dict[str, Any]:

        if not approved_by:
            raise ValueError("Approver identity is required.")

        record = self._get_record(approval_index)

        if record["status"] != "PENDING":
            raise ValueError("Only pending requests can be approved.")

        record["status"] = "APPROVED"
        record["approved_by"] = approved_by
        record["decision_timestamp"] = datetime.now(timezone.utc).isoformat()

        return record.copy()

    def reject(
        self,
        approval_index: int,
        rejected_by: str,
        reason: str,
    ) -> dict[str, Any]:

        if not rejected_by or not reason:
            raise ValueError("Rejector identity and reason are required.")

        record = self._get_record(approval_index)

        if record["status"] != "PENDING":
            raise ValueError("Only pending requests can be rejected.")

        record["status"] = "REJECTED"
        record["approved_by"] = rejected_by
        record["rejection_reason"] = reason
        record["decision_timestamp"] = datetime.now(timezone.utc).isoformat()

        return record.copy()

    def is_approved(self, approval_index: int) -> bool:
        record = self._get_record(approval_index)
        return record["status"] == "APPROVED"

    def _get_record(self, approval_index: int) -> dict[str, Any]:

        if not isinstance(approval_index, int) or isinstance(approval_index, bool):
            raise ValueError("Approval index must be an integer.")

        if approval_index < 0 or approval_index >= len(self.approval_records):
            raise IndexError("Approval request not found.")

        return self.approval_records[approval_index]
