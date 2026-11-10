# CloudOps AI — Architecture

## Status

This document describes the planned architecture.
Application components are not implemented yet.

## Development environment

Windows 11 hosts Docker Desktop and Ubuntu through WSL2.
Development uses VS Code connected to Ubuntu.

Project location: /home/ashok/projects/cloudops-ai
Current Python environment: Python 3.12.3 in .venv.
Combined dependency compatibility checks remain pending.

## Local infrastructure

- Minikube runs Kubernetes and the sample application.
- Prometheus collects metrics.
- Alertmanager handles monitoring alerts.
- Grafana displays dashboards.
- Alloy collects logs and forwards them to Loki.

## Investigation flow

1. A user requests an incident investigation.
2. The Python agent uses allow-listed, read-only tools.
3. Tools collect Kubernetes evidence, Prometheus metrics,
   Loki logs and optional CloudWatch test logs.
4. Google ADK and Gemini analyse the collected evidence.
5. The agent returns a structured incident report.

Reports include affected resources, evidence, likely cause,
uncertainty and recommended next steps.

## Security boundaries

- No automatic remediation or infrastructure modifications.
- Kubernetes RBAC denies writes and secret access.
- AWS permissions restrict access to approved test logs.
- Credentials stay outside version control.
- Evidence sent to Gemini must use synthetic data.

## Resource and cost constraints

Run services within verified laptop resource limits.
Avoid EKS and paid managed agent runtimes.
Verify Gemini and CloudWatch costs before API activity.