# CloudOps AI interview practice

## Tell me about your project

I built CloudOps AI to investigate a question I ran into with Kubernetes:
how can a pod be running and still fail readiness? I deployed a FastAPI
workload in Minikube and built a Python agent that reads Kubernetes events,
pod status and logs. It can also query Prometheus, Loki and a restricted
CloudWatch test log group. In one exercise, Grafana showed a readiness
alert. The container was running with zero restarts, and Kubernetes had
recorded repeated probe failures. I used those observations to explain the
alert and identify the probe configuration as the next thing to inspect.
I removed the test pod myself and verified recovery in Prometheus and Grafana.

## Walk through one incident

1. **Baseline.** The application pod was ready and Grafana showed zero firing readiness alerts.
2. **Detection.** I created the separate synthetic readiness pod. Both pods were running, and only the fixture was unready. One alert fired.
3. **Investigation.** The agent retrieved status, events and logs. The fixture had zero restarts. One aggregated warning recorded 126 failed probe checks. The log query returned no lines. I could explain the readiness symptom at that point. To establish the probe mechanism, I would inspect the manifest.
4. **Recovery.** I deleted the fixture, checked the application remained ready, and confirmed the Prometheus rule was inactive with an empty alerts list. Grafana returned to zero.

## Technical follow-up questions

**Where does the agent run?** The sample workload runs in Minikube. The ADK agent runs separately in Ubuntu WSL and calls Gemini. FastAPI serves the sample health endpoint. The operator launches investigations through the agent.

**How do you enforce read-only access?** Kubernetes tools use a dedicated kubeconfig and a namespace-scoped ServiceAccount. I checked that it could read pod evidence and that Kubernetes denied Secret reads, pod deletion and container execution. CloudWatch access uses a separate restricted IAM role.

**How did you evaluate it?** I tested six synthetic incident types. Each had a passing manual Gemini attempt across nine runs. The offline suite passed 38 tests and exercised the tools, error paths and RBAC manifests. I assessed the quality of the model explanations separately using the manual evaluations.

**What does CI check?** GitHub Actions runs Ruff and offline tests, builds the container and runs Trivy scans. The November 24 review still showed 53 HIGH package findings across 13 CVEs, zero CRITICAL findings and no listed fixes. I documented the open findings.

**What would you improve for production?** I would start with sensitive-data handling before sending real evidence to a model. This demo uses synthetic data. I would also test alert delivery to an external receiver and evaluate investigation quality across more workloads.

## Rehearsal

Give the introduction in one minute. Then explain the incident in two minutes
using the [four screenshots](DEMO.md). Finish by answering one follow-up
without the script. Mention one observation, one action you personally took
and one limitation you could defend in a technical interview.
