from typing import Any, Dict, List

def _dedupe(items: List[str]) -> List[str]:
    deduped_list: List[str] = []
    for item in items:
        if item not in deduped_list:
            deduped_list.append(item)
    return deduped_list

def aggregator_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    
    evidence_parts: List[str] = []
    if state.get("log_summary"):
        evidence_parts.append(f"log: {state['log_summary']}")
    if state.get("metrics_summary"):
        evidence_parts.append(f"metrics: {state['metrics_summary']}")
    if state.get("knowledge_summary"):
        evidence_parts.append(f"knowledge: {state['knowledge_summary']}")
    evidence = " | ".join(evidence_parts) if evidence_parts else "No evidence available"

    recommended_actions = []
    recommended_actions.extend(state.get("recommended_actions", []))
    recommended_actions = _dedupe(recommended_actions)[:3]

    # Lightweight synthesis for the first version
    root_cause = "unresolved"
    if "cache" in " ".join(state.get("log_signals", []) + state.get("metrics_signals", [])).lower():
        root_cause = "cache_degradation_or_cache_miss_spike"
    elif "db_pool_saturation" in state.get("metrics_signals", []):
        root_cause = "database_connection_pool_saturation"
    elif "timeout" in state.get("log_signals", []):
        root_cause = "downstream_timeout_or_overload"

    confidence_parts = [
        state.get("log_confidence", 0.0),
        state.get("metrics_confidence", 0.0),
        state.get("knowledge_confidence", 0.0),
    ]
    confidence = round(sum(confidence_parts) / max(1, len(confidence_parts)), 2)

    return {
        "current_agent": "aggregator",
        "aggregate_summary": evidence,
        "root_cause": root_cause,
        "investigation_confidence": confidence,
        "recommended_actions": recommended_actions,
        "logs": state.get("logs", []) + [
            {
                "agent": "aggregator", 
                "message": f"Root cause: {root_cause}",
                "aggregate_summary": evidence,
                "root_cause": root_cause,
                "investigation_confidence": confidence,
                "recommended_actions": recommended_actions,
            }
        ],
    }