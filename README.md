# Claude Wrap — by Nabih

**Your year with Claude, as a 15-second Instagram story cut on the beat of your song.**
*Ton année avec Claude en story Insta de 15 secondes, calée sur le rythme de ta musique.*

<p align="center"><img src="docs/demo.gif" width="270" alt="Claude Wrap demo (sample data)"></p>

A [Claude Code](https://claude.com/claude-code) skill made by **Nabih** ([@NabihELHOUB](https://github.com/NabihELHOUB)).
It reads your Claude Code history **on your own machine**, finds the beats of the song you choose, and renders a 9:16 MP4 like a Spotify Wrapped: messages sent, record day, peak hour, #1 project, lines written, agents, tokens, favourite model, favourite words, and your profile.

![Frames](docs/frames.jpg)
*(sample data, "Alex" is fictional)*

**New: the poster series.** Spotify-Wrapped-style story posters that roast how you talk to *all* your AIs (Claude, Codex, Antigravity): tokens and what they would cost, favourite words, swear words, worst prompts, worst day, your dictator club, your twin. Real photos, cut out and printed in duotone halftone. Say `Make my Wrapped posters` / `Fais mes affiches Wrapped`.

![Posters](docs/posters.jpg)
*(sample data, photos left out)*

**New: the whole year and more roast numbers.** It now reads the prompts Claude Code keeps after it deletes old conversations, your claude.ai export, and counts how many times you stopped Claude, how many times it told you "you're absolutely right", how many Claudes you ran at once, your streak, your longest session, your first prompt of the year, and next year's forecast. Plus a quiz before the big reveal, a receipt, a note written by Claude, and the caption to paste.

**New: the ultimate cut (~1 min), ready to build from your own numbers** (`ultimate/`, say *"make my ultimate Claude Wrap"*). Ideas from the best Wrappeds of every kind (Spotify clones, GitHub Unwrapped, GitHub Skyline, chess, Plex, iMessage…): the count-up, a podium of your AIs, the curve of your patience, your year as a 3D city with one building per day, confetti and a still last frame to screenshot.
*Nouveau : la vidéo ultime (~1 min), la même que celle de Nabih, refaite avec tes chiffres : dis « fais mon Claude Wrap ultime ».*

**New: memes from your own internet.** Claude looks up the memes and soundboard sounds of *your* country for each card, the way a human editor would: what is trending on X, the clean template on Google Images, the sound on myinstants. A French user gets French Snap/Twitter memes, an American or British user gets the English ones. Every sound is transcribed and checked so no word gets cut, and anything hateful is thrown away.
*Nouveau : les mèmes de ton pays. Claude va chercher sur X, Google Images et myinstants les mèmes et les sons du moment de ton pays (mèmes Snap FR pour un Français, mèmes US/UK pour un Américain ou un Anglais) et les place sur chaque carte, avec le son calé sur l'image.*


## 🔄 Update / Mettre à jour
Already installed? Get the new version / Tu l'as déjà ? Prends la nouvelle version :
```bash
cd claude-wrap && git pull && cp -R skills/claude-wrap ~/.claude/skills/ && bash ~/.claude/skills/claude-wrap/scripts/setup.sh
```
(Never cloned it? Do the install below. / Jamais installé ? Fais l'installation ci-dessous.)

---

## 🇬🇧 How to use

1. **Install the skill**
   ```bash
   git clone https://github.com/NabihELHOUB/claude-wrap.git
   mkdir -p ~/.claude/skills && cp -R claude-wrap/skills/claude-wrap ~/.claude/skills/
   ```
2. **Open Claude Code and say:** `Make my Claude Wrap` (or type `/claude-wrap`).
3. Claude collects your stats, shows them to you (you can hide any project name or word), asks for **your song file** and **the second it should start**, then renders the video.
4. Post the silent video as a story and add the **same song with Instagram's Music sticker**, starting at the same second.

Needs macOS or Linux with `ffmpeg`, Node.js 18+, Python 3. The first run installs the rest (`scripts/setup.sh`).

## 🇫🇷 Mode d'emploi

1. **Installe le skill**
   ```bash
   git clone https://github.com/NabihELHOUB/claude-wrap.git
   mkdir -p ~/.claude/skills && cp -R claude-wrap/skills/claude-wrap ~/.claude/skills/
   ```
2. **Ouvre Claude Code et dis :** `Fais mon Claude Wrap` (ou tape `/claude-wrap`).
3. Claude récupère tes chiffres, te les montre (tu peux cacher un nom de projet ou un mot), te demande **ton fichier musique** et **la seconde de départ**, puis fabrique la vidéo.
4. Publie la vidéo (muette) en story et ajoute **la même musique avec le sticker Musique d'Instagram**, à la même seconde.

Il faut `ffmpeg`, Node.js 18+ et Python 3. Le premier lancement installe le reste.

---

## Privacy / Vie privée
- Everything runs locally. Nothing is uploaded. / Tout reste sur ta machine, rien n'est envoyé.
- Only counts and the project names you keep end up in the video. / Seuls des chiffres et les noms de projets que tu gardes apparaissent.

## Credits
- Ideas borrowed (and rewritten) from other open-source Wrappeds, all MIT or Apache-2.0: reading the whole year from `history.jsonl` and `stats-cache.json` and the claude.ai export ([feBittar/claude-wrapped](https://github.com/feBittar/claude-wrapped), [nateherkai/claude-wrapped](https://github.com/nateherkai/claude-wrapped)), the quiz before the reveal, the receipt and the note from Claude (same two), interruptions, Claudes at once, the forecast and the caption ([MPMyburgh/claude-code-wrapped](https://github.com/MPMyburgh/claude-code-wrapped)), "you're absolutely right" ([swulfen13/Claude-Wrapped](https://github.com/swulfen13/Claude-Wrapped)), cache savings ([andreagiro102-blip/claude-wrapped](https://github.com/andreagiro102-blip/claude-wrapped), [ingridtoulotte/claudeinsights](https://github.com/ingridtoulotte/claudeinsights)). No code was copied: the numbers are recomputed in this repo's own Python. Scene ideas also come from non-AI Wrappeds: the count-up and the crescendo ([iart-ai/explainer-video-skills](https://github.com/iart-ai/explainer-video-skills), [JonnyBurger/remotion-wrapped](https://github.com/JonnyBurger/remotion-wrapped)), the year as a city ([habibiahmada/wrapyourgit](https://github.com/habibiahmada/wrapyourgit), GitHub Skyline), the story-as-a-journey of [remotion-dev/github-unwrapped](https://github.com/remotion-dev/github-unwrapped), the graph of [HuynhMaiThienAn/Chesswrap](https://github.com/HuynhMaiThienAn/Chesswrap), the podium and fun facts of [kirarpit/plexwrap](https://github.com/kirarpit/plexwrap) and [jaswsunny/imessage-wrapped](https://github.com/jaswsunny/imessage-wrapped), confetti from [PankajKumardev/Gitstory](https://github.com/PankajKumardev/Gitstory).
- Idea, design and process: **Nabih**. Please keep the small "claude wrap · by Nabih" line in the story 🙏
- Posters: app icons are copied from the apps installed on your own Mac, never shipped here. Photos you add stay yours: use your own, or free ones (CC0 / CC BY / public domain) and credit them.
- Fonts: [Archivo](https://fonts.google.com/specimen/Archivo) and [Instrument Serif](https://fonts.google.com/specimen/Instrument+Serif), SIL Open Font License (downloaded by `setup.sh`).
- Bring your own music: use a song you have the right to use; the posted video is silent and the music comes from Instagram's own library.
- Fan project, **not affiliated with Anthropic**. "Claude" is a trademark of Anthropic. The spark in the intro is a drawn interpretation, not the official logo file.

MIT License © 2026 Nabih
