# Diode explainer — progress

Spec: docs/superpowers/specs/2026-12-09-diode-explainer-design.md (script approved 2026-12-09).

## Content
- Source: https://kit.seksaatech.com/ Diode page. Figures in assets/kit (SHA256SUMS, SOURCES.txt).
- Used: Fig 11, 13, 15, 16, 17, 18, test1, test2. Not used (errors): Fig 14, Figure-17-type-diode.

## Script
- script.json: 16 lines, 7 chunks (≤249 chars). Editable copy: Video_Tutorials/Diode_Video/Diode_Script_KH.md.

## Commands (cd ad_motion)
- VO: `CANDS=4 ../.venv/bin/python diode/diode_vo.py 12000` → voices/maly/diode/vo
- Sheets: `../.venv/bin/python diode/sheet.py [scene ...]` → diode/out/sheet
- Render: `../.venv/bin/python diode/render_diode.py` and `VERTICAL=1 ...` → Video_Tutorials/Diode_Video/Diode_KH(_9x16).mp4
- Tests: `../.venv/bin/python diode/test_diode.py`
