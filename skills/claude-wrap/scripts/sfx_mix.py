#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)

Mix meme sounds (and a quiet texture layer) over the song, the way editors do it.

usage: python3 sfx_mix.py cues.json music.wav out.wav [video.mp4 out.mp4]

Run sfx_probe.py on the sound folder first: it writes anatomy.json (words with their times).

cues.json: {"sfx_dir": "...", "cues": [
  {"t": 8.84, "file": "fah.mp3", "kind": "voice", "align": "hit"},            # the loudest moment lands on t
  {"t": 6.47, "file": "cestvrai.mp3", "kind": "voice", "align": "word:vrai"},  # that word starts on t
  {"t": 7.62, "file": "vine-boom.wav", "kind": "impact", "align": "onset"},    # the attack lands on t
  {"t": 9.1,  "file": "shutter.flac", "kind": "tex"} ]}
  kind   voice  a word or a cry: must be understood. +2 LU over the music, 150 Hz low cut, music dips 5 dB
         impact boom / hit: level with the music, music dips 3 dB
         ui     whoosh / notification: 6 LU under the music
         tex    texture (shutter, paper, thump): 10 LU under, never ducks anything
  speed  1.0-1.25: plays faster WITHOUT changing the pitch (atempo). Above 1.25 a voice gets hard to understand:
         find a shorter version of the meme instead.
  until  stop the sound here (seconds in the file): only allowed after its last spoken word, a 250 ms fade follows
  tail   seconds of decaying tail to keep after the core (default: all of it). Never cuts the core.
  gain   manual nudge in dB

The rules (from the GFXER sfx-library, claude-motion and claude-add-sound skills, and real tests):
  * a sound is never cut inside its core (the words, the cry, the boom). Only the decaying tail after the core
    may be faded, and only if something else needs the room
  * the punch (the stressed word, the peak of the cry, the attack of a boom) lands on the visual event,
    1 frame early: audio up to ~45 ms early is fine, late feels laggy
  * two cores never overlap; a sound may run over a cut into the next scene (L-cut), that is normal
  * every sound is levelled on its own loudness (400 ms windows), never on its file volume
  * the music dips by hand only while a core plays (30 ms down, 250 ms back): no compressor, it pumps
  * a file that stops while still loud (badly cut download) gets a 0.6 s fade instead of a click; a VOICE that stops
    loud is usually cut inside its last word (myinstants uploads often are): it only gets 30 ms and a warning, because a
    longer fade swallows the last syllable ("Non, t'es trom-"). Fix it at the source: a longer version of the meme
  * 4 ms fade-in so the attack stays sharp and nothing clicks; final -14 LUFS, true peak -1 dB
