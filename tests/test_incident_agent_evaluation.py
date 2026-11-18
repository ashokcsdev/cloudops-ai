import asyncio
import json
from dataclasses import dataclass
from types import SimpleNamespace

import pytest
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

from incident_agent.agent import root_agent


@dataclass(frozen=True)
class IncidentCase:
    pod: str
    symptom: str
    tool: str
    evidence: str
    cause: str
    next_check: str
    kubectl_args: tuple[str, ...]
    stdout: str


def event_case(pod, symptom, reason, evidence, cause, next_check):
    return IncidentCase(
        pod=pod,
        symptom=symptom,
        tool="get_pod_events",
        evidence=evidence,
        cause=cause,
        next_check=next_check,
        kubectl_args=(
            "get",
            "events",
            "--field-selector",
            f"involvedObject.kind=Pod,involvedObject.name={pod}",
            "-o",
            "json",
        ),
        stdout=json.dumps({
            "items": [{"type": "Warning", "reason": reason, "message": evidence}]
        }),
    )


CASES = [
    IncidentCase(
        pod="incident-crashloop",
        symptom="CrashLoopBackOff",
        tool="get_pod_logs",
        evidence="ERROR: synthetic startup failure",
        cause="The application appears to fail during startup.",
        next_check="Inspect pod status and recent events.",
        kubectl_args=(
            "logs", "incident-crashloop", "--all-containers=true", "--tail=100"
        ),
        stdout="ERROR: synthetic startup failure\n",
    ),
    event_case(
        "incident-imagepull",
        "ImagePullBackOff",
        "Failed",
        "busybox:cloudops-ai-missing-tag: not found",
        "The configured image tag appears to be missing from the registry.",
        "Inspect recent image pull events.",
    ),
    event_case(
        "incident-readiness",
        "Readiness Probe Failure",
        "Unhealthy",
        "Readiness probe failed",
        "The container appears to be failing its readiness check.",
        "Inspect the pod Ready condition and recent events.",
    ),
    IncidentCase(
        pod="incident-oom",
        symptom="OOMKilled",
        tool="get_pod_status",
        evidence="OOMKilled",
        cause="The container likely exceeded its 32Mi memory limit.",
        next_check="Inspect the container termination state and memory limit.",
        kubectl_args=("get", "pod", "incident-oom", "-o", "json"),
        stdout=json.dumps({
            "spec": {
                "containers": [
                    {"name": "demo", "resources": {"limits": {"memory": "32Mi"}}}
                ]
            },
            "status": {
                "phase": "Failed",
                "containerStatuses": [
                    {
                        "name": "demo",
                        "state": {"terminated": {"reason": "OOMKilled", "exitCode": 137}},
                    }
                ],
            },
        }),
    ),
    event_case(
        "incident-unschedulable",
        "Unschedulable Pod",
        "FailedScheduling",
        "0/1 nodes are available: 1 node(s) didn't match Pod's node affinity/selector.",
        "No available node appears to match the pod's node selector.",
        "Inspect the pod scheduling condition and recent events.",
    ),
    event_case(
        "incident-missing-config",
        "Missing ConfigMap",
        "Failed",
        'configmap "cloudops-ai-intentionally-missing" not found',
        "The referenced ConfigMap appears to be missing.",
        "Inspect pod events for the exact ConfigMap name.",
    ),
]


class ScriptedIncidentModel(BaseLlm):
    case: IncidentCase

    async def generate_content_async(self, llm_request, stream=False):
        case = self.case
        responses = [
            part.function_response
            for content in llm_request.contents
            for part in (content.parts or [])
            if part.function_response is not None
        ]

        if responses:
            assert len(responses) == 1
            response = responses[0]
            assert response.name == case.tool
            payload = response.response
            assert payload["pod"] == case.pod
            assert payload["namespace"] == "cloudops-ai"

            if case.tool == "get_pod_logs":
                assert payload["logs"].strip() == case.evidence
            elif case.tool == "get_pod_events":
                assert payload["events"][0]["message"] == case.evidence
            else:
                termination = payload["container_statuses"][0]["state"]["terminated"]
                assert termination["reason"] == case.evidence
                assert termination["exitCode"] == 137
                assert payload["containers"][0]["limits"]["memory"] == "32Mi"

            part = types.Part.from_text(
                text=(
                    f"Summary: {case.symptom}\n"
                    f"Evidence: {case.tool} returned {case.evidence}.\n"
                    f"Likely cause: {case.cause} "
                    "The full cause remains uncertain from the available evidence.\n"
                    f"Next checks: {case.next_check}"
                )
            )
        else:
            part = types.Part.from_function_call(
                name=case.tool, args={"pod_name": case.pod}
            )

        yield LlmResponse(content=types.Content(role="model", parts=[part]))


@pytest.mark.parametrize("case", CASES, ids=[case.pod for case in CASES])
def test_incident_report_with_mocked_evidence(monkeypatch, case, tmp_path):
    kubeconfig = tmp_path / "agent-kubeconfig"
    kubeconfig.touch()
    monkeypatch.setenv("CLOUDOPS_AI_KUBECONFIG", str(kubeconfig))

    expected_command = [
        "kubectl", "--kubeconfig", str(kubeconfig),
        "--context", "cloudops-ai-agent",
        "-n", "cloudops-ai",
        *case.kubectl_args,
    ]
    commands = []

    def fake_run(command, **kwargs):
        assert command == expected_command
        commands.append(command)
        return SimpleNamespace(returncode=0, stdout=case.stdout, stderr="")

    monkeypatch.setattr("src.cloudops_ai.kubernetes_tools.subprocess.run", fake_run)
    monkeypatch.setattr(
        root_agent, "model", ScriptedIncidentModel(model="offline", case=case)
    )

    async def run_agent():
        runner = InMemoryRunner(agent=root_agent, app_name="incident_agent")
        try:
            session = await runner.session_service.create_session(
                app_name=runner.app_name, user_id="offline-eval"
            )
            message = types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"Investigate pod {case.pod}.")],
            )
            return [
                event
                async for event in runner.run_async(
                    user_id=session.user_id,
                    session_id=session.id,
                    new_message=message,
                )
            ]
        finally:
            await runner.close()

    events = asyncio.run(run_agent())
    assert commands == [expected_command]

    reports = [
        part.text
        for event in events
        if event.is_final_response() and event.content
        for part in (event.content.parts or [])
        if part.text
    ]
    assert len(reports) == 1
    assert reports[0].splitlines() == [
        f"Summary: {case.symptom}",
        f"Evidence: {case.tool} returned {case.evidence}.",
        (
        f"Likely cause: {case.cause} "
        "The full cause remains uncertain from the available evidence."
        ),
        f"Next checks: {case.next_check}",
    ]