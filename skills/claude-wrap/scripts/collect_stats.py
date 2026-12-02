#!/usr/bin/env python3
"""Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)

Reads the local Claude Code transcripts (~/.claude/projects/**/*.jsonl) and writes
the numbers a Claude Wrap story needs into a JSON file. Everything stays on the machine:
no network, nothing uploaded. Only counts and a few project names end up in the file.

usage: python3 collect_stats.py -o wrap/data.json [--name Alex] [--lang fr|en]
                               [--since 2026-01-01] [--until 2026-12-31] [--root ~/.claude/projects]
"""
import argparse, collections, datetime as dt, glob, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument('-o', '--out', required=True)
ap.add_argument('--name', default='')
ap.add_argument('--lang', default='fr', choices=['fr', 'en'])
ap.add_argument('--since'); ap.add_argument('--until')
ap.add_argument('--root', default=os.path.expanduser('~/.claude/projects'))
a = ap.parse_args()
since = dt.date.fromisoformat(a.since) if a.since else None
until = dt.date.fromisoformat(a.until) if a.until else None

STOP = set("""le la les de des du un une et à a en pour que qui dans sur pas je tu il on ce ça est fait faire moi mon ma mes tout tous
avec plus par se sa son au aux ne si ou mais comme y elle nous vous ils sont c'est j'ai veux peux dois être bien aussi quand où donc alors
veut ai as très même faut va vas suis cette ces leur leurs fais the to and of you it is this that be in for on with as at by an are or if
from can not have has what so do it's i'm my me we our your use using file files code please need want make just""".split())
CASUAL = {'fr': ['fais', 'quoi', 'genre', 'truc', 'voilà', 'bref', 'vas-y', 'ouais', 'enfin', 'merci', 'stp', 'grave', 'franchement'],
          'en': ['fix', 'just', 'like', 'actually', 'basically', 'okay', 'cool', 'thanks', 'please', 'awesome', 'nice', 'wait']}
SKIP_PROJECT = re.compile(r'scratch|/tmp|/private/|Application Support|\.claude', re.I)

msgs_by_day = collections.Counter(); hours = [0] * 24; weekdays = [0] * 7
proj = collections.Counter(); models = collections.Counter(); tools = collections.Counter(); words = collections.Counter()
out_tokens = 0; lines = 0; files = set(); stamps = []; sessions = set(); prompt_chars = []

def day_ok(d):
    return (not since or d >= since) and (not until or d <= until)

paths = glob.glob(os.path.join(a.root, '**', '*.jsonl'), recursive=True)
if not paths:
    sys.exit(f'No transcripts found under {a.root}')
for f in paths:
    sub = '/subagents/' in f
    with open(f, errors='ignore') as fh:
        for line in fh:
            try: d = json.loads(line)
            except Exception: continue
            ts = d.get('timestamp'); t = None
            if ts:
                try: t = dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone()
                except Exception: t = None
            if t and not day_ok(t.date()): continue
            if t and not sub: stamps.append(t)
            m = d.get('message') or {}
            if d.get('type') == 'user' and not sub and not d.get('isMeta') and not d.get('isSidechain'):
                c = m.get('content'); txt = c if isinstance(c, str) else None
                if isinstance(c, list):
                    if any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c): txt = None
                    else: txt = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text') or None
                if not txt or txt.startswith('<') or 'Caveat:' in txt[:30] or '[Request interrupted' in txt: continue
                if not t: continue
                msgs_by_day[t.date()] += 1; hours[t.hour] += 1; weekdays[t.weekday()] += 1
                prompt_chars.append(len(txt)); sessions.add(d.get('sessionId'))
                cwd = d.get('cwd') or ''
                if cwd and not SKIP_PROJECT.search(cwd) and cwd.rstrip('/') != os.path.expanduser('~'):
                    proj[os.path.basename(cwd.rstrip('/'))] += 1
                for w in re.findall(r"[a-zàâçéèêëîïôûùüÿœ'-]{3,}", txt.lower()):
                    if w not in STOP: words[w] += 1
            if d.get('type') == 'assistant':
                mo = m.get('model')
                if mo and not mo.startswith('<'): models[mo] += 1
                out_tokens += (m.get('usage') or {}).get('output_tokens') or 0
                for c in m.get('content') or []:
                    if isinstance(c, dict) and c.get('type') == 'tool_use':
                        n = c.get('name', ''); tools[n] += 1; i = c.get('input') or {}
                        if n in ('Write', 'Edit', 'MultiEdit'):
                            if i.get('file_path'): files.add(i['file_path'])
                            s = i.get('content') or i.get('new_string') or ''
                            lines += s.count('\n') + 1 if s else 0

