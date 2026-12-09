# Application Load Balancing

## Overview

The application infrastructure provides a managed
HTTPS entry point for compute instances deployed
across two Availability Zones.

The load balancing layer separates client-facing
traffic handling from private application compute.
Auto Scaling manages instance lifecycle and target
group membership.

All infrastructure validation is performed locally
using the established dual-emulator architecture.

## Architecture

- Internet-facing Application Load Balancer.
- Public subnets in two Availability Zones.
- HTTPS listener on TCP port 443.
- ACM certificate for TLS termination.
- Instance target group using HTTP port 8080.
- Application instances in private subnets.
- Auto Scaling capacity: minimum 2, desired 2,
  maximum 4.
- Automatic target registration and deregistration.

Terraform manages the load balancer, target group,
listener, launch template and Auto Scaling group.

The Auto Scaling group manages individual instances.

## Terraform implementation

The load_balancing module manages:

- Application Load Balancer.
- Application target group.
- HTTPS listener.
- Load balancer and target group outputs.

The root configuration supplies the VPC, public
subnets, security group and certificate ARN.

The compute module accepts target group ARNs and
associates them with the Auto Scaling group.

Module dependencies ensure the listener is
established before the compute association.

The infrastructure contains 26 managed resource
instances following deployment.

## Security controls

The load balancer accepts HTTPS traffic on port 443.

Backend traffic is restricted to TCP port 8080
using security group references.

Application instances do not have public IP
addresses or direct public ingress.

Additional load balancer controls include:

- Deletion protection.
- Invalid HTTP header dropping.
- HTTP/2 support.
- Defensive desync mitigation.
- Cross-zone load balancing.

The listener uses the following TLS policy:

ELBSecurityPolicy-TLS13-1-2-2021-06

Backend HTTP is an accepted local-emulator
exception. Backend encryption requirements must
be reassessed before production deployment.

## Certificate management

The local environment uses an imported self-signed
RSA-2048 certificate for application.test.

The certificate ARN is supplied through the
TF_VAR_certificate_arn environment variable.

Private keys and local certificate artifacts are
excluded from version control.

CI provisions a temporary certificate after
emulator bootstrap and before infrastructure
deployment.

The CI provisioning script validates the emulator
account, imports the certificate, verifies its
status and exports its ARN through GITHUB_ENV.

Temporary certificate files are removed through
an exit trap during normal script termination.

The certificate is not publicly trusted.
Production certificate lifecycle management and
automated renewal remain outside this scope.

## Target health configuration

| Setting | Value |
| --- | --- |
| Protocol | HTTP |
| Port | Traffic port (8080) |
| Path | /health |
| Interval | 30 seconds |
| Timeout | 5 seconds |
| Healthy threshold | 2 |
| Unhealthy threshold | 2 |
| Success matcher | HTTP 200 |
| Deregistration delay | 30 seconds |
| Stickiness | Disabled |

The Auto Scaling group retains EC2 health checks.

EC2 health and load balancer target health are
separate signals. An instance can be running
without being ready to serve application traffic.

## Automated validation

Independent Python integration tests verify:

- Load balancer network configuration.
- Security group attachment.
- Load balancer attributes.
- Target group configuration.
- Health check settings.
- HTTPS listener configuration.
- Certificate association and metadata.
- TLS security policy.
- Listener forwarding.
- Auto Scaling target group association.
- Exact registered target membership.
- Reported target health.

Two additional unit test cases validate emulator
client configuration for ELBv2 and ACM.

The complete regression suite contains 63 tests:
25 unit tests and 38 integration tests.

These checks validate emulator API state rather
than real AWS data-plane behaviour.

## Controlled scaling experiment

A controlled capacity change from two to three
instances verified automatic target registration.

The additional instance entered the InService
state and registered with the target group.

However, its target health remained initial
beyond the acceptance polling window.

The two original targets remained healthy.

### Investigation

The launch template, instance configuration,
security groups and target group configuration
were inspected.

No configuration mismatch explaining the
different target health states was identified.

Source inspection of AWS Emulator 1.0.827
identified a bounded background health-check
scheduler and a separate ASG registration path.

Scheduler lifecycle behaviour was identified
as a plausible explanation for the failure.

### Controlled recovery

The existing health-check interval of 30 seconds
was resubmitted through ModifyTargetGroup.

All three targets reported healthy by the first
subsequent polling attempt.

The target group configuration was identical
before and after the intervention.

No emulator restart, manual target registration
or security group modification was required.

The result supports a health-evaluation lifecycle
issue but does not conclusively establish
scheduler exhaustion as the root cause.

The original unassisted health convergence
failure remains recorded as a failed acceptance
criterion.

### Capacity reconciliation

Terraform generated a reviewed plan restoring
desired capacity from three to two.

The plan contained one in-place ASG update,
with no Terraform resource creation or deletion.

Following apply:

- Both original instances remained healthy.
- The additional target was deregistered.
- The additional EC2 instance was terminated.
- ASG and target group membership matched.
- Both Availability Zones retained one instance.

The final regression suite passed all 63 tests.

A refreshed Terraform plan returned exit code 0
with no configuration changes required.

## Security scanning exceptions

Checkov 3.4.6 did not recognise the verified
ALB security group attachment in HCL and plan
scans.

The resource-specific CKV2_AWS_5 exception is
conditional on independent attachment validation.

The test_alb_security_group_attachment test
provides a compensating control in the
mandatory integration pipeline.

The exception must be reassessed following
scanner upgrades or architecture changes.

Additional local-emulator exceptions cover
ALB access logging, WAF and backend HTTP.

Access logging is deferred to operational
readiness. WAF and backend encryption must be
reviewed before production deployment.

These exceptions do not constitute production
security approval.

## Known limitations

- Unassisted scale-out health convergence failed.
- The exact emulator scheduler failure mechanism
  remains unconfirmed.
- The launch template does not bootstrap a real
  application service.
- Reported target health does not establish
  successful application HTTP responses.
- Real TLS negotiation has not been demonstrated.
- Graceful connection draining has not been proven.
- Metric-driven scaling has not been validated.
- Availability Zone failure has not been simulated.
- Production AWS behaviour remains unverified.

## Local acceptance evidence

| Control | Result |
| --- | --- |
| ALB and HTTPS listener deployment | PASS |
| Certificate association | PASS |
| Security group attachment | PASS |
| Automatic scale-out registration | PASS |
| Unassisted health convergence | FAIL |
| Controlled health recovery | PASS |
| Terraform capacity reconciliation | PASS |
| Automatic target deregistration | PASS |
| Scale-out instance termination | PASS |
| Regression suite | 63/63 PASS |
| Terraform convergence | Exit code 0 |
| Managed resource instances | 26 |

A private state snapshot was captured after final
validation and its SHA256 checksum verified.

State snapshots, diagnostic evidence, certificate
private keys and interview preparation materials
are excluded from the repository.

Local acceptance is complete with a documented
health-convergence exception.

Remote CI validation remains a separate delivery
gate.
