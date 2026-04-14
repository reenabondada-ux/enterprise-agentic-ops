# Enterprise Agentic Ops - Component Architecture Diagram

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#e8eaf6','primaryTextColor':'#000','primaryBorderColor':'#3f51b5','lineColor':'#5c6bc0','secondaryColor':'#fff3e0','tertiaryColor':'#e0f2f1'}}}%%
graph TB
    subgraph External["🌐 External Triggers"]
        Incident[Incident Event<br/>JSON Payload]
    end
    
    subgraph EventLayer["📨 Event Processing Layer"]
        EventBus[Event Bus<br/>---<br/>• Queue Management<br/>• Background Worker<br/>• Async Processing]
    end
    
    subgraph Orchestration["🎯 LangGraph Orchestration Engine"]
        StateManager[State Manager<br/>---<br/>Shared IncidentState]
        
        subgraph AgentLayer["🤖 Multi-Agent System"]
            Planner[Planner Agent<br/>---<br/>Strategy & Focus]
            
            subgraph ParallelBlock["⚡ Parallel Investigation Node"]
                direction LR
                LogBox[Log Agent<br/>---<br/>Error Analysis]
                MetricsBox[Metrics Agent<br/>---<br/>Performance Analysis]
                KnowledgeBox[Knowledge Agent<br/>---<br/>RAG Retrieval]
            end
            
            Aggregator[Aggregator Agent<br/>---<br/>Evidence Synthesis<br/>Confidence Scoring]
            
            ConfidenceGate{Confidence<br/>Threshold Gate<br/>---<br/>Score ≥ 0.7?}
            
            Executor[Executor Agent<br/>---<br/>Remediation Actions]
            
            Validator[Validator Agent<br/>---<br/>Result Verification]
        end
    end
    
    subgraph Integration["🔌 Integration Layer"]
        RAG[RAG Service<br/>---<br/>• Vector Search<br/>• Runbook Retrieval<br/>• Context Augmentation]
        SystemTools[System Tools<br/>---<br/>• API Calls<br/>• SSH Commands<br/>• Config Updates]
    end
    
    subgraph Utils["🛠️ Utility Layer"]
        Retry[Retry Logic<br/>---<br/>• Exponential Backoff<br/>• Max Attempts: 3<br/>• Base Delay: 1s]
        Logger[Observability<br/>---<br/>• Structured Logging<br/>• Event Tracking<br/>• Metrics Export]
    end
    
    Incident --> EventBus
    EventBus --> Planner
    
    Planner --> ParallelBlock
    Planner -.-> StateManager
    
    LogBox --> Aggregator
    MetricsBox --> Aggregator
    KnowledgeBox --> Aggregator
    
    ParallelBlock -.-> StateManager
    
    Aggregator --> ConfidenceGate
    Aggregator -.-> StateManager
    
    ConfidenceGate -->|High Confidence| Executor
    ConfidenceGate -->|Low Confidence| Validator
    
    Executor --> Validator
    Executor -.-> StateManager
    
    Validator -->|Retry Required| Executor
    Validator -->|Success| EventBus
    Validator -.-> StateManager
    
    KnowledgeBox <--> RAG
    Executor <--> SystemTools
    
    Executor <-.-> Retry
    KnowledgeBox <-.-> Retry
    
    EventBus -.-> Logger
    Planner -.-> Logger
    Aggregator -.-> Logger
    Executor -.-> Logger
    Validator -.-> Logger
    
    style Incident fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style EventBus fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style StateManager fill:#9e9e9e,stroke:#424242,stroke-width:2px,color:#fff
    
    style Planner fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style ParallelBlock fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style LogBox fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style MetricsBox fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style KnowledgeBox fill:#03a9f4,stroke:#0277bd,stroke-width:2px,color:#fff
    style Aggregator fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style ConfidenceGate fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#000
    style Executor fill:#f44336,stroke:#c62828,stroke-width:2px,color:#fff
    style Validator fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    
    style RAG fill:#00bcd4,stroke:#006064,stroke-width:2px,color:#fff
    style SystemTools fill:#00bcd4,stroke:#006064,stroke-width:2px,color:#fff
    style Retry fill:#607d8b,stroke:#263238,stroke-width:2px,color:#fff
    style Logger fill:#607d8b,stroke:#263238,stroke-width:2px,color:#fff
    
    style External fill:#fff,stroke:#9e9e9e,stroke-width:2px,stroke-dasharray: 5 5
    style EventLayer fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    style Orchestration fill:#f3e5f5,stroke:#4a148c,stroke-width:3px
    style AgentLayer fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style Integration fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    style Utils fill:#eceff1,stroke:#263238,stroke-width:2px
