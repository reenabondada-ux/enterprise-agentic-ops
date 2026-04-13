from typing import Any, Dict, List

def _synthetic_metrics(state: Dict[str, Any]) -> Dict[str, float]:
    event_type = state.get("event_type", "").lower()
    
    base = {
        "latency_ms": 120.0,
        "error_rate": 0.01,
        "cpu_pct": 35.0,
        "memory_pct": 40.0,
        "cache_hit_rate": 0.92,
        "db_pool_utilization": 0.35,
        "queue_depth": 5.0,
    }
    
    if "latency" in event_type:
        base.update({
            "latency_ms": 950.0,
            "error_rate": 0.08,
            "cache_hit_rate": 0.48,
            "db_pool_utilization": 0.87,
            "queue_depth": 42.0,
        })
    elif "timeout" in event_type:
        base.update({
            "latency_ms": 1100.0,
            "error_rate": 0.12,
            "queue_depth": 56.0,
        })
    elif "memory" in event_type:
        base.update({
            "memory_pct": 91.0,
            "cpu_pct": 78.0,
            "error_rate": 0.06,
        })
    
    return base


def _score_from_signals(signals: List[str]) -> float:
    if not signals:
        return 0.25
    return min(1.0, 0.35 + (0.125 * len(signals)))


async def metrics_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    event_type = state.get("event_type", "").lower()
    description = state.get("description", "").lower()
    metrics = state.get("metrics") or _synthetic_metrics(state)

    signals: List[str] = []

    if metrics.get("latency_ms", 0) > 500:
        signals.append("latency_high")
    if metrics.get("error_rate", 0) > 0.05:
        signals.append("error_rate_high")
    if metrics.get("cache_hit_rate", 1.0) < 0.7:
        signals.append("cache_hit_low")
    if metrics.get("db_pool_utilization", 0) > 0.8:
        signals.append("db_pool_saturation")
    if metrics.get("memory_pct", 0) > 85:
        signals.append("memory_high")
    if metrics.get("queue_depth", 0) > 25:
        signals.append("queue_backlog")

    if "file download" in description or "file_download" in description or "file_download" in event_type:
        summary = "No significant platform metric anomalies; likely a data availability issue."
        suspected_layer = "upstream_data_pipeline"
        signals = []
    elif "archival" in description and "timeout" in description:
        summary = (
            "Latency, error rate, and queue depth are elevated, indicating service under peak load."
        )
        suspected_layer = "downstream_dependency"
    elif "latency_high" in signals and "cache_hit_low" in signals:
        summary = "Latency is elevated and cache efficiency is poor, suggesting backend pressure."
        suspected_layer = "cache_or_db"
    elif "db_pool_saturation" in signals:
        summary = "DB connection pool is highly utilized, indicating possible saturation."
        suspected_layer = "database"
    elif "memory_high" in signals:
        summary = "Memory utilization is high, suggesting resource exhaustion or leak."
        suspected_layer = "runtime_resource"
    else:
        summary = "No strong anomaly found in synthetic metrics."
        suspected_layer = "unknown"

    confidence = _score_from_signals(signals)

    return {
        "current_agent": "metrics",
        "metrics": metrics,
        "metrics_summary": summary,
        "metrics_signals": signals,
        "metrics_confidence": confidence,
        "metrics_suspected_layer": suspected_layer,
        "logs": [
            {
                "agent": "metrics", 
                "message": f"Metrics analysis complete: {summary}",
                "metrics_summary": summary,
                "metrics_signals": signals,
                "metrics_confidence": confidence,
                "metrics_suspected_layer": suspected_layer,
            }
        ],
    }