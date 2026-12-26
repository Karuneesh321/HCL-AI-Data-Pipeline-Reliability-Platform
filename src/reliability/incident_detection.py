
import pandas as pd
from src.reliability.business_impact import calculate_business_impact


def _create_evidence(
    evidence_id,
    source_file,
    description,
    observed_value,
    expected_value=None
):
    """Create evidence using the shared incident contract."""
    return {
        "evidence_id": evidence_id,
        "source_file": source_file,
        "description": description,
        "observed_value": observed_value,
        "expected_value": expected_value
    }


def _create_incident(
    run_id,
    incident_type,
    pipeline_status,
    affected_records,
    pipeline_criticality,
    evidence
):
    """Create an incident using the shared incident contract."""
    return {
        "incident_id": f"INC-{run_id.split('-')[-1]}",
        "run_id": run_id,
        "incident_type": incident_type,
        "pipeline_status": pipeline_status,
        "affected_records": int(affected_records),
        "business_impact_amount": 0.0,
        "pipeline_criticality": int(pipeline_criticality),
        "evidence": evidence
    }


def detect_incidents(bundle):
    """
    Detect six reliability incidents from normalized input data.
    Business impact is calculated using deterministic Python logic.
    """

    datasets = bundle
    config = bundle["pipeline_config"]

    runs = datasets["pipeline_runs"]
    logs = datasets["pipeline_logs"]
    orders = datasets["orders_batch"]
    quality = datasets["data_quality_results"]

    incidents = []

    # Calculate financial impact for each incident type
    business_impacts = calculate_business_impact(bundle)

    criticality = config["pipeline_criticality"]
    thresholds = config["expected_thresholds"]

    # RULE 1: PARTIAL LOAD
    partial_load_logs = logs[
        logs["error_code"] == "LOAD_TIMEOUT"
    ]

    for _, log in partial_load_logs.iterrows():
        run_id = log["run_id"]
        run_data = runs[runs["run_id"] == run_id]

        if run_data.empty:
            continue

        run = run_data.iloc[0]

        affected = int(
            run["source_count"] - run["loaded_count"]
        )

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "pipeline_logs.csv",
                str(log["message"]),
                int(run["loaded_count"]),
                int(run["source_count"])
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "PARTIAL_LOAD",
                run["status"],
                affected,
                criticality.get(run["pipeline_name"], 3),
                evidence
            )
        )

    # RULE 2: DUPLICATE ORDER RECORDS
    duplicate_orders = orders[
        orders.duplicated(
            subset=["order_id"],
            keep=False
        )
    ]

    duplicate_count = int(
        duplicate_orders["order_id"].nunique()
    )

    if duplicate_count > 0:
        run_id = "RUN-INC-02"

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "orders_batch.csv",
                "Duplicate order IDs detected in the order batch.",
                duplicate_count,
                0
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "DUPLICATE_RECORDS",
                "WARNING",
                duplicate_count,
                criticality.get("orders_daily", 3),
                evidence
            )
        )

    # RULE 3: PAYMENT RECONCILIATION MISMATCH
    payment_mismatches = quality[
        (quality["run_id"] == "RUN-INC-03") &
        (quality["rule_name"] == "payment_amount_matches_order")
    ]

    mismatch_count = int(
        payment_mismatches["failed_count"].sum()
    )

    if mismatch_count > 0:
        run_id = "RUN-INC-03"

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "data_quality_results.csv",
                "Payment amounts do not match order totals.",
                mismatch_count,
                0
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "PAYMENT_MISMATCH",
                "WARNING",
                mismatch_count,
                criticality.get("payments_reconciliation", 5),
                evidence
            )
        )

    # RULE 4: SCHEMA DRIFT
    schema_drift = config.get("schema_drift_demo", {})

    if schema_drift:
        run_id = schema_drift["run_id"]

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "pipeline_config.json",
                "Incoming field does not match the expected schema field.",
                schema_drift["incoming_field"],
                schema_drift["expected_field"]
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "SCHEMA_DRIFT",
                "FAILED",
                500,
                criticality.get("orders_ingestion", 4),
                evidence
            )
        )

    # RULE 5: LATE-ARRIVING DATA
    watermark = pd.to_datetime(
        config["last_successful_watermark"],
        utc=True
    )

    order_dates = pd.to_datetime(
        orders["order_date"],
        utc=True,
        errors="coerce"
    )

    late_mask = (
        order_dates.notna() &
        (order_dates < watermark)
    )

    late_count = int(late_mask.sum())

    if late_count > 0:
        run_id = "RUN-INC-05"

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "orders_batch.csv",
                "Order dates are earlier than the last successful watermark.",
                late_count,
                0
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "LATE_ARRIVING_DATA",
                "WARNING",
                late_count,
                criticality.get("orders_incremental", 4),
                evidence
            )
        )

    # RULE 6: DATA QUALITY THRESHOLD BREACH
    quality_run = quality[
        quality["run_id"] == "RUN-INC-06"
    ]

    checked_count = int(
        quality_run["checked_count"].sum()
    )

    failed_count = int(
        quality_run["failed_count"].sum()
    )

    failure_rate = (
        failed_count / checked_count
        if checked_count > 0
        else 0
    )

    allowed_failure_rate = thresholds[
        "max_data_quality_failure_rate"
    ]

    if failure_rate > allowed_failure_rate:
        run_id = "RUN-INC-06"

        evidence = [
            _create_evidence(
                f"{run_id}-E01",
                "data_quality_results.csv",
                "Data quality failure rate exceeds the configured threshold.",
                round(failure_rate, 4),
                allowed_failure_rate
            )
        ]

        incidents.append(
            _create_incident(
                run_id,
                "DATA_QUALITY_BREACH",
                "WARNING",
                failed_count,
                criticality.get("orders_quality_gate", 4),
                evidence
            )
        )

    # Attach calculated business impact to every incident
    for incident in incidents:
        incident["business_impact_amount"] = business_impacts.get(
            incident["incident_type"],
            0.0
        )

    return incidents
