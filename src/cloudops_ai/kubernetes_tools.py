"""Read-only Kubernetes evidence tools for CloudOps AI."""

import json
import os
import re
import subprocess
from typing import Any

_CONTEXT = "cloudops-ai-agent"
_NAMESPACE = "cloudops-ai"
_NAME_PATTERN = re.compile(r"^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$")


def _run_kubectl(*args: str) -> str:
    """Run a fixed kubectl read command using the agent's kubeconfig."""
    kubeconfig = os.environ.get("CLOUDOPS_AI_KUBECONFIG")
    if not kubeconfig or not os.path.isfile(kubeconfig):
        return "kubectl error: Set CLOUDOPS_AI_KUBECONFIG to the agent kubeconfig file."

    result = subprocess.run(
         ["kubectl", "--kubeconfig", kubeconfig, "--context", _CONTEXT, *args],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if result.returncode != 0:
        return f"kubectl error: {result.stderr.strip()}"
    return result.stdout


def _valid_pod_name(pod_name: str) -> bool:
    return bool(_NAME_PATTERN.fullmatch(pod_name))


def get_pod_status(pod_name: str) -> dict[str, Any]:
    """Read a pod's phase, node, resource limits, and container states."""
    if not _valid_pod_name(pod_name):
        return {"error": "Invalid pod name."}

    output = _run_kubectl(
        "-n", _NAMESPACE, "get", "pod", pod_name, "-o", "json"
    )
    if output.startswith("kubectl error:"):
        return {"error": output}

    try:
        pod = json.loads(output)
    except json.JSONDecodeError:
        return {"error": "Could not parse kubectl pod output."}

    spec = pod.get("spec", {})
    status = pod.get("status", {})
    containers = []

    for container in spec.get("containers", []):
        containers.append(
            {
                "name": container.get("name"),
                "requests": container.get("resources", {}).get("requests", {}),
                "limits": container.get("resources", {}).get("limits", {}),
            }
        )

    return {
        "pod": pod_name,
        "namespace": _NAMESPACE,
        "phase": status.get("phase"),
        "node": spec.get("nodeName"),
        "conditions": status.get("conditions", []),
        "containers": containers,
        "container_statuses": status.get("containerStatuses", []),
    }


def get_pod_events(pod_name: str) -> dict[str, Any]:
    """Read recent Kubernetes events for a pod."""
    if not _valid_pod_name(pod_name):
        return {"error": "Invalid pod name."}

    output = _run_kubectl(
        "-n",
        _NAMESPACE,
        "get",
        "events",
        "--field-selector",
        f"involvedObject.kind=Pod,involvedObject.name={pod_name}",
        "-o",
        "json",
    )
    if output.startswith("kubectl error:"):
        return {"error": output}

    try:
        items = json.loads(output).get("items", [])
    except json.JSONDecodeError:
        return {"error": "Could not parse kubectl event output."}

    events = [
        {
            "type": item.get("type"),
            "reason": item.get("reason"),
            "message": item.get("message"),
            "count": item.get("count"),
            "time": item.get("eventTime") or item.get("lastTimestamp"),
        }
        for item in items[-30:]
    ]
    return {"pod": pod_name, "namespace": _NAMESPACE, "events": events}


def get_pod_logs(pod_name: str) -> dict[str, str]:
    """Read the latest 100 log lines from a pod's containers."""
    if not _valid_pod_name(pod_name):
        return {"error": "Invalid pod name."}

    output = _run_kubectl(
        "-n",
        _NAMESPACE,
        "logs",
        pod_name,
        "--all-containers=true",
        "--tail=100",
    )
    if output.startswith("kubectl error:"):
        return {"error": output}
    return {"pod": pod_name, "namespace": _NAMESPACE, "logs": output}