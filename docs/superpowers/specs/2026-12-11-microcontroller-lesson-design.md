# Microcontroller lesson (Seksaa Tech) + "Lab" motion style — design

Date: 2026-12-11 · Package: `ad_motion/microcontroller` · New theme: `ad_motion/lab/lab_theme.py`

## Intent
Recreate the idea of LinkedIn Learning's "Introduction to MicroPython and Physical Computing — 1.02 Microcontrollers"
(3:28, flat grey slides) as an original Seksaa Tech Khmer lesson. It must be **language-agnostic**: one reusable
"What is a microcontroller?" video that plugs into any Seksaa Tech course (blocks, MicroPython, Arduino C++…).
Our own script and visuals; we do not translate their narration line by line or copy their slides.

## Goals
- Explain, in order: microcontroller = processor + memory (Flash keeps the program, RAM is wiped at power-off/reset);
  pins / GPIO and pin numbers; output vs input with real parts; digital vs analog; ADC / DAC; the blink idea as
  language-neutral steps.
- Real hardware look ("Lab" style), built as a reusable theme for later electronics lessons.
- 16:9 lesson + 9:16 Facebook (FB-safe area), Khmer subtitles, Maly `tutorial` voice.
- Length ~2:00–2:30.

## Non-goals
- No code in any language (no `machine.Pin`, no Arduino sketch). Courses add their own code lesson after this.
- No cartoon/flat illustration look (user rejected style 2 for this).
- No board comparison montage (Arduino/ESP32/Pico) — user chose micro:bit only.

## Anti-goals (fail even if it renders)
- A wrong hardware fact on screen (e.g. claiming micro:bit has a built-in DAC — it does not; see Facts).
- Parts that look pasted-on/blurry: low-res photos blown up past their native size.
- Labels or pin numbers unreadable because of effects.

## Approaches considered
1. **New "Lab" style — chosen.** Real part images on a dark bench, crisp annotation overlays on the real hardware.
   Reusable for all future electronics lessons.
2. Cinematic (style 3) with real photos — rich but bokeh/flares/grain/letterbox fight legible labels.
3. Clean (style 1) with photos swapped in — fastest, but its glossy navy look was made for drawn parts; photos look pasted.

## "Lab" motion style (style 4, new)
- **Background:** dark workbench / ESD-mat (deep charcoal-teal, subtle grid or mat texture, soft vignette), soft top
  key-light pool behind the hero part. Procedural (no stock texture needed).
- **Parts:** real images, contact shadow underneath, gentle float-in (ease-out, slight scale 0.96→1), never upscaled
  past native resolution.
- **Annotations:** thin bright leader lines (cyan/white) that draw on, ending in a dot on the real feature, with a
  label chip (Khmer + English term). Pin highlight = pulsing ring on the actual pin.
- **Signals:** glowing pulse travelling along a drawn wire (output: board → part; input: part → board).
  Digital = square-wave trace; analog = smooth sine trace on a scope-style inset panel; bits shown as `1010…`.
- **Camera:** slow push-in / pan across the hero board (no shake), capped so photos stay ≤ native scale.
- **Type:** title chip top-left, Khmer subtitle bar bottom (16:9) / above FB bottom bar (9:16).
- **Brand:** Seksaa Tech logo end card + contact from `contact.py` (`EMAIL_TECH`).
- Theme API mirrors `clean_theme`: `apply(R)` + helpers (`bench_bg`, `part`, `callout`, `pin_ring`, `wire_pulse`,
  `scope`, `bits`, `title_chip`, `step_flow`).
