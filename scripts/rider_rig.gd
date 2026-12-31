class_name RiderRig extends Node3D
## Poses the rigid-segment rider with two-bone IK: feet follow the pedals, hands follow the bars or the swinging U-lock.

enum POSES {LOCK, HIPS, BACK, ARMS, SPENT}      # after the finish: U-lock in the air, hands on hips, looking back, arms out, finished
const THIGH := 0.42
const SHIN := 0.42
const UPPER := 0.31
const FORE := 0.30
# where the U-lock rides on each bag
const LOCK := {"messenger": Transform3D(Basis(Vector3.FORWARD, 1.3), Vector3(0.08, 0.10, 0.345)), "sling": Transform3D(Basis(Vector3.FORWARD, 1.05), Vector3(0.09, 0.10, 0.285)),
	"rolltop": Transform3D(Basis(Vector3.UP, PI / 2), Vector3(0.185, 0.34, 0.19)), "pack": Transform3D(Basis(Vector3.UP, PI / 2), Vector3(0.172, 0.33, 0.185))}
const POCKET := Transform3D(Basis(Vector3.UP, 0.40) * Basis(Vector3.RIGHT, 0.20) * Basis(Vector3.BACK, PI), Vector3(0.088, -0.05, 0.102))      # no bag: bend down in the right back pocket. From the hips
const POCKET_JACKET := Transform3D(Basis(Vector3.UP, 0.40) * Basis(Vector3.RIGHT, 0.30) * Basis(Vector3.BACK, PI), Vector3(0.095, -0.05, 0.121))      # with a jacket between it and your back
const CUT := {"plain": "tee", "league": "tee"}                  # tops that are made from another one's model
const LONG := ["wind", "hoodie"]                                # sleeves down to the wrist
const PAIRS := {"sock_odd": "sock_odd_r"}                       # what is on the right foot, where it is not the same
# how far the front of the thigh is from the bone in each pair of pants
const GIRTH := {"cutoffs": 0.094, "cargo": 0.109, "lycra": 0.090, "work": 0.094, "runner": 0.106}
var parts := {}
var who := ""                   # id in assets/characters.json
var body: Dictionary = Riders.all[0].body        # and their measurements
var girth := 0.1
var hold := Vector3.ZERO        # where the hand takes hold of the hat: wide brims are held by the edge
var hat_node: MeshInstance3D     # or the hair, without one
var combed := true               # has a hat on
var low_brim := false            # it covers the neck: scratch under it
var lock_hand: MeshInstance3D
var lock_bag: MeshInstance3D
var bar: MeshInstance3D
var pup: Pup                     # in the backpack, or nobody
var hands: Array[MeshInstance3D] = []      # left and right, gloves and all
var socks: Array[MeshInstance3D] = []
var _signs := {}                 # what a hand can do besides being a fist, by hand and sign
var _plain: Material             # their everyday face
var _dyed := false               # that face is borrowed: this skin, this hair
var _tone := Color.WHITE
var _dye := Color.WHITE


