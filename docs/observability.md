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

- Total automated tests: 20
- Passed: 20
- Failed: 0
- Pass rate: 100%
- Original observability tests: 12
- Edge-case tests: 3
- Reconciliation definition tests: 3
- Actual dataset reconciliation tests: 2

## Final Reconciliation Verification

| Metric | INC-05 | INC-06 |
|---|---:|---:|
| Source count | 500 | 500 |
| Processed count | 485 | 480 |
| Rejected count | 15 | 20 |
| Loaded count | 485 | 480 |
| Processing gap | 0 | 0 |
| Loading gap | 0 | 0 |

Both corrected incidents have been successfully
validated against the actual input dataset.

All three monitoring reports have been regenerated
using the corrected source data.
## Generated Reports

- reports/observability/monitoring_report.json
- reports/observability/run_metrics.csv
- reports/observability/task_metrics.csv
- reports/observability/testing_report.txt

## Safety

Raw input files remain unchanged. All metrics are calculated deterministically using Python and Pandas without AI dependency.


## Team Handoff

The consolidated monitoring report provides run metrics, task summaries, failure stages, error codes, quality results and contract-compatible evidence for incident detection and dashboard integration.