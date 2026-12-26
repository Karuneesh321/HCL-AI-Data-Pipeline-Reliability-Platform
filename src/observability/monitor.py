import json
import pandas as pd

from src.ingestion.load_inputs import load_inputs

from .run_metrics import (
    calculate_run_metrics,
    summarize_runs
)

from .task_metrics import (
    calculate_task_metrics,
    identify_failure_stages,
    summarize_tasks
)

from .log_analysis import (
    analyze_logs,
    summarize_logs,
    get_log_evidence
)

from .quality_metrics import (
    calculate_quality_metrics,
    summarize_quality,
    get_quality_evidence
)


def build_observability_report(data=None):
    """Build a consolidated pipeline monitoring report."""

    if data is None:
        data = load_inputs()

    runs = calculate_run_metrics(data["pipeline_runs"])
    tasks = calculate_task_metrics(data["pipeline_tasks"])
    logs = analyze_logs(data["pipeline_logs"])
    quality = calculate_quality_metrics(
        data["data_quality_results"]
    )

    failures = identify_failure_stages(tasks)

    run_reports = []

    for _, run in runs.iterrows():

        run_id = str(run["run_id"])

        run_tasks = tasks[tasks["run_id"] == run_id]
        run_logs = logs[logs["run_id"] == run_id]
        run_quality = quality[quality["run_id"] == run_id]

        failed_tasks = failures[
            failures["run_id"] == run_id
        ]

        error_logs = run_logs[run_logs["is_error"]]

        evidence = (
            get_log_evidence(logs, run_id)
            + get_quality_evidence(quality, run_id)
        )

        # Add evidence for record count differences
        for field, description in [
            ("source_load_gap", "Source-to-load gap"),
            ("processing_gap", "Processing count gap"),
            ("loading_gap", "Processed-to-loaded gap")
        ]:
            value = run[field]

            if pd.notna(value) and value != 0:
                evidence.append({
                    "evidence_id": f"{run_id}-{field}",
                    "source_file": "pipeline_runs.csv",
                    "description": f"{run_id}: {description}",
                    "observed_value": int(value),
                    "expected_value": None
                })

        # Add failed-task evidence
        for _, task in failed_tasks.iterrows():
            evidence.append({
                "evidence_id": str(task["task_id"]),
                "source_file": "pipeline_tasks.csv",
                "description": (
                    f"{run_id}: Task "
                    f"{task['task_name']} failed"
                ),
                "observed_value": "FAILED",
                "expected_value": "SUCCESS"
            })

        report = {
            "run_id": run_id,
            "pipeline_name": run["pipeline_name"],
            "pipeline_status": run["status"],
            "duration_seconds": run["duration_seconds"],
            "source_count": run["source_count"],
            "processed_count": run["processed_count"],
            "rejected_count": run["rejected_count"],
            "loaded_count": run["loaded_count"],
            "source_load_gap": run["source_load_gap"],
            "processing_gap": run["processing_gap"],
            "loading_gap": run["loading_gap"],
            "load_percentage": run["load_percentage"],
            "rejection_percentage": run["rejection_percentage"],
            "count_mismatch": run["count_mismatch"],
            "incomplete_load": run["incomplete_load"],
            "failed_stages": (
                failed_tasks["task_name"]
                .dropna().unique().tolist()
            ),
            "error_log_stages": (
                error_logs["stage"]
                .dropna().unique().tolist()
            ),
            "error_codes": (
                error_logs["error_code"]
                .dropna().unique().tolist()
            ),
            "incomplete_stages": (
                run_tasks.loc[
                    run_tasks["is_incomplete"],
                    "task_name"
                ].dropna().unique().tolist()
            ),
            "task_summary": summarize_tasks(run_tasks),
            "log_summary": summarize_logs(run_logs),
            "quality_summary": summarize_quality(run_quality),
            "evidence": evidence
        }

        run_reports.append(report)

    return {
        "run_summary": summarize_runs(runs),
        "task_summary": summarize_tasks(tasks),
        "log_summary": summarize_logs(logs),
        "quality_summary": summarize_quality(quality),
        "run_reports": run_reports
    }


def generate_monitoring_report(data=None):
    """Return a JSON-compatible monitoring report."""

    report = build_observability_report(data)

    # Convert Pandas and NumPy values into JSON-safe values
    return json.loads(
        pd.Series(report).to_json()
    )


if __name__ == "__main__":

    report = generate_monitoring_report()

    print(json.dumps(report, indent=4))