# khmer-tts — Seksaa Khmer videos (voice + motion)
Work from `ad_motion/`; Python is `../.venv/bin/python`. Outputs go to `~/Documents/Videos/seksaahub/...` on the Mac.
On the Linux PC (Ubuntu, RTX 3060; user rule 2026-12-21) every generated video goes to
`/media/mylabs/Data/AI-Generate-Video/seksaahub/...` (same subfolders, e.g. `Video_Tutorials/Atom_Video`); renderers pick it
when that drive exists (`VIDEO_ROOT` overrides, see `atom/render_atom.py`).
## Voice (Maly, VoxCPM2 clone) — always use the `khmer-vo` skill
- Record Maly ONLY through `vo_style` with a style. Never the old REF_WAV / TARGET_* tricks for Maly.
  - `STYLE=tutorial ../.venv/bin/python <pkg>/<pkg>_vo.py` or `../.venv/bin/python -m vo_style.record <pkg> <name> <style>`
- Pick the style from the user's words:
  - tutorial / lesson / explainer / kit video -> `tutorial` (soft, calm, documentary-style explaining)
  - ads / ad / promo / sale -> `ads` (serious sales tone, strong stress)
  - neither, or both (e.g. "an ad for the LED kit") -> ask which one.
- Every chunk continues from the style's golden clip (one shared tone anchor); drifting chunks are re-recorded automatically.
  Read `<pkg>/out/vo_report.txt`; tell the user about any STILL OFF chunk before rendering.
- Each chunk <= 400 chars. No ៖ in voice text (Maly stalls on it). Recorder checks every take says the whole line (Khmer ASR, `vo_style/asr_check.py`); no cut-off sentences in a render.
- Maly (woman) is the default. Male voices, both DESIGNED with VoxCPM (not clones): Dara `VOICE=dara ... -m vo_style.record
  <pkg> <name> explainer` (dara2_404, brisk social explainer, style 6); Jukeleang `VOICE=jukeleang ... documentary` (2026-12-15:
  slow, deep, serious); `VOICE=jukeleang_ref` = LOCKED TEMPLATE (PlanIt promo voice, user-approved 2026-12-15): never pitch-shift, renders use `master.studio_mix`.
  Never clone a real person's voice without their consent.

## Khmer terms in voice text
- resistance = រេស៊ីស្តង់ (not ធន់); resistor = រេស៊ីស្ទ័រ
- hole = ចន្លោះទំនេរ (Hole); photon = ភូតុង; p / n are spoken ភី / អិន
- capacitor = កុងដង់; dielectric = ស្រទាប់អ៊ីសូឡង់ ("Dielectric" on screen)
- LED is spoken អិលអ៊ីឌី; English terms appear on screen only
- pin = ភីន (never ព្រិន, user 2026-12-18); R3 (Arduino UNO R3) = អរស្រី
- micro:bit = មីក្រូប៊ីត; MicroPython = មីក្រូផៃថុន; Arduino = អាឌុយណូ; L298N = អិល ពីរ ប្រាំបួន ប្រាំបី អិន;
  Seksaa Tech Academy = សិក្សាថិច អាខាដឹមី; decimals use ក្បៀស (3.3 V = បីក្បៀសបី វ៉ុល)
- digital invitation = សំបុត្រឌីជីថល (never ធៀបឌីជីថល, user 2026-12-21)
- App Store = អែបស្ទអ័រ; Play Store = ផ្លេ ស្ទអ័រ (with a space; user 2026-12-21 after a spelling test; never អេបស្តរ / ផ្លេស្តរ / អែប ស្ទរ័ / ផ្លេស្ទអ័រ)
- effect(s) = អេវហ្វេក (spoken; screen may say បែបផែន); KHQR = ខេអេចឃ្យូអរ (user 2026-12-21)
- C/C++ terms (user 2026-12-19): static = ស្តាទិច; overflow = អូវ៉ើហ្លូ; #define = ហាស ដេហ្វាញ; sizeof = សាយស៍អហ្វ;
  buffer = បាបហ្វើ; switch/case/default = ស្វីច/ខេស/ឌីហ្វលត៍; syntax error = កំហុសវាក្យសម្ព័ន្ធ; logic error = កំហុសតក្កវិជ្ជា

