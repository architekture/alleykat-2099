class_name Acts
## What people do at a party, off the bike: for RiderRig.act. Every one of them is a function of `t`, seconds into it, and `k`, a number of one's own, so no two do the same thing at the same moment.
## The words are those of Poses, and some of its poses are in here too. On top of those:
##   sit      how high the seat is. Left out: standing          toes     how far each foot points up (radians), left and right
##   hands    may also be measured from "knee" (their own, same side: -Y down the shin) and "rig" (metres from where they stand or sit, on the floor)

const BEAT := 0.4                    # seconds of the party's own time. Ending.PARTY fits four of them into a bar of the song
const SIDE := [-1.0, 1.0]


static func at(what: String, t: float, k: float) -> Dictionary:
	return {"listen": _listen, "talk": _talk, "sofa": _sofa, "howl": _howl, "steer": _steer, "bus": _bus, "doubt": _doubt, "toss": _toss, "wall": _wall, "look_up": _look_up, "drum": _drum, "bass": _bass,
		"dance": _dance, "cheer": _cheer, "lean": _lean, "peace": _peace, "crouch": _crouch, "point": _point, "flex": _flex, "shades": _shades, "aim": _aim, "wrestle": _wrestle, "mix": _mix}[what].call(t, k)


static func _in(t: float, from: float, to: float) -> float:
	return smoothstep(from, to, t)


## Comes and goes, a few seconds at a time, never quite the same.
static func _now_and_then(t: float, k: float) -> float:
	return smoothstep(0.25, 0.75, 0.5 + 0.5 * sin(t * 1.1 + k * 2.4) * cos(t * 0.37 + k))


static func _hang(s: float, t := 0.0) -> Array:
	return ["shoulder", Vector3(s * 0.13, -0.52, -0.06 + 0.02 * sin(t)), Vector3(s * 0.5, -0.1, 1.0), Vector3.ZERO, ""]


## A cup, in front of the ribs or up at the mouth.
static func _cup(s: float, sip := 0.0) -> Array:
	return Poses._hand(["chest", Vector3(s * 0.17, 0.20, -0.31), Vector3(s * 0.9, -1.0, 0.3), Vector3(-s, 0, 0.15), ""], ["head", Vector3(s * 0.045, 0.045, -0.20), Vector3(s, -0.7, 0.0), Vector3(-s, 0, 0.3), ""], sip)


## On their feet with a drink, and following the story.
static func _listen(t: float, k: float) -> Dictionary:
	var sway := sin(t * 0.9 + k * 2.0)
	var sip := _in(sin(t * 0.7 + k * 3.0), 0.86, 0.97)
	var ha := _now_and_then(t, k) * (1.0 - sip)
	return {"hip": Vector3(sway * 0.035, 0.010 * sin(t * 15.0) * ha, 0), "lean": 0.02 + 0.05 * ha, "roll": sway * 0.05, "nod": 0.02 + 0.10 * ha + 0.25 * sip - 0.05 * absf(sin(t * TAU / BEAT / 4.0)), "look": 0.18 * sin(t * 0.8 + k), "tilt": 0.07 * sway,
		"face": "laugh" if ha > 0.6 else "", "hands": [_hang(-1.0, t), _cup(1.0, sip)]}


## The same, with something to say about it: the free hand does most of the talking.
static func _talk(t: float, k: float) -> Dictionary:
	var a := _listen(t, k)
	var go := t * 5.2 + k
	a.hands = [["shoulder", Vector3(-0.17 - 0.12 * absf(sin(go * 0.5)), -0.16 + 0.10 * sin(go), -0.36 - 0.05 * cos(go)), Vector3(-0.7, -1, 0.3), Vector3(0.3, 0.9, -0.2), "open"], _cup(1.0)]
	a.nod = 0.06 * sin(go * 0.8)
	a.look = 0.22 * sin(t * 1.3 + k)
	a.lean = 0.06 + 0.04 * sin(go * 0.5)
	a.face = "laugh" if _now_and_then(t + 1.0, k) > 0.5 else ""
	return a


