from typing import TypedDict, List, Dict, Any

class IncidentState(TypedDict, total=False):
    incident_id: str
    event_type: str
    description: str
    severity: str
    status: str
    retries: int
    max_retries: int
    current_agent: str
    plan: List[str]
    research_notes: List[str]
    actions_taken: List[str]
    executor_results: List[Dict[str, Any]]
    validation_result: str
    final_resolution: str
    logs: List[Dict[str, Any]]