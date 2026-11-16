"""Read synthetic smoke-test events from the CloudOps AI demo log group."""

import time
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

_PROFILE = "cloudops-ai"
_REGION = "ap-southeast-2"
_LOG_GROUP = "/cloudops-ai/demo"
_FILTER_PATTERN = '"CloudOps AI synthetic Step 12 smoke test"'
_LOOKBACK_MS = 24 * 60 * 60 * 1000
_EVENT_LIMIT = 5


def query_cloudwatch_smoke_logs() -> dict[str, Any]:
    """Read up to five synthetic CloudWatch smoke-test events from the last day."""
    try:
        session = boto3.Session(profile_name=_PROFILE, region_name=_REGION)
        client = session.client("logs")
        response = client.filter_log_events(
            logGroupName=_LOG_GROUP,
            filterPattern=_FILTER_PATTERN,
            startTime=int(time.time() * 1000) - _LOOKBACK_MS,
            limit=_EVENT_LIMIT,
        )
    except ClientError as error:
        code = error.response.get("Error", {}).get("Code", "Unknown")
        return {"error": f"CloudWatch Logs request failed ({code})."}
    except BotoCoreError:
        return {"error": "CloudWatch Logs could not connect or load AWS credentials."}

    return {
        "region": _REGION,
        "log_group": _LOG_GROUP,
        "events": [
            {
                "timestamp": event["timestamp"],
                "stream": event["logStreamName"],
                "message": event["message"],
            }
            for event in response.get("events", [])
        ],
        "has_more": bool(response.get("nextToken")),
    }