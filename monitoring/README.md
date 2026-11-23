# CloudOps AI monitoring

## Files

- `prometheus-alerts.yaml`: Helm values for the readiness alert.
- `cloudops-ai-dashboard.json`: Grafana dashboard export using the v2 schema.

## Verified results

- Prometheus data-source connection succeeded.
- Dashboard panels display pod readiness, container restart totals,
  current pod phases, and firing readiness alerts.
- The readiness fixture appeared as Running with readiness 0.
- The readiness alert transitioned from pending to firing.
- Alertmanager received the active alert.
- After fixture deletion, Prometheus returned to inactive with health ok
  and no active alerts. The dashboard alert count returned to 0.
- Readiness thresholds: 0 red, 1 green.
- Firing-alert thresholds: 0 green, 1 or more red.
- Exported JSON passed Python JSON validation.
- Import into the same Grafana instance succeeded under the name
  CloudOps AI — Import Verification and UID cloudops-ai-import-check.
  All four panels loaded with data.

## Import

In Grafana, open Dashboards → New → Import and upload
`cloudops-ai-dashboard.json`. Use a different name and UID to retain
existing dashboards.

The export references the local Prometheus data-source UID
`bg460xxq0v18gb`. Import into a different Grafana instance requires
mapping or updating that reference. Cross-instance import was not tested.

## Limitations

Alertmanager receipt was verified. External email or Slack notification
delivery was not configured or verified.

The firing-alert query uses `or vector(0)` when no matching alert series
exists. A zero value alone does not verify monitoring or rule health.

Container restarts are cumulative totals, not restarts within the
dashboard time range.
