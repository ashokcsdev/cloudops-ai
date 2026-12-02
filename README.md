# CloudOps AI

A local-first Kubernetes incident investigation demonstration using
Google ADK, Gemini, Prometheus, Loki, and controlled AWS CloudWatch logs.

A FastAPI sample workload runs in Minikube. A separate ADK agent runs
in Ubuntu WSL and uses constrained read-only tools to collect evidence
and produce structured investigation reports.

## Demo evidence

The recorded walkthrough shows a synthetic readiness incident investigated locally.
The agent collects evidence; a human removes the test fixture to demonstrate recovery.

| Baseline | Readiness incident |
| --- | --- |
| ![Baseline: application ready and zero firing readiness alerts](docs/screenshots/01-dashboard-baseline.png) | ![Incident: running pod is not ready and one readiness alert is firing](docs/screenshots/02-dashboard-incident.png) |

| Agent investigation | Recovery |
| --- | --- |
| ![Read-only ADK investigation of the readiness failure](docs/screenshots/03-agent-investigation.png) | ![Recovery: application ready and zero firing readiness alerts](docs/screenshots/04-dashboard-recovery.png) |

See the [demo guide and evidence caveats](docs/DEMO.md). Screenshots are recorded
evidence from November 25, 2026; the narrated video is deferred.

## Implemented features

- Kubernetes pod status, events, and container log inspection.
- Four allowlisted Prometheus pod metrics.
- Synthetic smoke-log retrieval from Loki and CloudWatch.
- Reports containing Summary, Evidence, Likely cause, and Next checks.
- Six synthetic incident scenarios: crash loop, missing image,
  failed readiness, OOM, unschedulable pod, and missing ConfigMap.
- Grafana dashboard for readiness, restart totals, phases, and alerts.
- Readiness alert firing, Alertmanager receipt, and recovery verification.
- Restricted Kubernetes RBAC and hardened application containers.
- Offline tests, Ruff, and GitHub Actions security checks.

## Architecture

The FastAPI application exposes GET /health and returns
{"status":"ok"}. It does not expose an investigation API.

The agent runs separately and calls Gemini with approved synthetic
evidence. Kubernetes RBAC and AWS IAM enforce backend permissions.

See [architecture and data flow](ARCHITECTURE.md).

## Local development and offline checks

Verified environment: Python 3.12 in Ubuntu WSL2, with Docker Desktop,
Minikube, kubectl, and Helm for live infrastructure work.

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m ruff check .
PYTHONPATH=src python -m pytest -q
```

The offline tests use mocks for external services and do not require
Gemini or AWS credentials.

The latest recorded local review reported 38 passing tests and one
existing Starlette TestClient deprecation warning. Earlier coverage
measurement reported 100% across the measured application and agent
modules; coverage does not establish model reasoning quality.

To run only the sample application locally:

```bash
PYTHONPATH=src python -m uvicorn cloudops_ai.main:app \
  --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
curl --fail http://127.0.0.1:8000/health
```

## Live investigation prerequisites

Live investigations require separate infrastructure and credentials:

- A running Minikube profile named cloudops-ai with the sample workload.
- The monitoring stack in namespace monitoring.
- A dedicated restricted Kubernetes kubeconfig outside Git.
- A Gemini API key configured privately for the ADK process.
- Active AWS authentication for the cloudops-ai reader profile when
  CloudWatch evidence is requested.
- Existing synthetic smoke records for Loki and CloudWatch retrieval.

Apply k8s/agent-rbac.yaml using human maintenance credentials when
setting up the dedicated ServiceAccount. The manifest does not create
the external agent kubeconfig or its short-lived token.

Set CLOUDOPS_AI_KUBECONFIG to that restricted kubeconfig. Its context
must be cloudops-ai-agent. Never substitute administrator credentials.

The repository contains application/scenario manifests, alert Helm
values, and a dashboard export. It does not contain a complete
automated installation of the monitoring stack or cloud IAM resources.

For the agent's observability tools, run each port-forward in its own
terminal and leave it running:

```bash
kubectl --context=cloudops-ai -n monitoring port-forward \
  --address 127.0.0.1 service/prometheus-server 9090:80
```

```bash
kubectl --context=cloudops-ai -n monitoring port-forward \
  --address 127.0.0.1 service/loki 3101:3100
```

After credentials and required evidence sources are ready, launch
from the repository root with the virtual environment active:

```bash
adk run incident_agent
```

This starts an interactive investigation session. Live requests call
external APIs; check the selected project, billing tier, and usage first.
Keep prompts and retrieved evidence synthetic.

Expired tokens, changed Minikube API endpoints, stopped port-forwards,
and expired AWS sessions can cause connection failures.

## Safety and limitations

- The registered tools perform evidence reads, not remediation.
- Kubernetes permissions deny Secret access and infrastructure writes.
- The operator must supply restricted credentials; profile and context
  names alone do not prove credential identity.
- Logs and events are untrusted evidence and may contain sensitive text.
  No automatic sensitive-data redaction is implemented.
- Smoke-log retrieval does not establish application health.
- Historical restarts alone do not establish a current outage.
- External email or Slack notification delivery was not verified.
- Dashboard re-import was verified in the same Grafana instance;
  another instance requires updating the data-source reference.
- The November 24 security review retained 53 HIGH image findings
  across 13 CVEs, zero CRITICAL findings, and no listed fixes.
- This synthetic demonstration does not establish production readiness.

## Validation and operations

- [Project status](PROJECT_STATUS.md)
- [End-to-end validation](END_TO_END_VALIDATION.md)
- [Incident evaluation and report-quality caveats](INCIDENT_EVALUATION.md)
- [Dashboard and alert verification](monitoring/README.md)
- [Security findings and review scope](SECURITY_SCAN.md)
- [Cost observations, shutdown, and cleanup](COST_AND_CLEANUP.md)
- [Design decisions](DECISIONS.md)

Never commit API keys, tokens, credential files, or raw login output.
