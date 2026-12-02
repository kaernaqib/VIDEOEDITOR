#!/usr/bin/env bash
# Prepare a Claude cloud session (Linux) for the clipper agent. Idempotent: safe to run every time.
# Usage: bash skills/clipper-agent/scripts/cloud_setup.sh   -> prints the python path to use
set -euo pipefail
VENV="${CLIPPER_VENV:-$HOME/.clipper-venv}"
if ! command -v ffmpeg >/dev/null; then
  (apt-get update -qq && apt-get install -y -qq ffmpeg) >/dev/null
fi
if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c "import faster_whisper, cv2, yt_dlp, gdown" 2>/dev/null; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --disable-pip-version-check faster-whisper yt-dlp gdown opencv-python-headless numpy
fi
echo "$VENV/bin/python"
