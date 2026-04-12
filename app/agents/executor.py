from typing import Dict, Any
from app.utils.retries import retry_with_backoff
from app.tools.system_tools import (
    check_service_health,
    restart_service,
    clear_cache,
    apply_config_patch,
    retrigger_service,
)

def executor_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "").lower()
    service_name = state.get("service_name", "unknown-service")
    actions = state.get("actions_taken", [])
    results = []

    if "cache" in description or "latency" in description:
        results.append(clear_cache("redis-cache"))
        actions.append("clear_cache(redis-cache)")

    if "timeout" in description and "service" in description:
        # apply retry with backoff for restarting the service
        results.append(retry_with_backoff(restart_service, 3, 1.0, "api-service"))
        actions.append("restart_service(api-service)")

    if "db" in description:
        results.append(apply_config_patch("database-client", "increase_pool_size"))
        actions.append("apply_config_patch(database-client, increase_pool_size)")
    
    if "failed to download" in description:
        payload = state.get("payload", {})
        results.append(retrigger_service(service_name, payload))
        actions.append(f"retrigger_service({service_name}, {payload})")
    else:
        # For other types of incidents, defining a default action 
        # to check service health as a placeholder 
        results.append(check_service_health(service_name))

    return {
        "current_agent": "executor",
        "actions_taken": actions,
        "executor_results": results,
        "logs": state.get("logs", []) + [
            {
                "agent": "executor", 
                "message": f"Actions executed: {actions}",
                "actions_taken": actions,
                "executor_results": results,
            }
        ],
    }