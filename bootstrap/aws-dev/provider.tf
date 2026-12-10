provider "aws" {
  region                  = "eu-west-2"
  profile                 = "portfolio-bootstrap"
  allowed_account_ids     = ["106703668345"]
  skip_metadata_api_check = true
}
