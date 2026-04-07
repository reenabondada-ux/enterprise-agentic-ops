from app.agents.planner import planner_agent
from app.agents.validator import validator_agent

def test_planner_creates_plan():
    state = {"description": "API latency spike", "logs": []}
    result = planner_agent(state)
    assert "plan" in result
    assert len(result["plan"]) > 0

def test_validator_returns_status():
    state = {"executor_results": [{"healthy": True}], "retries": 0, "max_retries": 3, "logs": []}
    result = validator_agent(state)
    assert result["validation_result"] == "resolved"