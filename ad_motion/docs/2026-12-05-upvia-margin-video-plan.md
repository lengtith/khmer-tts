# Upvia "What is Margin?" Video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Render `ad_motion/Upvia_Margin_4x5_KH.mp4`, a ~100s 4:5 Khmer motion video that explains Gross, Contribution and Net margin and ends on "try Upvia".

**Architecture:** A new self-contained `ad_motion/margin/` package: `script.json` (VO + captions + scene keys), `scenes.py` (pure PIL drawing: background, header, caption bar, money bar, phone, end card; one `draw_<scene>(img, lt, dur)` per scene key), `render_margin.py` (timeline from VO clip lengths → frames piped to ffmpeg). VO uses the existing one-take Maly pipeline. `gen_vo_full.py`/`split_vo.py` get a `SCRIPT` env var and a per-script output folder so the Seksaa VO stays where it is.

**Tech Stack:** Python 3 in `/Users/sareuon/Projects/khmer-tts/.venv` (PIL with RAQM, numpy, soundfile, voxcpm), ffmpeg. There's no pytest, so the tests are plain-assert scripts run with `.venv/bin/python`.

**Spec:** `ad_motion/docs/2026-12-05-upvia-margin-video-design.md`

## Global Constraints
- 1080×1350, 30fps, libx264 crf 18 yuv420p, AAC 48k 192k, `loudnorm=I=-14:TP=-1.5:LRA=11` (same as `render.py`).
- Font: `ad_motion/fonts/KantumruyPro.ttf` via the RAQM layout engine (needed for correct Khmer shaping).
- Palette (sampled from the *Just Click* video in Task 1): cream bg, Upvia green, blue, coral, dark-green caption bar. Store the values in `scenes.py` as `CREAM, GREEN, BLUE, CORAL, CAPTION_BG`.
- VO: Maly, ONE take: `SCRIPT=margin/script.json .venv/bin/python gen_vo_full.py maly`, never per-line. Render with `PAD_AFTER=0`.
- Numbers (exact, from spec): sales 5,000; COGS 1,750 → gross 3,250 = 65%; other variable 500 → contribution 2,750 = 55%; fixed+interest+tax 2,500 → net 250 = 5%.
- The VO and caption text for lines 00–11 are copied exactly from the spec's script table. Captions use digits ($5,000, 65%), and the VO spells numbers as words.
- Upvia phone screen shows only: Sales, Costs, Gross / Contribution / Net margin. No other features.
- Do not modify or overwrite `script.json`, `render.py`, `voices/maly/full/*`, `vo/*` (Seksaa project files).
- Not a git repo: no commit steps.

## Review Focus
1. **Long Khmer captions overflowing the bar** (lines 03, 05, 07, 09 are long). Expect auto-shrink to ≥44px, then wrap to max 3 rows inside 960px. Test: `test_caption_fits` in Task 2.
2. **split_vo picking a wrong cut** so captions drift from speech. Expect a printed table of cuts vs expected ends. A human listens to each clip before rendering (Task 3 step).
3. **Mixed Latin + Khmer in one string** ("Gross Margin" inside Khmer) rendering with tofu boxes. Expect both scripts in KantumruyPro. Test: `test_mixed_script_renders` in Task 2 checks that no glyph comes out as the notdef box (rendered width of each word > 0, and the visual check of the stills).
4. **Total length > 120s.** Expect the render to abort with a message if the timeline exceeds 118s. Test: `test_timeline_under_limit` in Task 4.
5. **Money bar math drifting from the spec numbers** (e.g. 65% drawn as 0.65 of the wrong width). Test: `test_bar_fractions` in Task 2.

---

### Task 1: Script file, Upvia logo, palette, VO pipeline switch

**Files:**
- Create: `ad_motion/margin/script.json`
- Create: `ad_motion/assets/upvia_logo.png` (transparent, cropped from a full-res frame of `/Users/sareuon/Documents/Videos/upvia-aida/Upvia_Just_Click_4x5_KH_voice_hype.mp4` at t=20s, top-left logo area; key out the cream background)
- Modify: `ad_motion/gen_vo_full.py` (script path + out dir), `ad_motion/split_vo.py` (script path)
- Test: `ad_motion/margin/test_script.py`

**Interfaces:**
- Produces: `script.json` = list of 12 objects `{"id": "00".."11", "vo": str, "caption": str, "scene": str}`, with scene keys exactly
  `hook, formula, shop, gross, gross_kpi, contrib, contrib_kpi, net, net_kpi, recap, app, endcard`.
- Produces: env `SCRIPT` (path relative to `ad_motion/`, default `script.json`). When it is not the default, VO goes to `voices/<name>/<script stem parent name>/` → for margin: `voices/maly/margin/full.wav` and `voices/maly/margin/vo/<id>.wav`. `split_vo.py <outdir>` reads the same `SCRIPT` env.

