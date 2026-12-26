# Data Pipeline Reliability Platform Architecture

> **Implementation status:** This repository currently provides a synthetic data generator, a read-only ingestion and normalization module, schema comparison, deterministic severity and prioritization, and a Streamlit dashboard scaffold. The six live incident rules, AI diagnosis, recovery planning and simulation, approval audit, and post-recovery verification are designed integration stages and are not yet implemented as runnable modules. The diagram shows both the current foundation and the target workflow.

## Architecture diagram

```mermaid
flowchart TD
    A["Synthetic input package<br/>8 CSV/JSON files in data/raw"] --> B["Read and normalize inputs<br/>src/ingestion/load_inputs.py<br/>7 DataFrames + JSON config"]
    B --> C["Build ingestion report<br/>row counts, warnings, raw_files_modified=false"]
    B --> D["Pipeline observability<br/>runs, tasks, logs, row counts,<br/>duration and failures<br/>Currently read/displayed from inputs"]
    C --> D
    D --> E["Deterministic incident detection<br/>Target: six Python rule families"]
    E --> F["Incident contract<br/>config/incident_contract.json<br/>IDs, status, affected rows, impact, evidence"]
    F --> G["Severity and business impact assessment<br/>Impact/detection rules are planned;<br/>severity and priority are implemented"]
    G --> H["AI root-cause diagnosis and<br/>recovery recommendations<br/>Advisory only; Gemini with fallback is planned"]
    H --> I["Recovery plan<br/>Allowed operations and isolated output targets"]
    I --> J{"Human approval?"}
    J -- "Rejected" --> K["Record rejection and reason<br/>Audit event; no recovery simulation"]
    J -- "Approved" --> L["Controlled local recovery simulation<br/>Write staging/recovery/quarantine output separately"]
    L --> M{"Verification passed?"}
    M -- "Yes" --> N["Successful recovery<br/>Verified after-metrics and status"]
    M -- "No" --> O["Unsuccessful recovery<br/>Capture failed checks and retain evidence"]
    K --> P["Recovery effectiveness scorecard<br/>and audit trail<br/>Planned integration"]
    N --> P
    O --> P
    D --> Q["Streamlit reliability dashboard<br/>dashboard/app.py<br/>Current pipeline/input views and demo incidents"]
    G --> Q
    H -. "Planned integration" .-> Q
    P -. "Planned integration" .-> Q

    subgraph Detection["Six deterministic incident families — planned live detector"]
        E1["Partial pipeline load<br/>Compare source, processed and loaded counts;<br/>inspect failed task and load logs"]
        E2["Duplicate batch after retry<br/>Check repeated order/payment keys and retry evidence"]
        E3["Payment reconciliation mismatch<br/>Compare successful payment references and amounts<br/>with order totals; apply configured tolerance"]
        E4["Schema drift<br/>Compare incoming columns/types with schema contract"]
        E5["Late-arriving data<br/>Compare event timestamps with successful watermark<br/>and configured lookback"]
        E6["Data quality threshold breach<br/>Calculate failed/checked rate and compare<br/>with configured maximum"]
    end
    E -. "Rule evidence" .-> E1
    E -. "Rule evidence" .-> E2
    E -. "Rule evidence" .-> E3
    E -. "Rule evidence" .-> E4
    E -. "Rule evidence" .-> E5
    E -. "Rule evidence" .-> E6
```

## Architecture components

### 1. Synthetic source package

[`scripts/generate_synthetic_data.py`](../scripts/generate_synthetic_data.py) creates deterministic fictional data in `data/raw/`. The eight inputs are `pipeline_runs.csv`, `pipeline_tasks.csv`, `pipeline_logs.csv`, `orders_batch.csv`, `payments_batch.csv`, `inventory_snapshot.csv`, `data_quality_results.csv`, and `pipeline_config.json`. They contain run and task telemetry, log evidence, business records, quality results, thresholds, watermark, and schema contract data. The generator also creates `reports/demo_incident_register.csv`, which is a dashboard fixture rather than detector output.

### 2. Ingestion and normalization

