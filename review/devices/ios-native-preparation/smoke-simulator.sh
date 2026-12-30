#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
APP=build/ISLAMGLOBALPreparation.app
test -d "$APP"
for family in iPhone iPad; do
  device="$(xcrun simctl list devices available -j | python3 -c 'import json,sys; d=json.load(sys.stdin)["devices"]; family=sys.argv[1]; print(next((x["udid"] for rt, rows in sorted(d.items(), reverse=True) if "iOS" in rt for x in rows if family in x["name"] and x.get("isAvailable",False)), ""))' "$family")"
  if [[ -z "$device" ]]; then echo "$family existing simulator unavailable; smoke incomplete (no downloads)."; exit 3; fi
  xcrun simctl boot "$device" || xcrun simctl list devices booted | grep -F "$device"
  xcrun simctl bootstatus "$device" -b
  xcrun simctl install "$device" "$APP"
  xcrun simctl launch "$device" org.islamglobal.preparation | tee "build/$family-launch.txt"
  grep -E 'org\.islamglobal\.preparation: [0-9]+' "build/$family-launch.txt"
  xcrun simctl terminate "$device" org.islamglobal.preparation
  xcrun simctl shutdown "$device"
  echo "PASS $family simulator install + launch (physical device untested)"
done
