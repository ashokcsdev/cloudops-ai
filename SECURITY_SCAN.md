# Trivy security scan

Verified November 19, 2026, using Trivy 0.76.2.

## Image vulnerabilities

Scanned local Docker images for HIGH and CRITICAL vulnerabilities.

- Initial image `cloudops-ai:0.1.0` had 48 HIGH package findings and
  zero CRITICAL findings.
- Refreshing the base image alone retained those findings.
- Added an explicit Debian `zlib1g` upgrade in the Dockerfile.
- Patched image `cloudops-ai:0.1.1` had 47 HIGH package findings across
  11 distinct CVEs and zero CRITICAL findings.
- The scanned Python packages had zero HIGH/CRITICAL findings.
- Trivy listed no fixed versions for the remaining findings.
  Ten CVEs were marked affected and one was marked fix_deferred.

The resolved finding was CVE-2026-85091 in zlib1g. The scan listed
`1:1.3.dfsg+really1.3.1-1+deb13u1` as the fixed version, and the finding
disappeared after the package upgrade.

## Open image findings

| CVE | Package family | Scan status |
| --- | --- | --- |
| CVE-2025-69720 | ncurses | affected |
| CVE-2026-119373 | SQLite | affected |
| CVE-2026-119374 | SQLite | affected |
| CVE-2026-119379 | SQLite | affected |
| CVE-2026-16742 | systemd libraries | affected |
| CVE-2026-54369 | ACL library | affected |
| CVE-2026-76642 | util-linux | affected |
| CVE-2026-78408 | util-linux | affected |
| CVE-2026-78409 | util-linux | affected |
| CVE-2026-78410 | util-linux | affected |
| CVE-2026-9538 | Perl | fix_deferred |

These findings remain open. Application reachability and exploitability
have not been established. Recheck the vulnerability database and
available package updates during subsequent rebuilds.

## Configuration scanning

The initial HIGH/CRITICAL configuration scan found 21 HIGH findings
across the application and six incident manifests.

Added explicit non-root execution, RuntimeDefault seccomp, a read-only
root filesystem, disabled privilege escalation, and dropped all Linux
capabilities. Disabled automatic ServiceAccount token mounting for the
application.

After hardening, all eight Kubernetes manifest files had zero
HIGH/CRITICAL configuration findings. The Dockerfile also had zero
HIGH/CRITICAL configuration findings in its scan.

## Runtime verification

- Patched image `/health` returned `{"status":"ok"}` and HTTP 200.
- Application image `0.1.1` successfully rolled out in Minikube.
- The application pod was ready with zero restarts.
- All six hardened fixtures retained their intended signals:
  startup failure and BackOff, missing image tag, failed readiness probe,
  OOMKilled with exit code 137 and a 32Mi limit, selector mismatch,
  and missing ConfigMap.
- All fixture pods were removed after verification.
- Final suite reported 38 passing tests and one existing Starlette
  deprecation warning. Project-wide Ruff passed.

## Reproduce

Run from the repository root:

```bash
docker build --pull -t cloudops-ai:0.1.1 .
trivy image --image-src docker --scanners vuln \
  --severity HIGH,CRITICAL cloudops-ai:0.1.1
trivy config --severity HIGH,CRITICAL \
  --skip-dirs .venv --skip-dirs .git --skip-dirs incident_agent/.adk .

  ```

The recorded scans cover HIGH/CRITICAL image vulnerabilities and
configuration findings. Lower severities and secret scanning were
outside these scan commands.