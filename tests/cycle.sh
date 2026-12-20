#!/bin/sh
# Disposable Debian 13 CI container, root, installed package.
set -eu
cd /usr/share/klart-store
admin() { /usr/bin/python3 -I packages.py "$@"; }
digest() {
    /usr/bin/python3 -B -c 'import packages as p, sys;print(p.fingerprint(p.plan(p.BY_ID[sys.argv[1]])))' "$1"
}
admin install pdf
command -v zathura
test -s /var/lib/klart-store/pdf
digest pdf > /tmp/confirm
if admin purge pdf old; then exit 1; fi
command -v zathura
admin purge pdf "$(cat /tmp/confirm)"
test ! -e /var/lib/klart-store/pdf
test ! -e /usr/bin/zathura
test ! -e /usr/lib/x86_64-linux-gnu/zathura/libpdf-poppler.so
admin install calc
command -v galculator
admin purge calc "$(digest calc)"
test ! -e /usr/bin/galculator
command -v klart-store
echo "Install, reject stale plan, purge and verify complete"
