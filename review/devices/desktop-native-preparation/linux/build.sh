#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C.UTF-8
export PYTHONDONTWRITEBYTECODE=1
# Build and test with no root installation. The package has no maintainer scripts.
mkdir -p build
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pkg="$tmp/pkg"
install -d "$pkg/DEBIAN" "$pkg/usr/bin" "$pkg/usr/lib/islamglobal-preparation-review" "$pkg/usr/share/applications"
cat > "$pkg/DEBIAN/control" <<'EOF'
Package: islamglobal-preparation-review
Version: 0.1.0
Section: education
Priority: optional
Architecture: all
Depends: python3, python3-gi, gir1.2-gtk-3.0
Maintainer: ISLAMGLOBAL project
Description: ISLAMGLOBAL offline preparation review screen
 Unofficial review candidate only; no full learning content or store release.
EOF
install -m 0644 app.py "$pkg/usr/lib/islamglobal-preparation-review/app.py"
install -m 0644 ../windows/Holding.json "$pkg/usr/lib/islamglobal-preparation-review/Holding.json"
install -m 0644 islamglobal-preparation-review.desktop "$pkg/usr/share/applications/islamglobal-preparation-review.desktop"
cat > "$pkg/usr/bin/islamglobal-preparation-review" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /usr/lib/islamglobal-preparation-review/app.py "$@"
EOF
chmod 0755 "$pkg/usr/bin/islamglobal-preparation-review"
out="build/islamglobal-preparation-review_0.1.0_all.deb"
dpkg-deb --root-owner-group --build "$pkg" "$out"
extract="$tmp/extracted"
dpkg-deb -x "$out" "$extract"
dpkg-deb -e "$out" "$tmp/control"
test "$(find "$tmp/control" -type f | wc -l)" -eq 1
test "$(dpkg-deb -f "$out" Architecture)" = all
test "$(dpkg-deb -f "$out" Depends)" = 'python3, python3-gi, gir1.2-gtk-3.0'
cmp app.py "$extract/usr/lib/islamglobal-preparation-review/app.py"
cmp ../windows/Holding.json "$extract/usr/lib/islamglobal-preparation-review/Holding.json"
test -x "$extract/usr/bin/islamglobal-preparation-review"
if command -v desktop-file-validate >/dev/null; then
  desktop-file-validate "$extract/usr/share/applications/islamglobal-preparation-review.desktop"
fi
app="$extract/usr/lib/islamglobal-preparation-review/app.py"
/usr/bin/python3 "$app" --self-test | tee build/runtime-selftest.txt
if [[ "${REQUIRE_GUI_SMOKE:-0}" == 1 ]]; then
  command -v xvfb-run
  for l in en tr ar; do
    timeout 15 xvfb-run -a /usr/bin/python3 "$app" --language "$l" --smoke-test | tee -a build/runtime-selftest.txt
  done
else
  echo 'GUI smoke test NOT RUN; enable REQUIRE_GUI_SMOKE=1 under Xvfb' | tee -a build/runtime-selftest.txt
fi
# Independent client traverses the extracted application on a fresh accessibility bus.
# The test helper and D-Bus/Xvfb are runner-only and never packaged.
if [[ "${REQUIRE_ATSPI_SMOKE:-0}" == 1 ]]; then
  command -v xvfb-run
  command -v dbus-run-session
  : > build/external-atspi-selftest.txt
  for l in en tr ar; do
    timeout 30 xvfb-run -a dbus-run-session -- /usr/bin/python3 atspi_consumer.py "$app" "$l" | tee -a build/external-atspi-selftest.txt
  done
else
  echo 'External AT-SPI smoke test NOT RUN; set REQUIRE_ATSPI_SMOKE=1 with a private D-Bus/Xvfb environment' > build/external-atspi-selftest.txt
fi
dpkg-deb -I "$out" > build/package-control.txt
(cd build && sha256sum ./*.deb > SHA256SUMS)
cat build/SHA256SUMS
