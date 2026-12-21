# LED explainer — progress

Spec: docs/superpowers/specs/2026-12-08-led-explainer-design.md. The flow and script were approved on 2026-12-08.

## Content
- Source: https://kit.seksaatech.com/ LED page.
- Figures are in assets/kit, checked against SHA256SUMS.

## Script
- script.json has 16 lines in 6 chunks (≤344 chars).
- An editable copy is at Video_Tutorials/LED_Video/LED_Script_KH.md.

## Voice
- `CANDS=3 ../.venv/bin/python led/led_vo.py 3000` → voices/maly/led/vo.
- resistor/res_vo.main now takes (pkg, name); the defaults are unchanged.

## Render
- led/render_led.py → Video_Tutorials/LED_Video/LED_KH.mp4 and LED_KH_9x16.mp4.

## Tests
- `../.venv/bin/python led/test_led.py` → ok.

## Rulings
- Long anode leg: the picture's legs are equal. The left leg is extended with its own pixels and the picture is kept whole. Cost if wrong: one scene.

## Done (2026-12-08)
- VO: chunks 0, 1, 3, 4 seed 3001 (CANDS=3); chunks 2 and 5 re-recorded (CANDS=5): seeds 4003 and 4000, f0 205 / 218 Hz (was 201 / 198).
- Rendered LED_KH.mp4 (1920x1080) and LED_KH_9x16.mp4 (1080x1920): 106.1 s, -16.2 LUFS.

## Change (2026-12-08): man's voice
- User asked for a male voiceover. Cloned voices/male/anchor.wav (designed "young Cambodian man narrator", ~143 Hz).
  res_vo: ref_wav(voice), TARGETS["male"] f0 143; led_vo/render_led default VOICE=male (Maly files kept in voices/maly/led/vo).
- The male clone runs fast on long chunks: the 344-char chunk 1 never passed 15 cps, so it was split into [03,04] and [05,06] (now 7 chunks).
- Bug fixed: res_vo wrote a rejected (too fast) take into vo/; it now keeps the old lines and saves rejected.wav.
- Seeds: c0 7000, c1 9002, c2 9002, c3 5000, c4 5002, c5 6005, c6 5001. Per-line f0 136–154 Hz.
- Rendered LED_KH.mp4 + LED_KH_9x16.mp4: 97.8 s, -16.4 LUFS.

## Change (2026-12-08): coach voice
- User: the male voice sounded like an actor, not a coach. led/coach_voices.py designed 3 coach styles × 2 seeds (samples in
  Video_Tutorials/LED_Video/voice_samples). User picked B ("male STEM coach, upbeat, conversational"); seed 22 (150 Hz; seed 11 came out ~200 Hz).
- voices/coach/anchor.wav; res_vo TARGETS["coach"] f0 155. Chunks now 8 (≤~200 chars) so the clone stays ≤15 cps.
- Seeds 10002/10001/10004/10002/10003/10003/10001/10002; 12.7–15.0 cps; per-line f0 139–167 Hz.
- Rendered LED_KH.mp4 + LED_KH_9x16.mp4: 95.9 s, -16.2 LUFS.

## Change (2026-12-08): back to Maly
- User: coach voice still not good, "use woman is better". Default VOICE=maly again (existing voices/maly/led/vo takes). Re-rendered: 106.1 s.

## Change (2026-12-08): user's "how an LED makes light" script
- User: the inside section explained it oddly and used the wrong word (រន្ធ). Replaced 07/08 with the user's script as 07 inside,
  08 hole, 09 photon (17 lines). Hole = ចន្លោះទំនេរ (Hole); photon = ភូតុង; p/n spoken ភី/អិន. Electroluminescence line dropped.
- To stay < 2:00 (user chose "shorten other lines", approved the edits): trimmed 00, 03, 11, 12, 14, 15.
- Scenes: junction now shows + on p, − on n, electrons fill holes waiting inside p; new scene_hole (electron grid with empty seats);
  new scene_photon (electron drops from high to low energy level into a hole, photon flies out). Test: test_hole_wording.
- Maly re-recorded all 9 chunks (CANDS=4, seed 11000+); chunks 4-5 re-taken with TARGET_F0=200 (res_vo env) because the
  215 Hz target picked a 230 Hz take. Per-line f0 187–212 Hz. Old Maly takes in voices/maly/led/vo_v1.
- Rendered LED_KH.mp4 + LED_KH_9x16.mp4: 114.1 s, -16.2 LUFS.
