import io
import json
from urllib.error import URLError

import pytest

from cloudops_ai import loki_tools, prometheus_tools


def fake_response(payload):
    return io.BytesIO(json.dumps(payload).encode())


def test_prometheus_rejects_unapproved_metric_without_request(monkeypatch):
    def unexpected_request(*args, **kwargs):
        raise AssertionError("Prometheus should not be called")

    monkeypatch.setattr(prometheus_tools, "urlopen", unexpected_request)

    result = prometheus_tools.query_pod_metric("up")

    assert result["error"] == "Metric is not allowlisted."


def test_prometheus_returns_pod_samples(monkeypatch):
    payload = {
        "status": "success",
        "data": {
            "result": [{
                "metric": {
                    "pod": "cloudops-ai-demo",
                    "container": "api",
                    "phase": "Running",
                },
                "value": [123, "1"],
            }]
        },
    }
    monkeypatch.setattr(
        prometheus_tools, "urlopen", lambda *args, **kwargs: fake_response(payload)
    )

    result = prometheus_tools.query_pod_metric("kube_pod_status_phase")

    assert result["namespace"] == "cloudops-ai"
    assert result["samples"] == [{
        "pod": "cloudops-ai-demo",
        "container": "api",
        "phase": "Running",
        "reason": None,
        "value": "1",
    }]


def test_loki_returns_log_lines_and_labels(monkeypatch):
    payload = {
        "status": "success",
        "data": {
            "result": [{
                "stream": {"job": "alloy-smoke-test"},
                "values": [["123456789", "CloudOps AI Alloy smoke test"]],
            }]
        },
    }
    monkeypatch.setattr(
        loki_tools, "urlopen", lambda *args, **kwargs: fake_response(payload)
    )

    result = loki_tools.query_loki_smoke_logs()

    assert result["source"] == "Loki"
    assert result["count"] == 1
    assert result["entries"][0]["labels"] == {"job": "alloy-smoke-test"}
    assert result["entries"][0]["line"] == "CloudOps AI Alloy smoke test"

@pytest.fixture(params=["prometheus", "loki"])
def backend(request):
    if request.param == "prometheus":
        return (
            prometheus_tools,
            lambda: prometheus_tools.query_pod_metric("kube_pod_status_phase"),
            "Prometheus",
        )
    return loki_tools, loki_tools.query_loki_smoke_logs, "Loki"


@pytest.mark.parametrize(
    "failure",
    [
        URLError("connection refused"),
        TimeoutError("request timed out"),
        OSError("connection reset"),
    ],
    ids=["connection-refused", "timeout", "connection-reset"],
)
def test_observability_reports_request_failures(monkeypatch, backend, failure):
    module, query, name = backend

    def failed_request(*args, **kwargs):
        raise failure

    monkeypatch.setattr(module, "urlopen", failed_request)

    result = query()

    assert result == {"error": f"{name} query failed: {failure}"}


def test_observability_reports_malformed_json(monkeypatch, backend):
    module, query, name = backend
    monkeypatch.setattr(
        module, "urlopen", lambda *args, **kwargs: io.BytesIO(b"invalid JSON")
    )

    result = query()

    assert result["error"].startswith(f"{name} query failed:")


@pytest.mark.parametrize("message", ["synthetic backend failure", None])
def test_observability_reports_backend_errors(monkeypatch, backend, message):
    module, query, name = backend
    payload = {"status": "error"}
    if message is not None:
        payload["error"] = message

    monkeypatch.setattr(
        module, "urlopen", lambda *args, **kwargs: fake_response(payload)
    )

    assert query() == {
        "error": message if message is not None else f"{name} returned an error."
    }