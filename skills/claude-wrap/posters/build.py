#!/usr/bin/env python3
"""Claude Wrap posters — by Nabih (github.com/NabihELHOUB/claude-wrap)

Builds a Spotify-Wrapped-style series of 1080x1920 story posters from posters.json (the texts and numbers Claude
wrote with the user, see examples/posters-example.json). One idea per screen, alternating cream and charcoal.
Photos (photos/*.png, already cut out and styled with stylise.py) and logos (logos/*.png from logos.sh) live next to posters.json.

usage: python3 build.py wrap/posters/posters.json      -> wrap/posters/NN-<screen>.html
       node shot.mjs wrap/posters                       -> the PNGs
"""
import json, os, shutil, sys, html
cfg_path = sys.argv[1]; D = os.path.dirname(os.path.abspath(cfg_path)); C = json.load(open(cfg_path))
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(D + '/fonts', exist_ok=True)
for f in ('archivo.woff2', 'serif-italic.woff2'):
    src = os.path.join(HERE, '..', 'template', 'fonts', f)
    if os.path.exists(src): shutil.copy(src, D + '/fonts/' + f)

CR, DK, INK, CO = '#F3EEE3', '#2A2928', '#141413', '#D97757'
GR, PU, RE, YE, BL = '#A4E03A', '#8C8CFF', '#E5483B', '#F2C230', '#3D5BFF'
e = lambda s: html.escape(str(s), quote=False)
QO, QC = ('«&nbsp;', '&nbsp;»') if C.get('lang', 'fr') == 'fr' else ('“', '”')
def q(s):  # quotes that never break away from their words
    return QO + e(s).replace(' ?', '&nbsp;?').replace(' !', '&nbsp;!').replace(' :', '&nbsp;:') + QC
CSS = f'''@font-face{{font-family:A;src:url(fonts/archivo.woff2) format('woff2');font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:S;src:url(fonts/serif-italic.woff2) format('woff2');font-style:italic}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1920px;font-family:A;overflow:hidden;position:relative}}
.bg{{position:absolute;inset:0}}
.wrap{{position:absolute;inset:0;display:flex;flex-direction:column;padding:120px 70px 0}}
.t{{font-weight:800;font-stretch:118%;font-size:50px;letter-spacing:-.01em;text-align:center}}
.huge{{font-weight:900;font-stretch:125%;text-align:center;line-height:.9;letter-spacing:-.03em;white-space:nowrap}}
.ctx{{font-size:36px;font-weight:500;text-align:center;line-height:1.3}}
.ctx b{{font-weight:800}}
.box{{display:inline-block;font-weight:900;font-stretch:122%;padding:2px 18px 8px;line-height:1.05;letter-spacing:-.02em}}
.lab{{display:inline-block;font-weight:800;font-stretch:118%;padding:4px 14px 7px;line-height:1.1}}
.foot{{position:absolute;left:0;right:0;bottom:0;padding:28px 60px 40px;display:flex;align-items:center;justify-content:space-between;font-weight:800;font-stretch:112%;font-size:26px;letter-spacing:.02em;z-index:5}}
  .foot span{{white-space:nowrap}}
.foot img{{width:56px;height:56px;margin-right:14px;vertical-align:middle;border-radius:12px}}
.wire{{fill:none;stroke-width:3;stroke-linecap:round}}
'''
CREDIT = C.get('credit', 'claude wrap · by Nabih'); URL = C.get('url', 'GITHUB.COM/NABIHELHOUB')
ALIAS = {'codex': ['codex', 'chatgpt'], 'antigravity': ['antigravity', 'gemini'], 'gemini': ['gemini', 'antigravity']}
def logo(name):
    for n in ALIAS.get(name, [name]):
        if os.path.exists(f'{D}/logos/{n}.png'): return f'logos/{n}.png'
    return ''
def ok(src): return bool(src) and os.path.exists(os.path.join(D, src))
def foot(fg, bg):
    l = logo('claude'); i = f'<img src="{l}">' if l else ''
    return f'<div class="foot" style="color:{fg};background:{bg}"><span>{i}{e(CREDIT)}</span><span>{e(URL)}</span></div>'
