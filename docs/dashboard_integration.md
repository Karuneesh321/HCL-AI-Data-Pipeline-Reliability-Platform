# Dashboard Integration

## Architecture and connected modules

`dashboard/app.py` is the Streamlit presentation and interaction layer. `dashboard/integration.py` adapts the existing backend interfaces into the context shown by the dashboard:

1. `src.ingestion.load_inputs(input_dir)` loads and normalizes the synthetic CSV/JSON package in memory.
2. `src.observability.build_observability_report(bundle)` computes run, task, log, quality, and evidence summaries.
3. `src.reliability.detect_incidents(bundle)` produces live deterministic incident records from those inputs.
4. `src.severity.prioritize_incidents(incidents, thresholds)` adds deterministic severity and priority fields.
5. `src.ai_diagnosis.diagnose_incident(incident, use_ai=...)` returns a validated Gemini diagnosis or deterministic fallback. AI output remains advisory.
6. `src.recovery.recovery_planner.generate_recovery_plan(incident)` builds an evidence-aware plan without executing it.
7. `src.recovery.recovery_workflow.RecoveryWorkflow` manages approval, supported simulation calls, verification, and audit logging.
8. `RecoveryAuditLogger` persists events in a local SQLite database.

The incident table uses live deterministic detection. `reports/demo_incident_register.csv` appears only as a separately labelled fixture in Input Package; it is not treated as detector output.

## Dashboard navigation

- **Overview:** total, failed, and warning runs; detected incident totals; critical/high counts; and ranked incidents with severity, priority, and impact.
- **Pipeline Monitor:** run-level observability report, task details, log records, and data-quality results/summary.
- **Incident Center:** deterministic incident type, run/status, severity, priority, impact, summary, and evidence.
- **AI Diagnosis:** select an incident, choose whether to attempt Gemini, and display diagnosis text, evidence references, recommendations, risk, confidence, mode, and next checks.
- **Recovery Center:** display a deterministic recovery plan and actions; request human approval, approve or reject, run a supported simulation only after approval, and show deterministic verification.
- **Audit History:** display SQLite events, including advisory diagnosis, approval request/decision, simulation, and verification outcomes.
- **Input Package:** show ingestion counts and warnings, quality records, schema-drift probe, and the demo incident fixture with its source clearly labelled.

All bundled records are synthetic. The dashboard identifies the environment as a local synthetic demo.

## Launch

From the repository root:

```powershell
python -m streamlit run dashboard/app.py
```

## AI and fallback behavior

Gemini attempts are opt-in through the AI Diagnosis checkbox. With the checkbox off, the existing `diagnose_incident(..., use_ai=False)` deterministic fallback is used. With it on, the diagnosis engine validates the response and falls back if client setup, the API request, or response validation fails. The UI shows the diagnosis mode and fallback reason. Neither Gemini nor the fallback can execute SQL, shell commands, or recovery operations.

## Human approval and recovery

The user first runs diagnosis, then explicitly submits a plan for human approval. The existing workflow records the pending request. A reviewer must enter their identity and approve or reject it. Rejection records a reason and exposes no simulation control. Approval alone still does not start recovery; a separate **Run approved simulation** action is required.

The backend currently supports local simulation for:

| Incident type | Simulation | Verification |
|---|---|---|
| `DUPLICATE_BATCH` | Deduplicate a copy of the synthetic order file. | Check count consistency and that no duplicate order keys remain. |
| `DATA_QUALITY_BREACH` | Quarantine invalid rows from a copy of the synthetic order file. | Check count consistency and independently validated clean output. |

Other incident types have deterministic detection and recovery plans, but no specialized simulation is offered by the dashboard. They are explicitly shown as planning-only. No successful recovery result is displayed until a real simulation has run and the verifier returns its result.

## Output and audit isolation

Raw files under `data/raw/` are read-only. Each approved simulation gets a unique subdirectory beneath the dashboard's local temporary storage, so repeated runs do not overwrite earlier outputs or reports. When `recovery_output/recovery_audit.db` already exists, the dashboard uses that configured project database. Otherwise, it uses a local temporary SQLite file beneath `%TEMP%/northstar_pipeline_reliability_dashboard/` (or the platform's equivalent temporary directory). Audit writes append events; they do not write into the raw data directory.

Approval-manager records are held in Streamlit session state for the active browser session. SQLite audit history persists locally. A pending in-memory approval cannot be resumed after that browser session is discarded; its audit events remain visible.

## Testing and validation

`tests/test_dashboard_integration.py` covers live detection and severity/priority enrichment, deterministic fallback diagnosis, rejected-approval blocking, raw input preservation, Streamlit startup, and navigation through each section. Existing recovery tests continue to cover approval and simulator behavior.

Validation on the dashboard integration branch:

| Command | Result |
|---|---:|
| `python -m pytest -q tests/test_dashboard_integration.py tests/test_end_to_end_integration.py tests/test_recovery_workflow.py tests/test_recovery_simulator.py` | 15 passed in 16.84s |
| `python -m pytest -q` | 130 passed in 20.90s; 0 skipped |
| `python -m py_compile dashboard/app.py dashboard/integration.py` | Passed |

The Streamlit `AppTest` smoke test executed the dashboard and visited all seven navigation sections without app exceptions. The deterministic fallback path and rejected approval path were tested. Live Gemini was not called by these checks.

## Known limitations

- The input data is a fixed synthetic package, not a live production feed.
- Gemini is optional and requires a configured API key/model. If it is unavailable or returns an invalid response, deterministic fallback is used.
- Only duplicate removal and invalid-row quarantine have runnable recovery simulations. Payment, partial-load, schema, and late-data incidents remain plan-only.
- Simulation outputs and the default audit database are local. They are not a production orchestration service, shared approval queue, or tamper-evident audit platform.
- The demo does not change production databases or mutate the source CSV/JSON files.