## Dress the rider from a loadout. Call again to change clothes. SKIN and HAIR in it are colors for somebody who only borrows this body; cap tints the hat.
func setup(build := {}, cap := Color.WHITE) -> void:
	for c in get_children(): c.free()
	parts.clear()
	_signs.clear()
	hands.clear()
	socks.clear()
	pup = null
	who = Riders.of(build.get("WHO", "")).id
	body = Riders.body(who)
	var skin := Riders.tint(who, build.SKIN) if "SKIN" in build else Color.WHITE
	var tints := {"skin": skin, "neck": skin, "face": skin, "arm": skin, "cap": cap, "knit": cap, "bucket": cap, "helmet": cap}
	var top: PackedStringArray = Game.option("TOP", build)[1].split("/")
	var bag: PackedStringArray = Game.option("BAG", build)[1].split("/")
	var bottom: PackedStringArray = Game.option("BOTTOM", build)[1].split("/")
	var pants := bottom[0]
	girth = GIRTH[pants] + Riders.extra(body, "thigh", -0.2, 1)
	var shoes: PackedStringArray = Game.option("SHOES", build)[1].split("/")
	var hat: PackedStringArray = Game.option("HEADWEAR", build)[1].split("/")
	var glove: PackedStringArray = Game.option("GLOVES", build)[1].split("/")
	var sock: PackedStringArray = Game.option("SOCKS", build)[1].split("/")
	var cut: String = CUT.get(top[0], top[0])
	var bare := bag[0] == "none"
	var swap := {} if bare else {"bag": bag[1], "bag_c": bag[1], "bag_roll": bag[1], "bag_pack": bag[1]}      # each model is wrapped in the first texture of its type
	if who != Riders.all[0].id: swap.merge({"face": "face_" + who, "skin": "skin_" + who, "neck": "neck_" + who, "arm": "arm_" + who})
	for m in ["shirt", "tank", "jersey", "wind_grey", "hoodie_grey", "surplus_olive"]: swap.merge({m: top[1], m + "_arm": top[1] + "_arm"})
	for m in ["cut_blue", "cargo_olive", "lycra_91", "work_tan", "run_green"]: swap[m] = bottom[1]
	for m in ["canvas", "low_tape", "low_five", "low_pit", "slip_check", "slip_oat"]: swap[m] = shoes[1]
	swap.glove = glove[-1]
	if shoes[1].begins_with("hi_"): swap.laces = shoes[1] + "_laces"
	var style := {"Pelvis": pants, "Thigh": pants, "Torso": cut, "UpperArm": cut, "Forearm": cut if cut in LONG else "", "Foot": shoes[0], "Bag": bag[0], "Shin": "work" if pants == "work" else ""}
	for n in ["Pelvis", "Torso", "Bag", "Head", "UpperArmL", "UpperArmR", "ForearmL", "ForearmR", "ThighL", "ThighR", "ShinL", "ShinR", "FootL", "FootR"]:
		if n == "Bag" and bare: continue
		var kind: String = style.get(n.trim_suffix("L").trim_suffix("R"), "")
		var p := _make( n + ("_" + kind if kind != "" else ""), swap, tints)
		parts[n] = p
		(parts["Torso"] if n in ["Bag", "Head"] else self).add_child(p)
		var side: String = n.right(1)
		if n.begins_with("Forearm"): hands.append(_make("ForearmHand%s_%s" % [side, "bare" if glove[0] == "none" else glove[0]], swap, tints))
		if n.begins_with("Shin"): socks.append(_make("ShinSock%s_%s" % [side, sock[0]], swap.merged({"sock": PAIRS.get(sock[1], sock[1]) if side == "R" else sock[1]}), tints))
		if n.begins_with("Forearm") or n.begins_with("Shin"): p.add_child(hands[-1] if n.begins_with("Forearm") else socks[-1])
	if bag[0] == "pack":
		pup = Pup.new(bag[1])
		pup.position += Riders.lift(body)
		parts.Bag.add_child(pup)
	_dyed = "HAIR" in build
	if _dyed:
		_tone = skin
		_dye = Color(build.HAIR)
		var head: MeshInstance3D = parts.Head
		var dye := Color(build.HAIR)
		for i in head.mesh.get_surface_count():
			if head.mesh.surface_get_material(i).resource_name == "face": head.set_surface_override_material(i, Psx.face(swap.get("face", "face"), "mask_" + who, skin, dye))
		swap.merge({"fro": "fro_pale", "fro_fuzz": "fro_fuzz_pale", "buzz_mina": "hair_pale"})
		tints.merge({"fro": dye, "fro_fuzz": dye, "buzz_mina": dye.lerp(Color(build.get("SKIN", Riders.of(who).skin)), 0.36)})
		for m in ["hair_" + who, "hair_" + who + "2"]: swap[m] = "hair_pale"
		tints["hair_" + who] = dye
		tints["hair_" + who + "2"] = dye.darkened(0.35)
	_plain = parts.Head.get_surface_override_material(_face())
	parts.Head.position = Riders.trunk(body, Vector3(0, 0.545, 0)) + Vector3(0, 0, -0.015)
	parts.Head.scale = Vector3.ONE * body.head
	hold = {"racer": Vector3(0.207, 0.147, -0.110) if hat[0] == "racer_bowl" else Vector3(0.142, 0.160, -0.125), "bucket": Vector3(0.180, 0.135, -0.105), "cone": Vector3(0.203, 0.160, -0.09), "none": Vector3(0.166, 0.280, -0.085) if who == Riders.all[0].id else Vector3(0.126, 0.243, -0.084)}.get(hat[0].get_slice("_", 0), Vector3(0.135, 0.155, -0.125))
	combed = hat[0] != "none"
	low_brim = hat[0] == "racer_bowl"
	var racers := {}
	for m in ["racer_white", "racer_gum", "racer_fjord", "racer_watt", "racer_bowl"]: racers[m] = hat[-1]
	if combed: hat_node = _make( "Hat_" + hat[0], {"cap": hat[1], "brim": hat[1].replace("cap", "brim"), "knit": hat[1], "bucket": hat[1], "cone": hat[1], "helmet": hat[1]}.merged(racers), tints)
	var hair := _make( "Hair" + ({"none": "", "helmet_hairnet": "_net" if who == Riders.all[0].id else "_hat"}.get(hat[0], "_hat") as String), swap, tints)      # what a hat leaves of it
	if combed: parts.Head.add_child(hair)
	else: hat_node = hair
	parts.Head.add_child(hat_node)
	if who != Riders.all[0].id and Psx.has("rider_" + who, "Glasses") and not "SKIN" in build: parts.Head.add_child(_make("Glasses"))      # nobody borrows those
	bar = _make( "Bar")
	bar.visible = false
	add_child(bar)
	lock_hand = _make( "ULock")
	add_child(lock_hand)
	lock_bag = _make( "ULock")
	lock_bag.transform = (POCKET_JACKET if cut in ["wind", "hoodie", "surplus"] else POCKET) if bare else LOCK[bag[0].get_slice("_", 0)]
	if bare: lock_bag.position = Riders.trunk(body, lock_bag.position)
	else: lock_bag.position += Riders.lift(body)
	(parts.Pelvis if bare else parts.Torso).add_child(lock_bag)
	if bare:                                                # the pocket bulges round it, and goes flat when the lock is out
		var pocket := _make( "Pocket_" + pants, swap, tints)
		pocket.rotation.z = PI
		lock_bag.add_child(pocket)


