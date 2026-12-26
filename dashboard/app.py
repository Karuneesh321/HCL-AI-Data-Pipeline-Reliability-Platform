"""Streamlit operations console scaffold for Day 06.

Run from the repository root with: streamlit run dashboard/app.py
The bundled incident register is explicitly a synthetic demo fixture until
Prajana's deterministic incident detector is integrated.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ingestion import load_inputs  # noqa: E402
from src.severity import prioritize_incidents  # noqa: E402

st.set_page_config(page_title="NorthStar | Data Reliability Console", page_icon="🛡️", layout="wide")


@st.cache_data(show_spinner="Loading synthetic pipeline files...")
def get_data() -> dict:
    return load_inputs(ROOT / "data" / "raw")


@st.cache_data(show_spinner=False)
def get_demo_incidents() -> pd.DataFrame:
    path = ROOT / "reports" / "demo_incident_register.csv"
    return pd.read_csv(path)


st.title("🛡️ NorthStar Data Pipeline Reliability Console")
st.caption("AI-assisted incident diagnosis · Deterministic metrics · Controlled local recovery")

try:
    bundle = get_data()
except Exception as exc:  # Keep the console usable while showing actionable input errors.
    st.error(f"Input package could not be loaded: {exc}")
    st.info("Run `python scripts/generate_synthetic_data.py` from the repository root, then refresh this page.")
    st.stop()

runs = bundle["pipeline_runs"]
orders = bundle["orders_batch"]
payments = bundle["payments_batch"]
logs = bundle["pipeline_logs"]
dq = bundle["data_quality_results"]
incidents_raw = get_demo_incidents()
thresholds = bundle["pipeline_config"].get("expected_thresholds", {}).get("severity", {})
incidents = prioritize_incidents(incidents_raw, thresholds)

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Open section", ["Overview", "Pipeline Monitor", "Incident Center", "Input Package"])
    st.divider()
    st.caption("Environment: local synthetic demo")
    st.caption("Raw input files are read-only")

if page == "Overview":
    failed_runs = int(runs["status"].astype("string").str.upper().eq("FAILED").sum())
    warning_runs = int(runs["status"].astype("string").str.upper().eq("WARNING").sum())
    critical_count = int(incidents["severity"].eq("CRITICAL").sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pipeline runs", f"{len(runs):,}")
    c2.metric("Failed runs", f"{failed_runs:,}")
    c3.metric("Warning runs", f"{warning_runs:,}")
    c4.metric("Critical incidents", f"{critical_count:,}")

    st.subheader("Incident priority queue")
    st.dataframe(
        incidents[["priority_rank", "incident_id", "title", "severity", "priority_score", "status"]],
        use_container_width=True,
        hide_index=True,
    )
    left, right = st.columns(2)
    with left:
        st.subheader("Pipeline run status")
        status_counts = runs["status"].value_counts().rename_axis("status").reset_index(name="runs")
        st.bar_chart(status_counts, x="status", y="runs")
    with right:
        st.subheader("Input data volumes")
        volumes = pd.DataFrame({"dataset": ["Orders", "Payments", "Inventory", "Logs"], "rows": [len(orders), len(payments), len(bundle["inventory_snapshot"]), len(logs)]})
        st.bar_chart(volumes, x="dataset", y="rows")
    st.info("The incident queue currently uses `reports/demo_incident_register.csv` as a synthetic dashboard fixture. Replace it with Prajana's detector output during integration.")

elif page == "Pipeline Monitor":
    st.subheader("Pipeline execution history")
    run_view = runs.copy()
    run_view["load_gap"] = (run_view["source_count"] - run_view["loaded_count"]).clip(lower=0)
    run_view["load_rate_pct"] = (run_view["loaded_count"] / run_view["source_count"].replace(0, pd.NA) * 100).round(2)
    st.dataframe(run_view, use_container_width=True, hide_index=True)
    st.subheader("Task execution details")
    st.dataframe(bundle["pipeline_tasks"], use_container_width=True, hide_index=True)
    st.subheader("Pipeline logs")
    st.dataframe(logs.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)

elif page == "Incident Center":
    st.subheader("Ranked incident register")
    st.caption("Severity and ranking are calculated locally using the documented deterministic rules.")
    st.dataframe(incidents, use_container_width=True, hide_index=True)
    selected_id = st.selectbox("Inspect incident", incidents["incident_id"].tolist())
    selected = incidents.loc[incidents["incident_id"] == selected_id].iloc[0]
    st.markdown(f"### {selected['title']}")
    st.write(selected["summary"])
    st.write(f"**Severity:** {selected['severity']}  ·  **Priority score:** {selected['priority_score']}/100")
    run_logs = logs.loc[logs["run_id"] == selected["run_id"]]
    st.markdown("**Supporting log evidence**")
    if run_logs.empty:
        st.warning("No matching log lines were found for this run.")
    else:
        st.dataframe(run_logs, use_container_width=True, hide_index=True)
    st.caption("AI diagnosis and recovery controls will be connected after the AI and recovery modules are merged. No recovery action is performed by this dashboard scaffold.")

elif page == "Input Package":
    st.subheader("Synthetic input package")
    report = bundle["ingestion_report"]
    a, b = st.columns(2)
    a.metric("Files loaded", report["files_loaded"])
    b.metric("Raw files modified", "No" if not report["raw_files_modified"] else "Yes")
    st.dataframe(pd.DataFrame([{"file": f"{name}.csv", "rows": count} for name, count in report["row_counts"].items()]), use_container_width=True, hide_index=True)
    st.subheader("Data-quality results")
    st.dataframe(dq, use_container_width=True, hide_index=True)
    st.subheader("Ingestion warnings")
    if report["warnings"]:
        for warning in report["warnings"]:
            st.warning(warning)
    else:
        st.success("No ingestion warnings were detected.")
    st.subheader("Schema drift demonstration")
    st.json(bundle["pipeline_config"].get("schema_drift_demo", {}))
