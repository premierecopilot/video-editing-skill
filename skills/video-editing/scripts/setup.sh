#!/usr/bin/env bash
# Environment for the measurement scripts: a dedicated venv, outside the project. Prints the Python path.
set -euo pipefail
V="${VIDEO_SKILL_HOME:-$HOME/.cache/video-editing-skill}/venv"
if [ ! -x "$V/bin/python" ]; then
  python3 -m venv "$V"
fi
"$V/bin/python" -c "import cv2, numpy, PIL, fal_client" 2>/dev/null \
  || "$V/bin/pip" -q install -U opencv-python-headless numpy pillow fal-client
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: brew install ffmpeg (macOS) or apt install ffmpeg" >&2; exit 1; }
echo "$V/bin/python"
