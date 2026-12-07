#!/usr/bin/env bash
set -euo pipefail

[[ "${GITHUB_ACTIONS:-}" = "true" ]]

SOURCE="$HOME/.aws/emulator/9297"
DEST="$GITHUB_WORKSPACE/.private/aws-emulator-auth"

umask 077

mkdir -p "$DEST"
chmod 700 "$DEST"

for file in ca.pem config emulator_credentials; do
  [[ -s "$SOURCE/$file" ]]
  install -m 600 "$SOURCE/$file" "$DEST/$file"
done

echo "Emulator authentication prepared"
