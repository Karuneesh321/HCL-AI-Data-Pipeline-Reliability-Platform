"""Interactive Streamlit console for the synthetic NorthStar reliability demo.

Launch from the repository root with ``python -m streamlit run dashboard/app.py``.
Raw files are read-only. Simulations write to a separate local temporary folder.
"""
from __future__ import annotations

import json
import sys
import tempfile
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.integration import build_dashboard_context  # noqa: E402
from src.ai_diagnosis import diagnose_incident  # noqa: E402
from src.recovery.recovery_planner import generate_recovery_plan  # noqa: E402
from src.recovery.recovery_workflow import RecoveryWorkflow  # noqa: E402


SUPPORTED_SIMULATIONS = {
    "DUPLICATE_BATCH": "DEDUPLICATION",
    "DATA_QUALITY_BREACH": "QUARANTINE",
}
TEMP_ROOT = Path(tempfile.gettempdir()) / "northstar_pipeline_reliability_dashboard"


st.set_page_config(
    page_title="NorthStar | Data Reliability Console",
    page_icon="🛡️",
    layout="wide",
)


@st.cache_data(show_spinner="Loading and analyzing synthetic pipeline files...")
def get_dashboard_context() -> dict:
    return build_dashboard_context(ROOT / "data" / "raw")


@st.cache_data(show_spinner=False)
def get_demo_incidents() -> pd.DataFrame:
    """Load the fixture only for a clearly labelled comparison view."""
    return pd.read_csv(ROOT / "reports" / "demo_incident_register.csv")


def get_workflow() -> RecoveryWorkflow:
    """Get this browser session's workflow and shared local audit database."""
    if "recovery_workflow" not in st.session_state:
        session_id = st.session_state.setdefault(
            "recovery_session_id", uuid.uuid4().hex
        )
        TEMP_ROOT.mkdir(parents=True, exist_ok=True)
        conventional_db = ROOT / "recovery_output" / "recovery_audit.db"
        audit_db = conventional_db if conventional_db.is_file() else TEMP_ROOT / "recovery_audit.db"
        output_dir = TEMP_ROOT / "simulations" / session_id
        st.session_state["recovery_workflow"] = RecoveryWorkflow(
            output_dir=output_dir,
            db_path=audit_db,
        )
        st.session_state.setdefault("recovery_requests", {})
        st.session_state.setdefault("recovery_results", {})
        st.session_state.setdefault("diagnoses", {})
    return st.session_state["recovery_workflow"]


def incident_record(incidents: pd.DataFrame, incident_id: str) -> dict:
    row = incidents.loc[incidents["incident_id"] == incident_id].iloc[0]
    record = row.to_dict()
    record["incident_id"] = str(record["incident_id"])
    record["run_id"] = str(record["run_id"])
    record["incident_type"] = str(record["incident_type"])
    record["pipeline_status"] = str(record["pipeline_status"])
    record["affected_records"] = int(record["affected_records"])
    record["business_impact_amount"] = float(record["business_impact_amount"])
    record["pipeline_criticality"] = int(record["pipeline_criticality"])
    return record


def render_incident_selector(incidents: pd.DataFrame, key: str) -> str:
    if incidents.empty:
        st.info("No deterministic incidents were detected in this input package.")
        return ""
    return st.selectbox(
        "Select incident",
        incidents["incident_id"].tolist(),
        format_func=lambda value: (
            f"{value} · "
            f"{incidents.loc[incidents['incident_id'] == value, 'incident_type'].iloc[0]}"
        ),
        key=key,
    )


