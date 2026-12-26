# Pipeline Observability Engine

## Owner
Khushi – Pipeline Observability Engineer

## Objective
Monitor pipeline execution, calculate run and task metrics, identify failed stages, analyse logs and summarize data-quality results.

## Implemented Modules

- run_metrics.py – Pipeline duration, record counts and count-gap calculations.
- task_metrics.py – Task execution metrics and failure-stage identification.
- log_analysis.py – Error and warning analysis with supporting evidence.
- quality_metrics.py – Data-quality monitoring and evidence generation.
- monitor.py – Consolidated observability report.

## Integration Interface

```python
from src.observability import generate_monitoring_report

report = generate_monitoring_report()
```

## Results

- Pipeline runs monitored: 6
- Failed runs: 2
- Warning runs: 4
- Source records: 3,000
- Loaded records: 2,163
- Rejected records: 535
- Error logs: 3
- Warning logs: 3

## Testing

- Automated tests: 12
- Passed: 12
- Failed: 0
- Initial execution time: 3.11 seconds

## Generated Reports

- reports/observability/monitoring_report.json
- reports/observability/run_metrics.csv
- reports/observability/task_metrics.csv
- reports/observability/testing_report.txt

## Safety

Raw input files remain unchanged. All metrics are calculated deterministically using Python and Pandas without AI dependency.

## Known Limitations

- Processed and rejected count semantics require confirmation.
- Task-level failure stages and log-reported error stages are preserved separately.
- Current automated tests validate the supplied synthetic dataset; additional edge-case testing is required.

## Team Handoff

The consolidated monitoring report provides run metrics, task summaries, failure stages, error codes, quality results and contract-compatible evidence for incident detection and dashboard integration.