#!/bin/zsh
# usage: shot.sh <query> <outname> [budget_ms]
Q="$1"; OUT="$2"; B="${3:-25000}"
PROFILE=$(mktemp -d /tmp/aqchrome.XXXX)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="$PROFILE" \
  --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist --no-first-run --hide-scrollbars \
  --enable-logging=stderr --v=0 --window-size=1280,720 --virtual-time-budget=$B \
  --screenshot="/Users/haraldbeker/Aquarium/screenshots/$OUT.png" "http://127.0.0.1:8765/index.html?$Q" 2>&1 | grep -iE "CONSOLE|error" | grep -v -iE "gpu_init|viz|dbus|sandbox|Fontconfig|blocklist|GL_" | head -30
rm -rf "$PROFILE"
