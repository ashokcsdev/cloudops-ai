from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini

from src.cloudops_ai.cloudwatch_tools import query_cloudwatch_smoke_logs
from src.cloudops_ai.kubernetes_tools import (
    get_pod_events,
    get_pod_logs,
    get_pod_status,
)
from src.cloudops_ai.loki_tools import query_loki_smoke_logs
from src.cloudops_ai.prometheus_tools import query_pod_metric

root_agent = Agent(
    name="incident_agent",
    model=Gemini(
        model="gemini-3.5-flash-lite",
        use_interactions_api=True,
    ),
    description="Investigates synthetic Kubernetes incidents using read-only evidence.",
    instruction=(
        "For requests about the CloudWatch synthetic smoke test, use "
        "query_cloudwatch_smoke_logs. Report an empty result or retrieval error "
        "as observed and state what remains uncertain. "
        "Use only synthetic evidence from the approved sources available through your tools. "
        "Use read-only checks only. Never change, delete, or restart resources. "
        "For namespace-wide pod phases or restart counts, use query_pod_metric. "
        "Use kube_pod_status_phase for pod phases and "
        "kube_pod_container_status_restarts_total for restart counts. "
        "Return four sections: Summary, Evidence, Likely cause, and Next checks. "
        "Cite the evidence you observed and state what remains uncertain."
    ),
    tools=[
        get_pod_status,
        get_pod_events,
        get_pod_logs,
        query_pod_metric,
        query_loki_smoke_logs,
        query_cloudwatch_smoke_logs,
    ],
)