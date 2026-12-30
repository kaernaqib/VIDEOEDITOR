#!/bin/bash
# bash setup.sh <folder job>: pasang benda yang perlu (sekali je setiap folder job)
set -e; mkdir -p "$1"; cd "$1"
[ -d node_modules/roughjs ] || npm i --silent --no-audit --no-fund roughjs @fontsource/noto-sans
python3 -c 'import numpy,soundfile' 2>/dev/null || python3 -m pip install -q numpy soundfile 2>/dev/null || python3 -m pip install -q --break-system-packages numpy soundfile
echo siap