def render_overview(context: dict) -> None:
    st.header("Overview")
    st.caption("Live deterministic detection over local synthetic input data.")
    bundle = context["bundle"]
    report = context["observability"]
    run_summary = report["run_summary"]
    incidents = context["incidents"]

    critical = int(incidents["severity"].eq("CRITICAL").sum()) if not incidents.empty else 0
    high = int(incidents["severity"].eq("HIGH").sum()) if not incidents.empty else 0
    cols = st.columns(5)
    cols[0].metric("Pipeline runs", run_summary["total_runs"])
    cols[1].metric("Failed runs", run_summary["failed_runs"])
    cols[2].metric("Warning runs", run_summary["warning_runs"])
    cols[3].metric("Detected incidents", len(incidents))
    cols[4].metric("Critical / High", f"{critical} / {high}")

    st.subheader("Incident severity and priority queue")
    if incidents.empty:
        st.info("No incidents are available to rank.")
    else:
        st.dataframe(
            incidents[[
                "priority_rank", "incident_id", "incident_type", "title",
                "severity", "priority_score", "affected_records",
                "business_impact_amount",
            ]],
            use_container_width=True,
            hide_index=True,
        )

    left, right = st.columns(2)
    with left:
        st.subheader("Pipeline run status")
        statuses = bundle["pipeline_runs"]["status"].value_counts().rename_axis(
            "status"
        ).reset_index(name="runs")
        st.bar_chart(statuses, x="status", y="runs")
    with right:
        st.subheader("Run record totals")
        st.dataframe(pd.DataFrame([{
            "source": run_summary["total_source_records"],
            "loaded": run_summary["total_loaded_records"],
            "rejected": run_summary["total_rejected_records"],
            "runs with count mismatch": run_summary["runs_with_count_mismatch"],
        }]), use_container_width=True, hide_index=True)


