#!/bin/bash
set -e
S=/tmp/claude-0/s/916618789697/scratchpad; O=$S/outlet/final; F=$1; mkdir -p $O
python3 $S/scripts/ol_video.py $F $O/v_$F.mp4 2>/dev/null
python3 $S/scripts/ol_audio.py $O/v_$F.mp4.json $O/a_$F >/dev/null
DUR=$(python3 -c "import json;print(json.load(open('$O/v_$F.mp4.json'))['DUR'])")
ffmpeg -y -loglevel error -i $O/v_$F.mp4 -i $O/a_${F}_mix.wav -filter:a "loudnorm=I=-16:TP=-1.5:LRA=11" -t $DUR -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart $O/ohouse_outlet_video_$F.mp4
echo done $F
