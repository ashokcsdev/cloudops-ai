from unittest.mock import Mock

import pytest
from botocore.exceptions import ClientError, ProfileNotFound

from cloudops_ai import cloudwatch_tools as tools


@pytest.fixture
def mock_aws(monkeypatch):
    session = Mock(spec=["client"])
    client = Mock(spec=["filter_log_events"])
    session.client.return_value = client
    session_factory = Mock(return_value=session)

    monkeypatch.setattr(tools.boto3, "Session", session_factory)
    monkeypatch.setattr(tools.time, "time", lambda: 1_794_838_920)

    return session_factory, session, client


def test_reads_one_page_of_synthetic_events(mock_aws):
    session_factory, session, client = mock_aws
    marker = "CloudOps AI synthetic Step 12 smoke test 1794838916798"
    client.filter_log_events.return_value = {
        "events": [{
            "timestamp": 1_794_838_916_798,
            "logStreamName": "smoke-test-demo",
            "message": marker,
        }],
        "nextToken": "another-page",
    }

    assert tools.query_cloudwatch_smoke_logs() == {
        "region": "ap-southeast-2",
        "log_group": "/cloudops-ai/demo",
        "events": [{
            "timestamp": 1_794_838_916_798,
            "stream": "smoke-test-demo",
            "message": marker,
        }],
        "has_more": True,
    }

    session_factory.assert_called_once_with(
        profile_name="cloudops-ai", region_name="ap-southeast-2"
    )
    session.client.assert_called_once_with("logs")
    client.filter_log_events.assert_called_once_with(
        logGroupName="/cloudops-ai/demo",
        filterPattern='"CloudOps AI synthetic Step 12 smoke test"',
        startTime=1_794_838_920_000 - 86_400_000,
        limit=5,
    )


def test_returns_empty_result_when_no_events_match(mock_aws):
    _, _, client = mock_aws
    client.filter_log_events.return_value = {"events": []}

    assert tools.query_cloudwatch_smoke_logs() == {
        "region": "ap-southeast-2",
        "log_group": "/cloudops-ai/demo",
        "events": [],
        "has_more": False,
    }


def test_returns_error_code_without_aws_error_details(mock_aws):
    _, _, client = mock_aws
    client.filter_log_events.side_effect = ClientError(
        {"Error": {"Code": "AccessDeniedException", "Message": "AWS details"}},
        "FilterLogEvents",
    )

    assert tools.query_cloudwatch_smoke_logs() == {
        "error": "CloudWatch Logs request failed (AccessDeniedException)."
    }


def test_reports_missing_profile_without_calling_cloudwatch(mock_aws):
    session_factory, _, client = mock_aws
    session_factory.side_effect = ProfileNotFound(profile="cloudops-ai")

    assert tools.query_cloudwatch_smoke_logs() == {
        "error": "CloudWatch Logs could not connect or load AWS credentials."
    }
    client.filter_log_events.assert_not_called()