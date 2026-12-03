#!/usr/bin/env bash
# Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap). One-time setup.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SKILL="$(dirname "$HERE")"
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first (macOS: brew install ffmpeg)"; exit 1; }
command -v node >/dev/null || { echo "Install Node.js 18+ first"; exit 1; }
python3 -c "import numpy" 2>/dev/null || python3 -m pip install --user numpy
[ -d "$HERE/node_modules/playwright-core" ] || (cd "$HERE" && npm init -y >/dev/null && npm i -s playwright-core)
# three.js for the 3D scenes of the ultimate cut (ultimate/story.html)
[ -d "$HERE/node_modules/three" ] || (cd "$HERE" && npm i -s three@0.170.0)
# Chrome is used if installed; otherwise fetch Playwright's Chromium
[ -d "/Applications/Google Chrome.app" ] || (cd "$HERE" && npx -y playwright-core install chromium)
# Fonts (SIL Open Font License): Archivo + Instrument Serif Italic, latin subset
F="$SKILL/template/fonts"; mkdir -p "$F"
[ -f "$F/archivo.woff2" ] || curl -sSL -o "$F/archivo.woff2" https://fonts.gstatic.com/s/archivo/v25/k3kQo8UDI-1M0wlSfdnoLmvDIaI.woff2
[ -f "$F/serif-italic.woff2" ] || curl -sSL -o "$F/serif-italic.woff2" https://fonts.gstatic.com/s/instrumentserif/v5/jizHRFtNs2ka5fXjeivQ4LroWlx-6zAjjH7Motmp5g.woff2
echo "Claude Wrap is ready."
