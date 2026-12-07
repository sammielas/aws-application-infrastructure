#!/usr/bin/env bash
set -euo pipefail

VERSION="1.0.827-1"
BASE="https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS"
PACKAGE="aws-emulator_${VERSION}_amd64.deb"
FINGERPRINT="98BCF336A3BE53B734E967C52E5BF49BD940F624"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

cd "$WORKDIR"

readonly HTTPS_ONLY="=https"

curl --proto "$HTTPS_ONLY" --proto-redir "$HTTPS_ONLY" -fsSLO "$BASE/$PACKAGE"
curl --proto "$HTTPS_ONLY" --proto-redir "$HTTPS_ONLY" -fsSLO "$BASE/$PACKAGE.sig"

curl --proto "$HTTPS_ONLY" --proto-redir "$HTTPS_ONLY" -fsSLo publisher.asc \
  https://downloads.aws.com/keys/gpg/current.asc

echo "=== Verify package integrity ==="

echo "ce28e612ba11b002cced288315ea6f28f8b929e8b7fdf32b968aa28901fc5117  $PACKAGE" \
  | sha256sum -c -

echo "adb47cff460d69f88a8cb9767b7950e7c7f5f0d06feb52d02e07db7a5c0ca7e8  $PACKAGE.sig" \
  | sha256sum -c -

echo "=== Verify publisher identity ==="

export GNUPGHOME="$WORKDIR/gnupg"
mkdir -m 700 "$GNUPGHOME"

gpg --batch --import publisher.asc

ACTUAL="$(gpg --batch --with-colons \
  --fingerprint --list-keys \
  | awk -F: '$1=="fpr" {print $10; exit}')"

[[ "$ACTUAL" = "$FINGERPRINT" ]]

gpg --batch --export "$FINGERPRINT" > trusted.gpg

gpgv --keyring "$WORKDIR/trusted.gpg" \
  "$PACKAGE.sig" "$PACKAGE"

echo "=== Verify package metadata ==="

[[ "$(dpkg-deb -f "$PACKAGE" Version)" = "$VERSION" ]]
[[ "$(dpkg-deb -f "$PACKAGE" Architecture)" = "amd64" ]]
[[ "$(dpkg-deb -f "$PACKAGE" Package)" = "aws-emulator" ]]

echo "=== Install verified package ==="

sudo dpkg -i "$PACKAGE"

[[ "$(dpkg-query -W -f='${Version}' aws-emulator)" = "$VERSION" ]]

aws-emulator --version
