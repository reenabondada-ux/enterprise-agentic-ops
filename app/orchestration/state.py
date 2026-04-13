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
    investigation_branches: List[str]
    investigation_focus: List[str]

    log_summary: str
    log_signals: List[str]
    log_confidence: float
    log_suspected_layer: str

    metrics: Dict[str, Any]
    metrics_summary: str
    metrics_signals: List[str]
    metrics_confidence: float
    metrics_suspected_layer: str

    knowledge_query: str
    knowledge_summary: str
    knowledge_sources: List[Dict[str, Any]]
    knowledge_confidence: float
    recommended_actions: List[Any]

    aggregate_summary: str
    root_cause: str
    service_name: str
    payload: Dict[str, Any]
    investigation_confidence: float
    confidence_threshold: float
    confidence_gate_passed: bool
    needs_human_review: bool

    actions_taken: List[str]
    executor_results: List[Dict[str, Any]]
    
    validation_result: str
    final_resolution: str
    logs: List[Dict[str, Any]]