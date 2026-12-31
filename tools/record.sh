#!/bin/sh
# Records the game to build/videos/, 1080p60 with sound: tools/record.sh film | demo <city> | attract | flyovers | ending | teaser | trailer | career | custom | streets   [small]
# Opens a game window that plays and closes by itself. Cover it or minimise it if you like. Needs Blender for the MP4.
cd "$(dirname "$0")/.."
G="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
die() { echo "$1" >&2; exit 1; }
WHAT=$1 CITY= Q=HIGH
[ $# -gt 0 ] && shift
[ "$WHAT" = demo ] && { CITY=$1; [ $# -gt 0 ] && shift; }
[ "$1" = small ] && { Q=LOW; shift; }
case "$WHAT" in film|demo|attract|flyovers|ending) SCENE=record ;; teaser|trailer) SCENE=reel ;; career|custom|streets) SCENE=promos ;; *) die "usage: tools/record.sh film | demo <city> | attract | flyovers | ending | teaser | trailer | career | custom | streets   [small]" ;; esac
[ $# -eq 0 ] || die "what is '$1'?"
if [ "$WHAT" = demo ]; then
	CITIES=$(sed -n 's/^const LEVELS := \[\([^]]*\)\].*/\1/p' scripts/city_map.gd | tr -d '",')
	case " $CITIES " in *" ${CITY:-none} "*) ;; *) die "demo needs a city: $CITIES" ;; esac
fi
V=$(sed -n 's/^config\/version="\(.*\)"/\1/p' project.godot)
OUT="$PWD/build/videos/$WHAT${CITY:+-$CITY}-$V-$(date +%Y%m%d-%H%M%S).mp4"
mkdir -p build/videos
T=$(mktemp -d "$PWD/build/videos/.rec.XXXXXX")
trap 'rm -rf "$T"' EXIT
trap 'exit 1' INT TERM
"$G" --headless --path . --import > /dev/null 2>&1
echo "recording, about as long as the video will be ..."
"$G" --path . --write-movie "$T/take.avi" --fixed-fps 60 --quit-after 24000 res://tests/$SCENE.tscn -- $WHAT $CITY --test > "$T/log" 2>&1
grep -E "^REC [^D]|^REEL|^TROUBLE|SCRIPT ERROR" "$T/log"
N=$(sed -n 's/^REC DONE //p' "$T/log")
[ -n "$N" ] || { tail -20 "$T/log"; die "it stopped before the end, no video made"; }
[ "$(($(wc -c < "$T/take.avi")))" -lt 4290000000 ] || die "the take is over 4 GB, more than an AVI holds, no video made"
echo "making the MP4 ..."
"$B" -b --factory-startup -P tools/make_mp4.py -- "$T/take.avi" "$T/out.mp4" $Q > "$T/mp4.log" 2>&1
M=$(sed -n 's/^FRAMES //p' "$T/mp4.log")
[ -s "$T/out.mp4" ] && [ "${M:-0}" -ge "$((N - 2))" ] || { tail -20 "$T/mp4.log"; die "no MP4: $N frames recorded, ${M:-0} converted"; }
mv "$T/out.mp4" "$OUT"
echo "$((M / 60)) seconds, $(du -h "$OUT" | cut -f1 | tr -d ' '): $OUT"
