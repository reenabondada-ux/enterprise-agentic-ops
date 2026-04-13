from typing import Any, Dict, List
from config.settings import CONFIDENCE_THRESHOLD

def _dedupe(items: List[Any]) -> List[Any]:
    deduped_list: List[Any] = []
    for item in items:
        if item not in deduped_list:
            deduped_list.append(item)
    return deduped_list

# In a real implementation, this would likely involve more complex 
# parsing logic or ML-based extraction
def _extract_service_name(evidence: str) -> str:
    evidence_lower = evidence.lower()
    if "document-archival-service" in evidence_lower:
        return "document-archival-service"
    if "gateway_service" in evidence_lower:
        return "gateway_service"
    return ""

# In a real implementation, this would likely involve more complex 
# parsing logic or ML-based extraction
def _extract_file_name(evidence: str) -> str:
    return "notification_data.txt"

# In a real implementation, this would involve more complex logic to synthesize payload
def _generate_payload(service_name: str, file_name: str, evidence: str) -> Dict[str, Any]:
    if "document-archival-service" in service_name:
        return {
            "service": service_name,
            "action": "retry",
            "operation": "archive_document",
            "retry_strategy": "exponential_backoff",
            "max_attempts": 3,
        }
    if "gateway_service" in service_name:  
        return {
            "service": service_name,
            "action": "retry",
            "operation": "file_download",
            "file_name": file_name,
        }

def aggregator_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    investigation_focus = state.get("investigation_focus") or ["log", "metrics", "knowledge"]
    investigation_set = set(investigation_focus)

    evidence_parts: List[str] = []
    if "log" in investigation_set and state.get("log_summary"):
        evidence_parts.append(f"log: {state['log_summary']}")
    if "metrics" in investigation_set and state.get("metrics_summary"):
        evidence_parts.append(f"metrics: {state['metrics_summary']}")
    if "knowledge" in investigation_set and state.get("knowledge_summary"):
        evidence_parts.append(f"knowledge: {state['knowledge_summary']}")
    evidence = " | ".join(evidence_parts) if evidence_parts else "No evidence available"

    recommended_actions = []
    recommended_actions.extend(state.get("recommended_actions", []))
    recommended_actions = _dedupe(recommended_actions)[:3]

    # Lightweight synthesis for the first version
    log_signals = state.get("log_signals", []) if "log" in investigation_set else []
    metrics_signals = state.get("metrics_signals", []) if "metrics" in investigation_set else []
    root_cause = "unresolved"
    service_name = None
    payload = None

    if "file_download_failure" in log_signals:
        root_cause = "upstream_file_not_ready"
        service_name = _extract_service_name(evidence)
        file_name = _extract_file_name(evidence)
        payload = _generate_payload(service_name, file_name, evidence)
    elif "cache" in " ".join(log_signals + metrics_signals).lower():
        root_cause = "cache_degradation_or_cache_miss_spike"
    elif "db_pool_saturation" in metrics_signals:
        root_cause = "database_connection_pool_saturation"
    elif "timeout" in log_signals:
        root_cause = "downstream_timeout_or_overload"
        service_name = _extract_service_name(evidence)
        payload = _generate_payload(service_name, None, evidence)

    confidence_parts: List[float] = []
    if "log" in investigation_set:
        confidence_parts.append(state.get("log_confidence", 0.0))
    if "metrics" in investigation_set:
        confidence_parts.append(state.get("metrics_confidence", 0.0))
    if "knowledge" in investigation_set:
        confidence_parts.append(state.get("knowledge_confidence", 0.0))

    confidence_gate_passed = True
    needs_human_review = False
    confidence_threshold = float(state.get("confidence_threshold", CONFIDENCE_THRESHOLD))
    confidence = round(sum(confidence_parts) / max(1, len(confidence_parts)), 2)

    if confidence < confidence_threshold:
        confidence_gate_passed = False
        needs_human_review = True
        recommended_actions = [
            {
                "action": "escalate_to_human_operator",
                "reason": "Low aggregate confidence",
                "investigation_confidence": confidence,
                "confidence_threshold": confidence_threshold,
            },
        ]

    return {
        "current_agent": "aggregator",
        "aggregate_summary": evidence,
        "root_cause": root_cause,
        "service_name": service_name,
        "payload": payload,
        "investigation_confidence": confidence,
        "confidence_threshold": confidence_threshold,
        "confidence_gate_passed": confidence_gate_passed,
        "needs_human_review": needs_human_review,
        "recommended_actions": recommended_actions,
        "logs": state.get("logs", []) + [
            {
                "agent": "aggregator", 
                "message": f"Root cause: {root_cause}",
                "aggregate_summary": evidence,
                "root_cause": root_cause,
                "service_name": service_name,
                "payload": payload,
                "investigation_confidence": confidence,
                "confidence_threshold": confidence_threshold,
                "confidence_gate_passed": confidence_gate_passed,
                "needs_human_review": needs_human_review,
                "recommended_actions": recommended_actions,
            }
        ],
    }