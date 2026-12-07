#!/usr/bin/env bash
set -euo pipefail

: "${RUNNER_TEMP:?GitHub runner required}"
[[ "${GITHUB_ACTIONS:-}" = "true" ]]

IMAGE="floci/floci@sha256:b3b3a70a294b8ba8095385b8571ea1e4d44d494950d98de5e812cd9de02f506b"

docker pull "$IMAGE"

docker run -d \
  --name ci-floci \
  -p 127.0.0.1:4567:4566 \
  "$IMAGE"

aws-emulator \
  --bind 127.0.0.1 \
  --port 9297 \
  --telemetry off \
  --auth on \
  > "$RUNNER_TEMP/emulator.log" 2>&1 &

echo "$!" > "$RUNNER_TEMP/emulator.pid"

AUTH="$HOME/.aws/emulator/9297"

unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
unset AWS_PROFILE AWS_DEFAULT_PROFILE

export AWS_EC2_METADATA_DISABLED=true
export AWS_DEFAULT_REGION=us-east-1
export AWS_SHARED_CREDENTIALS_FILE="$AUTH/emulator_credentials"
export AWS_CONFIG_FILE="$AUTH/config"
export AWS_CA_BUNDLE="$AUTH/ca.pem"

ready=false

for attempt in $(seq 1 30); do
  if [[ -s "$AUTH/ca.pem" ]] &&
     [[ -s "$AUTH/emulator_credentials" ]] &&
     curl --fail --silent --max-time 2 \
       --cacert "$AUTH/ca.pem" \
       https://127.0.0.1:9297/__admin/health; then
    ready=true
    break
  fi

  sleep 2
done

[[ "$ready" = "true" ]]

ACCOUNT="$(aws sts get-caller-identity \
  --endpoint-url https://127.0.0.1:9297 \
  --query Account --output text)"

[[ "$ACCOUNT" = "000000000000" ]]

echo "Authenticated emulator account verified"

(
  export AWS_ACCESS_KEY_ID=test
  export AWS_SECRET_ACCESS_KEY=test
  export AWS_CONFIG_FILE=/dev/null
  export AWS_SHARED_CREDENTIALS_FILE=/dev/null
  unset AWS_CA_BUNDLE

  ready=false

  for attempt in $(seq 1 30); do
    if aws s3api list-buckets \
      --endpoint-url http://127.0.0.1:4567 \
      --cli-connect-timeout 2 \
      --cli-read-timeout 2; then
      ready=true
      break
    fi

    sleep 2
  done

  [[ "$ready" = "true" ]]
)

echo "Both emulators qualified"