- [ ] **Step 1: Write `test_script.py`.** Asserts: 12 lines; ids `"00"`…`"11"` in order; the scene keys equal the list above; every `vo` and `caption` is non-empty; the captions of 03/05/07 contain `"65%"`, `"55%"`, `"5%"` respectively; no `vo` contains an ASCII digit (numbers spelled out).
- [ ] **Step 2: Run** `cd ad_motion && ../.venv/bin/python margin/test_script.py`. Expected: FileNotFoundError.
- [ ] **Step 3: Write `script.json`** with the VO text copied from the spec table. Captions are short Khmer, one or two lines, with the digits, e.g. 03 → `"Gross Margin\nលក់ $5,000 − ថ្លៃដើម $1,750 = 65%"`.
- [ ] **Step 4: Run the test.** Expected: prints `ok`.
- [ ] **Step 5: Patch the VO scripts** (`SCRIPT` env, out dir rule above; behaviour with no env is unchanged). Check: `../.venv/bin/python -c "import ast;ast.parse(open('gen_vo_full.py').read());ast.parse(open('split_vo.py').read())"`, and `git`-free diff review that the defaults still point to `script.json` and `voices/<name>/full`.
- [ ] **Step 6: Extract the logo and sample the palette** from that frame. Save the PNG and print the RGB values for the cream bg, the green logo, the caption bar, the blue and coral glows. Check: open `assets/upvia_logo.png` over a dark and a light background and confirm the edges are clean.

### Task 2: Drawing primitives (`scenes.py`, part 1)

**Files:**
- Create: `ad_motion/margin/scenes.py`
- Test: `ad_motion/margin/test_scenes.py`

