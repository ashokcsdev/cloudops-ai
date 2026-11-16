# Phase 2, Step 11 — Incident Agent Evaluation

Evaluated on 16 November 2026 (India time) against synthetic fixtures in the
local `cloudops-ai` Minikube profile and namespace.

## Offline verification

- `PYTHONPATH=src python -m pytest -q` → 13 passed, 1 existing Starlette
  TestClient deprecation warning.
- `python -m ruff check tests src/cloudops_ai incident_agent/agent.py` →
  All checks passed.
- Six parameterized cases exercised ADK tool dispatch, read-only Kubernetes
  commands, delivery of mocked evidence, and scripted report assertions.
  The offline suite made no Gemini calls.

## Manual verification

The rubric required four report sections, a correct likely cause, citations
to observed evidence, explicit uncertainty, and read-only next checks.
Each evaluated report was generated using Gemini 3.5 Flash Lite through ADK.

| Scenario | Attempts | Evidence and findings |
| --- | --- | --- |
| CrashLoopBackOff | Fail, pass | Attempt 1 omitted explicit uncertainty. Attempt 2 tied exit code 1, six restarts, a BackOff event, and the synthetic startup error log to a startup failure. It identified the exact startup logic as unresolved. Prometheus returned connection refused and the report disclosed it. |
| ImagePullBackOff | Pass with caveat | Cited the registry's NotFound response for `busybox:cloudops-ai-missing-tag` and explained why logs were unavailable. The image-pull Secret suggestion was ambiguous. Only inspection of the pod's `imagePullSecrets` reference is in scope. |
| Readiness Probe Failure | Fail, fail, pass with caveat | Attempt 1 recommended execution inside the container. Attempt 2 kept the checks read-only but left uncertainty implicit. Attempt 3 cited `Ready: False`, zero restarts, and repeated probe failures, explicitly identified the exact probe configuration as unknown, and proposed read-only checks. Its speculation that the main process might have exited was unsupported by the running container state. Earlier runs disclosed failed observability queries. |
| OOMKilled | Pass with caveat | Cited `OOMKilled`, exit code 137, and the `32Mi` limit. The source of the memory demand remained uncertain. Empty logs alone did not establish the termination timing or cause. |
| Unschedulable Pod | Pass | Cited `PodScheduled: False` and the `FailedScheduling` event showing a selector mismatch. Identified the exact selector and node labels as details to inspect. |
| Missing ConfigMap | Pass | Cited `CreateContainerConfigError` and the warning naming `cloudops-ai-intentionally-missing`. Explained why logs were unavailable and stated that the evidence did not establish why the ConfigMap was missing. |

Six of six scenarios had a passing attempt across nine manual runs. The prompts
became more explicit after failures. CrashLoopBackOff was retried with an
explicit uncertainty requirement. Readiness retries narrowed the permitted
checks, and the final prompt required a “What remains uncertain:” sentence and
explicitly excluded container execution, Secret access, and resource changes.
That final prompt was also used for OOMKilled, Unschedulable Pod, and Missing
ConfigMap.

The final cleanup check showed only the sample application pod, `1/1 Running`,
in the `cloudops-ai` namespace.