def arcs(cx, cy, rs, cols, w=34): return f'<g transform="translate({cx},{cy})" fill="none" stroke-width="{w}">' + ''.join(f'<circle r="{r}" stroke="{c}"/>' for r, c in zip(rs, cols)) + '</g>'
def stripes(x, y, rot, cols, h=600, w=60, gap=110): return f'<g transform="translate({x},{y}) rotate({rot})">' + ''.join(f'<rect x="{i*gap}" width="{w}" height="{h}" fill="{c}"/>' for i, c in enumerate(cols)) + '</g>'
def check(x, y, w, h, s=48, a=INK, b=CR): return f'<pattern id="ck{x}{y}" width="{2*s}" height="{2*s}" patternUnits="userSpaceOnUse" x="{x}" y="{y}"><rect width="{2*s}" height="{2*s}" fill="{b}"/><rect width="{s}" height="{s}" fill="{a}"/><rect x="{s}" y="{s}" width="{s}" height="{s}" fill="{a}"/></pattern><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#ck{x}{y})"/>'
W = lambda c, d: f'<path class="wire" stroke="{c}" d="{d}"/>'
def img(src, x, y, w, extra=''):
    if not src or not os.path.exists(os.path.join(D, src)): return ''
    return f'<img src="{src}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;{extra}">'
