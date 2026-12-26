
from src.recovery.approval_manager import ApprovalManager
from src.recovery.recovery_simulator import RecoverySimulator
from src.recovery.recovery_verification import RecoveryVerifier
from src.recovery.audit_logger import RecoveryAuditLogger
from src.recovery.ai_recovery_adapter import AIRecoveryAdapter


class RecoveryWorkflow:
    """Connect AI diagnosis, approval, recovery and audit logging."""

    def __init__(
        self,
        output_dir="recovery_output",
        db_path="recovery_output/recovery_audit.db",
    ):
        self.approval_manager = ApprovalManager()
        self.simulator = RecoverySimulator(output_dir)
        self.verifier = RecoveryVerifier()
        self.audit_logger = RecoveryAuditLogger(db_path)
        self.ai_adapter = AIRecoveryAdapter()

    def request_approval(
        self, incident_id, action, requested_by, run_id=None
    ):
        self.approval_manager.request_approval(
            incident_id, action, requested_by
        )

        approval_index = (
            len(self.approval_manager.approval_records) - 1
        )

        self.audit_logger.log_event(
            incident_id=incident_id,
            run_id=run_id,
            action_type="APPROVAL_REQUEST",
            performed_by=requested_by,
            status="PENDING",
            details={"action": action},
        )

        return approval_index

    def approve_request(
        self, approval_index, approved_by, run_id=None
    ):
        self.approval_manager.approve(
            approval_index, approved_by
        )

        record = self.approval_manager.approval_records[
            approval_index
        ]

        self.audit_logger.log_event(
            incident_id=record["incident_id"],
            run_id=run_id,
            action_type="HUMAN_APPROVAL",
            performed_by=approved_by,
            status="APPROVED",
            details={"action": record["action"]},
        )

        return record

    def reject_request(
        self, approval_index, rejected_by, reason, run_id=None
    ):
        self.approval_manager.reject(
            approval_index, rejected_by, reason
        )

        record = self.approval_manager.approval_records[
            approval_index
        ]

        self.audit_logger.log_event(
            incident_id=record["incident_id"],
            run_id=run_id,
            action_type="HUMAN_APPROVAL",
            performed_by=rejected_by,
            status="REJECTED",
            details={
                "action": record["action"],
                "reason": reason,
            },
        )

        return record

    def prepare_ai_recovery(
        self, incident, diagnosis, requested_by
    ):
        """
        Prepare an AI-assisted recovery plan and request
        human approval. Does not execute recovery.
        """

        prepared = self.ai_adapter.prepare_recovery(
            incident, diagnosis
        )

        incident_id = incident["incident_id"]
        run_id = incident["run_id"]

        self.audit_logger.log_event(
            incident_id=incident_id,
            run_id=run_id,
            action_type="AI_DIAGNOSIS_RECEIVED",
            performed_by="AI_DIAGNOSIS_MODULE",
            status="ADVISORY",
            details={
                "diagnosis_mode": prepared["diagnosis_mode"],
                "likely_cause": prepared["likely_cause"],
                "confidence": prepared["confidence"],
                "recommended_actions": prepared[
                    "recommended_actions"
                ],
            },
        )

        approval_actions = [
            action["action"]
            for action in prepared["recovery_plan"]["actions"]
            if action.get("approval_required") is True
        ]

        if len(approval_actions) != 1:
            raise ValueError(
                "Expected exactly one approval-required recovery action."
            )

        approval_index = self.request_approval(
            incident_id=incident_id,
            action=approval_actions[0],
            requested_by=requested_by,
            run_id=run_id,
        )

        prepared["approval_index"] = approval_index
        prepared["status"] = "PENDING_HUMAN_REVIEW"

        return prepared

    def run_deduplication(
        self, approval_index, input_file, business_key="order_id"
    ):
        record = self.approval_manager.approval_records[
            approval_index
        ]

        if not self.approval_manager.is_approved(approval_index):
            raise PermissionError("Recovery requires human approval.")

        result = self.simulator.deduplicate_orders(
            input_file,
            record,
            business_key,
        )

        self.audit_logger.log_event(
            incident_id=record["incident_id"],
            action_type="DEDUPLICATION_SIMULATION",
            performed_by=record["approved_by"],
            status=result["status"],
            details=result,
        )

        return result

    def run_quarantine(self, approval_index, input_file):
        record = self.approval_manager.approval_records[
            approval_index
        ]

        if not self.approval_manager.is_approved(approval_index):
            raise PermissionError("Recovery requires human approval.")

        result = self.simulator.quarantine_invalid_orders(
            input_file, record
        )

        self.audit_logger.log_event(
            incident_id=record["incident_id"],
            action_type="QUARANTINE_SIMULATION",
            performed_by=record["approved_by"],
            status=result["status"],
            details=result,
        )

        return result

    def verify_recovery(
        self, approval_index, simulation_result, operation
    ):
        record = self.approval_manager.approval_records[
            approval_index
        ]

        if not self.approval_manager.is_approved(approval_index):
            raise PermissionError(
                "Human approval is required for verification."
            )

        if operation == "DEDUPLICATION":
            verification = self.verifier.verify_deduplication(
                simulation_result
            )
        elif operation == "QUARANTINE":
            verification = self.verifier.verify_quarantine(
                simulation_result
            )
        else:
            raise ValueError("Unsupported recovery operation.")

        self.audit_logger.log_event(
            incident_id=record["incident_id"],
            action_type="RECOVERY_VERIFICATION",
            performed_by=record["approved_by"],
            status=verification["status"],
            details=verification,
        )

        return verification
