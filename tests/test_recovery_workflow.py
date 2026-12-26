
import pandas as pd

from src.recovery.recovery_workflow import RecoveryWorkflow


def test_complete_deduplication_workflow(tmp_path):
    source = tmp_path / "orders.csv"

    pd.DataFrame({
        "order_id": [1, 2, 2, 3],
        "customer_id": [10, 20, 20, 30],
        "product_id": [100, 200, 200, 300],
        "order_date": [
            "2026-12-01",
            "2026-12-02",
            "2026-12-02",
            "2026-12-03",
        ],
        "quantity": [2, 3, 3, 4],
        "unit_price": [100, 200, 200, 300],
    }).to_csv(source, index=False)

    workflow = RecoveryWorkflow(
        output_dir=tmp_path / "output",
        db_path=tmp_path / "audit.db",
    )

    approval_index = workflow.request_approval(
        "INC001",
        "DEDUPLICATE_ORDERS",
        "Ankit",
    )

    workflow.approve_request(
        approval_index,
        "Team Leader",
    )

    simulation = workflow.run_deduplication(
        approval_index,
        source,
    )

    verification = workflow.verify_recovery(
        approval_index,
        simulation,
        "DEDUPLICATION",
    )

    assert simulation["records_before"] == 4
    assert simulation["records_after"] == 3
    assert verification["status"] == "PASSED"

    history = workflow.audit_logger.get_incident_history(
        "INC001"
    )

    assert len(history) == 4
