from typing import Dict, Any, List

def planner_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "").lower()
    event_type = state.get("event_type", "").lower()

    plan: List[str] = ["parallel_investigation", "aggregator", "executor", "validator"]

    investigation_branches = ["log", "metrics", "knowledge"]
    investigation_focus = list(investigation_branches)

    if ("failed" in description and "download" in description) or "file_download_failure" in event_type:
        investigation_focus = ["log", "knowledge"]
    elif "latency" in description or "latency" in event_type:
        investigation_focus = ["metrics", "log", "knowledge"]
    elif "timeout" in description or "timeout" in event_type:
        investigation_focus = ["log", "metrics", "knowledge"]
    elif "memory" in description or "memory" in event_type:
        investigation_focus = ["metrics", "log", "knowledge"]
    
    return {
        "current_agent": "planner",
        "plan": plan,
        "investigation_branches": investigation_branches,
        "investigation_focus": investigation_focus,
        "logs": state.get("logs", []) + [
            {
                "agent": "planner", 
                "message": f"Created plan: {plan}",
                "plan": plan,
                "investigation_branches": investigation_branches,
                "investigation_focus": investigation_focus,
            }
        ],
    }