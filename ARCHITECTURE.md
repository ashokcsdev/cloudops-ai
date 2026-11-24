# CloudOps AI — Architecture

Updated November 24, 2026.

## Implemented scope

CloudOps AI is a local-first Kubernetes investigation demonstration.
A FastAPI sample workload runs in Minikube. A separate Google ADK
agent runs in the WSL development environment and gathers evidence
through constrained read-only tools.

The sample FastAPI application exposes GET /health, returning
{"status":"ok"}. It does not host the investigation agent or expose
an investigation API.

## Components and data flow

```mermaid
flowchart TD
    User[Human investigator] --> Agent[Google ADK agent in WSL]
    Agent <--> Gemini[Gemini API]
    Agent --> Kube[Kubernetes evidence tools]
    Kube --> API[Minikube Kubernetes API]
    Agent --> Prom[Prometheus query tool]
    Prom --> PromServer[Local Prometheus]
    Agent --> LokiTool[Loki synthetic-log tool]
    LokiTool --> Loki[Local Loki]
    Agent --> CWTool[CloudWatch synthetic-log tool]
    CWTool --> CW[AWS demo log group]
    App[FastAPI sample pod] --> Health[Health probes]
    KSM[kube-state-metrics] --> PromServer
    Alloy[Alloy log collection] --> Loki
    PromServer --> AM[Alertmanager]
    Grafana[Grafana dashboard] --> PromServer
    Agent --> Report[Structured investigation report]
```

Arrows represent logical interaction or data flow, not every
underlying network connection.

## Runtime placement

Windows hosts Docker Desktop and Ubuntu WSL2. Development and the
ADK agent run in Ubuntu using the project virtual environment.

Minikube profile and kubectl context: cloudops-ai.

- Namespace cloudops-ai: FastAPI sample workload and temporary
  synthetic incident fixtures.
- Namespace monitoring: Prometheus, Alertmanager, kube-state-metrics,
  node exporter, Grafana, Loki, Loki gateway, and Alloy.
- AWS: the known synthetic CloudWatch log group /cloudops-ai/demo
  in ap-southeast-2.
- Gemini: external model API used for live investigations.

A separate Minikube profile named minikube exists and is outside
this project's operational commands.

## Sample workload and scenarios

The application deployment uses local image cloudops-ai:0.1.1,
one replica, imagePullPolicy Never, and a ClusterIP Service.
Readiness and liveness probes call /health.

Six temporary manifests demonstrate:

- Startup failure and CrashLoopBackOff
- Missing image tag
- Failed readiness probe
- OOM termination
- Unschedulable node selector
- Missing ConfigMap

Scenario creation and deletion are human maintenance actions.
The investigation agent does not perform them.

## Investigation agent

incident_agent/agent.py configures Google ADK with
gemini-3.5-flash-lite through the Interactions API.

The agent registers six tools:

| Tool | Evidence scope |
| --- | --- |
| get_pod_status | Selected pod status and container states |
| get_pod_events | Pod-filtered events, returning at most 30 |
| get_pod_logs | Latest 100 log lines per container |
| query_pod_metric | Four allowlisted pod metrics; at most 25 returned samples |
| query_loki_smoke_logs | Fixed synthetic query; seven-day window; at most five returned entries |
| query_cloudwatch_smoke_logs | Fixed demo group/filter; one-day window; request limit five |

Reports use four sections: Summary, Evidence, Likely cause, and
Next checks. Instructions require uncertainty to be stated, failed
calls and empty results to be reported, and tool output to be treated
as evidence rather than instructions.

Only approved synthetic evidence is intended for model submission.
Log-reading permissions do not automatically redact sensitive text.

## Kubernetes permission boundary

Kubernetes tools require CLOUDOPS_AI_KUBECONFIG and explicitly select
the cloudops-ai-agent context and cloudops-ai namespace. There is no
fallback to the default administrator kubeconfig.

The dedicated incident-agent ServiceAccount is bound to a
namespace-scoped Role allowing:

- get on pods and pods/log
- list on events

Authorization checks denied Secret reads/listing, pod deletion,
container execution, and pod reads in default.

The operator must supply the restricted kubeconfig. The code does
not independently establish the identity of its credentials.
Credentials stay outside Git. Short-lived tokens and the API endpoint
may need renewal or refresh after a restart.

## Application hardening

The deployed sample workload uses:

- UID/GID 10001 and non-root execution
- RuntimeDefault seccomp
- Read-only root filesystem
- Disabled privilege escalation
- All Linux capabilities dropped
- Disabled automatic ServiceAccount token mounting
- CPU and memory requests and limits

The running pod's configuration was checked during the security review.
See [security results](SECURITY_SCAN.md) for findings and scope.

## Observability and connectivity

The WSL agent uses localhost port-forwards:

| Backend | Agent endpoint |
| --- | --- |
| Prometheus | http://127.0.0.1:9090 |
| Loki | http://127.0.0.1:3101 |

Human browser access uses Grafana on localhost:3000 and Alertmanager
on localhost:9093. Port-forwards bind to 127.0.0.1 and run in separate
terminals.

Grafana accesses Prometheus through Kubernetes service DNS:
http://prometheus-server.monitoring.svc.cluster.local.

The dashboard includes pod readiness, cumulative container restarts,
current pod phases, and a firing readiness-alert count.

CloudOpsAIRunningPodNotReady checks for pods that are Running but not
Ready in cloudops-ai, with a one-minute pending period. Scrape and
evaluation intervals are one minute.

Alert firing, Alertmanager receipt, and recovery were verified.
External email or Slack notification delivery was not configured or
verified. Dashboard export and same-instance re-import were verified.

The dashboard export references a local Prometheus data-source UID.
See [monitoring documentation](monitoring/README.md) for import limits.

## AWS credentials and scope

The CloudWatch tool selects the cloudops-ai profile and fixed region.
Its intended identity is CloudOpsAILogReader. AWS IAM provides the
permission boundary; the profile name alone does not enforce it.

The tool calls FilterLogEvents for synthetic demo records. Broader
maintenance checks use a separate human source profile. The restricted
role denied DescribeLogGroups during the cost review.

## Validation and CI

GitHub Actions installs dependencies, checks Ruff, runs offline tests
with coverage, builds the sample image, scans configuration, reports
HIGH/CRITICAL image findings, and gates findings with available fixes.

The latest local review reported 38 passing tests and one existing
Starlette deprecation warning. Mocked tests validate application and
tool behavior; they do not establish live Gemini reasoning quality.

Manual evidence is recorded separately:

- [End-to-end validation](END_TO_END_VALIDATION.md)
- [Incident evaluation](INCIDENT_EVALUATION.md)
- [Monitoring validation](monitoring/README.md)
- [Security review](SECURITY_SCAN.md)

## Limits and operations

This is a local synthetic demonstration. It does not establish
production readiness, comprehensive incident diagnosis, or automatic
remediation.

The security review retained 53 HIGH image findings across 13 CVEs,
with zero CRITICAL findings and no fixes listed at scan time.

Local shutdown preserves the cluster but does not remove cloud
resources or stop separate agent processes. See
[cost and cleanup guidance](COST_AND_CLEANUP.md).
