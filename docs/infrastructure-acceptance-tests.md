# Infrastructure Acceptance Tests

## Purpose

Terraform validates and manages declared infrastructure.
A successful apply or clean plan does not necessarily
prove that the deployed environment satisfies every
approved security requirement.

This test suite independently validates infrastructure
configuration through AWS-compatible APIs.

## Architecture

- Floci: persistent Terraform state and locking.
- AWS Emulator: networking and security resources.
- Python 3.10.12, Boto3 and Pytest.
- Explicit emulator credentials and local HTTPS endpoints.
- TLS certificate verification and STS account validation.

## Acceptance Criteria

The suite validates:

- VPC configuration and DNS settings.
- Subnet CIDRs and availability zone placement.
- Public IP assignment restrictions.
- Internet gateway attachment.
- Public and private route table configuration.
- Exact security group inventory and ownership.
- Exact ingress and egress security policies.
- Agreement between group-level and rule-level APIs.

Expected security policies are defined independently
of Terraform state and resource declarations.

## Approved Security Policy

| Security group | Direction | Protocol | Port | Target |
|---|---|---|---|---|
| Default | Both | None | None | None |
| ALB | Ingress | TCP | 443 | 0.0.0.0/0 |
| ALB | Egress | TCP | 8080 | Application SG |
| Application | Ingress | TCP | 8080 | ALB SG |

All additional rules are considered policy violations.

## Test Execution

Install the pinned development dependencies:

    python -m pip install -r requirements-dev.lock.txt

Run isolated unit tests:

    python -m pytest -m unit -q

Run integration tests against the provisioned emulator:

    python -m pytest -m integration -q

Run the complete suite:

    python -m pytest tests -v --tb=short

Integration tests require the local AWS Emulator,
provisioned infrastructure and authentication files
under .private/aws-emulator-auth/.

## Validation Results

Validated on 2026-12-06:

- 22 unit tests passed.
- 14 integration tests passed.
- 36 total tests passed.
- No broken Python dependencies.

## Controlled Security Drift Experiment

An unauthorized inbound TCP port 22 rule from
0.0.0.0/0 was introduced into the application
security group using the local emulator API.

Observed results:

1. Terraform returned a clean plan with exit code 0.
2. Group-level acceptance testing detected the rule.
3. Rule-level acceptance testing detected the rule.
4. Both affected tests failed as expected.
5. The unauthorized rule was revoked.
6. The original 26-test baseline passed again.
7. Before and after API snapshots were identical.

The standalone Terraform security group rule resources
did not detect the additional unmanaged rule in this
experiment.

Independent exact-policy validation detected it.

Raw experiment evidence is retained locally outside
version control.

## Security Controls

- Explicit credential loading.
- Local HTTPS endpoint configuration.
- Emulator CA certificate verification.
- Expected STS account verification.
- Restricted service selection.
- Disabled client proxy usage.
- Negative authentication configuration tests.
- API pagination and exact policy comparison.

## Limitations

- Emulator API behaviour is not proof of real AWS
  network enforcement or packet-level connectivity.
- Credential isolation is not network-level isolation.
- Negative TLS handshake and unexpected STS account
  responses have not been independently tested.
- AWS Emulator infrastructure persistence is not guaranteed.
- Integration tests currently require a prepared local
  environment.
- Continuous integration execution is deferred to INFRA-106.

## Engineering Outcome

The acceptance suite provides an independent assurance
layer capable of detecting unauthorized infrastructure
configuration that may not appear in a Terraform plan.
