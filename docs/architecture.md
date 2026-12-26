# Day 06 – Architecture and Data Flow

## Architecture overview

```mermaid
flowchart TD
    A[Eight synthetic CSV/JSON input files] --> B[Karunesh: ingestion and normalization]
    B --> C[Khushi: pipeline observability]
    B --> D[Prajana: deterministic incident detection]
    C --> D
    D --> E[Prajana: business impact calculations]
    E --> F[Karunesh: severity and prioritisation]
    F --> G[Deekshith: AI diagnosis and fallback]
    G --> H[Ankit: recovery planner and approval gate]
    H --> I[Ankit: local recovery simulation]
    I --> J[Ankit: post-recovery verification and audit]
    C --> K[Karunesh: Streamlit console]
    F --> K
    G --> K
    J --> K
```

## Eight input files

| File | Content | Rows in generated sample |
|---|---|---:|
| `pipeline_runs.csv` | Pipeline run metadata and row counts | 6 |
| `pipeline_tasks.csv` | Task-level status and metrics | 18 |
| `pipeline_logs.csv` | Scenario evidence logs | 6 |
| `orders_batch.csv` | Orders, including retry duplicates and quality defects | 520 |
| `payments_batch.csv` | Payment references, statuses and amounts | 358 |
| `inventory_snapshot.csv` | Product inventory snapshot | 50 |
| `data_quality_results.csv` | Failed rule counts per scenario | 7 |
| `pipeline_config.json` | Thresholds, paths, watermark, schema and permitted operations | 1 JSON object |

The data generator uses a fixed random seed so every teammate can reproduce the same sample.

## Dependency and handoff sequence

1. **Karunesh → Khushi/Prajana:** publish the input package, column schemas and normalized DataFrames.
2. **Khushi → Prajana/Karunesh:** publish run metrics, task statuses, failure-stage details and log evidence.
3. **Prajana → Karunesh/Deekshith:** publish incident records and calculated business impact.
4. **Karunesh → Deekshith:** publish severity and priority rank.
5. **Deekshith → Ankit:** publish structured diagnosis and advisory recovery recommendations.
6. **Ankit → Karunesh:** publish approval events, recovery outputs, audit records and verification scorecards.
7. **All → Karunesh:** provide tests and pull requests for final Streamlit integration.

## Shared incident contract

The canonical machine-readable contract is `config/incident_contract.json`.

Required fields:

```json
{
  "incident_id": "INC-01",
  "run_id": "RUN-INC-01",
  "incident_type": "PARTIAL_LOAD",
  "pipeline_status": "FAILED",
  "affected_records": 180,
  "business_impact_amount": 18500.00,
  "pipeline_criticality": 5,
  "evidence": []
}
```

Prajana owns deterministic incident detection and numerical impact. Karunesh owns the severity classification and ranking fields. Deekshith owns the optional AI diagnosis fields. Ankit owns recovery and verification fields.

## Severity and priority formula

### Severity thresholds

Thresholds are configurable in `data/raw/pipeline_config.json`.

- **Critical:** failed pipeline with at least 100 affected records, or business impact at/above 10,000.
- **High:** failed pipeline, or at least 50 affected records, or impact at/above 5,000.
- **Medium:** at least 10 affected records, or impact at/above 1,000.
- **Low:** none of the above thresholds reached.

### Priority score (0–100)

`severity weight + affected-record contribution + financial-impact contribution + pipeline-criticality contribution`

- Severity: Critical 40, High 30, Medium 20, Low 10.
- Affected records: `min(30, affected_records × 0.1)`.
- Financial impact: `min(20, business_impact_amount ÷ 500)`.
- Pipeline criticality: `min(5, max(1, criticality)) × 2`.

This is a transparent prototype ranking formula and should be tuned only through a documented team decision.

## Safety boundaries

- Synthetic local data only; no HCL or production system connections.
- Ingestion reads raw files and normalizes them in memory.
- Raw input files must never be changed by recovery simulations.
- Recovery output goes to separate staging/recovery/quarantine locations.
- Human approval is required before any state-changing simulation.
- AI output is advisory. It cannot execute SQL, shell commands or recovery functions.