"""
import json, os, subprocess, sys
import numpy as np

cues_f, music, out = sys.argv[1:4]
video = sys.argv[4] if len(sys.argv) > 5 else None
C = json.load(open(cues_f)); D = C['sfx_dir']
AP = os.path.join(D, 'anatomy.json'); A = json.load(open(AP)) if os.path.exists(AP) else {}
SR = 48000; FRAME = 1 / 30; MUSIC_LUFS = -14.0
TARGET = {'voice': +2.0, 'impact': 0.0, 'ui': -6.0, 'tex': -10.0}
DUCK = {'voice': -5.0, 'impact': -3.0, 'ui': 0.0, 'tex': 0.0}


def pcm(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR)] + (['-af', af] if af else [])
    return np.array(np.frombuffer(subprocess.run(cmd + ['-f', 'f32le', '-'], capture_output=True).stdout, np.float32))


def anatomy(y):
    hop = SR // 100; n = len(y) // hop
    e = 20 * np.log10(np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9); pk = e.max()
    on = int(np.argmax(e > pk - 30)) / 100; hit = int(np.argmax(e)) / 100
    core = (np.where(e > pk - 15)[0][-1] + 1) / 100          # end of the words / the cry / the boom body
    body = (np.where(e > pk - 30)[0][-1] + 1) / 100          # end of the audible tail
    return on, hit, core, body


def loud(z):
    tmp = out + '.l.f32'; z.astype(np.float32).tofile(tmp)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af',
                        'apad=pad_dur=0.4,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(tmp)
    v = [float(l.split('M:')[1].split()[0]) for l in r.splitlines() if 'M:' in l and 'TARGET' in l]
    v = [a for a in v if a > -50]
    return float(np.percentile(v, 80)) if v else -20.0


mus = np.array(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', music, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                           capture_output=True).stdout, np.float32)).reshape(-1, 2)
N = len(mus); duck = np.zeros(N); fx = np.zeros((N, 2)); placed = []
for c in C['cues']:
    p = os.path.join(D, c['file']); kind = c.get('kind', 'voice'); sp = float(c.get('speed', 1.0))
    if sp > 1.25: print(f"!! {c['file']}: speed {sp} > 1.25, a voice will not be understood: use a shorter version")
    af = ['highpass=f=150'] if kind == 'voice' else []
    if sp != 1.0: af.append(f'atempo={sp}')
    y = pcm(p, ','.join(af) or None)
    on, hit, core, body = anatomy(y)
    al = c.get('align', 'hit' if kind == 'voice' else 'onset')
    if al == 'hit': anchor = hit
    elif al == 'onset': anchor = on
    elif al.startswith('word:'):
        w = al[5:].lower(); m = [q for q in A.get(c['file'], {}).get('words', []) if w in q[0].lower()]
        anchor = m[0][1] / sp if m else hit
        if not m: print(f"!! {c['file']}: word '{w}' not in anatomy.json, using the hit")
    else: anchor = float(al) / sp
    a = max(0, int((on - 0.01) * SR))
    if c.get('until') is not None:   # stop after the last word (from anatomy.json); refuses to cut inside a word
        ws = A.get(c['file'], {}).get('words', []); last = max([q[2] for q in ws if any(ch.isalpha() for ch in q[0])], default=0) / sp
        u = max(float(c['until']) / sp, last + 0.05)
        if u > float(c['until']) / sp: print(f"!! {c['file']}: 'until' would cut a word, kept up to {u:.2f}s")
        core, body = min(core, u), min(body, u + 0.25)
    end = body if c.get('tail') is None else max(core, min(body, core + float(c['tail'])))   # only the tail can go
    z = y[a:int(end * SR) + 1].copy()
    fi = int(0.004 * SR); z[:fi] *= np.linspace(0, 1, fi)
    fo = min(len(z) // 3, int((0.25 if end < body else 0.05) * SR))
    w = int(0.05 * SR); rms = lambda q: np.sqrt((q ** 2).mean()) + 1e-9
    loudest = max(rms(z[i:i + w]) for i in range(0, max(1, len(z) - w), w))
    if end >= body and len(z) > 4 * w and 20 * np.log10(rms(z[-w:]) / loudest) > -15:   # the file itself stops while still loud
        if c.get('until') is not None:   # stopped on purpose after its last word: a normal 0.25 s fade
            fo = int(min(0.25, len(z) / SR * 0.45) * SR)
        elif kind == 'voice':   # a voice that stops loud was cut mid-word by whoever uploaded it: a fade would eat the last syllable
            fo = int(0.03 * SR)
            print(f"!! {c['file']}: the voice stops while still loud, the file was probably cut inside its last word. "
                  f"Listen to the end, and take the line from a longer version of the same meme")
        else:
            fo = int(min(0.6, len(z) / SR * 0.45) * SR)
            print(f"!! {c['file']}: the file ends abruptly, fading its last {fo / SR:.2f}s")
    z[-fo:] *= np.linspace(1, 0, fo) ** 2
    g = MUSIC_LUFS + TARGET[kind] - loud(z[:max(int(0.1 * SR), int((core - on + 0.02) * SR))]) + c.get('gain', 0)
    z *= 10 ** (g / 20)
    s0 = int(round((c['t'] - FRAME - (anchor - a / SR)) * SR))
    if s0 < 0: z = z[-s0:]; s0 = 0
    e0 = min(N, s0 + len(z)); fx[s0:e0] += z[:e0 - s0, None]
    cs_t, ce_t = s0 / SR + (on - a / SR), s0 / SR + (core - a / SR)
    if kind in ('voice', 'impact'):
        for q in placed:
            if cs_t < q[2] and q[1] < ce_t:
                print(f"!! {c['file']} core {cs_t:.2f}-{ce_t:.2f}s overlaps {q[3]} ({q[1]:.2f}-{q[2]:.2f}s)")
        placed.append((kind, cs_t, ce_t, c['file']))
    d = DUCK[kind]
    if d:
        r1, r2 = int(0.03 * SR), int(0.25 * SR); cs, ce = int(cs_t * SR), min(N, int(ce_t * SR))
        env = np.zeros(N); a1 = max(0, cs - r1); env[a1:cs] = np.linspace(0, 1, cs - a1); env[cs:ce] = 1
        e2 = min(N, ce + r2); env[ce:e2] = np.linspace(1, 0, e2 - ce); duck = np.minimum(duck, d * env)
    print(f"{c['t']:6.2f}s {c['file']:30s} {kind:6s} x{sp:<4} punch={al:10s} core {cs_t:5.2f}→{ce_t:5.2f}  ends {e0 / SR:5.2f}  gain {g:+5.1f} dB")

mix = mus * (10 ** (duck / 20))[:, None] + fx
tmp = out + '.raw.f32'; mix.astype(np.float32).tofile(tmp)
r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
I = float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp, '-af',
                f'volume={-14 - I:.2f}dB,alimiter=limit=0.89:attack=2:release=60:level=false', out], check=True)
os.remove(tmp)
if video:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', out, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', sys.argv[5]], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('mix:', ' '.join(l.strip() for l in r.splitlines()[-12:] if 'I:' in l or 'Peak:' in l))
