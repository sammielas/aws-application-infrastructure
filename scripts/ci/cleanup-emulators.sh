#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]
: "${RUNNER_TEMP:?GitHub runner required}"
: "${GITHUB_WORKSPACE:?Workspace required}"

RESULT=0

if [[ -f "$RUNNER_TEMP/emulator.pid" ]]; then
  PID="$(cat "$RUNNER_TEMP/emulator.pid")"

  if kill -0 "$PID" 2>/dev/null; then
    kill "$PID" 2>/dev/null || true

    for attempt in $(seq 1 10); do
      if ! kill -0 "$PID" 2>/dev/null; then
        break
      fi
      sleep 1
    done

    if kill -0 "$PID" 2>/dev/null; then
      echo "FAIL: AWS Emulator process still exists" >&2
      RESULT=1
    fi
  fi
fi

if docker container inspect ci-floci >/dev/null 2>&1; then
  docker rm -f -v ci-floci || RESULT=1
fi

if docker container inspect ci-floci >/dev/null 2>&1; then
  echo "FAIL: Floci container still exists" >&2
  RESULT=1
fi

rm -rf "$HOME/.aws/emulator/9297"
rm -rf "$GITHUB_WORKSPACE/.private/aws-emulator-auth"

rm -f "$RUNNER_TEMP/emulator.pid"
rm -f "$RUNNER_TEMP/emulator.log"
rm -f "$RUNNER_TEMP/injected-rule.json"

if [[ "$RESULT" -ne 0 ]]; then
  echo "FAIL: Environment cleanup incomplete" >&2
  exit 1
fi

echo "PASS: Environment cleanup completed"
