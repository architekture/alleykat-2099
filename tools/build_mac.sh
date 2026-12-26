#!/bin/sh
# Makes build/mac/ALLEYKAT-2099-<version>-mac.zip: one app for Apple Silicon Macs, nothing to install. Needs a Mac and Godot's export templates.
set -e
cd "$(dirname "$0")/.."
G="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
V=$(sed -n 's/^config\/version="\(.*\)"/\1/p' project.godot)
D=build/mac
A="$D/ALLEYKAT 2099.app"
mkdir -p "$D"
rm -rf "$A"
"$G" --headless --path . --export-release "macOS" "$A"
[ -x "$A/Contents/MacOS/ALLEYKAT 2099" ] || { echo "no app came out"; exit 1; }
codesign --verify --deep --strict "$A"
rm -f "$D/ALLEYKAT-2099-$V-mac.zip"
ditto -c -k --keepParent "$A" "$D/ALLEYKAT-2099-$V-mac.zip"      # zip loses what the signature needs
ls -lh "$D"
