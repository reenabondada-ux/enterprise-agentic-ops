import pytest

from app.agents.knowledge import knowledge_agent

@pytest.mark.asyncio
async def test_knowledge_agent_returns_structured_result():
    state = {
        "event_type": "latency_spike",
        "description": "API latency increased after deployment",
        "logs": [],
    }

    result = await knowledge_agent(state)
    
    assert "current_agent" in result
    assert "knowledge_query" in result
    assert "knowledge_summary" in result
    assert "knowledge_confidence" in result
    assert "knowledge_sources" in result
    assert isinstance(result["knowledge_sources"], list)
    assert "recommended_actions" in result
    assert "logs" in result