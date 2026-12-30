#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin ]] || { echo "macOS Xcode required; no .app produced."; exit 2; }
SDK="$(xcrun --sdk macosx --show-sdk-path)"
ARCH="$(uname -m)"
case "$ARCH" in arm64|x86_64) ;; *) exit 2;; esac
TMP="$(mktemp -d "${TMPDIR:-/tmp}/ig-macos.XXXXXXXX")"
trap 'rm -rf "$TMP"' EXIT
APP="$TMP/ISLAMGLOBALPreparation.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp Info.plist "$APP/Contents/"
for lang in en tr ar; do cp -R "Resources/$lang.lproj" "$APP/Contents/Resources/"; plutil -lint "$APP/Contents/Resources/$lang.lproj/Localizable.strings"; done
plutil -lint "$APP/Contents/Info.plist"
xcrun --sdk macosx swiftc -sdk "$SDK" -target "$ARCH-apple-macos13.0" -parse-as-library PreparationApp.swift -o "$APP/Contents/MacOS/ISLAMGLOBALPreparation"
xcrun vtool -show-build "$APP/Contents/MacOS/ISLAMGLOBALPreparation" | tee "$TMP/macho-platform.txt"
grep -Eiq 'platform[[:space:]]+MACOS' "$TMP/macho-platform.txt"
codesign --force --sign - "$APP"
codesign --verify --strict "$APP"
mkdir -p build
"$APP/Contents/MacOS/ISLAMGLOBALPreparation" --self-test | tee build/runtime-selftest.txt
ditto -c -k --keepParent "$APP" build/islamglobal-macos-preparation-review.zip
cp "$TMP/macho-platform.txt" build/
(cd build; shasum -a 256 islamglobal-macos-preparation-review.zip > SHA256SUMS)
echo 'Native macOS build and non-GUI self-test only; no notarization, installation or store.'
