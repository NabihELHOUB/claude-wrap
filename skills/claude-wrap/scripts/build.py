#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)
Puts the story page together in a work folder: template + fonts + wrap-data.js (stats + beat grid).
usage: python3 build.py --data wrap/data.json --timing wrap/timing.json --out wrap/page [--song song.mp3]
--song (optional) cuts the same 15 s from the user's own song for the local preview only."""
import argparse, json, os, shutil, subprocess
ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True); ap.add_argument('--timing', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--song')
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); skill = os.path.dirname(here)
os.makedirs(a.out, exist_ok=True)
shutil.copy(os.path.join(skill, 'template', 'story.html'), os.path.join(a.out, 'story.html'))
fonts = os.path.join(skill, 'template', 'fonts')
if not os.path.exists(os.path.join(fonts, 'archivo.woff2')):
    raise SystemExit('Fonts missing: run scripts/setup.sh first')
shutil.copytree(fonts, os.path.join(a.out, 'fonts'), dirs_exist_ok=True)
data, timing = json.load(open(a.data)), json.load(open(a.timing))
js = f'window.WRAP={json.dumps(data, ensure_ascii=False)};\nwindow.TIMING={json.dumps(timing)};\n'
if a.song:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(timing.get('source_start', 0)), '-t', str(timing.get('duration', 15)),
                    '-i', a.song, '-c:a', 'pcm_s16le', os.path.join(a.out, 'preview.wav')], check=True)
    js += "window.PREVIEW_AUDIO='preview.wav';\n"
open(os.path.join(a.out, 'wrap-data.js'), 'w').write(js)
print('page ready:', os.path.join(a.out, 'story.html'))
