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

RESULT=0

terraform -chdir=infrastructure plan \
  -input=false \
  -refresh=true \
  -detailed-exitcode \
  -lock-timeout=30s \
  -no-color || RESULT=$?

case "$RESULT" in
  0)
    echo "PASS: Infrastructure has converged"
    ;;
  1)
    echo "FAIL: Terraform execution error" >&2
    exit 1
    ;;
  2)
    echo "FAIL: Unexpected infrastructure changes" >&2
    exit 1
    ;;
  *)
    echo "FAIL: Unexpected exit code $RESULT" >&2
    exit 1
    ;;
esac
