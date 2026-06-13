# Enterprise Agentic Ops - Sequence Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#e3f2fd','primaryTextColor':'#000','primaryBorderColor':'#1976d2','lineColor':'#5c6bc0','secondaryColor':'#fff3e0','tertiaryColor':'#f3e5f5','actorTextColor':'#000','actorBkg':'#2196f3','actorBorder':'#1565c0','signalColor':'#000','signalTextColor':'#000','labelBoxBkgColor':'#fff3e0','labelBoxBorderColor':'#ff9800','labelTextColor':'#000','loopTextColor':'#000','noteBkgColor':'#fff9c4','noteBorderColor':'#f57f17','noteTextColor':'#000'}}}%%
sequenceDiagram
    participant Client as 🌐 Client/External System
    participant API as 📡 FastAPI
    participant EventBus as 📨 Event Bus
    participant State as 💾 State Manager
    participant Graph as 🎯 LangGraph Engine
    participant Planner as 🧠 Planner Agent
    participant LogAgent as 📝 Log Agent
    participant MetricsAgent as 📊 Metrics Agent
    participant KnowledgeAgent as 📚 Knowledge Agent
    participant RAG as 🔍 RAG Service
    participant Aggregator as 🔄 Aggregator Agent
    participant Executor as ⚡ Executor Agent
    participant SystemTools as 🛠️ System Tools
    participant Validator as ✅ Validator Agent
    
    rect rgb(232, 245, 233)
        Note over Client,API: 1. INCIDENT SUBMISSION
        Client->>+API: POST /incidents<br/>{incident_id, description, severity}
        API->>EventBus: publish(incident_event)
        EventBus-->>API: {incident_id, status: "queued"}
        API-->>-Client: 202 Accepted<br/>{incident_id, status: "queued"}
    end
    
    rect rgb(255, 243, 224)
        Note over EventBus,Graph: 2. ASYNC PROCESSING
        EventBus->>+Graph: process_incident(event)
        Graph->>State: initialize_state(incident_id)
        State-->>Graph: IncidentState created
    end
    
    rect rgb(227, 242, 253)
        Note over Graph,Planner: 3. PLANNING PHASE
        Graph->>+Planner: plan(state)
        Planner->>Planner: analyze_incident_type()
        Planner->>State: update({investigation_focus: ["log", "metrics", "knowledge"]})
        Planner-->>-Graph: state_updated
    end
    
    rect rgb(243, 229, 245)
        Note over Graph,RAG: 4. PARALLEL INVESTIGATION (asyncio.gather)
        par Concurrent Execution
            Graph->>+LogAgent: investigate(state)
            LogAgent->>LogAgent: parse_error_logs()
            LogAgent->>LogAgent: extract_stack_traces()
            LogAgent->>State: update({log_summary: "..."})
            LogAgent-->>-Graph: log_evidence
        and
            Graph->>+MetricsAgent: investigate(state)
            MetricsAgent->>MetricsAgent: analyze_metrics()
            MetricsAgent->>MetricsAgent: detect_anomalies()
            MetricsAgent->>State: update({metrics_summary: "..."})
            MetricsAgent-->>-Graph: metrics_evidence
        and
            Graph->>+KnowledgeAgent: investigate(state)
            KnowledgeAgent->>+RAG: retrieve_knowledge(query, top_k=3)
            RAG->>RAG: vector_search(runbooks)
            RAG-->>-KnowledgeAgent: {summary, sources, confidence}
            KnowledgeAgent->>State: update({knowledge_summary: "..."})
            KnowledgeAgent-->>-Graph: knowledge_evidence
        end
        Graph->>Graph: merge_parallel_results()
    end
    
    rect rgb(255, 249, 196)
        Note over Graph,Aggregator: 5. AGGREGATION & CONFIDENCE SCORING
        Graph->>+Aggregator: aggregate(state)
        Aggregator->>State: read(log_summary, metrics_summary, knowledge_summary)
        State-->>Aggregator: evidence_data
        Aggregator->>Aggregator: synthesize_evidence()
        Aggregator->>Aggregator: calculate_confidence_score()
        Aggregator->>State: update({confidence_score: 0.85, recommended_actions: [...]})
        Aggregator-->>-Graph: aggregation_complete
    end
    
    rect rgb(255, 235, 238)
        Note over Graph,Validator: 6. CONFIDENCE GATE & EXECUTION
        Graph->>Graph: evaluate_confidence_gate(0.85 >= 0.7)
        
        alt High Confidence (score >= threshold)
            Graph->>+Executor: execute(state)
            Executor->>State: read(recommended_actions)
            State-->>Executor: actions_list
            Executor->>+SystemTools: apply_remediation(action_payload)
            SystemTools->>SystemTools: retry_with_backoff()
            SystemTools-->>-Executor: execution_result
            Executor->>State: update({execution_result: {...}})
            Executor-->>-Graph: execution_complete
        else Low Confidence (score < threshold)
            Graph->>Validator: skip_to_validation(state)
            Note over Validator: Manual review required
        end
    end
    
    rect rgb(232, 245, 233)
        Note over Graph,Validator: 7. VALIDATION & RETRY LOOP
        Graph->>+Validator: validate(state)
        Validator->>State: read(execution_result)
        State-->>Validator: result_data
        Validator->>Validator: verify_system_health()
        Validator->>Validator: check_remediation_success()
        
        alt Validation Failed
            Validator->>State: update({validation_result: "retry_required"})
            Validator-->>-Graph: retry_required
            Note over Graph,Executor: RETRY LOOP
            Graph->>+Executor: retry_execution(state)
            Executor->>+SystemTools: apply_remediation(updated_payload)
            SystemTools-->>-Executor: execution_result
            Executor->>State: update({execution_result: {...}, retry_count: +1})
            Executor-->>-Graph: execution_complete
            Graph->>+Validator: validate(state)
            Validator->>Validator: verify_system_health()
            Validator->>State: update({validation_result: "success"})
            Validator-->>-Graph: validation_success
        else Validation Passed
            Validator->>State: update({validation_result: "success"})
            Validator-->>-Graph: validation_success
        end
    end
    
    rect rgb(227, 242, 253)
        Note over Graph,EventBus: 8. COMPLETION & PERSISTENCE
        Graph->>State: finalize_incident(status: "resolved")
        State->>State: persist_to_postgresql()
        Graph-->>-EventBus: incident_resolved
        EventBus->>EventBus: log_event(incident_id, "resolved")
    end
    
    Note over Client,Validator: Incident successfully remediated and closed
