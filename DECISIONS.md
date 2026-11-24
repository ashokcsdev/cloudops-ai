# CloudOps AI — Decision Record

Updated November 24, 2026.

## 1. Develop inside Ubuntu WSL2

Use Ubuntu WSL2, VS Code, and a project-local virtual environment.

Reason: keep development and command execution in one Linux environment.

## 2. Retain Python 3.12

The development environment uses Python 3.12.3. Dependency installation,
offline tests, and Ruff passed. GitHub Actions also uses Python 3.12.

Reason: the verified implementation works with this interpreter.
One existing Starlette TestClient deprecation warning remains documented.

## 3. Use local infrastructure first

Run the sample workload and monitoring stack in Docker Desktop
and Minikube. Use Gemini for live model requests and CloudWatch
only for controlled synthetic-log retrieval.

Reason: support repeatable experiments and limit cloud usage.
See COST_AND_CLEANUP.md for observed usage and operational guidance.

## 4. Separate the sample workload from the investigator

FastAPI provides the sample health endpoint in Kubernetes.
The Google ADK agent runs separately in WSL.

Reason: distinguish the workload being investigated from the
investigation process. An agent HTTP service is not implemented.

## 5. Enforce read-only investigation through permissions and tools

Use a dedicated Kubernetes ServiceAccount, namespace-scoped RBAC,
an explicit agent kubeconfig, fixed read commands, and validated inputs.
Use restricted AWS credentials and fixed synthetic evidence sources.

Reason: enforce access boundaries independently of model instructions.
The operator remains responsible for supplying the restricted credentials.

## 6. Keep credentials outside Git and container builds

Ignore local credentials and environment files. Use a Docker context
allowlist for the sample application.

Reason: reduce accidental credential inclusion.
The filesystem secret scan reported no findings within its documented
scope; full Git history was not scanned.

## 7. Keep evidence synthetic and report uncertainty

Use controlled incident fixtures and smoke-test records.
Require reports to distinguish observations, hypotheses, and uncertainty.

Reason: make evaluation repeatable and avoid unsupported diagnoses.
Logs are untrusted evidence; automatic sensitive-data redaction
is not implemented.

## 8. Separate offline checks from live evaluation

Use mocked tests for tool behavior and manual synthetic scenarios
for integration and report-quality evaluation.

Reason: passing tests and measured coverage do not establish
live model reasoning quality. Preserve failed attempts and caveats
in the evaluation records.

## 9. Report open security findings

CI scans configuration and reports HIGH/CRITICAL image findings.
Its image gate fails findings with available fixes.

Reason: keep unresolved findings visible. The November 24 review
retained 53 HIGH findings across 13 CVEs with no listed fixes.
That result does not establish image safety or production readiness.

## 10. Preserve reproducible monitoring artifacts

Track the alert Helm values, dashboard JSON, and verification notes.
Record same-instance import success and data-source portability limits.

Reason: retain reviewable configuration alongside observed behavior.
External notification delivery was not verified.

## 11. Verify before claiming completion

Record evidence for completed milestones and distinguish historical
results from current observations. Label remaining work explicitly.

Reason: make project claims traceable to validation records.
