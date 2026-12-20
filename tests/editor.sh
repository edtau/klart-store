#!/bin/bash
set -euo pipefail
export XDG_DATA_HOME="$RUNNER_TEMP/editor-test"
mkdir -p "$XDG_DATA_HOME"
URL=$(cd store && python3 -c 'import core;print(core.URL)')
SHA=$(cd store && python3 -c 'import core;print(core.SHA)')
curl --fail --location --retry 2 "$URL" -o "$RUNNER_TEMP/codium.deb"
echo "$SHA  $RUNNER_TEMP/codium.deb" | sha256sum -c -
sudo apt-get install -y --no-install-recommends "$RUNNER_TEMP/codium.deb"
for theme in dark light; do
  export XDG_DATA_HOME="$RUNNER_TEMP/test-$theme"
  export MODE=$theme
  /usr/bin/python3 - <<'PY'
import os,sys,subprocess
from pathlib import Path
sys.path.insert(0,'store')
import core
args=core.editor(os.environ['MODE'])
assert 'klart.klart-editor' in subprocess.check_output(args+['--list-extensions'],text=True)
subprocess.run(args+['--disable-gpu','--skip-welcome','--skip-release-notes','--new-window',str(Path('tests/example.py').resolve())],check=True,timeout=60)
PY
  sleep 8
  xwininfo -root -tree | head -40 || true
  id=$(xdotool search --onlyvisible --name "example.py" | tail -1)
  xdotool windowmove "$id" 0 0
  xdotool windowsize "$id" 1140 760
  sleep 2
  import -window "$id" "dist/editor-$theme.png"
  xdotool windowfocus "$id" key ctrl+shift+w || true
done
