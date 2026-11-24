# Cost and cleanup guide

Verified November 24, 2026.

## Observed cloud usage

### AWS

- Billing screen showed $0.00 due and [credit balance omitted]
  on the Free plan.
- Cost Explorer for November 1–24 showed an estimated $0.38,
  attributed to APS2-EBS:VolumeUsage.gp3.
- Ownership of that EBS usage was not established; it is not
  attributed to CloudOps AI.
- CloudWatch displayed $0.00 in that report.
- The known /cloudops-ai/demo log group in ap-southeast-2 had
  one-day retention and reported storedBytes of 0.
- These observations are not a complete resource inventory or
  a guarantee of future costs. No AWS resources were deleted.

The restricted cloudops-ai profile denied DescribeLogGroups.
The human maintenance check used cloudops-ai-source without
expanding the agent role's permissions.

### Gemini

The selected Gemini Project showed Free tier. Its Spend page
reported that billing was not set up for the project.

The selected 28-day usage view showed:
- Request count omitted.
- Input token count omitted.
- Output token count omitted.

These are project-level usage observations. A monetary spend total
was not displayed. Billing and prepay settings were unchanged.

## Cost controls

- Run Kubernetes and monitoring locally in Minikube.
- Check the selected cloud project, billing tier, and usage before
  live API experiments.
- Use small synthetic investigations and stop repeated calls when
  sufficient evidence has been collected.
- Use offline tests for routine validation.
- Keep CloudWatch ingestion limited to synthetic demo records.
- Recheck AWS costs, credit balance, and log retention periodically.
- Recheck GitHub Actions usage and spending controls.
- Review current provider pricing before enabling paid services.

## Daily shutdown

1. Save editor files.
2. Stop agent, development server, and port-forward processes
   with Ctrl+C in their own terminals.
3. Stop only the project cluster:

   ```bash
   minikube stop -p cloudops-ai
   ```

4. Wait for completion, then close Docker Desktop or shut down
   the laptop.

Stopping Minikube preserves the local cluster. It does not remove
AWS resources or stop agent processes running outside the cluster.

## Resume work

1. Start Docker Desktop and wait until it is ready.
2. Open Ubuntu WSL and the repository:

   ```bash
   cd ~/projects/cloudops-ai
   source .venv/bin/activate
   minikube start -p cloudops-ai
   kubectl --context=cloudops-ai -n cloudops-ai get pods
   kubectl --context=cloudops-ai -n monitoring get pods
   ```

3. Restart required localhost port-forwards in separate terminals.
4. Renew expired AWS sessions only when AWS access is needed.
5. Before live agent Kubernetes calls, verify the dedicated agent
   kubeconfig's endpoint and token. Keep restricted credentials
   outside Git; do not substitute administrator credentials.

A separate stopped profile named minikube was observed.
Use explicit profile and context names to avoid changing it.

## Scenario cleanup

After a scenario experiment, remove only that fixture using its
specific manifest and the cloudops-ai context. Check remaining pods
and allow monitoring to reflect the removal.

For example, after the readiness experiment:

```bash
kubectl --context=cloudops-ai delete -f k8s/scenarios/readiness.yaml
kubectl --context=cloudops-ai -n cloudops-ai get pods
```

These commands are for an existing test fixture. Do not run them
as part of ordinary startup.

## Optional permanent cleanup

Permanent cleanup was not performed.

Before removing anything:
- Confirm ownership and exact resource names, region, and profile.
- Preserve dashboard exports, manifests, documentation, and any
  synthetic evidence needed for the portfolio.
- Deleting the cloudops-ai Minikube profile removes its local
  workloads and cluster data; stopping it is sufficient for daily use.
- Remove the AWS demo log group only when its records are no longer
  needed, using human maintenance permissions.
- Review project-specific IAM roles and credentials before retirement;
  retain shared resources.
- Retire the Gemini API key when the integration is no longer needed.
- Do not delete EBS volumes solely because they appear in a cost report.
- Recheck provider billing after cleanup; cost reports may lag.

Never commit credential files, tokens, API keys, or raw login output.
