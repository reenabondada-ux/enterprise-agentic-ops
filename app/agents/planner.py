from typing import Dict, Any

def planner_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "").lower()
    plan = ["analyze_logs", "search_knowledge_base", "apply_fix", "validate"]
    if "latency" in description:
        plan.insert(0, "check_latency_metrics")
    if "timeout" in description:
        plan.insert(0, "check_service_health")
    if "memory" in description:
        plan.insert(0, "check_memory_pressure")
    return {
        "current_agent": "planner",
        "plan": plan,
        "logs": state.get("logs", []) + [
            {"agent": "planner", "message": f"Created plan: {plan}"}
        ],
    }