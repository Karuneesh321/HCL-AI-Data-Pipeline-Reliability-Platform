import pandas as pd


def calculate_run_metrics(runs: pd.DataFrame) -> pd.DataFrame:
    """Calculate pipeline-level observability metrics."""

    df = runs.copy()

    # Normalize pipeline status
    df["status"] = df["status"].astype("string").str.upper()

    # Calculate execution duration
    start = pd.to_datetime(
        df["start_time"], errors="coerce", utc=True
    )
    end = pd.to_datetime(
        df["end_time"], errors="coerce", utc=True
    )

    df["duration_seconds"] = (end - start).dt.total_seconds()

    # Calculate record count differences
    df["source_load_gap"] = (
        df["source_count"] - df["loaded_count"]
    )

    df["processing_gap"] = (
        df["source_count"]
        - df["processed_count"]
        - df["rejected_count"]
    )

    df["loading_gap"] = (
        df["processed_count"] - df["loaded_count"]
    )

    # Avoid division by zero
    source = df["source_count"].where(
        df["source_count"] > 0
    )

    df["load_percentage"] = (
        df["loaded_count"] / source * 100
    ).round(2)

    df["rejection_percentage"] = (
        df["rejected_count"] / source * 100
    ).round(2)

    # Identify count mismatches
    df["count_mismatch"] = (
        (df["processing_gap"] != 0)
        | (df["loading_gap"] != 0)
    )

    # Identify incomplete loads
    df["incomplete_load"] = df["loading_gap"] > 0

    return df


def summarize_runs(metrics: pd.DataFrame) -> dict:
    """Generate overall pipeline monitoring statistics."""

    return {
        "total_runs": len(metrics),
        "successful_runs": int(
            (metrics["status"] == "SUCCESS").sum()
        ),
        "failed_runs": int(
            (metrics["status"] == "FAILED").sum()
        ),
        "warning_runs": int(
            (metrics["status"] == "WARNING").sum()
        ),
        "total_source_records": int(
            metrics["source_count"].sum()
        ),
        "total_loaded_records": int(
            metrics["loaded_count"].sum()
        ),
        "total_rejected_records": int(
            metrics["rejected_count"].sum()
        ),
        "runs_with_count_mismatch": int(
            metrics["count_mismatch"].sum()
        ),
        "incomplete_runs": int(
            metrics["incomplete_load"].sum()
        ),
    }