# ADR-0001: Adopt a Dual-Emulator Architecture

## Status

Accepted. Implemented and combined integration
validation completed on 2026-12-03.

## Date

2026-12-02

## Related Work

- INFRA-102: Remote state management
- INFRA-103: Network infrastructure
- INFRA-104: Application security groups

## Context

The infrastructure development environment requires
repeatable Terraform provisioning, persistent remote
state, state locking and reliable AWS API behaviour.

The existing Floci environment demonstrated S3 state
persistence and native Terraform state locking.

However, security group qualification identified
inconsistencies between group-level and individual
security group rule API responses.

Floci 1.5.34 also returned inconsistent Availability
Zone identifiers for subnets.

Floci 2.4.0 improved security group reference handling
but retained inconsistencies in individual egress
rule records.

The official AWS Emulator was evaluated as an
alternative infrastructure provisioning environment.

## Qualification Evidence

AWS Emulator version 1.0.827 demonstrated:

- Consistent security group reference handling.
- Correct default security group rule removal.
- Consistent Availability Zone metadata.
- Terraform security group convergence with account
  discovery enabled.
- VPC, subnet and route table provisioning.
- EC2 launch template provisioning.
- Auto Scaling Group capacity reconciliation.
- ALB, target group and ACM integration.
- HTTPS listener configuration.
- Automatic target registration during scale-out.
- Automatic target deregistration during scale-in.
- Final compute convergence with ten managed resources
  and Terraform plan exit code zero.

The qualification also identified limitations:

- Resource persistence across restarts failed.
- Automatic recovery of missing infrastructure failed.
- S3 bootstrap compatibility with AWS provider 6.73.0
  failed.
- S3 compatibility with provider 6.22.0 required
  additional configuration adjustments.
- Application health-check fidelity remains uncertain.

## Decision

Adopt a dual-emulator architecture for local
infrastructure development.

Floci will provide:

- S3 remote state storage.
- State versioning.
- Native Terraform state locking.
- Persistent storage.

The official AWS Emulator will provide:

- VPC and networking APIs.
- Security group APIs.
- EC2 and Auto Scaling APIs.
- Elastic Load Balancing and ACM APIs.

Retain Terraform 1.16.0 and AWS provider 6.73.0.

Use separate authentication configuration for the
Terraform backend and AWS provider.

All emulator endpoints must remain local.
Real AWS infrastructure is outside the approved scope.

## Alternatives Considered

### Floci Only

Rejected because security group API inconsistencies
prevented reliable acceptance of the security boundary.

### AWS Emulator Only

Rejected because resource persistence and S3 provider
compatibility did not meet the development requirements.

### Dual Emulator

Accepted because it combines the independently verified
strengths of both environments.

Combined operation has been qualified against the
networking and security group acceptance criteria.

## Consequences

### Benefits

- Retains the existing persistent S3 backend.
- Avoids downgrading the primary AWS provider.
- Improves security group API consistency.
- Supports broader infrastructure lifecycle testing.

### Trade-offs

- Two emulator processes must be maintained.
- Authentication and endpoint configuration become
  more complex.
- Persistent Terraform state may reference resources
  lost during an AWS Emulator restart.
- Recovery requires explicit inventory verification
  and controlled reconciliation.

## Migration Strategy

1. Preserve the existing Floci infrastructure and state.
2. Back up and verify the existing Terraform state.
3. Create an isolated state key for the new environment.
4. Configure separate backend and provider endpoints.
5. Rebuild networking and security groups.
6. Independently verify AWS API resource configuration.
7. Verify remote state locking and Terraform convergence.
8. Review and approve the new development baseline.

Existing state must not be blindly reused against
a different emulator.

## Acceptance Criteria

- Backend state is stored in Floci.
- Infrastructure resources are provisioned through
  the AWS Emulator.
- Credentials and endpoints remain isolated.
- Security group rules match the intended policy.
- Group-level and individual rule APIs agree.
- Remote state locking remains functional.
- A refreshed Terraform plan returns exit code zero.
- The previous state namespace and configuration backups
  are preserved. Full environment recovery remains untested.

## Limitations

Emulator API responses do not establish real AWS
packet forwarding, physical Availability Zone
independence, TLS enforcement or application availability.

Persistent Terraform state does not guarantee
persistent infrastructure.

This decision applies to local development and
integration testing, not production AWS architecture.

## Review Triggers

Revisit this decision when:

- AWS Emulator persistence becomes available.
- S3 compatibility improves.
- Floci resolves the security group API inconsistencies.
- Real AWS integration testing becomes available.

## Combined Integration Validation

Validated: 2026-12-03

Environment:

- Floci 1.5.34: persistent S3 backend, port 4567.
- AWS Emulator 1.0.827: infrastructure APIs, port 9297.
- Terraform 1.16.0.
- AWS provider 6.73.0.

Results:

- Original remote state preserved in its existing namespace.
- New state initialized under dev-dual/terraform.tfstate.
- Initial provisioning: 21 added, 0 changed, 0 destroyed.
- Networking configuration independently verified.
- Security group APIs returned consistent rule definitions.
- No unexpected default egress rules observed.
- Refreshed Terraform plan returned exit code zero.
- Concurrent state lock acquisition rejected with HTTP 412.
- Subsequent lock acquisition succeeded.
- Temporary locking test resource removed.
- Final baseline: 21 managed instances, no planned changes.
- Final state backup validated and checksum verified.

The new baseline is technically accepted for local
development within the validated scope.

Repository review and ticket closure remain separate
engineering approval activities.

State persistence does not imply infrastructure
persistence. AWS Emulator restart recovery requires
inventory verification and reviewed reconciliation.
