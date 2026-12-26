
import pandas as pd


def calculate_business_impact(bundle):
    """
    Calculate deterministic financial exposure from available data.

    These are measurable exposure amounts, not guaranteed realized losses.
    """

    orders = bundle["orders_batch"].copy()
    payments = bundle["payments_batch"].copy()

    required_order_columns = {
        "order_id", "quantity", "unit_price", "discount"
    }
    required_payment_columns = {
        "payment_id", "order_id", "amount", "payment_status"
    }

    if not required_order_columns.issubset(orders.columns):
        raise ValueError("Orders DataFrame is missing required columns")

    if not required_payment_columns.issubset(payments.columns):
        raise ValueError("Payments DataFrame is missing required columns")

    # Calculate expected order value.
    orders["expected_amount"] = (
        pd.to_numeric(orders["quantity"], errors="coerce")
        * pd.to_numeric(orders["unit_price"], errors="coerce")
        - pd.to_numeric(orders["discount"], errors="coerce")
    )

    # Use unique business order IDs to avoid retry duplicates.
    unique_orders = orders.drop_duplicates(
        subset=["order_id"], keep="first"
    )

    # Partial load: value of orders not loaded in RUN-INC-01.
    runs = bundle["pipeline_runs"]
    partial_run = runs[runs["run_id"] == "RUN-INC-01"]

    partial_load_impact = 0.0

    if not partial_run.empty:
        run = partial_run.iloc[0]
        missing_count = int(run["source_count"] - run["loaded_count"])

        missing_orders = unique_orders.iloc[
            int(run["loaded_count"]):
            int(run["loaded_count"]) + missing_count
        ]

        partial_load_impact = float(
            missing_orders["expected_amount"].clip(lower=0).sum()
        )

    # Payment mismatch: absolute value of the amount discrepancies.
    successful = payments[
        payments["payment_status"].astype(str).str.upper() == "SUCCESS"
    ].drop_duplicates(subset=["order_id"], keep="first")

    payment_check = successful.merge(
        unique_orders[["order_id", "expected_amount"]],
        on="order_id",
        how="inner"
    )

    payment_check["difference"] = (
        pd.to_numeric(payment_check["amount"], errors="coerce")
        - payment_check["expected_amount"]
    )

    payment_impact = float(
        payment_check.loc[
            payment_check["difference"].abs() > 0.01,
            "difference"
        ].abs().sum()
    )

    return {
        "PARTIAL_LOAD": round(partial_load_impact, 2),
        "DUPLICATE_RECORDS": 0.0,
        "PAYMENT_MISMATCH": round(payment_impact, 2),
        "SCHEMA_DRIFT": 0.0,
        "LATE_ARRIVING_DATA": 0.0,
        "DATA_QUALITY_BREACH": 0.0,
    }
