terraform {
  required_version = "= 1.16.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.73.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"

  allowed_account_ids = ["000000000000"]

  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = false
  skip_region_validation      = true

  endpoints {
    ec2         = "https://127.0.0.1:9297"
    sts         = "https://127.0.0.1:9297"
    autoscaling = "https://127.0.0.1:9297"
    elbv2       = "https://127.0.0.1:9297"
    acm         = "https://127.0.0.1:9297"
  }
}