## Whatever moves on them in a race, for Weld.
func bones() -> Array[Node3D]:
	var out: Array[Node3D] = []
	for n: String in parts: if n != "Bag": out.append(parts[n])
	out.append_array([bar, lock_hand, lock_bag])
	if pup: out.append_array(pup.bones())
	return out


## A piece of this rider: their own if there is one, or else the one everybody shares.
func _make(object: String, swap := {}, tints := {}) -> MeshInstance3D:
	var own := "rider_" + who
	return Psx.part(own if who != Riders.all[0].id and Psx.has(own, object) else "rider", object, swap, tints)


## Which surface of the head is the face.
func _face() -> int:
	var head: Mesh = parts.Head.mesh
	return range(head.get_surface_count()).filter(func(i: int) -> bool: return head.surface_get_material(i).resource_name == "face")[0]


## Fingers for one hand, "peace" or "open", or "" for a fist.
func _gesture(i: int, sign_: String) -> void:
	var key := "%d%s" % [i, sign_]
	if sign_ != "" and not _signs.has(key):
		_signs[key] = _make("Sign_" + sign_ + ("R" if i else "L"), {} if who == Riders.all[0].id else {"skin": "skin_" + who})
		_signs[key].position = Vector3(0, -0.30 * body.arm, 0)
		_signs[key].scale = Vector3(body.hand, body.arm, body.hand)
		parts["ForearmR" if i else "ForearmL"].add_child(_signs[key])
	for k: String in _signs:
		if k.begins_with(str(i)): _signs[k].visible = k == key


## A place on or near the first rider's torso, on this one's. What was a thumb's width off the skin stays a thumb's width off.
func _on(v: Vector3) -> Vector3:
	var g := Riders.table(Riders.all[0].body.trunk, v.y)
	var deep: float = g[1] if v.z < 0.0 else g[2]
	var skin := Vector3(clampf(v.x, -g[0], g[0]), v.y, clampf(v.z, -deep, deep))
	var off := v - skin
	return Riders.trunk(body, skin) + off


## The shoulder joint, seen from the hips. A little further in than on Gus: their sleeves are cut to it.
func _joint(i: int) -> Vector3:
	return Riders.trunk(body, (Vector3(0.205, 0.435, 0.0) if who == Riders.all[0].id else Vector3(0.194, 0.426, 0.0)) * Vector3(1 if i else -1, 1, 1))


## Hip height when standing on the ground, from the first rider's.
func _tall(y: float) -> float:
	return 0.10 + (y - 0.10) * body.leg


static func _segment(from: Vector3, to: Vector3, front: Vector3) -> Transform3D:
	var y := (from - to).normalized()
	var f := front - y * front.dot(y)
	if f.length_squared() < 1e-6:
		f = Vector3.FORWARD
	var z := -f.normalized()
	return Transform3D(Basis(y.cross(z), y, z), from)


func _limb(upper: String, lower: String, a: Vector3, target: Vector3, pole: Vector3, l1: float, l2: float, flip: bool) -> Transform3D:
	var d := target - a
	var l := clampf(d.length(), 0.08, l1 + l2 - 0.002)
	var dir := d.normalized()
	var c := (l1 * l1 + l * l - l2 * l2) / (2.0 * l1 * l)
	var perp := (pole - dir * pole.dot(dir)).normalized()
	var mid := a + dir * l1 * c + perp * l1 * sqrt(maxf(0.0, 1.0 - c * c))
	var end := a + dir * l
	var front := -perp if flip else perp
	parts[upper].transform = _segment(a, mid, front)
	parts[lower].transform = _segment(mid, end, front)
	return Transform3D(parts[lower].basis, end)


func _body(hip: Vector3, spine: Basis, head_pitch: float, head_yaw := 0.0, head_roll := 0.0) -> void:
	parts.Pelvis.transform = Transform3D(Basis().slerp(spine, 0.8), hip)       # hips follow the back, or they would come out through the shirt
	parts.Torso.transform = Transform3D(spine, hip)
	parts.Head.basis = Basis(Vector3.UP, head_yaw) * Basis(Vector3.RIGHT, head_pitch) * Basis(Vector3.BACK, head_roll) * Basis.from_scale(Vector3.ONE * body.head)


func _shoulder(i: int) -> Vector3:
	return parts.Torso.transform * _joint(i)


func _show_lock(in_hand: bool) -> void:
	lock_hand.visible = in_hand
	lock_bag.visible = not in_hand
	bar.visible = false


func _foot(i: int, ankle: Vector3, pitch: float, yaw := 0.0) -> void:
	parts["FootR" if i else "FootL"].transform = Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch), ankle)


