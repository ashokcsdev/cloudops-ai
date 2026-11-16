# CloudOps AI — Project Status

Updated November 16, 2026

## Current phase

Phase 2 — Implementation. **11 of 12 steps are complete.** Step 12, AWS
CloudWatch integration, is pending. Phase 3 begins with Kubernetes RBAC
after Step 12 is verified.

## Phase 1 — Environment preparation

The local toolchain was prepared for Phase 2. Recorded setup includes
Windows 11 with WSL2 and Ubuntu 24.04.4 LTS, VS Code connected to WSL,
Python 3.12.3 in `.venv`, Git and GitHub, Docker Desktop with WSL
integration, kubectl, Minikube, and Helm.

The project also used Google ADK with Gemini, Prometheus, Grafana, Loki,
Alloy, AWS CLI and Boto3, pytest, and Ruff. Trivy installation was
verified. Project scanning is scheduled for Phase 3.

Individual Phase 1 checklist items without a recorded verification
result require confirmation if needed.

## Phase 2 — Implementation

1. Application folder structure — complete.
2. FastAPI sample application — complete. The `/health` endpoint returns
   `{"status":"ok"}`.
3. Docker image — complete. Built and verified `cloudops-ai:0.1.0`.
4. Minikube deployment — complete. Verified the sample app in the
   `cloudops-ai` profile and namespace.
5. Six synthetic Kubernetes incident scenarios — complete.
6. Google ADK incident agent — baseline complete.
7. Read-only Kubernetes investigation tools — complete. The agent can
   inspect pod status, events, and logs.
8. Prometheus integration — complete. The baseline tool uses allowlisted
   metrics, and local queries were verified.
9. Loki integration — complete. The baseline tool retrieved synthetic
   smoke-test logs collected by Alloy.
10. AI incident reports — baseline complete. The agent produces Summary,
    Evidence, Likely cause, and Next checks.
11. Incident agent evaluation — complete. The offline suite reported
    13 passing tests and one existing Starlette deprecation warning.
    Ruff passed. All six manual scenarios had a passing attempt across
    nine runs. The
    [incident evaluation results](INCIDENT_EVALUATION.md)
    record failed attempts, prompt changes, and caveats. Cleanup was
    verified, with only the sample application pod remaining in the
    project namespace.
12. AWS CloudWatch integration — pending. A restricted AWS role
    previously retrieved a synthetic event from `/cloudops-ai/demo` in
    `ap-southeast-2`. The application tool, mocked tests, agent
    registration, and live agent verification are pending.

## Next step — AWS CloudWatch integration

Reverify the existing AWS profile, role, region, log group, and cost
constraints. Implement the read-only CloudWatch Logs tool, add mocked
tests, and register it with the agent. Verify that it retrieves synthetic
events from the intended log group before closing Phase 2.

## Phase 3 — Security and automation

1. Kubernetes RBAC.
2. Enforce read-only permissions.
3. Add tests that deny Kubernetes Secret access.
4. Pytest coverage.
5. Ruff linting.
6. Trivy security scanning.
7. GitHub Actions CI pipeline.

## Phase 4 — Final validation and portfolio delivery

1. End-to-end testing.
2. Incident evaluation.
3. Grafana dashboards and alert verification.
4. Security review.
5. Cost and cleanup documentation.
6. Architecture documentation.
7. GitHub repository review.
8. Screenshots and demo video.
9. Resume and LinkedIn updates.
10. Interview preparation.