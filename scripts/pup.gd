class_name Pup extends Node3D
## The dog in the backpack. Sits back to back with you and watches the road behind, looks round, pants, and now and then has something to say.
## Nothing about it is random: told the same time twice, a dog does the same thing twice.

const NECK := Vector3(-0.070, 0.360, 0.241)        # where the dog sticks out of the bag, and how big it is: PUP and DOG in tools/gear_models.py
const SIZE := 1.10
const LOOKS := [0.0, 0.9, 0.35, -0.8, 0.0, -0.3, 1.5, 0.2, -1.3, 0.0, 0.6, -0.5]      # radians to the left, one after the other
const TILTS := [0.0, 0.0, 0.38, 0.0, -0.34, 0.0, 0.0, 0.30, 0.0, 0.0, 0.0, -0.40, 0.0]      # one more than there are looks, so they never pair up the same way twice in a row
const STAY := 2.6                                  # seconds of looking at one thing
const WOOF := 0.62                                 # seconds that two barks take: "bark" in tools/make_audio.py
const BARKS := [0.02, 0.29]                        # when each of them starts

var head: MeshInstance3D
var ears: MeshInstance3D
var mouth: MeshInstance3D                          # the open one
var _at := 0.0                                     # which way to bark
var _left := 0.0                                   # seconds of it to go
var _was := 0.0
var _lean := 0.0                                  # how far the back under it all is bent over: the head stays level

## Who is in which bag. The model is a white dog, and each part of it a slightly different white (`dog` in tools/gear_models.py), so each can be dyed.
const FUR := {"body": "", "bib": "#fffdfa", "paws": "#fefcfa", "top": "#fdfbf8", "ears": "#f6dcb8", "roots": "#fbeedd"}
const COATS := {
	"bag_pack_teal": {"body": "#b8622e", "bib": "#d89a62", "paws": "#c87a44", "top": "#a85426", "ears": "#8a3e1a", "roots": "#a04e22"},      # auburn
	"bag_pack_wine": {"body": "#e4bc86", "bib": "#f6e2c0", "paws": "#efd0a0", "top": "#cf8e54", "ears": "#a85a2c", "roots": "#c27a44"},      # sandy, auburn at the ends
	"bag_pack_gold": {"body": "#322c36", "bib": "#f4f0ea", "paws": "#f4f0ea", "top": "#e8e2dc", "ears": "#2a242e", "roots": "#322c36", "streaks": true}}      # black, with white streaks


func _init(bag := "bag_pack") -> void:
	var swap := _dye(COATS.get(bag, {}))
	position = NECK
	head = Psx.part("rider", "Dog_head", swap)
	ears = Psx.part("rider", "Dog_ears", swap)
	mouth = Psx.part("rider", "Dog_mouth", swap)
	add_child(Psx.part("rider", "Dog_body", swap))
	add_child(head)
	head.add_child(ears)
	head.add_child(mouth)
	ears.position = Vector3(0, 0.068, 0) * SIZE
	mouth.position = Vector3(0, 0.026, 0.036) * SIZE
	sit(0.0)


static func _dye(coat: Dictionary) -> Dictionary:
	var out := {}
	for part: String in FUR:
		if not part in coat: continue
		out["dogfur" + FUR[part]] = "dogfur" + coat[part]
		out["cut_dogfuzz" + FUR[part]] = "cut_dogstreak" if "streaks" in coat and part in ["body", "ears", "roots"] else "cut_dogfuzz" + coat[part]
	if "streaks" in coat: out["noise#17171d"] = "noise#6a4020"      # or nobody would see the eyes
	return out


## What moves, for Weld.
func bones() -> Array[Node3D]:
	return [head, ears, mouth]


## Two barks, at something that way (in the dog's own space).
func bark(way: Vector3) -> void:
	way = Basis(Vector3.RIGHT, -_lean) * way
	_at = clampf(atan2(way.x, way.z), -1.9, 1.9)
	_left = WOOF


## t: the dog's own clock, in seconds. wind: 0 standing still, 1 as fast as a bike goes.
func sit(t: float, wind := 0.0) -> void:
	var dt := clampf(t - _was, 0.0, 0.1)
	_left = maxf(0.0, _left - dt)
	if is_inside_tree():
		var up := global_basis.orthonormalized().inverse() * Vector3.UP
		_lean = lerpf(_lean, clampf(atan2(up.z, up.y), -0.2, 1.35) * 0.92 if up.y > -0.3 else _lean, 1.0 - exp(-9.0 * dt) if _was > 0.0 else 1.0)
	_was = t
	var n := floori(t / STAY)
	var k := smoothstep(0.0, 0.16, t / STAY - n)        # there in no time, and then it stares
	var look := lerpf(LOOKS[posmod(n - 1, LOOKS.size())], LOOKS[posmod(n, LOOKS.size())], k)
	var tilt := lerpf(TILTS[posmod(n - 1, TILTS.size())], TILTS[posmod(n, TILTS.size())], k)
	var pant := smoothstep(6.0, 6.6, fmod(t, 14.0)) * (1.0 - smoothstep(11.4, 12.0, fmod(t, 14.0)))
	var huff := sin(t * 25.0) * pant
	var busy := smoothstep(0.0, 0.10, _left)
	var snap := 0.0                                     # how far into a bark: up with the chin, down again
	if _left > 0.0: for from: float in BARKS: snap = maxf(snap, sin(PI * clampf((WOOF - _left - from) / 0.17, 0.0, 1.0)))
	head.position = Vector3(0.0, 0.0015 * huff + 0.002 * sin(t * 1.9) + 0.010 * snap, 0.012 * snap + 0.034 * maxf(0.0, _lean))
	head.basis = Basis(Vector3.RIGHT, _lean) * Basis(Vector3.UP, lerpf(look, _at, busy)) * Basis(Vector3.RIGHT, 0.06 * sin(t * 0.7) - 0.10 * pant - 0.42 * snap) * Basis(Vector3.BACK, tilt * (1.0 - busy))
	ears.basis = Basis(Vector3.RIGHT, -(0.55 + 0.16 * sin(t * 21.0) + 0.09 * sin(t * 34.0)) * wind + 0.10 * huff + 0.65 * snap)
	mouth.visible = pant > 0.5 or snap > 0.25
	mouth.basis = Basis(Vector3.RIGHT, 0.10 * huff + 0.35 * snap)
