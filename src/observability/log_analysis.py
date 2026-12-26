import pandas as pd


def analyze_logs(logs: pd.DataFrame) -> pd.DataFrame:
    """Normalize and classify pipeline log records."""

    df = logs.copy()

    df["severity"] = (
        df["severity"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    df["is_error"] = df["severity"].isin(
        ["ERROR", "CRITICAL", "FATAL"]
    )

    df["is_warning"] = df["severity"].isin(
        ["WARNING", "WARN"]
    )

    return df.sort_values(
        ["run_id", "timestamp"]
    ).reset_index(drop=True)


def extract_error_logs(logs: pd.DataFrame) -> pd.DataFrame:
    """Extract error and critical log records."""

    return logs[logs["is_error"]].copy()


def extract_warning_logs(logs: pd.DataFrame) -> pd.DataFrame:
    """Extract warning log records."""

    return logs[logs["is_warning"]].copy()


def summarize_logs(logs: pd.DataFrame) -> dict:
    """Generate overall log statistics."""

    return {
        "total_logs": len(logs),
        "error_logs": int(logs["is_error"].sum()),
        "warning_logs": int(logs["is_warning"].sum()),
        "info_logs": int(
            (logs["severity"] == "INFO").sum()
        ),
        "affected_runs": int(
            logs.loc[
                logs["is_error"] | logs["is_warning"],
                "run_id"
            ].nunique()
        )
    }


def get_log_evidence(
    logs: pd.DataFrame, run_id: str
) -> list[dict]:
    """Generate evidence compatible with the incident contract."""

    relevant = logs[
        (logs["run_id"] == run_id)
        & (logs["is_error"] | logs["is_warning"])
    ]

    evidence = []

    for i, (_, row) in enumerate(
        relevant.iterrows(), start=1
    ):
        evidence.append({
            "evidence_id": f"{run_id}-LOG-{i:03d}",
            "source_file": "pipeline_logs.csv",
            "description": (
                f"Run: {run_id} | "
                f"Time: {row['timestamp']} | "
                f"Stage: {row['stage']} | "
                f"Severity: {row['severity']} | "
                f"Error code: {row['error_code']}"
            ),
            "observed_value": str(row["message"]),
            "expected_value": None
        })

    return evidence