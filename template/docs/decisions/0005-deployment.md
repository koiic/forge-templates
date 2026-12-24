# 5. Deployment

**Kubernetes with Helm.** The chart works on any cluster: only `infra/` and `deploy/production.yaml` know
about AWS. **Revisit if** this is your only service and you have no cluster yet: a container service such
as Cloud Run or ECS costs less and needs less care.

**Tested on a real cluster.** `make test-cluster` starts Kubernetes in a container, installs the app,
upgrades it while sending requests and fails if one request fails. CI runs it on every change.

**OpenTofu for AWS.** It is open source and reads Terraform code. EKS Auto Mode lets AWS manage the
machines. `make check-infra` checks the code with AWS replaced by a stand-in, which finds mistakes in
the code but not missing permissions, limits or prices. **It has not been applied to a real account.**

**No stored cloud keys.** GitHub gets a token that lasts for one job. Only the `production` environment
of this repository can use it, and it can only push images and deploy to one namespace.

**Migrations run before the new version.** They run as a separate job. If it fails, nothing else changes.

**Metrics on a private port.** Alerts cover what users notice: errors, slowness and downtime. They have
tests, because a broken alert looks just like a healthy system.

**Limits to know about**

- Secrets are created by hand. **Revisit if** you have several services: External Secrets can copy them
  from AWS Secrets Manager.
- Prometheus, dashboards and alert messages are not installed. The chart is ready for the Prometheus
  Operator.
- The cluster's API can be reached from the internet, with an AWS identity, because GitHub's runners
  need it.
- Changes to `infra/` are applied by hand, so that someone reads the plan.