## How much further to lean until both hands reach the bars. Worked out exactly: in steps, the rider would twitch every time the bars turn.
func _lean_in(bike: BikeVisual, hip: Vector3, side_on: Basis, lean: float, off: Vector2) -> float:
	var joints := [_joint(0), _joint(1)]
	var grips := [bike.grip(0), bike.grip(1)]
	var arm: float = (UPPER + FORE) * body.arm * 0.985            # never quite straight, or the elbows snap
	var short := func(more: float) -> bool:
		var spine := side_on * Basis(Vector3.RIGHT, -lean - more)
		var l: float = (hip + spine * joints[0]).distance_to(grips[0]) - off.x * 0.3
		var r: float = (hip + spine * joints[1]).distance_to(grips[1]) - off.y * 0.3
		return (l + r) / 2.0 + sqrt((l - r) * (l - r) / 4.0 + 0.0001) > arm      # the longer of the two, without a jolt when they trade places
	var lo := -0.35                                          # less than nothing: they could sit up and still reach
	var hi := 0.35
	for k in 12:
		var mid := (lo + hi) / 2.0
		if short.call(mid): lo = mid
		else: hi = mid
	return 0.03 * log(1.0 + exp(hi / 0.03))                  # eases in


## swing: 0 = both hands on the bars, 0..1 = progress of an attack to `side` (-1 left, 1 right). eat: 0..1 = left hand to the mouth and back. tuck: 0..1 = down into the aero position. hop: 0..1 = up off the saddle, 0..-1 = down behind it. bow: radians further forward.
func ride(bike: BikeVisual, effort: float, sway: float, swing := 0.0, side := 1, flinch := 0.0, look := 0.0, eat := 0.0, tuck := 0.0, hop := 0.0, bow := 0.0) -> void:
	var standing := effort * 0.10 * (1.0 - tuck)
	var bob := sin(bike.crank_angle * 2.0) * 0.012 * effort
	var hip := Vector3(sway * 0.05 + sin(bike.crank_angle) * 0.02 * effort, 1.0 + standing * 0.6 + bob, 0.24 - standing * 0.9) + (Vector3(0, 0.09, -0.05) if hop > 0.0 else Vector3(0, 0.10, -0.18)) * hop
	var lean: float = BikeVisual.LEAN[bike.bars] + flinch * 0.4
	lean = lerpf(lean, 1.34, tuck) + 0.16 * maxf(0.0, hop) + bow
	var twist := 0.0
	var bite := smoothstep(0.0, 0.22, eat) * (1.0 - smoothstep(0.80, 1.0, eat)) if swing <= 0.0 else 0.0
	if swing > 0.0:
		twist = side * lerpf(-0.45, 0.35, smoothstep(0.25, 0.6, swing)) * sin(PI * minf(swing * 1.4, 1.0))
	var off := smoothstep(0.0, 0.3, swing) * (1.0 - smoothstep(0.7, 1.0, swing))      # how much of the swinging hand is off the bars
	lean -= 0.12 * off
	var side_on := Basis(Vector3.UP, twist) * Basis(Vector3.BACK, -sway * 0.12 + flinch * 0.3)
	lean += _lean_in(bike, hip, side_on, lean, Vector2(off if side < 0 else 0.0, off if side > 0 else 0.0))
	_body(hip, side_on * Basis(Vector3.RIGHT, -lean), lean * 0.72, look)
	for i in 2:
		var s := 1 if i else -1
		var p := bike.pedal(i)
		var pitch := -0.18 + 0.22 * sin(bike.crank_angle + (0.0 if i else PI))
		var ankle := p + Vector3(-s * 0.005, 0.115, 0.09)
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", hip + Vector3(s * body.hip, -0.03, 0.0), ankle, Vector3(s * 0.12, 0.35, -1), THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, pitch)
		var hand := bike.grip(i)
		var pole := Vector3(s * 0.75, -0.6, 0.35).lerp(Vector3(s * 0.55, -0.9, 0.5), tuck)      # elbows drop and tuck in
		if swing > 0.0 and s == side:
			var sh := _shoulder(i)
			var wind := sh + Vector3(s * 0.22, 0.42, 0.22)
			var hit := sh + Vector3(s * 0.56, 0.06, -0.12)
			var follow := sh + Vector3(s * 0.20, -0.22, -0.46)
			if swing < 0.3: hand = hand.lerp(wind, smoothstep(0.0, 0.3, swing))
			elif swing < 0.5: hand = wind.lerp(hit, (swing - 0.3) / 0.2)
			elif swing < 0.7: hand = hit.lerp(follow, (swing - 0.5) / 0.2)
			else: hand = follow.lerp(hand, smoothstep(0.7, 1.0, swing))
			pole = Vector3(s, 0.1, 0.6)
		elif i == 0 and bite > 0.0:
			var mouth: Vector3 = parts.Torso.transform * (parts.Head.transform * Vector3(-0.04, 0.02 + 0.012 * sin(eat * 40.0), -0.215))
			hand = hand.lerp(mouth, bite)
			pole = pole.lerp(Vector3(-0.8, -0.7, -0.2), bite)
		var h := _limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", _shoulder(i), hand, pole, UPPER * body.arm, FORE * body.arm, true)
		if s == side:
			lock_hand.transform = Transform3D(h.basis * Basis(Vector3.RIGHT, 0.5), h.origin)
		if i == 0 and bite > 0.0: bar.transform = Transform3D(parts.Torso.basis * parts.Head.basis * Basis(Vector3.FORWARD, -0.5), h.origin + h.basis * Vector3(0, -0.05, -0.03))
	_show_lock(swing > 0.0)
	bar.visible = bite > 0.15


