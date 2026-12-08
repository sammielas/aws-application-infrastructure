# Application Compute Infrastructure

## Purpose

INFRA-107 introduces a repeatable compute layer for the
application infrastructure platform using EC2 launch
templates and Auto Scaling Groups.

The implementation replaces individually managed instance
configuration with a standardised launch configuration
and managed instance capacity across two availability zones.

## Architecture

The compute module consumes networking and security
outputs from the existing infrastructure modules.

    Networking module
        |
        | Private subnet IDs
        |
        v
    Auto Scaling Group <--- EC2 Launch Template
        |                         ^
        |                         |
        |                  Application SG
        |                         |
        |                  Security module
        |
        +-- Private subnet: us-east-1a
        |       EC2 instance
        |
        +-- Private subnet: us-east-1b
                EC2 instance

The application load balancer is not part of this delivery.

## Module structure

| File | Responsibility |
| --- | --- |
| main.tf | EC2 launch template |
| autoscaling.tf | Auto Scaling Group |
| variables.tf | Compute input configuration |
| autoscaling_variables.tf | Capacity and subnet validation |
| outputs.tf | Compute resource identifiers |
| versions.tf | Terraform and provider requirements |

The root compute.tf file integrates the module with the
existing networking and security modules.

## Compute configuration

| Setting | Value |
| --- | --- |
| Instance type | t3.micro |
| AMI | ami-00000000000000025 |
| Minimum capacity | 2 |
| Desired capacity | 2 |
| Maximum capacity | 4 |
| Availability zones | us-east-1a and us-east-1b |
| Public IP assignment | Disabled |
| Health check type | EC2 |
| Root device | /dev/xvda |
| Root volume | 10 GiB gp3 |
| Root volume encryption | Enabled |
| Root volume deletion on termination | Enabled |
| Instance metadata | IMDSv2 required |

The AMI identifier is specific to the qualified emulator
environment and is not a production AMI recommendation.

The module validates integer capacity values satisfying:

    2 <= minimum <= desired <= maximum

It also requires at least two distinct subnet IDs.
Availability zone distribution is independently verified
through integration tests.

## Security design

Application instances are deployed in private subnets
without public IP addresses.

The launch template attaches the application security
group rather than the default security group.

Existing security group rules remain unchanged:

- Public HTTPS ingress is permitted on the ALB security group.
- ALB egress is restricted to the application security group.
- Application ingress is restricted to the ALB security group
  on TCP port 8080.
- No inbound SSH rule is configured.

IMDSv2 is required through the launch template.
Root EBS volumes are configured with encryption enabled.

These controls are verified through emulator API responses.
Actual packet filtering and cryptographic enforcement
are outside the scope of this validation.

## Resource ownership

Terraform manages the launch template and Auto Scaling Group.

The Auto Scaling Group manages the lifecycle of its
individual EC2 instances.

Individual instances and their root volumes are not
separately declared as Terraform resources.

The ASG references a numeric launch template version
derived from the latest version managed by Terraform.

Changing the launch template does not automatically
replace existing instances. Instance refresh is not
implemented in this delivery.

## Capacity drift experiment

A controlled out-of-band capacity change was performed
against the application Auto Scaling Group.

1. Confirmed baseline desired capacity of two instances.
2. Created and verified a Terraform state backup.
3. Changed desired capacity to three through the emulator API.
4. Verified that a third instance entered service.
5. Generated a refreshed Terraform reconciliation plan.
6. Confirmed the plan contained one in-place ASG update.
7. Applied the reviewed saved plan.
8. Verified desired capacity returned to two.
9. Confirmed the additional instance was terminated.
10. Confirmed a subsequent Terraform plan reported no changes.

This demonstrates detection and reconciliation of
externally modified desired capacity.

A Terraform plan reporting zero resource destructions
does not mean that downstream managed instances cannot
be terminated as a consequence of an ASG update.

Metric-driven scaling policies are not implemented.
Terraform remains the owner of desired capacity.

## Automated acceptance tests

INFRA-107 adds twelve integration tests and one unit test
to the existing infrastructure validation suite.

The integration tests independently verify:

- Launch template AMI and instance type.
- Launch template security group and metadata configuration.
- Launch template root volume configuration.
- ASG minimum, desired and maximum capacity.
- ASG private subnet membership.
- Numeric launch template version association.
- Instance lifecycle and reported health.
- Availability zone distribution.
- Actual EC2 instance configuration.
- Actual instance network security.
- Actual instance metadata configuration.
- Actual attached root volume configuration.

The additional unit test verifies that the Auto Scaling
API client uses the expected local endpoint, CA bundle,
proxy configuration, timeout and retry settings.

Run unit tests:

    python -m pytest -m unit -v

Run integration tests with the emulators available:

    python -m pytest -m integration -v

Run the complete regression suite:

    python -m pytest -q -x --tb=short

## Static security scanner exception

Checkov 3.4.6 reports CKV2_AWS_5 against the application
security group despite the verified launch template
and instance security group associations.

The installed policy includes aws_launch_template
among its supported resource types.

Both HCL and Terraform plan scans reported the finding.
The exact scanner resolution failure remains unconfirmed.

The application security group retains a resource-specific
exception with revised justification.

Compensating controls:

- test_launch_template_security
- test_instance_network_security

These tests independently verify the attachment through
the emulator APIs and are included in the mandatory
infrastructure integration pipeline.

The exception must be reassessed when the scanner is
upgraded or the compute architecture changes.

The ALB security group retains its separate temporary
exception until the load balancer is attached.

Neither exception is a production security approval.

## Validation evidence

Local acceptance results recorded on 2026-12-08:

| Validation | Result |
| --- | --- |
| Unit tests | 23 passed |
| Integration tests | 26 passed |
| Complete regression suite | 49 passed in 6.77 seconds |
| Pre-commit quality gates | 13 passed |
| Terraform managed resources | 23 |
| Terraform convergence | No changes, exit code 0 |

Hosted CI validation remains a separate delivery gate.

## Environment

- Terraform 1.16.0
- AWS provider 6.73.0
- Python 3.10.12
- Checkov 3.4.6
- Floci for persistent S3 state and locking
- AWS Emulator for EC2 and Auto Scaling APIs

All infrastructure operations are restricted to the
approved local emulator environment.

Intermittent STS read timeouts were observed during
local integration test initialization.

The emulator recovered without a restart. Five consecutive
STS probes subsequently succeeded, followed by a complete
successful regression run.

The root cause remains unconfirmed.

## Known limitations

- The emulator does not establish production AWS behaviour.
- Actual availability zone failure tolerance is untested.
- Application-level health checks are not implemented.
- Metric-driven scaling policies are not implemented.
- Instance refresh and rolling replacement are not implemented.
- Integration tests assume stabilised ASG capacity.
- The selected AMI requires verification in fresh CI environments.
- Resource tags are configured but not independently tested.
- The metadata hop limit is verified at instance level but
  is not explicitly configured in the launch template.
- Root volume deletion following scale-in was not independently
  verified.

## Next delivery

INFRA-108 introduces the Application Load Balancer,
target group, HTTPS listener and ASG target registration.
