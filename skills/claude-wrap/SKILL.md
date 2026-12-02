---
name: claude-wrap
description: Claude Wrap by Nabih — turns your year with Claude Code into a 15-second, beat-synced, 9:16 Instagram story video (like a Spotify Wrapped), and into a series of Spotify-Wrapped-style story posters roasting how you talk to all your AIs (tokens per AI and what it would cost, favourite words, swear words, worst prompts, worst day, your dictator club, your twin). Reads the local Claude Code transcripts, cuts every card on the beat of a song the user chooses, and renders an MP4 ready for the phone. Use when the user says "Claude Wrap", "claude wrapped", "my year with Claude", "wrapped story", "story Insta de mon année Claude", or asks for a recap video of their Claude usage. Also use for "Wrapped posters", "affiches Wrapped", "mes pires prompts", "combien de tokens j'ai utilisé", "mon top IA", or a roast of how they talk to their AIs.
---

# Claude Wrap — by Nabih

A 15-second vertical story (1080×1920, 30 fps) of the user's year with Claude, cut on the beat of their own song.
Made by **Nabih** (github.com/NabihELHOUB/claude-wrap). Keep the small credit line in the story ("claude wrap · by Nabih"): it is the only thing the author asks for.

Everything runs on the user's machine. The transcripts are only read locally; nothing is uploaded.
Talk to the user in their language (the story itself exists in French and English: `--lang fr|en`).

## What the story looks like

1. **Hook (before the drop)**: the Claude spark, drawn as 12 rounded coral rays, spins up and the camera dives into its centre (infinite "Droste" zoom). On each beat one word lands: YOUR · YEAR · WITH · CLAUDE, then a short "ready?" suspense beat.
2. **Drop**: a hard cut on the bass drop to the title card "CLAUDE WRAP <year>" with the user's project names as stickers.
3. **One card per 1–2 beats**: messages sent, record day (with a bar chart of every day), peak hour (a clock of 24 bars), #1 project, lines written, agents launched, tokens written (the number filled with stripes, "≈ N novels"), favourite model, favourite words, then the **profile** (e.g. CONDUCTOR, NIGHT OWL) with the credit.
4. Every beat punches the whole frame (stronger on bar downbeats), cuts get a shake and a white flash. If the song's drop comes late, the less important cards are dropped automatically so the outro always fits.

Colours: Claude coral `#D97757`, cream `#F3EEE3`, dark `#1A1915` for the hook; loud flat colours (cobalt, tomato, sun, mint, pink) for the cards. Fonts: Archivo (variable width) and Instrument Serif Italic, both SIL Open Font License.

## Steps, A to Z

All paths below are relative to this skill folder (`scripts/…`). Work in a folder of the user's choice, called `wrap/` here.

### 0. Setup (once)
```bash
bash scripts/setup.sh
```
Needs ffmpeg, Node 18+ and Python 3 with numpy. It installs playwright-core (uses Google Chrome if present, otherwise downloads Chromium) and the two fonts.

### 1. Collect the stats
```bash
python3 scripts/collect_stats.py -o wrap/data.json --lang en --name "Alex" [--since 2026-01-01] [--until 2026-12-31]
```
It prints a summary. **Show it to the user and let them fix it before going on** — open `wrap/data.json` and edit:
- `words`: the two "favourite words" shown at the end. The script picks casual fillers first; pick from `word_candidates` something that sounds like them. Never show a word that reveals something private.
- `top_projects`: project names appear on screen. Rename or remove any that are private (client names, secret projects).
- `profile`: two lines of big type (e.g. `["NIGHT", "OWL"]`). Change it if another fits better.
- `name`: shown as "<name> × Claude" on the title card (leave empty to hide).

### 2. Pick the song (the user brings it)
Ask the user for **a song file they own or downloaded themselves** and **the second where the 15 s should start** (usually a few seconds before the drop / chorus). Do not download music for them. The audio is used only to measure the beats and for a local preview: the video posted to Instagram is silent, and the user adds the same song with Instagram's **Music sticker**, which is licensed.

