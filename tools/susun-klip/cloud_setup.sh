#!/usr/bin/env bash
# Prepare a Claude cloud session (Linux) for Susun Klip from Google Drive. Idempotent: safe to run every time.
# Usage: bash tools/susun-klip/cloud_setup.sh   -> prints the python path to use
# Fonts come from the repo (assets/fonts), so the style skills work without D:.
set -euo pipefail
VENV="${SUSUN_VENV:-$HOME/.susun-venv}"
if ! command -v ffmpeg >/dev/null; then
  (apt-get update -qq && apt-get install -y -qq ffmpeg) >/dev/null
fi
if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c "import gdown, PIL, numpy, cv2, pillow_heif" 2>/dev/null; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --disable-pip-version-check "gdown>=5" pillow pillow-heif numpy opencv-python-headless
fi
echo "$VENV/bin/python"
