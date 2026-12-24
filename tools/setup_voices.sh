#!/bin/sh
# Installs the open-source speech tools used by make_voices.py into build/voices (several GB; delete the folder any time).
#   Chatterbox (MIT) acts the lines, Kokoro (Apache 2.0) invents each character's voice, Whisper (MIT) checks they can be understood.
set -e
cd "$(dirname "$0")/.."
mkdir -p build/voices && touch build/.gdignore
command -v uv > /dev/null || { echo "needs uv: brew install uv"; exit 1; }
[ -x build/voices/env/bin/python ] || uv venv --python 3.11 --managed-python build/voices/env
uv pip install --python build/voices/env/bin/python "chatterbox-tts==0.1.7" "kokoro==0.9.4" "mlx-whisper==0.4.3" "setuptools<81" soundfile pip
export HF_HOME="$PWD/build/voices/models" HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=20
get() { for try in 1 2 3 4 5 6; do build/voices/env/bin/hf download "$@" > /dev/null && return; sleep 2; done; echo "could not download $1"; exit 1; }   # picks up where it stopped
get hexgrad/Kokoro-82M &
A=$!
get mlx-community/whisper-small.en-mlx &
B=$!
get ResembleAI/chatterbox ve.safetensors t3_cfg.safetensors s3gen.safetensors tokenizer.json conds.pt &
C=$!
wait $A; wait $B; wait $C
echo "voice tools ready"
