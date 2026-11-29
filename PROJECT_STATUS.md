# CloudOps AI — Project Status

Updated November 29, 2026

## Current phase

Phase 4 — Final validation and portfolio delivery

Current phase: portfolio delivery and interview preparation. The narrated video is deferred.


## Phase 1 — Environment preparation

The local toolchain was prepared for Phase 2. Recorded setup includes
Windows 11 with WSL2 and Ubuntu 24.04.4 LTS, VS Code connected to WSL,
Python 3.12.3 in `.venv`, Git and GitHub, Docker Desktop with WSL
integration, kubectl, Minikube, and Helm.

The project also used Google ADK with Gemini, Prometheus, Grafana, Loki,
Alloy, AWS CLI and Boto3, pytest, and Ruff. Trivy installation was
verified. Scanning results are recorded under Phase 3 and the Phase 4 security review.

Individual Phase 1 checklist items without a recorded verification
result require confirmation if needed.

##  Phase 2 — Implementation

1. Application folder structure — complete.
2. FastAPI sample application — complete. The `/health` endpoint returns
   `{"status":"ok"}`.
3. Docker image — complete. Initially verified cloudops-ai:0.1.0;
   the hardened deployment uses cloudops-ai:0.1.1.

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
12. AWS CloudWatch integration — complete. The read-only ADK tool uses
    the `cloudops-ai` profile and `CloudOpsAILogReader` role to retrieve
    synthetic smoke-test events from `/cloudops-ai/demo` in
    `ap-southeast-2`. CLI and live agent retrieval returned the same
    synthetic marker. Four mocked tests cover the fixed request,
    event parsing, empty results, and AWS errors.

## CloudWatch authentication

For profiles backed by `aws login`, install `boto3[crt]==1.44.0` in
the project `.venv`. The initial live agent run failed with a generic
credential or connection error. A direct Boto3 STS check isolated
`MissingDependencyException`. Installing the CRT extra resolved it,
and Boto3 then confirmed the restricted role before the live retry passed.

## Phase 3 — Security and automation

1. Kubernetes RBAC — complete. Applied `k8s/agent-rbac.yaml` and verified
   the dedicated ServiceAccount's allowed and denied operations through
   impersonation.

2. Enforce read-only permissions — complete. Kubernetes tools require
   `CLOUDOPS_AI_KUBECONFIG` and use the `cloudops-ai-agent` context.
   The dedicated ServiceAccount successfully read pod status, events,
   and logs. Authorization checks denied Secret reads, pod deletion,
   container execution, and pod reads in the default namespace.
   The dedicated kubeconfig is stored outside Git with owner-only
   permissions and a token requested for one hour.

3. Tests that deny Kubernetes Secret access — complete. Automated RBAC
   tests enforce the exact read-only permission allowlist and dedicated
   ServiceAccount binding. Live authorization checks authenticated as
   `incident-agent` and denied both reading and listing Secrets.
   The full suite reported 21 passing tests with one existing Starlette
   deprecation warning. Ruff passed.

4. Pytest coverage — complete. The suite reported 38 passing tests and
   100% measured coverage across 136 statements and 30 branches in
   `src/cloudops_ai` and `incident_agent`. Added mocked failure cases
   for Kubernetes commands, malformed JSON, observability connection
   failures, and backend errors. Ruff passed. One existing Starlette
   TestClient deprecation warning remains.

5. Ruff linting — complete. `python -m ruff check .` passed across the
   project. Made the `agent` package re-export explicit to resolve F401.
   All 38 tests passed after the change.

6. Trivy security scanning — complete with open image findings.
   Patched zlib, hardened the application and six incident manifests,
   and verified runtime behavior. The November 19 scan of the patched
   image reported 47 HIGH package findings across 11 CVEs, with no
   fixed versions listed. Zero CRITICAL image findings and zero
   HIGH/CRITICAL configuration findings were reported.
   See [scan results](SECURITY_SCAN.md).

7. GitHub Actions CI pipeline — complete. Hosted run 44583373088
   succeeded for commit 1f017ba. The workflow installs dependencies,
   checks Ruff, runs offline tests with coverage, builds the image,
   scans configuration, reports HIGH/CRITICAL image vulnerabilities,
   and fails on findings with available fixes.
   Open image findings remain documented in SECURITY_SCAN.md.

## Phase 4 — Final validation and portfolio delivery

1. End-to-end testing completed.
   See [END_TO_END_VALIDATION.md](END_TO_END_VALIDATION.md)
   for the complete integration test results.

2. Incident evaluation completed.
   See [INCIDENT_EVALUATION.md](INCIDENT_EVALUATION.md)
   for the six manual Gemini evaluation results.

3. Grafana dashboards and alert verification - complete.
   Verified four dashboard panels, readiness alert firing and recovery,
   Alertmanager receipt, and dashboard JSON export and re-import.
   See [monitoring results](monitoring/README.md).
   External notification delivery was not configured or verified.

4. Security review — complete with open findings.
   Refreshed image scans reported 53 HIGH findings across 13 CVEs,
   zero CRITICAL findings, and no listed fixes. Configuration,
   secret scanning, runtime hardening, RBAC, and offline checks
   were reviewed. See [security review](SECURITY_SCAN.md) for scope
   and limitations.

5. Cost and cleanup documentation — complete.
   Recorded observed AWS costs, CloudWatch retention, Gemini Free-tier
   usage, daily shutdown and restart, and optional cleanup guidance.
   Permanent cleanup was not performed.
   See [cost and cleanup guide](COST_AND_CLEANUP.md).

6. Architecture documentation — complete.
   Documented implemented components, data flow, runtime placement,
   tool restrictions, credential boundaries, observability, and limits.
   See [architecture](ARCHITECTURE.md).

7. GitHub repository review — complete within documented scope.
   Updated the README and decision record to match the implementation.
   Local Markdown link targets, dependency consistency, and whitespace
   checks passed. Confirmed private visibility and main as the default
   branch. Full Git-history secret scanning remains outside the review.
   Public release and GitHub description refinement remain pending.

   Commit `b8c5f82` passed [CI run 45441136473](https://github.com/ashokcsdev/cloudops-ai/actions/runs/45441136473).

8. The [demo guide](docs/DEMO.md) links four screenshots covering the
   baseline, incident, agent investigation and recovery. Video recording is deferred.
9. The [public portfolio](https://ashokcsdev.github.io/) includes the public
   résumé. A separate recruiter résumé is ready for direct sharing.
   The CloudOps AI entry was verified in the [LinkedIn Projects section](https://www.linkedin.com/in/ashokcsdev/details/projects/).
10. The [interview guide](docs/INTERVIEW.md) covers the architecture,
    readiness investigation, access controls, validation and trade-offs.
