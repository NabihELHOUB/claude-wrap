---
name: claude-wrap
description: Claude Wrap by Nabih — turns your year with Claude Code into a beat-synced 9:16 Instagram story video (like a Spotify Wrapped: a 15-second cut, or the ultimate ~1-minute cut with a quiz, a podium, your patience curve and your year as a 3D city), and into a series of Spotify-Wrapped-style story posters roasting how you talk to all your AIs (tokens per AI and what it would cost, favourite words, swear words, worst prompts, worst day, your dictator club, your twin). Reads the local Claude Code transcripts, cuts every card on the beat of a song the user chooses, and renders an MP4 ready for the phone. Use when the user says "Claude Wrap", "claude wrapped", "Claude Wrap ultime", "the ultimate wrapped", "my year with Claude", "wrapped story", "story Insta de mon année Claude", or asks for a recap video of their Claude usage. Also use for "Wrapped posters", "affiches Wrapped", "mes pires prompts", "combien de tokens j'ai utilisé", "mon top IA", or a roast of how they talk to their AIs.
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

### 4b. Story, hook and transitions (what keeps people watching)
Rules gathered from short-form retention skills (iart-ai/tiktok-video-skills), motion skills (claude-motion, kinetic-typography, cinematic-3d-video, LottieFiles) and Spotify Wrapped 2025 breakdowns:
- **Frame 1 says what it is.** No fade from black, no slow intro: the title ("CLAUDE WRAPPED 2026") is on screen at t=0, with a moving hero (the 3D Claude tile spinning in op-art rings), then one line that makes the comparison ("like Spotify Wrapped… but for my AIs"). People decide in about 1 s.
- **Open a loop.** Right after, 2-3 "SPOILER" flashes of the funniest cards, one per beat (a hard cut on each hit), so the viewer stays to see them in full. Close the loop at the end ("make yours").
- **A change every 0.5-2 s, never a metronome.** Each beat resets attention: a hard cut, a punch, a meme popping in, a new word.
- **Hold your breath before the drop.** In the last 0.3 s before the big beat: slow push-in, the frame darkens, then hard cut + flash on the drop.
- **Transitions come from something on screen, never a generic wipe:** whip pans (the whole frame thrown up/down/left, 0.15 s, smeared by motion blur) that follow a motion already on screen (tiles fly up → whip up; money falls → next card falls in); masks made of the poster motifs (stripes, the Claude star, an iris that opens from the megaphone, the arch that grows out of the Napoléon frame, a torn page with a paper edge). Strong beats keep a hard cut + flash. No fades, no slides, no PowerPoint.
- **Kinetic type, one move per word:** slam (scale down + blur), stretch (squash & stretch with overshoot) for numbers, letter cascade for a name, flip swap (X becomes Y), masked rise for lines. Ease-out for arrivals, ease-in for exits, overshoot only on small pops. One focal point per frame; every readable state holds >= 0.35 s.
- **Leave time to read (viewer audit, do it on every cut).** Fast is not the same as rushed: each scene has ONE message, and it must stay on screen about 0.4 s + 0.25 s per word after it has landed (a number: ~1.2 s; a 6-word line: ~2 s), so people can read it diagonally. If the song is too short for that, take a longer clip of the same song rather than shortening the holds; with ~12 cards that is about 30-40 s, not 15. Comedy timing: the message first, then the meme and the reaction sound ~0.5-1 s later, once it has been read; a meme that lands with the text steals the eye from it. Nothing is dead still while you read: a slow push-in (~3 % over the scene) keeps the frame alive.
- **Hybrid 2D/3D.** three.js renders a few hero objects (glossy app tiles with real icons, falling money, poster cards) into an offscreen WebGL canvas composited between the 2D collage layers, so the 3D follows the 2D camera (punches, whips). Lights: one key + two coloured rims orbiting + a room environment for reflections.
- **3D posters keep their real colours.** A texture through tone mapping and an environment map comes out washed out (grey-white haze). Draw printed images with a shader that skips tone mapping (`toneMapped:false`, texture `colorSpace=NoColorSpace`, raw colour in = raw colour out). For the shiny trading-card look, add a narrow diagonal rainbow band + a few glitter points that slide across and shift with the card's tilt; keep it subtle (it must not tint the whole print). On 2D meme prints, one light sweep (screen blend, clipped to the photo) as they land.
- **Motion blur** on the final render: average 4 sub-frames over half a frame (180° shutter): `MB=4 PAGE=story.html node render.mjs video out.mp4 30`.