N = [0]
def page(name, bg, fg, svg, body):
    N[0] += 1; fn = f'{N[0]:02d}-{name}.html'
    open(os.path.join(D, fn), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="background:{bg};color:{fg}"><svg class="bg" width="1080" height="1920"><defs><filter id="warp" x="-10%" y="-30%" width="120%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.005 0.018" numOctaves="2" seed="11"/><feDisplacementMap in="SourceGraphic" scale="30" xChannelSelector="R" yChannelSelector="G"/></filter></defs>{svg}</svg><div class="wrap">{body}</div>{foot(fg, bg)}</body></html>')
    print(fn)

for s in C['screens']:
    k = s['type']; ph = s.get('photo')
    if k == 'intro':
        svg = arcs(540, -120, [330, 410, 490, 570, 650], [CR, DK, CR, DK, CR], w=46) + check(0, 1180, 1080, 96) + stripes(-200, 1330, -22, [CR, CO, CR, YE, CR], h=900, w=70, gap=130)
        svg += f'<g filter="url(#warp)"><text x="540" y="760" text-anchor="middle" font-family="A" font-weight="900" font-stretch="125%" font-size="330" fill="{CO}" letter-spacing="-10" textLength="980" lengthAdjust="spacingAndGlyphs">{e(s.get("year", 2026))}</text></g>' + W(CR, "M-20 880 C 200 820, 300 960, 520 900 S 900 800, 1100 860")
        page('intro', DK, CR, svg, f'<div style="height:800px"></div><div class="t" style="font-size:64px">{s["title"]}</div><div class="ctx" style="margin-top:22px;opacity:.85">{s.get("line", "")}</div>')
    elif k == 'big-number':  # one giant number: tokens, hours…
        col = s.get('color', CO)
        svg = check(-48, 1500, 1200, 96) + arcs(1140, 1880, [200, 260, 320, 380], [INK, col, INK, INK], w=30) + W(INK, "M-20 400 C 200 330, 380 470, 600 380 S 900 300, 1100 340")
        page(s.get('name', 'number'), CR, INK, svg, img(ph, 300, 1150, 620, 'transform:rotate(-7deg)') + f'<div style="height:330px"></div><div class="t">{s["title"]}</div><div class="huge" style="font-size:{s.get("size", 225)}px;color:{col};margin-top:40px">{s["number"]}</div><div class="ctx" style="margin-top:46px">{s.get("line", "")}</div>')
    elif k == 'top-words':  # top list in black boxes (Spotify "top genres")
        rows = ''.join(f'<div style="display:flex;align-items:center;gap:26px;margin-top:22px"><div style="width:60px;font-weight:900;font-stretch:118%;font-size:56px;text-align:right">{i+1}</div><span class="box" style="background:{INK};color:{CR};font-size:{150-i*14}px">{e(w)}</span><span style="font-weight:800;font-stretch:112%;font-size:34px;opacity:.7">{c}×</span></div>' for i, (w, c) in enumerate(s['items'][:5]))
        st = f'<div style="position:absolute;left:70px;top:1480px;transform:rotate(-6deg);background:{INK};color:{CR};padding:18px 26px;border-radius:14px;font-family:S;font-style:italic;font-size:40px;line-height:1.15">{s["sticker"]}</div>' if s.get('sticker') else ''
        svg = arcs(1150, 300, [160, 220, 280], [INK, GR, INK], w=30) + W(INK, "M-20 1700 C 200 1620, 420 1780, 660 1690")
        page(s.get('name', 'words'), CR, INK, svg, f'<div style="height:190px"></div><div class="t" style="text-align:left">{s["title"]}</div><div style="margin-top:30px">{rows}</div>{st}' + img(ph, 470, 1320, 620, 'transform:scaleX(-1)' if s.get('mirror') else ''))
    elif k == 'swear':  # big total + top 5 in yellow on red, photo bottom right facing the list
        rows = ''.join(f'<div style="display:flex;align-items:center;gap:24px;height:118px"><div style="width:56px;font-weight:900;font-stretch:118%;font-size:54px;text-align:right">{i+1}</div><span class="box" style="background:{INK};color:{YE};font-size:{100-i*8}px">{e(w)}</span><span style="font-weight:800;font-stretch:112%;font-size:34px">{c}×</span></div>' for i, (w, c) in enumerate(s['items'][:5]))
        svg = arcs(1170, 0, [130, 190, 250], [INK, YE, INK], w=30) + W(INK, "M-20 1320 C 140 1270, 260 1380, 420 1310")
        body = img(ph, 500, 1120, 600, 'transform:scaleX(-1)' if s.get('mirror') else '') + f'''<div style="position:absolute;left:70px;top:150px;width:940px"><div class="t" style="text-align:left">{s["title"]}</div>
<div style="display:flex;align-items:flex-end;gap:34px;margin-top:20px"><div class="huge" style="text-align:left;font-size:280px;color:{YE};-webkit-text-stroke:6px {INK}">{s["number"]}</div>
<div class="ctx" style="text-align:left;padding-bottom:28px">{s.get("line", "")}</div></div></div><div style="position:absolute;left:70px;top:560px">{rows}</div>'''
        page(s.get('name', 'swear'), RE, INK, svg, body)
    elif k == 'insults':  # "you often call me…" + one giant word + labels
        labs = ''.join(f'<div style="margin-top:22px;transform:rotate({(-1.5, 1.2, -1, 1.5, -1.2)[i % 5]}deg)"><span class="lab" style="background:{CR};color:{INK};font-size:54px">{e(w)}</span><span style="font-weight:800;font-stretch:112%;font-size:30px;margin-left:16px">{c}×</span></div>' for i, (w, c) in enumerate(s['items'][:5]))
        svg = stripes(800, -120, 24, [CR, CR, YE, CR], h=330) + W(CR, "M-20 1180 C 160 1120, 300 1240, 480 1170")
        page(s.get('name', 'insults'), DK, CR, svg, f'''<div style="height:120px"></div><div style="font-family:S;font-style:italic;font-size:64px">{s["title"]}</div>
<div class="huge" style="text-align:left;font-size:{s.get("size", 200)}px;font-stretch:100%;color:{YE};margin-top:18px">{e(s["word"])}</div>
<div class="ctx" style="text-align:left;margin-top:22px;font-size:34px">{s.get("line", "")}</div><div style="margin-top:40px;width:560px">{labs}</div>''' + img(ph, 560, 1200, 500))
    elif k == 'quotes':  # real sentences, alternating black / red labels
        qs = ''.join(f'<div style="margin-top:30px;text-align:{"left" if i % 2 == 0 else "right"}"><span class="lab" style="background:{INK if i % 2 == 0 else RE};color:{CR};font-size:50px;max-width:920px;text-align:left;transform:rotate({(-1, 1, -.8, 1.2, -1.2, .8, -1)[i % 7]}deg)">{q(x)}</span></div>' for i, x in enumerate(s['items'][:7]))
        svg = check(-48, 1640, 1200, 96, s=40) + arcs(1160, 180, [150, 210, 270], [INK, RE, INK], w=30)
        page(s.get('name', 'quotes'), CR, INK, svg, f'<div style="height:140px"></div><div class="t" style="text-align:left">{s["title"]}</div><div style="font-size:30px;margin:14px 0 20px;opacity:.75">{s.get("line", "")}</div>{qs}')
    elif k == 'age':  # photo on top, title box hides its cut bottom edge, giant number in front
        svg = stripes(560, -80, 24, [INK, INK, GR, INK, INK], h=520, w=60) + check(-48, 1560, 1200, 96) + W(INK, "M-20 1440 C 160 1380, 300 1500, 460 1430 S 700 1380, 760 1450")
        page(s.get('name', 'age'), CR, INK, svg, img(ph, 250, 80, 580) + f'<div style="height:{650 if ok(ph) else 420}px"></div><div class="t" style="position:relative;background:{CR};align-self:center;padding:4px 18px">{s["title"]}</div><div class="huge" style="position:relative;font-size:300px;color:{GR};-webkit-text-stroke:6px {INK};margin-top:10px">{s["number"]}</div><div class="ctx" style="margin-top:40px">{s.get("line", "")}</div>')
    elif k == 'worst-prompts':  # Spotify "top artists": rank, real app icon, quote label, which AI
        rows = ''.join(f'''<div style="display:flex;align-items:center;margin-top:{0 if i == 0 else 26}px"><div style="width:74px;font-weight:900;font-stretch:118%;font-size:64px">{i+1}</div>
{f'<img src="{logo(it["ai"].lower())}" style="width:170px;height:170px;flex:none;object-fit:contain;filter:drop-shadow(0 10px 18px rgba(0,0,0,.45))">' if logo(it["ai"].lower()) else ''}
<div style="margin-left:26px"><span class="lab" style="background:{CR};color:{INK};font-size:38px">{q(it["text"])}</span><div style="margin-top:8px;font-weight:700;font-size:26px;opacity:.7">{e(s.get("to", "écrit à"))} {e(it["ai"])}</div></div></div>''' for i, it in enumerate(s['items'][:5]))
        svg = arcs(1260, 1400, [260, 330, 400, 470, 540], [CR, YE, CR, CR, CR], w=34) + stripes(820, -160, 28, [CR, CR, YE, CR], h=360) + W(CR, "M-20 1560 C 220 1480, 420 1640, 640 1540")
        page(s.get('name', 'worst-prompts'), DK, CR, svg, f'<div style="height:70px"></div><div><span class="lab" style="background:{CR};color:{INK};font-size:64px;transform:rotate(-1.5deg)">{s["title"]}</div><div style="font-size:30px;margin:16px 0 34px;opacity:.8">{s.get("line", "")}</div>{rows}')
    elif k == 'report':  # "folder report" card: date, label, story title, narrative, filed under
        svg = ''.join(f'<rect x="0" y="{1430+i*44}" width="1080" height="22" fill="{RE}"/>' for i in range(8)) + f'<rect x="0" y="0" width="34" height="1920" fill="{RE}"/>'
        page(s.get('name', 'report'), CR, INK, svg, f'''<div style="height:150px"></div><div style="font-size:32px;font-weight:700"><span style="display:inline-block;width:18px;height:18px;border-radius:50%;background:{INK};margin-right:10px"></span>{s["kicker"]}</div>
<div style="font-weight:900;font-stretch:118%;font-size:96px;margin-top:10px">{s["date"]}</div><div style="margin-top:20px"><span class="lab" style="background:{INK};color:{CR};font-size:28px">{s["label"]}</span></div>
<div style="font-weight:900;font-stretch:112%;font-size:84px;line-height:1.02;margin-top:40px;letter-spacing:-.02em">{s["title"]}</div>
<div style="font-size:40px;line-height:1.4;margin-top:40px">{s["text"]}</div><div style="font-size:34px;margin-top:36px">{s.get("filed", "")}</div>''' + img(ph, 560, 1420, 480))
    elif k == 'club':  # arch frame with the photo inside, coloured band, role
        arch = f'<svg width="700" height="760" viewBox="0 0 700 760"><path d="M0 760 V350 A350 350 0 0 1 700 350 V760 Z" fill="{CR}"/><path d="M70 760 V360 A280 280 0 0 1 630 360 V760 Z" fill="{DK}"/><path d="M130 760 V370 A220 220 0 0 1 570 370 V760 Z" fill="{PU}"/></svg>'
        inner = f'<div style="position:absolute;inset:0;clip-path:path(\'M130 760 V370 A220 220 0 0 1 570 370 V760 Z\')"><img src="{ph}" style="position:absolute;left:150px;top:190px;width:420px"></div>' if ok(ph) else ''
        badge = f'<svg width="700" height="760" style="position:absolute;inset:0"><g transform="translate(350,660)"><circle r="62" fill="{YE}"/><text y="28" text-anchor="middle" font-family="A" font-weight="900" font-size="80" fill="{INK}">{e(s.get("badge", ""))}</text></g></svg>' if s.get('badge') else ''
        svg = check(0, 0, 1080, 120) + W(CR, "M-20 1560 C 200 1500, 400 1640, 640 1560 S 960 1480, 1100 1540")
        page(s.get('name', 'club'), DK, CR, svg, f'''<div style="height:40px"></div><div style="display:flex;justify-content:center"><div style="position:relative;width:700px;height:760px">{arch}{inner}{badge}</div></div>
<div style="background:{PU};color:{INK};margin:0 -70px;padding:18px 0 24px;text-align:center;font-weight:900;font-stretch:118%;font-size:84px;letter-spacing:-.02em">{s["club"]}</div>
<div class="ctx" style="margin-top:30px;font-size:28px;opacity:.8">{s.get("kicker", "")}</div><div class="t" style="font-size:64px;margin-top:4px">{s["role"]}</div><div class="ctx" style="margin-top:26px;font-size:32px">{s.get("line", "")}</div>''')
    elif k == 'meme':  # a known meme with its caption rewritten, framed like a sticker, then the twin box
        svg = check(-48, 1520, 1200, 96) + stripes(880, -80, 22, [CR, CR, BL], h=420)
        meme = f'<div style="width:900px;margin:0 auto;border:8px solid {CR};background:#fff;transform:rotate(-1.5deg);box-shadow:16px 16px 0 {BL}"><div style="padding:34px 30px 30px;text-align:center;color:#000;font-weight:900;font-stretch:72%;font-size:104px;line-height:1;letter-spacing:-.01em">{s["caption"]}</div>' + (f'<img src="{ph}" style="display:block;width:100%">' if ok(ph) else '') + '</div>'
        page(s.get('name', 'twin'), DK, CR, svg, f'''<div style="height:90px"></div>{meme}<div style="margin:60px auto 0;border:5px solid {BL};padding:22px 30px 30px;width:860px;text-align:center"><div style="font-weight:800;font-stretch:118%;font-size:36px">{s["kicker"]}</div><div style="font-weight:900;font-stretch:122%;font-size:124px;letter-spacing:-.03em;line-height:1;margin-top:8px">{s["title"]}</div></div>
<div class="ctx" style="margin-top:34px">{s.get("line", "")}</div>''')
    elif k == 'summary':
        def col(t, items): return f'<div><div style="font-size:26px;font-weight:600;opacity:.75">{t}</div>' + ''.join(f'<div style="font-size:36px;font-weight:600;margin-top:6px">{i+1}&nbsp; {e(x)}</div>' for i, x in enumerate(items[:3])) + '</div>'
        def big(t, v, sz=72): return f'<div style="margin-top:20px"><div style="font-size:26px;font-weight:600;opacity:.75">{t}</div><div style="font-weight:900;font-stretch:118%;font-size:{sz}px;line-height:1.1">{v}</div></div>'
        l = logo('claude'); li = f'<img src="{l}" style="width:44px;vertical-align:middle;margin-right:10px;border-radius:10px">' if l else ''
        card = f'''<div style="background:{CR};color:{INK};width:880px;margin:0 auto;padding:0 0 44px;border:6px solid {INK}"><div style="height:440px;position:relative;overflow:hidden;background:{CO}"><svg width="880" height="440">{arcs(440, 640, [140, 210, 280, 350, 420, 490], [INK, CR, INK, CR, INK, CR], w=36)}<g filter="url(#warp)"><text x="440" y="190" text-anchor="middle" font-family="A" font-weight="900" font-stretch="125%" font-size="200" fill="{INK}" letter-spacing="-8">{e(s.get("year", 2026))}</text></g></svg></div>
<div style="padding:40px 48px 0;display:grid;grid-template-columns:1fr 1fr;gap:20px 30px">{col(s["left_title"], s["left"])}{col(s["right_title"], s["right"])}{big(*s["big1"])}{big(*s["big2"], sz=60)}</div>
<div style="padding:24px 48px 0;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-stretch:112%;font-size:22px"><span>{li}{e(CREDIT)}</span><span>{s.get("small", "")}</span></div></div>'''
        page('summary', '#E9E3D6', INK, W(INK, "M-20 260 C 200 180, 400 330, 640 240 S 960 150, 1100 210"), f'<div style="height:240px"></div>{card}<div class="ctx" style="margin-top:44px;font-size:30px">{s.get("line", "")}</div>')
    elif k == 'share':  # "make yours" collage, built from the user's own posters and cut-outs
        # Instagram covers the top ~250 px (progress bar, profile picture, name) and the bottom ~340 px (reply field,
        # link sticker preview), ~65 px on the sides. Words and numbers stay between y=250 and y=1580; the art bleeds everywhere.
        import random; rnd = random.Random(7)
        def torn(w, h, jag=10, n=26):  # torn paper: a jagged polygon as a CSS clip-path
            top = [(x * 100 / n, rnd.uniform(0, jag) * 100 / h) for x in range(n + 1)]
            bot = [(100 - x * 100 / n, 100 - rnd.uniform(0, jag) * 100 / h) for x in range(n + 1)]
            return 'polygon(' + ','.join(f'{x:.1f}% {y:.1f}%' for x, y in top + bot) + ')'
        def tape(x, y, w, rot, c='rgba(243,238,227,.82)'):
            return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:58px;background:{c};transform:rotate({rot}deg);clip-path:{torn(w, 58, 6, 10)};z-index:6"></div>'
        def star(cx, cy, r1, r2, n, fill, rot=0):
            import math
            pts = ' '.join(f'{cx + (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n + rot):.0f},{cy + (r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n + rot):.0f}' for i in range(2 * n))
            return f'<polygon points="{pts}" fill="{fill}"/>'
        def spark(cx, cy, r, col, rot=0):  # 12 rounded rays
            return f'<g transform="translate({cx},{cy}) rotate({rot})" stroke="{col}" stroke-width="{r*.16:.0f}" stroke-linecap="round">' + ''.join(f'<line x1="0" y1="{-r*.18:.0f}" x2="0" y2="{-r*(1 if i % 2 else .82):.0f}" transform="rotate({i*30})"/>' for i in range(12)) + '</g>'
        dots = f'<pattern id="ht" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="8" cy="8" r="5" fill="{INK}"/></pattern>'
        zig = lambda y, col, amp=34, step=60: f'<polyline points="' + ' '.join(f'{x},{y + (amp if (x // step) % 2 else -amp)}' for x in range(-60, 1160, step)) + f'" fill="none" stroke="{col}" stroke-width="26" stroke-linejoin="round"/>'
        th = [t for t in s.get('thumbs', []) if ok(t)][:3]
        st = [t for t in s.get('stickers', []) if ok(t)][:3]
        svg = f'<defs>{dots}</defs><rect width="1080" height="1920" fill="{CO}"/>'
        svg += check(0, 0, 1080, 150, s=50, a=INK, b=CR) + zig(178, INK) + zig(214, CR)  # top band, under the progress bar
        svg += star(540, 900, 520, 400, 18, CR) + star(540, 900, 470, 360, 18, 'url(#ht)', .1)  # halftone burst behind the collage
        svg += f'<rect x="0" y="1600" width="1080" height="320" fill="{INK}"/>' + zig(1600, CR) + arcs(1040, 1990, [150, 220, 290, 360], [CO, CR, YE, CR], w=34) + spark(150, 1800, 190, CR, 8)
        svg += f'<path d="M100 1528 c 30 38, 80 40, 118 -4 m -40 -6 l 42 4 l -6 40" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'  # hand-drawn arrow to the pad where the Instagram link sticker goes
        cards = ''
        if th:
            P3 = [(-60, 720, 340, -11), (800, 720, 340, 10), (340, 680, 400, -2)]  # left and right bleed off the edges, centre on top
            order = [th[0], th[2], th[1]] if len(th) == 3 else th
            for t, (x, y, w, r) in zip(order, P3 if len(th) == 3 else P3[1:]):
                cards += f'<img src="{t}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg);border:8px solid {CR};box-shadow:18px 18px 0 {INK};z-index:3">'
            cards += tape(380, 590, 190, -8) + tape(640, 1440 - 600 + 590 - 410, 150, 12) if False else tape(440, 660, 200, -9) + tape(-20, 730, 170, 24) + tape(900, 740, 170, -20)
        stick = ''
        SP = [(-30, 1010, 300, 'rotate(-6deg)'), (820, 1000, 280, 'scaleX(-1) rotate(-4deg)'), (560, 1010, 240, 'rotate(5deg)')]
        for t, (x, y, w, tr) in zip(st, SP):
            stick += f'<img src="{t}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:{tr};z-index:4;filter:drop-shadow(10px 10px 0 {INK})">'
        steps = ''.join(f'<div style="display:flex;align-items:center;gap:18px;margin-top:{0 if i == 0 else 12}px"><span style="flex:none;width:58px;height:58px;border-radius:50%;background:{CO};color:{INK};display:grid;place-items:center;font-weight:900;font-size:34px">{i+1}</span><span>{x}</span></div>' for i, x in enumerate(s['steps'][:3]))
        body = f'''{cards}{stick}
<div style="position:absolute;left:70px;top:262px;z-index:7"><span class="lab" style="background:{INK};color:{CR};font-size:34px;transform:rotate(-3deg)">{s["kicker"]}</span></div>
<div style="position:absolute;left:0;right:0;top:318px;text-align:center;z-index:2;font-weight:900;font-stretch:125%;letter-spacing:-.04em;line-height:.82;color:{INK};-webkit-text-stroke:0"><div style="font-size:150px">{s["title1"]}</div><div style="font-size:250px;color:{CR};-webkit-text-stroke:8px {INK};paint-order:stroke">{s["title2"]}</div></div>
<div style="position:absolute;left:150px;top:1150px;width:780px;padding:36px 44px 52px;background:{CR};color:{INK};transform:rotate(-2deg);clip-path:{torn(780, 300, 14, 30)};z-index:8;font-size:34px;font-weight:700;line-height:1.15">{steps}</div>
{tape(180, 1128, 170, -14)}
<div style="position:absolute;left:230px;top:1440px;width:680px;height:130px;border-radius:65px;background:{INK};box-shadow:12px 12px 0 {CR};z-index:7"></div>
<div style="position:absolute;left:15px;top:1430px;width:210px;font-family:S;font-style:italic;font-size:52px;line-height:1;color:{INK};transform:rotate(-8deg);z-index:9;text-align:center">{s.get("sticker", "tap here")}</div>'''
        page('share', CO, INK, svg, body)
    else:
        print('unknown screen type', k)