## Deep in the couch.
static func _sofa(t: float, k: float) -> Dictionary:
	var ha := _now_and_then(t, k)
	var out := 0.05 * sin(k * 7.0)
	return {"sit": 0.43, "hip": Vector3(0, 0.006 * sin(t * 15.0) * ha, 0), "lean": -0.16 + 0.20 * ha, "twist": 0.10 * sin(k * 5.0), "roll": 0.05 * sin(t * 0.7 + k), "nod": 0.10 + 0.12 * ha, "look": 0.15 * sin(t * 0.6 + k), "tilt": 0.06 * sin(t * 0.9 + k), "face": "laugh" if ha > 0.45 else "",
		"feet": [Vector3(-0.17 - out, 0.10, -0.52), Vector3(0.15 + out, 0.10, -0.46)],
		"hands": [["knee", Vector3(-0.01, 0.075, 0.05), Vector3(-1, -0.2, 0.5), Vector3.ZERO, ""], _cup(1.0, _in(sin(t * 0.6 + k * 3.0), 0.88, 0.98) * (1.0 - ha))]}


## Cannot breathe. One hand on the belly, one slapping the knee.
static func _howl(t: float, k: float) -> Dictionary:
	var rock := 0.5 + 0.5 * sin(t * 4.4 + k)
	var slap := maxf(0.0, sin(t * 11.0 + k))
	return {"sit": 0.43, "hip": Vector3(0, 0.008 * sin(t * 26.0), 0), "lean": lerpf(-0.24, 0.42, rock), "roll": 0.07 * sin(t * 2.2 + k), "nod": lerpf(0.34, -0.10, rock), "tilt": 0.12 * sin(t * 2.2 + k), "face": "laugh",
		"feet": [Vector3(-0.17, 0.10, -0.50), Vector3(0.16, 0.10 + 0.05 * slap, -0.46)],
		"hands": [["chest", Vector3(-0.03, 0.12, -0.17), Vector3(-1, -0.4, 0.3), Vector3(0, 0, 1), "open"], ["knee", Vector3(0, 0.08 + 0.16 * slap, 0.03), Vector3(1, 0.1, 0.4), Vector3.ZERO, "open"]]}


## So there I was. Bars that are not there, a bus on one side, then one on the other, and then I went UNDER it.
static func _steer(t: float, _k: float) -> Dictionary:
	var swerve := sin(t * 4.3) * (1.0 - _in(t, 1.65, 1.95))
	var duck := _in(t, 1.35, 1.62) - _in(t, 2.05, 2.30)
	var up := _in(t, 2.10, 2.42)
	var hands := []
	for s: float in SIDE: hands.append(Poses._hand(["chest", Vector3(s * 0.19 + swerve * 0.05, 0.20 + s * swerve * 0.07, -0.40 + s * swerve * 0.08), Vector3(s, -0.5, 0.4), Vector3(0, -1, -0.2), ""], ["shoulder", Vector3(s * 0.24, 0.50, -0.10), Vector3(s, -0.1, 0.2), Vector3(0, 0, -1), "open"], up))
	return {"hip": Vector3(swerve * 0.13, lerpf(-0.16 - 0.17 * duck + 0.012 * sin(t * 24.0), 0.0, up), 0.05), "lean": lerpf(0.52 + 0.62 * duck, -0.10, up), "twist": swerve * -0.30, "roll": swerve * -0.24, "nod": lerpf(0.32 - 0.1 * duck, 0.18, up), "look": swerve * -0.35, "tilt": swerve * -0.12,
		"face": "laugh" if up > 0.5 else "", "feet": [Vector3(-0.22, 0.10, 0.02), Vector3(0.22, 0.10, -0.06)], "hands": hands}


## The bus was this big. No. THIS big.
static func _bus(t: float, _k: float) -> Dictionary:
	var wide := 0.10 + 0.24 * _in(t, 0.35, 0.60) + 0.27 * _in(t, 0.95, 1.18) + 0.39 * _in(t, 1.55, 1.75)
	var jab := 0.05 * (exp(-pow((t - 0.62) / 0.09, 2)) + exp(-pow((t - 1.20) / 0.09, 2)) + exp(-pow((t - 1.78) / 0.10, 2)))
	var hands := []
	for s: float in SIDE: hands.append(["shoulder", Vector3(s * (wide - 0.17 + jab), -0.12 + 0.14 * wide, -0.44 + 0.30 * wide * wide), Vector3(s * 0.3, -1, 0.3), Vector3(-s, 0.1, 0), "open"])
	var shut := _in(t, 1.55, 1.75)
	return {"hip": Vector3(0, -0.03 - 0.05 * shut + 0.4 * jab, 0), "lean": 0.10 - 0.16 * shut, "nod": 0.05 + 0.10 * shut, "look": 0.45 * sin(t * 3.0) * (1.0 - shut), "tilt": 0.10 * sin(t * 2.4), "face": "laugh" if shut > 0.5 else "", "feet": [Vector3(-0.17 - 0.05 * shut, 0.10, 0), Vector3(0.17 + 0.05 * shut, 0.10, 0)], "hands": hands}


