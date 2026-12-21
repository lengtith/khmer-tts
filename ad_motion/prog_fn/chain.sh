#!/bin/zsh
cd /Users/sareuon/Projects/khmer-tts/ad_motion
STYLE=tutorial ../.venv/bin/python prog_fn/prog_fn_vo.py > prog_fn/vo.log 2>&1 || { echo "VO FAILED"; exit 1; }
cat prog_fn/out/vo_report.txt
if grep -q "STILL OFF" prog_fn/out/vo_report.txt; then echo "STILL OFF -> not rendering"; exit 2; fi
../.venv/bin/python prog_fn/render_prog_fn.py > prog_fn/render_h.log 2>&1; echo "H EXIT $?"
VERTICAL=1 ../.venv/bin/python prog_fn/render_prog_fn.py > prog_fn/render_v.log 2>&1; echo "V EXIT $?"
grep -c Traceback prog_fn/render_h.log prog_fn/render_v.log
