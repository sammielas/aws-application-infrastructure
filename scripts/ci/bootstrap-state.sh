#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]

cd "$GITHUB_WORKSPACE"

unset AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
unset AWS_PROFILE AWS_DEFAULT_PROFILE
unset AWS_CA_BUNDLE

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
export AWS_EC2_METADATA_DISABLED=true
export AWS_CONFIG_FILE=/dev/null
export AWS_SHARED_CREDENTIALS_FILE=/dev/null
export TF_IN_AUTOMATION=true
export TF_INPUT=false

terraform -chdir=bootstrap init \
  -input=false -lockfile=readonly

terraform -chdir=bootstrap plan \
  -input=false -out=bootstrap.tfplan

terraform -chdir=bootstrap apply \
  -input=false bootstrap.tfplan

aws s3api head-bucket \
  --bucket application-infrastructure-state \
  --endpoint-url http://127.0.0.1:4567

echo "Remote state backend provisioned"