if not msgs_by_day:
    sys.exit('No messages in that period.')
# active time: gaps shorter than 15 min between events
stamps.sort()
gaps = ((b - a_).total_seconds() for a_, b in zip(stamps, stamps[1:]))
active = sum(g for g in gaps if g < 900)
d0, d1 = min(msgs_by_day), max(msgs_by_day)
days = [msgs_by_day.get(d0 + dt.timedelta(n), 0) for n in range((d1 - d0).days + 1)]
rec_day, rec_n = max(msgs_by_day.items(), key=lambda kv: kv[1])
total_models = sum(models.values()) or 1
top_model, top_count = (models.most_common(1) or [('claude', 1)])[0]

def model_label(mid):
    m = re.match(r'claude-([a-z]+)-(\d+)-(\d+)', mid)
    return f'{m.group(1).upper()} {m.group(2)}.{m.group(3)}' if m else mid.upper()

agents = tools.get('Agent', 0) + tools.get('Task', 0)
bash = tools.get('Bash', 0)
web = tools.get('WebSearch', 0) + tools.get('WebFetch', 0)
night = sum(hours[0:5]) / max(1, sum(hours))
casual = [w for w in CASUAL[a.lang] if words.get(w)]
casual.sort(key=lambda w: -words[w])
# profile archetype (two lines, big type)
P = {'fr': {'agents': ["CHEF", "D'ORCHESTRE"], 'night': ['OISEAU', 'DE NUIT'], 'build': ['BÂTISSEUR', 'EN SÉRIE'], 'explore': ['GRAND', 'EXPLORATEUR'], 'default': ['DUO', 'DE CHOC']},
     'en': {'agents': ['THE', 'CONDUCTOR'], 'night': ['NIGHT', 'OWL'], 'build': ['SERIAL', 'BUILDER'], 'explore': ['THE', 'EXPLORER'], 'default': ['POWER', 'DUO']}}[a.lang]
if agents >= 100: prof = P['agents']
elif night >= 0.2: prof = P['night']
elif len(files) >= 300: prof = P['build']
elif web >= 200: prof = P['explore']
else: prof = P['default']

data = {
    'name': a.name, 'lang': a.lang,
    'period': [d0.isoformat(), d1.isoformat()],
    'messages': sum(msgs_by_day.values()), 'active_hours': round(active / 3600), 'active_days': len(msgs_by_day),
    'sessions': len(sessions),
    'record_day': {'date': rec_day.isoformat(), 'count': rec_n},
    'days': days, 'hours': hours,
    'peak_hour': max(range(24), key=lambda h: hours[h]),
    'top_weekday': max(range(7), key=lambda i: weekdays[i]),
    'top_projects': [{'name': n, 'messages': c} for n, c in proj.most_common(5)],
    'lines_written': lines, 'files_touched': len(files), 'commands': bash, 'agents': agents, 'web': web,
    'output_tokens': out_tokens,
    'top_model': {'name': model_label(top_model), 'pct': round(100 * top_count / total_models)},
    'models': [{'name': model_label(k), 'pct': round(100 * v / total_models, 1)} for k, v in models.most_common(4)],
    'words': (casual + [w for w, _ in words.most_common(50) if w not in casual])[:2],
    'word_candidates': [w for w, _ in words.most_common(40)],
    'avg_prompt_chars': round(sum(prompt_chars) / max(1, len(prompt_chars))),
    'profile': prof,
}
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
json.dump(data, open(a.out, 'w'), ensure_ascii=False, indent=1)
show = {k: v for k, v in data.items() if k not in ('days', 'hours', 'word_candidates')}
print(json.dumps(show, ensure_ascii=False, indent=1))
print('word candidates:', ', '.join(data['word_candidates'][:25]))