### 3. Find the beat grid
```bash
python3 scripts/beat_grid.py song.mp3 --start 39 -o wrap/timing.json
```
Check `wrap/timing-grid.png` (waveform, grey beats, red bar downbeats from the drop) and the printed BPM:
- the red lines must sit on the big kick hits; the first red line is the drop;
- if the tempo is half or double the real one, rerun with `--bpm <real bpm>`;
- if the drop is wrong, rerun with `--drop <seconds inside the clip>`.
Ideally the drop is between 3 and 6 s: before it there is room for the hook, after it for the cards.

### 4. Build the page
```bash
python3 scripts/build.py --data wrap/data.json --timing wrap/timing.json --out wrap/page --song song.mp3
```
`--song` only adds a local preview track. To watch it live: open `wrap/page/story.html?preview` in a browser and click to start the music.

### 5. Check stills before the full render
```bash
node scripts/render.mjs wrap/page stills wrap/stills 0.3 1.5 2.5 3.5 4.5 5.5 6.5 7.5 8.5 9.5 10.5 11.5 12.5 13.5 14.6
```
It also prints the cut times. **Look at the images**: no text cut off by the frame, numbers readable, no private name on screen. Fix `wrap/data.json` and rebuild if needed.

### 6. Render the video
```bash
node scripts/render.mjs wrap/page video wrap/story.mp4 30
bash scripts/finish.sh wrap/story.mp4 wrap/page wrap/claude-wrap
```
Gives `wrap/claude-wrap-insta.mp4` (to post) and `wrap/claude-wrap-preview.mp4` (with the song, to check the sync; do not post it). About 1–2 minutes.

### 7. Put it on the phone and post
- macOS + iPhone: copy the file to iCloud Drive, or import it into Photos:
  `osascript -e 'tell application "Photos" to import {POSIX file "/abs/path/claude-wrap-insta.mp4"} skip check duplicates true'`
- Instagram → new story → pick the video → **Music sticker** → same song → move the start to the same second as `--start` → hide the sticker if you like.

## Poster series (Spotify Wrapped style), A to Z

A second deliverable: 10–13 still posters (1080×1920 PNG) for stories, one idea per screen, roasting how the user talks to **all** their AIs. Same fonts and credit. Everything lives in `posters/`.

### 1. Collect from every AI on the machine
```bash
python3 posters/collect.py -o wrap/posters --lang fr      # or en
```
It reads, locally only: Claude Code (every account: `~/.claude*/projects`, plus Claude desktop agent sessions; usage deduped by message id), Codex (`~/.codex/state_5.sqlite`, table `threads`: `tokens_used`, `first_user_message`, `cwd`) and Antigravity (`~/.gemini/antigravity/conversations/*.db`, table `gen_metadata`, protobuf field 1.4: 2 input, 5 cache, 3 output, 10 thinking). It writes:
- `data.json`: tokens and estimated cost per AI and in total (API prices in `PRICE` at the top of the script; Codex only keeps a total, so its split is an assumption: say so), projects, conversations, messages, filler words, swear words, insults, "thanks" count, peak hour, worst day.
- `prompts.json` and `candidates.json`: **the user's own messages**, quote candidates (short sentences with a swear word) and short messages (typo candidates). **Private. Never commit or publish them.**
Messages are deduplicated and the long context summaries the AIs write themselves are dropped: they quote the user and would double every count.

### 2. Write the texts with the user
Read `data.json` and `candidates.json`, then propose the screens in `wrap/posters/posters.json` (format: `examples/posters-example.json`). **Show the picks to the user before rendering.**
- Numbers: round big ones the French way ("8,2 Md" = milliards, not millions) and keep the exact figure in the line under it.
- Quotes and worst prompts: **word for word**, from the real messages, across all AIs (say which AI each one was sent to). Swear words are fine if the user wants them (it is their own history), but never show API keys, passwords, emails, phone numbers, client names, friends' names or anything about someone else.
- Funny screens that work: spelling age ("7 ans" because of the worst typos), the dictator club (how bossy they are: "vas-y", "fais tout", zero "merci"), the twin (who they sound like: their "Jarvis", their number of projects), the worst day as a "conversation report".

