# LDR Sensor lesson — cinematic remake (design)

Date: 2026-12-07
Status: approved by user 2026-12-07
Source: `/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/1_LDR_Sensor_Video/lastest_LDR_Sensor.mp4`
(4:50, 2560×1440 @ 50 fps, AAC). Also in that folder: `Slide_LDR_Sensor.pptx`, `LDR_Diagram.jpg`.

## Intent

Re-make the Seksaa Tech Academy LDR lesson with the same teaching content, but as a
cinematic science video: polished motion graphics instead of static slides, smooth
flow between sections, and a Tinkercad walkthrough that kids can actually follow.
Audience: Seksaa students aged 7–15 who will **build the circuit themselves** in
Tinkercad after watching. Narration is a **new Khmer voiceover**.

## Goals
- Same lesson structure and facts as the original: What is an LDR → How it works → Experiment.
- Science part looks like a science documentary: dark navy, gold light, depth, camera moves, particle-level animation.
- Experiment part is easy to follow step by step: every click is visible, readable, and named.
- One consistent Khmer voice for the whole video.

## Non-goals
- No new lesson content beyond the original (no extra sensors, no Arduino version).
- No English version in this pass.
- No re-recording of Tinkercad (approach A chosen).

## Anti-goals (failure even if it renders)
- A student pausing the video can't tell which hole / pin a wire goes into.
- Code blocks that can't be read or copied.
- Using the borrowed third-party animation clip (orig 1:00–1:40, burned-in English subs) — must be fully replaced by our own animation.
- Tone/voice jumping between lines (see VO method below).

## Approaches considered (for the Tinkercad experiment)
- **A. Re-edit the existing screen recording — CHOSEN.** Cut dead time, speed-ramp drags/searches, zoom & pan into the 2560×1440 footage on the action, add callouts and step cards, wrap in the brand look. Students see the exact UI they'll click. Limitation: fixed footage quality.
- B. Fully animated stylised breadboard build. Most cinematic, but doesn't match the real Tinkercad UI — kids get lost. Rejected: works against the "build it yourself" purpose.
- C. Re-record Tinkercad cleanly, then edit like A. Best quality, costs the user a recording session. Kept as fallback only if A's footage is too soft somewhere.

## Constraints / existing tooling
- Build on the existing pipeline in `khmer-tts/ad_motion/`: PIL frame scenes + ffmpeg (see `margin/scenes.py`, `seksaahub/seksaahub_scenes.py`), `script.json` lines of `{id, scene, vo, caption}`.
- Khmer VO: VoxCPM2 cloned from the Maly voice (`voices/maly/reference.wav`). Generate the **whole script as ONE take** with `gen_vo_full.py maly`, split with `split_vo.py`, render with `PAD_AFTER=0`. Never per-line generation.
- Font: `ad_motion/fonts/KantumruyPro.ttf` (Khmer + Latin).
- Brand: Seksaa Tech — navy `#082B51`, gold `#E9A230`, logo `ad_motion/assets/seksaa_logo.jpg` (navy on white → put on a white badge over dark bg). Khmer brand name: សិក្សាថិច.
- Contact on end card: import from `ad_motion/contact.py` (012 555 080, info@seksaahub.com).
- Output: 16:9, 1920×1080, 30 fps (lesson format, matches source aspect).

## Structure (target ≈ 4:00–4:30; final length follows the VO)

| # | Section | Source | Treatment |
|---|---------|--------|-----------|
| 1 | Cold open | new animation | Dark scene, a streetlight flickers on as dusk falls; question "How does it know it's dark?" → title "LDR Sensor" with Seksaa logo sting |
| 2 | Outline | slide 2 | Three chapter cards slide in (I / II / III), each with an icon |
| 3 | What is an LDR? | slide 3 | Rotating 3D-look LDR + LDR module, labels draw on; definition in Khmer captions |
| 4 | Anatomy | `LDR_Diagram.jpg` / slide 4 | Camera "flies in" to the LDR: labels for electrodes, photoconductive track (CdS zig-zag), ceramic base, coating, leads, drawn one by one; schematic symbols shown |
| 5 | How it works | new (replaces borrowed clip) | Macro view of material: dark = electrons locked, resistance high (meter shows big Ω); light photons rain in → electrons freed, current flows, Ω drops; light off → returns to high. Live resistance gauge on screen |
| 6 | Real-world uses | new | Streetlight at dusk, phone auto-brightness, garden light — short montage |
| 7 | Experiment title | slide | Chapter card III with a light sweep |
| 8 | Components | slide "Component list" | Each part (micro:bit, extension board, resistor, breadboard, LDR, LED) enters one at a time with name in Khmer + English |
| 9 | Connections | slide "Connection" table | Animated pin map: LDR→P0 (analog in), LED→P1 (digital out), 3.3V, GND — lines draw from parts to pins; values from the original table |
| 10 | Tinkercad build | screen recording 2:24–4:10 | See "Tinkercad edit" below |
| 11 | Code | redrawn | Clean re-drawn MakeCode blocks, assembled block by block (footage is unreadable) |
| 12 | Simulation | screen recording ~4:16–4:50 | Zoom on light slider + LED; split view with animated resistance/analog value; slow-mo on the moment LED switches |
| 13 | Recap + end card | new | 3-line recap, challenge question to the viewer, Seksaa logo + contact |

