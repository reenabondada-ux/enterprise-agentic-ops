# Enterprise Agentic Ops 
## Python, LangGraph, FastAPI, PostgreSQL, Streamlit

- Built a multi-agent AI system for automated enterprise incident response, orchestrating 6 specialized agents (Planner, Log, Metrics, Knowledge, Aggregator, Executor, Validator) using LangGraph state machines
- Designed a parallel investigation pipeline where Log, Metrics, and Knowledge agents run concurrently, synthesizing findings via a confidence-gated Aggregator before triggering remediation
- Integrated a RAG retrieval layer backed by vector search for dynamic runbook and knowledge base lookups during incident triage
- Exposed a FastAPI async REST API with an event bus queue for decoupled incident ingestion, mirroring production patterns (e.g. Kafka/ServiceNow integration)
- Implemented retry logic with exponential backoff, structured observability logging, and persistent incident history in PostgreSQL
Delivered a real-time Streamlit dashboard for monitoring active incidents, agent decisions, and system metrics