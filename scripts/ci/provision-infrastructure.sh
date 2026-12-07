#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]

cd "$GITHUB_WORKSPACE"

AUTH="$PWD/.private/aws-emulator-auth"

unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
unset AWS_PROFILE AWS_DEFAULT_PROFILE

export AWS_SHARED_CREDENTIALS_FILE="$AUTH/emulator_credentials"
export AWS_CONFIG_FILE="$AUTH/config"
export AWS_CA_BUNDLE="$AUTH/ca.pem"
export AWS_DEFAULT_REGION=us-east-1
export AWS_EC2_METADATA_DISABLED=true
export TF_IN_AUTOMATION=true
export TF_INPUT=false

ACCOUNT="$(aws sts get-caller-identity \
  --endpoint-url https://127.0.0.1:9297 \
  --query Account --output text)"

[[ "$ACCOUNT" = "000000000000" ]]

terraform -chdir=infrastructure init \
  -input=false -lockfile=readonly

terraform -chdir=infrastructure validate

terraform -chdir=infrastructure plan \
  -input=false \
  -lock-timeout=30s \
  -out=infrastructure.tfplan

terraform -chdir=infrastructure apply \
  -input=false infrastructure.tfplan

echo "Infrastructure provisioning completed"
