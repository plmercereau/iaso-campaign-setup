#!/usr/bin/env bash
# Builds the published site in _site/: the page, the instructions and kit.zip.
# Usage: bash build.sh
set -euo pipefail
cd "$(dirname "$0")"

# Nothing that looks like an IASO access key may be published.
if find site kit -name 'iaso_config*' | grep -q . || grep -rqE 'eyJ[A-Za-z0-9_-]{20,}' site kit; then
  echo "site/ or kit/ holds an access key: nothing built." >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -R kit "$tmp/kit"
cp site/INSTRUCTIONS.md "$tmp/kit/"
find "$tmp/kit" \( -name '.DS_Store' -o -name '__pycache__' -o -name '.venv' \) -prune -exec rm -rf {} +

rm -rf _site
cp -R site _site
mkdir _site/codes  # the links of iaso.py qr-codes
cp kit/assets/play_store_iaso_qr.png kit/assets/test_qr_codes.png kit/assets/test_codes/*.png _site/codes/
(cd "$tmp" && zip -qr -X kit.zip kit)
mv "$tmp/kit.zip" _site/kit.zip
echo "Built _site/ with kit.zip ($(du -h _site/kit.zip | cut -f1 | tr -d ' '))"
