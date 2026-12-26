"""Generate deterministic synthetic inputs for HCL Hackathon Day 06.

All records are fictional. Running this script overwrites only data/raw and
reports/demo_incident_register.csv; it never touches a production system.
"""
from __future__ import annotations

import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"
SEED = 260126


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    RAW.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    # Reference dimensions used to create realistic but fully fictional retail data.
    customer_ids = [f"CUST{i:04d}" for i in range(1, 101)]
    product_ids = [f"PROD{i:04d}" for i in range(1, 51)]

    orders: list[dict] = []
    order_lookup: dict[str, dict] = {}
    watermark = datetime(2026, 12, 25, 0, 0, tzinfo=timezone.utc)
    for i in range(1, 501):
        order_id = f"ORD{i:05d}"
        product = rng.choice(product_ids)
        quantity = rng.randint(1, 8)
        unit_price = round(rng.uniform(8, 450), 2)
        discount = round(unit_price * quantity * rng.choice([0, 0.02, 0.05, 0.10]), 2)
        # Most events are current; the final 15 are intentionally late-arriving.
        if i > 485:
            event_date = watermark - timedelta(days=rng.randint(1, 4), hours=rng.randint(0, 23))
        else:
            event_date = watermark + timedelta(hours=rng.randint(0, 72))
        row = {
            "order_id": order_id,
            "customer_id": rng.choice(customer_ids),
            "product_id": product,
            "order_date": event_date.isoformat().replace("+00:00", "Z"),
            "quantity": quantity,
            "unit_price": f"{unit_price:.2f}",
            "discount": f"{discount:.2f}",
            "source_system": rng.choice(["WEBSITE", "MOBILE"]),
        }
        orders.append(row)
        order_lookup[order_id] = row

    # Deliberate quality defects: 12 negative quantities and 8 missing customer keys.
    for idx in range(12):
        orders[idx]["quantity"] = -rng.randint(1, 3)
    for idx in range(12, 20):
        orders[idx]["customer_id"] = ""

    # Twenty duplicate order IDs emulate a retry of an already processed batch.
    retry_duplicates = []
    for idx in range(20):
        duplicate = dict(orders[idx + 30])
        duplicate["source_system"] = duplicate["source_system"]
        retry_duplicates.append(duplicate)
    all_orders = orders + retry_duplicates
    write_csv(
        RAW / "orders_batch.csv",
        ["order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price", "discount", "source_system"],
        all_orders,
    )

    # 350 payment records for at least 300 orders; includes missing, duplicated,
    # non-successful, and amount-mismatched examples for reconciliation tests.
    payment_orders = [f"ORD{i:05d}" for i in range(1, 351)]
    payments: list[dict] = []
    for idx, order_id in enumerate(payment_orders):
        order = order_lookup[order_id]
        expected = float(order["quantity"]) * float(order["unit_price"]) - float(order["discount"])
        status = "SUCCESS" if idx < 320 else ("PENDING" if idx < 340 else "FAILED")
        amount = expected
        if 10 <= idx < 20:
            amount = round(expected + 25.0, 2)  # intentional amount mismatch
        payment_time = datetime(2026, 12, 25, 6, 0, tzinfo=timezone.utc) + timedelta(minutes=idx * 3)
        payments.append({
            "payment_id": f"PAY{idx + 1:05d}",
            "order_id": order_id,
            "amount": f"{amount:.2f}",
            "payment_status": status,
            "payment_time": payment_time.isoformat().replace("+00:00", "Z"),
        })
    # Eight duplicated successful payment references.
    for idx in range(8):
        duplicate = dict(payments[idx + 40])
        duplicate["payment_id"] = f"PAYDUP{idx + 1:03d}"
        payments.append(duplicate)
    write_csv(
        RAW / "payments_batch.csv",
        ["payment_id", "order_id", "amount", "payment_status", "payment_time"],
        payments,
    )

    inventory = []
    for product in product_ids:
        inventory.append({
            "product_id": product,
            "snapshot_date": "2026-12-26",
            "available_quantity": rng.randint(0, 500),
            "warehouse_id": rng.choice(["WH-NORTH", "WH-SOUTH", "WH-EAST"]),
        })
    write_csv(RAW / "inventory_snapshot.csv", ["product_id", "snapshot_date", "available_quantity", "warehouse_id"], inventory)

    run_ids = [f"RUN-INC-{i:02d}" for i in range(1, 7)]
    pipeline_runs = [
        {"run_id": run_ids[0], "pipeline_name": "orders_daily", "start_time": "2026-12-26T01:00:00Z", "end_time": "2026-12-26T01:14:00Z", "status": "FAILED", "source_count": 500, "processed_count": 500, "rejected_count": 0, "loaded_count": 320},
        {"run_id": run_ids[1], "pipeline_name": "orders_daily_retry", "start_time": "2026-12-26T02:00:00Z", "end_time": "2026-12-26T02:11:00Z", "status": "WARNING", "source_count": 500, "processed_count": 520, "rejected_count": 0, "loaded_count": 520},
        {"run_id": run_ids[2], "pipeline_name": "payments_reconciliation", "start_time": "2026-12-26T02:30:00Z", "end_time": "2026-12-26T02:43:00Z", "status": "WARNING", "source_count": 500, "processed_count": 358, "rejected_count": 0, "loaded_count": 358},
        {"run_id": run_ids[3], "pipeline_name": "orders_ingestion", "start_time": "2026-12-26T03:00:00Z", "end_time": "2026-12-26T03:06:00Z", "status": "FAILED", "source_count": 500, "processed_count": 0, "rejected_count": 500, "loaded_count": 0},
        {"run_id": run_ids[4], "pipeline_name": "orders_incremental", "start_time": "2026-12-26T03:30:00Z", "end_time": "2026-12-26T03:40:00Z", "status": "WARNING", "source_count": 500, "processed_count": 500, "rejected_count": 15, "loaded_count": 485},
        {"run_id": run_ids[5], "pipeline_name": "orders_quality_gate", "start_time": "2026-12-26T04:00:00Z", "end_time": "2026-12-26T04:12:00Z", "status": "WARNING", "source_count": 500, "processed_count": 500, "rejected_count": 20, "loaded_count": 480},
    ]
    write_csv(RAW / "pipeline_runs.csv", ["run_id", "pipeline_name", "start_time", "end_time", "status", "source_count", "processed_count", "rejected_count", "loaded_count"], pipeline_runs)

    task_rows = []
    task_templates = [
        ("extract", "SUCCESS", 120, 500, 500),
        ("transform", "SUCCESS", 240, 500, 500),
        ("load", "FAILED", 480, 500, 320),
    ]
    for run_index, run_id in enumerate(run_ids):
        for task_index, (task_name, status, duration, read_count, written_count) in enumerate(task_templates):
            actual_status = status
            actual_written = written_count
            if run_index != 0 and task_name == "load":
                actual_status = "SUCCESS" if run_index not in (3,) else "FAILED"
                actual_written = 0 if run_index == 3 else pipeline_runs[run_index]["loaded_count"]
            task_rows.append({
                "run_id": run_id,
                "task_id": f"{run_id}-T{task_index + 1}",
                "task_name": task_name,
                "task_status": actual_status,
                "duration_seconds": duration + run_index * 7,
                "rows_read": read_count,
                "rows_written": actual_written,
            })
    write_csv(RAW / "pipeline_tasks.csv", ["run_id", "task_id", "task_name", "task_status", "duration_seconds", "rows_read", "rows_written"], task_rows)

    logs = [
        {"timestamp": "2026-12-26T01:14:00Z", "run_id": run_ids[0], "stage": "LOAD", "severity": "ERROR", "error_code": "LOAD_TIMEOUT", "message": "Load timed out after 320 of 500 rows were committed to the demo target."},
        {"timestamp": "2026-12-26T02:11:00Z", "run_id": run_ids[1], "stage": "LOAD", "severity": "WARNING", "error_code": "RETRY_DUPLICATE_BATCH", "message": "Retry processed a previously seen batch; duplicate order keys detected."},
        {"timestamp": "2026-12-26T02:43:00Z", "run_id": run_ids[2], "stage": "RECONCILIATION", "severity": "ERROR", "error_code": "PAYMENT_VARIANCE", "message": "Successful payment references and order totals do not reconcile."},
        {"timestamp": "2026-12-26T03:06:00Z", "run_id": run_ids[3], "stage": "INGESTION", "severity": "ERROR", "error_code": "SCHEMA_DRIFT", "message": "Incoming field unit_cost was observed where the contract expects unit_price."},
        {"timestamp": "2026-12-26T03:40:00Z", "run_id": run_ids[4], "stage": "INCREMENTAL_LOAD", "severity": "WARNING", "error_code": "LATE_ARRIVING_DATA", "message": "15 event dates are earlier than the last successful watermark."},
        {"timestamp": "2026-12-26T04:12:00Z", "run_id": run_ids[5], "stage": "QUALITY_GATE", "severity": "WARNING", "error_code": "QUALITY_THRESHOLD_BREACH", "message": "Invalid dates, missing customer keys and negative quantities exceed the configured failure threshold."},
    ]
    write_csv(RAW / "pipeline_logs.csv", ["timestamp", "run_id", "stage", "severity", "error_code", "message"], logs)

    dq_rows = [
        {"run_id": run_ids[0], "rule_name": "loaded_count_matches_source", "checked_count": 500, "failed_count": 180, "status": "FAIL"},
        {"run_id": run_ids[1], "rule_name": "unique_order_id", "checked_count": 520, "failed_count": 20, "status": "FAIL"},
        {"run_id": run_ids[2], "rule_name": "payment_reference_unique", "checked_count": len(payments), "failed_count": 8, "status": "FAIL"},
        {"run_id": run_ids[2], "rule_name": "payment_amount_matches_order", "checked_count": 350, "failed_count": 10, "status": "FAIL"},
        {"run_id": run_ids[3], "rule_name": "schema_contract_match", "checked_count": 8, "failed_count": 1, "status": "FAIL"},
        {"run_id": run_ids[4], "rule_name": "event_after_watermark", "checked_count": 500, "failed_count": 15, "status": "FAIL"},
        {"run_id": run_ids[5], "rule_name": "order_record_validity", "checked_count": 500, "failed_count": 20, "status": "FAIL"},
    ]
    write_csv(RAW / "data_quality_results.csv", ["run_id", "rule_name", "checked_count", "failed_count", "status"], dq_rows)

    config = {
        "project_name": "NorthStar Retail Analytics - Day 06 Reliability Demo",
        "environment": "local_synthetic_demo",
        "currency": "USD",
        "source_paths": {
            "pipeline_runs": "data/raw/pipeline_runs.csv",
            "pipeline_tasks": "data/raw/pipeline_tasks.csv",
            "pipeline_logs": "data/raw/pipeline_logs.csv",
            "orders_batch": "data/raw/orders_batch.csv",
            "payments_batch": "data/raw/payments_batch.csv",
            "inventory_snapshot": "data/raw/inventory_snapshot.csv",
            "data_quality_results": "data/raw/data_quality_results.csv",
        },
        "expected_thresholds": {
            "max_data_quality_failure_rate": 0.02,
            "payment_amount_tolerance": 0.01,
            "late_arrival_lookback_days": 7,
            "severity": {
                "critical_min_affected_records": 100,
                "critical_min_business_impact_amount": 10000,
                "high_min_affected_records": 50,
                "high_min_business_impact_amount": 5000,
                "medium_min_affected_records": 10,
                "medium_min_business_impact_amount": 1000
            }
        },
        "retry_limit": 2,
        "last_successful_watermark": "2026-12-25T00:00:00Z",
        "pipeline_criticality": {"orders_daily": 5, "payments_reconciliation": 5, "orders_ingestion": 4, "orders_incremental": 4, "orders_quality_gate": 4},
        "allowed_recovery_operations": ["deduplicate_staging_copy", "quarantine_invalid_rows", "replay_to_temporary_target"],
        "schema_contracts": {
            "orders_batch": {"order_id": "string", "customer_id": "string", "product_id": "string", "order_date": "datetime", "quantity": "integer", "unit_price": "decimal", "discount": "decimal", "source_system": "string"}
        },
        "schema_drift_demo": {
            "run_id": run_ids[3],
            "expected_field": "unit_price",
            "incoming_field": "unit_cost",
            "expected_type": "decimal",
            "incoming_type": "string",
            "note": "Synthetic schema-drift evidence is represented by the run log and this explicit contract comparison probe."
        },
        "notes": [
            "All records are synthetic and generated with a fixed random seed.",
            "The raw order file contains 500 unique business orders plus 20 retry duplicates (520 rows total).",
            "The raw payment file contains 350 base payment records plus 8 duplicate payment references (358 rows total).",
            "The order file intentionally contains 12 negative quantities, 8 missing customer keys and 15 late-arriving event dates.",
            "Do not connect this demo to production systems. Raw files must remain unchanged during recovery simulations."
        ]
    }
    (RAW / "pipeline_config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    # This is a dashboard/demo contract fixture only, not a replacement for the
    # incident detector owned by the Reliability Engineer.
    demo_incidents = [
        {"incident_id": "INC-01", "run_id": run_ids[0], "incident_type": "PARTIAL_LOAD", "title": "Partial pipeline load", "pipeline_status": "FAILED", "affected_records": 180, "business_impact_amount": 18500, "pipeline_criticality": 5, "evidence_count": 3, "status": "OPEN", "summary": "500 source rows but only 320 were loaded."},
        {"incident_id": "INC-02", "run_id": run_ids[1], "incident_type": "DUPLICATE_BATCH", "title": "Duplicate batch after retry", "pipeline_status": "WARNING", "affected_records": 20, "business_impact_amount": 4200, "pipeline_criticality": 5, "evidence_count": 3, "status": "OPEN", "summary": "Twenty duplicate order business keys are present after retry."},
        {"incident_id": "INC-03", "run_id": run_ids[2], "incident_type": "PAYMENT_MISMATCH", "title": "Payment reconciliation mismatch", "pipeline_status": "WARNING", "affected_records": 18, "business_impact_amount": 7600, "pipeline_criticality": 5, "evidence_count": 4, "status": "INVESTIGATING", "summary": "Missing, duplicated and amount-mismatched payment references require reconciliation."},
        {"incident_id": "INC-04", "run_id": run_ids[3], "incident_type": "SCHEMA_DRIFT", "title": "Schema drift", "pipeline_status": "FAILED", "affected_records": 500, "business_impact_amount": 0, "pipeline_criticality": 4, "evidence_count": 2, "status": "OPEN", "summary": "Incoming unit_cost differs from the expected unit_price contract."},
        {"incident_id": "INC-05", "run_id": run_ids[4], "incident_type": "LATE_ARRIVING_DATA", "title": "Late-arriving data", "pipeline_status": "WARNING", "affected_records": 15, "business_impact_amount": 900, "pipeline_criticality": 4, "evidence_count": 2, "status": "OPEN", "summary": "Fifteen event dates are earlier than the successful watermark."},
        {"incident_id": "INC-06", "run_id": run_ids[5], "incident_type": "QUALITY_THRESHOLD_BREACH", "title": "Data-quality threshold breach", "pipeline_status": "WARNING", "affected_records": 20, "business_impact_amount": 1300, "pipeline_criticality": 4, "evidence_count": 3, "status": "OPEN", "summary": "Record-quality failures exceed the configured 2% threshold."},
    ]
    write_csv(REPORTS / "demo_incident_register.csv", list(demo_incidents[0].keys()), demo_incidents)

    print("Synthetic inputs generated successfully.")
    print(f"Orders: {len(all_orders)} rows ({len(orders)} unique order IDs before retry duplicates)")
    print(f"Payments: {len(payments)} rows")
    for path in sorted(RAW.iterdir()):
        print(f"- {path.name}: {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
