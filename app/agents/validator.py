from typing import Dict, Any

def validator_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    retries = state.get("retries", 0)
    max_retries = state.get("max_retries", 3)
    
    healthy = True
    for item in state.get("executor_results", []):
        if isinstance(item, dict) and item.get("healthy") is False:
            healthy = False
    
    if healthy:
        result = "resolved"
        final = "Incident resolved successfully"
    elif retries < max_retries:
        retries += 1
        result = "retry_required"
        final = "Retry recommended"
    else:
        result = "escalate"
        final = "Escalate to human operator"
    
    return {
        "current_agent": "validator",
        "validation_result": result,
        "final_resolution": final,
        "status": result,
        "retries": retries,
        "logs": state.get("logs", []) + [
            {
                "agent": "validator", 
                "message": f"Validation result: {result}",
                "validation_result": result,
                "final_resolution": final,
                "retries": retries,
            }
        ],
    }