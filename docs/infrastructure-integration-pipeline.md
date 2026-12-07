# Infrastructure Integration Pipeline

## Purpose

Static infrastructure validation alone cannot guarantee
that provisioned resources satisfy security requirements.

This pipeline provisions infrastructure in an isolated
emulator environment, verifies the resulting configuration
against independent acceptance tests, and prevents merging
when mandatory checks fail.

## Architecture

Two independent GitHub Actions workflows provide
complementary validation:

| Workflow | Responsibility |
|---|---|
| Infrastructure CI | Static validation and security scanning |
| Infrastructure Integration | Provisioning and runtime acceptance testing |

The integration workflow runs on pull requests targeting
main and pushes to main.

Each execution uses a fresh Ubuntu 24.04 hosted runner.

### Emulator responsibilities

| Component | Responsibility | Endpoint |
|---|---|---|
| Floci | S3 remote state and state locking | http://127.0.0.1:4567 |
| AWS Emulator | EC2 infrastructure and STS identity | https://127.0.0.1:9297 |

The integration environment is disposable and independent
of developer workstation infrastructure.

No real AWS account or production credentials are required.

## Pipeline execution

1. Check out the repository.
2. Install hash-verified Python dependencies.
3. Execute 22 isolated unit tests.
4. Configure Terraform 1.16.0.
5. Install the verified AWS Emulator package.
6. Start and qualify both emulators.
7. Prepare emulator authentication.
8. Bootstrap the S3 remote state backend.
9. Generate and apply a saved infrastructure plan.
10. Execute 14 infrastructure acceptance tests.
11. Verify Terraform convergence.
12. Clean up the disposable environment.

A failure in a mandatory stage fails the integration job.

Cleanup is configured to run even when preceding steps fail.

## Implementation

| File | Responsibility |
|---|---|
| scripts/ci/install-aws-emulator.sh | Verified emulator installation |
| scripts/ci/start-emulators.sh | Startup and readiness checks |
| scripts/ci/prepare-auth.sh | Local authentication preparation |
| scripts/ci/bootstrap-state.sh | Remote state provisioning |
| scripts/ci/provision-infrastructure.sh | Infrastructure provisioning |
| scripts/ci/verify-convergence.sh | Refreshed Terraform plan validation |
| scripts/ci/inject-security-drift.sh | Controlled negative testing |
| scripts/ci/cleanup-emulators.sh | Environment teardown |

The permanent workflow does not inject security drift.

## Supply chain security

The integration pipeline implements:

- GitHub Actions pinned to full commit SHAs.
- Read-only repository permissions.
- Disabled checkout credential persistence.
- Python dependencies pinned by version and SHA256 hash.
- Binary-only Python dependency installation.
- Floci container image pinned by digest.
- AWS Emulator package pinned by version and SHA256 hash.
- Package signature and publisher fingerprint verification.
- HTTPS-only package downloads and redirects.
- Terraform provider lockfile enforcement.

The Python CI dependency lock is maintained separately
from the existing development dependency lock.

## Authentication boundaries

AWS Emulator authentication uses generated credentials
and a local certificate authority.

The expected emulator account is 000000000000.

Floci uses isolated dummy credentials for its S3 backend.

Authentication files are excluded from Git and removed
during environment cleanup.

These controls reduce accidental interaction with real
AWS services but do not constitute complete network
egress isolation.

## Acceptance testing

The pipeline executes 36 tests:

- 22 unit tests.
- 14 integration tests.

Integration tests independently inspect provisioned
infrastructure through emulator APIs.

Validation covers:

- VPC configuration and DNS settings.
- Subnet CIDRs and availability zone assignments.
- Internet gateway attachment.
- Public and private route table configuration.
- Security group inventory.
- Exact security group policy through both group-level
  and individual-rule-level API representations.

The expected security policy rejects missing,
unexpected and duplicate rules.

## Terraform convergence

A refreshed Terraform plan is executed after successful
acceptance testing.

| Exit code | Interpretation | Gate result |
|---|---|---|
| 0 | No proposed changes | Pass |
| 1 | Terraform execution error | Fail |
| 2 | Unexpected proposed changes | Fail |

Convergence is necessary but does not independently
prove compliance with every security requirement.

## Controlled failure experiment

On 7 December 2026, an unauthorised inbound TCP port 22
rule from 0.0.0.0/0 was introduced into the application
security group inside a disposable CI environment.

An earlier experiment demonstrated that Terraform
reported no proposed changes despite the additional rule.

The independent acceptance tests detected the violation.

This behaviour is relevant to additive standalone
security group rule management and is not a universal
limitation of every Terraform security group configuration.

The experiment was repeated using the permanent required
integration workflow.

Observed results:

- Static infrastructure validation passed.
- All 22 unit tests passed.
- Two security policy acceptance tests failed.
- The remaining 12 integration tests passed.
- Pytest returned exit code 1.
- The required integration check failed.
- GitHub blocked the normal pull request merge.
- Environment cleanup completed successfully.

The experimental workflow change was subsequently reverted.

## Validation evidence

| Stage | Commit | Result |
|---|---|---|
| Compliant baseline | 9609014 | All checks passed |
| Controlled failure | 9afccb0 | Required check failed; merge blocked |
| Recovery | 3252324 | All checks passed |

GitHub Actions evidence:

- Baseline: https://github.com/sammielas/aws-application-infrastructure/actions/runs/47874436245
- Negative test: https://github.com/sammielas/aws-application-infrastructure/actions/runs/47875948455
- Recovery: https://github.com/sammielas/aws-application-infrastructure/actions/runs/47878211351

The recovery execution confirmed:

- Five bootstrap resources created.
- Twenty-one infrastructure resources created.
- All 36 tests passed.
- Terraform reported zero proposed changes.
- Environment cleanup passed.
- SonarCloud reported zero new issues and security hotspots.
- GitGuardian reported no detected secrets.

## Merge enforcement

The main branch requires both Infrastructure validation
and Infrastructure integration checks.

The controlled failure experiment demonstrated that
successful static validation cannot override a failing
required integration check.

The experimental commit and its revert are retained
in Git history for auditability.

## Operational limitations

- Emulator API behaviour does not guarantee production
  AWS behaviour.
- Acceptance tests do not prove real network packet
  forwarding or application availability.
- AWS Emulator infrastructure is volatile.
- CI state is disposable and is not a production backend.
- Cleanup is best effort during abrupt runner termination.
- Administrative branch protection bypass scenarios
  have not been independently tested.
- Dependency hashes verify approved package contents,
  not independent publisher authenticity.
- The CI dependency lock targets the qualified Linux
  and Python environment.
- Both dependency lock files require coordinated updates.
- The integration pipeline currently installs some
  development dependencies that it does not require.

## Engineering outcome

Infrastructure changes must satisfy static validation,
independent acceptance testing and Terraform convergence
before the normal pull request merge can proceed.

The pipeline provides repeatable infrastructure
provisioning, automated security verification and
demonstrated merge enforcement without requiring
a real AWS environment.
