import pandas as pd
import requests
import streamlit as st

# Page configuration and title
st.set_page_config(page_title="Agentic Ops Dashboard", layout="wide")
st.title("Autonomous Incident Response Dashboard")

# Sidebar inputs to configure the simulated incident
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
    run = st.button("Run Simulation")

# On button click, call the backend simulation API and render results
if run:
    # Build request payload from the sidebar inputs
    payload = {
        "event_type": event_type,
        "description": description,
        "severity": severity,
        "max_retries": max_retries,
    }
    try:
        # Call the API and parse the response
        resp = requests.post("http://localhost:8080/simulate_incident", json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()

        # Two-column layout for summary + timeline
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Final Status")
            st.metric("Resolution", data.get("final_resolution", "N/A"))
            st.write("Validation:", data.get("validation_result", "N/A"))
            st.write("Retries:", data.get("retries", 0))
        with col2:
            st.subheader("Agent Timeline")
            logs = data.get("logs", [])
            if logs:
                st.dataframe(pd.DataFrame(logs), use_container_width=True)
            else:
                st.info("No logs yet")

        # Detailed sections
        st.subheader("Actions Taken")
        st.write(data.get("actions_taken", []))
        st.subheader("Research Notes")
        st.write(data.get("research_notes", []))
        st.subheader("Full JSON Response")
        st.json(data)
    except Exception as e:
        # Surface errors to the user
        st.error(f"Failed to run simulation: {e}")