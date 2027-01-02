#!/bin/sh
# Runs every gameplay check headless, ten at a time, faster than real time (about a minute).
cd "$(dirname "$0")/.."
G="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
E=$("$G" --headless --path . --import 2>&1 | grep -A1 "SCRIPT ERROR" | head -20)   # parse check first
[ -n "$E" ] && { echo "$E"; exit 1; }
D=$(mktemp -d)
export G D
cat > "$D.list" <<'LIST'
race 1 hard
race 2 hard tucson
race 1 normal
race 2 normal
race 1 normal tucson
race 2 normal tucson
race 1 normal sf
race 2 normal sf
race 2 hard sf
race 1 easy sf
race 1 easy novice sf
race 1 easy
race 1 easy tucson
race 1 easy novice
race 2 easy novice
race 1 easy novice tucson
race 2 easy novice tucson
levels 1 austin
levels 1 tucson
levels 1 sf
levels 1 montreal
levels 1 seattle
levels 1 tokyo
levels 1 barcelona
levels 1 london
levels 1 milan
levels 1 bogota
levels 1 melbourne
levels 1 jakarta
levels 1 cdmx
levels 1 paris
levels 1 nyc
levels 1 warsaw
levels 1 lisbon
levels 1 pittsburgh
levels 1 kigali
levels 1 seoul
levels 1 hongkong
levels 1 valparaiso
levels 1 la
levels 1 rome
jam
traffic 1 normal jakarta
traffic 1 normal cdmx
traffic 1 normal tokyo
traffic 1 normal nyc
traffic 1 normal la
traffic 1 normal hongkong
traffic 1 normal seoul
controls
powerslide
wheels
draft
bar
drivers
nudge
voices easy
voices hard
sounds
stall
wreck hard
ulock hard
blood
garage
smooth gus
smooth vik
smooth sol
smooth mina
smooth odarka
smooth walker
smooth dave
smooth saba
flow
saves
stats
lifetime
cup
career
intro flat
intro rolling
intro hills
intro grime
ending
arcade
shop
binds
options
attract
credits
flyover
fonts
crisp
mouse
reset
glyphs
film 0
film 1
film 2
film 3
film 4
film 5
film 6
film 7
demo 1 austin
demo 1 tucson
demo 1 sf
demo 1 montreal
demo 1 seattle
demo 1 tokyo
demo 1 barcelona
demo 1 london
demo 1 milan
demo 1 bogota
demo 1 melbourne
demo 1 jakarta
demo 1 cdmx
demo 1 paris
demo 1 nyc
demo 1 warsaw
demo 1 lisbon
demo 1 pittsburgh
demo 1 kigali
demo 1 seoul
demo 1 hongkong
demo 1 valparaiso
demo 1 la
demo 1 rome
finish 1 austin
finish 1 tucson
finish 1 sf
finish 1 montreal
finish 1 seattle
finish 1 tokyo
finish 1 barcelona
finish 1 london
finish 1 milan
finish 1 bogota
finish 1 melbourne
finish 1 jakarta
finish 1 cdmx
finish 1 paris
finish 1 nyc
finish 1 warsaw
finish 1 lisbon
finish 1 pittsburgh
finish 1 kigali
finish 1 seoul
finish 1 hongkong
finish 1 valparaiso
finish 1 la
finish 1 rome
pup
clip gus
clip vik
clip sol
clip mina
clip odarka
clip walker
clip dave
clip saba
aero
unboost
impacts
impacts hard
aero hard
pack 1 normal mine
pack 2 normal mine tucson
pack 1 hard fast sf
crowd
crowd 1 tucson
crowd 1 sf
streets 1 normal quick sf
streets 1 normal quick tucson
streets 1 normal quick tokyo
streets 1 normal quick bogota
streets 1 normal quick cdmx
streets 1 normal quick nyc
streets 1 normal quick lisbon
streets 1 normal quick pittsburgh
streets 1 normal quick kigali
streets 1 normal quick seoul
streets 1 normal quick hongkong
streets 1 normal quick valparaiso
streets 1 normal quick la
streets 1 normal quick rome
race 1 normal montreal
race 2 hard seattle
race 1 normal tokyo
race 2 hard barcelona
race 1 normal london
race 2 hard milan
race 1 normal bogota
race 1 normal melbourne
race 2 hard jakarta
race 1 normal cdmx
race 2 hard paris
race 1 normal nyc
race 2 hard warsaw
race 1 normal lisbon
race 1 normal pittsburgh
race 1 normal kigali
race 1 normal seoul
race 1 normal hongkong
race 1 normal valparaiso
race 1 normal la
race 1 normal rome
race 1 easy novice tokyo
race 1 easy novice bogota
race 1 easy novice lisbon
race 1 easy novice pittsburgh
race 1 easy novice kigali
race 1 easy novice seoul
race 1 easy novice hongkong
race 1 easy novice valparaiso
race 1 easy novice la
race 1 easy novice rome
grid 1 normal austin
grid 1 normal tucson
grid 1 normal sf
grid 1 normal montreal
grid 1 normal seattle
grid 1 normal tokyo
grid 1 normal barcelona
grid 1 normal london
grid 1 normal milan
grid 1 normal bogota
grid 1 normal melbourne
grid 1 normal jakarta
grid 1 normal cdmx
grid 1 normal paris
grid 1 normal nyc
grid 1 normal warsaw
grid 1 normal lisbon
grid 1 normal pittsburgh
grid 1 normal kigali
grid 1 normal seoul
grid 1 normal hongkong
grid 1 normal valparaiso
grid 1 normal la
grid 1 normal rome
crowd 1 montreal
crowd 1 seattle
crowd 1 tokyo
crowd 1 barcelona
crowd 1 london
crowd 1 milan
crowd 1 bogota
crowd 1 melbourne
crowd 1 jakarta
crowd 1 cdmx
crowd 1 paris
crowd 1 nyc
crowd 1 warsaw
crowd 1 lisbon
crowd 1 pittsburgh
crowd 1 kigali
crowd 1 seoul
crowd 1 hongkong
crowd 1 valparaiso
crowd 1 la
crowd 1 rome
blend
rivals
looks
grounded
states
pictures
pieces austin sf kigali seoul hongkong valparaiso
welded
tubes
stocked austin tucson sf montreal seattle tokyo barcelona london milan bogota rome la
stocked melbourne jakarta cdmx paris nyc warsaw lisbon pittsburgh kigali seoul hongkong valparaiso
folk
trophies
replay
gliders pittsburgh seattle lisbon
gliders paris barcelona nyc
gliders hongkong valparaiso
seam
hops
signs
edges austin barcelona london milan
edges rome
edges sf bogota montreal seattle
edges melbourne jakarta paris tokyo
edges tucson nyc warsaw cdmx
edges lisbon pittsburgh kigali seoul
edges hongkong valparaiso
slipstream
tuck
gears
slideout
fluid
mall 1 normal austin
mall 1 normal tucson
mall 1 normal barcelona
mall 1 hard barcelona
mall 1 normal milan
mall 1 normal melbourne
mall 1 normal cdmx
mall 1 normal nyc
mall 1 easy warsaw
LIST
xargs -P 10 -I{} sh -c '"$G" --headless --path . --fixed-fps 60 --quit-after 60000 res://tests/sim.tscn -- $1 --test 2>&1 | head -c 200000 > "$D/$(echo $1 | tr " " _)"' _ {} < "$D.list"
for f in "$D"/*; do grep -E "^  |^PASS|^FAIL|SCRIPT ERROR|at: .*\.gd" "$f" | grep -vE "^ +at: (clear|cleanup)" | awk 'NR <= 30 || /FAIL|SCRIPT ERROR/' | head -60; done
grep -h "^  MORE STARTS" "$D"/*                          # passed or not: the same city here run after run means its limit needs another look
n=$(wc -l < "$D.list")
if [ "$(cat "$D"/* | grep -c '^PASS')" -eq "$n" ] && ! grep -q "SCRIPT ERROR" "$D"/*; then echo "ALL" $n "PASS"; else echo "FAILURES"; exit 1; fi