## Sideways over the finish line. turn: 1 = the bike came round to the left. down: how far into the slide, rest: how far back up
## with a foot on the ground, show: how far into the closing pose. All 0..1. Same space as ride(), so it leans with the bike.
func skid_stop(bike: BikeVisual, turn: float, down: float, rest: float, pose: int, show: float, t: float, tuck := 0.0) -> void:
	var up := Vector3.UP * bike.transform.basis
	var breath := sin(t * (4.2 if pose == POSES.SPENT else 2.6)) * rest
	var hip := Vector3(0, 1.0, 0.24).lerp(Vector3(turn * 0.05, 0.985, 0.20), down).lerp(Vector3(-turn * 0.02, _tall(0.945), 0.03), rest)
	var tall: float = [0.02, 0.0, 0.22, -0.06, 0.92][pose]
	var lean: float = lerpf(lerpf(BikeVisual.LEAN[bike.bars], 1.34, tuck), 0.62, down)
	lean = lerpf(lerpf(lean, 0.50, rest), tall, show) + 0.02 * breath
	var ahead := -turn * 0.95 * down * (1.0 - rest)                    # eyes on where the bike is sliding
	var line := turn * show if pose == POSES.BACK else 0.0             # then back at whoever is still coming
	var nod: float = {POSES.LOCK: 0.20 + 0.06 * sin(t * 9.0), POSES.ARMS: 0.14, POSES.SPENT: -0.35}.get(pose, 0.0) * show
	_body(hip, Basis(Vector3.UP, turn * -0.25 * down * (1.0 - rest) + line * 0.40) * Basis(Vector3.BACK, -turn * 0.22 * down * (1.0 - rest) - turn * 0.10 * rest) * Basis(Vector3.RIGHT, -lean), lean * 0.72 * (1.0 - show) + nod, ahead + line * 0.85 + 0.12 * sin(t * 0.9) * show)
	var flat := bike.transform.basis.inverse()
	for i in 2:
		var s := 1.0 if i else -1.0
		var inside := s == -turn
		var ankle := bike.pedal(i) + Vector3(-s * 0.005, 0.115, 0.09)
		var pole := Vector3(s * 0.12, 0.35, -1)
		if inside:
			ankle = ankle.lerp(flat * Vector3(s * 0.74, 0.12, -0.26), down).lerp(flat * Vector3(s * 0.33, 0.10, -0.02), rest)      # skims the ground, then stands on it
			pole = pole.lerp(Vector3(s * 0.25, 0.3, -1), down)
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", hip + Vector3(s * body.hip, -0.03, 0.0), ankle, pole, THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, -0.15 if not inside else 0.25 * down * (1.0 - rest), -s * 0.5 * down if inside else 0.0)
		var sh := _shoulder(i)
		var hand := bike.grip(i)
		var bend := Vector3(s * 0.75, -0.6, 0.35)
		var torso: Transform3D = parts.Torso.transform
		var goal := hand
		var goal_bend := bend
		match pose:
			POSES.LOCK:
				goal = sh + up * (0.50 + 0.07 * sin(t * 9.0)) + Vector3(s * 0.16, 0, -0.06) if i else torso * _on(Vector3(-0.235, 0.10, 0.0))
				goal_bend = Vector3(1, 0.2, 0.3) if i else Vector3(-1, 0.1, 0.45)
			POSES.HIPS:
				goal = torso * _on(Vector3(s * 0.235, 0.10, 0.0))
				goal_bend = Vector3(s, 0.1, 0.45)
			POSES.BACK:
				if s == turn: goal = torso * _on(Vector3(s * 0.235, 0.10, 0.0))
				goal_bend = Vector3(s, 0.1, 0.45) if s == turn else bend
			POSES.ARMS:
				goal = sh + Vector3(s * 0.47, 0.08 + 0.03 * sin(t * 3.0), -0.17)
				goal_bend = Vector3(s * 0.2, -1, 0.3)
		hand = hand.lerp(goal, show) + Vector3(s * 0.12, 0, 0) * sin(PI * show) * (1.0 if goal != bike.grip(i) else 0.0)
		var h := _limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", sh, hand, bend.lerp(goal_bend, show), UPPER * body.arm, FORE * body.arm, true)
		if i: lock_hand.transform = Transform3D(h.basis * Basis(Vector3.UP, 0.8) * Basis(Vector3.RIGHT, 0.25), h.origin)
	_show_lock(pose == POSES.LOCK and show > 0.05)


