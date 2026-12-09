#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]
: "${RUNNER_TEMP:?Runner required}"
: "${GITHUB_ENV:?GitHub environment required}"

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

ACCOUNT="$(aws sts get-caller-identity \
  --endpoint-url https://127.0.0.1:9297 \
  --query Account --output text)"

[[ "$ACCOUNT" = "000000000000" ]]

umask 077

CERT_DIR="$(mktemp -d "$RUNNER_TEMP/infra-cert.XXXXXXXX")"

trap 'rm -rf -- "$CERT_DIR"' EXIT

openssl req -x509 \
  -newkey rsa:2048 \
  -sha256 \
  -nodes \
  -days 30 \
  -subj "/CN=application.test" \
  -addext "subjectAltName=DNS:application.test" \
  -keyout "$CERT_DIR/server.key" \
  -out "$CERT_DIR/server.crt"

CERT_ARN="$(aws acm import-certificate \
  --endpoint-url https://127.0.0.1:9297 \
  --certificate "fileb://$CERT_DIR/server.crt" \
  --private-key "fileb://$CERT_DIR/server.key" \
  --query CertificateArn \
  --output text)"

[[ "$CERT_ARN" =~ ^arn:aws:acm:us-east-1:000000000000:certificate/[0-9a-f-]+$ ]]

STATUS="$(aws acm describe-certificate \
  --endpoint-url https://127.0.0.1:9297 \
  --certificate-arn "$CERT_ARN" \
  --query Certificate.Status \
  --output text)"

[[ "$STATUS" = "ISSUED" ]]

printf 'TF_VAR_certificate_arn=%s\n' "$CERT_ARN" >> "$GITHUB_ENV"

echo "PASS: Emulator certificate provisioned"
