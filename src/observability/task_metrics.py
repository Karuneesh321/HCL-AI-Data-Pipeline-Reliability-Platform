import pandas as pd


def calculate_task_metrics(tasks: pd.DataFrame) -> pd.DataFrame:
    """Calculate task-level execution metrics."""

    df = tasks.copy()

    df["task_status"] = (
        df["task_status"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # Difference between rows read and written
    df["row_difference"] = (
        df["rows_read"] - df["rows_written"]
    )

    # Identify failed tasks
    df["is_failed"] = df["task_status"] == "FAILED"

    # Identify warning tasks
    df["is_warning"] = df["task_status"] == "WARNING"

    # Identify incomplete tasks
    df["is_incomplete"] = df["task_status"].isin(
        ["FAILED", "SKIPPED", "PENDING",
         "NOT_STARTED", "RUNNING", "BLOCKED"]
    )

    # Task completion percentage
    rows_read = df["rows_read"].where(
        df["rows_read"] > 0
    )

    df["write_percentage"] = (
        df["rows_written"] / rows_read * 100
    ).round(2)

    return df


def identify_failure_stages(
    tasks: pd.DataFrame
) -> pd.DataFrame:
    """Identify failed stages for each pipeline run."""

    failed = tasks[
        tasks["task_status"] == "FAILED"
    ].copy()

    return failed[
        [
            "run_id",
            "task_id",
            "task_name",
            "task_status",
            "duration_seconds",
            "rows_read",
            "rows_written",
            "row_difference"
        ]
    ].reset_index(drop=True)


def summarize_tasks(tasks: pd.DataFrame) -> dict:
    """Generate task execution summary."""

    return {
        "total_tasks": len(tasks),
        "successful_tasks": int(
            (tasks["task_status"] == "SUCCESS").sum()
        ),
        "failed_tasks": int(
            tasks["is_failed"].sum()
        ),
        "warning_tasks": int(
            tasks["is_warning"].sum()
        ),
        "incomplete_tasks": int(
            tasks["is_incomplete"].sum()
        ),
        "total_task_duration_seconds": float(
            tasks["duration_seconds"].sum()
        )
    }