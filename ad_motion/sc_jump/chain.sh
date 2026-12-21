#!/bin/zsh
cd /Users/sareuon/Projects/khmer-tts/ad_motion
STYLE=tutorial ../.venv/bin/python sc_jump/sc_jump_vo.py > sc_jump/vo.log 2>&1 || { echo "VO FAILED"; exit 1; }
cat sc_jump/out/vo_report.txt
if grep -q "STILL OFF" sc_jump/out/vo_report.txt; then echo "STILL OFF -> not rendering"; exit 2; fi
../.venv/bin/python sc_jump/render_sc_jump.py > sc_jump/render_h.log 2>&1; echo "H EXIT $?"
VERTICAL=1 ../.venv/bin/python sc_jump/render_sc_jump.py > sc_jump/render_v.log 2>&1; echo "V EXIT $?"
grep -c Traceback sc_jump/render_h.log sc_jump/render_v.log
