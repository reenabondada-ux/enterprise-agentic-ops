from pathlib import Path
from typing import Any, Dict, List

def _load_default_log_text_for_file_download_failure() -> str:
    path = Path(__file__).resolve().parents[2] / "data" / "sample_logs_fileDownloadFailure.txt"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""

def _load_default_log_text() -> str:
    path = Path(__file__).resolve().parents[2] / "data" / "sample_logs.txt"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""

def _extract_file_name(log_text: str) -> str:
    marker = "file_name="
    start = log_text.find(marker)
    if start == -1:
        return ""

    remainder = log_text[start + len(marker):].lstrip()
    if not remainder:
        return ""

    # Return text after file_name= up to the first blank space.
    return remainder.split(maxsplit=1)[0]

def _extract_service_name(log_text: str) -> str:
    marker = "service="
    start = log_text.find(marker)
    if start == -1:
        return ""

    remainder = log_text[start + len(marker):].lstrip()
    if not remainder:
        return ""

    # Return text after service= up to the first blank space.
    return remainder.split(maxsplit=1)[0]

def _score_from_signals(signals: List[str]) -> float:
    # Simple heuristic for now. Tune later if needed.
    if not signals or signals == ["no_strong_log_signal"]:
        return 0.25
    return min(1.0, 0.35 + (0.12 * len(signals)))


async def log_agent(state: Dict[str, Any]) -> Dict[str, Any]:

    if state.get("event_type") == "file_download_failure":
        log_text = _load_default_log_text_for_file_download_failure()
    else:
        log_text = _load_default_log_text()
    
    lower_case_log_text = log_text.lower()
        
    signals: List[str] = []
    
    if "timeout" in lower_case_log_text:
        signals.append("timeout")
    if "retry" in lower_case_log_text:
        signals.append("retry_storm")
    if "connection refused" in lower_case_log_text:
        signals.append("connection_refused")
    if "out of memory" in lower_case_log_text or "oom" in lower_case_log_text:
        signals.append("memory_pressure")
    if "error" in lower_case_log_text or "5xx" in lower_case_log_text:
        signals.append("error_burst")
    if "filenotavailable" in lower_case_log_text or "filedownloadfailed" in lower_case_log_text:
        signals.append("file_download_failure")
    
    if not signals:
        signals.append("no_strong_log_signal")
    
    if "timeout" in signals and "retry_storm" in signals:
        summary = "Repeated timeouts with retries suggest downstream slowness or overload."
        suspected_layer = "downstream_dependency"
    elif "connection_refused" in signals:
        summary = "Connection refusal indicates service availability or network reachability issues."
        suspected_layer = "network_or_service"
    elif "memory_pressure" in signals:
        summary = "Memory pressure suggests resource exhaustion or a leak."
        suspected_layer = "runtime_resource"
    elif "file_download_failure" in signals:
        file_name = _extract_file_name(log_text)
        affected_service = _extract_service_name(log_text)
        summary = (
            f"{affected_service or 'The service'} failed to download {file_name or 'the requested file'}; "
        )
        suspected_layer = "upstream_data_pipeline"
    else:
        summary = "No strong error pattern found in logs."
        suspected_layer = "unknown"
    
    confidence = _score_from_signals(signals)
    
    return {
        "current_agent": "log",
        "log_summary": summary,
        "log_signals": signals,
        "log_confidence": confidence,
        "log_suspected_layer": suspected_layer,
        "logs": [
            {
                "agent": "log", 
                "message": f"Log analysis complete: {summary}",
                "log_summary": summary,
                "log_signals": signals,
                "log_confidence": confidence,
                "log_suspected_layer": suspected_layer,
            }
        ],
    }