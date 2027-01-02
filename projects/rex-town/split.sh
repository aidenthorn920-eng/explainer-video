#!/usr/bin/env bash
# split.sh <full.mp4> <work-dir>   Cut the story at "Except one." into two Shorts. Part 1 ends on a held cliffhanger, part 2 replays that line first.
set -euo pipefail
F=$1; W=$2; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$W/parts"
read -r CUT BACK < <(python3 - "$H/lines.json" <<'P'
import json,sys; L=json.load(open(sys.argv[1]))["lines"]; g=lambda s:next(l for l in L if l["text"].startswith(s))
print(round(g("Except one")["end"]+.1,3), round(g("Every wristband")["at"]-.1,3))
P
)
S=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0:s=x "$F"); HOLD=1.9; V="-c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart"
ffmpeg -v error -y -i "$F" -loop 1 -t 2.2 -framerate 30 -i "$W/parts/p1.png" -loop 1 -t 62 -framerate 30 -i "$W/parts/tbc.png" -i "$W/sfx/boom.wav" -i "$W/sfx/heart.wav" -filter_complex \
"[0:v]trim=0:$CUT,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=$HOLD,eq=brightness='if(gt(t,$CUT),-0.22*min((t-$CUT)/0.5,1),0)':eval=frame[v];[1]scale=${S/x/:},format=rgba,fade=out:st=1.9:d=0.3:alpha=1[a];[2]scale=${S/x/:},format=rgba,fade=in:st=$(python3 -c "print($CUT+.25)"):d=0.25:alpha=1[b];[v][a]overlay=eof_action=pass[x];[x][b]overlay=enable='gte(t,$CUT)':shortest=1,trim=0:$(python3 -c "print($CUT+$HOLD)")[vo];
[0:a]atrim=0:$CUT,afade=out:st=$(python3 -c "print($CUT-.06)"):d=0.06[m];[3:a]volume=0.38,adelay=$(python3 -c "print(int($CUT*1000))"):all=1[h];[4:a]volume=0.45,adelay=$(python3 -c "print(int($CUT*1000)+750)"):all=1[q];[m][h][q]amix=inputs=3:normalize=0:duration=longest,aresample=48000,alimiter=limit=0.72:level=0,apad,atrim=0:$(python3 -c "print($CUT+$HOLD)"),afade=out:st=$(python3 -c "print($CUT+$HOLD-.3)"):d=0.3[ao]" -map "[vo]" -map "[ao]" $V "$W/parts/part-1.mp4" &
ffmpeg -v error -y -ss "$BACK" -i "$F" -loop 1 -t 2.2 -framerate 30 -i "$W/parts/p2.png" -filter_complex "[1]scale=${S/x/:},format=rgba,fade=out:st=1.9:d=0.3:alpha=1[a];[0:v][a]overlay=eof_action=pass[vo];[0:a]afade=in:d=0.08,alimiter=limit=0.72:level=0[ao]" -map "[vo]" -map "[ao]" $V "$W/parts/part-2.mp4" & wait
