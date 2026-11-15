import io
import json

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