```

## Sequence Flow Explanation

### **Phase 1: Incident Submission** 🌐
- Client submits incident via REST API
- FastAPI publishes event to Event Bus
- Returns 202 Accepted with incident ID
- Processing happens asynchronously

### **Phase 2: Async Processing** 📨
- Event Bus worker picks up the incident
- LangGraph Engine initializes
- State Manager creates `IncidentState` object

### **Phase 3: Planning** 🧠
- Planner Agent analyzes incident metadata
- Determines investigation strategy
- Updates state: `investigation_focus: ["log", "metrics", "knowledge"]`

### **Phase 4: Parallel Investigation** ⚡
Three agents execute **concurrently** via `asyncio.gather()`:

#### Log Agent 📝
- Parses error logs
- Extracts stack traces and error patterns
- Updates state with `log_summary`

#### Metrics Agent 📊
- Analyzes system metrics (CPU, memory, latency)
- Detects anomalies and correlations
- Updates state with `metrics_summary`

#### Knowledge Agent 📚
- Queries RAG service for relevant runbooks
- Retrieves top-K similar incidents
- Updates state with `knowledge_summary` and `confidence`

**Results merged** into shared state.

### **Phase 5: Aggregation** 🔄
- Aggregator synthesizes evidence from all agents
- Calculates **confidence score** (0.0 - 1.0)
- Generates ranked recommended actions
- Updates state with aggregated findings

### **Phase 6: Confidence Gate & Execution** 🎯

#### Decision Point
```
if confidence_score >= 0.7:
    route → Executor
else:
    route → Validator (manual review)
```

#### High Confidence Path
- Executor receives recommended actions
- Calls System Tools to apply remediation
- Uses **retry_with_backoff** for resilience
- Updates state with execution results

### **Phase 7: Validation & Retry Loop** ✅

#### Validator Checks
1. System health verification
2. Remediation success confirmation
3. Error rate validation

#### Retry Logic
```
if validation_result == "retry_required":
    Validator → Executor (with updated payload)
    retry_count += 1
    max_retries = 3
```

Exponential backoff: 1s → 2s → 4s

### **Phase 8: Completion** 💾
- State finalized with resolution details
- Persisted to PostgreSQL for audit trail
- Event Bus logs completion
- Dashboard updated

## Key Interaction Patterns

| Pattern | Description |
|---------|-------------|
| **Async/Await** | Event Bus decouples ingestion from processing |
| **Parallel Execution** | `asyncio.gather()` runs 3 agents concurrently |
| **Shared State** | All agents communicate via State Manager |
| **Conditional Routing** | Confidence gate determines execution path |
| **Retry Loop** | Validator → Executor feedback cycle |
| **Idempotency** | State updates are atomic and traceable |

## Timing Characteristics

```
Total Time: ~8-15 seconds (depending on RAG latency)

┌─────────────────────────────────────────┐
│ API Response: <100ms (async queued)     │
├─────────────────────────────────────────┤
│ Planning: ~500ms                        │
├─────────────────────────────────────────┤
│ Parallel Investigation: ~3-8s           │
│   ├─ Log Agent: ~1-2s                   │
│   ├─ Metrics Agent: ~1-2s               │
│   └─ Knowledge Agent: ~2-5s (RAG query) │
├─────────────────────────────────────────┤
│ Aggregation: ~500ms                     │
├─────────────────────────────────────────┤
│ Execution: ~2-4s (with retries)         │
├─────────────────────────────────────────┤
│ Validation: ~1-2s                       │
└─────────────────────────────────────────┘
```

## State Evolution Timeline

```python
t=0:    {incident_id: "INC-001"}
t=0.5s: {investigation_focus: ["log", "metrics", "knowledge"]}
t=4s:   {log_summary: "...", metrics_summary: "...", knowledge_summary: "..."}
t=5s:   {confidence_score: 0.85, recommended_actions: [...]}
t=8s:   {execution_result: {...}}
t=10s:  {validation_result: "success"}
```

## Error Handling

- **RAG Timeout**: Knowledge Agent degrades gracefully, continues with log/metrics
- **Executor Failure**: Retry with exponential backoff (max 3 attempts)
- **Validation Failure**: Loop back to Executor with adjusted parameters
- **System Tools Unavailable**: Mark for manual intervention

## Observability Touchpoints

Every state transition is logged:
- Incident received → Event Bus
- Agent execution → Structured logs
- State updates → PostgreSQL
- Metrics → Dashboard (Streamlit)
