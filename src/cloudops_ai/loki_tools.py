"""Read-only Loki query for the synthetic Alloy smoke-test logs."""

import json
import time
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

_LOKI_URL = "http://127.0.0.1:3101/loki/api/v1/query_range"
_QUERY = '{job="loki.source.kubernetes.smoke_test"} |= "CloudOps AI Alloy smoke test"'


def query_loki_smoke_logs() -> dict:
    """Return up to five recent synthetic Alloy smoke-test log lines."""
    end = time.time_ns()
    start = end - 7 * 24 * 60 * 60 * 1_000_000_000
    params = urlencode({
        "query": _QUERY,
        "start": str(start),
        "end": str(end),
        "limit": "5",
    })

    try:
        with urlopen(f"{_LOKI_URL}?{params}", timeout=5) as response:
            payload = json.load(response)
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return {"error": f"Loki query failed: {exc}"}

    if payload.get("status") != "success":
        return {"error": payload.get("error", "Loki returned an error.")}

    entries = []
    for stream in payload.get("data", {}).get("result", []):
        labels = stream.get("stream", {})
        for timestamp, line in stream.get("values", []):
            entries.append({
                "timestamp": timestamp,
                "labels": labels,
                "line": line,
            })

    return {
        "source": "Loki",
        "query": _QUERY,
        "count": len(entries),
        "entries": entries[:5],
    }