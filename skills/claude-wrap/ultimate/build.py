#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)

The ULTIMATE cut (~60 s, the version of Nabih's own video): builds the page from the user's own numbers.

usage:
  python3 ultimate/build.py --data wrap/posters/data.json --timing wrap/timing60.json --texts wrap/ultimate-texts.json \
                            --images wrap/img --out wrap/ultimate [--song song.mp3] [--lang fr|en]

  --data    from posters/collect.py (tokens per AI, swear words, calendar, extra roast numbers)
  --timing  from scripts/beat_grid.py with --duration 60 (the drop lands on beat 8)
  --texts   the words of the story. Start from examples/ultimate-texts.json (Nabih's French cut): every line that
            comes from the numbers is rewritten here automatically; the rest (quotes, worst prompt, twin, typos,
            project names…) Claude writes WITH the user. Any line still equal to Nabih's is listed at the end.
  --cues    optional: examples/cues-ultimate.json (Nabih's sound cut, in beats) after swapping the sounds -> out/cues.json
  --images  the user's pictures, one file per slot (see SLOTS below; png, jpg or webp). A missing slot is simply not drawn.
Then:  MB=4 node scripts/render.mjs wrap/ultimate video wrap/ultimate.mp4 30
       bash scripts/finish.sh wrap/ultimate.mp4 wrap/ultimate wrap/claude-wrap-ultimate
"""
import argparse, datetime as dt, json, os, shutil, subprocess

SLOTS = {   # file name in --images (png) -> what to put there
    'claude': 'app icon (posters/logos.sh)', 'codex': 'app icon', 'antigravity': 'app icon',
    'billets-s': 'cut-out of a stack of bank notes (falls in 3D on the tokens card)',
    'profil-s': 'cut-out of someone yelling (swear-words card and spoiler)',
    'singe-s': 'cut-out for the insults card (Nabih: a monkey)',
    'landorly-s': 'cut-out for the spelling-age card', 'cri-s': 'cut-out screaming, "ready?" card',
    'napoleon-s': 'dictator portrait for the bossy club', 'megaphone-s': 'cut-out with a megaphone',
    'tony': 'the twin meme image (Nabih: Iron Man)', 's03b-grosmots': 'one of the user\'s posters (3D outro)',
    's08-jumeau': 'another poster', 's04-age': 'another poster',
    'm-bescherelle': 'meme (spelling)', 'm-ribery': 'meme (spelling)', 'm-putain': 'meme (swear words)',
    'm-6euros': 'meme (money)', 'm-galaxy': 'meme (worst prompt)', 'm-zuck': 'meme (what you yell)',
    'm-forsure': 'meme (yes-man: "you\'re right")', 'm-wazo': 'meme (spare)'}
FR = dict(months='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(),
          short='JFMAMJJASOND', bn=' Md', mn=' M', dec=',', ai='IA', times='fois', msgs='messages', msg='message')
EN = dict(months='January February March April May June July August September October November December'.split(),
          short='JFMAMJJASOND', bn=' B', mn=' M', dec='.', ai='AIs', times='times', msgs='messages', msg='message')

ap = argparse.ArgumentParser()
for k in ('data', 'timing', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--texts'); ap.add_argument('--cues'); ap.add_argument('--images'); ap.add_argument('--song'); ap.add_argument('--lang', default='fr', choices=['fr', 'en'])
a = ap.parse_args(); L = FR if a.lang == 'fr' else EN
here = os.path.dirname(os.path.abspath(__file__)); skill = os.path.dirname(here)
data, timing = json.load(open(a.data)), json.load(open(a.timing))
example = json.load(open(os.path.join(skill, 'examples', 'ultimate-texts.json')))
t = dict(example); t.update(json.load(open(a.texts)) if a.texts else {})

def num(n, d=0):   # 27703 -> "27 703" (fr) / "27,703" (en)
    s = f'{n:,.{d}f}'
    return s.replace(',', ' ').replace('.', ',') if a.lang == 'fr' else s
def big(n):        # 8.2e9 -> (8.2, " Md")
    return (n / 1e9, L['bn']) if n >= 1e9 else (n / 1e6, L['mn'])

# ---------- everything that comes from the numbers
tot = data.get('total_tokens', 0); v, unit = big(tot); X = data.get('extra', {})
year = (data.get('since') or str(dt.date.today().year))[:4]
PERSONAL = ['7 ans', 'en orthographe', 'VoxFlow', 'Jerry', '« unterent », « telecharcher »…', '« vas sur unterent', 'debrouille toi »',
            '« Ta gueule,', 'ta gueule,', 'ta gueule. »', 'Empereur du « fais tout »', 'Iron Man', 'Claude', 'make', 'no', 'mistake']
auto = {'2026': year, 'Ma patience en 2026': f'Ma patience en {year}' if a.lang == 'fr' else f'My patience in {year}', 'CLAUDE WRAPPED 2026': f'CLAUDE WRAPPED {year}', ' Md': unit, '.': L['dec'],
        '180': str(data.get('swear_total', 0)), '3 286 $': f"{num(data.get('total_cost', 0))} $",
        '≈ 5 700 fois tous les Harry Potter': (f"≈ {num(tot / 1.44e6)} fois tous les Harry Potter" if a.lang == 'fr'
                                               else f"≈ {num(tot / 1.44e6)} times every Harry Potter book")}
q = lambda x: f"{num(x[0], 1 if x[0] < 10 else 0)}{x[1]}"
auto.update({'8 milliards': q(big(tot)), '900 millions': q(big(tot / 9)), '80 millions': q(big(tot / 100))})
ais = sorted(data.get('ai', {}).items(), key=lambda kv: -kv[1].get('tokens', 0))
auto['Claude · Codex · Antigravity'] = ' · '.join(k for k, _ in ais[:3]); auto['3 IA'] = f"{len(ais)} {L['ai']}"
sw = [w for w, _ in data.get('swear', [])]; ins = [w for w, _ in data.get('insults', [])]; fill = [w for w, _ in data.get('fillers', [])]
for i, k in enumerate(['putain', 'merde', 'chiant', 'couilles', 'ta gueule']):
    if i < len(sw): auto[k] = sw[i]
if ins: auto['Clochard'] = ins[0].capitalize()
for i, k in enumerate(['Imbécile', 'Flemmard', 'Fils de pute']):
    if i + 1 < len(ins): auto[k] = ins[i + 1].capitalize()
for i, k in enumerate(['bah', 'gros']):
    if i < len(fill): auto[k] = fill[i]
if 'absolutely_right' in X: auto['35 fois'] = f"{X['absolutely_right']} {L['times']}"
if 'most_claudes_at_once' in X: auto['5 Claude'] = f"{X['most_claudes_at_once']} Claude"
if 'longest_session_hours' in X:
    auto['Session record : 29 h d’affilée'] = (f"Session record : {num(X['longest_session_hours'])} h d’affilée" if a.lang == 'fr'
                                              else f"Longest session: {num(X['longest_session_hours'])} h straight")
# receipt
thanks = dict(data.get('thanks', [])).get('merci' if a.lang == 'fr' else 'thanks', 0)
rec = [['PROMPTS', num(data.get('messages', 0))], ['CONVERSATIONS', num(data.get('conversations', 0))],
       ['GROS MOTS' if a.lang == 'fr' else 'SWEAR WORDS', num(data.get('swear_total', 0))],
       ['« MERCI »' if a.lang == 'fr' else '"THANKS"', num(thanks)],
       ['« TU AS RAISON »' if a.lang == 'fr' else '"YOU\'RE RIGHT"', num(X.get('absolutely_right', 0))],
       ['CLAUDE À LA FOIS' if a.lang == 'fr' else 'CLAUDES AT ONCE', num(X.get('most_claudes_at_once', 0))],
       ['CACHE ÉCONOMISÉ' if a.lang == 'fr' else 'CACHE SAVED', f"{num(X.get('cache_saved', 0))} $"]]
# podium: 2nd, 1st, 3rd
top = [(k, d.get('tokens', 0)) for k, d in ais[:3]]; s3 = sum(n for _, n in top) or 1
pod = [dict(name=k, pct=round(100 * n / s3), key=k.lower()) for k, n in top]
pod = [pod[1], pod[0], pod[2]] if len(pod) == 3 else pod
# calendar: Jan 1 -> last active day of the year, per day [messages, swear words]
cal = data.get('calendar', {}); d0 = dt.date(int(year), 1, 1)
last = max([dt.date.fromisoformat(d) for d in cal if d.startswith(year)] or [d0])
days = [(d0 + dt.timedelta(i)).isoformat() for i in range((last - d0).days + 1)]
msg = [cal.get(d, [0, 0])[0] for d in days]; swd = [cal.get(d, [0, 0])[1] for d in days]
swweek = [sum(swd[i:i + 7]) for i in range(0, len(swd), 7)] or [0]
mo = [0] * 12
for d, m in zip(days, msg): mo[int(d[5:7]) - 1] += m
best = max(range(12), key=lambda i: mo[i]); first = next((i for i in range(12) if mo[i] >= mo[best] * 0.1), best)
rd = max(range(len(msg)), key=lambda i: msg[i]) if msg else 0
auto.update({'Novembre': L['months'][best].capitalize(), 'JFMAMJJASOND': L['short'],
             '812 messages en un mois': f"{num(mo[best])} messages en un mois" if a.lang == 'fr' else f"{num(mo[best])} messages in one month",
             '117 gros mots en 7 jours': f"{max(swweek)} gros mots en 7 jours" if a.lang == 'fr' else f"{max(swweek)} swear words in 7 days",
             'record : 5 nov., 124 messages': (f"record : {int(days[rd][8:])} {'janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.'.split()[int(days[rd][5:7]) - 1]}, {msg[rd]} messages" if a.lang == 'fr'
                                               else f"record: {L['months'][int(days[rd][5:7]) - 1][:3]} {int(days[rd][8:])}, {msg[rd]} messages")})
if first > 0:
    n0 = sum(mo[:first]); w = L['msgs'] if n0 != 1 else L['msg']
    auto['janvier → août : 1 seul message'] = (f"{L['months'][0]} → {L['months'][first - 1]} : {n0} {w}" if a.lang == 'fr'
                                              else f"{L['months'][0]} → {L['months'][first - 1]}: {n0} {w}")
t.update({k: v for k, v in auto.items() if not (a.texts and k in json.load(open(a.texts)))})   # the user's own texts win

P = timing['P']; U = dict(beat=P, beat_offset=round(timing['drop'] - 8 * P, 4), t=t, receipt=rec, podium=pod,
                          n=dict(tokens=round(v, 1)), calendar=dict(msg=msg, swweek=swweek))
# ---------- the page
os.makedirs(a.out, exist_ok=True)
shutil.copy(os.path.join(here, 'story.html'), os.path.join(a.out, 'story.html'))
fonts = os.path.join(skill, 'template', 'fonts')
if not os.path.exists(os.path.join(fonts, 'archivo.woff2')): raise SystemExit('Fonts missing: run scripts/setup.sh first')
shutil.copytree(fonts, os.path.join(a.out, 'fonts'), dirs_exist_ok=True)
nm = os.path.join(skill, 'scripts', 'node_modules')
if not os.path.exists(os.path.join(nm, 'three')): raise SystemExit('three.js missing: run scripts/setup.sh first')
link = os.path.join(a.out, 'node_modules')
if not os.path.exists(link): os.symlink(nm, link)
os.makedirs(os.path.join(a.out, 'img'), exist_ok=True); missing = []
for k in SLOTS:
    src = next((os.path.join(a.images, k + e) for e in ('.png', '.jpg', '.jpeg', '.webp')
                if a.images and os.path.exists(os.path.join(a.images, k + e))), None)
    if src: shutil.copy(src, os.path.join(a.out, 'img', k + '.png'))   # the browser reads the real format, whatever the name
    else: missing.append(k)
if a.song:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(timing.get('source_start', 0)), '-t', str(round(timing['drop'] - 8 * P + 112 * P, 2)),
                    '-i', a.song, '-c:a', 'pcm_s16le', os.path.join(a.out, 'preview.wav')], check=True)
    U['preview'] = 'preview.wav'
if a.cues:   # sound cues written in beats (examples/cues-ultimate.json) -> seconds on this song
    cz = json.load(open(a.cues)); B = lambda n: round(P * n + U['beat_offset'], 3)
    cz['cues'] = [dict({k: v for k, v in c.items() if k != 'beat'}, t=B(c['beat'])) if 'beat' in c else c for c in cz['cues']]
    json.dump(cz, open(os.path.join(a.out, 'cues.json'), 'w'), ensure_ascii=False, indent=1)
    print('sound cues in seconds:', os.path.join(a.out, 'cues.json'), '(sfx_dir is relative to that file)')
open(os.path.join(a.out, 'u-data.js'), 'w').write('window.UDATA=' + json.dumps(U, ensure_ascii=False) + ';\n')
print('page ready:', os.path.join(a.out, 'story.html'), f'· {round(112 * P + U["beat_offset"], 1)} s')
if missing: print('pictures not given (those slots stay empty):', ', '.join(missing))
same = [k for k in PERSONAL if t.get(k) == example.get(k)]
if same: print("!! still Nabih's own story (his age in spelling, his projects, his worst prompt, his twin, the screen 'Claude make no mistake'):"
               "\n   rewrite these keys with the user in --texts:", ' | '.join(same))
if a.lang == 'en' and t.get('Mon podium') == example['Mon podium']:
    print("!! --lang en: translate the labels too (copy examples/ultimate-texts.json, keep the keys, put English values)")
