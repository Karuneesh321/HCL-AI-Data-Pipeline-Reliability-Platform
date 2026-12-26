import pandas as pd


def calculate_quality_metrics(
    quality: pd.DataFrame
) -> pd.DataFrame:
    """Calculate metrics from existing quality-check results."""

    df = quality.copy()

    df["status"] = (
        df["status"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    checked = df["checked_count"].where(
        df["checked_count"] > 0
    )

    df["failure_percentage"] = (
        df["failed_count"] / checked * 100
    ).round(2)

    df["pass_percentage"] = (
        100 - df["failure_percentage"]
    ).round(2)

    df["has_failures"] = df["failed_count"] > 0

    df["is_failed_rule"] = df["status"].isin(
        ["FAIL", "FAILED", "ERROR"]
    )

    return df


def summarize_quality(quality: pd.DataFrame) -> dict:
    """Summarize data-quality check results."""

    return {
        "total_quality_checks": len(quality),
        "failed_quality_checks": int(
            quality["is_failed_rule"].sum()
        ),
        "checks_with_failed_records": int(
            quality["has_failures"].sum()
        ),
        "total_checked_count": int(
            quality["checked_count"].sum()
        ),
        "total_failed_count": int(
            quality["failed_count"].sum()
        ),
        "affected_runs": int(
            quality.loc[
                quality["has_failures"]
                | quality["is_failed_rule"],
                "run_id"
            ].nunique()
        )
    }


def get_quality_evidence(
    quality: pd.DataFrame, run_id: str
) -> list[dict]:
    """Generate quality-check evidence for a run."""

    relevant = quality[
        (quality["run_id"] == run_id)
        & (
            quality["has_failures"]
            | quality["is_failed_rule"]
        )
    ]

    evidence = []

    for i, (_, row) in enumerate(
        relevant.iterrows(), start=1
    ):
        evidence.append({
            "evidence_id": f"{run_id}-DQ-{i:03d}",
            "source_file": "data_quality_results.csv",
            "description": (
                f"Run: {run_id} | "
                f"Rule: {row['rule_name']} | "
                f"Status: {row['status']} | "
                f"Checked: {row['checked_count']}"
            ),
            "observed_value": (
                int(row["failed_count"])
                if pd.notna(row["failed_count"])
                else None
            ),
            "expected_value": None
        })

    return evidence