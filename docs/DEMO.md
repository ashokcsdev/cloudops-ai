# CloudOps AI demo

Captured November 25, 2026. Video recording is deferred.

## Screenshot sequence

1. [Baseline dashboard](screenshots/01-dashboard-baseline.png) — application ready,
   Running, restart total 8, firing readiness alerts 0.
2. [Readiness incident](screenshots/02-dashboard-incident.png) — synthetic incident Running
   but not Ready, readiness 0, firing readiness alerts 1.
3. [Agent investigation](screenshots/03-agent-investigation.png) — live ADK report using
   restricted Kubernetes evidence tools.
4. [Recovery dashboard](screenshots/04-dashboard-recovery.png) — fixture removed,
   application ready, firing readiness alerts returned to 0.

The application restart total changed from 8 to 9 between captures.
Its cause was not established or attributed to the readiness fixture.

## Suggested video narration

“This is CloudOps AI, a local Kubernetes investigation demonstration.

The baseline dashboard shows the application Running and ready.
Restart counts are historical totals.

A synthetic readiness fixture remains Running but fails its readiness
check. Grafana shows readiness zero and one firing alert.

The separate ADK agent reads pod status, events, and logs using a
restricted ServiceAccount. It reports the observed readiness failure,
zero fixture restarts, and empty logs, with uncertainty and read-only
next checks.

The report has limitations: 126 is an event occurrence count, and empty
logs alone do not prevent diagnosis. The probe configuration still
requires inspection; HTTP or TCP causes were unverified hypotheses.

After human deletion of the fixture, Prometheus reports an inactive,
healthy rule with no active alerts, and Grafana returns to zero.

The agent performs investigation only. It does not remediate resources.”

## Recording notes

- Aim for a two-to-three-minute walkthrough.
- Identify existing screenshots as recorded evidence if presenting them.
- Show only synthetic data; keep keys, tokens, and login output hidden.
- Pause or trim waiting periods and disclose time jumps.
- Review the saved video for readable text and clear audio.
- Permanent cleanup and external notification delivery are not demonstrated.
