# Day 06 – Work Ownership and Handoffs

| Stage | Owner | Input dependency | Output passed forward |
|---|---|---|---|
| Synthetic data + ingestion | Karunesh | Project requirements | 8 files, normalized DataFrames, schema/config contract |
| Pipeline observability | Khushi | Ingestion contract | Run metrics, task metrics, failure stages and log evidence |
| Incident detection + impact | Prajana BR | Inputs + observability metrics | Six incident types, evidence and numeric impact |
| Severity + prioritisation | Karunesh | Incident records + impact | Severity, reason, score and rank |
| AI diagnosis | Deekshith | Incident evidence + severity | Structured root-cause explanation and recovery suggestions |
| Recovery plan + approval | Ankit | Incident and AI outputs | Ordered recovery steps and approval decision |
| Recovery simulation | Ankit | Approved plan | Separate local recovery output and before metrics |
| Verification + audit | Ankit | Recovery output | After metrics, status, audit event and scorecard |
| Final integration | Karunesh + all | Tested module contracts | Integrated Streamlit application and acceptance evidence |

## Parallel start rule

After Karunesh publishes the eight-file sample package and `config/incident_contract.json`, all four teammates can start their modules in parallel using the same contract. They must not wait for every previous stage to be completed in production form.

- Khushi and Prajana should coordinate around run IDs and metrics field names.
- Deekshith can use the six synthetic demo incident records while Prajana builds the actual detector.
- Ankit can build approval and simulator functions with sample incident/recovery objects while Deekshith builds the AI module.
- Karunesh should keep the dashboard connected to the demo fixture until the actual incident detector and recovery outputs are ready.

## Git branch ownership

- `feature/platform-foundation` – Karunesh
- `feature/observability` – Khushi
- `feature/incident-engine` – Prajana BR
- `feature/ai-diagnosis` – Deekshith
- `feature/recovery-simulator` – Ankit

All feature branches target `develop`; tested `develop` is merged into `main`.
