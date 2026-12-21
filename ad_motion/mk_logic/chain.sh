#!/bin/zsh
cd /Users/sareuon/Projects/khmer-tts/ad_motion
STYLE=tutorial ../.venv/bin/python mk_logic/mk_logic_vo.py > mk_logic/vo.log 2>&1 || { echo "VO FAILED"; exit 1; }
cat mk_logic/out/vo_report.txt
if grep -q "STILL OFF" mk_logic/out/vo_report.txt; then echo "STILL OFF -> not rendering"; exit 2; fi
../.venv/bin/python mk_logic/render_mk_logic.py > mk_logic/render_h.log 2>&1; echo "H EXIT $?"
VERTICAL=1 ../.venv/bin/python mk_logic/render_mk_logic.py > mk_logic/render_v.log 2>&1; echo "V EXIT $?"
grep -c Traceback mk_logic/render_h.log mk_logic/render_v.log
