#!/bin/sh
# usage: CB_WORK=/path/to/work sh render.sh "dir outname" ["dir2 outname2" ...]   (outname without .mp4)
# renders DIR/outname.mp4 (YouTube) and ig/DIR_dance.mp4 (Instagram, music mixed at 0.7). Ends with ALLDONE.
set -e
K="$(cd "$(dirname "$0")/.." && pwd)"; cd "${CB_WORK:-.}"; mkdir -p ig
for pair in "$@"; do
set -- $pair; d=$1; n=$2
python3 $d/build_eat.py $d > $d/render.log 2>&1; python3 $d/build_dance.py $d >> $d/render.log 2>&1
F=$d/dance_$n.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F); FO=$(python3 -c "print(max(0,$D-1.5))")
ffmpeg -v error -y -i $F -stream_loop -1 -i $K/music/snip2.wav -filter_complex "[1:a]atrim=0:$D,afade=t=in:d=0.05,afade=t=out:st=$FO:d=1.5,volume=0.7[m];[0:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k ig/${d}_dance.mp4
ls -l $d/$n.mp4 ig/${d}_dance.mp4
done; echo ALLDONE
