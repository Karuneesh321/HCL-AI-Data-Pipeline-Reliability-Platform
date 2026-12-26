
import pytest
import pandas as pd
import json

from src.ingestion.load_inputs import load_inputs
from src.observability import generate_monitoring_report
from src.observability.run_metrics import calculate_run_metrics
from src.observability.task_metrics import calculate_task_metrics


@pytest.fixture(scope="module")
def report():
    return generate_monitoring_report(load_inputs())


def get_run(report, run_id):
    return next(
        run for run in report["run_reports"]
        if run["run_id"] == run_id
    )


def test_total_pipeline_runs(report):
    assert report["run_summary"]["total_runs"] == 6


def test_failed_pipeline_runs(report):
    assert report["run_summary"]["failed_runs"] == 2


def test_warning_pipeline_runs(report):
    assert report["run_summary"]["warning_runs"] == 4


def test_partial_load(report):
    run = get_run(report, "RUN-INC-01")
    assert run["source_count"] == 500
    assert run["loaded_count"] == 320
    assert run["source_load_gap"] == 180


def test_load_percentage(report):
    run = get_run(report, "RUN-INC-01")
    assert run["load_percentage"] == 64.0


def test_duplicate_batch_indicator(report):
    run = get_run(report, "RUN-INC-02")
    assert run["loaded_count"] == 520
    assert run["load_percentage"] == 104.0


def test_failure_stage(report):
    run = get_run(report, "RUN-INC-01")
    assert "load" in run["failed_stages"]


def test_schema_drift_evidence(report):
    run = get_run(report, "RUN-INC-04")
    assert "SCHEMA_DRIFT" in run["error_codes"]
    assert "INGESTION" in run["error_log_stages"]


def test_log_summary(report):
    assert report["log_summary"]["error_logs"] == 3
    assert report["log_summary"]["warning_logs"] == 3


def test_quality_evidence(report):
    run = get_run(report, "RUN-INC-06")

    assert any(
        evidence["source_file"] == "data_quality_results.csv"
        and evidence["observed_value"] == 20
        for evidence in run["evidence"]
    )


def test_evidence_contract(report):
    required_fields = {
        "evidence_id",
        "source_file",
        "description",
        "observed_value",
        "expected_value"
    }

    for run in report["run_reports"]:
        assert run["evidence"]

        for evidence in run["evidence"]:
            assert required_fields.issubset(evidence)


def test_consolidated_report(report):
    assert "run_summary" in report
    assert "task_summary" in report
    assert "log_summary" in report
    assert "quality_summary" in report
    assert "run_reports" in report


def test_zero_source_count():
    data = load_inputs()["pipeline_runs"].head(1).copy()

    data["source_count"] = 0
    data["processed_count"] = 0
    data["loaded_count"] = 0
    data["rejected_count"] = 0

    result = calculate_run_metrics(data)

    assert pd.isna(result.iloc[0]["load_percentage"])
    assert pd.isna(result.iloc[0]["rejection_percentage"])


def test_raw_data_unchanged():
    data = load_inputs()["pipeline_runs"]
    original = data.copy(deep=True)

    calculate_run_metrics(data)

    pd.testing.assert_frame_equal(data, original)


def test_json_serialization(report):
    result = json.dumps(report, allow_nan=False)
    assert isinstance(result, str)


@pytest.mark.parametrize(
    "source, processed, rejected, loaded",
    [
        (500, 0, 500, 0),
        (500, 485, 15, 485),
        (500, 480, 20, 480)
    ]
)
def test_reconciliation_definition(
    source, processed, rejected, loaded
):
    data = load_inputs()["pipeline_runs"].head(1).copy()

    data["source_count"] = source
    data["processed_count"] = processed
    data["rejected_count"] = rejected
    data["loaded_count"] = loaded

    result = calculate_run_metrics(data).iloc[0]

    assert result["processing_gap"] == 0
    assert result["loading_gap"] == 0
    assert not result["count_mismatch"]
    assert not result["incomplete_load"]


# Actual dataset reconciliation tests
@pytest.mark.parametrize(
    "run_id, expected_processed, expected_rejected",
    [
        ("RUN-INC-05", 485, 15),
        ("RUN-INC-06", 480, 20)
    ]
)
def test_actual_dataset_reconciliation(
    run_id, expected_processed, expected_rejected
):
    data = load_inputs()
    metrics = calculate_run_metrics(data["pipeline_runs"])

    row = metrics.loc[metrics["run_id"] == run_id].iloc[0]

    assert row["source_count"] == 500
    assert row["processed_count"] == expected_processed
    assert row["rejected_count"] == expected_rejected
    assert row["loaded_count"] == expected_processed

    assert row["processing_gap"] == 0
    assert row["loading_gap"] == 0
    assert not row["count_mismatch"]
    assert not row["incomplete_load"]