## Tinkercad edit (section 10)
Source timestamps (from the recording):
- 2:24 dashboard → Create → Circuits; 2:28–2:40 new design, search "micro"
- 2:40 place micro:bit with breadboard; 2:44 breadboard
- 2:48–2:52 photoresistor; 2:56–3:04 resistor, set 1 kΩ; 3:08 LED (red)
- 3:12–3:24 green signal wires; 3:28–3:40 black GND wires; 3:44–3:56 red 3.3V wires; 4:00–4:08 orange wire
- 4:12 code panel (≈1.5 s visible); 4:16 start simulation; 4:20–4:50 drag light slider

Treatment per step:
- Step card overlay "ជំហាន N / 8" + short Khmer label.
- Crop/zoom (Ken Burns between keyframes) to the area being clicked; never show browser chrome or bookmarks bar.
- Gold ring/arrow on the target pin or hole at the moment of the click; hold a freeze-frame ~1 s after each part/wire is placed so kids can pause and copy.
- Speed-ramp: dragging and searching at 2–4×; placing and wiring at 1×.
- Wire colour legend chip (green = signal, black = GND, red = 3.3V, orange = …).
- Light frame/vignette in the brand style around the footage so it sits in the same world as the animations.

## Code (section 11) — exact program, read from the footage
```
on start:  show icon (smiley)
forever:
  if  read analog pin P0  ≥ 200  then
      digital write pin P1 to HIGH
  else
      digital write pin P1 to LOW
```

## Visual language
- Dark navy backgrounds with soft depth (gradient, subtle grid/particles); gold is "light/energy"; cool blue for electrons.
- Motion: eased camera pushes, parallax, light sweeps, match-cut transitions between sections (e.g. LDR track zig-zag → wire on breadboard).
- On-screen text is **key words and labels only (user decision)**, with no full subtitles. Key terms are bilingual where useful (LDR, P0, GND).
- Light background music bed + subtle whooshes; VO always on top (ducking).

## Narration
New Khmer script written from the original slides + what's on screen, kid-friendly language, ~as long as needed for clarity. One continuous Maly take, split per line, scenes timed to lines.

## Left to the builder
- Exact animation timings, easing, music choice, SFX.
- Exact zoom keyframes per Tinkercad step.
- Whether 2–3 scenes share a renderer or each is its own function.

## Decisions from builder review (builder's calls, marked)
- **Canonical source:** `lastest_LDR_Sensor.mp4` (the one the user named). `LDR_Sensor_Video_01.mp4` is ignored.
- **LED behaviour (checked in footage 4:24–4:50):** the LED lights when the light slider is moved toward dark and dims when it is bright, so it's a night light. Narration and the streetlight framing match. Re-check at full resolution while editing.
- **VO length (builder's call):** try ONE take for the full script first. If it hits `max_len` or the voice drifts, generate one take per chapter (Intro+I / II / III+outro) with the same reference and seed, splitting only at chapter cards where a music sting covers the join. Never per line.
- **Tooling (builder's call):** stay in Python, PIL, numpy and ffmpeg. "3D-look" means 2.5D: layered parallax, lighting gradients and a pseudo-3D LDR built from drawn layers. No Blender or Manim and no AI-generated stills. The real-world montage uses drawn stylised illustrations in the brand palette.
- **Anatomy art (builder's call):** redraw the LDR anatomy as our own vector-style art instead of animating over `LDR_Diagram.jpg`. Its origin is unknown, and a redraw looks more cinematic.
- **Script sign-off gate:** the Khmer narration script (`script.json`) goes to the user for approval before any VO is generated.
