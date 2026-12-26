
import pandas as pd
import pytest

from src.recovery.recovery_simulator import RecoverySimulator


@pytest.fixture
def approval():
    return {
        "status": "APPROVED",
        "approved_by": "Team Leader",
    }


def test_duplicate_order_recovery(tmp_path, approval):
    source = tmp_path / "orders.csv"

    pd.DataFrame({
        "order_id": [1, 2, 2, 3],
        "quantity": [1, 2, 2, 1],
    }).to_csv(source, index=False)

    simulator = RecoverySimulator(str(tmp_path / "recovery"))

    result = simulator.deduplicate_orders(str(source), approval)

    assert result["records_before"] == 4
    assert result["records_after"] == 3
    assert result["duplicates_removed"] == 1
    assert result["remaining_duplicates"] == 0

    # Original input remains unchanged.
    assert len(pd.read_csv(source)) == 4



def test_invalid_order_quarantine(tmp_path, approval):
    source = tmp_path / "orders.csv"

    pd.DataFrame({
        "order_id": [1, 2, 3],
        "customer_id": [10, 20, 30],
        "product_id": [100, 200, 300],
        "order_date": [
            "2026-12-01",
            "invalid-date",
            "2026-12-03",
        ],
        "quantity": [2, 3, -1],
        "unit_price": [100, 200, 300],
    }).to_csv(source, index=False)

    simulator = RecoverySimulator(str(tmp_path / "recovery"))

    result = simulator.quarantine_invalid_orders(
        str(source), approval
    )

    assert result["records_before"] == 3
    assert result["records_after"] == 1
    assert result["quarantined_records"] == 2
    assert result["invalid_records_remaining"] == 0

    # Original input must remain unchanged.
    assert len(pd.read_csv(source)) == 3



def test_recovery_requires_approval(tmp_path):
    source = tmp_path / "orders.csv"

    pd.DataFrame({
        "order_id": [1, 1],
    }).to_csv(source, index=False)

    simulator = RecoverySimulator(str(tmp_path / "recovery"))

    with pytest.raises(PermissionError):
        simulator.deduplicate_orders(
            str(source),
            {"status": "PENDING"},
        )


def test_rejected_recovery_is_blocked(tmp_path):
    simulator = RecoverySimulator(str(tmp_path / "recovery"))

    with pytest.raises(PermissionError):
        simulator.deduplicate_orders(
            "orders.csv",
            {
                "status": "REJECTED",
                "approved_by": "Team Leader",
            },
        )
