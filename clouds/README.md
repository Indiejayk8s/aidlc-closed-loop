# Cloud add-ons

The core of this framework (spec, context, AI-DLC, gates, CI, security checks) is not tied to
a cloud. An add-on supplies what differs between clouds.

| Add-on | State |
|---|---|
| `aws` | Included: deploy pipeline, bootstrap, firewall, closed loop, runbook |

Choose one per project, before editing `context/`:

```bash
scripts/use-cloud.sh aws
```

## Add another cloud

Create `clouds/<name>/files/`, laid out like the repository. It must provide:

| File | What it does |
|---|---|
| `context/technical-environment.md`, `context/operations.md` | Allowed services, architecture, security, environments and alarms |
| `.github/workflows/deploy.yml` | Keyless sign-in, build once and sign, staging, tests, human approval, production |
| `infra/bootstrap/` | The pipeline's identity (OIDC), audit log and budget alert |
| `infra/closed-loop/`, `ops/` | Turns alarms and threat findings into `closed-loop` issues with basic facts only, and tells the operator when it fails |
| `scripts/cloud-checks.sh` | Tests and template checks that CI runs |
| `docs/cloud-runbook.md` | Setup, rollback and tear-down |

Keep alarm names on the `aidlc-closed-loop-` prefix. `clouds/aws/` is the worked example.