```

## Architecture Overview

### 🌐 **External Triggers**
Incident events arrive as JSON payloads (simulating ServiceNow, PagerDuty, etc.)

### 📨 **Event Processing Layer**
- **Event Bus**: Queue-based async processing with background worker
- Decouples incident ingestion from processing
- Enables horizontal scalability

### 🎯 **LangGraph Orchestration Engine**

#### State Manager
- Maintains shared `IncidentState` across all agents
- Enables agent coordination without direct communication
- Tracks investigation history and intermediate results

#### Multi-Agent System

1. **Planner Agent** (Entry)
   - Analyzes incident metadata
   - Determines investigation strategy
   - Outputs: `investigation_focus: ["log", "metrics", "knowledge"]`

2. **⚡ Parallel Investigation Node**
   - Three specialized agents execute concurrently via `asyncio.gather()`
   - **Log Agent**: Error log parsing, stack trace extraction
   - **Metrics Agent**: System metrics analysis (CPU, memory, latency)
   - **Knowledge Agent**: RAG-powered runbook retrieval
   
3. **Aggregator Agent** (Synthesis)
   - Combines evidence from parallel investigations
   - Calculates confidence score (0.0 - 1.0)
   - Generates ranked recommended actions

4. **Confidence Threshold Gate**
   - **≥ 0.7**: High confidence → Direct to Executor
   - **< 0.7**: Low confidence → Skip to Validator for review

5. **Executor Agent** (Remediation)
   - Executes API calls to target services
   - Applies configuration changes
   - Triggers retry operations with backoff

6. **Validator Agent** (Verification)
   - Validates execution results
   - Checks system health post-remediation
   - **Retry Loop**: Failed validation → back to Executor

### 🔌 **Integration Layer**

- **RAG Service**: Vector search over runbook corpus, returns top-K relevant documents
- **System Tools**: External APIs, SSH commands, service restarts

### 🛠️ **Utility Layer**

- **Retry Logic**: Exponential backoff (1s, 2s, 4s), max 3 attempts
- **Observability**: Structured logging, event tracking, metrics export

## Data Flow

```
Incident JSON
    ↓
Event Bus Queue
    ↓
Planner → State: {investigation_focus: [...]}
    ↓
Parallel Execution (asyncio.gather)
    ↓
State: {log_summary, metrics_summary, knowledge_summary}
    ↓
Aggregator → State: {confidence_score: 0.85, recommended_actions: [...]}
    ↓
Confidence Gate (0.85 ≥ 0.7) → Pass
    ↓
Executor → State: {execution_result: {...}}
    ↓
Validator → State: {validation_result: "success"}
    ↓
Event Bus (incident resolved)
```

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Orchestration** | LangGraph, Python asyncio |
| **State Management** | TypedDict, Pydantic models |
| **Agents** | LLM calls, rule-based logic |
| **RAG** | Vector database, embeddings |
| **Retry** | Exponential backoff, decorators |
| **Observability** | Structured logging, metrics |

## Key Design Principles

1. **Separation of Concerns**: Each agent has a single responsibility
2. **Asynchronous Execution**: Parallel investigation reduces latency
3. **Confidence-Based Routing**: Quality gates prevent false positives
4. **Resilience**: Retry loops and validation ensure robustness
5. **Observability**: Every state transition is logged and auditable
