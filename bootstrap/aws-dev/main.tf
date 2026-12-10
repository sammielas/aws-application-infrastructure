resource "aws_s3_bucket" "terraform_state" {
  #checkov:skip=CKV_AWS_18:CR02 - Access logging deferred to observability; review 2027-01-10
  #checkov:skip=CKV_AWS_144:CR02 - Single-region development scope; review 2027-01-10
  #checkov:skip=CKV2_AWS_62:CR02 - No event consumer required yet; review 2027-01-10
  #checkov:skip=CKV_AWS_145:CR02 - SSE-S3 accepted for development; review 2027-01-10

  bucket        = "application-infrastructure-state-106703668345"
  force_destroy = false

  lifecycle {
    prevent_destroy = true
  }

  tags = {
    Name        = "application-infrastructure-state"
    Environment = "dev"
    Project     = "application-infrastructure"
    ManagedBy   = "Terraform"
    Purpose     = "Terraform remote state"
  }
}
