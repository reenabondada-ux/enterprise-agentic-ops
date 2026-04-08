import queue
import threading
from typing import Dict, Any
from app.orchestration.runner import build_incident_state, run_incident_workflow
from app.storage.db import create_incident, update_incident, add_incident_event


class EventBus:
    def __init__(self):
        self.queue: queue.Queue[Dict[str, Any]] = queue.Queue()
        self.running = False
        self.worker_thread = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()

    def stop(self):
        self.running = False
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2)

    def publish(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        state = build_incident_state(payload)
        create_incident(state)
        self.queue.put(state)
        add_incident_event(
            incident_id=state["incident_id"],
            agent="event_bus",
            message="Incident queued for processing",
            payload=payload,
        )
        return state

    def _worker(self):
        while self.running:
            try:
                state = self.queue.get(timeout=1)
            except queue.Empty:
                continue
            
            try:
                update_incident(state["incident_id"], {"status": "processing"})
                run_incident_workflow(state)
            except Exception as e:
                update_incident(
                    state["incident_id"],
                    {
                        "status": "failed",
                        "final_resolution": f"Worker failure: {str(e)}",
                    },
                )
                add_incident_event(
                    incident_id=state["incident_id"],
                    agent="worker",
                    message=f"Workflow failure: {str(e)}",
                    payload={"error": str(e)},
                )
            finally:
                self.queue.task_done()

    def queue_size(self) -> int:
        return self.queue.qsize()

event_bus = EventBus()