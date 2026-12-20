#!/bin/sh
# Runs inside the test compositor, with an empty HOME and no real display.
set -eu
out=$1
export GDK_BACKEND=wayland
swaybg -i /usr/share/klart-store/themes/gryning.png -m fill &
klart-store --theme light > "$out/wayland.log" 2>&1 &
shop=$!
trap 'kill "$shop" 2>/dev/null || true; labwc --exit' EXIT
sleep 3
kill -0 "$shop"
grim "$out/wayland.png"
test -s "$out/wayland.png"
if grep -E 'Traceback|CRITICAL' "$out/wayland.log"; then exit 1; fi
touch "$out/wayland-ok"
