import uuid

from app.agents.planner import planner_agent
from app.agents.validator import validator_agent
from app.storage.db import initialize_db, create_incident, get_incident

def test_planner_creates_plan():
    state = {"description": "API latency spike", "logs": []}
    result = planner_agent(state)
    assert "plan" in result
    assert len(result["plan"]) > 0

def test_validator_returns_status():
    state = {"executor_results": 
             [{"healthy": True}], "retries": 0, "max_retries": 3, "logs": []}
    result = validator_agent(state)
    assert result["validation_result"] == "resolved"

def test_postgres_persistence():
    initialize_db()
    incident_id = f"test-incident-{uuid.uuid4()}"
    create_incident(
        {
            "incident_id": incident_id,
            "event_type": "latency_spike",
            "description": "test",
            "severity": "high",
            "status": "queued",
            "retries": 0,
            "max_retries": 3,
        }
    )
    incident = get_incident(incident_id)
    assert incident is not None
    assert incident["status"] == "queued"