### 3. Art direction (reverse engineered from Spotify Wrapped 2025 and other year-in-review campaigns)
- **One idea per screen**: a small bold title, one giant number or word, one context line, lots of empty space. Alternate cream `#F3EEE3` and charcoal `#2A2928` backgrounds; one loud colour per screen (coral, green, red, yellow, purple, blue).
- **Graphic motifs**: concentric striped arcs, diagonal stripe bundles, a checkerboard band, one thin hand-drawn wire; labels in white or black boxes; footer band with the credit. Motifs must never cover text: shorten them rather than moving them somewhere random.
- **Every illustration is a real image, never pasted raw.** The treatment:
  1. *Cut-out* ("détourage"): `swiftc -O posters/cutout.swift -o posters/cutout` once (macOS, Apple Vision), then `posters/cutout in.jpg out.png`.
  2. *Duotone* ("bichromie"), optionally 3 tones, in the colours of that screen, plus a *halftone* dot screen ("trame de points") for the printed-poster look and light grain: `HT=6 python3 posters/stylise.py out.png styled.png '#141413' '#A4E03A' 12 '#141413'` (dark, light, outline width, outline colour, optional crop `l,t,r,b`, optional mid tone; `HT=0` = no dots, `GAM` brightens before the dots). Drop the dots when the face expression is the joke (memes).
  3. *Sticker outline*: a thick cream or black contour around the cut-out.
  4. *Mask / frame*: the photo inside a shape (arch for the club, circle, framed square) or a meme rebuilt with its caption rewritten.
  5. *Placement*: a cut flat edge must sit on something (the footer, a title box), never float in the middle; a face looks toward the text (mirror it if needed); text can pass in front of the subject for depth.
- **Photos**: ask the user first, they often have the perfect meme. Otherwise use free images (Openverse, Wikimedia Commons: CC0, CC BY, public domain) and list the credits in your reply. Ask before using a photo of a real private person.
- **Logos**: the real app icons, copied from the installed apps with `bash posters/logos.sh wrap/posters/logos` (no logo is shipped in this repo). Show them alone, aligned, no white tile behind.

### 4. The "make yours" poster (always last)
Every series ends with a `share` screen, a full-bleed collage built from **the user's own posters**: a checkerboard and zigzag band at the top, a halftone star burst, 3 of their PNGs as taped cards bleeding off the sides (`thumbs`: left, centre, right; pick the funniest), up to 3 of their cut-outs as stickers (`stickers`), the giant two-line title (`title1`, `title2`), the 3 steps on torn paper, and a black pill with a hand-drawn arrow and "clique ici" (`sticker`). **Do not write the link**: the pill is where the user drops Instagram's own link sticker (a button they can resize, recolour and caption) with `https://github.com/NabihELHOUB/claude-wrap`. Render the series once first, then point `thumbs` to those PNGs and build again.

### Instagram story safe zone (every poster)
Instagram draws over the story: the top ~250 px (progress bars, profile picture, name, close button) and the bottom ~340 px (reply field, reactions, link sticker preview), plus ~65 px on each side. Keep every word, number and face between y=250 and y=1580, 65 px from the edges; only decoration (arcs, stripes, checkerboards, cut-outs, the footer band) may go outside. Never just shrink a poster to fit: keep it full, let the art bleed into the covered bands, and place the information inside the safe area. To check, draw those bands in semi-transparent red over a copy of the PNG and look.

### 5. Render, check, deliver
```bash
python3 posters/build.py wrap/posters/posters.json && node posters/shot.mjs wrap/posters
```
Make a contact sheet and **look at every poster**: no text cut or hidden, nothing overlapping, photos aligned. Then copy the PNGs to the phone (iCloud Drive or `osascript -e 'tell application "Photos" to import {POSIX file "/abs/file.png"} skip check duplicates true'`).

## Changing the look
`template/story.html` is plain canvas code with one `render(t)` function, so any frame can be rendered at any time. Cards are in the `C2` object; their order and length in beats is the `plan` list; `DROP_ORDER` says which cards go first when time is short. Texts for each language are in `L`. Keep `CREDIT`.

## Notes
- The spark is a drawn interpretation, not Anthropic's logo file. Claude Wrap is a fan project, not affiliated with Anthropic.
- Stats come from Claude Code transcripts (`~/.claude/projects`). Conversations from claude.ai (web/app) are not stored there, so they are not counted.
- "Active hours" sum the gaps shorter than 15 minutes between events.
