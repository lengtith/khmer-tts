# Resistor explainer — progress

Spec: docs/superpowers/specs/2026-12-07-resistor-explainer-design.md (flow + script approved 2026-12-07).
Content source: https://kit.seksaatech.com/ Resistor (data embedded in /_next/static/chunks/421-*.js); figures in assets/kit (SHA256SUMS).

- script.json: 16 lines, 6 VO chunks (≤335 chars). VO spells LED as អិលអ៊ីឌី; editable copy in Video_Tutorials/Resistor_Video/Resistor_Script_KH.md.
- VO: resistor/res_vo.py (reuses ldr_vo), seed 1234, all chunks clean 11.1–13.4 cps -> voices/maly/resistor/vo.
- Render: resistor/render_res.py wraps ldr/render_ldr.py (module overrides); scenes in res_scenes.py are responsive (S.W/S.H).
- Units use Arial Bold (Kantumruy has no Ω). Kit figures always whole on plates; title icon trims only its transparent margin.
- Tests: ../.venv/bin/python resistor/test_res.py -> ok.
- Ruling: VO says "ថ្ម ប្រាំវ៉ុល" while the kit uses a 5 V bench supply (on screen) — kid-friendly wording — cost if wrong: one VO line.

## Fix (2026-12-07): recap voice inconsistent + user LED picture
- User: recap voice sounded off. Measured chunk 5: f0 ~184 Hz, 10.1 cps, -33 dB, 1.2 s stall after "ចងចាំ៖" (Khmer colon).
- Removed ៖ from VO text (screen unchanged); res_vo CANDS mode records N seeds and keeps the take closest to TARGET
  (f0 215, 12.7 cps, -28 dB, no pause > 0.8 s). Re-recorded chunks 1 and 5 (seeds 2000/2002). Tests: test_take_profile_and_pick, test_vo_text_has_no_colon_pause.
- LEDs now use the user's picture assets/led.png (led_sprite: whole, dimmed by current, cracked when burnt); test_led_uses_user_picture_whole.

## Fix (2026-12-07): wire shorted the LED
- User: the wire ran straight between the LED legs (short circuit). draw_loop now takes `gaps`: wire is cut between the
  LED leg tips (led_gap, legs measured from led.png at ±0.18×width) and under resistor bodies (res_gap); no electrons in gaps.
- Experiment: while the resistor is lifted out (swap) the circuit is open -> 0.00 mA, LED dark. Meter probes clip onto the leg tips.
- Test: test_wire_is_cut_between_led_legs (hook, hook_q, uses_led, exp_1k, exp_10k; both canvases).
