import uuid
from fastapi import FastAPI
from app.models import IncidentRequest
from app.observability.logger import get_logger
from app.orchestration.graph import build_graph

app = FastAPI(title="Enterprise Agentic Ops")
logger = get_logger(__name__)
graph = build_graph()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/simulate_incident")
def simulate_incident(incident: IncidentRequest):
    incident_id = str(uuid.uuid4())
    logger.info(
        "Received incident simulation request | incident_id=%s | event_type=%s | severity=%s",
        incident_id,
        incident.event_type,
        incident.severity,
    )

    state = {
        "incident_id": incident_id,
        "event_type": incident.event_type,
        "description": incident.description,
        "severity": incident.severity,
        "status": "open",
        "retries": 0,
        "max_retries": incident.max_retries,
        "logs": [],
        "actions_taken": [],
        "research_notes": [],
    }

    try:
        result = graph.invoke(state)
        logger.info(
            "Incident simulation completed | incident_id=%s | status=%s | actions=%s | notes=%s",
            incident_id,
            result.get("status"),
            len(result.get("actions_taken", [])),
            len(result.get("research_notes", [])),
        )
        return result
    except Exception:
        logger.exception("Incident simulation failed | incident_id=%s", incident_id)
        raise