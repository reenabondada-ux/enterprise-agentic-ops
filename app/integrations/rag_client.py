from typing import Any, Dict, List
import os
import requests
from config.settings import RAG_API_URL


def retrieve_knowledge(query: str, top_k: int = 3) -> Dict[str, Any]:
    """
    Calls the local RAG API and normalizes the response into the shape
    expected by the Knowledge Agent.
    """
    payload = {
        "query": query,
        "top_k": top_k,
    }
    resp = requests.post(f"{RAG_API_URL}/rag/query/incident", json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()

    return {
        "query": data.get("query", query),
        "summary": data.get("summary", "No answer provided"),
        "sources": data.get("sources", []),
        "confidence": data.get("confidence", 0.0),
        "recommended_actions": data.get("recommended_actions", []),
    }
