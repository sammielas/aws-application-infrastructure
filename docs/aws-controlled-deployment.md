# Controlled AWS Infrastructure Delivery

## Business Objective

Establish a secure and repeatable process for deploying
AWS infrastructure without administrator privileges,
uncontrolled spending or accidental resource changes.

## Engineering Controls

- AWS IAM Identity Center with temporary credentials.
- Separate deployment and read-only verification identities.
- Organisation-level cost and service restrictions.
- Tag-based infrastructure deployment permissions.
- Separate emulator and real AWS Terraform environments.
- Encrypted, versioned S3 remote state with native locking.
- Reviewed saved plans with SHA256 integrity verification.
- Independent AWS API acceptance testing.

## Controlled Deployment Results

| Validation | Result |
|---|---|
| VPC creation | Successful |
| Independent deployment checks | 12/12 passed |
| Terraform convergence | No changes |
| Controlled destruction | Successful |
| Independent cleanup checks | 5/5 passed |
| Enabled AWS regions audited | 17/17 |
| Unexpected resources detected | 0 |
| Resource audit failures | 0 |
| Remaining managed workload resources | 0 |
| Final local quality gates | 17/17 passed |

## Security Exception Management

Two temporary security exceptions were approved for
the isolated VPC exercise:

- Default security group restrictions.
- VPC Flow Logs.

Both exceptions were limited to the controlled exercise.
The temporary configuration was retired after teardown.
Neither exception remains active in the Terraform root.

## Independent Verification

The verification script queries AWS directly using a
read-only identity rather than relying solely on
Terraform state.

Run from the repository root:

    python tests/aws/verify_vpc.py destroyed \
      --account ACCOUNT_ID \
      --default-vpc DEFAULT_VPC_ID

The deployed mode validates an isolated application VPC.

The script expects the portfolio-dev AWS CLI profile
and the eu-west-2 region.

## Final Environment State

The original default VPC and remote state backend
were preserved.

The workload state contains no managed resources.
The final Terraform plan reports no changes.

## Limitations

- This exercise validates an isolated VPC lifecycle,
  not production application availability.
- The resource audit covers selected AWS services.
- AWS budgets and service restrictions are not hard
  spending limits.
- The verification script assumes an isolated account.
- The parameterised script was regression-tested in
  cleanup mode after the live deployment exercise.
- Production networking requires additional security,
  connectivity and operational controls.
