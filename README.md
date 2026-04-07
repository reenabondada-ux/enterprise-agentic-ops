# enterprise-agentic-ops

A laptop-friendly multi-agent event-driven AI system that simulates enterprise incident response workflows.

## What it demonstrates
- Multi-agent orchestration
- Tool calling
- Agent communication via shared state
- Failure handling and retry logic
- Observability via Streamlit dashboard

## Run locally

### 1. Create a virtual environment
```bash
cd <project-root-directory>
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
python -m pip install -r requirements.txt
```

### 3. Start the API
```bash
PYTHONPATH=. python -m uvicorn app.main:app --reload --port 8080
```

    Visit `http://localhost:8080/docs` for interactive API documentation.
    Visit `http://localhost:8080/redoc` for ReDoc UI (rendering of the OpenAPI Spec)

### 4. Start the Dashboard
```bash
cd <project-root-directory>
source .venv/bin/activate
PYTHONPATH=. python -m streamlit run dashboard/streamlit_app.py