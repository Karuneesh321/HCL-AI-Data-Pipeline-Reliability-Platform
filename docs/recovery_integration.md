# Recovery Module Integration

## End-to-end architecture

The recovery integration consumes the synthetic package without writing into `data/raw/`:

1. `src.ingestion.load_inputs.load_inputs()` reads and normalizes the seven CSV files and JSON configuration.
2. `src.observability.monitor.build_observability_report(data)` creates per-run and aggregate run, task, log, quality, and evidence summaries.
3. `src.reliability.detect_incidents(data)` applies deterministic Python rules and returns the six canonical incident types: `PARTIAL_LOAD`, `DUPLICATE_BATCH`, `PAYMENT_MISMATCH`, `SCHEMA_DRIFT`, `LATE_ARRIVING_DATA`, and `DATA_QUALITY_BREACH`.
4. `src.ai_diagnosis.diagnose_incident(incident, use_ai=False)` returns a structured deterministic diagnosis for offline tests. Gemini may be used when enabled, with deterministic fallback on errors; diagnosis is advisory in either mode.
5. `RecoveryWorkflow.prepare_ai_recovery(incident, diagnosis, requested_by)` validates the diagnosis, uses the deterministic `generate_recovery_plan()` planner, records the recommendation and approval request, and leaves the request pending.
6. A human approves or rejects the approval index. The workflow refuses a simulation unless the recorded request is approved and includes an approver identity.
7. An approved workflow runs a local duplicate-removal or invalid-record quarantine simulation into a separate output directory. The raw input is read-only.
8. `RecoveryVerifier` checks record-count consistency and operation-specific output conditions. The workflow writes simulation and verification events to its SQLite audit database.

```mermaid
flowchart TD
    A["load_inputs()"] --> B["build_observability_report(data)"]
    A --> C["detect_incidents(data)"]
    B --> C
    C --> D["diagnose_incident(incident)"]
    D --> E["prepare_ai_recovery(incident, diagnosis)"]
    E --> F{"Human decision"}
    F -- "Reject" --> G["Audit rejection; stop"]
    F -- "Approve" --> H["RecoverySimulator writes separate outputs"]
    H --> I["RecoveryVerifier checks results"]
    I --> J["Audit simulation and verification"]
```

## Module interfaces

| Module | Interface | Responsibility |
|---|---|---|
| `src/ingestion` | `load_inputs(input_dir=None)` | Load and normalize source files in memory. |
| `src/observability/monitor.py` | `build_observability_report(data=None)` | Return aggregate summaries and per-run metrics/evidence. |
| `src/reliability` | `detect_incidents(bundle)` | Apply deterministic rules and calculate contract-compatible incident records. |
| `src/ai_diagnosis` | `diagnose_incident(incident, use_ai=True, client=None)` | Return validated advisory diagnosis; `use_ai=False` selects deterministic fallback. |
| `src/recovery/recovery_planner.py` | `generate_recovery_plan(incident)` | Validate the incident contract and select a deterministic plan; does not execute actions. |
| `src/recovery/recovery_workflow.py` | `RecoveryWorkflow` | Coordinate diagnosis adapter, approval, simulation, verification, and audit. |
| `src/recovery/recovery_simulator.py` | `RecoverySimulator` | Write deduplicated or quarantined copies to a separate output directory. |
| `src/recovery/recovery_verification.py` | `RecoveryVerifier` | Check simulation count consistency and remaining duplicates/invalid rows. |
| `src/recovery/audit_logger.py` | `RecoveryAuditLogger` | Persist approval, simulation, and verification events in SQLite. |

Recovery planning accepts `PAYMENT_RECONCILIATION_MISMATCH` as an alias for `PAYMENT_MISMATCH`, and `DQ_THRESHOLD_BREACH` as an alias for `DATA_QUALITY_BREACH`. The deterministic AI fallback accepts these aliases as well. The duplicate detector emits `DUPLICATE_BATCH`.

## Human approval and safety

The AI adapter checks incident IDs and required diagnosis fields, and requires `requires_human_approval=True`. It passes the original incident to the deterministic planner; AI-generated prose does not choose or execute the operation. `prepare_ai_recovery()` creates a pending request for the single approval-required plan action. `run_deduplication()` and `run_quarantine()` require an approved workflow record. Rejected or pending requests raise `PermissionError` before simulation. The audit records the advisory diagnosis, approval request/decision, simulation, and verification.

There is no AI-triggered SQL, shell, or recovery execution. Simulations operate on local files and write outputs separately from source files. Tests use temporary output folders and SQLite files. They never point output at the repository's raw input directory.

## Simulation and verification

- **Duplicate removal:** keeps the first row for a business key, writes clean and duplicate rows separately, and reports whether duplicate keys remain in the clean output.
- **Invalid-record quarantine:** applies the simulator's required-field, quantity, unit-price, and date rules; writes clean and quarantined rows separately. It re-reads the generated clean file and independently reapplies those rules to count invalid records remaining.
- **Count integrity:** verification checks `records_before == records_after + records_removed_or_quarantined` and requires no remaining duplicates or invalid records.
- **Failure visibility:** a failed verification returns `FAILED`; the audit trail retains the simulation and failed checks.

## Tests

`tests/test_end_to_end_integration.py` covers the observability-to-detection-to-diagnosis-to-plan chain for all six incident types, legacy aliases, approval gating, approved duplicate and quarantine simulations, independent verification, rejection blocking, audit events, and raw-file preservation. Recovery component tests remain in `tests/test_recovery_*.py`.

On 2026-12-26, the focused recovery and integration command passed **42 tests**. The full `python -m pytest -q` suite passed **126 tests**, with **0 failures** and **0 skipped tests**. Tests used `diagnose_incident(use_ai=False)`, so deterministic fallback was exercised and live Gemini was not called. `pytest.ini` limits default collection to `tests/` so the UTF-16 observability test report under `reports/` is not mistakenly treated as a doctest text file.

## Known limitations

- Gemini is not required for the integration tests; they use `diagnose_incident(use_ai=False)` and deterministic fallback.
- Recovery simulations are local CSV demonstrations, not production connectors or transactional database changes.
- Current recovery operations cover order deduplication and order quality quarantine; they do not automatically repair payment, schema, partial-load, or late-data incidents.
- The audit database is local SQLite and does not provide multi-user coordination or tamper-evident storage.
- AI recommendations remain hypotheses and require review; numeric impact, incident detection, plan selection, and verification are deterministic code paths.