static func _doubt(t: float, _k: float) -> Dictionary: return Poses._doubt(0.5 + fmod(t, 4.0) * 0.3)


## Up it goes. This time there is one: see Party._pizza.
static func _toss(t: float, _k: float) -> Dictionary:
	var a := Poses._toss(minf(t, 1.02))
	var gone := _in(t, 1.02, 1.45)
	for i in 2:
		var s: float = SIDE[i]
		a.hands[i] = Poses._hand(a.hands[i], ["head", Vector3(s * 0.135, 0.16, -0.06), Vector3(s, -0.1, -0.1), Vector3(-s, 0, 0), "open"], _in(t, 2.25, 2.45))      # hands on his head: oh no
	a.nod = lerpf(a.nod, 0.52, gone) * (1.0 - _in(t, 2.05, 2.2))
	a.look = 0.0
	a.face = "laugh" if t < 0.9 or t > 2.6 else ""
	return a


## Holding up the wall, or the other way round.
static func _wall(t: float, k: float) -> Dictionary:
	var a := _listen(t, k)
	a.merge({"hip": Vector3(0.02, -0.045, 0.02), "lean": -0.13, "roll": 0.02, "nod": 0.10, "look": 0.25 * _in(sin(t * 0.8), 0.2, 0.6), "tilt": 0.0, "face": "", "feet": [Vector3(-0.10, 0.10, -0.20), Vector3(0.09, 0.10, -0.24)]}, true)
	a.hands = [["chest", Vector3(-0.19, 0.02, -0.10), Vector3(-1, 0.1, 0.6), Vector3.ZERO, ""], _cup(1.0, _in(t, 2.55, 2.85))]      # and drinks up, whatever is on his head
	return a


## Where did it go?
static func _look_up(t: float, k: float) -> Dictionary:
	var a := _listen(t, k)
	var up := _in(t, 0.55 + 0.05 * k, 0.85 + 0.05 * k) * (1.0 - _in(t, 2.0, 2.15))
	a.nod = lerpf(0.0, 0.55, up)
	a.lean = -0.08 * up
	a.look = 0.0
	a.face = "laugh" if t > 2.2 else ""
	if t > 2.2:
		a.lean = 0.16 + 0.10 * sin(t * 9.0 + k)
		a.hands[0] = ["chest", Vector3(-0.02, 0.13, -0.17), Vector3(-1, -0.4, 0.3), Vector3(0, 0, 1), "open"]
	return a


## Two ska bands' worth of practice, on a bucket.
static func _drum(t: float, _k: float) -> Dictionary:
	var b := t / BEAT * 2.0
	var hit := func(i: int) -> float: return absf(sin((b + i) * PI / 2.0))
	var hands := []
	for i in 2:
		var s: float = SIDE[i]
		hands.append(["rig", Vector3(s * 0.12, 0.60 + 0.20 * pow(hit.call(i), 0.7), -0.40), Vector3(s, -0.3, 0.5), Vector3(0, -1, 0), ""])
	return {"sit": 0.40, "lean": 0.16, "roll": 0.05 * sin(b * PI / 2.0), "twist": 0.08 * sin(b * PI / 2.0), "nod": -0.05 + 0.16 * absf(sin(b * PI / 4.0)), "tilt": 0.10 * sin(b * PI / 4.0), "face": "laugh" if fmod(t, 3.0) > 1.1 else "", "feet": [Vector3(-0.27, 0.10, -0.40), Vector3(0.27, 0.10, -0.40)], "toes": [0.0, 0.25 * absf(sin(b * PI / 2.0))], "hands": hands}


static func _bass(t: float, _k: float) -> Dictionary:
	var a := Poses._bass(t)
	if fmod(t, 3.0) > 1.6: a.face = "laugh"
	return a


