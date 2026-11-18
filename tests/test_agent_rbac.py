from pathlib import Path

import pytest
import yaml

MANIFEST = Path(__file__).resolve().parents[1] / "k8s" / "agent-rbac.yaml"


@pytest.fixture
def resources():
    with MANIFEST.open(encoding="utf-8") as manifest:
        return list(yaml.safe_load_all(manifest))


def test_agent_role_grants_only_required_reads(resources):
    roles = [resource for resource in resources if resource["kind"] == "Role"]
    assert len(roles) == 1
    role = roles[0]
    assert role["metadata"]["namespace"] == "cloudops-ai"

    permissions = {
        (group, resource, verb)
        for rule in role["rules"]
        for group in rule["apiGroups"]
        for resource in rule["resources"]
        for verb in rule["verbs"]
    }

    assert permissions == {
        ("", "pods", "get"),
        ("", "pods/log", "get"),
        ("", "events", "list"),
    }


def test_agent_manifest_has_no_cluster_wide_grants(resources):
    assert {resource["kind"] for resource in resources} == {
        "ServiceAccount", "Role", "RoleBinding"
    }
    assert len(resources) == 3
    assert all(
        resource["metadata"]["namespace"] == "cloudops-ai"
        for resource in resources
    )


def test_role_is_bound_to_dedicated_service_account(resources):
    account = next(
        resource for resource in resources
        if resource["kind"] == "ServiceAccount"
    )
    binding = next(
        resource for resource in resources
        if resource["kind"] == "RoleBinding"
    )

    assert account["metadata"]["name"] == "incident-agent"
    assert account["automountServiceAccountToken"] is False
    assert binding["subjects"] == [{
        "kind": "ServiceAccount",
        "name": "incident-agent",
        "namespace": "cloudops-ai",
    }]
    assert binding["roleRef"] == {
        "apiGroup": "rbac.authorization.k8s.io",
        "kind": "Role",
        "name": "incident-agent-reader",
    }
    role = next(resource for resource in resources if resource["kind"] == "Role")
    assert role["metadata"]["name"] == binding["roleRef"]["name"]