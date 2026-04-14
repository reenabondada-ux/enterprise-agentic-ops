sequenceDiagram
    autonumber
    participant T as Incident Trigger
    participant B as Event Bus
    participant P as Planner Agent
    participant L as Log Agent
    participant M as Metrics Agent
    participant K as Knowledge Agent
    participant R as RAG Service
    participant A as Aggregator Agent
    participant G as Confidence Gate
    participant E as Executor Agent
    participant V as Validator Agent
    participant S as System Tools
    participant O as Observability

    T->>B: Emit incident JSON payload
    B->>P: Dispatch incident for orchestration
    P->>O: Log state transition
    P->>P: Determine investigation focus

    par Parallel investigation
        P->>L: Analyze logs
        L->>O: Emit log findings
        L-->>A: log_summary

    and
        P->>M: Analyze metrics
        M->>O: Emit metrics findings
        M-->>A: metrics_summary

    and
        P->>K: Retrieve knowledge
        K->>R: Query runbooks / vector search
        R-->>K: Top-K relevant context
        K->>O: Emit retrieval findings
        K-->>A: knowledge_summary
    end

    A->>O: Log evidence synthesis
    A->>A: Compute confidence score
    A-->>G: confidence_score

    alt Confidence >= threshold
        G-->>E: Proceed with remediation
    else Confidence < threshold
        G-->>V: Route to validation / review
    end

    E->>S: Execute remediation actions
    E->>O: Log execution result
    E-->>V: execution_result

    V->>O: Validate system health
    alt Validation failed
        V-->>E: Retry required
    else Validation succeeded
        V-->>B: Incident resolved
    end