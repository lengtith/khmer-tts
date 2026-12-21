# Capacitor explainer (KH) + motion style `clean`: short design

**Approved:** 2026-12-09. The script and the two terms were approved in chat with "ok". The user picked motion style 1 `clean`.

## Intent
- Third kit explainer, after the resistor, LED and diode videos.
- The first video that uses the new voice style `tutorial` and motion style `clean`.
- Under 2 minutes, made in both 16:9 and 9:16.

## Scope
Content comes from the kit lesson:
- what a capacitor is;
- capacitor vs battery;
- the bucket analogy;
- inside a capacitor: plates and dielectric;
- charging: electrons go on one plate and the other becomes +;
- the field / rubber band idea;
- fully charged;
- uses: flash, smoothing, timer;
- the Tinkercad fade experiment (Fig 7).

## Decisions
- **Khmer terms:** capacitor = កុងដង់; dielectric = ស្រទាប់អ៊ីសូឡង់, with "Dielectric" on screen.
- **Kit figures:**
  - Fig 5 and Fig 7 are shown whole.
  - Fig 6 is redrawn because it misspells "Dielectric" and carries a third-party watermark.
- **The clean theme is a reusable module:** `ad_motion/clean/clean_theme.py`. Calling `apply(R)` changes the LDR engine:
  - **Background:** a navy radial background with drifting light.
  - **Keyword chips:** glass chips that blur in.
  - **Camera:** a 3.5% push-in on every scene.
  - **Transitions:** a 0.5 s blur dissolve between scenes.
- **Theme helpers:**
  - **Light and text:** bloom, blur-in text and titles.
  - **Surfaces:** glass panels and a sheen sweep.
  - **Parts:** shaded glossy cylinders for the parts.
- **Older videos:** the resistor, LED and diode videos keep the old look.
- **Drawing rule (found the hard way):**
  - Half-transparent shapes must be drawn on a layer and composited.
  - Drawing them straight onto the frame makes them render white.
  - `test_no_see_through_pixels` guards this.
- **Units:** Ω and µ are drawn with Arial (`numfont`), because Kantumruy lacks them.