**Interfaces:**
- Consumes: `assets/upvia_logo.png`, `fonts/KantumruyPro.ttf`.
- Produces:
  - `W, H, FPS = 1080, 1350, 30`; colour constants above; `NUMBERS = {"sales":5000,"cogs":1750,"gross":3250,"var":500,"contrib":2750,"fixed":2500,"net":250}`
  - `font(size:int, weight:str="Bold") -> ImageFont`
  - `ease(t)`, `ease_out_back(t, s=1.6)` (same formulas as `render.py`)
  - `background(t:float) -> Image RGBA` (cream + 3 slowly drifting blurred glows; cache the glow sprites)
  - `header(img, step:int|None, title_en:str, sub_kh:str, sub_color, lt:float)`: logo top-left (x=48,y=48, h=64), step dots 1-2-3 top-right (active dot filled with that step's color), headline at y≈150 (EN Bold 76px, dark green) with the Khmer subline under it, slide-in over 0.5s
  - `caption_bar(text:str) -> Image RGBA`: dark-green rounded bar, width 984, white Khmer text, size 52 auto-shrinking to ≥44, wraps to ≤3 rows
  - `money_bar(img, box:tuple, segments:list[tuple[label:str, value:float, color, alpha]])`: horizontal stacked bar scaled so `NUMBERS["sales"]` = full width; segments that have been "cut" render as hatched grey
  - `bar_fractions() -> dict`: `{"gross":0.65,"contrib":0.55,"net":0.05}` computed from `NUMBERS`
  - `count_text(v_from, v_to, k, fmt)`: eased number for the count-ups
  - `phone(img, center:tuple, scale:float, draw_screen:callable)`: Just-Click-style phone frame (dark-green bezel, rounded, white screen with the Upvia header)
  - `paste_alpha(base, over, xy, alpha)` (as in `render.py`)

- [ ] **Step 1: Write the tests:**
  - `test_bar_fractions`: equals `{"gross":0.65,"contrib":0.55,"net":0.05}` (to 1e-9).
  - `test_caption_fits`: for every caption in `script.json`, `caption_bar(c).width <= 984` and height ≤ 3 rows (`<= 3*int(44*1.55)+50`).
  - `test_mixed_script_renders`: drawing `"Gross Margin ជាអ្វី?"` with `font(52)` gives a bbox wider than drawing `"Gross Margin"` alone, and each word has width > 0.
  - `test_background_size`: `background(0).size == (1080,1350)`.
- [ ] **Step 2: Run** `../.venv/bin/python margin/test_scenes.py`. Expected: ImportError.
- [ ] **Step 3: Implement the signatures above in `scenes.py`.**
- [ ] **Step 4: Run the tests.** Expected: `ok`.
- [ ] **Step 5: Visual check.** Write `margin/out/primitives.png` (background + header step 1 + a money bar + caption 03 + empty phone). View it next to `uj_20.jpg` (the *Just Click* frame) and fix any mismatch in colour or layout.

### Task 3: Generate the Maly VO (one take)

**Files:** output only: `voices/maly/margin/full.wav`, `voices/maly/margin/vo/00..11.wav`

- [ ] **Step 1:** `cd ad_motion && SCRIPT=margin/script.json ../.venv/bin/python gen_vo_full.py maly`. Expected: `full take ~85–110s`, then 12 split lines printed.
- [ ] **Step 2:** Check: every clip is 2–14s long and each cut is within 2.5s of the expected end (from the printed table). If not, rerun with seed `4321`, then `777`.
- [ ] **Step 3:** Transcription check. Concatenate the clip starts/ends into `margin/out/vo_check.txt` (id, duration) and play a few boundaries (03→04, 07→08) by ear, or tell the user to listen, before rendering the final.

### Task 4: Scenes + renderer

**Files:**
- Modify: `ad_motion/margin/scenes.py` (add the scene functions)
- Create: `ad_motion/margin/render_margin.py`
- Test: `ad_motion/margin/test_render.py`

**Interfaces:**
- Consumes: everything from Task 2; `script.json`; `VO_DIR` (default `voices/maly/margin/vo`).
- Produces:
  - `SCENES: dict[str, callable(img, lt:float, dur:float)]` for the 12 keys. Content per scene (from the spec's visual column):
    - `hook`: register "+$" pops (count up to $5,000), then a wallet that shakes empty with a "?" mark; header without a step: "Sold a lot. Money gone?"
    - `formula`: "What is a Margin?" — `Profit ÷ Revenue = %` builds term by term
    - `shop`: coffee-cup card "Coffee shop · 1 month", full $5,000 bar grows in
    - `gross` / `contrib` / `net`: header step 1/2/3 (green/blue/coral), the bar from the previous state, the new slice slides off with a label (−$1,750 beans·milk·cups / −$500 delivery app·packaging / −$2,500 rent·salaries·utilities·interest·tax), then the big % counts down 100→65 / 65→55 / 55→5
    - `*_kpi`: the same bar stays, and a KPI tag card pops in: "Are my prices right?" / "Is each sale & promo worth it?" / "Is my business healthy?" (EN + Khmer)
    - `recap`: three cards stacked (G 65% · C 55% · N 5%), each with its KPI question, staggered in
    - `app`: phone with the Upvia screen "This month": Sales $5,000, Costs $4,750, then three margin bars filling to 65/55/5
    - `endcard`: Upvia logo large, "Try Upvia today" / "សាកល្បងប្រើ Upvia ថ្ងៃនេះ", green pill button pulsing; held +1.6s
  - `build_timeline(durs:list[float], lead=0.3, end_hold=1.6) -> list[tuple[start, dur]]` and `total_len(timeline) -> float`
  - CLI: `python margin/render_margin.py [out.mp4]`; env `STILLS=1` writes one PNG per scene at 70% of its duration to `margin/out/stills/` and exits.
  - Frame = `background(gt)` → scene draw → `header` → caption bar (bottom, y center = H−150, timed to VO start, out-fade 0.18s) → 0.25s cross-fade between scenes (no white flash). Audio = VO clips placed at their starts, normalised to 0.92 peak, no music.
  - The render aborts with `SystemExit("timeline 1xx s > 118 s")` if the total is over 118s.

- [ ] **Step 1: Write the tests:**
  - `test_timeline_under_limit`: `total_len(build_timeline([9.0]*12)) == 0.3+108+1.6`, and calling the render guard on `[11.0]*12` raises SystemExit.
  - `test_build_timeline_contiguous`: each start equals the previous start + dur.
  - `test_all_scenes_draw`: for every key in `SCENES`, calling it on `background(0)` at `lt` in `(0, 0.5*dur, dur)` with `dur=6` raises nothing, and the image is still 1080×1350.
- [ ] **Step 2: Run** `../.venv/bin/python margin/test_render.py`. Expected: ImportError.
- [ ] **Step 3: Implement the scene functions and `render_margin.py`.**
- [ ] **Step 4: Run the tests.** Expected: `ok`.
- [ ] **Step 5: Stills check:** `STILLS=1 ../.venv/bin/python margin/render_margin.py`, then view all 12 PNGs. Check: no clipped text, the % on each scene matches the numbers above, nothing overlaps the caption bar.

### Task 5: Final render + delivery

**Files:** `ad_motion/Upvia_Margin_4x5_KH.mp4`, copied to `/Users/sareuon/Documents/Videos/upvia-aida/Upvia_Margin_4x5_KH.mp4`; `ad_motion/margin/fb_post.md`

- [ ] **Step 1:** `cd ad_motion && PAD_AFTER=0 ../.venv/bin/python margin/render_margin.py Upvia_Margin_4x5_KH.mp4`
- [ ] **Step 2: Verify:** ffprobe shows 1080×1350, 30fps, duration < 120s, and an audio stream. Pull frames at the midpoint of each scene into a contact sheet (`margin/out/contact.jpg`) and view it. Spot-check the A/V sync by extracting 3s around the starts of 03 and 07.
- [ ] **Step 3: Write `fb_post.md`:** the Facebook post caption in Khmer (+ short EN line) in the founder's voice ("As the founder of Upvia…"), the 3 margins in 3 bullets, a CTA to try Upvia, 3–5 hashtags.
- [ ] **Step 4:** Copy the mp4 into `upvia-aida/` and report the paths and duration to the user.
