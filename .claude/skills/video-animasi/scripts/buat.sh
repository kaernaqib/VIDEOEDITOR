#!/bin/bash
# bash buat.sh <folder job> stills 0,5,12.4   -> sheet.png untuk semak susunan
# bash buat.sh <folder job> penuh <hasil.mp4> -> video siap + semakan.png + bacaan bunyi
set -eu; R="$(cd "$(dirname "$0")" && pwd)"; J="$(cd "${1:?folder job}" && pwd)"
[ -f "$J/job.js" ] || { echo "$J bukan folder job (tiada job.js)"; exit 1; }
case "${2:-}" in
stills) rm -f "${J:?}"/st_??.??.jpg; node "$R/render.js" "$J" stills "$3"
  n=$(ls "$J"/st_*.jpg | wc -l); ffmpeg -v error -y -pattern_type glob -i "$J/st_*.jpg" -vf "scale=420:-1,tile=5x$(((n+4)/5))" -frames:v 1 "$J/sheet.png"; echo "$J/sheet.png";;
penuh) O="$3"; D=$(python3 -c "import json,sys;print(json.loads(open(sys.argv[1]).read()[10:-1])['dur'])" "$J/job.js"); N=$(python3 -c "print(round($D*30))")
  mkdir -p "$J/fr"; rm -f "${J:?}"/fr/?????.jpg; node "$R/render.js" "$J" stills 0; pids=()   # tulis sfx.json dulu
  python3 "$R/audio.py" "$J" "$D" & pids+=($!)
  for k in 0 1 2 3; do node "$R/render.js" "$J" frames $((N*k/4)) $((N*(k+1)/4)) & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done
  [ "$(ls "$J/fr" | wc -l)" = "$N" ] || { echo "frame tak cukup"; exit 1; }
  ffmpeg -v error -y -framerate 30 -i "$J/fr/%05d.jpg" -i "$J/mix.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset fast -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -t "$D" "$O"
  ffmpeg -v error -y -i "$O" -vf "fps=1/2,scale=230:-1,tile=9x$(python3 -c "import math;print(math.ceil(math.ceil($D/2+1)/9))")" -frames:v 1 "$J/semakan.png"
  ffmpeg -i "$O" -af ebur128=peak=true -vn -f null - 2>&1 | grep -E '^ +(I|Peak):|Duration'; echo "$J/semakan.png";;
*) sed -n 2,3p "$0"; exit 1;; esac
