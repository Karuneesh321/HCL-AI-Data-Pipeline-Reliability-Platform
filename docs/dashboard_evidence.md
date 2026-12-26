# NorthStar Dashboard Screenshot Evidence

## Introduction

This gallery documents the locally running NorthStar Data Pipeline Reliability Console built with Streamlit for the HCL AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform. The screenshots use synthetic NorthStar Retail Analytics data. They show a local demonstration, not production pipeline traffic or a connection to HCL systems.

Launch the dashboard from the repository root with:

```bash
python -m streamlit run dashboard/app.py
```

The supplied screenshot files are preserved in [`docs/evidence/dashboard/`](evidence/dashboard/). Their contents were not edited or recompressed. Screenshots 06 and 07 are byte-for-byte identical captures; both original files are retained because both were supplied. Screenshots 09 and 10 are Overview captures added from files originally named `image.png`.

## Screenshot index

| # | Screenshot | What it demonstrates | Relevant project component |
|---:|---|---|---|
| 01 | [Schema drift and demo incident fixture](evidence/dashboard/01-schema-drift-and-demo-incident-fixture.webp) | Expected `unit_price` versus incoming `unit_cost`; a visibly labelled synthetic fixture. | Input Package; `pipeline_config.json`; demo fixture view |
| 02 | [Data-quality results and ingestion warnings](evidence/dashboard/02-data-quality-results-and-ingestion-warnings.webp) | Seven quality checks, failure counts, ingestion warning state, and schema probe. | Input Package; ingestion report; quality results |
| 03 | [Input package overview](evidence/dashboard/03-input-package-overview.webp) | Eight input files, row counts, and raw-file protection indicator. | `src/ingestion/load_inputs.py` |
| 04 | [Audit History empty state](evidence/dashboard/04-audit-history-empty-state.webp) | No audit events recorded in the captured local session. | Recovery audit view; SQLite audit logger |
| 05 | [Recovery Center planning only](evidence/dashboard/05-recovery-center-planning-only.webp) | A partial-load plan with an explicit planning-only notice and no simulation control. | Recovery planner; supported-simulation boundary |
| 06 | [AI diagnosis deterministic fallback](evidence/dashboard/06-ai-diagnosis-deterministic-fallback.webp) | Gemini diagnosis unavailable and deterministic fallback selected. | `src/ai_diagnosis/diagnosis_engine.py` |
| 07 | [AI diagnosis fallback details](evidence/dashboard/07-ai-diagnosis-fallback-details.webp) | Fallback cause, confidence, mode, and evidence reference. This file duplicates screenshot 06 byte-for-byte. | Diagnosis presentation; deterministic fallback |
| 08 | [Incident Center ranked register and evidence](evidence/dashboard/08-incident-center-ranked-register-and-evidence.webp) | Ranked synthetic incidents, severity/priority, impact, selected incident, and evidence. | `src/reliability/`, `src/severity/`, Incident Center |
| 09 | [Dashboard Overview](evidence/dashboard/09_dashboard_overview.png) | Overview metrics, six-incident priority queue, and start of the pipeline-status / input-volume panels. | Overview; deterministic detection; Plotly metrics |
| 10 | [Dashboard Overview: run status and totals](evidence/dashboard/10_dashboard_overview_run_status_and_totals.png) | Lower Overview viewport with the remaining ranked queue, failed/warning status chart, and run record totals. | Overview; Plotly run-status chart; observability totals |

## Numbered screenshot gallery

### 01 — Schema drift and demo incident fixture

![Screenshot 01: schema drift demonstration and labelled synthetic incident fixture](evidence/dashboard/01-schema-drift-and-demo-incident-fixture.webp)

The schema probe identifies `unit_price` as the expected field and `unit_cost` as the incoming field. The lower section is explicitly labelled a synthetic demo incident fixture. This image documents both the contract example and the fixture's presentation; it does not show source data being renamed or changed.

**Component:** Input Package, schema-drift probe, and fixture display.

### 02 — Data-quality results and ingestion warnings

![Screenshot 02: quality rule counts, ingestion warning state, and schema probe](evidence/dashboard/02-data-quality-results-and-ingestion-warnings.webp)

The screenshot shows the seven run-level quality result rows, with checked and failed counts, plus the UI's “No ingestion warnings were detected” state. The schema probe is visible below. The warning message describes ingestion parsing warnings; it does not mean the quality rules passed—the displayed quality rows are marked `FAIL` in the synthetic input.

**Component:** Input Package, ingestion report, and `data_quality_results.csv`.

### 03 — Input package overview

![Screenshot 03: eight input files and record counts](evidence/dashboard/03-input-package-overview.webp)

The Input Package view reports eight files loaded and `Raw files modified: No`. It lists record counts for seven CSV datasets; the eighth input is the JSON configuration object. The counts shown are synthetic demonstration values.

**Component:** `src/ingestion/load_inputs.py` and its ingestion report.

### 04 — Audit History empty state

![Screenshot 04: local audit history has no events](evidence/dashboard/04-audit-history-empty-state.webp)

The captured audit view says no recovery audit events have been recorded yet. This is an empty-state capture, not evidence of an approved or completed recovery. Events appear after workflow actions are recorded in the local SQLite audit store.

**Component:** Audit History and `src/recovery/audit_logger.py`.

### 05 — Recovery Center: planning only

![Screenshot 05: partial-load recovery plan is planning-only](evidence/dashboard/05-recovery-center-planning-only.webp)

