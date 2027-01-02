#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" != Darwin ]] || ! command -v xcrun >/dev/null; then echo 'macOS Xcode toolchain required; no simulator app produced.' >&2; exit 2; fi
SDK="$(xcrun --sdk iphonesimulator --show-sdk-path)"
ARCH="$(uname -m)"
case "$ARCH" in arm64|x86_64) ;; *) echo 'Unsupported host architecture'; exit 2;; esac
OUT="$(mktemp -d "${TMPDIR:-/tmp}/ig-ios.XXXXXXXX")"
trap 'rm -rf "$OUT"' EXIT
APP="$OUT/ISLAMGLOBALPreparation.app"
mkdir -p "$APP"
cp Info.plist "$APP/Info.plist"
cp PrivacyInfo.xcprivacy "$APP/PrivacyInfo.xcprivacy"
plutil -lint "$APP/PrivacyInfo.xcprivacy"
cmp PrivacyInfo.xcprivacy "$APP/PrivacyInfo.xcprivacy"
for lang in en tr ar; do cp -R "Resources/$lang.lproj" "$APP/"; plutil -lint "$APP/$lang.lproj/Localizable.strings"; done
plutil -lint "$APP/Info.plist"
xcrun --sdk iphonesimulator swiftc -sdk "$SDK" -target "$ARCH-apple-ios16.0-simulator" -parse-as-library Sources/PreparationApp.swift -o "$APP/ISLAMGLOBALPreparation"
xcrun vtool -show-build "$APP/ISLAMGLOBALPreparation" | tee "$OUT/macho-platform.txt"
grep -Eiq 'platform[[:space:]]+IOSSIMULATOR' "$OUT/macho-platform.txt"
# Local ad hoc simulator signature only; no development team, device profile, credentials or signing identity.
codesign --force --sign - "$APP"
codesign --verify --strict "$APP"
mkdir -p build
ditto "$APP" build/ISLAMGLOBALPreparation.app
cp "$OUT/macho-platform.txt" build/
ditto -c -k --keepParent build/ISLAMGLOBALPreparation.app build/islamglobal-ios-simulator-review.zip
(cd build; shasum -a 256 islamglobal-ios-simulator-review.zip > SHA256SUMS)
echo 'Simulator binary only. No physical iPhone/iPad installation, IPA, store, or production release.'
