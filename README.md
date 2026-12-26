# AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform

### HCL Hackathon — Day 06 | Team-Based Real-Time Model Hackathon

An intelligent data pipeline reliability platform that monitors pipeline execution, identifies data incidents, evaluates business impact, assists root-cause diagnosis, and supports controlled recovery through human approval and verification.

**Repository:** [HCL-AI-Data-Pipeline-Reliability-Platform](https://github.com/Karuneesh321/HCL-AI-Data-Pipeline-Reliability-Platform)

**Project Status:** Integrated hackathon prototype

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Project Objectives](#3-project-objectives)
4. [Key Features](#4-key-features)
5. [System Architecture](#5-system-architecture)
6. [End-to-End Workflow](#6-end-to-end-workflow)
7. [Incident Detection](#7-incident-detection)
8. [AI-Assisted Diagnosis](#8-ai-assisted-diagnosis)
9. [Recovery and Safety Workflow](#9-recovery-and-safety-workflow)
10. [Technology Stack](#10-technology-stack)
11. [Repository Structure](#11-repository-structure)
12. [Installation and Setup](#12-installation-and-setup)
13. [Running the Application](#13-running-the-application)
14. [Running Tests](#14-running-tests)
15. [Synthetic Data and Demonstration Scenarios](#15-synthetic-data-and-demonstration-scenarios)
16. [Dashboard and Execution Evidence](#16-dashboard-and-execution-evidence)
17. [Team Contributions](#17-team-contributions)
18. [Project Documentation](#18-project-documentation)
19. [Safety, Governance and Limitations](#19-safety-governance-and-limitations)
20. [Future Enhancements](#20-future-enhancements)
21. [Conclusion](#21-conclusion)

---

## 1. Project Overview

Modern data platforms depend on reliable pipelines to process orders, payments, inventory, customer information, and other business-critical information.

A pipeline failure can result in incomplete data, duplicate transactions, incorrect financial records, delayed reporting, and unreliable business decisions.

The **AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform** is a prototype designed to improve pipeline reliability by combining deterministic data engineering logic, observability, AI-assisted diagnosis, controlled recovery workflows, and an interactive Streamlit dashboard.

The platform follows a structured reliability workflow:

**Ingest → Monitor → Detect → Prioritize → Diagnose → Plan Recovery → Approve → Simulate → Verify → Audit**

It uses synthetic NorthStar Retail Analytics data to demonstrate realistic pipeline failures and their potential business impact.

The platform is designed around one important principle:

> AI can assist with understanding and recommending recovery actions, but recovery must remain controlled, auditable, and subject to human approval.

### Project Scenario

The project simulates a retail analytics environment in which multiple data pipelines process order, payment, inventory, and quality information.

When an incident occurs, the system analyzes available evidence, identifies the affected records, determines incident severity, provides diagnosis, and supports an authorized recovery workflow.

---

## 2. Problem Statement

Traditional data pipelines can fail silently or produce incorrect outputs without immediately notifying the engineering team.

Common challenges include:

- Partial data loads that leave downstream datasets incomplete.
- Duplicate batches that lead to duplicate business records.
- Payment mismatches that affect financial reporting.
- Schema changes that break downstream transformations.
- Late-arriving data that causes reporting delays.
- Data-quality failures that introduce invalid records.
- Lack of clear incident prioritization and recovery evidence.

Manual investigation can be time-consuming, especially when multiple pipelines and datasets are involved.

The proposed platform brings monitoring, incident identification, diagnosis, recovery planning, and verification into one operational workflow.

---

## 3. Project Objectives

The main objectives are to:

1. Monitor pipeline execution and task-level activity.
2. Analyze pipeline logs and data-quality results.
3. Detect common data pipeline incidents using deterministic rules.
4. Estimate business impact and prioritize incidents.
5. Use AI-assisted diagnosis to explain potential root causes.
6. Generate structured recovery recommendations.
7. Require human authorization before recovery simulation.
8. Verify recovery output independently.
9. Maintain an audit trail of recovery activities.
10. Present pipeline health and incident information through a Streamlit dashboard.

---

## 4. Key Features

| Feature | Description |
|---|---|
| Synthetic data generation | Generates reproducible retail pipeline datasets. |
| Data ingestion | Loads and normalizes CSV and JSON input files. |
| Pipeline observability | Analyzes run metrics, task metrics, logs, and quality results. |
| Incident detection | Identifies supported pipeline and data-quality incidents. |
| Business impact analysis | Evaluates affected records and financial impact indicators. |
| Incident prioritization | Assigns deterministic severity and priority rankings. |
| AI-assisted diagnosis | Produces structured root-cause analysis or fallback diagnosis. |
| Recovery planning | Creates proposed recovery actions. |
| Human approval | Requires approval before supported recovery simulations. |
| Recovery simulation | Demonstrates duplicate removal and invalid-record quarantine. |
| Recovery verification | Checks generated recovery output. |
| Audit logging | Records recovery workflow activity in a local SQLite audit store. |
| Interactive dashboard | Provides an operational view of pipeline health and reliability. |

---

## 5. System Architecture

The platform is organized into independent modules connected through shared data contracts.

### Architecture Diagram

The detailed architecture is available here:

[View System Architecture](docs/Architecture_diagram.md)

### Logical Architecture

```text
                 SYNTHETIC RETAIL DATA
                          |
                          v
                 DATA INGESTION LAYER
                          |
                          v
              PIPELINE OBSERVABILITY
                          |
             +------------+------------+
             |                         |
             v                         v
       RUN / TASK METRICS         LOG ANALYSIS
             |                         |
             +------------+------------+
                          |
                          v
               INCIDENT DETECTION
                          |
                          v
              BUSINESS IMPACT ANALYSIS
                          |
                          v
               SEVERITY / PRIORITY
                          |
                          v
                AI-ASSISTED DIAGNOSIS
                          |
                          v
                 RECOVERY PLANNING
                          |
                          v
                  HUMAN APPROVAL
                          |
                          v
                RECOVERY SIMULATION
                          |
                          v
                 RESULT VERIFICATION
                          |
                          v
                   AUDIT HISTORY
                          |
                          v
               STREAMLIT DASHBOARD
```

### Architectural Design Principles

- **Modularity:** Each major responsibility is maintained in a separate Python module.
- **Deterministic detection:** Incident facts are calculated using Python and SQL-style data processing logic rather than relying on AI-generated assumptions.
- **Shared contracts:** Modules exchange structured incident information.
- **Safety-first recovery:** Recovery requires approval and is limited to supported simulation workflows.
- **Traceability:** Recovery activities and results can be reviewed through local audit records.
- **Separation of responsibilities:** Detection, diagnosis, planning, simulation, and verification are distinct stages.

---

## 6. End-to-End Workflow

### Stage 1 — Data Generation and Ingestion

The project uses synthetic retail datasets generated with a fixed seed.

The ingestion module loads the input package and prepares data for downstream analysis.

Relevant implementation:

- `scripts/generate_synthetic_data.py`
- `src/ingestion/load_inputs.py`

### Stage 2 — Pipeline Observability

The observability module evaluates pipeline execution information, task-level metrics, logs, and data-quality results.

It provides information required to understand pipeline health and identify potential execution problems.

Relevant implementation:

- `src/observability/monitor.py`
- `src/observability/log_analysis.py`
- `src/observability/run_metrics.py`
- `src/observability/task_metrics.py`
- `src/observability/quality_metrics.py`

### Stage 3 — Incident Detection

The reliability engine analyzes available evidence and identifies supported incident types.

It also evaluates business impact indicators and generates structured incident records.

Relevant implementation:

- `src/reliability/incident_detection.py`
- `src/reliability/business_impact.py`
- `src/reliability/data_quality.py`
- `src/reliability/duplicate_detection.py`
- `src/reliability/payment_reconciliation.py`

### Stage 4 — Severity and Prioritization

The severity module evaluates incident information and produces deterministic severity and priority rankings.

AI diagnosis does not determine the underlying incident facts or priority calculations.

Relevant implementation:

- `src/severity/prioritizer.py`

### Stage 5 — AI-Assisted Diagnosis

The diagnosis module uses structured incident information to generate root-cause explanations and recommendations.

The platform also includes deterministic fallback behavior for diagnosis when the AI service is unavailable or a response cannot be used.

Relevant implementation:

- `src/ai_diagnosis/diagnosis_engine.py`
- `src/ai_diagnosis/gemini_client.py`
- `src/ai_diagnosis/prompt_builder.py`
- `src/ai_diagnosis/response_validator.py`
- `src/ai_diagnosis/safety_validator.py`
- `src/ai_diagnosis/fallback.py`

### Stage 6 — Recovery Planning and Approval

The recovery module creates a proposed recovery plan and applies an approval gate before supported recovery simulations.

The workflow separates planning from execution.

Relevant implementation:

- `src/recovery/recovery_planner.py`
- `src/recovery/approval_manager.py`
- `src/recovery/ai_recovery_adapter.py`
- `src/recovery/recovery_workflow.py`

### Stage 7 — Recovery Simulation and Verification

The recovery simulator demonstrates supported recovery operations, including duplicate removal and invalid-record quarantine.

The verification module independently checks generated recovery output.

Relevant implementation:

- `src/recovery/recovery_simulator.py`
- `src/recovery/recovery_verification.py`

### Stage 8 — Audit and Dashboard

Recovery workflow activity is recorded in a local SQLite audit store.

The Streamlit dashboard brings operational information and available workflow views into one interface.

Relevant implementation:

- `src/recovery/audit_logger.py`
- `dashboard/app.py`
- `dashboard/integration.py`

---

## 7. Incident Detection

The shared incident contract defines the incident categories used across the platform.

The canonical incident types are:

| Incident Type | Description |
|---|---|
| `PARTIAL_LOAD` | A pipeline processes fewer records than expected. |
| `DUPLICATE_BATCH` | Duplicate records or repeated batch data are identified. |
| `PAYMENT_MISMATCH` | Payment values do not reconcile with corresponding order information. |
| `SCHEMA_DRIFT` | An unexpected schema or field change is detected. |
| `LATE_ARRIVING_DATA` | Data arrives outside the expected processing window. |
| `DATA_QUALITY_BREACH` | Data-quality validation identifies invalid or unacceptable records. |

### Incident Information

The shared incident contract is maintained in:

`config/incident_contract.json`

The incident model includes fields such as:

- Incident ID
- Pipeline run ID
- Incident type
- Pipeline status
- Affected record count
- Business impact amount
- Pipeline criticality
- Supporting evidence

The severity module adds prioritization information such as:

- Severity
- Severity reason
- Priority score
- Priority rank

This structured approach allows individual modules to exchange information without relying on inconsistent field naming.

---

## 8. AI-Assisted Diagnosis

The AI diagnosis module is designed to help engineers understand why an incident may have occurred.

It receives structured incident details and supporting evidence, constructs a diagnosis request, and validates the resulting response.

### Diagnosis Capabilities

- Analyze structured incident evidence.
- Explain potential root causes.
- Generate structured diagnostic output.
- Suggest investigation and recovery considerations.
- Validate response structure.
- Reject unsafe or invalid recommendations.
- Use deterministic fallback diagnosis when required.

### AI Safety Design

AI is advisory rather than authoritative.

The following responsibilities remain outside the AI model:

- Incident detection.
- Record counting.
- Financial calculations.
- Severity and priority calculations.
- Recovery authorization.
- Actual recovery execution.

The AI module does not independently execute recovery operations.

### Gemini Integration

The project includes a Gemini client integration through the Google Gen AI SDK.

Environment variables are used for API configuration. The deterministic fallback implementation remains available when the external AI service cannot be used.

**Verification note:** The committed integration and regression evidence establishes the tested fallback and application workflows. Live Gemini generation should be treated as an environment-dependent capability rather than a guaranteed part of every demonstration run.

Further details:

- [AI Module Design](docs/ai_diagnosis/ai_module_design.md)
- [AI Integration Contract](docs/ai_diagnosis/ai_integration_contract.md)
- [AI Safety Policy](docs/ai_diagnosis/ai_safety_policy.md)
- [AI Execution Guide](docs/ai_diagnosis/ai_execution_guide.md)
- [Final AI Diagnosis Report](docs/ai_diagnosis/final_ai_diagnosis_report.md)

---

## 9. Recovery and Safety Workflow

The recovery module follows a controlled lifecycle.

```text
Incident Identified
        |
        v
Recovery Plan Generated
        |
        v
Human Approval Required
        |
        +------ Rejected ------> Recovery Not Executed
        |
        v
Approval Granted
        |
        v
Supported Recovery Simulation
        |
        v
Independent Verification
        |
        v
Audit Record
```

### Supported Recovery Simulations

The implemented simulator supports:

1. **Duplicate removal:** Demonstrates the removal of duplicate records from a recovery output.
2. **Invalid-record quarantine:** Separates invalid records from the accepted output.

The simulator writes recovery results separately rather than modifying original raw input files.

### Recovery Governance

- Recovery plans are separate from recovery execution.
- Human approval is required before supported simulations.
- Raw input data remains unchanged.
- Recovery results are written to separate outputs.
- Verification is performed after simulation.
- Local audit records capture workflow activity.

Other incident categories can have diagnosis and recovery planning workflows, but they should not be interpreted as having specialized automated recovery simulations unless explicitly implemented.

---

## 10. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and processing logic |
| Pandas | Tabular data processing |
| NumPy | Numerical operations |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Pydantic | Structured data validation |
| Google Gen AI SDK | Gemini integration |
| SQLite | Local recovery audit storage |
| Pytest | Automated testing |
| python-dotenv | Environment variable management |
| Git and GitHub | Version control and collaboration |
| VS Code | Development environment |

### Main Dependencies

Dependencies are maintained in `requirements.txt`.

The project uses the following main packages:

```text
pandas
numpy
streamlit
plotly
python-dotenv
pydantic
google-genai
pytest
```

---

## 11. Repository Structure

```text
HCL-AI-Data-Pipeline-Reliability-Platform/
│
├── .github/
│   └── pull_request_template.md
│
├── config/
│   └── incident_contract.json
│
├── dashboard/
│   ├── app.py
│   └── integration.py
│
├── data/
│   └── raw/
│       ├── data_quality_results.csv
│       ├── inventory_snapshot.csv
│       ├── orders_batch.csv
│       ├── payments_batch.csv
│       ├── pipeline_config.json
│       ├── pipeline_logs.csv
│       ├── pipeline_runs.csv
│       └── pipeline_tasks.csv
│
├── docs/
│   ├── Architecture
