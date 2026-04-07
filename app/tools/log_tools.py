def analyze_logs(log_text: str) -> dict:
    findings = []
    lowercase_log_text = log_text.lower()
    if "timeout" in lowercase_log_text:
        findings.append("Timeout-related errors detected")
    if "connection refused" in lowercase_log_text:
        findings.append("Connection refusal detected")
    if "oom" in lowercase_log_text or "out of memory" in lowercase_log_text:
        findings.append("Memory pressure detected")
    if not findings:
        findings.append("No obvious error signature detected")
    return {"findings": findings}