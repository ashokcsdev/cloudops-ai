# End-to-end validation

Verified November 20, 2026.

## Application and Kubernetes

- The Minikube node was Ready.
- The application health endpoint returned `{"status":"ok"}` through
  a port-forward to the Kubernetes Service.
- The application pod used image `cloudops-ai:0.1.1` and was Running
  with its api container ready.
- The dedicated kubeconfig authenticated as
  `system:serviceaccount:cloudops-ai:incident-agent`.
- The real Python tools retrieved pod status, events, and logs using
  the restricted credentials.
- Application logs showed HTTP 200 responses for health requests.
- Two historical restarts were observed. Their cause was unresolved.

## Prometheus

The real metrics tool returned Running phase value 1 and restart count 2,
consistent with the Kubernetes status evidence.

## Loki and Alloy

Retained smoke-test logs were retrieved successfully.

Fresh ingestion was then verified by matching this exact marker in the
synthetic pod logs and newly timestamped Loki entries:

`CloudOps AI Alloy smoke test E2E 20261120T150527Z`

The temporary smoke-test pod was deleted after verification.

## CloudWatch

Renewed the AWS source login and verified that the restricted profile
assumed CloudOpsAILogReader.

The real Python tool retrieved this newly seeded synthetic marker from
`/cloudops-ai/demo` in `ap-southeast-2`:

`CloudOps AI synthetic Step 12 smoke test 1795185341594`

The source profile wrote the fixture. The agent tool used the restricted
reader profile for retrieval.

## Combined ADK investigation

The final combined run successfully retrieved Kubernetes status, events,
logs, both Prometheus metrics, Loki smoke logs, and the exact CloudWatch
marker. Its ADK log path was:

`/tmp/agents_log/agent.20261120_145413.log`

The report identified current readiness and historical restarts.
It omitted an explicit uncertainty statement and inferred that a prior
service disruption had cleared without sufficient evidence.
These report-quality caveats remain recorded for Phase 4 incident evaluation.

Fresh Alloy ingestion was verified separately after this combined run.

## Recoverable failures

- A Minikube restart changed the API endpoint, leaving the dedicated
  kubeconfig pointed at an old port. Its cluster connection was refreshed.
- The temporary ServiceAccount token expired and was renewed.
- Stopped Prometheus and Loki port-forwards caused connection failures.
  Both were restored and kept in a dedicated terminal.
- The AWS login expired and was renewed.
- Old CloudWatch events were absent from the retrieval window.
  A fresh synthetic event was written and retrieved.

## Result

Phase 4, Step 1 integration checks passed with the combined report's
quality caveats documented. The application remained ready, the temporary
smoke-test pod was removed, and the working tree was clean before this record.