- After this video: add style 4 `lab` to CLAUDE.md motion-style list.
- **Simulation rule (user, 2026-12-11):** when a scene needs a working circuit, use a **Tinkercad Circuits
  simulation** (https://www.tinkercad.com/) screen-recorded with **Playwright**:
  - Persistent browser profile (`ad_motion/lab/.tinkercad_profile/`); the user signs in to Tinkercad once by hand
    in that window — never store or type their password.
  - Record at 1920×1080 viewport (Playwright `record_video`), open the design, hide the code panel (lessons stay
    language-agnostic unless the course is about that language), zoom to fit, start simulation, record N s.
  - Save to `<pkg>/assets/sim/<name>.webm` → convert to mp4/frames; never reuse someone else's public design
    without the user's OK.
  - In the video the sim plays inside a lab-style "monitor" panel on the bench (not raw full-screen browser),
    with a small chip "Tinkercad simulation", browser chrome cropped off, never upscaled past capture size.
  - This lesson: one sim — micro:bit + LED on P0 blinking (0.5 s on / 0.5 s off) — shown in `blink_steps`
    beside the step diagram, LED in sync with the active step.

## Assets
- Hero board: `ad_motion/ldr/assets/photos/microbit.png` (474×381; has printed labels: processor, pins, USB,
  speaker…) and `extension_board.png` (537×369; numbered pins P0–P20, GND/VCC rows). Max on-screen size ≈ native
  (≈45% of 1080p width). No full-screen macro close-ups; push-in stays within that limit.
- Parts from kit.seksaatech.com `/assets/image-icon/`: `LED-icon.png`, `Electronic-Switch.png` (button/switch),
  `Temperature-Sensor.png`, `DC-Motor.png`, `Oscilloscope.png`, `Breadboard.png`, `Jumper-wire.png`
  (+ `Potentiometer.png` as an analog-input example). Copy into `microcontroller/assets/` with a SOURCES.txt.
- Speaker: kit has none — use the micro:bit's own on-board speaker (labelled on the photo) via a callout.
- Inside-the-chip view (processor / Flash / RAM): drawn by the theme as a clean "x-ray" panel that zooms out of the
  micro:bit's processor — not a photo.

## Facts to keep straight (micro:bit V2)
- Processor nRF52833: 512 KB Flash, 128 KB RAM (can show as small on-screen numbers).
- Analog input (ADC) on pins such as P0, P1, P2. **No DAC** — analog-style output is made with PWM.
  So: ADC is shown inside the micro:bit; DAC is explained as a general converter ("some boards have one built in,
  some use an external chip") and drawn as a separate block, not inside the micro:bit.
- Pins are referred to by number on the extension board: P0, P1, P2…
- Example wiring for scenes: LED on P0 (output), switch on P1 (input), temperature sensor on P2 (analog in).

## Scene outline (~2:15)
1. Hook (0:00–0:10) — micro:bit floats onto the bench: "this small board can read the world and control it."
2. Processor + memory (0:10–0:35) — callout on processor → x-ray panel: Processor, Flash (keeps program), RAM
   (wiped on power-off/reset; show power-off flicker clearing RAM).
3. Pins / GPIO (0:35–0:55) — micro:bit slots into extension board; pin row highlights; ring on P0; "GPIO = pin you
   can set as input or output; named by number."
4. Output vs input (0:55–1:20) — outputs: LED, motor, on-board speaker; inputs: switch, temperature sensor,
   potentiometer; arrows show direction.
5. Digital (1:20–1:35) — LED on/off with square-wave; switch up/down. "Only two states."
6. Analog + ADC/DAC (1:35–2:00) — temperature as smooth sine on scope inset → ADC → `1010` bits into board;
   reverse for sound via DAC block (with the "not every board has one" note).
7. Blink as steps (2:00–2:15) — language-neutral flow: set P0 as output → ON → wait 0.5 s → OFF → wait → repeat,
   real LED blinking in sync. Line: every language you'll learn tells the board exactly these steps.
8. End card — Seksaa Tech logo + contact.

## Process
1. Khmer script (chunks ≤ 400 chars, no ៖, terms per CLAUDE.md, English terms on screen only) → **user approves**.
2. Lab-style test frame 16:9 + 9:16 → **user approves look**.
3. VO via `khmer-vo` skill, `tutorial` style; read `vo_report.txt`, report STILL OFF chunks before rendering.
4. Render both formats → `~/Documents/Videos/seksaahub/Video_Tutorials/Microcontroller_Video/`.

## Left to the builder
Exact colors/texture of the bench, easing curves, SFX choice (subtle clicks/whooshes, reuse existing SFX), music
bed level, Khmer wording (subject to approval).
