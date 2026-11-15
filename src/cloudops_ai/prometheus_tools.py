"""Read-only Prometheus queries for the CloudOps AI namespace."""

import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

_PROMETHEUS_URL = "http://127.0.0.1:9090/api/v1/query"

_ALLOWED_METRICS = {
    "kube_pod_status_phase",
    "kube_pod_container_status_restarts_total",
    "kube_pod_container_status_waiting_reason",
    "kube_pod_container_status_terminated_reason",
}


def query_pod_metric(metric: str) -> dict:
    """Query one approved Kubernetes pod metric in the cloudops-ai namespace."""
    if metric not in _ALLOWED_METRICS:
        return {
            "error": "Metric is not allowlisted.",
            "allowed_metrics": sorted(_ALLOWED_METRICS),
        }

    query = f'{metric}{{namespace="cloudops-ai"}}'
    url = f"{_PROMETHEUS_URL}?{urlencode({'query': query})}"

    try:
        with urlopen(url, timeout=5) as response:
            payload = json.load(response)
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return {"error": f"Prometheus query failed: {exc}"}

    if payload.get("status") != "success":
        return {"error": payload.get("error", "Prometheus returned an error.")}

    results = payload.get("data", {}).get("result", [])
    samples = []

    for item in results[:25]:
        labels = item.get("metric", {})
        value = item.get("value", ["", ""])
        samples.append({
            "pod": labels.get("pod"),
            "container": labels.get("container"),
            "phase": labels.get("phase"),
            "reason": labels.get("reason"),
            "value": value[1] if len(value) > 1 else None,
        })

    return {
        "metric": metric,
        "namespace": "cloudops-ai",
        "samples": samples,
    }