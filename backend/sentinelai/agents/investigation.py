from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class InvestigationState(TypedDict, total=False):
    incident: dict
    events: list[dict]
    triage: dict
    log_analysis: dict
    metrics_analysis: dict
    root_cause: dict
    recommendation: dict


def triage_agent(state: InvestigationState) -> dict:
    incident = state["incident"]
    events = state.get("events", [])
    return {"triage": {
        "agent": "triage",
        "severity": incident["severity"],
        "service": incident["service_name"],
        "event_count": len(events),
        "summary": f"Investigating {incident['service_name']} incident with {len(events)} linked events.",
    }}


def log_investigation_agent(state: InvestigationState) -> dict:
    events = state.get("events", [])
    messages = [item.get("message", "") for item in events]
    keywords = ("timeout", "connection", "refused", "exception", "failed", "error")
    matches = [message for message in messages if any(word in message.lower() for word in keywords)]
    return {"log_analysis": {
        "agent": "log_investigator",
        "signals": matches[:10],
        "finding": "Relevant error signatures found in event messages." if matches else
                   "No matching error keywords found; inspect raw telemetry.",
    }}


def metrics_analysis_agent(state: InvestigationState) -> dict:
    events = state.get("events", [])
    numeric_values = []
    for event in events:
        attrs = event.get("attributes") or {}
        for key in ("error_rate", "latency_ms", "cpu_percent", "db_connections"):
            value = attrs.get(key)
            if isinstance(value, (int, float)):
                numeric_values.append({"metric": key, "value": value})
    return {"metrics_analysis": {
        "agent": "metrics_analyst",
        "observations": numeric_values[:20],
        "finding": "Extracted numeric metric attributes from linked events." if numeric_values else
                   "No numeric metric attributes were attached to the linked events.",
    }}


def root_cause_agent(state: InvestigationState) -> dict:
    log_signals = state.get("log_analysis", {}).get("signals", [])
    metrics = state.get("metrics_analysis", {}).get("observations", [])
    text = " ".join(log_signals).lower()
    metric_names = {item["metric"] for item in metrics}
    if "connection" in text or "database" in text or "db_connections" in metric_names:
        hypothesis = "Possible database connectivity or connection-pool saturation."
    elif "timeout" in text or "latency_ms" in metric_names:
        hypothesis = "Possible downstream latency or request-timeout issue."
    else:
        hypothesis = "Application error spike detected; available telemetry is insufficient to isolate a component."
    return {"root_cause": {
        "agent": "root_cause_analyst",
        "hypothesis": hypothesis,
        "confidence": "low" if not log_signals and not metrics else "medium",
        "evidence": log_signals[:5] + [f"{m['metric']}={m['value']}" for m in metrics[:5]],
        "caveat": "This is a hypothesis, not a confirmed root cause.",
    }}


def resolution_agent(state: InvestigationState) -> dict:
    hypothesis = state.get("root_cause", {}).get("hypothesis", "")
    return {"recommendation": {
        "agent": "resolution_advisor",
        "actions": [
            "Check service and dependency health dashboards.",
            "Inspect recent deployments and configuration changes.",
            "Validate database/downstream connection capacity and timeout settings.",
            "Apply a remediation only after human review and approval.",
        ],
        "rationale": hypothesis,
        "execution_mode": "recommendation_only",
    }}


def build_investigation_graph():
    graph = StateGraph(InvestigationState)
    graph.add_node("triage", triage_agent)
    graph.add_node("logs", log_investigation_agent)
    graph.add_node("metrics", metrics_analysis_agent)
    graph.add_node("root_cause", root_cause_agent)
    graph.add_node("resolution", resolution_agent)
    graph.add_edge(START, "triage")
    graph.add_edge("triage", "logs")
    graph.add_edge("logs", "metrics")
    graph.add_edge("metrics", "root_cause")
    graph.add_edge("root_cause", "resolution")
    graph.add_edge("resolution", END)
    return graph.compile()


investigation_graph = build_investigation_graph()
