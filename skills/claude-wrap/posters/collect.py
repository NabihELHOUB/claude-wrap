#!/usr/bin/env python3
"""Claude Wrap posters — by Nabih (github.com/NabihELHOUB/claude-wrap)

Reads, on this machine only, what every AI coding tool keeps about you and writes two files:
  data.json     numbers for the posters (tokens per AI, cost, projects, conversations, words, swear words…)
  prompts.json  your own messages, so Claude can pick quotes WITH you (private: never publish this file)

Sources (whatever is installed):
  Claude Code  ~/.claude*/projects/**/*.jsonl + Claude desktop agent sessions (usage per message, deduped by message id)
  Codex        ~/.codex/state_5.sqlite, table threads (tokens_used, first_user_message, cwd)
  Antigravity  ~/.gemini/antigravity/conversations/*.db, table gen_metadata (protobuf, field 1.4: 2 in, 5 cache, 3 out, 10 thinking)
  The whole year, not only 30 days: Claude Code deletes conversations older than 30 days unless "cleanupPeriodDays" is set,
  so we also read ~/.claude*/history.jsonl (every prompt you typed) and ~/.claude*/stats-cache.json (the /stats summary:
  tokens per model since your first session). Idea from feBittar/claude-wrapped and nateherkai/claude-wrapped (MIT).
  claude.ai / the Claude app: pass the data export (Settings > Privacy > Export data) with --chat export.zip.

Extra roast numbers (ideas from MPMyburgh/claude-code-wrapped, swulfen13/Claude-Wrapped, nateherkai/claude-wrapped):
  how many times you stopped Claude mid-answer, how many times it told you "you're absolutely right", the most Claudes
  you ran at once, your longest streak and longest session, your first prompt of the year, what the cache saved you,
  and a forecast of next year at your current pace.

usage: python3 collect.py -o wrap/posters [--lang fr|en] [--since 2026-01-01] [--chat claude-export.zip]
"""
import argparse, collections, glob, json, os, re, sqlite3, zipfile, datetime as dt
ap = argparse.ArgumentParser(); ap.add_argument('-o', '--out', required=True)
ap.add_argument('--lang', default='fr', choices=['fr', 'en']); ap.add_argument('--since'); ap.add_argument('--chat')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
H = os.path.expanduser('~'); SINCE = a.since or ''
SKIP = re.compile(r'scratch|/tmp|/private/|Application Support|/\.|/Library/|\.Trash', re.I)
def project(p):
    """Project = first two folders under home (~/Developer/app). Scratch and hidden folders are ignored."""
    if not p or SKIP.search(p) or not p.startswith(H + '/'): return None
    parts = p[len(H) + 1:].split('/')
    return '/'.join(parts[:2]).lower() if len(parts) >= 2 else None

# Opus-class API prices per million tokens, used for "this would have cost": edit if they change
PRICE = {'input': 4.0, 'cache_write': 5.0, 'cache_read': 0.20, 'output': 20.0}
def cost(i=0, cw=0, cr=0, o=0): return (i * PRICE['input'] + cw * PRICE['cache_write'] + cr * PRICE['cache_read'] + o * PRICE['output']) / 1e6

AI = {}; PROMPTS = []
# ---------- Claude Code (every Claude account on the Mac writes here)
files = []
for root in glob.glob(H + '/.claude*/projects') + glob.glob(H + '/Library/Application Support/Claude*/local-agent-mode-sessions'):
    files += glob.glob(root + '/**/*.jsonl', recursive=True)
