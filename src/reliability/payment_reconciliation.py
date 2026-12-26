
import pandas as pd


def reconcile_payments(orders, payments, tolerance=0.01):
    """Compare payment amounts against order totals without double-counting
    duplicate payment references.
    """

    if not isinstance(orders, pd.DataFrame):
        raise TypeError("orders must be a pandas DataFrame")

    if not isinstance(payments, pd.DataFrame):
        raise TypeError("payments must be a pandas DataFrame")

    required_orders = {"order_id", "quantity", "unit_price", "discount"}
    required_payments = {"payment_id", "order_id", "amount"}

    if not required_orders.issubset(orders.columns):
        raise ValueError("Orders DataFrame is missing required columns")

    if not required_payments.issubset(payments.columns):
        raise ValueError("Payments DataFrame is missing required columns")

    if tolerance < 0:
        raise ValueError("tolerance cannot be negative")

    order_data = orders.copy()
    payment_data = payments.copy()

    # Calculate expected order amount.
    order_data["expected_amount"] = (
        order_data["quantity"] * order_data["unit_price"]
        - order_data["discount"]
    )

    # Keep one order record per business order ID.
    order_totals = (
        order_data.drop_duplicates(subset=["order_id"], keep="first")
        [["order_id", "expected_amount"]]
    )

    # Exclude repeated payment references for amount comparison.
    # Duplicate references are handled by the separate duplicate rule.
    unique_payments = payment_data.drop_duplicates(
        subset=["order_id"], keep="first"
    ).copy()

    comparison = unique_payments.merge(
        order_totals,
        on="order_id",
        how="inner"
    )

    comparison["difference"] = (
        comparison["amount"] - comparison["expected_amount"]
    )

    comparison["is_mismatch"] = (
        comparison["difference"].abs() > tolerance
    )

    mismatches = comparison[
        comparison["is_mismatch"]
    ].copy()

    return {
        "total_orders_checked": len(comparison),
        "mismatched_orders": len(mismatches),
        "total_difference": float(mismatches["difference"].sum()),
        "mismatch_details": mismatches
    }
