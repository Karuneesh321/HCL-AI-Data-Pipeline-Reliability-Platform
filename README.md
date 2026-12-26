# HCL AI Data Pipeline Reliability Platform – Day 06

A local synthetic-data prototype for detecting data pipeline incidents, assessing business impact, assisting root-cause analysis, planning controlled recovery and verifying results.

Dashboard screenshots and their technical interpretation are documented in [docs/dashboard_evidence.md](docs/dashboard_evidence.md).

> This is a hackathon demonstration using fictional data. It is not connected to HCL or any production system.

## Current foundation modules

- Eight synthetic input files generated with a fixed seed.
- Read-only CSV/JSON ingestion and in-memory normalization.
- Basic schema comparison helper.
- Deterministic severity classification and incident prioritisation.
- Streamlit operations-console scaffold with pipeline, incident and input views.
- Shared incident contract and team handoff documentation.

The incident table in the dashboard currently uses `reports/demo_incident_register.csv` as an explicitly labelled fixture. It will be replaced by Prajana's live deterministic detection output during integration.

## Project structure

```text
config/                 Shared contracts and configuration
 data/raw/              Eight generated synthetic input files
 dashboard/app.py       Streamlit console scaffold
 docs/                  Architecture and team handoffs
 reports/               Demo incident fixture
 scripts/                Synthetic data generator
 src/ingestion/          CSV/JSON loader and normalization
 src/severity/           Severity classification and ranking
 tests/                  Foundation tests
```

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/generate_synthetic_data.py
pytest -q
streamlit run dashboard/app.py
```

## Setup (macOS/Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/generate_synthetic_data.py
pytest -q
streamlit run dashboard/app.py
```

## Input package

The generator writes these eight files to `data/raw/`:

1. `pipeline_runs.csv`
2. `pipeline_tasks.csv`
3. `pipeline_logs.csv`
4. `orders_batch.csv`
5. `payments_batch.csv`
6. `inventory_snapshot.csv`
7. `data_quality_results.csv`
8. `pipeline_config.json`

The generated sample has 520 order rows (500 unique order IDs plus 20 retry duplicates) and 358 payment rows. It deliberately includes partial-load metadata, duplicate order/payment references, payment amount mismatches, schema-drift evidence, late-arriving orders and invalid order records.

## Shared incident contract

See `config/incident_contract.json`. Every incident record must include:

- `incident_id`
- `run_id`
- `incident_type`
- `pipeline_status`
- `affected_records`
- `business_impact_amount`
- `pipeline_criticality`
- `evidence`

Prajana owns the deterministic incident and numeric impact outputs. Karunesh adds `severity`, `severity_reason`, `priority_score` and `priority_rank`. AI and recovery fields are added by Deekshith and Ankit respectively.

## Severity and prioritisation

The thresholds and scoring formula are documented in `docs/architecture.md` and configured in `data/raw/pipeline_config.json`. The ranking is deterministic and does not use the AI model.

## Important safety rules

- Do not connect to production databases or company systems.
- Never commit `.env` or API keys.
- Raw input files are read-only.
- Write all simulation results to separate local output folders.
- Require human approval before simulated state changes.
- AI recommendations are advisory and cannot execute tools or recovery actions.

## Current implementation boundary

This starter commit covers Karunesh's platform foundation and provides interfaces for the other roles. Observability, six live detection rules, Gemini diagnosis, recovery simulations, approval audit and final verification are separate modules to be merged by their owners.
