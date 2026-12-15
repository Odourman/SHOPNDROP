#!/bin/bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); K=$(cat "$D/../kitpath")
export PATH="$K/bin:$PATH" LD_LIBRARY_PATH="$K/lib" SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
cd "$D/A3_classic_C15"; mkdir -p pay2_home pay2_snaps; export HOME="$PWD/pay2_home"
stella -fullscreen 0 -video software -autopause 0 -bs F6 -format NTSC -speed 1 -turbo 0 -tia.zoom 2 -audio.enabled 0 -ss1x 1 -snapsavedir "$PWD/pay2_snaps" -snapname int -sssingle 0 "$PWD/fixture_F6.bin" >pay2_stella.log 2>&1 &
p=$!; trap 'kill "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true' EXIT
for i in $(seq 1 80); do w=$(xdotool search --onlyvisible --pid "$p" 2>/dev/null|tail -1||true); test -z "$w" || break; sleep .1; done
xdotool windowfocus "$w"
ffmpeg -hide_banner -loglevel warning -y -f x11grab -framerate 30 -window_id "$w" -i "$DISPLAY" -t 8 -an -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -threads 2 pay2.mp4 >record_pay2.log 2>&1 & f=$!
log(){ echo "$(date +%s.%N) $*"; }
log start; sleep .65; xdotool key F12
log right; xdotool keydown Right; sleep 1.65; xdotool keyup Right; xdotool key F12
log fire_down; xdotool keydown space; sleep .11; xdotool key F12; xdotool keyup space
log down; xdotool keydown Down; sleep .52; xdotool keyup Down
log left; xdotool keydown Left; sleep 1.44; xdotool keyup Left; xdotool key F12
log fire_pay; xdotool keydown space; sleep .12; xdotool key F12; sleep .3; xdotool key F12; xdotool keyup space; sleep .1; xdotool key F12
log right; xdotool keydown Right; sleep 1; xdotool keyup Right; xdotool key F12
wait "$f"; ffmpeg -v error -i pay2.mp4 -f null - >decode_pay2.log 2>&1; ffprobe -v error -count_frames -show_streams -show_format -of json pay2.mp4 >pay2_video.json
