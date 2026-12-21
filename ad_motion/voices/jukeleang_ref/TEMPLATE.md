# jukeleang_ref - documentary voice TEMPLATE (locked 2026-12-15)
User: "voice is good now, save it as template". First used: PlanIt Kaizen promo (ad_motion/planit_kaizen).

Record:  cd ad_motion && VOICE=jukeleang_ref ../.venv/bin/python -m vo_style.record <pkg> <name> documentary
Render:  from vo_style.master import studio_mix;  vom, mix = studio_mix(vo, sfx_bus, 48000)   (see planit_kaizen/render_planit.py)

What makes it sound right (each one was a user complaint):
- golden clip styles/documentary/prompt.wav = PlanIt chunk-5 take ("right voice, tone and stress from 0:52"); sha256 in
  preset.json, test_jukeleang_ref_template_locked guards it; build_jukeleang_ref.py refuses without FORCE=1.
- NO pitch shifting (pitch_match false): shifted lines sounded processed. Takes are picked by Praat f0 (f0_praat true);
  pyin misreads this voice by up to 20%. A line off in pitch -> re-record with new seeds, never shift.
- master (vo_style/master.py): non-stationary de-hiss (the clone carries 7-16 kHz hiss under the words), gentle
  compression, +2 dB air only, -20 LUFS by gain + transparent look-ahead peak_limit. Never soft-clip ("សំលេងបែក").
- trim_pauses: stalls > 0.7 s cut to 0.55 s.
- render: studio_mix = plain gain to -16 LUFS, SFX -12 dB, one peak_limit at -1.5 dBFS. No loudnorm / alimiter.
- No music in the mix by default (user adds their own; keep it 15-18 dB under the voice).
