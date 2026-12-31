class_name Poses
## What each rider does when you pick them: a couple of seconds of showing off, then they go back to standing around (RiderRig.idle).
## at() says where everything is `t` seconds in. Everything left out stays as it is in the idle.
##   k        how much of the pose there is, 0..1
##   hip      how far the hips move       lean, twist, roll    the back: radians forward, round to the left, over to the left
##   nod, look, tilt    the head: chin up, round to the left, over to the left        tap    left toes up, 0..1
##   feet     where the ankles are, left and right
##   hands    left and right: [what it is measured from, where, which way the elbow points, which way the palm faces, what the fingers do]
##            measured from "chest" (on Gus's torso, from the hips up; everybody's own skin is put under it), "shoulder" or "head"

const LENGTH := {"gus": 1.9, "vik": 1.9, "sol": 1.9, "mina": 1.7, "odarka": 1.9, "walker": 1.9, "dave": 2.1, "saba": 2.1}


static func at(who: String, t: float) -> Dictionary:
	var act: Dictionary = {"gus": _broke, "vik": _bass, "sol": _knuckles, "mina": _peace, "odarka": _doubt, "walker": _late, "dave": _toss, "saba": _mix}[who].call(t)
	act.k = smoothstep(0.0, 0.32, t) * (1.0 - smoothstep(LENGTH[who] - 0.5, LENGTH[who], t))
	return act


## 0 to 1 between two moments.
static func _in(t: float, from: float, to: float) -> float:
	return smoothstep(from, to, t)


static func _hand(a: Array, b: Array, k: float) -> Array:
	return [a[0], a[1].lerp(b[1], k), a[2].lerp(b[2], k), a[3].lerp(b[3], k) if a[3] != Vector3.ZERO and b[3] != Vector3.ZERO else b[3], b[4] if k > 0.5 else a[4]]


## Pats his pockets. Both empty. What can you do.
static func _broke(t: float) -> Dictionary:
	var up := _in(t, 0.80, 1.20)
	var pat := pow(sin(clampf((t - 0.20) / 0.62, 0.0, 1.0) * TAU), 2) * 0.05
	var hands := []
	for s: float in [-1.0, 1.0]:
		hands.append(_hand(["chest", Vector3(s * (0.175 + pat), -0.02, -0.17 - pat), Vector3(s, 0.1, 0.8), Vector3(-s, 0, 0.6), ""],
			["chest", Vector3(s * 0.40, 0.27, -0.24), Vector3(s * 0.35, -1, 0.5), Vector3(0, 1, -0.25), "open"], up))
	return {"hip": Vector3(0, -0.012 * up, 0), "lean": lerpf(0.10, -0.03, up), "nod": lerpf(-0.34, 0.06, up), "tilt": 0.20 * up, "look": lerpf(0.10, 0.0, up), "hands": hands}


## The bass line that broke up the band.
static func _bass(t: float) -> Dictionary:
	var beat := sin(t * 13.0)
	var slide := 0.5 + 0.5 * sin(t * 3.4 - 0.6)
	return {"hip": Vector3(0.02, -0.075 + 0.012 * beat, 0.02), "lean": -0.10, "twist": 0.16, "roll": 0.05, "nod": -0.16 - 0.13 * beat, "look": 0.24, "tilt": 0.06,
		"feet": [Vector3(-0.25, 0.10, -0.06), Vector3(0.23, 0.10, 0.07)],
		"hands": [["chest", Vector3(lerpf(-0.50, -0.40, slide), lerpf(0.33, 0.27, slide), -0.27), Vector3(-0.5, -1, 0.2), Vector3(0.2, 0.6, 1), ""],
			["chest", Vector3(0.09, 0.045 + 0.018 * sin(t * 26.0), -0.215), Vector3(1, -0.1, 0.7), Vector3(0, 0, 1), ""]]}


## Fist, meet palm.
static func _knuckles(t: float) -> Dictionary:
	var back := maxf(_in(t, 0.05, 0.35) - _in(t, 0.39, 0.55), _in(t, 0.70, 0.92) - _in(t, 0.95, 1.11))
	var hit := exp(-pow((t - 0.56) / 0.06, 2)) + exp(-pow((t - 1.12) / 0.06, 2))
	var after := _in(t, 1.15, 1.45)
	return {"hip": Vector3(0.015, -0.02, 0), "lean": lerpf(0.05, -0.05, after), "twist": -0.22 * back + 0.05, "nod": lerpf(-0.10, 0.12, after), "tilt": -0.10 * after, "look": 0.05,
		"feet": [Vector3(-0.17, 0.10, -0.05), Vector3(0.16, 0.10, 0.05)],
		"hands": [["chest", Vector3(-0.045 - 0.03 * hit, 0.25, -0.33), Vector3(-1, -0.7, 0.1), Vector3(1, 0.1, 0.1), "open"],
			["chest", Vector3(0.048 + 0.19 * back - 0.03 * hit, 0.25 + 0.03 * back, -0.33 + 0.05 * back), Vector3(1, -0.45, 0.2), Vector3(0, -1, 0.2), ""]]}


