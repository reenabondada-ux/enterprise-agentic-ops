from typing import Dict, Any
from app.utils.retries import retry_with_backoff
from app.tools.system_tools import (
    check_service_health,
    restart_service,
    clear_cache,
    apply_config_patch,
)

def executor_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "").lower()
    actions = state.get("actions_taken", [])
    results = []

    if "cache" in description or "latency" in description:
        results.append(clear_cache("redis-cache"))
        actions.append("clear_cache(redis-cache)")

    if "timeout" in description or "service" in description:
        # apply retry with backoff for restarting the service
        results.append(retry_with_backoff(restart_service, 3, 1.0, "api-service"))
        actions.append("restart_service(api-service)")

    if "db" in description:
        results.append(apply_config_patch("database-client", "increase_pool_size"))
        actions.append("apply_config_patch(database-client, increase_pool_size)")

    results.append(check_service_health("api-service"))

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