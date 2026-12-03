# Application Security Groups

## Engineering Ticket

INFRA-104: Application Security Groups

## Business Requirement

Establish a restricted network security boundary between
the public application entry point and private workloads.

Application instances must not accept direct public
traffic or administrative SSH connections.

## Security Policy

| Security Group | Direction | Protocol | Port | Peer |
|---|---|---|---|---|
| ALB | Ingress | TCP | 443 | 0.0.0.0/0 |
| ALB | Egress | TCP | 8080 | Application SG |
| Application | Ingress | TCP | 8080 | ALB SG |

No application-initiated outbound rules are configured.

The default VPC security group has no ingress or egress
rules.

Security groups are stateful. Response traffic for
permitted connections does not require separate rules.

## Implementation

The reusable security module provisions:

- Two application-specific security groups.
- One public HTTPS ingress rule.
- One restricted ALB egress rule.
- One restricted application ingress rule.

Standalone security group rule resources are used to
avoid circular dependencies between security groups.

Security group references are preferred over broad
VPC CIDR allowances to restrict permitted peers.

IAM permissions governing security group attachment
and modification remain important to this boundary.

## Compatibility Investigation

Floci 1.5.34 returned inconsistent security group
reference and default egress rule information.

Floci 2.4.0 improved reference handling but retained
individual rule inconsistencies during Terraform testing.

The official AWS Emulator demonstrated consistent
group-level and individual rule API responses.

Terraform account discovery was enabled to establish
consistent provider resource identities and references.

The resulting dual-emulator architecture retains Floci
for persistent remote state and uses the official AWS
Emulator for infrastructure provisioning.

See docs/adr/0001-dual-emulator-architecture.md.

## Acceptance Evidence

Validated: 2026-12-03

- Terraform formatting and validation passed.
- Recursive TFLint reported no findings.
- Checkov: 49 passed, 0 failed, 7 skipped.
- Initial combined deployment: 21 managed resources.
- Both security groups belong to the intended VPC.
- ALB ingress contains only the intended HTTPS rule.
- ALB egress references the application security group.
- Application ingress references the ALB security group.
- Application egress contains no rules.
- Default security group contains no rules.
- Group-level and individual rule APIs agree.
- No unexpected unrestricted egress rules observed.
- Terraform convergence returned exit code zero.
- Concurrent remote state locking verified.
- Final baseline restored to 21 managed resources.

## Security Exceptions

CKV2_AWS_5 is temporarily suppressed for the two
application security groups because their associated
compute and load balancing resources are not yet
implemented in the active development baseline.

Remove the ALB exception after load balancer attachment.

Remove the application exception after EC2 integration.

These exceptions apply only to isolated local emulation.

## Residual Risks and Limitations

Standalone rule resources do not necessarily detect
every unauthorized rule introduced outside Terraform.

Independent API acceptance tests must verify both the
presence of intended rules and absence of extra rules.

Actual packet filtering and TLS enforcement have not
been demonstrated.

Application outbound access for management, monitoring
and other dependencies will require explicit design.

No production AWS security guarantee is implied.

## Follow-up Work

- INFRA-105: Automated infrastructure acceptance tests.
- INFRA-106: Ephemeral CI integration environment.
- Attach security groups during compute and ALB delivery.
- Review management and monitoring egress requirements.
