#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)

Finds the beat grid of 15 seconds of the user's own song so every cut of the story lands on a beat.
The audio is only read to measure timing; it is never written into the story.

usage: python3 beat_grid.py song.mp3 --start 39 -o wrap/timing.json [--duration 15] [--drop 4.3] [--bpm 112]
Output: bpm, beat period, every beat time (0..duration), the drop (where the bass comes in),
strong beats (bar downbeats from the drop), and a waveform+grid PNG to check by eye.
"""
import argparse, json, os, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('audio'); ap.add_argument('--start', type=float, default=0.0)
ap.add_argument('--duration', type=float, default=15.0)
ap.add_argument('--drop', type=float, help='force the drop time (seconds inside the clip)')
ap.add_argument('--bpm', type=float, help='force the tempo if the detected one is wrong (half/double)')
ap.add_argument('-o', '--out', required=True)
a = ap.parse_args()
SR, FPS = 22050, 200
D = a.duration

def load(af=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a.start), '-t', str(D), '-i', a.audio, '-ac', '1', '-ar', str(SR)]
    if af: cmd += ['-af', af]
    raw = subprocess.run(cmd + ['-f', 'f32le', '-'], capture_output=True).stdout
    if not raw: sys.exit('ffmpeg could not read the audio')
    return np.frombuffer(raw, np.float32)

def env_lin(y):
    hop = SR // FPS; n = len(y) // hop
    return np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1))
def env_db(y):
    return 20 * np.log10(env_lin(y) + 1e-6)

yb = load('lowpass=f=100')
full, bass = env_db(load()), env_db(yb)
kick = env_lin(yb); on_b = np.maximum(0, np.diff(kick)); on_b /= on_b.max() + 1e-9   # kick-drum attacks
hf = env_lin(load('highpass=f=3000')); on_f = np.maximum(0, np.diff(hf)); on_f /= on_f.max() + 1e-9

# 1) drop: biggest jump of bass level (0.5 s after vs 0.5 s before), between 1.5 s and 10 s
if a.drop is not None:
    drop_t, jump = a.drop, None
else:
    sm = np.convolve(bass, np.ones(FPS // 5) / (FPS // 5), 'same'); jump, drop_t = -99, 4.0
    for i in range(int(1.5 * FPS), int(min(10, D - 2) * FPS)):
        j = sm[i:i + FPS // 2].mean() - sm[i - FPS // 2:i].mean()
        if j > jump: jump, drop_t = j, i / FPS
    if jump < 6: drop_t = 4.0  # no clear drop: start the energy part after ~4 s

# 2) tempo + phase on the kick drum after the drop (where the beat is steady)
seg0 = max(0.0, drop_t - 0.3)
def score(P, ph):
    ts = np.arange(ph, D - 0.05, P); ts = ts[ts >= seg0]
    idx = (ts * FPS).astype(int); idx = idx[idx < len(on_b)]   # the song may be shorter than --duration
    return on_b[idx].mean() + 0.3 * on_f[idx].mean() if len(idx) else 0
def fit(bpms, phase_step):
    best = None
    for bpm in bpms:
        P = 60 / bpm
        for ph in np.arange(0, P, phase_step):
            s = score(P, ph)
            if best is None or s > best[0]: best = (s, bpm, ph)
    return best
_, bpm, ph = fit(np.arange(a.bpm - 1, a.bpm + 1, 0.1) if a.bpm else np.arange(88, 160, 0.2), 0.01)  # most pop / hip-hop / dance tempos
_, bpm, ph = fit(np.arange(bpm - 0.4, bpm + 0.4, 0.02), 0.0025)
P = 60 / bpm
beats = [round(float(t), 3) for t in np.arange(ph, D - 0.01, P)]
drop_i = int(np.argmin([abs(b - drop_t) for b in beats]))
drop = beats[drop_i]
strong = [b for k, b in enumerate(beats) if k >= drop_i and (k - drop_i) % 8 == 0]

timing = {'bpm': round(float(bpm), 2), 'P': round(float(P), 4), 'duration': D, 'beats': beats, 'drop': drop,
          'drop_index': drop_i, 'strong': strong, 'drop_jump_db': None if jump is None else round(float(jump), 1),
          'source_start': a.start}
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
json.dump(timing, open(a.out, 'w'), indent=1)
print(json.dumps({k: v for k, v in timing.items() if k != 'beats'}, indent=1))
print(f'{len(beats)} beats; {drop_i} before the drop')

# 3) picture to check by eye: waveform + beats (grey), drop and bar downbeats (red)
png = os.path.splitext(a.out)[0] + '-grid.png'
lines = []
for k, b in enumerate(beats):
    x = int(b / D * 2000); red = b in strong
    lines.append(f"drawbox=x={x}:y=0:w={3 if red else 1}:h=240:color={'red' if red else 'gray'}@0.9:t=fill")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.start), '-t', str(D), '-i', a.audio, '-filter_complex',
                'showwavespic=s=2000x240:colors=white,' + ','.join(lines), '-frames:v', '1', png])
print('check:', png)
