from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from app.models import IncidentRequest
from app.observability.logger import get_logger
from app.orchestration.graph import build_graph
from app.orchestration.event_bus import event_bus
from app.storage.db import (
    initialize_db,
    list_incidents,
    get_incident,
    list_incident_events,
    get_metrics,
)

logger = get_logger(__name__)
graph = build_graph()


# Application lifecycle manager:
# - Runs once at startup (initialize DB and start background event worker)
# - Runs once at shutdown (stop background event worker)
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    event_bus.start()
    try:
        yield
    finally:
        event_bus.stop()

# Create FastAPI application and register the lifecycle handler above.
app = FastAPI(title="Enterprise Agentic Ops", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "queue_size": event_bus.queue_size()}

# Incident producer: accepts an incoming incident and queues it for async processing.
# In production, this endpoint would be replaced by an external event source such as
# ServiceNow publishing directly into a Kafka topic, with a Kafka consumer taking over
# the role of persisting and processing incidents.
@app.post("/incidents")
def create_incident(req: IncidentRequest):
    record = event_bus.publish(req.model_dump())
    return {
        "message": "Incident queued",
        "incident_id": record["incident_id"],
        "status": record["status"],
    }

@app.get("/incidents")
def get_all_incidents(limit: int = 100):
    return list_incidents(limit=limit)

@app.get("/incidents/{incident_id}")
def get_single_incident(incident_id: str):
    incident = get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    events = list_incident_events(incident_id)
    return {
        "incident": incident,
        "events": events,
    }

@app.get("/metrics")
def metrics():
    return {
        **get_metrics(),
        "queue_size": event_bus.queue_size(),
    }