## On foot. phase drives the legs, reach 0..1 puts the hands on the bars at `grips` (rig space).
func stand(phase: float, stride: float, crouch: float, grips := [], reach := 0.0) -> void:
	var hip := Vector3(0, _tall(0.90) - crouch * 0.42 + absf(sin(phase)) * 0.03 * stride, 0)
	_body(hip, Basis(Vector3.RIGHT, -0.12 - crouch * 0.8 - reach * 0.25), 0.1 + crouch * 0.5)
	for i in 2:
		var s := 1 if i else -1
		var ph := phase + (0.0 if i else PI)
		var ankle := Vector3(s * 0.10, 0.10 + maxf(0.0, cos(ph)) * 0.20 * stride, -sin(ph) * 0.34 * stride)
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", hip + Vector3(s * body.hip, -0.03, 0), ankle, Vector3(0, 0, -1), THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, -0.3 * cos(ph) * stride)
		var hand := _shoulder(i) + Vector3(s * 0.10, -0.46 * body.arm, -0.10 + sin(ph) * 0.26 * stride)
		if grips.size() == 2: hand = hand.lerp(grips[i], reach)
		_limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", _shoulder(i), hand, Vector3(s * 0.4, -0.2, 1), UPPER * body.arm, FORE * body.arm, true)
	_show_lock(false)


