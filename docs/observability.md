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

## Testing

- Automated tests: 18
- Passed: 18
- Failed: 0
- Pass rate: 100%
- Reconciliation definitions validated.
- Zero source count handling verified.
- Input DataFrame preservation verified.
- JSON serialization verified.

## Generated Reports

- reports/observability/monitoring_report.json
- reports/observability/run_metrics.csv
- reports/observability/task_metrics.csv
- reports/observability/testing_report.txt

## Safety

Raw input files remain unchanged. All metrics are calculated deterministically using Python and Pandas without AI dependency.

## Known Limitations
- Count definitions confirmed by the team leader.
- Monitoring reports require regeneration after
  the corrected synthetic input data is published.
- Task-level failure stages and log-reported error stages are preserved separately.
- Current automated tests validate the supplied synthetic dataset; additional edge-case testing is required.

## Team Handoff

The consolidated monitoring report provides run metrics, task summaries, failure stages, error codes, quality results and contract-compatible evidence for incident detection and dashboard integration.