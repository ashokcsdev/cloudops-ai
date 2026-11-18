import json
from types import SimpleNamespace

import pytest

from cloudops_ai import kubernetes_tools as tools


def test_invalid_pod_name_is_rejected_without_running_kubectl(monkeypatch):
    def unexpected_call(*args, **kwargs):
        raise AssertionError("kubectl should not run for an invalid pod name")

    monkeypatch.setattr(tools.subprocess, "run", unexpected_call)

    assert tools.get_pod_status("bad;name") == {"error": "Invalid pod name."}
    assert tools.get_pod_events("bad;name") == {"error": "Invalid pod name."}
    assert tools.get_pod_logs("bad;name") == {"error": "Invalid pod name."}


def test_status_parses_pod_and_uses_fixed_read_only_command(monkeypatch, tmp_path):
    kubeconfig = tmp_path / "agent-kubeconfig"
    kubeconfig.touch()
    monkeypatch.setenv("CLOUDOPS_AI_KUBECONFIG", str(kubeconfig))

    pod_json = {
        "spec": {
            "nodeName": "cloudops-ai",
            "containers": [
                {
                    "name": "api",
                    "resources": {"limits": {"memory": "128Mi"}},
                }
            ],
        },
        "status": {"phase": "Running", "conditions": []},
    }
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        return SimpleNamespace(returncode=0, stdout=json.dumps(pod_json), stderr="")

    monkeypatch.setattr(tools.subprocess, "run", fake_run)

    result = tools.get_pod_status("incident-oom")

    assert result["phase"] == "Running"
    assert result["containers"][0]["limits"]["memory"] == "128Mi"
    assert calls == [[
        "kubectl", "--kubeconfig", str(kubeconfig),
        "--context", "cloudops-ai-agent",
        "-n", "cloudops-ai", "get", "pod", "incident-oom", "-o", "json",
    ]]


def test_events_and_logs_return_kubectl_evidence(monkeypatch, tmp_path):
    kubeconfig = tmp_path / "agent-kubeconfig"
    kubeconfig.touch()
    monkeypatch.setenv("CLOUDOPS_AI_KUBECONFIG", str(kubeconfig))

    responses = [
        json.dumps({
            "items": [{
                "type": "Warning",
                "reason": "BackOff",
                "message": "Container restarted",
                "count": 2,
                "eventTime": "2026-11-15T10:00:00Z",
            }],
        }),
        "synthetic application error\n",
    ]

    def fake_run(command, **kwargs):
        return SimpleNamespace(returncode=0, stdout=responses.pop(0), stderr="")

    monkeypatch.setattr(tools.subprocess, "run", fake_run)

    events = tools.get_pod_events("incident-crashloop")
    logs = tools.get_pod_logs("incident-crashloop")

    assert events["events"][0]["reason"] == "BackOff"
    assert logs["logs"] == "synthetic application error\n"


def test_missing_agent_kubeconfig_blocks_kubectl(monkeypatch):
    monkeypatch.delenv("CLOUDOPS_AI_KUBECONFIG", raising=False)

    def unexpected_call(*args, **kwargs):
        raise AssertionError("kubectl ran without the agent kubeconfig")

    monkeypatch.setattr(tools.subprocess, "run", unexpected_call)

    assert tools.get_pod_status("incident-crashloop") == {
        "error": "kubectl error: Set CLOUDOPS_AI_KUBECONFIG to the agent kubeconfig file."
    }

@pytest.mark.parametrize(
    "tool",
    [tools.get_pod_status, tools.get_pod_events, tools.get_pod_logs],
    ids=["status", "events", "logs"],
)
def test_kubectl_failure_returns_error(monkeypatch, tmp_path, tool):
    kubeconfig = tmp_path / "agent-kubeconfig"
    kubeconfig.touch()
    monkeypatch.setenv("CLOUDOPS_AI_KUBECONFIG", str(kubeconfig))

    def fake_run(command, **kwargs):
        return SimpleNamespace(
            returncode=1,
            stdout="",
            stderr="  synthetic Kubernetes request denied\n",
        )

    monkeypatch.setattr(tools.subprocess, "run", fake_run)

    assert tool("incident-crashloop") == {
        "error": "kubectl error: synthetic Kubernetes request denied"
    }


@pytest.mark.parametrize(
    ("tool", "expected_error"),
    [
        (tools.get_pod_status, "Could not parse kubectl pod output."),
        (tools.get_pod_events, "Could not parse kubectl event output."),
    ],
    ids=["status", "events"],
)
def test_malformed_kubectl_json_returns_error(
    monkeypatch, tmp_path, tool, expected_error
):
    kubeconfig = tmp_path / "agent-kubeconfig"
    kubeconfig.touch()
    monkeypatch.setenv("CLOUDOPS_AI_KUBECONFIG", str(kubeconfig))

    def fake_run(command, **kwargs):
        return SimpleNamespace(returncode=0, stdout="invalid JSON", stderr="")

    monkeypatch.setattr(tools.subprocess, "run", fake_run)

    assert tool("incident-crashloop") == {"error": expected_error}