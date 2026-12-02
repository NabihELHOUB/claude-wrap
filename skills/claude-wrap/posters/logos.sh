#!/usr/bin/env bash
# Claude Wrap posters — by Nabih. Copies the REAL app icons from the apps installed on this Mac (no logo file is shipped).
# usage: bash logos.sh wrap/posters/logos
set -uo pipefail; OUT="${1:-logos}"; mkdir -p "$OUT"
grab(){ # name, app path
  local app="$2"; [ -d "$app" ] || { echo "skip $1 (not installed)"; return; }
  local icn; icn=$(defaults read "$app/Contents/Info" CFBundleIconFile 2>/dev/null); icn="${icn%.icns}"
  local f="$app/Contents/Resources/$icn.icns"; [ -f "$f" ] || f=$(ls "$app"/Contents/Resources/*.icns 2>/dev/null | head -1)
  [ -f "$f" ] && sips -s format png -Z 1024 "$f" --out "$OUT/$1.png" >/dev/null && echo "ok $1" || echo "no icon for $1"
}
grab claude "/Applications/Claude.app"
grab chatgpt "/Applications/ChatGPT.app"
grab codex "/Applications/Codex.app"
grab antigravity "/Applications/Antigravity.app"
grab cursor "/Applications/Cursor.app"
# trim transparent borders and give every icon the same rounded-square shape
python3 - "$OUT" <<'PY'
import sys, glob
from PIL import Image, ImageDraw
for f in glob.glob(sys.argv[1] + '/*.png'):
    im = Image.open(f).convert('RGBA'); bb = im.getchannel('A').getbbox()
    if bb: im = im.crop(bb)
    w, h = im.size
    if im.getpixel((1, 1))[3] > 200:  # square icon with an opaque background: cut it to a rounded square
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=int(w * .225), fill=255)
        im.putalpha(m)
    im.save(f)
PY
