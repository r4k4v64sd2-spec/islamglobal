#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
BT_VERSION="${ANDROID_BUILD_TOOLS_VERSION:-35.0.0}"
if [[ -z "$SDK" ]]; then echo 'Android SDK not configured; no APK produced.' >&2; exit 2; fi
BT="$SDK/build-tools/$BT_VERSION"
JAR="$SDK/platforms/android-35/android.jar"
for tool in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner"; do [[ -x "$tool" ]] || { echo "Missing SDK tool: $tool" >&2; exit 2; }; done
[[ -f "$JAR" ]] || { echo 'Missing Android API 35 platform jar' >&2; exit 2; }
for tool in javac jar keytool zip; do command -v "$tool" >/dev/null || { echo "Missing tool: $tool" >&2; exit 2; }; done
OUT="$(mktemp -d "${TMPDIR:-/tmp}/ig-native.XXXXXXXX")"
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/gen" "$OUT/classes" "$OUT/dex" build
"$BT/aapt2" compile --dir app/src/main/res -o "$OUT/res.zip"
"$BT/aapt2" link -I "$JAR" --manifest app/src/main/AndroidManifest.xml --java "$OUT/gen" --min-sdk-version 23 --target-sdk-version 35 --version-code 1 --version-name 0.1.0-preparation -o "$OUT/base.apk" "$OUT/res.zip"
find "$OUT/gen" app/src/main/java -name '*.java' -print0 | xargs -0 javac -source 8 -target 8 -bootclasspath "$JAR" -encoding UTF-8 -d "$OUT/classes"
jar cf "$OUT/classes.jar" -C "$OUT/classes" .
"$BT/d8" --lib "$JAR" --min-api 23 --output "$OUT/dex" "$OUT/classes.jar"
(cd "$OUT/dex"; zip -q "$OUT/base.apk" classes.dex)
"$BT/zipalign" -f 4 "$OUT/base.apk" "$OUT/aligned.apk"
keytool -genkeypair -keystore "$OUT/debug.jks" -storepass android -keypass android -alias debug -keyalg RSA -keysize 2048 -validity 7 -dname 'CN=ISLAMGLOBAL LOCAL DEBUG ONLY' >/dev/null 2>&1
"$BT/apksigner" sign --ks "$OUT/debug.jks" --ks-pass pass:android --key-pass pass:android --out "$OUT/final.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify --verbose "$OUT/final.apk"
"$BT/aapt2" dump badging "$OUT/final.apk"
cp "$OUT/final.apk" build/islamglobal-preparation-debug.apk
echo 'Local debug APK only. No installation or publication performed.'