## At the stereo all night: nobody else gets near it. One ear on the next record, then the drop.
static func _mix(t: float, _k: float) -> Dictionary:
	var a := Poses._mix(fmod(t, BEAT * 8.0) / (BEAT * 8.0) * 2.1)
	var back := _in(fmod(t, BEAT * 8.0), BEAT * 7.0, BEAT * 8.0)                 # and down again for the next one
	var b := Poses._mix(0.0)
	for w: String in ["lean", "twist", "nod", "tilt", "look"]: a[w] = lerpf(a[w], b[w], back)
	a.hip = a.hip.lerp(b.hip, back)
	a.hands[0] = Poses._hand(a.hands[0], b.hands[0], back)
	if fmod(t, BEAT * 8.0) > 2.0: a.face = "laugh"
	return a


## Whatever comes out of the arms.
static func _dance(t: float, k: float) -> Dictionary:
	var b := t / BEAT * PI / 1.0 + k * 0.25
	var bob := absf(sin(b))
	var swing := sin(b * 0.5)
	var up := 0.5 + 0.5 * sin(k * 2.3)
	var hands := []
	for s: float in SIDE: hands.append(["shoulder", Vector3(s * (0.24 + 0.06 * swing * s), lerpf(-0.18, 0.30, up) + 0.12 * swing * s, -0.24), Vector3(s, -0.6, 0.2), Vector3(-s, 0.2, -0.4), "" if k < 2.0 else "open"])
	return {"hip": Vector3(0.06 * swing, -0.09 * bob, 0), "lean": 0.05, "twist": 0.22 * swing, "roll": 0.08 * swing, "nod": 0.16 * bob - 0.04, "tilt": 0.12 * swing, "face": "laugh" if _now_and_then(t, k + 1.0) > 0.4 else "",
		"feet": [Vector3(-0.17, 0.10 + 0.07 * maxf(0.0, swing), -0.03), Vector3(0.17, 0.10 + 0.07 * maxf(0.0, -swing), 0.03)], "hands": hands}


static func _cheer(t: float, k: float) -> Dictionary:
	var b := absf(sin(t / BEAT * PI + k))
	return {"hip": Vector3(0, -0.05 + 0.05 * b, 0), "lean": -0.06, "nod": 0.12, "tilt": 0.08 * sin(k * 3.0), "face": "laugh", "hands": [["shoulder", Vector3(-0.17, 0.46 + 0.07 * b, -0.08), Vector3(-1, 0, 0.2), Vector3(0, 0, -1), ""], ["shoulder", Vector3(0.17, 0.44 + 0.09 * b, -0.10), Vector3(1, 0, 0.2), Vector3(0, 0, -1), "" if k < 2.0 else "open"]]}


## Elbows on the table, PIN metres apart from the middle of it. k 1: she is not even looking. k -1: he is trying.
const PIN := 0.60

static func _wrestle(t: float, k: float) -> Dictionary:
	var give := lerpf(0.06 * sin(t * 5.0) + 0.02 * sin(t * 31.0), 1.0, _in(t, 1.05, 1.35))      # and that was that
	var over := Vector3(-0.27 * give * k, 0.98 - 0.24 * give * give, -PIN)
	if k > 0.0:
		return {"sit": 0.40, "lean": 0.20, "roll": 0.05 * give, "nod": 0.10, "look": lerpf(0.55, 0.0, _in(t, 1.2, 1.4)), "tilt": 0.10, "face": "laugh" if t > 1.45 else "doubt", "feet": [Vector3(-0.24, 0.10, -0.30), Vector3(0.24, 0.10, -0.30)],
			"hands": [_cup(-1.0, _in(t, 0.25, 0.5) - _in(t, 0.85, 1.05)), ["rig", over, Vector3(0.5, -1, 0.1), Vector3(-1, 0, 0), ""]]}
	var strain := 1.0 - _in(t, 1.05, 1.30)
	return {"sit": 0.40, "hip": Vector3(0, 0.05 * strain + 0.006 * sin(t * 40.0) * strain, 0), "lean": 0.30 + 0.08 * sin(t * 5.0) * strain, "roll": -0.10 * strain - 0.22 * give, "nod": -0.12, "tilt": -0.15, "feet": [Vector3(-0.28, 0.10, -0.18), Vector3(0.26, 0.10, -0.34)],
		"hands": [["knee", Vector3(0, 0.08, 0.02), Vector3(-1, 0.2, 0.4), Vector3.ZERO, ""], ["rig", over, Vector3(0.5, -1, 0.1), Vector3(-1, 0, 0), ""]]}


