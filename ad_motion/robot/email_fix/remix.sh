#!/bin/zsh
# wait for line 08 re-record, build robot_v2 VO set, re-mix the promo
cd /Users/sareuon/Projects/khmer-tts/ad_motion
while pgrep -f "vo_style.record robot/email_fix" >/dev/null; do sleep 15; done
cat robot/email_fix/out/vo_report.txt
mkdir -p voices/maly/robot_v2/vo && cp voices/maly/robot/vo/*.wav voices/maly/robot_v2/vo/ && cp voices/maly/robot_email/vo/08.wav voices/maly/robot_v2/vo/08.wav
V=/Users/sareuon/Documents/Videos/seksaahub
../.venv/bin/python robot/mix_vo.py "$V/Seksaa Tech Robot Soccer Build - Khmer.mp4" voices/maly/robot_v2/vo "$V/Seksaa Tech Robot Soccer Build - Khmer Promo.mp4"
