#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]
: "${RUNNER_TEMP:?GitHub runner required}"

cd "$GITHUB_WORKSPACE"

AUTH="$PWD/.private/aws-emulator-auth"
ENDPOINT="https://127.0.0.1:9297"

unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
unset AWS_PROFILE AWS_DEFAULT_PROFILE

export AWS_SHARED_CREDENTIALS_FILE="$AUTH/emulator_credentials"
export AWS_CONFIG_FILE="$AUTH/config"
export AWS_CA_BUNDLE="$AUTH/ca.pem"
export AWS_DEFAULT_REGION=us-east-1
export AWS_EC2_METADATA_DISABLED=true

ACCOUNT="$(aws sts get-caller-identity \
  --endpoint-url "$ENDPOINT" \
  --query Account --output text)"

[[ "$ACCOUNT" = "000000000000" ]]

echo "Emulator account verified"

GROUPS_JSON="$(aws ec2 describe-security-groups \
  --endpoint-url "$ENDPOINT" \
  --filters Name=group-name,Values=application-dev-app-sg \
  --output json)"

GROUP_ID="$(jq -er '
  .SecurityGroups
  | select(length == 1)
  | .[0]
  | select(.OwnerId == "000000000000")
  | .GroupId
' <<< "$GROUPS_JSON")"

echo "Target security group: $GROUP_ID"

aws ec2 authorize-security-group-ingress \
  --endpoint-url "$ENDPOINT" \
  --group-id "$GROUP_ID" \
  --protocol tcp \
  --port 22 \
  --cidr 0.0.0.0/0 \
  --output json > "$RUNNER_TEMP/injected-rule.json"

RULE_ID="$(jq -er '
  .SecurityGroupRules
  | select(length == 1)
  | .[0].SecurityGroupRuleId
' "$RUNNER_TEMP/injected-rule.json")"

echo "Injected unauthorised rule: $RULE_ID"
echo "Controlled security drift introduced"
