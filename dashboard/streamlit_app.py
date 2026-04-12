import altair as alt
import pandas as pd
import requests
import streamlit as st
from config.settings import API_URL


def _render_kv(title: str, data: dict):
    if not data:
        return
    st.caption(title)
    st.table(pd.DataFrame([data]))


def _render_agent_payload(agent: str, payload: dict):
    if agent == "planner":
        _render_kv(
            "Plan",
            {
                "plan": payload.get("plan"),
                "investigation_branches": payload.get("investigation_branches"),
                "investigation_focus": payload.get("investigation_focus"),
            },
        )
    elif agent == "log":
        _render_kv(
            "Log analysis",
            {
                "summary": payload.get("log_summary"),
                "signals": payload.get("log_signals"),
                "confidence": payload.get("log_confidence"),
                "suspected_layer": payload.get("log_suspected_layer"),
            },
        )
    elif agent == "metrics":
        _render_kv(
            "Metrics analysis",
            {
                "summary": payload.get("metrics_summary"),
                "signals": payload.get("metrics_signals"),
                "confidence": payload.get("metrics_confidence"),
                "suspected_layer": payload.get("metrics_suspected_layer"),
            },
        )
        if payload.get("metrics"):
            metrics = payload.get("metrics", {})
            compact = {
                "latency_ms": metrics.get("latency_ms"),
                "error_rate": metrics.get("error_rate"),
                "cpu_pct": metrics.get("cpu_pct"),
                "memory_pct": metrics.get("memory_pct"),
                "cache_hit_rate": metrics.get("cache_hit_rate"),
                "db_pool_utilization": metrics.get("db_pool_utilization"),
                "queue_depth": metrics.get("queue_depth"),
            }
            _render_kv("Metrics snapshot", compact)
    elif agent == "knowledge":
        _render_kv(
            "Knowledge",
            {
                "query": payload.get("knowledge_query"),
                "summary": payload.get("knowledge_summary"),
                "confidence": payload.get("knowledge_confidence"),
                "recommended_actions": payload.get("recommended_actions"),
            },
        )
    elif agent == "aggregator":
        _render_kv(
            "Synthesis",
            {
                "summary": payload.get("aggregate_summary"),
                "root_cause": payload.get("root_cause"),
                "confidence": payload.get("investigation_confidence"),
                "recommended_actions": payload.get("recommended_actions"),
            },
        )
    elif agent == "executor":
        _render_kv(
            "Execution",
            {
                "actions_taken": payload.get("actions_taken"),
                "executor_results": payload.get("executor_results"),
            },
        )
    elif agent == "validator":
        _render_kv(
            "Validation",
            {
                "validation_result": payload.get("validation_result"),
                "final_resolution": payload.get("final_resolution"),
                "retries": payload.get("retries"),
            },
        )


def _render_timeline(events: list):
    if not events:
        st.info("No events recorded for this incident")
        return

    for idx, event in enumerate(events, start=1):
        agent = event.get("agent", "system")
        message = event.get("message", "")
        timestamp = event.get("ts")
        payload = event.get("payload_json") or {}

        with st.expander(f"{idx}. {agent} | {timestamp}", expanded=True):
            if message:
                st.write(message)
            _render_agent_payload(agent, payload)

            filtered_payload = {
                k: v
                for k, v in payload.items()
                if k
                not in {
                    "agent",
                    "message",
                }
            }
            if filtered_payload:
                with st.expander("Raw payload"):
                    st.json(filtered_payload)

st.set_page_config(page_title="Agentic Ops Dashboard", layout="wide")
st.markdown(
    "<h1 style='text-align: center;'>Autonomous Incident Response Dashboard</h1>",
    unsafe_allow_html=True,
)

