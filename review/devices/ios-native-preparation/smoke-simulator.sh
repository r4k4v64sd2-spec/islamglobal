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
  # Exercise only ephemeral simulator settings; never physical device settings.
  xcrun simctl ui "$device" appearance light
  xcrun simctl ui "$device" increase_contrast disabled
  xcrun simctl ui "$device" content_size large
  baseline="$(xcrun simctl ui "$device" content_size)"
  base_contrast="$(xcrun simctl ui "$device" increase_contrast)"
  xcrun simctl launch "$device" org.islamglobal.preparation | tee "build/$family-launch.txt"
  grep -E 'org\.islamglobal\.preparation: [0-9]+' "build/$family-launch.txt"
  sleep 2
  xcrun simctl io "$device" screenshot "build/$family-normal.png"
  xcrun simctl terminate "$device" org.islamglobal.preparation
  xcrun simctl ui "$device" content_size accessibility-extra-extra-extra-large
  xcrun simctl ui "$device" increase_contrast enabled
  enlarged="$(xcrun simctl ui "$device" content_size)"
  high_contrast="$(xcrun simctl ui "$device" increase_contrast)"
  test "$baseline" != "$enlarged"
  test "$base_contrast" != "$high_contrast"
  # Accept documented CLI token/readback representations; fail closed on unknown status.
  printf '%s\n' "$enlarged" | grep -Eiq 'accessibility.*(extra-extra-extra-large|XXXL)|AX5'
  printf '%s\n' "$high_contrast" | grep -Eiq 'enabled|on|true'
  printf 'Normal Dynamic Type: %s\nMaximum accessibility Dynamic Type: %s\nStandard contrast: %s\nIncreased contrast: %s\n' "$baseline" "$enlarged" "$base_contrast" "$high_contrast" > "build/$family-accessibility-settings.txt"
  xcrun simctl launch "$device" org.islamglobal.preparation | tee -a "build/$family-accessibility-settings.txt"
  grep -E 'org\.islamglobal\.preparation: [0-9]+' "build/$family-accessibility-settings.txt"
  sleep 2
  xcrun simctl io "$device" screenshot "build/$family-max-accessibility.png"
  for image in "build/$family-normal.png" "build/$family-max-accessibility.png"; do
    test -s "$image"
    sips -g pixelWidth -g pixelHeight "$image" >> "build/$family-accessibility-settings.txt"
  done
  if cmp -s "build/$family-normal.png" "build/$family-max-accessibility.png"; then echo "Unexpected identical screenshots"; exit 1; fi
  echo "PASS $family simulator settings changed, application launched and screenshots captured; visual review and actual assistive technology untested." | tee -a "build/$family-accessibility-settings.txt"
  xcrun simctl terminate "$device" org.islamglobal.preparation
  xcrun simctl ui "$device" content_size large
  xcrun simctl ui "$device" increase_contrast disabled
  xcrun simctl shutdown "$device"
  echo "PASS $family simulator install + launch (physical device untested)"
done
