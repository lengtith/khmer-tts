# iInvited Web + Sync ad (style 7 `sync`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** a 9:16 ~40 s Khmer ad (jukeleang_ref) in a new motion style 7 `sync`, rendered from real recordings, with placeholder screens until they arrive.

**Architecture:** `ad_motion/sync/sync_theme.py` = pure drawing helpers (background, laptop, phone, sync link + pulse, ring, pill, titles).
`ad_motion/iinvited_web/` = package: `web_scenes.py` (LINES, CUES, CLIPS, screen sources, SCENES), `render_web.py` (timeline,
frames, SFX cues, studio_mix audio, STILLS), `iinvited_web_vo.py`, `sheet.py`, `test_iinvited_web.py`. Self-contained engine
(no render_lib globals), reuses `cinematic_theme.font/title/put`, `iinvited/sfx.render_bus`, `iinvited_lib` logo + store badges.

**Tech Stack:** Python 3.11, Pillow (RAQM), numpy, soundfile, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-21-iinvited-web-sync-ad-design.md`

## Global Constraints
- 1080x1920, 30 fps, 9:16 only. Text inside y 230..1580 (FB safe area). No subtitles, no music.
- Frame 0 is the first shot, fully visible: NO fade-in from black.
- Logo only through the fixed overlay (drawn once in frame_at, never inside a scene).
- End card: iInvited logo, `iinvited.io`, App Store + Google Play badges. No phone/Telegram, no app. subdomain, no prices.
- Recordings (localhost:3000): blur boxes for any localhost/DEV text and amounts; QA names blurred.
- VO via `VOICE=jukeleang_ref -m vo_style.record iinvited_web iinvited_web documentary`; audio `vo_style.master.studio_mix`.
- Missing footage -> labelled placeholder screen (never fake UI), so review sheets work before recordings exist.

## Review Focus
1. VO longer/shorter than estimates -> every cue comes from `pt(c, lid, phrase)`; test asserts each CUES phrase is in the VO.
2. Scene transitions -> devices glide (shared layout interpolation), no hard pops at boundaries; test renders boundary frames.
3. Khmer titles wider than the canvas -> test measures every title sprite < 1000 px.
4. First frame -> test: frame 0 mean brightness close to frame 0.5 s (no black).
5. Placeholder vs real -> test passes with or without footage; a separate check lists missing recordings.

---

### Task 1: theme `sync_theme.py`
**Files:** Create `ad_motion/sync/sync_theme.py`
**Produces:** `background(size, t) -> RGBA`; `laptop(screen: Image, w) -> (RGBA sprite, (x0,y0,x1,y1) screen rect in sprite px)`;
`phone(screen, w) -> (sprite, rect)`; `link(img, p0, p1, pulse: float|None, alpha)`; `ring(img, x, y, k, r)`;
`pill(text, size, fill, fg) -> RGBA`; `tag(text) -> RGBA`; `placeholder(size, label) -> RGB`; colours `BLUSH, PINK, INK, WHITE`.
- [ ] Implement; smoke-render one composition to `iinvited_web/out/theme_probe.png` and look at it.

### Task 2: scenes + engine
**Files:** Create `iinvited_web/web_scenes.py`, `iinvited_web/render_web.py`
- Device layouts are keyframed per scene: `layout(scene, lt) -> {"laptop": (cx, cy, w, alpha), "phone": (...)}`; scene 0 ends where 1 starts, etc.
- CUES per line (Khmer phrases in script.json): 00 ពីមុន/តែលើទូរស័ព្ទ/ឥឡូវនេះ; 01 អេក្រង់ធំ/ស្អាត/សាមញ្ញ/ងាយប្រើ/ដោយខ្លួនឯង; 02 បង់ប្រាក់លើវេប/អេប៊ីអេ;
  03 កែលើកុំព្យូទ័រ/កែលើទូរស័ព្ទ/ផលិតដោយកូនខ្មែរ; 04 ទាំងលើវេប/សាកល្បង.
- Engine: timeline (LEAD 0.35, GAP 0.45, END_HOLD 2.5; 4.0 s placeholder per missing VO), STILLS=1, full render.
- [ ] STILLS=1 renders all scenes; look at them.

### Task 3: tests, sheet, VO script, review
**Files:** Create `test_iinvited_web.py`, `sheet.py`, `iinvited_web_vo.py`
- tests: cue phrases in VO; scenes == script scenes; titles < 1000 px; no Latin/digits in VO; frame 0 not black; every
  scene renders at 0/0.5/0.999; end-card text contains "iinvited.io" and not "app."; no contact.PHONE use.
- [ ] `../.venv/bin/python lab/review.py iinvited_web` -> RESULT: PASS; look at every sheet frame.