### 4c. Memes from the user's own internet (story and posters)
The edit is only funny if the memes are the ones the viewer's friends send each other. A French user gets French memes, an American gets American ones. Do what a human editor does: look them up on the internet for each card, like Nabih's version was made.
1. **Find out their meme culture.** Look at the language of their prompts, then ask in one line which memes they live in (France, Belgium, Québec, Maghreb, US, UK…), and whether they want swear words and a roast. Never guess where someone is from with their name.
2. **One meme idea per card**, matching that card's message: big number / money, swear words, insults, spelling age, worst prompt, bossiness, the twin, the outro. Write the list (card → meme → sound) and show it to the user before downloading.
3. **Where to look:**
   - **X (Twitter) first**: that is where the memes of the moment are. Search the theme in their language with "meme" and recent posts with a lot of reposts (France: memes Snap / Twitter FR, football and reality-TV clips; US/UK: X, then Reddit r/memes and r/dankmemes). Use Know Your Meme to check what a template means and that it is not dated or offensive.
   - **Google Images** for the clean, biggest version of a template you found (no watermark, no compression).
   - **myinstants.com** in the same language for the sound that goes with it (French: search the line itself, e.g. « t'es trompé »).
4. **Examples from the French cut** (Nabih): money → « 6 euros », swear words → « putain » meme, spelling age 7 → Bescherelle + Ribéry, worst prompt → galaxy brain, insults → the ape + Abidal, the twin → Iron Man with its caption rewritten, the bossy club → Napoléon. **US / UK equivalents** to start from: money → Stonks, worst prompt → galaxy brain / "bro what", spelling → mocking SpongeBob, insults → "idiot sandwich" (Gordon Ramsay), bossiness → Drake / "I'm the captain now", twin → Spider-Man pointing at Spider-Man. Always prefer what is trending on X right now over these.
5. **Check every meme before using it:** open the image and look at it; transcribe every sound (a file's name can lie). Drop anything racist, sexist, homophobic or hateful even if it is "just a meme" (one « ferme ta gueule » clip found for Nabih had racist lines: thrown away), anything sexual, and any photo of a private person. Public figures and well-known meme templates are fine.
6. **Treatment:** memes keep their face readable (no halftone dots), printed like a photo (white frame, a piece of tape, offset shadow, one light sweep as it lands), and they land 0.5-1 s after the card's message, with their sound. Download into `wrap/memes/` and `wrap/sfx/`, never into this repo, and list where each one comes from in your reply.

### 4d. Scenes borrowed from every kind of Wrapped (the ultimate cut)
Taken from the best year-in-reviews on GitHub, not only the AI ones (Spotify clones, GitHub Unwrapped by Remotion, GitHub Skyline, WrapYourGit, Chesswrap, Plex/Jellyfin rewinds, WhatsApp/iMessage wrappeds, the wrapped-video skill of iart-ai), and rewritten in this roast style:
- **Crescendo.** Small context first, the most personal number as the climax, held longest; never open on the biggest number. End on a frame that holds still (the screenshot people share), after a confetti burst.
- **The count-up.** The hero number rolls up to its value in ~0.5 s (exponential ease), landing on the beat and on the "wow". It is the signature move of every Wrapped.
- **An equivalence** under the big number, so it means something: tokens ≈ N times all the Harry Potter books (~1.44 M tokens for the 7 books).
- **The podium.** The AIs ranked like a top 3 (rank 1 in the middle, tallest bar in the accent colour), percentages counting up, the real app tiles landing on top in 3D.
- **A curve that tells a story** (the Elo graph of Chesswrap, upside down): "my patience in 2026", one point per week from `calendar` (swear words), flat at 100 % then the crash, "0 %" slammed on the bottom with a "bruh".
- **The year as a city** (GitHub Skyline, WrapYourGit): the calendar printed on the ground (7 days × the weeks, empty days visible: that is the joke), one building per active day, height = messages, the record day in the accent colour; the camera flies down the avenue from January to the busiest month. Lines: "January → August: 1 message", then "November: 812 messages", then the record.
- The code of these scenes, ready to adapt: `examples/ultimate-scenes.js`.
- **Fun facts with a comparison** (Plex/iMessage wrappeds): binge sessions (the longest session), the latest-night prompt, "you're #1 of your AIs".

### 4e. The ultimate cut, ready to build (~55-60 s, Nabih's own video)
When the user wants "the ultimate one", "the long version" or "the same as Nabih's", build `ultimate/story.html` instead of the 15 s template. Same steps, other files:
1. Stats: `python3 posters/collect.py -o wrap/posters --since <year>-01-01` (the whole year: calendar, extra roast numbers). Song: `python3 scripts/beat_grid.py song.mp3 --start <s> --duration 62 -o wrap/timing60.json` (the song needs ~60 s after the start).
2. Texts: copy `examples/ultimate-texts.json` to `wrap/ultimate-texts.json`. Keys are Nabih's French lines; values are what is shown. Every number line (tokens, quiz, swear words, insults, fillers, "you're right", podium, patience, city, receipt, year) is rewritten by the build from the data; only put a key in the file to override it. **Rewrite with the user** the personal ones the build lists at the end (age in spelling + typos, project names, worst prompt, "Ta gueule ×3" quote, the bossy title, the twin, the "Claude make no mistake" screen). English user: translate every value, keep the keys.
3. Pictures: one file per slot in `wrap/img/` (png/jpg/webp, cut-outs with a transparent background). The slot list is at the top of `ultimate/build.py` (icons, money stack, yelling profile, insult cut-out, dictator, twin meme, 3 of the user's posters, 8 memes). Memes come from the user's own internet (4c). A missing slot is simply left empty.
4. Build: `python3 ultimate/build.py --data wrap/posters/data.json --timing wrap/timing60.json --texts wrap/ultimate-texts.json --images wrap/img --song song.mp3 --out wrap/ultimate [--lang en] [--cues wrap/cues-ultimate.json]`. The drop lands on beat 8 and every cut on a beat of the user's song.
5. Stills (step 5, with times up to ~55 s), then `MB=4 node scripts/render.mjs wrap/ultimate video wrap/ultimate.mp4 30` (motion blur, ~10 min) and `bash scripts/finish.sh wrap/ultimate.mp4 wrap/ultimate wrap/claude-wrap-ultimate`. Stay under 60 s for an Instagram story.
6. Sounds (optional): `examples/cues-ultimate.json` is Nabih's sound cut written in beats. Swap each voice for a meme of the user's country (keep the whooshes, shutters, thumps), pass it with `--cues`, and mix `wrap/ultimate/cues.json` with `scripts/sfx_mix.py` (6b).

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

### 6b. Meme sound effects on top of the song (optional, on the user's request)
Meme sounds make it feel like a real edit, if they sit right. Tools: `scripts/sfx_probe.py` (anatomy of each sound) and `scripts/sfx_mix.py` (the mix), example `examples/cues-example.json`.
- **Where the sounds come from.** Free, no attribution: Remotion's set, `https://remotion.media/<name>.wav` (vine-boom, fah, bruh, anime-wow, oh-my-god-vine, record-scratch, whoosh, snapchat-notification…). Local-language memes: myinstants.com, in **the user's language and country** (see "Memes from the user's own internet" below). French example, the cut Nabih kept: « C'est vrai ? », « CHEH », Denis Brogniart « AH ! », « FAHHH », Bassem « Allô ? … Ouais, c'est Greg », and on the insults card (the ape, "Clochard") the Abidal soundboard: « Le mec il a pas… » then « Non, t'es trompé ». An American or British user gets their own equivalents ("bruh", vine boom, "emotional damage", "oh my god" vine…), not the French ones. Texture layer (shutters, paper, soft thumps): GFXER/sfx-library (Mixkit / CC0). Download into `wrap/sfx/`, never into the repo.
- **Listen before placing.** Run `sfx_probe.py wrap/sfx --words` (needs faster-whisper; `LANG_SFX=fr` for French): it gives where each sound starts, its peak, where its core (the words, the cry, the boom) ends and the words with their times. A file's name can lie (an "aller ftg" that says "Allez, c'est un tatouage !"); a "meme sound" can be a 19 s song. Whisper invents words on non-speech sounds: ignore them there.
- **Never cut a sound inside its core.** No chopping a voice to fit: play it whole, let it run over the next cut (that is an L-cut, normal), or speed it up to 1.25× max without changing the pitch (`speed`), or pick a shorter version (myinstants often has "short", "clean" or "perfect sync" versions). `until` stops a sound after its last word only, with a fade; the mixer refuses to cut a word and warns when two cores overlap.
- **Check the END of every voice, not only its start.** Soundboard uploads are often cut by whoever posted them, sometimes inside the last word (a myinstants « T'es trompé » stopped on « trom- »: the viewer only hears « Non, t'es… »). Signs: the probe's last word ends less than 0.1 s before the file ends, or the mixer prints "the voice stops while still loud". Fix it at the source: find the long version of the same meme (myinstants often has the full scene, e.g. "Le mec il a pas Abidal", 18 s) and cut the line yourself where the last word falls back into silence (energy 25-30 dB under the peak), with 0.3 s of silence after it. Never just fade the end: the fade eats the last syllable.
- **Cutting a line out of a long clip:** `ffmpeg -ss <start> -t <length> -i long.mp3 -af "afade=t=out:st=<length-0.06>:d=0.06,apad=pad_dur=0.3" -ar 48000 line.wav`. Put `-ss` BEFORE `-i`: after it, `afade`'s `st` counts from the start of the original file and the whole line comes out silent. After every cut, check `ffmpeg -i line.wav -af volumedetect -f null -` (max_volume must not be -91 dB) and transcribe it again.
- **Two lines of one meme on one scene** (setup, then punchline): place them as two cues, the second one starting right after the first one's core, and let the punchline run a little over the next cut rather than cutting it.
- **The punch lands on the image,** one frame early: the stressed word (`align: "word:vrai"`), the peak of a cry (`hit`) or the attack of a boom (`onset`) goes on the slam, the meme pop, the reveal.
- **Which sound where.** Match the meaning (fail → fah; big number → wow; reveal → oh my god; insult → a local meme). One voice at a time, about one per 1-1.5 s at most. Leave the drop and the strong beats to the music. Hard cuts in a music edit need no sound (the drums are the cue); give sound to events the picture adds: a whip (short whoosh), a page rip (paper), a meme photo landing (camera shutter, quiet), 3D tiles landing (soft thumps).
- **How loud.** Each sound is levelled on its own loudness: a voice about 2 LU over the music, an impact level with it, a whoosh 6 LU under, textures 10 LU under. While a voice or an impact plays, the music dips 5 / 3 dB by hand (30 ms down, 250 ms back): no compressor, no dynamic loudnorm, they pump. Voices get a 150 Hz low cut. Final: -14 LUFS, true peak -1 dB.
- **Check.** Read the mixer's table: no "!!" line left. Tell the user you measured but could not listen, and ask for the second where something feels off.
- With sound effects the music is baked into the video (the story is posted with its own sound, not with an Instagram music sticker).

```
python3 scripts/sfx_probe.py wrap/sfx --words
python3 scripts/sfx_mix.py wrap/cues.json wrap/song15.wav wrap/mix.wav wrap/story-muette.mp4 wrap/story-sfx.mp4
```

### 7. Put it on the phone and post
- macOS + iPhone: copy the file to iCloud Drive, or import it into Photos:
  `osascript -e 'tell application "Photos" to import {POSIX file "/abs/path/claude-wrap-insta.mp4"} skip check duplicates true'`
- Instagram → new story → pick the video → **Music sticker** → same song → move the start to the same second as `--start` → hide the sticker if you like.

## Poster series (Spotify Wrapped style), A to Z

A second deliverable: 10–13 still posters (1080×1920 PNG) for stories, one idea per screen, roasting how the user talks to **all** their AIs. Same fonts and credit. Everything lives in `posters/`.

### 1. Collect from every AI on the machine
```bash
python3 posters/collect.py -o wrap/posters --lang fr [--since 2026-01-01] [--chat claude-data-export.zip]
```
**The whole year, not 30 days.** Claude Code deletes its conversations after 30 days by default, so the transcripts alone only show the last month. The collector also reads `~/.claude*/history.jsonl` (every prompt the user typed, kept much longer) and `~/.claude*/stats-cache.json` (the `/stats` summary: tokens per model since the first session) and keeps the bigger total. If it prints the `cleanupPeriodDays` warning, **ask the user** whether to add `"cleanupPeriodDays": 400` to `~/.claude/settings.json` so next year's Wrapped has everything (never change their settings without asking). If they also use claude.ai or the Claude app, ask for their data export (claude.ai → Settings → Privacy → Export data) and pass the zip with `--chat`: their app prompts join the quotes and the swear-word counts (the export has no token counts).

It reads, locally only: Claude Code (every account: `~/.claude*/projects`, plus Claude desktop agent sessions; usage deduped by message id), Codex (`~/.codex/state_5.sqlite`, table `threads`: `tokens_used`, `first_user_message`, `cwd`) and Antigravity (`~/.gemini/antigravity/conversations/*.db`, table `gen_metadata`, protobuf field 1.4: 2 input, 5 cache, 3 output, 10 thinking). It writes:
- `data.json` → `extra`: the roast numbers: `interrupts` (times they stopped Claude mid-answer), `absolutely_right` (times Claude said "you're absolutely right" / « tu as raison »), `most_claudes_at_once` and its day, `longest_streak_days`, `longest_session_hours`, `active_days`, `cache_saved` (dollars the prompt cache saved), `forecast_next_year_tokens` (this month's pace × 12: say it is a projection). `candidates.json` → `first_prompt`: their first prompt of the year (read it with them before showing it).
- `data.json`: tokens and estimated cost per AI and in total (API prices in `PRICE` at the top of the script; Codex only keeps a total, so its split is an assumption: say so), projects, conversations, messages, filler words, swear words, insults, "thanks" count, peak hour, worst day.
- `prompts.json` and `candidates.json`: **the user's own messages**, quote candidates (short sentences with a swear word) and short messages (typo candidates). **Private. Never commit or publish them.**
Messages are deduplicated and the long context summaries the AIs write themselves are dropped: they quote the user and would double every count.

### 2. Write the texts with the user
Read `data.json` and `candidates.json`, then propose the screens in `wrap/posters/posters.json` (format: `examples/posters-example.json`). **Show the picks to the user before rendering.**
- Numbers: round big ones the French way ("8,2 Md" = milliards, not millions) and keep the exact figure in the line under it.
- Quotes and worst prompts: **word for word**, from the real messages, across all AIs (say which AI each one was sent to). Swear words are fine if the user wants them (it is their own history), but never show API keys, passwords, emails, phone numbers, client names, friends' names or anything about someone else.
- Screens borrowed from the best other Wrappeds on GitHub (credits in the README), rewritten in this roast style:
  - **The quiz before the reveal**: "How many tokens do you think you burned?" with 3 choices on one screen, the answer on the next (in the video: the choices on one beat, the slam of the real number on the drop). It opens a loop, people stop scrolling to guess.
  - **"You stopped Claude N times"** (interrupts), **"Claude told you you were right N times"** (it flatters you: one screen, a meme of a yes-man), **"N Claudes at once"** (with the day: the boss screen), **the streak** and **the longest session** ("29 h with Claude. Your mum asked where you were").
  - **Your first prompt of the year**, word for word (after the user agreed), as an opening flashback.
  - **The receipt**: a till receipt (monospace, torn bottom edge) listing prompts, conversations, swear words, "merci" count, cache savings, TOTAL at API prices.
  - **A note from Claude**: three or four lines Claude writes itself about the user's year, warm but roasting, signed "— Claude". Write it from the numbers and the quotes the user approved.
  - **Next year**: the forecast at this month's pace ("2027: 88 billion tokens. Get a job.").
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

### 3b. The caption (give it with the files)
Write the text to paste under the post or the story, in the user's language: one hook line with the biggest number, the funniest stat, "made with Claude Wrap" and the repo link (on Instagram the link goes in the link sticker, not in the caption). Two versions: Instagram and X.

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
