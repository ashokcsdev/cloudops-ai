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

## Security review — November 24, 2026

Reviewed commit 8856dee using Trivy 0.76.2. The refreshed vulnerability
database was updated November 23, 2026 at 19:02 UTC.

### Refreshed scans

- Existing image cloudops-ai:0.1.1: 53 HIGH package findings across
  13 distinct CVEs, zero CRITICAL findings, and no fixed versions listed.
- Fresh image cloudops-ai:security-review, built with --pull:
  the same severity totals, CVE count, and listed-fix count.
- The existing-image report added CVE-2026-107494 and CVE-2026-124709
  affecting OpenSSL packages compared with the historical scan.
- HIGH/CRITICAL configuration scan: exit code 0, with no findings
  reported across 10 detected configuration files. It used the cached
  policy bundle. Classification of the Grafana JSON as Kubernetes
  does not establish dashboard-specific security coverage.
- Filesystem secret scan: zero findings reported. Excluded .venv,
  .git, and incident_agent/.adk. Git history was not scanned.
  Results remain subject to the scanner's default rules and exclusions.
- No tracked filenames matched the credential filename checklist.
- Docker build context uses an allowlist for the Dockerfile and
  application Python files.

### Permissions and runtime review

The running application pod uses UID/GID 10001, non-root execution,
RuntimeDefault seccomp, a read-only root filesystem, no privilege
escalation, and all Linux capabilities dropped. Automatic ServiceAccount
token mounting is disabled, and the pod has no volumes.

Eight authorization checks using ServiceAccount impersonation passed:
pod and log reads and event listing were allowed in cloudops-ai;
Secret reads/listing, pod deletion, container execution, and pod reads
in default were denied. These checks did not authenticate using the
agent's own kubeconfig during this review.

The Kubernetes tools use a required explicit kubeconfig, fixed context,
fixed namespace, validated pod names, and fixed read-only commands
without a shell. The operator must supply restricted credentials;
the code does not independently verify the kubeconfig's identity.

Prometheus uses an allowlisted metric set and fixed namespace.
Loki and CloudWatch use fixed synthetic-log queries. AWS IAM must
restrict the selected CloudWatch profile; selecting its name alone
does not enforce the restricted role.

Agent instructions treat tool output as evidence and limit investigation
to read-only checks. These instructions supplement tool and IAM/RBAC
restrictions.

### Validation and remaining limits

Ruff passed. All 38 offline tests passed with one existing Starlette
TestClient deprecation warning.

The 53 HIGH image findings remain open. No listed fixes does not
establish that the image is safe or that findings are unreachable.
Lower-severity vulnerabilities and full Git-history secret scanning
were outside this review. The fresh review image was not deployed.
