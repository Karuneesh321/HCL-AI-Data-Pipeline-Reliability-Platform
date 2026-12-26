# Dashboard Evidence Files

This folder contains ten original screenshots from the local NorthStar Retail Analytics Streamlit demonstration. They are synthetic-demo UI evidence, not production data. The first eight files are WebP; screenshots 09 and 10 are PNG and were renamed from `image.png` without changing their bytes.

| File | Demonstration | Component |
|---|---|---|
| `01-schema-drift-and-demo-incident-fixture.webp` | Expected `unit_price` / incoming `unit_cost` probe and labelled fixture. | Input Package |
| `02-data-quality-results-and-ingestion-warnings.webp` | Quality result rows, ingestion warning state, and schema probe. | Input Package |
| `03-input-package-overview.webp` | Eight loaded files, row counts, raw-file protection. | Ingestion |
| `04-audit-history-empty-state.webp` | Empty audit history at capture time. | Audit History |
| `05-recovery-center-planning-only.webp` | Partial-load plan only; no recovery simulation. | Recovery Center |
| `06-ai-diagnosis-deterministic-fallback.webp` | Gemini error followed by deterministic fallback. | AI Diagnosis |
| `07-ai-diagnosis-fallback-details.webp` | Fallback details; byte-identical to screenshot 06. | AI Diagnosis |
| `08-incident-center-ranked-register-and-evidence.webp` | Ranked register and selected incident evidence. | Incident Center |
| `09_dashboard_overview.png` | Six run metrics, six detected incidents, priority queue, and overview panels. | Overview |
| `10_dashboard_overview_run_status_and_totals.png` | Failed/warning run chart and source, loaded, rejected, and mismatch totals. | Overview |

The diagnosis example used deterministic fallback, not a successful live Gemini response. The partial-load Recovery Center image shows planning only; no recovery was executed. Screenshots 06 and 07 are retained as supplied, although their SHA-256 hashes are identical.

The latest request also included a Pipeline Monitor view in the chat. Its image file was not present in the workspace, so it could not be copied or embedded. Add the original file here to include it without reconstructing or altering the capture.

For the full numbered gallery and technical interpretation, see [Dashboard Screenshot Evidence](../../dashboard_evidence.md).
