from pydantic import BaseModel, Field

class IncidentRequest(BaseModel):
    event_type: str = Field(..., examples=["latency_spike", "service_timeout", "memory_leak"])
    description: str
    severity: str = "medium"
    max_retries: int = 3