import asyncio
from typing import Any, Dict

from app.agents.log import log_agent
from app.agents.metrics import metrics_agent
from app.agents.knowledge import knowledge_agent


async def parallel_investigation_node(state: Dict[str, Any]) -> Dict[str, Any]:
    # Run the selected investigation agents concurrently against the same input state.
    # `asyncio.gather(...)` waits for all coroutines and returns their results
    # in the same order they were passed in.
    focus = state.get("investigation_focus") or ["log", "metrics", "knowledge"]
    available_agents = {
        "log": log_agent,
        "metrics": metrics_agent,
        "knowledge": knowledge_agent,
    }
    tasks = [available_agents[name](state) 
             for name in focus if name in available_agents]
    if not tasks:
        return dict(state)

    results = await asyncio.gather(*tasks)

    # Start from a shallow copy of the incoming state to preserve existing keys.
    merged_state = dict(state)

    # Combine logs from all branches into a single ordered list, then merge each
    # agent's remaining output into the final state. If there are overlapping keys,
    # the last one in the sequence wins.
    merged_logs = list(state.get("logs", []))
    for result in results:
        merged_logs.extend(result.get("logs", []))
        merged_state.update({k: v for k, v in result.items() if k != "logs"})
    merged_state["logs"] = merged_logs

    return merged_state