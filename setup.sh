#!/usr/bin/env bash
# Fakt.exe studiya: yangi seansda bir marta ishga tushiriladi.
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
mkdir -p /home/claude/export/fonts/fontsource-montserrat-5.3.0/files /home/claude/export/fonts/fontsource-jetbrains-mono-5.3.0/files
cp "$ROOT"/fonts/montserrat-* /home/claude/export/fonts/fontsource-montserrat-5.3.0/files/
cp "$ROOT"/fonts/jetbrains-mono-* /home/claude/export/fonts/fontsource-jetbrains-mono-5.3.0/files/
pip install --break-system-packages -q playwright numpy pillow >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
command -v ffmpeg >/dev/null || (apt-get install -y ffmpeg >/dev/null 2>&1 || true)
echo "Studiya tayyor."
