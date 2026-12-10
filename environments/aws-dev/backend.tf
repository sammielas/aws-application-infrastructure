terraform {
  backend "s3" {
    bucket              = "application-infrastructure-state-106703668345"
    key                 = "dev/terraform.tfstate"
    region              = "eu-west-2"
    profile             = "portfolio-deploy"
    encrypt             = true
    use_lockfile        = true
    allowed_account_ids = ["106703668345"]
  }
}
