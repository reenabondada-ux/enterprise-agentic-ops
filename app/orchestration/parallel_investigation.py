import asyncio
from typing import Any, Dict

from app.agents.log import log_agent
from app.agents.metrics import metrics_agent
from app.agents.knowledge import knowledge_agent


async def parallel_investigation_node(state: Dict[str, Any]) -> Dict[str, Any]:
    # Run independent investigation concurrently against same input state.
    # `asyncio.gather(...)` waits for all coroutines to complete parallely and 
    # returns their results in the same order they were passed in.
    log_result, metrics_result, knowledge_result = await asyncio.gather(
        log_agent(state),
        metrics_agent(state),
        knowledge_agent(state),
    )

    # Start from a shallow copy of the incoming state to preserve existing keys.
    merged_state = dict(state)

    # Merge each agent's remaining output into the final state.
    # If there are overlapping keys, the last one in the sequence wins.
    # We exclude per-agent "logs" here to avoid clobbering the merged logs.
    log_result_excluding_logs = {
        k: v for k, v in log_result.items() if k != "logs"
    }
    metrics_result_excluding_logs = {
        k: v for k, v in metrics_result.items() if k != "logs"
    }
    knowledge_result_excluding_logs = {
        k: v for k, v in knowledge_result.items() if k != "logs"
    }

    merged_state.update(log_result_excluding_logs)
    merged_state.update(metrics_result_excluding_logs)
    merged_state.update(knowledge_result_excluding_logs)

    # Combine logs from all branches into a single ordered list.
    merged_state["logs"] = (
        state.get("logs", []) 
        + log_result.get("logs", [])
        + metrics_result.get("logs", [])
        + knowledge_result.get("logs", [])
    )
    
    return merged_state