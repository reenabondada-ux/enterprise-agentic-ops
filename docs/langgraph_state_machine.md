# Enterprise Agentic Ops - LangGraph State Machine Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#e3f2fd','primaryTextColor':'#000','primaryBorderColor':'#1976d2','lineColor':'#1976d2','secondaryColor':'#fff3e0','tertiaryColor':'#f3e5f5'}}}%%
graph TD
    Start([Incident Event]) --> Planner[Planner Agent<br/>---<br/>Analyzes incident<br/>Determines investigation focus]
    
    Planner --> ParallelInvest{Parallel Investigation}
    
    ParallelInvest --> LogAgent[Log Agent<br/>---<br/>Analyzes error logs<br/>Extracts patterns]
    ParallelInvest --> MetricsAgent[Metrics Agent<br/>---<br/>Reviews system metrics<br/>Identifies anomalies]
    ParallelInvest --> KnowledgeAgent[Knowledge Agent<br/>---<br/>Queries RAG system<br/>Retrieves runbooks]
    
    LogAgent --> Aggregator[Aggregator Agent<br/>---<br/>Synthesizes evidence<br/>Calculates confidence score]
    MetricsAgent --> Aggregator
    KnowledgeAgent --> Aggregator
    
    Aggregator --> ConfidenceGate{Confidence Score<br/>≥ Threshold?}
    
    ConfidenceGate -->|Yes<br/>High Confidence| Executor[Executor Agent<br/>---<br/>Executes remediation<br/>Applies fix actions]
    ConfidenceGate -->|No<br/>Low Confidence| Validator[Validator Agent<br/>---<br/>Validates results<br/>Verifies success]
    
    Executor --> Validator
    
    Validator --> ValidationCheck{Validation<br/>Result}
    
    ValidationCheck -->|Retry Required<br/>Failed validation| Executor
    ValidationCheck -->|Success<br/>Passed validation| End([Incident Resolved])
    
    style Start fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style End fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style Planner fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style ParallelInvest fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#fff
    style LogAgent fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style MetricsAgent fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style KnowledgeAgent fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style Aggregator fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style ConfidenceGate fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#000
    style Executor fill:#f44336,stroke:#c62828,stroke-width:2px,color:#fff
    style Validator fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style ValidationCheck fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#000
    
    classDef parallelBox fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    class LogAgent,MetricsAgent,KnowledgeAgent parallelBox
```

## Workflow Explanation

### 1. **Planner Agent** (Entry Point)
- Receives incident event
- Analyzes incident type and severity
- Determines investigation focus: `["log", "metrics", "knowledge"]`

### 2. **Parallel Investigation** (Concurrent Execution)
Three specialized agents execute simultaneously via `asyncio.gather()`:
- **Log Agent**: Parses error logs, extracts stack traces
- **Metrics Agent**: Analyzes CPU, memory, request latency
- **Knowledge Agent**: Queries RAG system for relevant runbooks

### 3. **Aggregator Agent** (Synthesis)
- Combines evidence from all investigation agents
- Calculates **confidence score** (0.0 - 1.0)
- Generates recommended actions

### 4. **Confidence Gate** (Decision Point)
- **High Confidence** (≥ threshold): Direct to Executor
- **Low Confidence** (< threshold): Skip to Validator for review

### 5. **Executor Agent** (Remediation)
- Executes API calls to remediate issue
- Applies configuration changes
- Performs retry operations

### 6. **Validator Agent** (Verification)
- Validates execution results
- Checks system health
- **Retry Loop**: If validation fails, returns to Executor

### 7. **End State**
- Incident marked as resolved
- Audit log persisted to database

---

## Key Design Patterns

| Pattern | Implementation |
|---------|---------------|
| **Parallel Execution** | `asyncio.gather()` for concurrent agent execution |
| **Confidence-Based Routing** | Conditional edges based on confidence threshold |
| **Retry Loop** | Validator → Executor retry mechanism with backoff |
| **State Management** | LangGraph `StateGraph` with shared incident state |
| **RAG Integration** | Knowledge agent queries external runbook repository |

---

## State Schema

```python
IncidentState = {
    "incident_id": str,
    "investigation_focus": List[str],
    "log_summary": str,
    "metrics_summary": str,
    "knowledge_summary": str,
    "confidence_score": float,
    "confidence_gate_passed": bool,
    "recommended_actions": List[str],
    "execution_result": Dict,
    "validation_result": str,  # "retry_required" | "success"
}
```
