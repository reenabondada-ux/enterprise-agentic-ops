from langgraph.graph import StateGraph, END
from app.orchestration.state import IncidentState
from app.agents.planner import planner_agent
from app.agents.researcher import researcher_agent
from app.agents.executor import executor_agent
from app.agents.validator import validator_agent

def build_graph():
    graph = StateGraph(IncidentState)
    graph.add_node("planner", planner_agent)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("executor", executor_agent)
    graph.add_node("validator", validator_agent)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "executor")
    graph.add_edge("executor", "validator")

    def route_after_validation(state: IncidentState):
        if state.get("validation_result") == "retry_required":
            return "executor"
        return END

    graph.add_conditional_edges(
        "validator",
        route_after_validation,
        {
            "executor": "executor",
            END: END,
        },
    )
    return graph.compile()