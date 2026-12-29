#!/bin/sh
# Rebuilds every generated asset (textures, font, audio, voices, models). Needs Blender. Voices also need tools/setup_voices.sh, once.
set -e
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
PY="${BLENDER_PYTHON:-$(ls "$(dirname "$BLENDER")"/../Resources/*/python/bin/python3.* | head -1)}"
"$PY" -B tools/make_textures.py &
A=$!
"$PY" -B tools/make_audio.py &
B=$!
"$PY" -B tools/make_money.py
"$PY" -B tools/make_songs.py &
C=$!
wait $A; wait $B; wait $C
if [ -x build/voices/env/bin/python ]; then HF_HUB_OFFLINE=1 build/voices/env/bin/python -B tools/make_voices.py; else echo "voice tools not installed (tools/setup_voices.sh): keeping the voices you have"; fi
"$BLENDER" -b --factory-startup -noaudio --python-exit-code 1 -P tools/build_models.py | grep -E "MODEL|Error|error|Traceback|File" 
