#!/bin/bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); K=$(cat "$D/../kitpath")
export PATH="$K/bin:$PATH" LD_LIBRARY_PATH="$K/lib" SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
cd "$D/A3_classic_C15"; mkdir -p physical_home physical_snaps; export HOME="$PWD/physical_home"
stella -fullscreen 0 -video software -autopause 0 -bs F6 -format NTSC -speed 1 -turbo 0 -tia.zoom 2 -audio.enabled 0 -ss1x 1 -snapsavedir "$PWD/physical_snaps" -snapname int -sssingle 0 "$PWD/fixture_F6.bin" >physical_stella.log 2>&1 &
p=$!; trap 'kill "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true' EXIT
for i in $(seq 1 80); do w=$(xdotool search --onlyvisible --pid "$p" 2>/dev/null|tail -1||true); test -z "$w" || break; sleep .1; done
xdotool windowfocus "$w"
ffmpeg -hide_banner -loglevel warning -y -f x11grab -framerate 30 -window_id "$w" -i "$DISPLAY" -t 10 -an -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -threads 2 physical.mp4 >record_physical.log 2>&1 & f=$!
log(){ echo "$(date +%s.%N) $*"; }
log start; sleep .35; xdotool key F12
log right; xdotool keydown Right; sleep 1.75; xdotool keyup Right; sleep .15; xdotool key F12
log fire_down; xdotool keydown space; sleep .2; xdotool key F12; sleep .4; xdotool key F12; xdotool keyup space; sleep .2; xdotool key F12
log down; xdotool keydown Down; sleep .65; xdotool keyup Down; sleep .1; xdotool key F12
log left; xdotool keydown Left; sleep 1.43; xdotool keyup Left; sleep .1; xdotool key F12
log fire_pay; xdotool keydown space; sleep .25; xdotool key F12; sleep .25; xdotool keyup space; sleep .2; xdotool key F12
log up; xdotool keydown Up; sleep .55; xdotool keyup Up; sleep .1; xdotool key F12
log right; xdotool keydown Right; sleep .4; xdotool keyup Right; sleep .1; xdotool key F12
wait "$f"; ffmpeg -v error -i physical.mp4 -f null - >decode_physical.log 2>&1; ffprobe -v error -count_frames -show_streams -show_format -of json physical.mp4 >physical_video.json
