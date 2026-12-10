#!/bin/bash
set -e
S=/tmp/claude-0/s/916618789697/scratchpad; X=$S/xmas; F=$1; O=$X/final6
python3 $S/scripts/xm_comp.py $F $X/dl_wan/A_$F.mp4 $X/dl_wan/B_$F.mp4 $O/v_$F.mp4 2>&1 | tail -1
read T_ON DUR T_CTA < <(python3 -c "import json;d=json.load(open('$O/v_$F.mp4.json'));print(d['T_ON'],d['DUR'],d['T_CTA'])")
JINGLE=0 python3 $S/scripts/xm_audio.py $O/mix_$F.wav $O/bgm_$F.wav $O/sfx_$F.wav $T_ON $T_CTA
ST=$(python3 -c "print($DUR-0.6)")
ffmpeg -y -loglevel error -i $O/v_$F.mp4 -i $O/mix_$F.wav -filter:a "loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st=$ST:d=0.6" -t $DUR -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart $O/ohouse_xmas_moodlight_$F.mp4
echo done $F