# Sidebar inputs to configure the simulated incident
with st.sidebar:
    st.header("Simulate Incident")
    event_options = {
        "File download failure": "file_download_failure",
        "Latency spike": "latency_spike",
        "Service timeout": "service_timeout",
        "Job failure": "job_failure",
        "Memory leak": "memory_leak",
    }
    event_label = st.selectbox("Event Type", list(event_options.keys()))
    event_type = event_options[event_label]

    default_descriptions = {
        "file_download_failure": (
            "gateway_service failed to download notification_data.txt; "
            #"file_download_service failed to download invoice_2024_11_07.pdf; "
            #"file not available yet in upstream storage."
        ),
        "latency_spike": "API latency has increased beyond acceptable threshold.",
        "service_timeout": "Requests are timing out when calling downstream dependencies.",
        "job_failure": "Nightly batch job failed and left the pipeline incomplete.",
        "memory_leak": "Service memory usage steadily increases until OOM.",
    }

    description_options = list(default_descriptions.values())
    description = st.selectbox("Description", description_options)
    severity = st.selectbox("Severity", ["low", "medium", "high", "critical"])
    max_retries = st.slider("Max Retries", 1, 5, 3)
    submit = st.button("Queue Incident")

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

status_col, spacer_col, severity_col = st.columns([1, 0.15, 1])

with status_col:
    st.markdown(
        "<h3 style='text-align: center;'>Status Breakdown</h3>",
        unsafe_allow_html=True,
    )
    try:
        status_counts = metrics.get("status_counts", {})
        if status_counts:
            if "escalated" in status_counts and "escalate" not in status_counts:
                status_counts["escalate"] = status_counts.pop("escalated")

            other_statuses = {"failed", "retry_required", "completed"}
            ordered_labels = ["queued", "processing", "resolved", "escalate", "others"]
            aggregated_counts = {label: 0 for label in ordered_labels}

            for status, count in status_counts.items():
                label = "others" if status in other_statuses else status
                if label not in aggregated_counts:
                    label = "others"
                aggregated_counts[label] += count

            status_rows = [
                {"status": label, "count": aggregated_counts[label]}
                for label in ordered_labels
                if aggregated_counts[label] > 0
            ]

            if status_rows:
                status_df = pd.DataFrame(status_rows)
                status_df["status"] = pd.Categorical(
                    status_df["status"], categories=ordered_labels, ordered=True
                )
                status_chart = (
                    alt.Chart(status_df)
                    .mark_bar()
                    .encode(
                        x=alt.X("status:N", sort=ordered_labels),
                        y=alt.Y("count:Q"),
                    )
                )
                st.altair_chart(status_chart, use_container_width=True)
            else:
                st.info("No status data yet")
        else:
            st.info("No status data yet")
    except Exception:
        pass

with severity_col:
    st.markdown(
        "<h3 style='text-align: center;'>Severity Breakdown</h3>",
        unsafe_allow_html=True,
    )
    try:
        severity_counts = metrics.get("severity_counts", {})
        if severity_counts:
            sev_df = pd.DataFrame(
                [{"severity": k, "count": v} for k, v in severity_counts.items()]
            )
            severity_order = ["low", "medium", "high", "critical"]
            sev_df["severity"] = pd.Categorical(
                sev_df["severity"], categories=severity_order, ordered=True
            )
            sev_df = sev_df.set_index("severity").reindex(severity_order).fillna(0)
            severity_chart = (
                alt.Chart(sev_df.reset_index())
                .mark_bar()
                .encode(
                    x=alt.X("severity:N", sort=severity_order),
                    y=alt.Y("count:Q"),
                )
            )
            st.altair_chart(severity_chart, use_container_width=True)
        else:
            st.info("No severity data yet")
    except Exception:
        pass

st.divider()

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

st.divider()

st.subheader("Incident Details")
incident_id = st.text_input("Enter incident_id to inspect")
if incident_id:
    try:
        detail = requests.get(f"{API_URL}/incidents/{incident_id}", timeout=20).json()
        incident = detail.get("incident")
        events = detail.get("events", [])

        if incident:
            st.caption("Incident summary")
            incident_df = pd.DataFrame([incident]).drop(
                columns=["result_json"], errors="ignore"
            )
            st.dataframe(incident_df, hide_index=True, use_container_width=True)
        st.subheader("Incident Timeline")
        _render_timeline(events)
    except Exception as e:
        # Surface errors to the user
        st.error(f"Failed to run simulation: {e}")