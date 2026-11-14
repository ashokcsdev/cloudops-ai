from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini

root_agent = Agent(
    name="incident_agent",
    model=Gemini(
        model="gemini-3.5-flash-lite",
        use_interactions_api=True,
    ),
    description="Analyzes synthetic Kubernetes incident evidence.",
    instruction=(
        "Use only the synthetic evidence supplied by the user. "
        "Return four sections: Summary, Evidence, Likely cause, and Next checks. "
        "State what remains uncertain. Suggest read-only checks."
    ),
)