## Hanging around in the garage. w: how much (0..1) they are checking out each piece of gear, by category. POSE: seconds since they were picked, see Poses.
func idle(t: float, w: Dictionary) -> void:
	var hat: float = w.get("HEADWEAR", 0.0)
	var top: float = w.get("TOP", 0.0)
	var pants: float = w.get("BOTTOM", 0.0)
	var shoes: float = w.get("SHOES", 0.0)
	var bag: float = w.get("BAG", 0.0)
	var mitts: float = w.get("GLOVES", 0.0)
	var sox: float = w.get("SOCKS", 0.0)
	var walk: float = w.get("WALK", 0.0)
	var act := Poses.at(who, w.POSE) if "POSE" in w else {}
	var pose: float = act.get("k", 0.0) * (1.0 - walk)
	var busy := clampf(hat + top + pants + shoes + bag + mitts + sox + pose, 0.0, 1.0)
	var breath := sin(t * 1.7)
	var sway := clampf(sin(t * 0.8) * 1.5, -1.0, 1.0) * (1.0 - 0.7 * busy) * (1.0 - walk)       # leans on one leg, then the other
	var look := sin(t * 0.63)
	var glance := signf(look) * smoothstep(0.35, 0.75, absf(look)) * 0.55 * (1.0 - busy) * (1.0 - walk)
	var turn := fmod(t, 9.0)                                                 # every so often: scratch the neck, then tap a foot
	var itch := smoothstep(2.6, 3.6, turn) * (1.0 - smoothstep(5.5, 6.4, turn)) * (1.0 - busy) * (1.0 - walk)
	var claw := smoothstep(0.9, 1.0, itch) * absf(sin((turn - 3.6) * PI / 0.95))      # two goes at it, with a rest between
	var tap := smoothstep(6.8, 7.0, turn) * (1.0 - smoothstep(8.5, 8.7, turn)) * (1.0 - busy) * (1.0 - walk) * maxf(0.0, sin(t * 11.0))
	var hip: Vector3 = Vector3(sway * 0.040 + body.stance.side - 0.055 * (shoes - sox), _tall(0.948) - 0.02 * walk + breath * 0.004 - 0.05 * pants - 0.03 * (shoes + sox), 0.07 * pants + 0.05 * (shoes + sox)) + act.get("hip", Vector3.ZERO) * pose
	var bend: float = 0.03 + body.stance.lean * (1.0 - busy) + 0.06 * top + 0.44 * pants + 0.30 * (shoes + sox) - 0.02 * breath
	bend = lerpf(bend, act.get("lean", 0.0), pose)
	_body(hip, Basis(Vector3.UP, sway * 0.06 - 0.12 * bag + act.get("twist", 0.0) * pose) * Basis(Vector3.BACK, sway * 0.05 + body.stance.side * 1.6 - 0.05 * itch + 0.05 * (shoes - sox) + act.get("roll", 0.0) * pose) * Basis(Vector3.RIGHT, -bend),
		0.02 + 0.02 * breath - 0.30 * itch - 0.42 * top - 0.18 * pants - 0.30 * (shoes + sox) + 0.06 * hat - 0.34 * mitts + act.get("nod", 0.0) * pose, glance + 0.10 * sin(t * 2.1) * top - 0.22 * (shoes - sox) + 0.95 * bag + act.get("look", 0.0) * pose, act.get("tilt", 0.0) * pose)
	parts.Head.set_surface_override_material(_face(), Psx.mat("face_%s_%s" % [who, act.face]) if pose > 0.4 and "face" in act else _plain)
	if combed: hat_node.basis = Basis(Vector3.UP, 0.10 * sin(t * 5.0) * hat) * Basis(Vector3.RIGHT, 0.05 * sin(t * 5.0 + 1.0) * hat)
	var clear: float = body.stance.arms + maxf(0.0, (Riders.table(body.trunk, 0.0)[0] + 0.06) - _joint(1).x - 0.02)       # wide hips push the arms out
	var torso: Transform3D = parts.Torso.transform
	var head: Transform3D = torso * parts.Head.transform
	for i in 2:
		var s := 1.0 if i else -1.0
		var ankle := Vector3(s * body.stance.feet, 0.10, s * 0.03)
		var ph: float = w.get("STEP", 0.0) + (0.0 if i else PI)
		ankle = ankle.lerp(Vector3(s * 0.09, 0.10 + maxf(0.0, cos(ph)) * 0.16, -sin(ph) * 0.30), walk)
		var up := shoes if i else sox                                     # hold one foot up and turn it about: the right one for the shoe, the left one for the sock
		ankle = ankle.lerp(Vector3(s * 0.12, 0.40, -0.36), up)
		if "feet" in act: ankle = ankle.lerp(act.feet[i], pose)
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", hip + Vector3(s * body.hip, -0.03, 0.0), ankle, Vector3(s * 0.18, 0.0, -1.0), THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, -0.3 * cos(ph) * walk + up * 0.30 + (0.28 * (tap + act.get("tap", 0.0) * pose) if i == 0 else 0.0), -s * 0.22 + up * 0.55 * sin(t * 2.6) * s)
		var shoulder := _shoulder(i)
		var hand := shoulder + Vector3(s * (0.11 + 0.01 * breath + clear), -0.545 * body.arm, -0.05 + 0.02 * sway * s + 0.22 * sin(ph) * walk)
		var pole := Vector3(s * 0.5, -0.1, 1.0)
		if i and itch > 0.0:                                              # up in front of the chest with the elbow down, and only then over the shoulder with the elbow up
			var nape := head * Vector3(0.090, 0.050 + 0.010 * sin(t * 24.0) * claw + 0.012 * sin(t * 2.3), 0.125) + (torso.basis * Vector3(0.045, -0.085, 0.040) if low_brim else Vector3.ZERO)
			hand = hand.bezier_interpolate(shoulder + torso.basis * Vector3(0.16, -0.12, -0.42), head * Vector3(0.30 if low_brim else 0.26, 0.0 if low_brim else 0.08, -0.24), nape, itch)
			pole = pole.bezier_interpolate(Vector3(0.6, -1.0, 0.6), Vector3(0.9, -1.0, -0.4), Vector3(1.0, 0.25, -0.45), itch)
		for k in [[hat if i else 0.0, head * (hold + Vector3.ONE * 0.010 * sin(t * 5.0) * Vector3(1, 1, 0)), Vector3(1.0, -0.55, -0.1)],                                                                  # tug the brim straight
				[top, torso * _on(Vector3(0.03 + 0.10 * sin(t * 3.0), 0.31, -0.235) if i else Vector3(-0.13, 0.09, -0.19 - 0.03 * maxf(0.0, sin(t * 3.0)))), Vector3(s, -0.55, 0.15)],      # sweep a hand across the print, tug the hem
				[pants, parts["ThighR" if i else "ThighL"].transform * Vector3(s * 0.02, -0.20 - 0.06 * sin(t * 4.5), -girth - 0.055), Vector3(s, 0.1, 0.5)],                                                                    # brush them down
				[shoes + sox, shoulder + Vector3(s * 0.34, -0.36 * body.arm, -0.10 + 0.03 * sin(t * 2.6)), Vector3(s * 0.4, -0.6, 1.0)],                                                             # arms out for balance
				[bag if parts.has("Bag") else 0.0, torso * _on(Vector3(0.135, 0.40 + 0.02 * sin(t * 4.0), -0.175) if i else Vector3(-0.27, 0.06, 0.05)), Vector3(s, -0.6, 0.2)],
				[mitts, torso * _on(Vector3(s * 0.115, 0.265 + 0.012 * sin(t * 2.2 + s), -0.335)), Vector3(s * 0.9, -0.75, 0.25)]]:                                       # thumb under the strap
			hand = hand.lerp(k[1], k[0]) + Vector3(s * 0.20, 0.0, clampf((k[1].z - shoulder.z) / 0.08, -1.0, 1.0) * 0.10) * sin(PI * k[0])      # swing out and round, not through the body
			pole = pole.lerp(k[2], k[0])
		var does: Array = act.hands[i] if i < act.get("hands", []).size() else []
		if does:
			var goal: Vector3 = {"chest": torso * _on(does[1]), "shoulder": shoulder + does[1], "head": head * does[1]}[does[0]]
			hand = hand.lerp(goal, pose) + Vector3(s * 0.10, 0.0, -0.08) * sin(PI * pose)
			pole = pole.lerp(does[2], pose)
		var far := shoulder.distance_to(hand)
		var easy: float = (UPPER + FORE) * body.arm * 0.88
		var spare := easy * 0.12                                    # an arm never quite straightens, or the elbow snaps in and out
		if far > easy: hand = shoulder + (hand - shoulder) * (easy + spare * (1.0 - exp((easy - far) / spare))) / far
		_limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", shoulder, hand, pole, UPPER * body.arm, FORE * body.arm, true)
		if does and does[3] != Vector3.ZERO:                          # turn the wrist until the palm, which is on the inside of the hand, faces the right way
			var arm: MeshInstance3D = parts["ForearmR" if i else "ForearmL"]
			var inside: Vector3 = -s * (does[3] - arm.basis.y * arm.basis.y.dot(does[3])).normalized()
			arm.basis = arm.basis.slerp(Basis(inside, arm.basis.y, inside.cross(arm.basis.y)), pose)
		if mitts > 0.0:                                               # fists up, and have a look at both sides
			var arm: MeshInstance3D = parts["ForearmR" if i else "ForearmL"]
			arm.basis = arm.basis * Basis(Vector3.UP, s * mitts * (0.35 + 0.75 * sin(t * 2.4 + 0.5 * s)))
		_gesture(i, does[4] if does and pose > 0.5 else "")
	_show_lock(false)
	if pup: pup.sit(t)


