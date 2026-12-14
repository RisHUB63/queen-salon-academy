#!/bin/bash
# Build a versioned, deployable zip:  tools/build_release.sh 1.1.0
# Output: releases/queens-salon-website-<version>.zip  (never includes secrets or booking data)
set -e
cd "$(dirname "$0")/.."
V="$1"; [ -z "$V" ] && { echo "usage: tools/build_release.sh <version>  e.g. 1.1.0"; exit 1; }
OUT="releases/queens-salon-website-$V.zip"
[ -e "$OUT" ] && { echo "$OUT already exists - choose a new version number"; exit 1; }
mkdir -p releases
( cd public && zip -qr "../$OUT" . -x "api/config.php" "api/data/*" "*.DS_Store" && zip -qr "../$OUT" api/data/.htaccess )
echo "built $OUT ($(du -h "$OUT" | cut -f1))"
