import asyncio
import uuid
from typing import Dict, Any
from app.observability.logger import get_logger
from app.orchestration.graph import build_graph
from app.storage.db import add_incident_event, update_incident

logger = get_logger(__name__)
graph = build_graph()

def run_incident_workflow(state: Dict[str, Any]) -> Dict[str, Any]:
    incident_id = state.get("incident_id", "unknown")
    logger.info("Starting incident workflow for incident_id=%s", incident_id)

    try:
        result = asyncio.run(graph.ainvoke(state))

        for event_log in result.get("logs", []):
            add_incident_event(
                incident_id=incident_id,
                agent=event_log.get("agent", "system"),
                message=event_log.get("message", ""),
                payload=event_log,
            )

        update_incident(
            incident_id,
            {
                "status": result.get("status", "completed"),
                "retries": result.get("retries", 0),
                "validation_result": result.get("validation_result"),
                "final_resolution": result.get("final_resolution"),
                "result_json": result,
            },
        )

        logger.info(
            "Incident workflow completed for incident_id=%s | status=%s",
            incident_id,
            result.get("status", "completed"),
        )
        return result
    
    except Exception:
        logger.exception("Incident workflow failed for incident_id=%s", incident_id)
        raise

def build_incident_state(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "incident_id": str(uuid.uuid4()),
        "event_type": payload["event_type"],
        "description": payload["description"],
        "severity": payload.get("severity", "medium"),
        "status": "queued",
        "retries": 0,
        "max_retries": payload.get("max_retries", 3),
        "logs": [],
        "actions_taken": [],
    }