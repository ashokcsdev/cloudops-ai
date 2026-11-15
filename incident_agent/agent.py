from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini

from src.cloudops_ai.kubernetes_tools import (
    get_pod_events,
    get_pod_logs,
    get_pod_status,
)

root_agent = Agent(
    name="incident_agent",
    model=Gemini(
        model="gemini-3.5-flash-lite",
        use_interactions_api=True,
    ),
    description="Investigates synthetic Kubernetes incidents using read-only evidence.",
    instruction=(
        "Investigate only the synthetic Kubernetes evidence available through your tools. "
        "Use read-only checks only. Never change, delete, or restart resources. "
        "Return four sections: Summary, Evidence, Likely cause, and Next checks. "
        "Cite the evidence you observed and state what remains uncertain."
    ),
    tools=[get_pod_status, get_pod_events, get_pod_logs],
)