def render_pipeline_monitor(context: dict) -> None:
    st.header("Pipeline Monitor")
    bundle = context["bundle"]
    report = context["observability"]
    st.subheader("Execution history and observability metrics")
    st.dataframe(pd.DataFrame(report["run_reports"]), use_container_width=True, hide_index=True)

    task_col, quality_col = st.columns(2)
    with task_col:
        st.subheader("Task execution details")
        st.dataframe(bundle["pipeline_tasks"], use_container_width=True, hide_index=True)
        st.json(report["task_summary"])
    with quality_col:
        st.subheader("Data-quality metrics")
        st.dataframe(bundle["data_quality_results"], use_container_width=True, hide_index=True)
        st.json(report["quality_summary"])

    st.subheader("Pipeline logs")
    st.dataframe(
        bundle["pipeline_logs"].sort_values("timestamp", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    st.json(report["log_summary"])


def render_incident_center(context: dict) -> None:
    st.header("Incident Center")
    incidents = context["incidents"]
    st.caption(context["incident_source"])
    st.info("All six incidents below are detected from synthetic inputs by deterministic Python rules. The demo CSV fixture is not used as live detection output.")
    if incidents.empty:
        st.info("No incidents were detected.")
        return

    st.dataframe(
        incidents[[
            "priority_rank", "incident_id", "run_id", "incident_type", "title",
            "pipeline_status", "severity", "severity_reason", "priority_score",
            "affected_records", "business_impact_amount", "evidence_count",
        ]],
        use_container_width=True,
        hide_index=True,
    )
    selected_id = render_incident_selector(incidents, "incident_center_id")
    selected = incident_record(incidents, selected_id)
    st.subheader(f"{selected['incident_id']} · {selected['title']}")
    st.write(selected["summary"])
    st.markdown(f"**Severity:** {selected['severity']}  ·  **Priority:** {selected['priority_score']}/100")
    st.markdown("**Evidence**")
    st.dataframe(pd.DataFrame(selected["evidence"]), use_container_width=True, hide_index=True)


def render_ai_diagnosis(context: dict) -> None:
    st.header("AI Diagnosis")
    st.caption("Diagnosis is advisory. It cannot run SQL, shell commands, or recovery actions.")
    incidents = context["incidents"]
    selected_id = render_incident_selector(incidents, "diagnosis_incident_id")
    if not selected_id:
        return

    selected = incident_record(incidents, selected_id)
    use_ai = st.checkbox(
        "Attempt Gemini diagnosis (fallback is automatic if unavailable)",
        value=False,
        key="attempt_gemini",
    )
    if st.button("Diagnose incident", key="run_diagnosis"):
        try:
            with st.spinner("Preparing advisory diagnosis..."):
                diagnosis = diagnose_incident(selected, use_ai=use_ai)
            st.session_state.setdefault("diagnoses", {})[selected_id] = diagnosis
        except Exception as exc:
            st.error(f"Diagnosis could not be prepared: {exc}")

    diagnosis = st.session_state.get("diagnoses", {}).get(selected_id)
    if not diagnosis:
        st.info("Choose a mode and run diagnosis to view cause and recommendations.")
        return

    if diagnosis["diagnosis_mode"] == "DETERMINISTIC_FALLBACK":
        st.warning(f"Deterministic fallback is active. Reason: {diagnosis.get('fallback_reason') or 'not reported'}.")
    else:
        st.success("Gemini response passed the diagnosis validators.")
    st.write(f"**Summary:** {diagnosis['summary']}")
    st.write(f"**Likely cause:** {diagnosis['likely_cause']}")
    st.write(f"**Confidence:** {diagnosis['confidence']}  ·  **Mode:** {diagnosis['diagnosis_mode']}")
    st.write("**Evidence references**")
    st.dataframe(pd.DataFrame({"evidence_ref": diagnosis["evidence_refs"]}), use_container_width=True, hide_index=True)
    st.write("**Recommended actions**")
    for action in diagnosis["recommended_actions"]:
        st.markdown(f"- {action}")
    st.write("**Risks**")
    for risk in diagnosis["risks"]:
        st.markdown(f"- {risk}")
    st.write("**Next diagnostic checks**")
    for check in diagnosis["next_diagnostic_checks"]:
        st.markdown(f"- {check}")


def render_recovery_center(context: dict) -> None:
    st.header("Recovery Center")
    st.warning("Recovery is a local simulation only. Raw source files remain unchanged. Human approval is required before simulation.")
    incidents = context["incidents"]
    selected_id = render_incident_selector(incidents, "recovery_incident_id")
    if not selected_id:
        return

    incident = incident_record(incidents, selected_id)
    try:
        plan_result = generate_recovery_plan(incident)
    except (TypeError, ValueError) as exc:
        st.error(f"A deterministic plan could not be generated: {exc}")
        return

    st.subheader(plan_result["recovery_plan"]["title"])
    st.caption(f"Plan status: {plan_result['recovery_plan']['status']} · This plan does not execute actions.")
    st.dataframe(pd.DataFrame(plan_result["recovery_plan"]["actions"]), use_container_width=True, hide_index=True)

    operation = SUPPORTED_SIMULATIONS.get(incident["incident_type"])
    if operation is None:
        st.info("Planning only: this incident type has no specialized recovery simulator in the current backend. No simulation control is available.")
        return

    diagnosis = st.session_state.get("diagnoses", {}).get(selected_id)
    if not diagnosis:
        st.info("Run an advisory diagnosis in the AI Diagnosis section before requesting recovery approval.")
        return

    workflow = get_workflow()
    requests = st.session_state["recovery_requests"]
    results = st.session_state["recovery_results"]
    request = requests.get(selected_id)
    if request is None:
        requester = st.text_input("Requester name", key=f"requester_{selected_id}")
        if st.button("Submit plan for human approval", key=f"request_{selected_id}"):
            if not requester.strip():
                st.warning("Enter a requester name before submitting the plan.")
            else:
                try:
                    prepared = workflow.prepare_ai_recovery(
                        incident, diagnosis, requested_by=requester.strip()
                    )
                    requests[selected_id] = {
                        "approval_index": prepared["approval_index"],
                        "status": "PENDING",
                    }
                    st.success("Approval request recorded. No recovery has run.")
                except (TypeError, ValueError, PermissionError) as exc:
                    st.error(f"Could not submit approval request: {exc}")
                st.rerun()
        return

    approval_index = request["approval_index"]
    approval_record = workflow.approval_manager.approval_records[approval_index]
    st.write(f"**Approval status:** {approval_record['status']}")
    if approval_record["status"] == "PENDING":
        approver = st.text_input("Reviewer name", key=f"reviewer_{selected_id}")
        rejection_reason = st.text_input("Rejection reason (required to reject)", key=f"reason_{selected_id}")
        approve_col, reject_col = st.columns(2)
        if approve_col.button("Approve this simulation", key=f"approve_{selected_id}"):
            if not approver.strip():
                st.warning("Enter the reviewer name to approve.")
            else:
                workflow.approve_request(approval_index, approver.strip(), run_id=incident["run_id"])
                st.rerun()
        if reject_col.button("Reject this plan", key=f"reject_{selected_id}"):
            if not approver.strip() or not rejection_reason.strip():
                st.warning("Enter a reviewer name and rejection reason.")
            else:
                workflow.reject_request(
                    approval_index,
                    approver.strip(),
                    rejection_reason.strip(),
                    run_id=incident["run_id"],
                )
                st.rerun()
        return

    if approval_record["status"] == "REJECTED":
        st.error(f"Rejected by {approval_record['approved_by']}: {approval_record['rejection_reason']}")
        st.info("Rejected approval blocks simulation. No output was created.")
        return

    previous_result = results.get(selected_id)
    if previous_result:
        render_recovery_result(previous_result)
        return

    st.success(f"Approved by {approval_record['approved_by']}.")
    st.warning("The next button runs a local simulation against the selected synthetic CSV and writes a new isolated output folder.")
    if st.button("Run approved simulation", key=f"simulate_{selected_id}"):
        try:
            unique_output = workflow.simulator.output_dir.parent / (
                f"{operation.lower()}-{uuid.uuid4().hex}"
            )
            unique_output.mkdir(parents=True, exist_ok=False)
            workflow.simulator.output_dir = unique_output
            source = ROOT / "data" / "raw" / "orders_batch.csv"
            if operation == "DEDUPLICATION":
                simulation = workflow.run_deduplication(approval_index, source)
            else:
                simulation = workflow.run_quarantine(approval_index, source)
            verification = workflow.verify_recovery(
                approval_index, simulation, operation
            )
            results[selected_id] = {
                "simulation": simulation,
                "verification": verification,
            }
            st.rerun()
        except Exception as exc:
            st.error(f"Simulation or verification failed: {exc}")


def render_recovery_result(result: dict) -> None:
    simulation = result["simulation"]
    verification = result["verification"]
    if verification["status"] == "PASSED":
        st.success("Simulation completed and deterministic verification passed.")
    else:
        st.error("Simulation ran, but deterministic verification failed.")
    st.json(simulation)
    st.json(verification)
    st.caption("Outputs are stored separately from source data.")


def render_audit_history() -> None:
    st.header("Audit History")
    st.caption("Local SQLite audit events from this dashboard's recovery workflow.")
    events = get_workflow().audit_logger.get_all_events()
    if not events:
        st.info("No recovery audit events have been recorded yet.")
        return
    view = pd.DataFrame(events)
    view["details"] = view["details"].map(
        lambda details: json.dumps(details, ensure_ascii=False, default=str)
    )
    st.dataframe(view, use_container_width=True, hide_index=True)


def render_input_package(context: dict) -> None:
    st.header("Input Package")
    bundle = context["bundle"]
    report = bundle["ingestion_report"]
    a, b = st.columns(2)
    a.metric("Files loaded", report["files_loaded"])
    b.metric("Raw files modified", "No" if not report["raw_files_modified"] else "Yes")
    st.dataframe(
        pd.DataFrame([{"dataset": name, "rows": count} for name, count in report["row_counts"].items()]),
        use_container_width=True,
        hide_index=True,
    )
    st.subheader("Data-quality results")
    st.dataframe(bundle["data_quality_results"], use_container_width=True, hide_index=True)
    st.subheader("Ingestion warnings")
    if report["warnings"]:
        for warning in report["warnings"]:
            st.warning(warning)
    else:
        st.success("No ingestion warnings were detected.")
    st.subheader("Schema drift demonstration")
    st.json(bundle["pipeline_config"].get("schema_drift_demo", {}))
    st.subheader("Synthetic demo incident fixture")
    st.caption("This fixture is shown for comparison only; live incidents above come from deterministic detection.")
    st.dataframe(get_demo_incidents(), use_container_width=True, hide_index=True)


st.title("🛡️ NorthStar Data Pipeline Reliability Console")
st.caption("Synthetic demo · Deterministic detection · Advisory AI · Human-approved local recovery")

try:
    context = get_dashboard_context()
except Exception as exc:
    st.error(f"Pipeline input or analysis could not be loaded: {exc}")
    st.info("Check the synthetic package in `data/raw/`, then refresh the dashboard.")
    st.stop()

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Open section",
        [
            "Overview", "Pipeline Monitor", "Incident Center", "AI Diagnosis",
            "Recovery Center", "Audit History", "Input Package",
        ],
    )
    st.divider()
    st.caption("Environment: local synthetic demo")
    st.caption("Raw input files are read-only")

if page == "Overview":
    render_overview(context)
elif page == "Pipeline Monitor":
    render_pipeline_monitor(context)
elif page == "Incident Center":
    render_incident_center(context)
elif page == "AI Diagnosis":
    render_ai_diagnosis(context)
elif page == "Recovery Center":
    render_recovery_center(context)
elif page == "Audit History":
    render_audit_history()
elif page == "Input Package":
    render_input_package(context)
