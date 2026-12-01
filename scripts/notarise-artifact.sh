#!/bin/zsh
# Apple accepts a zip for app submission and a signed DMG for disk-image submission.
# Staple to the app or image itself before any downstream digest is computed.
set -euo pipefail
upload=${1:?Expected an artifact to submit}
target=${2:?Expected an app or disk image to staple}
profile=${3:-$(python3 -c 'import json; print(json.load(open("Config/ReleasePipeline.json"))["signing"]["notarytoolKeychainProfile"])')}
typeset -a auth
if [[ -n "${FOCUS_NOTARY_KEY_PATH:-}" && -n "${FOCUS_NOTARY_KEY_ID:-}" && -n "${FOCUS_NOTARY_ISSUER_ID:-}" ]]; then
    auth=(--key "$FOCUS_NOTARY_KEY_PATH" --key-id "$FOCUS_NOTARY_KEY_ID" --issuer "$FOCUS_NOTARY_ISSUER_ID")
else
    auth=(--keychain-profile "$profile")
fi
xcrun notarytool submit "$upload" "${auth[@]}" --wait --output-format json | python3 -c '
import json, sys
response = json.load(sys.stdin)
print("Notarisation", response["id"], response["status"])
if response["status"] != "Accepted":
    sys.exit("Apple did not accept the submission")
'
xcrun stapler staple "$target"
xcrun stapler validate "$target"
