#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)

Anatomy of each meme sound, so it can be placed without cutting it:
  onset   where the sound really starts (files often begin with silence)
  hit     the loudest moment (the punch: the boom, the stressed syllable) -> this goes on the visual event
  body    where the useful sound ends (energy falls 30 dB under the peak and stays there)
  tail    what is left after (reverb, breath, noise) -> the only part you may fade or drop
  words   what is said, word by word with times (needs faster-whisper; optional)

usage: python3 sfx_probe.py sfx_dir [--words]  -> prints a table and writes sfx_dir/anatomy.json
"""
import json, os, subprocess, sys
import numpy as np

SR = 16000
d = sys.argv[1]; want_words = '--words' in sys.argv


def pcm(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


model = None
if want_words:
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel('small', device='cpu', compute_type='int8')
    except Exception as e:
        print('no speech model, words skipped:', e)

out = {}
for f in sorted(os.listdir(d)):
    if not f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a')): continue
    p = os.path.join(d, f); y = pcm(p); dur = len(y) / SR
    hop = SR // 100; n = len(y) // hop
    e = 20 * np.log10(np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)   # 10 ms energy, dB
    pk = e.max()
    on = int(np.argmax(e > pk - 30)) / 100
    hit = int(np.argmax(e)) / 100
    live = np.where(e > pk - 30)[0]
    body = (live[-1] + 1) / 100 if len(live) else dur
    words = []
    if model:
        segs, info = model.transcribe(np.pad(y, (0, SR)).astype(np.float32), word_timestamps=True, vad_filter=False, language=os.environ.get('LANG_SFX') or None)
        for s in segs:
            for w in s.words or []:
                words.append([w.word.strip(), round(w.start, 2), round(w.end, 2)])
    out[f] = {'dur': round(dur, 2), 'onset': on, 'hit': hit, 'body_end': body, 'tail': round(dur - body, 2),
              'useful': round(body - on, 2), 'words': words}
    ws = ' '.join(f"{w[0]}@{w[1]}" for w in words)
    print(f"{f:30s} dur {dur:5.2f}  onset {on:4.2f}  hit {hit:4.2f}  body→{body:5.2f}  useful {body - on:4.2f}s  {ws}")
json.dump(out, open(os.path.join(d, 'anatomy.json'), 'w'), ensure_ascii=False, indent=1)