## Two fingers by the cheek, elbow in.
static func _peace(t: float) -> Dictionary:
	var bounce := exp(-t * 2.2) * sin(t * 15.0)
	return {"hip": Vector3(-0.055, -0.012 - 0.018 * bounce, 0), "lean": -0.02, "twist": -0.10, "roll": -0.10, "nod": 0.04, "tilt": -0.24 + 0.05 * bounce, "look": -0.06, "face": "wink",
		"feet": [Vector3(-0.12, 0.10, -0.05), Vector3(0.05, 0.10, 0.02)],
		"hands": [["chest", Vector3(-0.215, 0.07, -0.02), Vector3(-1, 0.1, 0.45), Vector3.ZERO, ""],
			["head", Vector3(0.172, 0.000 + 0.008 * bounce, -0.115), Vector3(0.1, -1, 0.05), Vector3(0, 0, -1), "peace"]]}


## Arms crossed. Go on, convince her.
static func _doubt(t: float) -> Dictionary:
	var tap := maxf(0.0, sin((t - 0.45) * 11.0)) * _in(t, 0.35, 0.5) * (1.0 - _in(t, 1.3, 1.5))
	return {"hip": Vector3(0.035, -0.008, -0.070), "lean": -0.18, "twist": 0.26, "roll": 0.03, "nod": 0.02 - 0.08 * _in(t, 0.7, 1.1), "tilt": 0.20, "look": -0.54, "tap": tap, "face": "doubt",
		"feet": [Vector3(-0.15, 0.10, -0.12), Vector3(0.10, 0.10, 0.03)],
		"hands": [["chest", Vector3(0.119, 0.209, -0.182), Vector3(-1, -0.65, 0.10), Vector3(0, 0, 1), ""],
			["chest", Vector3(-0.062, 0.272, -0.316), Vector3(1, -0.39, -0.28), Vector3(0, 0, 1), ""]]}


## Looks at the time, and finds it is not his problem.
static func _late(t: float) -> Dictionary:
	var off := _in(t, 0.80, 1.08)
	var flick := _in(t, 1.06, 1.24) - _in(t, 1.26, 1.46)
	return {"hip": Vector3(-0.02, 0, 0), "lean": lerpf(0.09, -0.04, off), "twist": 0.06, "nod": lerpf(-0.36, 0.04, off), "look": lerpf(0.10, -0.32, off), "tilt": lerpf(0.0, -0.12, off),
		"hands": [_hand(["chest", Vector3(-0.02, 0.30, -0.33), Vector3(-1, -0.6, 0.0), Vector3(0, 0, 1), ""],
			["shoulder", Vector3(-0.24 - 0.06 * flick, 0.02 - 0.12 * flick, -0.34), Vector3(-0.3, -1, 0.3), Vector3(0, -0.4, -1), "open"], off)]}


## Up it goes. Any second now. Any second.
static func _toss(t: float) -> Dictionary:
	var dip := _in(t, 0.22, 0.48) - _in(t, 0.48, 0.80)
	var up := _in(t, 0.48, 0.86)
	var late := _in(t, 1.28, 1.58)
	var wait := up - _in(t, 0.96, 1.36)                         # hands down again, ready to catch
	var hands := []
	for s: float in [-1.0, 1.0]:
		var low := ["chest", Vector3(s * 0.13, 0.18 - 0.09 * dip, -0.34), Vector3(s, -0.8, 0.3), Vector3(0, 1, 0), "open"]
		var high := ["chest", Vector3(s * 0.15, 0.93, -0.24), Vector3(s, -0.2, -0.3), Vector3(0, 1, -0.2), "open"]
		var what := ["chest", Vector3(s * 0.40, 0.26, -0.22), Vector3(s * 0.35, -1, 0.5), Vector3(0, 1, -0.25), "open"]
		hands.append(_hand(_hand(low, high, wait), what, late))
	var act := {"hip": Vector3(0, -0.05 * dip - 0.015 * late, 0), "lean": lerpf(0.04, -0.06, up) + 0.05 * late, "nod": lerpf(lerpf(-0.18, 0.46, up), -0.12, late), "look": -0.55 * (_in(t, 1.05, 1.25) - _in(t, 1.35, 1.55)), "tilt": 0.22 * late,
		"feet": [Vector3(-0.17, 0.10, -0.04), Vector3(0.17, 0.10, 0.03)], "hands": hands}
	if t > 1.25: act.face = "doubt"
	return act


## One ear on the next record, one hand on this one. Wait for it. There.
static func _mix(t: float) -> Dictionary:
	var beat := sin(t * 13.0)
	var drop := _in(t, 0.98, 1.40)
	var hush := _in(t, 0.66, 0.94) * (1.0 - drop)
	return {"hip": Vector3(0.015, -0.020 + 0.008 * beat - 0.030 * hush, 0), "lean": lerpf(0.10, -0.06, drop), "twist": -0.10 + 0.08 * drop, "roll": 0.04, "nod": lerpf(-0.24 - 0.06 * beat * (1.0 - hush), 0.10, drop), "tilt": lerpf(-0.20, -0.06, drop), "look": 0.14 * (1.0 - drop),
		"feet": [Vector3(-0.16, 0.10, -0.05), Vector3(0.13, 0.10, 0.04)],
		"hands": [_hand(["chest", Vector3(-0.15 + 0.045 * sin(t * 19.0) * (1.0 - hush), 0.16, -0.36), Vector3(-1, -0.5, 0.3), Vector3(0, -1, 0), "open"], ["chest", Vector3(-0.34, 0.68, -0.26), Vector3(-1, -0.7, 0.2), Vector3(0, 0, -1), "open"], drop),
			["head", Vector3(0.176, 0.000, -0.075), Vector3(0.1, -1, 0.05), Vector3(-1, 0, 0), "open"]]}