The selected incident is `PARTIAL_LOAD`. The deterministic planner displays inspection and staging-replay actions, then explicitly states that this incident type has no specialized simulator in the current backend and no simulation control is available. **This screenshot shows planning only; no recovery was executed.**

**Component:** `src/recovery/recovery_planner.py` and the Recovery Center's supported-operation guard.

### 06 — AI diagnosis with deterministic fallback

![Screenshot 06: Gemini diagnosis attempt fell back deterministically](evidence/dashboard/06-ai-diagnosis-deterministic-fallback.webp)

The UI reports `GeminiDiagnosisError` and displays a diagnosis with mode `DETERMINISTIC_FALLBACK`. This is not a successful live Gemini response. The diagnosis remains advisory and the screenshot does not show a recovery action.

**Component:** `src/ai_diagnosis/diagnosis_engine.py`, Gemini client, and fallback rules.

### 07 — AI diagnosis fallback details

![Screenshot 07: fallback cause, confidence, and evidence reference](evidence/dashboard/07-ai-diagnosis-fallback-details.webp)

This supplied file has the same SHA-256 hash as screenshot 06 and shows the same captured fallback state. It is retained as a separate original file, but it is not a distinct diagnosis state. The visible details include the likely cause, low confidence, deterministic fallback mode, and a run evidence reference.

**Component:** Structured diagnosis result and evidence-reference display.

### 08 — Incident Center ranked register and evidence

![Screenshot 08: ranked incident register and selected incident evidence](evidence/dashboard/08-incident-center-ranked-register-and-evidence.webp)

The screenshot shows six synthetic incident rows with pipeline status, severity, priority score, affected records, business impact, and evidence count. It also shows the selected partial-load incident's timeout evidence. The amounts and rankings belong to the synthetic dataset and configured deterministic calculations; they are not production measurements.

**Component:** Deterministic reliability detection, severity/priority ranking, and Incident Center evidence view.

### 09 — Dashboard Overview

![Screenshot 09: Overview metrics and ranked incident queue](evidence/dashboard/09_dashboard_overview.png)

This newly added capture shows six pipeline runs, two failed runs, four warning runs, six detected incidents, and two critical incidents. It also displays the ranked incident queue and the beginning of the run-status and record-total panels. These are values from the local synthetic demonstration.

**Component:** Overview, deterministic incident detection and severity queue, pipeline status visualization, and run-record totals.

### 10 — Dashboard Overview: run status and totals

![Screenshot 10: Overview run-status chart and record totals](evidence/dashboard/10_dashboard_overview_run_status_and_totals.png)

This lower-page capture continues the Overview section. It shows the remainder of the priority queue, a chart with two failed and four warning runs, and totals of 3,000 source records, 2,163 loaded records, 535 rejected records, and three runs with count mismatches. These values describe the synthetic demo.

**Component:** Overview, pipeline run-status chart, and record-count observability summary.

## Screenshot-to-feature mapping

| Screenshot(s) | Visible feature | Technical interpretation |
|---|---|---|
| 01–02 | Input Package quality/schema panels and fixture view | Configuration probe and quality rows are synthetic evidence; fixture rows are labelled separately. |
| 03 | Input file inventory and source protection | Loader reads eight files and reports row counts without modifying raw inputs. |
| 04 | Audit empty state | No events were present in the captured local audit database/session. |
| 05 | Recovery plan for partial load | Planner output is advisory/planning-only; the backend has no partial-load simulator. |
| 06–07 | Diagnosis and fallback details | Gemini attempt fell back; deterministic diagnosis is advisory, not an action executor. The two files are duplicates. |
| 08 | Incident ranking and evidence | Severity and priority accompany the deterministic incident evidence in a synthetic scenario. |
| 09 | Dashboard Overview | Run metrics, incident queue, and overview charts summarize the synthetic demo state. |
| 10 | Dashboard Overview lower viewport | Run status and record totals add detail to screenshot 09's overview metrics. |

## Evidence scope and limitations

- All ten images are from a local synthetic demonstration. They do not establish production availability, production-scale performance, or HCL connectivity.
- Screenshot 01 contains a clearly labelled synthetic demo incident fixture. The project initially used `reports/demo_incident_register.csv` as a fixture. In the current dashboard integration, the fixture is shown separately for comparison; the live Incident Center is connected to deterministic detection.
- Screenshots 06 and 07 show deterministic fallback after a Gemini diagnosis error. They do not establish live Gemini success.
- Screenshot 05 shows a plan only for `PARTIAL_LOAD`; it does not show an approved or executed recovery. The backend simulations currently support duplicate removal and invalid-order quarantine only.
- Screenshot 04 is an empty audit state; it contains no recovery event evidence.
- The dashboard and backend automated tests provide separate validation. These images document UI states and should not be treated as substitutes for test output.

## Final evidence summary

Ten supplied screenshot files are present under `docs/evidence/dashboard/` and are embedded above using relative paths. The two Overview images were renamed from `image.png` without editing or recompressing them. Two files (06 and 07) are byte-identical. The gallery labels that duplicate and distinguishes the Gemini fallback and planning-only states so the screenshots are not read as evidence of unsupported behavior.

The latest user message also displayed a Pipeline Monitor capture, but its image file was not present in the workspace when checked. It is not embedded here; add the original to `docs/evidence/dashboard/` to include it in the gallery.