usage = {}; P = collections.Counter(); sessions = set()
RIGHT = re.compile(r"you'?re (absolutely|totally|completely) right|tu as (tout à fait |parfaitement |entièrement |complètement )?raison|vous avez (tout à fait |parfaitement )?raison", re.I)
X = dict(interrupts=0, absolutely_right=0); STIMES = collections.defaultdict(list); UTIME = {}
def iso(ms): return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
for f in files:
    sub = '/subagents/' in f
    for line in open(f, errors='ignore'):
        try: d = json.loads(line)
        except Exception: continue
        ts = d.get('timestamp') or ''
        if SINCE and ts and ts < SINCE: continue
        m = d.get('message') or {}
        if d.get('type') == 'assistant' and m.get('usage'):
            usage[m.get('id') or d.get('uuid')] = m['usage']; UTIME[m.get('id') or d.get('uuid')] = ts
        if d.get('type') == 'assistant' and not sub and isinstance(m.get('content'), list):
            X['absolutely_right'] += sum(len(RIGHT.findall(b.get('text', ''))) for b in m['content'] if isinstance(b, dict) and b.get('type') == 'text')
        if ts and not sub and d.get('sessionId') and d.get('type') in ('user', 'assistant'): STIMES[d['sessionId']].append(ts)
        if d.get('type') == 'user' and '[Request interrupted by user' in json.dumps(m.get('content'))[:400]: X['interrupts'] += 1
        if d.get('type') == 'user' and not sub and not d.get('isMeta') and not d.get('isSidechain'):
            c = m.get('content'); t = c if isinstance(c, str) else None
            if isinstance(c, list):
                if any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c): continue
                t = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
            if t and not t.startswith('<') and 'Caveat' not in t[:30] and '[Request' not in t:
                PROMPTS.append([ts, 'Claude', t.strip()]); sessions.add(d.get('sessionId'))
                pr = project(d.get('cwd'))
                if pr: P[pr] += 1
U = collections.Counter()
for u in usage.values():
    for k in ('input_tokens', 'output_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'): U[k] += u.get(k) or 0
# history.jsonl keeps every prompt you typed, even after the transcripts are deleted (30 days by default)
for f in glob.glob(H + '/.claude*/history.jsonl'):
    for line in open(f, errors='ignore'):
        try: d = json.loads(line); t = (d.get('display') or '').strip(); ts = iso(int(d['timestamp']))
        except Exception: continue
        if not t or t.startswith('/') or (SINCE and ts < SINCE): continue
        PROMPTS.append([ts, 'Claude', t]); pr = project(d.get('project'))
        if pr: P[pr] += 1
# stats-cache.json = the /stats summary: tokens per model since the first session (it outlives the transcripts)
SC = collections.Counter(); sc_from = None
for f in glob.glob(H + '/.claude*/stats-cache.json'):
    try: c = json.load(open(f))
    except Exception: continue
    if SINCE:
        for x in c.get('dailyModelTokens') or []:
            if str(x.get('date', '')) >= SINCE[:10]: SC['total'] += sum(int(v or 0) for v in (x.get('tokensByModel') or {}).values())
    else:
        for u in (c.get('modelUsage') or {}).values():
            for k, kk in (('inputTokens', 'input_tokens'), ('outputTokens', 'output_tokens'), ('cacheReadInputTokens', 'cache_read_input_tokens'), ('cacheCreationInputTokens', 'cache_creation_input_tokens')):
                SC[kk] += int(u.get(k) or 0)
    sc_from = min(filter(None, [sc_from, c.get('firstSessionDate')]), default=None)
keep = [g for g in glob.glob(H + '/.claude*/settings.json') if (json.load(open(g)).get('cleanupPeriodDays') or 30) >= 365]
if not keep: print('!! Claude Code deletes conversations after 30 days. For next year\'s Wrapped, ask the user if Claude should put '
                   '"cleanupPeriodDays": 400 in ~/.claude/settings.json (history.jsonl and stats-cache.json still give this year\'s prompts and totals).')
