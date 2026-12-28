#!/bin/bash
# Timbulkan suara orang dalam klip bising (air terjun). Vokal dulu diasingkan guna demucs (htdemucs).
# voice_up.sh <klip asal> <vokal.wav> <keluar.mp4>   (CARBO1 = 7bb6e72f, CARBO2 = IMG_9693)
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35[o];[1:a]aresample=48000,highpass=f=140,equalizer=f=2800:t=q:w=1:g=4,acompressor=threshold=0.06:ratio=4:attack=5:release=150:makeup=2.5[v];[o][v]amix=2:normalize=0,alimiter=limit=0.9[a]" -map 0:v:0 -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$3"
