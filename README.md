# CloudOps AI

A local-first, AI-assisted Kubernetes incident investigation
and infrastructure monitoring platform.

## Project status

Environment setup is in progress.
Application and agent features are not implemented yet.

## Planned capabilities

- Collect Kubernetes pod, event, deployment and log evidence.
- Investigate incidents using Google ADK and Gemini.
- Query Prometheus metrics and Loki logs.
- Retrieve controlled AWS CloudWatch test logs.
- Produce structured reports with evidence, likely causes,
  uncertainty and recommended next steps.

## Safety principles

- Read-only investigation.
- No automatic infrastructure changes.
- No Kubernetes secret access.
- Synthetic incident data.
- Local-first operation with controlled cloud usage.

## Verified development setup

- Ubuntu 24.04.4 LTS on WSL2
- VS Code connected to Ubuntu
- Python 3.12.3 with a project virtual environment
- Git configured
- Docker Desktop with Ubuntu WSL integration

Dependency compatibility and remaining tooling checks are pending.