## Lessons and ads decided by the user (2026-12-19)
- Arduino / micro:bit lesson series: 16:9 only, Dara voice, lab style 4, Seksaa Tech end card.
- micro:bit lessons use MicroPython. Exception: Bluetooth lessons use MakeCode (MicroPython on micro:bit has no Bluetooth).
  micro:bit needs no HC-05 (it has built-in Bluetooth Low Energy, works with Android + iPhone).
- Kids-class FB ads (Seksaa Tech): 9:16 only, 45-60 s, Dara, style 2 bright mixed with REAL class footage
  (~/Documents/Videos/KidsActivity, temp/future_creators), no music (user adds), no captions, no prices/stats,
  contact from contact.py (EMAIL_TECH). Template: ad_motion/kids_coding_ad.
- Recording with Dara: CANDS=3 (≈2 min per take), one recording at a time (GPU/memory), back up `vo` before any
  re-record, and if a re-take is worse keep the earlier take. A line too fast for its text = a skipped phrase:
  re-record it alone in a temp package (one line per chunk) and copy the wav in.

## Workflow for every video (user rule 2026-12-11)
1. Script first: write `<pkg>/script.json`, show it, and WAIT until the user accepts it (they often edit it).
   Nothing is recorded or rendered before that.
2. Auto review before recording: `../.venv/bin/python lab/review.py <pkg>` (script lint: ids, chunk <= 400, no ៖,
   no Latin in VO, term rules, scenes exist; the package tests; contact sheets of every scene in the video's format).
   Look at every sheet frame (cropped / overlapping labels, empty space, wrong facts). Fix and re-run until
   `RESULT: PASS`, then tell the user the review passed.
3. Only then record the VO (`khmer-vo` skill) and render (16:9 only, see Video).
4. C/C++ programming lessons (`prog_*`) also get an English tutorial PDF next to the videos:
   write `<pkg>/handout.json` (English only, same facts as the script; code from `assets/sim/*.ino`,
   Serial Monitor output as text) and run `../.venv/bin/python lab/tutorial_pdf.py <pkg>`
   -> `<Video dir>/<Name>_EN.pdf`. Test: `lab/test_tutorial_pdf.py`. Look at the pages before reporting.

## Video
- Videos are 16:9 ONLY (user 2026-12-24; replaces the old "both formats" rule). Do not build, review or render 9:16, and do
  not ask about it. Make 9:16 only when the user asks for it for that video, or for Facebook ads whose own rule here says
  9:16 (e.g. kids-class ads); then keep the safe area clear of FB bars.
- Contact info (phone/Telegram, email) only from `ad_motion/contact.py` (EMAIL = SeksaaHub, EMAIL_TECH = Seksaa Tech kids videos).
- iInvited footage comes from the e-invitation session (labs97/e-invitation, via SendMessage). Every request for partner-console
  or mobile-app recordings must say: use that project's QA accounts (partner console + app test accounts). No new accounts and
  no passwords (user rule 2026-12-13).
- Kit explainers: content from kit.seksaatech.com, script approved by the user first, < 2 min, kit figures whole
  (check each for errors; redraw a wrong one).
- No fade-in from black: frame 0 is the first shot, fully visible (user 2026-12-16). Reference cards/photos in the
  first scene are on screen from frame 0 (no pop-in). Check the first frame of every render.
- Never render a cut-off VO line: read the words check at the end of `vo_report.txt` (MISSING WORDS -> `ONLY=<chunk>`).
  ASR false alarms: numbers heard as digits (១៣, ២៣) or សូន for សូន្យ; say so to the user and ask them to listen.
  A line that is "too fast" on every take (rejected, no wav): pick a candidate the ASR check hears whole, slow it with
  ffmpeg `atempo` (keeps pitch) to ~14 cps, `ldr_vo.trim`, write `<id>.wav`; tell the user which line and the time.
- Never overwrite the user's files: copy their script to `<pkg>/brief.json`, write our version as `script.json`;
  before re-editing our files keep a `_v1` copy (scenes, VO dir `vo_v1`).
- Stock B-roll (user rule 2026-12-17): to look more professional, real footage may be inserted where it fits.
  - Vecteezy free videos (vecteezy.com/free-videos): Free License = ATTRIBUTION REQUIRED (credit "Video by Vecteezy" /
    creator in the post caption + SOURCES.txt), production budget <= $1,000, one project per download, keep files <= 30
    days, no standalone redistribution, never show depicted people in a bad light, skip "Editorial Use Only" clips.
    Without attribution it needs Pro: ask the user.
  - Shutterstock is NOT free: use a Shutterstock clip only if the user has licensed and downloaded it; never use
    watermarked previews.
  - The user downloads (or signs in by hand); never handle passwords or create accounts.
  - Save clips in `<pkg>/assets/stock/` and log URL, license and credit in `<pkg>/assets/SOURCES.txt`. Check every clip
    for wrong facts, other brands' logos and readable text before use; tell the user which clips need credit.

## Motion style (every video names one; if the user didn't, ASK "Motion style 1, 2, 3 or 4?")
- 1 `clean` (apple-style, apple, clean, tech): dark navy gradient, glow, glossy parts, spring motion, blur-in text, slow push-in
- 2 `bright` (kurzgesagt-style, colorful, cartoon, explainer): cream bg, thick outlines, flat color, bounce/squash, pop pills
- 3 `cinematic` (3d, film, movie): 3D-lit parts + reflection, bokeh, sparks, light leak, grain, letterbox, slow dolly
- `clean` is built: `ad_motion/clean/clean_theme.py` (`apply(R)` + helpers; first used by `capacitor/`). Fixed overlays (logo) via `R.OVERLAY`, never inside a scene (doubles in dissolves).
- `bright` is built: `ad_motion/bright/bright_theme.py` (pure helpers: background, pill, box, phone, pop, confetti,
  circle_wipe…; first used by `iinvited_lib/render_lib.py`).
- `cinematic` is built: `ad_motion/cinematic/cinematic_theme.py` (background bokeh, glossy phone + reflection, tilt,
  photo_card, blur_in titles, sparks, light_leak, dissolve, finish = grain/vignette/letterbox; subtitles go in the 16:9
  bar). First used by `iinvited_lib/render_cine.py` (reuses render_lib's VO/timing/SFX, overrides scenes).

- 4 `lab` (real hardware, electronics lesson, kit, micro:bit): dark workbench, real kit images (≤1.8x, sharpened),
  leader-line callouts on the real parts, pin rings, wire pulses, scope inset. Being built: `ad_motion/lab/lab_theme.py`
  (first used by `microcontroller/`). No subtitle bar in lab videos (user rule; `lab_theme.SUBTITLES = False`).
  - Simulation rule: when a scene needs a working circuit, screen-record a Tinkercad Circuits simulation with
    Playwright (`lab/tinkercad_rec.py`, persistent profile; user signs in by hand, never handle their password).
    Tinkercad account: seksaathinkercatseksaa@gmail.com, signed in by EMAIL (Personal accounts), never "Sign in with Google"
    (Google blocks the automated window). After that one sign-in the profile keeps the session: reuse it
    (`tinkercad_rec.py launch`) without asking; ask the user only if Tinkercad shows the login page again.
    Hide the code panel unless the lesson is about that language; show it in a lab "monitor" panel, chrome cropped.
    Changing Arduino code: `lab/tc_code.py <file.ino> [--no-start]` (switches Blocks -> Text, types real keystrokes;
    pasting or CodeMirror setValue only changes the screen). Record from power-on with
    `tinkercad_rec.py record N out.mp4 --start`; crop the Uno with `lab/tc_crop.py` (finds the board).
    Clear the Serial Monitor before recording it.
    Show the REAL Tinkercad screen (user rule 2026-12-12): `lab/tc_serial.py <ino> <sec> raw.mp4` records the
    whole page at a fixed 1920x1080 layout (code panel + Serial Monitor open, fit view, debugger popup hidden,
    writes raw.json with the monitor rect), then `lab/tc_screen.py ingest raw.mp4 <pkg>/assets/sim/<n>_screen.mp4
    [--board]`. The first sim scene of each sketch calls `tc_screen.establish(...)`: page in a browser frame, then a
    zoom onto the Serial Monitor / board that hands over to the cropped monitor panel.
    Building a circuit (no hand work): `lab/tc_build.py` drives the open editor tab at the 1920x1080 layout -
    `add_part(pg, "LED", x, y)` drags from the Components panel, `wire(pg, (part, "D13"), (part, "Terminal 1"))` clicks
    terminal to terminal (terminals from the SVG `g.cgfx__terminal`), `set_resistance`, `set_led_color`, `wire_color`.
    Make a NEW design per project (dashboard Create > Circuits) so older lessons keep the bare "Arduino Uno" design.

## Style 6 `quantum` (social-media science explainer, look of ad_motion/quantom.mp4 - our own art, never copied)
- Keywords: quantum style, quantom, "like the quantum video", fast explainer -> style 6. BLACK background, NO subtitles
  (user 2026-12-12); the engine shortens Dara's long pauses (render_quantum.tighten). Voice: Dara (`VOICE=dara`, style
  `explainer`). Light grey studio bg, glossy code-drawn hero objects that animate with the VO, stick-figure guide with the
  Seksaa logo head, Khmer title + outlined pills/numbered chips, word-by-word karaoke captions (yellow = spoken phrase).
- Theme `ad_motion/quantum/quantum_theme.py`, engine `quantum/render_quantum.py` (package = script.json + `<x>_scenes.py`
  with SCENES/CUES, `c.at("<Khmer phrase>")` = when Dara says it; test asserts every cue phrase exists). First package:
  `ad_motion/elec_units/` (V/A/Ω/W). Same workflow: script accepted -> `lab/review.py` PASS -> VO -> render 16:9.

## Style 7 `sync` (two-screen: "web + phone", "sync style"; user 2026-12-21)
- Blush-pink bg + dot grid, laptop + phone drawn in code holding REAL recordings, pulse along an arc = live sync, glides (no bounce).
  Theme `ad_motion/sync/sync_theme.py`; first package `ad_motion/iinvited_web/` (pulses timed to the real edit times of the recording).

## Screencast style 5 (Tinkercad / MakeCode / Scratch screen recordings)
- One style for all three tools: `ad_motion/screencast/` (driver per tool, shared recorder/camera/effects/timeline).
  Keywords: makecode, scratch, block coding, screencast, "like Logic With Microbit" -> style 5; use the
  `screencast-video` skill. MakeCode driver built (pilot `ad_motion/mk_logic/`); Tinkercad + Scratch drivers next.
- Same account and browser for every tool (user rule 2026-12-12): the persistent Playwright profile from
  `lab/tinkercad_rec.py` and the Seksaa Tech account seksaathinkercatseksaa@gmail.com. MakeCode and Scratch editors
  record without signing in; if a tool needs a sign-in, the user signs in by hand once with that email (never
  "Sign in with Google" in the automated window, never type or store a password).

## Every ad looks NEW (hard rule, user 2026-12-21)
- Never reuse the previous ads' look: backgrounds, motion style images, AND the invitation template shown in the
  recordings. Facebook (and viewers) must not recognise "the same video" again. Brand constants only stay the same
  (logo, brand pink, end card store badges + iinvited.io).
- iInvited: check `ad_motion/iinvited_lib/TEMPLATES_USED.md` before asking e-invitation for recordings; ask for a
  template no earlier ad used (name it in the request) and add the new ad's templates to that log.
  Burned: the maroon/gold "SN" Nosantra template (Dara & Sokha), used in the web ad and the security ad.
## One purpose per ad (user 2026-12-22)
- Every ad has ONE purpose, written as a purpose card in `<pkg>/purpose.json` (purpose, audience, one message,
  format, ending) and approved with the script. The purpose picks the rest:
  - app install: one feature, 15-30 s, raw full-screen phone / before-after / fast "3 reasons"; ends on store badges.
  - partner sign-up: shop owners, 30-45 s, owner story / "day in the shop"; ends on Telegram / partner portal, no badges.
  - branding: name + feeling, short, few words, no feature list, no prices; ends on logo + iinvited.io (web) AND the
    App Store / Play Store badges (user 2026-12-22).
- Change the FORMAT, not only the skin: log purpose + format per ad in `ad_motion/iinvited_lib/TEMPLATES_USED.md`;
  no two ads in a row share a format.
## FREE FIRST (hard rule, user 2026-12-21)
- Always use the free way first, and keep using free until it really does not work: code (motion engine, Pillow,
  ffmpeg), the user's own assets, free stock, the 4090 PC. Paid services (fal.ai, any API that charges) only after a
  free attempt was made and shown to fail; then ask the user, with the reason, the plan and the exact cost, before
  spending. Even when the user names a paid tool, say first if a free way can do it. Never pass `--yes` on your own.
## AI B-roll (user 2026-12-21): `ad_motion/ai_video/` (read its README)
- Two backends picked per shot by `"model"`: GPU PC (RTX 4090, ComfyUI, free/private): `ltx2`, `wan22`, `wan22_5b`,
  `wan22_s2v` (lip-sync). fal.ai (paid, Mac, FAL_KEY in .env): `kling3`, `wan27`, `ltx25`, `h3_lipsync` (lip-sync
  default), `kling_avatar`. Veo is not on the Gemini API any more (Omni replaced it): not built.
- `<pkg>/ai_shots.json` -> `yarn ai:gen <pkg> --dry` (show the plan + cost to the user) -> `yarn ai:gen <pkg>`.
  `"line": "<vo id>"` ties a shot to a VO line (lip-sync speaks it; B-roll takes its length). Never pass `--yes`
  or raise AI_BUDGET_USD without the user's OK (it spends their money). Clips are silent; lip-sync also writes
  `_preview.mp4` with the VO: the user checks the mouth sync.
- Same rules as stock: English prompts, no Khmer/logos/prices in clips, never in place of real circuits or real
  event footage. Presenters: an invented face or a consenting person only. fal = generic content only (no student
  photos, client screens); private material only on the 4090.

## Git
- `.gitignore` keeps only code + config. Never commit media, `out/`, VO takes, `.env`, or browser login profiles
  (`lab/.tinkercad_profile`, `*/clips/profile`). `requirements.txt` = pinned `.venv`.
- Setup is Yarn 4 (user 2026-12-21; `.yarnrc.yml` with `nodeLinker: node-modules`, Node from `.nvmrc`): `yarn install`
  runs `scripts/setup.mjs` (.venv 3.11 + requirements + Playwright + .env; `SETUP=light` for the ComfyUI PC).
  Yarn 4 hides postinstall output and does not log pip errors: re-run setup with `yarn setup` to see them. Scripts: `yarn test`, `yarn review <pkg>`, `yarn vo ...`,
  `yarn ai:gen <pkg>`, `yarn ai:ping`, `yarn py <args>` (runs .venv python in ad_motion/). After adding a Python
  package, refresh `requirements.txt` (`.venv/bin/pip freeze > requirements.txt`).

## Pointers
- Voice spec: `docs/superpowers/specs/2026-12-09-voice-style-presets-design.md`
- Presets: `ad_motion/voices/maly/styles/<style>/` (rebuild: `vo_style/build_presets.py`)
