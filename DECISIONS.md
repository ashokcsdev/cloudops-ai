# CloudOps AI — Decision Record

Updated: November 11, 2026

## 1. Develop inside Ubuntu WSL2

Use /home/ashok/projects/cloudops-ai as the application repository.
Use VS Code connected to Ubuntu and project-local .venv dependencies.

Reason: maintain one consistent Linux development environment.

## 2. Retain the current Python environment

Current runtime: Python 3.12.3.
Original recommendation: Python 3.11.

Retain the working environment while checking dependency compatibility.
Core packages declare Python 3.12 support; combined dependency
resolution and runtime tests remain pending.

Reason: avoid an unnecessary additional interpreter installation.
Reconsider if verified incompatibilities arise.

## 3. Use local infrastructure first

Use Docker Desktop and Minikube.
Run monitoring and logging locally within measured resource limits.

Reason: control cloud costs and support repeatable experiments.

## 4. Keep investigation read-only

Allow evidence collection through restricted tools.
Deny infrastructure writes and Kubernetes secret access.

Reason: demonstrate safe investigation without automatic remediation.
Permission enforcement still requires implementation and testing.

## 5. Keep credentials outside Git

Ignore local environments and credential files.
Commit only synthetic examples without real credentials.

Reason: protect accounts and make setup reproducible.

## 6. Verify before claiming completion

Record evidence for completed milestones.
Label unimplemented features as planned.