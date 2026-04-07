from typing import Dict, Any
from app.tools.kb_tools import search_knowledge_base
from app.tools.log_tools import analyze_logs

def researcher_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    description = state.get("description", "")
    logs = analyze_logs(description)
    kb = search_knowledge_base(description)
    notes = [
        f"Log findings: {logs['findings']}",
        f"KB matches: {kb['top_matches']}",
    ]
    return {
        "current_agent": "researcher",
        "research_notes": state.get("research_notes", []) + notes,
        "logs": state.get("logs", []) + [
            {"agent": "researcher", "message": "Completed knowledge retrieval"}
        ],
    }