## Anything else a person does on foot or on a couch: see Acts for what is in `a`. Everything is said anew each time, nothing carries over.
func act(a: Dictionary) -> void:
	var sit: float = a.get("sit", -1.0)
	_body(Vector3(0, _tall(0.948) if sit < 0.0 else sit + 0.115, 0) + a.get("hip", Vector3.ZERO), Basis(Vector3.UP, a.get("twist", 0.0)) * Basis(Vector3.BACK, a.get("roll", 0.0)) * Basis(Vector3.RIGHT, -a.get("lean", 0.0)), a.get("nod", 0.0), a.get("look", 0.0), a.get("tilt", 0.0))
	_wear_face(a.get("face", ""))
	var hip: Vector3 = parts.Pelvis.position
	var torso: Transform3D = parts.Torso.transform
	var head: Transform3D = torso * parts.Head.transform
	for i in 2:
		var s := 1.0 if i else -1.0
		var ankle: Vector3 = a.feet[i] if "feet" in a else (Vector3(s * body.stance.feet, 0.10, s * 0.03) if sit < 0.0 else Vector3(s * 0.15, 0.10, -0.48))
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", hip + parts.Pelvis.basis * Vector3(s * body.hip, -0.03, 0.0), ankle, Vector3(s * 0.22, 0.0 if sit < 0.0 else 0.9, -1.0), THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, a.toes[i] if "toes" in a else 0.0, -s * 0.22)
		var does: Array = a.hands[i]
		var shoulder := _shoulder(i)
		var goal: Vector3
		match does[0]:
			"chest": goal = torso * _on(does[1])
			"shoulder": goal = shoulder + does[1] * Vector3(1, body.arm, 1)
			"head": goal = head * does[1]
			"knee": goal = parts["ShinR" if i else "ShinL"].position + does[1]
			"rig": goal = does[1]
		var easy: float = (UPPER + FORE) * body.arm * 0.97
		if shoulder.distance_to(goal) > easy: goal = shoulder + (goal - shoulder).normalized() * easy
		_limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", shoulder, goal, does[2], UPPER * body.arm, FORE * body.arm, true)
		if does[3] != Vector3.ZERO:                                   # as in idle: turn the wrist until the palm faces the right way
			var arm: MeshInstance3D = parts["ForearmR" if i else "ForearmL"]
			var inside: Vector3 = -s * (does[3] - arm.basis.y * arm.basis.y.dot(does[3])).normalized()
			arm.basis = Basis(inside, arm.basis.y, inside.cross(arm.basis.y))
		_gesture(i, does[4])
	_show_lock(false)
	lock_bag.visible = false                                          # nobody brings one into the house


## Where a hand is, for what is in it: the middle of the fist, turned as the arm is.
func fist(i: int) -> Transform3D:
	var arm: MeshInstance3D = parts["ForearmR" if i else "ForearmL"]
	return Transform3D(arm.basis, arm.transform * Vector3(0, -0.30 * body.arm, 0))


## "wink", "doubt", "laugh", or "" for the everyday one. Not everybody has all of them.
func _wear_face(mood: String) -> void:
	var m := _plain
	if mood != "" and ResourceLoader.exists("res://assets/textures/face_%s_%s.png" % [who, mood]):
		var key := "face_%s_%s" % [who, mood]
		m = Psx.face(key, "mask_" + who, _tone, _dye) if _dyed else Psx.mat(key)
	parts.Head.set_surface_override_material(_face(), m)


## Airborne / sliding: limbs trail and flail. Origin is the hips.
func tumble(t: float, limp: float) -> void:
	_body(Vector3.ZERO, Basis(Vector3.RIGHT, -0.35 * (1.0 - limp)), 0.2)
	for i in 2:
		var s := 1 if i else -1
		var f := sin(t * 17.0 + i * 2.2) * (1.0 - limp)
		var e := _limb("ThighR" if i else "ThighL", "ShinR" if i else "ShinL", Vector3(s * body.hip, -0.03, 0), Vector3(s * (0.16 + 0.12 * absf(f)), (-0.62 - 0.1 * limp) * body.leg, -0.18 * f), Vector3(s * 0.3, 0, -1), THIGH * body.leg, SHIN * body.leg, false)
		_foot(i, e.origin, 0.5 * limp)
		_limb("UpperArmR" if i else "UpperArmL", "ForearmR" if i else "ForearmL", _shoulder(i), _shoulder(i) + Vector3(s * 0.32, 0.34 + 0.14 * f, -0.18 + 0.2 * f), Vector3(s, 0, 0.5), UPPER * body.arm, FORE * body.arm, true)
	_show_lock(false)
