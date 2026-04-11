import asyncio
from typing import Dict, Any
from app.integrations.rag_client import retrieve_knowledge


async def knowledge_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "")
    event_type = state.get("event_type", "")
    
    query = f"{event_type}: {description}".strip()

    rag_result = await asyncio.to_thread(retrieve_knowledge, query=query, top_k=3)
    summary = rag_result.get("summary", "")
    confidence = rag_result.get("confidence", 0.0)
    recommended_actions = rag_result.get("recommended_actions", [])
    
    return {
        "current_agent": "knowledge",
        "knowledge_query": query,
        "knowledge_summary": summary,
        "knowledge_sources": rag_result.get("sources", []),
        "knowledge_confidence": confidence,
        "recommended_actions": recommended_actions,
        "logs": [
            {
                "agent": "knowledge",
                "message": "Retrieved knowledge from RAG store",
                "knowledge_query": query,
                "knowledge_summary": summary,
                "knowledge_confidence": confidence,
                "recommended_actions": recommended_actions,
            }
        ],
    }