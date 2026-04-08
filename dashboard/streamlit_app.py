import pandas as pd
import requests
import streamlit as st
from config.settings import API_URL

st.set_page_config(page_title="Agentic Ops Dashboard", layout="wide")
st.title("Autonomous Incident Response Dashboard")

with st.sidebar:
    st.header("Simulate Incident")
    event_type = st.selectbox(
        "Event Type",
        ["latency_spike", "service_timeout", "job_failure", "memory_leak"],
    )
    description = st.text_area(
        "Description",
        "API latency has increased beyond acceptable threshold."
    )
    severity = st.selectbox("Severity", ["low", "medium", "high", "critical"])
    max_retries = st.slider("Max Retries", 1, 5, 3)
    submit = st.button("Queue Incident")
    # run = st.button("Run Simulation")

if submit:
    payload = {
        "event_type": event_type,
        "description": description,
        "severity": severity,
        "max_retries": max_retries,
    }
    try:
        resp = requests.post(f"{API_URL}/incidents", json=payload, timeout=20)
        resp.raise_for_status()
        st.success(f"Incident queued: {resp.json()['incident_id']}")
    except Exception as e:
        st.error(f"Failed to queue incident: {e}")
        
metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)

try:
    metrics = requests.get(f"{API_URL}/metrics", timeout=20).json()
    metrics_col1.metric("Total Incidents", metrics.get("total_incidents", 0))
    metrics_col2.metric("Queue Size", metrics.get("queue_size", 0))
    metrics_col3.metric("Avg Retries", metrics.get("avg_retries", 0))
    metrics_col4.metric("Resolved", metrics.get("status_counts", {}).get("resolved", 0))
except Exception:
    st.warning("API not reachable. Start FastAPI first.")

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("Incident History")
    try:
        incidents = requests.get(f"{API_URL}/incidents?limit=100", timeout=20).json()
        df = pd.DataFrame(incidents) if incidents else pd.DataFrame()
        if not df.empty:
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No incidents yet")
    except Exception as e:
        st.error(f"Failed to load incidents: {e}")

with right:
    st.subheader("Status Breakdown")
    try:
        status_counts = metrics.get("status_counts", {})
        if status_counts:
            status_df = pd.DataFrame(
                [{"status": k, "count": v} for k, v in status_counts.items()]
            ).set_index("status")
            st.bar_chart(status_df)
        else:
            st.info("No status data yet")
    except Exception:
        pass

st.divider()

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Severity Breakdown")
    try:
        severity_counts = metrics.get("severity_counts", {})
        if severity_counts:
            sev_df = pd.DataFrame(
                [{"severity": k, "count": v} for k, v in severity_counts.items()]
            ).set_index("severity")
            st.bar_chart(sev_df)
        else:
            st.info("No severity data yet")
    except Exception:
        pass

with col_b:
    st.subheader("Incident Details")
    incident_id = st.text_input("Enter incident_id to inspect")
    if incident_id:
        try:
            detail = requests.get(f"{API_URL}/incidents/{incident_id}", timeout=20).json()
            st.json(detail)
        except Exception as e:
            st.error(f"Could not fetch incident: {e}")
