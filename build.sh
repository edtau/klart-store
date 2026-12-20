#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 tools/themes.py
mkdir -p dist
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
base=$stage/usr/share/klart-store
mkdir -p "$stage/DEBIAN" "$base" "$stage/usr/bin" "$stage/usr/share/applications"
cp store/*.py "$base/"
cp -r store/themes "$base/"
install -m 755 store/klart-store "$stage/usr/bin/"
install -m 644 store/*.desktop "$stage/usr/share/applications/"
cat > "$stage/DEBIAN/control" <<'EOF'
Package: klart-store
Version: 0.3.0-1
Architecture: amd64
Maintainer: KLART OS <klart-store@users.noreply.github.com>
Section: utils
Priority: optional
Depends: python3 (>= 3.11), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, foot, apt, pkexec, ca-certificates, xdg-utils
Description: KLART Programbutik
 Swedish software catalogue and editor themes for KLART OS.
EOF
chmod 755 "$stage"
dpkg-deb --root-owner-group --build "$stage" dist/klart-store_0.3.0-1_amd64.deb
cp store/themes/KLART-Editor.vsix dist/
(cd dist && sha256sum klart-store_0.3.0-1_amd64.deb *.vsix > SHA256SUMS)
