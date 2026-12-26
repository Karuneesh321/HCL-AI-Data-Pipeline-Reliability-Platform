
import pandas as pd


def validate_order_quality(orders, max_failure_rate=0.02):
    """
    Validate order records for missing customer IDs,
    negative quantities and invalid order dates.

    Does not modify the original DataFrame.
    """

    if not isinstance(orders, pd.DataFrame):
        raise TypeError("orders must be a pandas DataFrame")

    required_columns = {
        "order_id",
        "customer_id",
        "quantity",
        "order_date"
    }

    if not required_columns.issubset(orders.columns):
        raise ValueError("Orders DataFrame is missing required columns")

    if not 0 <= max_failure_rate <= 1:
        raise ValueError("max_failure_rate must be between 0 and 1")

    data = orders.copy()

    # Identify individual quality issues.
    missing_customer = (
        data["customer_id"].isna()
        | data["customer_id"].astype(str).str.strip().eq("")
    )

    negative_quantity = (
        pd.to_numeric(data["quantity"], errors="coerce") < 0
    )

    invalid_order_date = (
        pd.to_datetime(data["order_date"], errors="coerce", utc=True).isna()
    )

    # A row is invalid if it has at least one quality issue.
    invalid_rows = (
        missing_customer
        | negative_quantity
        | invalid_order_date
    )

    invalid_records = data.loc[invalid_rows].copy()

    checked_count = len(data)
    failed_count = int(invalid_rows.sum())

    failure_rate = (
        failed_count / checked_count if checked_count else 0.0
    )

    return {
        "checked_count": checked_count,
        "failed_count": failed_count,
        "valid_count": checked_count - failed_count,
        "failure_rate": failure_rate,
        "threshold": max_failure_rate,
        "status": (
            "FAIL"
            if failure_rate > max_failure_rate
            else "PASS"
        ),
        "issue_counts": {
            "missing_customer_id": int(missing_customer.sum()),
            "negative_quantity": int(negative_quantity.sum()),
            "invalid_order_date": int(invalid_order_date.sum())
        },
        "invalid_records": invalid_records
    }
