# Magnetic Field - notes

Voice text = the approved `script.json` (10 lines, chunks 0-5), unchanged. `script_v1.json` is an old draft (not used).
Voice: Dara (male, designed), style `explainer`:
`VOICE=dara ../.venv/bin/python -m vo_style.record magnetic_field magnetic_field explainer` (= `magnetic_field_vo.py`)
-> `voices/dara/magnetic_field/vo/<id>.wav`. The renderer reads that dir by default (VOICE / VO_DIR override).
16:9 only (`render_magnetic_field.py` refuses VERTICAL=1) -> Video_Tutorials/Magnetic_Field_Video/Magnetic_Field_KH.mp4.
Standalone topic (comes before the DC motor video): nothing refers back to it.

## Physics on screen (checked in test_magnetic_field.py)
- Bar magnet field lines are traced from a real dipole field: outside they leave N and enter S; dashed arrows inside
  the magnet run S -> N, so every line is a closed loop. Lines crowd at the poles (strong), spread out far away (weak).
- Wire: current UP. B = I × r: the near half of each ring points right, the far half left (counter-clockwise seen
  from above). Top view: current towards the viewer (dot), counter-clockwise circles; the compass below the wire
  swings from North (up) to the right.
- Coil: current runs DOWN the front turns -> N at the right end (right-hand grip rule); outside lines leave the N
  face, inside lines run S -> N. Reversing the cell swaps + / −, the current, the field arrows and the N/S badges;
  opening the switch stops the current and the field fades out.
- Earth: lines leave the southern hemisphere and enter the northern one; only geographic "North" is labelled
  (the magnetic pole names are left out on purpose: the pole near geographic north is a magnetic S pole).
  The compass needle's red N end settles pointing North.
- Poles: S|N  N|S push apart (like poles repel); S|N  S|N pull together (opposite poles attract).

## Simplifications
- Field lines near the magnet axis leave the frame; they come back (mirror image) into S off-screen.
- The wire field compass swings ~80° (the Earth's field still pulls a little, so it doesn't reach a full 90°).
- Speaker / crane / motor tiles are icons, not working diagrams.