[`src/ingestion/load_inputs.py`](../src/ingestion/load_inputs.py) exposes `load_inputs(input_dir=None)`. It reads the seven CSVs into Pandas DataFrames and the JSON config into a dictionary, checks required files and columns, normalizes string, numeric, and datetime values in memory, and reports row counts and warnings. `InputPackageError` describes missing or invalid required inputs. `compare_columns(actual_columns, expected_columns)` reports added and missing fields. The loader does not write to the source files; it reports `raw_files_modified: False`.

### 3. Pipeline observability

The input package carries runs, tasks, and logs. The current dashboard displays pipeline run status, calculated load gap/rate, task details, and logs. Run metadata includes start/end times and source, processed, rejected, and loaded counts; task metadata includes status, duration, rows read, and rows written. These fields support visibility into duration, volume, and failures. A separate observability processing module is not present yet.

### 4. Deterministic incident detection

The six incident families below are represented in generated scenario evidence and in the demo incident fixture. A live deterministic detector that evaluates these rules and emits incident-contract records is planned; the current project does not claim that it is implemented. Rules and numeric outputs belong in Python logic, based on input records and configured thresholds:

| Incident | Deterministic evidence and detection approach |
|---|---|
| Partial pipeline load | Compare source, processed, rejected, and loaded counts; identify a gap and correlate it with failed task status or load error logs. |
| Duplicate batch after retry | Count duplicate business keys in orders/payments and correlate duplicates with retry run/log evidence. |
| Payment reconciliation mismatch | Match payment references to orders; compare successful payment amounts with calculated order totals using `payment_amount_tolerance`; flag missing, duplicate, or out-of-tolerance matches. |
| Schema drift | Compare incoming columns and types with configured schema contracts. The loader's `compare_columns` helper reports column differences; the synthetic example records `unit_cost` in place of `unit_price`. |
| Late-arriving data | Compare event dates with `last_successful_watermark` and configured `late_arrival_lookback_days`. |
| Data quality threshold breach | Calculate failed rows divided by checked rows for quality rules and compare with `max_data_quality_failure_rate`; also retain rule-level evidence. |

### 5. Incident contract, severity, and impact

[`config/incident_contract.json`](../config/incident_contract.json) defines required incident fields: IDs, incident type, pipeline status, affected records, business impact amount, pipeline criticality, and evidence. Evidence should refer to a source file, run/task, log, or validation rule.

[`src/severity/prioritizer.py`](../src/severity/prioritizer.py) implements `classify_severity`, `calculate_priority_score`, and `prioritize_incidents`. Severity uses configured thresholds and incident fields; priority combines severity, affected records, impact, and pipeline criticality. The six incident rules and business-impact calculations are not implemented in the current repository. Business impact must be calculated deterministically by Python/SQL rules, never estimated by AI.

### 6. AI diagnosis and recommendations

The planned AI stage receives structured incident evidence and severity context, then returns an explanatory root-cause hypothesis and recovery recommendations. Gemini API integration with a fallback is part of the target stack, but no AI diagnosis module currently exists. AI output is advisory and must not directly execute SQL, shell commands, or recovery actions. Deterministic Python rules remain responsible for detection, counts, thresholds, financial metrics, severity, and verification measurements.

### 7. Recovery planning, approval, and simulation

The planned recovery planner converts evidence and recommendations into a bounded plan using configured permitted operations, such as deduplicating a staging copy, quarantining invalid rows, or replaying to a temporary target. A human must approve or reject the specific plan before any state-changing simulation. Rejection records the decision and reason and skips the simulation. Approval permits only the controlled local simulation described by the plan.

Recovery must preserve the original source files. It reads from source and writes results to separate staging, recovery, or quarantine output locations. No production connection or live production change is part of this synthetic prototype. The planner, approval interface, and simulator are planned integration work, not current functionality.

### 8. Verification, scorecard, and audit trail