# ---------------------------------------------------------------- for the photograph
## In from the side, with an arm round whoever is next to them. k: which side they are on, -1 or 1.
static func _lean(t: float, k: float) -> Dictionary:
	var hands := [_hang(-1.0), _hang(1.0)]
	var i := 0 if k > 0.0 else 1
	hands[i] = ["shoulder", Vector3(-k * 0.40, 0.03, 0.10), Vector3(-k * 0.4, -0.6, 0.8), Vector3(0, -1, 0), "open"]
	hands[1 - i] = ["shoulder", Vector3(k * 0.20, 0.32, -0.16), Vector3(k, -0.9, 0.1), Vector3(0, 0, -1), "peace"]
	return {"hip": Vector3(-k * 0.05, -0.02, 0), "roll": k * 0.17, "lean": 0.04, "tilt": k * 0.12, "nod": 0.06 + 0.02 * sin(t * 6.0), "face": "laugh", "hands": hands}


static func _peace(t: float, _k: float) -> Dictionary: return Poses._peace(0.6 + 0.05 * sin(t))


## Down in front. k: which knee.
static func _crouch(t: float, k: float) -> Dictionary:
	var s := signf(k)
	var hands := [["knee", Vector3(0, 0.08, 0.02), Vector3(-1, 0, 0.4), Vector3.ZERO, ""], ["knee", Vector3(0, 0.08, 0.02), Vector3(1, 0, 0.4), Vector3.ZERO, ""]]
	hands[1 if s > 0.0 else 0] = ["shoulder", Vector3(s * 0.22, 0.36, -0.20), Vector3(s, -0.8, 0), Vector3(0, 0, -1), "open"]
	return {"sit": 0.27, "hip": Vector3(0, 0, 0.06), "lean": 0.12, "nod": 0.08, "tilt": -s * 0.12 + 0.02 * sin(t * 3.0), "face": "laugh", "feet": [Vector3(-0.14, 0.10, -0.24 if s > 0.0 else 0.10), Vector3(0.14, 0.10, 0.10 if s > 0.0 else -0.24)], "toes": [0.0 if s > 0.0 else -0.7, -0.7 if s > 0.0 else 0.0], "hands": hands}


static func _point(t: float, _k: float) -> Dictionary:
	return {"hip": Vector3(0.03, -0.03, 0), "lean": -0.10, "twist": 0.25, "roll": 0.06, "nod": 0.12, "tilt": -0.10, "face": "laugh", "hands": [["chest", Vector3(-0.235, 0.08, 0.0), Vector3(-1, 0.1, 0.45), Vector3.ZERO, ""], ["shoulder", Vector3(0.10, 0.02 + 0.01 * sin(t * 6.0), -0.52), Vector3(1, -0.6, 0.2), Vector3(-1, 0, 0), ""]]}


static func _flex(t: float, _k: float) -> Dictionary:
	var hands := []
	for s: float in SIDE: hands.append(["shoulder", Vector3(s * 0.27, 0.27 + 0.01 * sin(t * 9.0), -0.06), Vector3(s, -0.35, -0.1), Vector3(0, 0, 1), ""])
	return {"hip": Vector3(0, -0.03, 0), "lean": -0.12, "roll": 0.04, "nod": 0.14, "look": 0.30, "tilt": 0.05, "hands": hands, "feet": [Vector3(-0.19, 0.10, 0), Vector3(0.19, 0.10, 0)]}


## Too cool for this. In it anyway.
static func _shades(t: float, k: float) -> Dictionary:
	var a := _doubt(t, k)
	a.merge({"look": 0.0, "nod": 0.12, "tilt": 0.05, "twist": 0.0}, true)
	a.erase("face")
	return a


## Holding a camera at arm's length.
static func _aim(t: float, _k: float) -> Dictionary:
	return {"hip": Vector3.ZERO, "lean": 0.06, "nod": 0.05, "tilt": 0.14 + 0.03 * sin(t * 3.0), "hands": [["head", Vector3(-0.07, 0.05, -0.24), Vector3(-1, -1, 0), Vector3(1, 0, 0), ""], ["head", Vector3(0.07, 0.05, -0.24), Vector3(1, -1, 0), Vector3(-1, 0, 0), ""]]}
