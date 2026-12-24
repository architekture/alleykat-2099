#!/bin/sh
# Makes build/windows/ALLEYKAT-2099-<version>-windows.zip: one .exe, nothing to install. Needs Godot's export templates, but not Windows.
set -e
cd "$(dirname "$0")/.."
G="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
V=$(sed -n 's/^config\/version="\(.*\)"/\1/p' project.godot)
D=build/windows
mkdir -p "$D"
rm -f "$D/ALLEYKAT 2099.exe"
"$G" --headless --path . --export-release "Windows" "$D/ALLEYKAT 2099.exe"
[ -s "$D/ALLEYKAT 2099.exe" ] || { echo "no .exe came out"; exit 1; }
rm -f "$D/ALLEYKAT-2099-$V-windows.zip"
(cd "$D" && zip -q9 "ALLEYKAT-2099-$V-windows.zip" "ALLEYKAT 2099.exe")
ls -lh "$D"