After an approved simulation, planned deterministic checks compare before/after counts and applicable quality, reconciliation, schema, and watermark conditions. The outcome is explicitly successful when required checks pass and unsuccessful when they fail. Both outcomes retain evidence and feed a recovery-effectiveness scorecard. The audit trail should capture incident and plan IDs, decision and actor/time, operation, output references, before/after measurements, verification result, and failure details where applicable. These components are planned and are not currently implemented.

### 9. Streamlit reliability dashboard

[`dashboard/app.py`](../dashboard/app.py) is the current Streamlit console scaffold. It loads inputs through `load_inputs`, ranks the fixture through `prioritize_incidents`, and provides Overview, Pipeline Monitor, Incident Center, and Input Package views. The incident register is explicitly `reports/demo_incident_register.csv`; the UI says AI and recovery controls are not connected and performs no recovery action. Connecting live detector, diagnosis, approval, audit, and verification results is planned.

## End-to-end data flow

1. Run the fixed-seed generator to create the synthetic input package and demo incident fixture.
2. `load_inputs` reads all eight files, validates required fields, normalizes values in memory, and returns seven DataFrames, the parsed config, and an ingestion report. Raw files remain unchanged.
3. Run/task/log fields provide operational context: run and task status, counts, duration, and error evidence.
4. In the target workflow, deterministic Python detection rules evaluate the six incident families and emit records using the shared incident contract. Each record links evidence to its source.
5. Deterministic business-impact calculations and the implemented severity/prioritization logic add impact and ranking context.
6. The planned AI component explains likely causes and suggests bounded recovery options. It cannot call tools or execute actions.
7. A human reviews and approves or rejects a concrete recovery plan. Rejected plans are audited without simulation; approved plans enter the controlled local simulator.
8. The simulator writes only to separate output locations. Deterministic post-recovery checks mark the result successful or unsuccessful and record measurements.
9. The scorecard and audit data, along with pipeline and incident views, are intended for dashboard integration. Today the dashboard shows foundation data and demo incidents only.

## Technology stack

| Technology | Role in this project |
|---|---|
| Python | Generator, ingestion, normalization, deterministic rules, severity, orchestration, and tests. |
| Pandas | CSV DataFrames, normalization, tabular incident and pipeline data. |
| NumPy | Available numerical dependency for array/numeric operations; no current dedicated module uses it directly. |
| SQLite | Listed target dependency for local structured state or audit storage; no current SQLite integration is present. |
| Streamlit | Implemented dashboard scaffold in `dashboard/app.py`. |
| Plotly | Listed dashboard visualization dependency; current scaffold uses Streamlit charts and tables, with richer Plotly integration not yet present. |
| Gemini API with fallback | Planned advisory diagnosis and recovery recommendation integration; not currently implemented. |
| Pytest | Foundation tests in `tests/test_foundation.py` cover input loading, synthetic scenarios, schema comparison, severity, and prioritization. They do not validate the planned recovery workflow. |

The declared dependencies are in [`requirements.txt`](../requirements.txt). Presence in the dependency list does not imply a component is integrated.

## Reliability, safety, and error handling

- **Input validation:** The loader raises `InputPackageError` for missing files, missing required columns, empty CSVs, invalid JSON, or a non-object config. Numeric and datetime parse failures become warnings; unexpected columns are reported. Schema drift is surfaced rather than silently renaming source fields.
- **Deterministic metrics:** Detection, severity, impact amounts, and verification measurements must be reproducible Python calculations over the supplied evidence. AI text is not a source of numeric truth.
- **Read-only sources:** Ingestion never modifies raw files. Recovery simulations preserve original inputs and write to separate local output directories.
- **Human control:** A named human approval decision gates every simulated state change. Rejection records a reason and stops before simulation.
- **Bounded AI role:** AI may explain and recommend. It cannot execute SQL, shell commands, or recovery operations.
- **Outcome handling:** Verification explicitly records pass/fail checks. Failed recovery remains visible with evidence and can be audited; it is not silently treated as successful.
- **Dashboard resilience:** `dashboard/app.py` catches input-load errors, shows an actionable message, and stops rendering dependent views. The incident fixture is labelled as demo data so it is not confused with live detection.
- **Local synthetic scope:** The project is a fictional local demonstration and has no production-system connection.