if usage:
    AI['Claude'] = dict(tokens=sum(U.values()), conversations=len(sessions), projects=sorted(p for p, n in P.items() if n >= 5),
                        cost=cost(U['input_tokens'], U['cache_creation_input_tokens'], U['cache_read_input_tokens'], U['output_tokens']), detail=dict(U))
    scn = SC.get('total') or sum(SC.values())
    if scn > AI['Claude']['tokens']:   # the summary remembers more than the transcripts left on disk
        AI['Claude']['tokens'] = scn; AI['Claude']['source'] = 'stats-cache.json (/stats summary)'
        if not SC.get('total'):
            AI['Claude']['cost'] = cost(SC['input_tokens'], SC['cache_creation_input_tokens'], SC['cache_read_input_tokens'], SC['output_tokens']); U = SC
    X['cache_saved'] = round(U['cache_read_input_tokens'] * (PRICE['input'] - PRICE['cache_read']) / 1e6)
    # forecast: tokens of the last 30 days on disk, times 12
    last = sorted(t for t in UTIME.values() if t)[-1:] or ['']
    lim = (dt.datetime.fromisoformat(last[0][:19]) - dt.timedelta(days=30)).isoformat() if last[0] else ''
    t30 = sum(sum((u.get(k) or 0) for k in ('input_tokens', 'output_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
              for i, u in usage.items() if (UTIME.get(i) or '') >= lim)
    X['forecast_next_year_tokens'] = t30 * 12
# claude.ai / Claude app: the data export (zip, folder or conversations.json)
if a.chat:
    pth = a.chat; conv = None
    if pth.endswith('.zip'):
        z = zipfile.ZipFile(pth); n = next((x for x in z.namelist() if x.endswith('conversations.json')), None)
        conv = json.loads(z.read(n)) if n else None
    else:
        f = pth if pth.endswith('.json') else os.path.join(pth, 'conversations.json'); conv = json.load(open(f))
    if not conv: print('!! no conversations.json in', pth)
    else:
        nc = 0
        for cv in conv:
            msgs = cv.get('chat_messages') or cv.get('messages') or []; hit = False
            for m in msgs:
                who = str(m.get('sender') or m.get('role') or '').lower(); ts = m.get('created_at') or cv.get('created_at') or ''
                t = (m.get('text') or '').strip() or ' '.join(b.get('text', '') for b in m.get('content') or [] if isinstance(b, dict))
                if SINCE and ts < SINCE: continue
                if who in ('human', 'user') and t: PROMPTS.append([ts, 'Claude.ai', t.strip()]); hit = True
                elif who == 'assistant': X['absolutely_right'] += len(RIGHT.findall(t))
            nc += hit
        AI['Claude.ai'] = dict(tokens=0, conversations=nc, projects=[], cost=0, note='the export has no token counts')
# ---------- Codex
db = H + '/.codex/state_5.sqlite'
if os.path.exists(db):
    rows = sqlite3.connect(db).execute('select tokens_used, first_user_message, cwd, created_at from threads').fetchall()
    rows = [r for r in rows if not SINCE or dt.datetime.fromtimestamp(r[3]).isoformat() >= SINCE]
    tok = sum(r[0] or 0 for r in rows)
    for r in rows:
        if r[1]: PROMPTS.append([dt.datetime.fromtimestamp(r[3]).isoformat(), 'Codex', r[1].strip()])
    # threads only keep the total: assume ~90 % cached input, 8 % fresh input, 2 % output (typical agent sessions)
    AI['Codex'] = dict(tokens=tok, conversations=len(rows), projects=sorted({p for p in (project(r[2]) for r in rows) if p}),
                       cost=cost(tok * .08, 0, tok * .90, tok * .02))
# ---------- Antigravity (Gemini)
def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 0x7f) << s; s += 7
        if c < 0x80: return r, i
def fields(b):
    i, out = 0, []
    while i < len(b):
        k, i = varint(b, i); f, w = k >> 3, k & 7
        if w == 0: v, i = varint(b, i)
        elif w == 1: v = b[i:i + 8]; i += 8
        elif w == 5: v = b[i:i + 4]; i += 4
        elif w == 2: n, i = varint(b, i); v = b[i:i + n]; i += n
        else: raise ValueError
        out.append((f, v))
    return out
dbs = glob.glob(H + '/.gemini/antigravity/conversations/*.db')
if dbs:
    T = collections.Counter(); conv = 0
    for f in dbs:
        try: rows = sqlite3.connect(f).execute('select data from gen_metadata').fetchall()
        except Exception: continue
        conv += 1
        for (blob,) in rows:
            try:
                for f1, v1 in fields(blob):
                    if f1 != 1 or not isinstance(v1, bytes): continue
                    for f2, v2 in fields(v1):
                        if f2 != 4 or not isinstance(v2, bytes): continue
                        for f3, v3 in fields(v2):
                            if isinstance(v3, int) and f3 in (2, 3, 5, 10): T[f3] += v3
            except Exception: pass
    AI['Antigravity'] = dict(tokens=sum(T.values()), conversations=conv, projects=[],
                             cost=cost(T[2], 0, T[5], T[3] + T[10]), detail={'input': T[2], 'cache': T[5], 'output': T[3], 'thinking': T[10]})

# ---------- your messages: dedupe, drop the long context summaries Claude writes itself (they quote you and double count)
BOT = re.compile(r'tools-used-before-summary|Primary Request|summary below|Key Technical|<pasted_content|This session is being continued', re.I)
seen, MSG = set(), []
for ts, who, t in sorted(PROMPTS):
    if t in seen or BOT.search(t): continue
    seen.add(t); MSG.append([ts, who, t])
json.dump(MSG, open(os.path.join(a.out, 'prompts.json'), 'w'), ensure_ascii=False)

W = r"(?<![\wàâçéèêëîïôûùüÿœ])"; E = r"(?![\wàâçéèêëîïôûùüÿœ])"
LISTS = {
 'fr': dict(fill=['bah', 'gros', 'du coup', 'genre', 'continue', 'vas-y', 'fais tout', 'reprends', 'frère', 'wesh', 'en fait', 'enfin bref', 'tu vois', 'voilà', 'quoi'],
            swear=['putain', 'merde', 'chiant', 'couilles', 'ta gueule', 'bordel', 'con', 'connard', 'enculé', 'fils de pute', 'pute', 'salope', 'nique', 'batard', 'chier', 'fdp', 'ntm', 'zebi'],
            insult=['clochard', 'imbécile', 'idiot', 'débile', 'abruti', 'flemmard', 'nul', 'bouffon', 'clown', 'incapable', 'mongol', 'teubé', 'crétin', 'enculé', 'fils de pute', "t'es con"],
            thanks=['merci', 'stp', "s'il te plaît", 'svp']),
 'en': dict(fill=['like', 'just', 'basically', 'actually', 'bro', 'dude', 'okay so', 'continue', 'go ahead', 'do it all'],
            swear=['fuck', 'fucking', 'shit', 'damn', 'bullshit', 'crap', 'wtf', 'hell', 'ass', 'bitch'],
            insult=['idiot', 'stupid', 'dumb', 'useless', 'lazy', 'moron', 'clown', 'trash', 'garbage', 'dumbass'],
            thanks=['thanks', 'thank you', 'please', 'pls'])}[a.lang]
def count(words):
    c = collections.Counter()
    for w in words:
        r = re.compile(W + re.escape(w) + E, re.I)
        c[w] = sum(len(r.findall(t)) for _, _, t in MSG)
    return [[w, n] for w, n in c.most_common() if n]
swear_re = re.compile(W + '(' + '|'.join(map(re.escape, LISTS['swear'] + LISTS['insult'])) + ')' + E, re.I)
days = collections.defaultdict(lambda: [0, 0, 0]); hours = [0] * 24
for ts, who, t in MSG:
    if not ts: continue
    d = days[ts[:10]]; d[0] += 1; d[1] += len(swear_re.findall(t))
    d[2] += sum(len(re.findall(W + re.escape(w) + E, t, re.I)) for w in LISTS['thanks'])
    try: hours[int(ts[11:13])] += 1
    except Exception: pass
worst = max(days.items(), key=lambda kv: kv[1][1]) if days else None
# quote candidates: short sentences of yours with a swear word or an insult (Claude shows them to you, you pick)
quotes = []
for ts, who, t in MSG:
    for s in re.split(r'(?<=[.!?…])\s+', t):
        if 12 < len(s) < 90 and swear_re.search(s): quotes.append([ts[:10], who, s.strip()])
# typo candidates: very short messages, many words a dictionary would not know (Claude reads them with you)
typos = [[ts[:10], who, t] for ts, who, t in MSG if 8 < len(t) < 60 and not re.search(r'https?://|/', t)]
# streak, longest session, most Claudes at once (a session runs while its events are < 5 min apart)
def T(ts):
    try: return dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()
    except Exception: return None
dd = sorted({ts[:10] for ts, _, _ in MSG if ts}); streak = run = 0; prev = None
for d_ in dd:
    cur = dt.date.fromisoformat(d_); run = run + 1 if prev and (cur - prev).days == 1 else 1; streak = max(streak, run); prev = cur
edges, longest = [], 0
for sid, tl in STIMES.items():
    tl = sorted(filter(None, map(T, tl)))
    if not tl: continue
    act = sum(min(b - a_, 900) for a_, b in zip(tl, tl[1:])); longest = max(longest, act)
    st = tl[0]
    for i in range(len(tl)):
        if i == len(tl) - 1 or tl[i + 1] - tl[i] > 300: edges += [(st, 1), (tl[i] + 1, -1)]; st = tl[i + 1] if i < len(tl) - 1 else None
run = most = 0; most_at = None
for t_, k in sorted(edges):
    run += k
    if run > most: most, most_at = run, t_
first = next(([ts[:10], who, t[:160]] for ts, who, t in MSG if ts), None)
X.update(active_days=len(dd), longest_streak_days=streak, longest_session_hours=round(longest / 3600, 1),
         most_claudes_at_once=most, most_claudes_day=dt.datetime.fromtimestamp(most_at).strftime('%Y-%m-%d') if most_at else None)
all_projects = sorted(set().union(*[set(v['projects']) for v in AI.values()])) if AI else []
data = dict(lang=a.lang, since=SINCE or None, ai={k: {x: y for x, y in v.items() if x != 'projects'} | {'projects': len(v['projects'])} for k, v in AI.items()},
            total_tokens=sum(v['tokens'] for v in AI.values()), total_cost=round(sum(v['cost'] for v in AI.values())),
            projects=len(all_projects), conversations=sum(v['conversations'] for v in AI.values()), messages=len(MSG),
            fillers=count(LISTS['fill'])[:8], swear=count(LISTS['swear'])[:8], insults=count(LISTS['insult'])[:8],
            swear_total=sum(n for _, n in count(LISTS['swear'] + LISTS['insult'])), thanks=count(LISTS['thanks']),
            peak_hour=max(range(24), key=lambda h: hours[h]),
            worst_day=dict(date=worst[0], messages=worst[1][0], swear=worst[1][1], thanks=worst[1][2]) if worst else None,
            extra=X, calendar={d: v[:2] for d, v in sorted(days.items())})   # per day: [messages, swear words] (the city and the patience curve)
json.dump(data, open(os.path.join(a.out, 'data.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(dict(first_prompt=first, quotes=quotes[:400], typos=typos[:600], projects=all_projects), open(os.path.join(a.out, 'candidates.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(data, ensure_ascii=False, indent=1))
print(f"\n{len(quotes)} quote candidates and {len(typos)} short messages in candidates.json (private: read them with the user, never publish).")
