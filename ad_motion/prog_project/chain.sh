#!/bin/zsh
cd /Users/sareuon/Projects/khmer-tts/ad_motion
STYLE=tutorial ../.venv/bin/python prog_project/prog_project_vo.py > prog_project/vo.log 2>&1 || { echo "VO FAILED"; exit 1; }
cat prog_project/out/vo_report.txt
if grep -q "STILL OFF" prog_project/out/vo_report.txt; then echo "STILL OFF -> not rendering"; exit 2; fi
../.venv/bin/python prog_project/render_prog_project.py > prog_project/render_h.log 2>&1; echo "H EXIT $?"
VERTICAL=1 ../.venv/bin/python prog_project/render_prog_project.py > prog_project/render_v.log 2>&1; echo "V EXIT $?"
grep -c Traceback prog_project/render_h.log prog_project/render_v.log
