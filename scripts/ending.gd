class_name Ending extends Film
## After the last gold: everybody at the house, telling each other how it was, and then the credits. No words before the credits: whoever tells a story mimes it, and we cut to how it went.
## Everything is built and most of the photographs are taken behind the loading card. It runs on ending.wav, and every number of time in here is a bar of that.
## Who wears and rides what, what became of them and who turns up is in assets/ending.json. The house and the scenes in it are in party.gd, the movements in acts.gd.

const MEASURE := 1.4                 # seconds a bar: lastcall() in tools/make_songs.py
const PARTY := 1.6                   # and how far the party gets in one, in its own seconds: four of Acts.BEAT
const CREDITS := 18.0                # where they start: as the song goes quiet
const LAST := 39.0                   # the last picture
const CURTAIN := 43.0

## The streets: [city, leg, how far along, who rides there, where: metres ahead and right of the line], the first one is who the race thinks it is about.
const REELS := [
	["nyc", 4, 0.15, ["gus", "mina", "dave", "saba"], [[0.0, 2.7], [-7.0, 3.6], [-9.5, 1.6], [-13.0, 3.0]], 13.5],
	["tokyo", 1, 0.25, ["sol", "odarka", "vik"], [[0.0, 2.6], [-4.5, 3.9], [4.5, 1.5]], 14.0],
	["sf", 11, 0.04, ["dave", "walker", "mina", "gus", "vik", "odarka", "sol", "saba"], [[0.0, 2.4], [-2.4, 3.9], [2.6, 3.6], [-4.4, 1.5], [4.8, 1.8], [-6.8, 3.2], [7.0, 3.0], [-9.2, 2.0]], 13.0]]

## in: "house" or a number in REELS. do: the scene or the shot. For the house: from (seconds into the scene), and the first and the last picture [from where, at what, lens].
## For the streets: who, side, and act (swing, hop, eat). snap: the picture stands still and is a photograph.
const CUTS := [
	{"at": 0.0, "in": "house", "do": "hall", "from": 0.0, "cam": [[Vector3(-8.25, 1.50, 1.36), Vector3(-4.0, 1.15, 0.85), 66], [Vector3(-3.60, 1.60, 1.12), Vector3(0.2, 1.10, -1.75), 62]]},
	{"at": 2.0, "in": "house", "do": "steer", "from": 0.0, "cam": [[Vector3(-0.45, 1.42, -2.0), Vector3(-1.15, 1.02, 0.1), 56], [Vector3(-0.62, 1.36, -1.75), Vector3(-1.15, 1.05, 0.1), 52]]},
	{"at": 3.5, "in": 0, "do": "squeeze", "who": "gus", "side": 1.0, "buses": true},
	{"at": 4.5, "snap": true, "tilt": -0.06},
	{"at": 5.0, "in": "house", "do": "bus", "from": 0.0, "cam": [[Vector3(-0.15, 1.40, -1.75), Vector3(-1.05, 1.08, 0.05), 50], [Vector3(-0.35, 1.34, -2.05), Vector3(-1.10, 1.10, 0.05), 58]]},
	{"at": 6.25, "in": 1, "do": "swat", "who": "sol", "side": 1.0, "act": "swing", "buses": true},
	{"at": 6.75, "snap": true, "tilt": 0.05},
	{"at": 7.25, "in": "house", "do": "toss", "from": 0.0, "cam": [[Vector3(2.55, 1.25, -1.90), Vector3(1.05, 1.35, -0.1), 54], [Vector3(2.45, 1.10, -1.80), Vector3(1.02, 1.62, -0.1), 58]]},
	{"at": 8.25, "in": "house", "do": "toss", "from": 1.6, "cam": [[Vector3(1.45, 1.50, -0.85), Vector3(0.22, 1.50, -2.7), 48], [Vector3(1.22, 1.50, -1.15), Vector3(0.24, 1.48, -2.7), 44]]},
	{"at": 9.4, "snap": true, "tilt": -0.04},
	{"at": 10.0, "in": "house", "do": "band", "from": 1.2, "cam": [[Vector3(0.45, 1.10, -0.85), Vector3(3.0, 1.02, -0.30), 56], [Vector3(0.70, 1.25, -0.35), Vector3(3.0, 1.04, -0.30), 56]]},
	{"at": 11.0, "in": 2, "do": "top", "who": "mina", "side": 1.0},
	{"at": 11.75, "in": 2, "do": "face", "who": "vik", "side": -1.0},
	{"at": 12.25, "in": "house", "do": "wrestle", "from": 0.25, "cam": [[Vector3(2.55, 1.30, 2.92), Vector3(2.70, 0.98, 1.0), 50], [Vector3(2.80, 1.22, 2.72), Vector3(2.70, 0.95, 1.0), 48]]},
	{"at": 13.5, "in": 1, "do": "low", "who": "odarka", "side": -1.0, "act": "tuck"},
	{"at": 14.0, "snap": true, "tilt": 0.06},
	{"at": 14.5, "in": "house", "do": "howl", "from": 0.5, "cam": [[Vector3(-0.35, 1.32, 0.10), Vector3(-1.35, 0.78, -2.3), 46], [Vector3(-0.55, 1.26, -0.15), Vector3(-1.38, 0.78, -2.3), 44]]},
	{"at": 15.25, "in": 2, "do": "hop", "who": "dave", "side": 1.0, "act": "hop"},
	{"at": 15.75, "in": "house", "do": "group", "from": 0.0, "cam": [[Vector3(1.05, 1.18, 2.80), Vector3(1.22, 1.00, -1.0), 50], [Vector3(1.12, 1.18, 2.66), Vector3(1.22, 1.00, -1.0), 49]]},
	{"at": 17.0, "snap": true, "tilt": -0.03, "wide": true}]

## Taken at the house for the credits: [scene, seconds into it, camera from, at, lens].
const PORTRAITS := {
	"gus": ["steer", 2.38, Vector3(-0.72, 1.35, -1.55), Vector3(-1.13, 1.30, 0.1), 46],
	"vik": ["band", 2.2, Vector3(1.15, 1.25, -0.15), Vector3(2.60, 1.22, 0.35), 50],
	"sol": ["group", 0.4, Vector3(-0.35, 1.05, 1.35), Vector3(-0.42, 1.10, -0.6), 44],
	"mina": ["band", 1.5, Vector3(1.75, 1.10, -1.25), Vector3(3.05, 0.80, -0.95), 52],
	"odarka": ["wrestle", 1.75, Vector3(3.02, 1.45, 2.25), Vector3(2.28, 1.02, 1.05), 44],
	"walker": ["toss", 2.95, Vector3(0.80, 1.52, -1.45), Vector3(0.24, 1.45, -2.7), 44],
	"dave": ["toss", 0.92, Vector3(2.05, 1.05, -1.55), Vector3(1.08, 1.75, -0.1), 56],
	"saba": ["hall", 2.6, Vector3(-3.62, 1.52, -0.45), Vector3(-3.24, 1.42, -1.90), 50]}
## And in the streets: [in which reel, how, which side the camera is on, how far ahead, how high, how far to the side, lens, how the bike is laid over].
const ACTION := {
	"gus": [0, "eat", 1.0, 1.9, 0.75, 1.5, 50, 0.10], "mina": [0, "skid", -1.0, 1.7, 0.45, 1.7, 52, 0.42], "sol": [1, "swing", 1.0, 1.8, 0.70, 1.6, 54, -0.12], "odarka": [1, "tuck", -1.0, 1.8, 0.55, 1.5, 48, -0.28],
	"vik": [1, "hop", 1.0, 1.7, 0.45, 1.35, 52, 0.12], "walker": [2, "late", -1.0, 1.9, 0.85, 1.4, 48, 0.05], "dave": [2, "hop", 1.0, 1.9, 0.25, 1.6, 54, -0.15], "saba": [0, "tuck", 1.0, 1.9, 0.60, 1.5, 48, 0.24]}

const EACH := 2.5                    # bars for everybody
const YOURS := 3.5                   # and for you, at the end: with eight of us that is up to LAST

## [how it is set, what it says]. "" alone is an empty line.
const ROLL := [
	["logo", "ALLEYKAT"], ["logo2", "2099"], [""], [""],
	["head", "A GAME BY"], ["name", "CRITERIUM GAMES"], [""], [""],
	["head", "CREATIVE DIRECTOR"], ["name", "MAXIMILIAN FRANCIS"], [""], [""],
	["head", "CODE, ART, SOUND AND SONGS"], ["name", "CLAUDE"], ["note", "BY ANTHROPIC"], [""], [""],
	["head", "BUILT WITH"], ["line", "GODOT ENGINE"], ["line", "BLENDER"], ["line", "PYTHON AND NUMPY"], [""],
	["head", "VOICES THAT BELONG TO NOBODY"], ["line", "KOKORO"], ["line", "CHATTERBOX"], [""], [""],
	["head", "SPECIAL THANKS"], ["line", "BRAD HAAS"], ["line", "JOSH VANDERAA"], ["line", "BRYAN POWELL"], ["line", "TYLER KNECHT"], ["line", "HUNTER CHAMBERS"], ["line", "BRADLEY SEARLE"], ["line", "ENZO FURRARI"], ["note", "GOOD DOG."], [""], [""],
	["head", "AND STARRING"], ["name", "YOU"]]
const STEP := {"logo": 30.0, "logo2": 20.0, "head": 14.0, "name": 19.0, "line": 14.5, "note": 12.0, "": 11.0}

var party: Party
var reels: Array[Race] = []
var looks := {}                      # what each of us has on
var at := -1                         # which of CUTS
var prints := {}                     # photographs: "party gus", "race gus", "enzo", and the numbers of the CUTS that took one
var order := []                      # all of us as they come in the credits. You are last
var _buses: Array[Node3D] = []
var _heard := {}
var _sum := 0.0                      # how long the roll is
var _cam: Camera3D                   # the one in the house
var _still := false                  # the picture stands still


## A camera that takes one picture and keeps it. No copying: the picture stays where it was drawn.
class Print extends SubViewport:
	func _init(p_size: Vector2i) -> void:
		size = p_size
		render_target_update_mode = UPDATE_DISABLED
		scaling_3d_scale = 1.0
		add_child(Camera3D.new())

	func take(from: Transform3D, lens: float, near := 0.1) -> void:
		var c: Camera3D = get_child(0)
		c.global_transform = from
		c.fov = lens
		c.near = near
		c.far = 900.0
		c.make_current()
		render_target_update_mode = UPDATE_ONCE


## What is drawn over the film, and the credits.
class Sheet extends PixelUI:
	var on: Ending
	const PAPER := Color("f3ecdc")
	const AGED := Color(1.0, 0.93, 0.70)              # old photographs: what is left of the light, yellower with less blue
	const VEIL := Color(0.93, 0.76, 0.45, 0.17)       # and how far they have faded: this lies over everything, black included

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		fresh()
		if on.t >= Ending.CREDITS: _credits()
		else: _film()
		if on.t > Ending.CURTAIN - 0.6: draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, smoothstep(Ending.CURTAIN - 0.6, Ending.CURTAIN - 0.1, on.t)))
		if on.t < 0.35: draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 1.0 - on.t / 0.35))

	func _film() -> void:
		var W := size.x
		var H := size.y
		var c: Dictionary = Ending.CUTS[maxi(on.at, 0)]
		if "snap" in c:
			var age: float = (on.t - c.at) * Ending.MEASURE
			draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09, 0.62))
			var wide: bool = "wide" in c
			_bars(W, H)
			_photo(on.prints[on.at], Vector2(W / 2, H / 2 - 8), 200.0, c.tilt, age, "", wide)
			_flash(age)
			return
		_bars(W, H)
		if fmod(on.t, 1.0) < 0.6: txt("ANY BUTTON: SKIP", W / 2, H - 14, PixelUI.DIM, 1, 1)

	func _bars(W: float, H: float) -> void:
		for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)

	func _flash(age: float) -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.9 * exp(-age * 9.0)))

	## A polaroid with its picture `tall` high, round `at`. It lands `age` seconds ago, and the picture takes a moment to come up.
	func _photo(p: Ending.Print, at: Vector2, tall: float, tilt: float, age: float, words := "", wide := false) -> void:
		if age < 0.0 or p == null: return
		var drop := exp(-age * 16.0)
		var grow := 1.0 + 0.55 * drop
		var w := tall * (float(p.size.x) / p.size.y if wide else 1.0)
		var rim := tall * 0.065
		var foot := tall * (0.20 if words != "" else 0.15)
		var card := Rect2(-w / 2 - rim, -tall / 2 - rim, w + rim * 2, tall + rim + foot)
		draw_set_transform(at + Vector2(3, 4) * (1.0 + 5.0 * drop), tilt, Vector2.ONE * grow)
		draw_rect(card, Color(0.02, 0.0, 0.05, 0.55 * (1.0 - drop)))
		draw_set_transform(at, tilt, Vector2.ONE * grow)
		draw_rect(card, PAPER)
		var pic := Rect2(-w / 2, -tall / 2, w, tall)
		var cut := (p.size.x - p.size.y * w / tall) / 2.0
		draw_texture_rect_region(p.get_texture(), pic, Rect2(cut, 0, p.size.x - cut * 2.0, p.size.y), AGED)
		draw_rect(pic, VEIL)
		draw_rect(pic, Color(0.16, 0.13, 0.10, 0.75 * exp(-maxf(0.0, age - 0.05) * 7.0)))
		draw_rect(pic, Color(0.10, 0.05, 0.02), false, 0.7)
		draw_set_transform(Vector2.ZERO)
		if words != "":
			var k := minf(tall * 0.0165, tall * 0.0165 * w * 0.94 / big_width(words, tall * 0.0165, "name"))
			big(words, at + Vector2(0, (tall / 2 + foot * 0.52) * grow).rotated(tilt), k * grow, Color("241a30"), 1, "name", tilt, false)

	# ---------------------------------------------------------------- the credits
	func _credits() -> void:
		var W := size.x
		var H := size.y
		var t := on.t
		draw_rect(Rect2(0, 0, W, H), Color(0.06, 0.02, 0.10, lerpf(0.0, 0.70, smoothstep(0.0, 0.4, t - Ending.CREDITS))))
		if t >= Ending.LAST:
			_last((t - Ending.LAST) * Ending.MEASURE)
			return
		_roll(W - 118.0, H)
		for i in on.order.size():
			var from: float = Ending.CREDITS + i * Ending.EACH
			var long: float = Ending.YOURS if i == on.order.size() - 1 else Ending.EACH
			if t < from or t >= from + long: continue
			_who(on.order[i], (t - from) * Ending.MEASURE, long * Ending.MEASURE, i)

	func _who(id: String, age: float, long: float, i: int) -> void:
		var gone := smoothstep(long - 0.22, long, age)
		var side := -1.0 if i % 2 else 1.0
		var off := Vector2(-280.0 * gone * gone, 0)
		_photo(on.prints["race " + id], Vector2(196, 88) + off * 1.1, 112.0, 0.075 * side, age - 0.40)
		_photo(on.prints["party " + id], Vector2(88, 106) + off, 128.0, -0.055 * side, age)
		var said: Array = Party.told().RIDERS[id].NOW
		var x := 16.0 + off.x
		var full: String = Riders.of(id).name
		if age > 0.25: tape(full, Vector2(x + minf(big_width(full, 2.2, "name"), 210.0) / 2 + 8, 209), 2.2, -0.02 * side, (age - 0.25) * 4.0, 232.0)
		for k in said.size():
			var shown := int((age - 0.75 - k * 0.55) * 60.0)
			if shown > 0: big(str(said[k]).left(shown), Vector2(x + 2, 230 + k * 13), minf(1.25, 1.25 * 240.0 / big_width(str(said[k]), 1.25, "small")), PixelUI.INK if k == 0 else PixelUI.YEL, 0, "small")

	func _roll(mid: float, H: float) -> void:
		var y := H + 6.0 - (on.t - Ending.CREDITS) / (Ending.LAST - Ending.CREDITS) * (H + on._sum + 10.0)
		for l: Array in Ending.ROLL:
			var high: float = Ending.STEP[l[0]]
			var fade := clampf(minf(y + high - 4.0, H - y) / 22.0, 0.0, 1.0)
			if l[0] != "" and fade > 0.0:
				var m := Vector2(mid, y + high / 2)
				match l[0]:
					"logo": big(l[1], m, 3.6 * 206.0 / big_width(l[1], 3.6, "logo"), Color(PixelUI.HOT, fade), 1, "logo")
					"logo2": big(l[1], m, 2.4, Color(PixelUI.CYAN, fade), 1, "logo")
					"head": big(l[1], m, 1.0, Color(PixelUI.YEL, fade), 1, "small")
					"name": big(l[1], m, minf(2.3, 2.3 * 208.0 / big_width(l[1], 2.3, "loud")), Color(PixelUI.INK, fade), 1, "loud")
					"line": big(l[1], m, 1.4, Color(PixelUI.INK, fade), 1, "small")
					"note": big(l[1], m, 1.0, Color(PixelUI.CYAN, fade), 1, "small")
			y += high

	## The dog, the group, and whose game it was.
	func _last(age: float) -> void:
		var W := size.x
		_photo(on.prints[Ending.CUTS.size() - 1], Vector2(W / 2 - 62, 96), 116.0, -0.05, age, "", true)
		_photo(on.prints.enzo, Vector2(W / 2 + 104, 106), 104.0, 0.07, age - 0.40, "ENZO")
		if age > 0.8:
			big("THANKS FOR RIDING.", Vector2(W / 2, 208), 3.0, PixelUI.YEL, 1, "loud", -0.02)
			txt("© 2026 CRITERIUM GAMES. ALL RIGHTS RESERVED.", W / 2, 240, PixelUI.INK, 1, 1)


func _ready() -> void:
	set_process(false)
	var l := CanvasLayer.new()
	l.layer = 5
	ui = Sheet.new()
	ui.on = self
	ui.visible = false
	l.add_child(ui)
	add_child(l)
	for line: Array in ROLL: _sum += STEP[line[0]]
	order = Riders.ids().filter(func(id: String) -> bool: return id != Game.rider) + [Game.rider]


func _exit_tree() -> void:
	for n: Node in reels + [party]: if is_instance_valid(n) and not n.is_inside_tree(): n.free()


# ---------------------------------------------------------------- before the first picture
func build(breathe := Callable()) -> void:
	for id: String in Riders.ids(): looks[id] = Party.look(id)
	party = Party.new()
	add_child(party)
	_cam = Camera3D.new()
	_cam.near = 0.08
	party.add_child(_cam)
	_cam.make_current()
	await party.build(looks, Party.crowd(), breathe)
	for id: String in PORTRAITS:
		var p: Array = PORTRAITS[id]
		party.set_scene(p[0])
		party.play(p[1])
		await _print("party " + id, Transform3D(Basis(), p[2]).looking_at(p[3]), p[4])
	party.set_scene("hall")
	party.play(1.2)
	for id: String in party.guests: party.guests[id].visible = false      # a portrait: nobody else in it
	await _print("enzo", Transform3D(Basis(), Vector3(-2.52, 0.92, 0.34)).looking_at(Vector3(-3.10, 0.70, -0.42)), 40.0)
	for id: String in party.guests: party.guests[id].visible = true
	remove_child(party)
	for r: Array in REELS: await _reel(r, breathe)


func _print(what: Variant, from: Transform3D, lens: float) -> void:
	_develop(what, Vector2i(360, 360), from, lens)
	for k in 2: await get_tree().process_frame


func _develop(what: Variant, size_: Vector2i, from: Transform3D, lens: float) -> void:
	var p := Print.new(size_)
	add_child(p)
	prints[what] = p
	p.take(from, lens)


## One of the REELS, with riders of ours in it, and their photographs.
func _reel(r: Array, breathe: Callable) -> void:
	CityMap.load_level(CityMap.LEVELS.find(r[0]))
	Weld.forget()
	var c := City.new()
	add_child(c)
	await c.build(breathe)
	remove_child(c)
	var a := Race.new(true)
	a.process_mode = Node.PROCESS_MODE_DISABLED
	a.mode = Race.FILM
	a.level = CityMap.LEVELS.find(r[0])
	a.star = local(r[0])
	a.riders = r[3].size()
	a.rules = Game.DIFFICULTY[1][1].duplicate()
	a.rules.traffic = int(a.rules.traffic * 0.35)
	a.rules.bars = 1
	a.rules.temper = 0.0
	a.spot = {"at": place(r[0], r[1], r[2]) + 12.0, "speed": r[5], "rows": r[4]}
	a.city = c
	add_child(a)
	for i in a.bikes.size():
		var b: Bike = a.bikes[i]
		b.build = looks[r[3][i]]
		b.racer = r[3][i]
		b.visual.setup(b.build)
		b.rig.setup(b.build)
		b.invuln = INF
		b.top = r[5]
		b.ai.upright = true
		b._smoke.visible = false
	if breathe: await breathe.call()
	race = a
	for id: String in ACTION: if REELS[ACTION[id][0]] == r: await _action(id)
	await c.rehearse()
	remove_child(a)
	race = null
	reels.append(a)


## Somebody caught at their best. Nothing is moving: they are put into the pose, everybody else is taken out of the picture, and then all is as it was.
func _action(id: String) -> void:
	var p: Array = ACTION[id]
	var b := _rider(id)
	var side: float = p[2]
	match p[1]:
		"swing":
			b.swing = 0.46
			b.swing_side = int(side)
		"tuck": b.tuck = 1.0
		"eat": b.eating = 0.5
		"skid": b.steer = -signf(p[7]) * 0.9
	b.throttle = 0.4
	b._lean = p[7]
	b.visual.crank_angle = 0.4 if p[1] != "hop" else PI / 2.0
	b._pose(0.0)
	var up := 0.0
	if p[1] == "hop":
		up = 0.62
		b.position.y += up
		b.visual.transform = Transform3D(Basis(Vector3.RIGHT, 0.14) * Basis(Vector3.BACK, p[7]), Vector3.ZERO)
		b.rig.global_transform = b.global_transform * b.visual.transform
		b.rig.ride(b.visual, 0.0, 0.0, 0.0, 1, 0.0, side * -0.3, 0.0, 0.0, 1.0)
		b._shadow.position.y -= up
	if p[1] == "late": b.rig.ride(b.visual, 0.0, 0.0, 0.0, 1, 0.0, side * -0.75)
	for o in race.bikes: o.visible = o == b
	for o in race.bikes: o.rig.visible = o == b
	var f := Vector3(b.forward().x, 0, b.forward().y)
	var out := f.cross(Vector3.UP) * side
	var feet := b.global_position - Vector3.UP * up
	for c in race.traffic.cars: c.visible = c.pos.distance_to(b.pos) > 9.0
	await _print("race " + id, Transform3D(Basis(), feet + f * p[3] + out * p[5] + Vector3.UP * p[4]).looking_at(feet + Vector3.UP * (0.88 + up * 0.75) + f * 0.1).rotated_local(Vector3.BACK, 0.10 * side), p[6])
	for o in race.bikes:
		o.visible = true
		o.rig.visible = true
	for c in race.traffic.cars: c.visible = true
	b._shadow.position.y += up
	b.swing = 0.0
	b.tuck = 0.0
	b.eating = 0.0
	b.steer = 0.0
	b._lean = 0.0
	b._pose(0.0)


func _rider(id: String) -> Bike:
	for b in race.bikes: if b.racer == id: return b
	return race.player


# ---------------------------------------------------------------- and roll
func roll() -> void:
	t = 0.0
	ui.visible = true
	if sync: Game.music("ending", false)
	set_process(true)
	_process(0.0)


## Somebody has seen enough: from the film to the credits, and from there home.
func land() -> void:
	if not is_processing(): return
	if t < CREDITS: _jump(CREDITS)
	elif t < CURTAIN - 0.6 and t > CREDITS + 0.2: _jump(CURTAIN - 0.6)


func _jump(to: float) -> void:
	for i in CUTS.size(): if "snap" in CUTS[i] and not i in prints: _missed(i)      # the last card shows one of them
	t = to
	if sync: Game._music.seek(to * MEASURE)
	_process(0.0)


## A photograph of the film that was skipped. Only the group's is needed again.
func _missed(i: int) -> void:
	if i != CUTS.size() - 1: return
	var c: Dictionary = CUTS[i - 1]
	_stage("house")
	party.set_scene(c.do)
	party.play((CUTS[i].at - c.at) * PARTY)
	_look(c.cam[1])
	_develop(i, Vector2i(640, 360), _cam.global_transform, _cam.fov)
	at = i


func _process(dt: float) -> void:
	t += minf(dt, 0.1) / MEASURE
	var heard := Game.music_at() if sync and not OS.has_feature("movie") else -1.0
	if heard >= 0.0: t += clampf(heard / MEASURE - t, -0.03, 0.03) * minf(dt * 8.0, 1.0)      # ease back to the beat
	if t >= CURTAIN:
		set_process(false)
		finished.emit()
		return
	clock = t * MEASURE
	if t >= CREDITS:
		_behind()
		return
	var now := 0
	for i in CUTS.size(): if t >= CUTS[i].at: now = i
	while at < now:
		at += 1
		if at == now or "snap" in CUTS[at]: _open(CUTS[at])
	if _still: return
	var c: Dictionary = CUTS[at]
	var long: float = (CUTS[at + 1].at if at + 1 < CUTS.size() else CREDITS) - c.at
	var k := clampf((t - c.at) / long, 0.0, 1.0)
	if c.in is String:
		party.play(c.from + (t - c.at) * PARTY)
		_look(range(3).map(func(i: int) -> Variant: return lerp(c.cam[0][i], c.cam[1][i], smoothstep(0.0, 1.0, k) if c.do == "hall" else k)))
	else:
		_follow(dt)
		_drive(dt)
		_ride_shot(k)


## The party goes on behind the credits.
func _behind() -> void:
	if party.scene != "dance" or not party.is_inside_tree():
		_stage("house")
		party.set_scene("dance")
		_still = false
	party.play((t - CREDITS) * PARTY)
	var k := (t - CREDITS) / (CURTAIN - CREDITS)
	_look([Vector3(-0.9, 1.45, 2.85).lerp(Vector3(1.9, 1.35, 2.75), k), Vector3(0.9, 1.0, -1.2).lerp(Vector3(1.5, 1.0, -1.2), k), 58.0])


## Everything that happens at a cut.
func _open(c: Dictionary) -> void:
	_still = "snap" in c
	if _still:
		var cam := get_viewport().get_camera_3d()
		_develop(at, Vector2i(640, 360), cam.global_transform, cam.fov)
		if race: race.process_mode = Node.PROCESS_MODE_DISABLED
		if sync: Game.sfx("shutter", -3.0)
		return
	_stage(c.in)
	if c.in is String:
		party.set_scene(c.do)
		return
	shot = c.do
	who = _rider(c.who)
	_side = c.side
	_from = c.at
	_long = (CUTS[at + 1].at - c.at) * MEASURE / Film.BAR
	_near = -1
	_follow(0.0)
	if shot in ALONE: _alone()
	_clear_road(14.0, who.speed() * _long * Film.BAR + 30.0)
	match c.get("act", ""):
		"tuck":
			who.ai.upright = false
			who.tuck = 1.0
	for b in _buses: b.queue_free()
	_buses.clear()
	if c.get("buses", false): _meet()


## Nobody between them and the camera. Whoever was is a little way behind them, and on a cut nobody sees that.
const ALONE := ["squeeze", "swat", "low", "hop"]

func _alone() -> void:
	var f := who.forward()
	var back := 4.5
	for b in race.bikes:
		var d: Vector2 = b.pos - who.pos
		if b == who or b.state != Bike.S.RIDE or d.dot(f) < -4.0 or d.dot(f) > 12.0: continue
		b.place_at(who.pos - f * back + f.orthogonal() * (0.9 if int(back * 2.0) % 2 else -0.9), who.heading)
		b.vel = who.vel
		b.reset_physics_interpolation()
		back += 2.5


## In front of the camera: the house, or one of the reels. Never both, they have their own air.
func _stage(what: Variant) -> void:
	if race and (what is String or reels[what] != race):
		race.process_mode = Node.PROCESS_MODE_DISABLED
		remove_child(race)
		race = null
	if what is String:
		if not party.is_inside_tree():
			get_tree().physics_interpolation = false
			add_child(party)
			move_child(party, 0)
		_cam.make_current()
		return
	if party.is_inside_tree(): remove_child(party)
	if race == null:
		race = reels[what]
		CityMap.load_level(race.level)
		add_child(race)
		move_child(race, 0)
		race.city.air()
	race.process_mode = Node.PROCESS_MODE_INHERIT
	race.cam.make_current()


func _look(c: Array) -> void:
	_cam.fov = c[2]
	_cam.look_at_from_position(c[0], c[1])


# ---------------------------------------------------------------- in the streets
const GAP := 0.95                    # from the bars to a bus, on either side

## A bus on the left, a bus on the right, and somebody who thinks there is room.
func _meet() -> void:
	for s: float in [-1.0, 1.0]:
		var n := Node3D.new()
		race.add_child(n)
		var m := Traffic.dressed("Bus", 0)
		n.add_child(m)
		n.set_meta("off", s)
		_buses.append(n)
	_drive(0.0)


## The buses do nine tenths of what the rider does, so that they come past.
func _drive(_dt: float) -> void:
	for n in _buses:
		var s: float = n.get_meta("off")
		var ahead := lerpf(6.0, 2.0, clampf((t - _from) / 1.0, 0.0, 1.0)) + (2.4 if s > 0.0 else 0.0)
		var p := _rail(_s + ahead)
		var wide := 1.30 + GAP
		if shot == "swat": wide = 1.30 + (0.95 if s == _side else 4.2)
		var at_: Vector2 = p[0] + Vector2(-p[1].y, p[1].x) * (_lat + s * wide)
		n.global_position = Vector3(at_.x, CityMap.height(at_), at_.y)
		n.rotation = Vector3(atan(CityMap.slope(at_, p[1])), atan2(-p[1].x, -p[1].y), 0)


func _ride_shot(k: float) -> void:
	var f2: Vector2 = _rail(_s)[1]
	var here := _at(who).origin
	var me := here + Vector3.UP * 0.95
	match shot:
		"squeeze": _aim(_over(_s + lerpf(4.3, 2.9, k), _lat + 0.10, lerpf(0.55, 0.75, k)), me + Vector3.UP * 0.05, 58.0, 0.05 * _side)
		"swat":
			_when((1.0 - k) * _long * Film.BAR < 0.25, func() -> void: who.attack(1 if _side > 0.0 else -1))
			_aim(_over(_s + lerpf(2.9, 2.4, k), _lat - _side * 0.9, 0.80), me + Vector3(-f2.y, 0, f2.x) * _side * 0.42 + Vector3.UP * 0.12, 62.0, 0.10 * _side)
		"low":
			who.tuck = 1.0                                    # down, and staying there
			_aim(_over(_s + lerpf(3.0, 2.2, k), _lat + 0.95 * _side, 0.38), me - Vector3.UP * 0.12, 56.0, -0.14 * _side)
		"hop":
			_when(k > 0.12, func() -> void: who.jump(0.5))
			_aim(_over(_s + lerpf(3.4, 2.7, k), _lat + 1.2 * _side, 0.28), me + Vector3.UP * 0.12, 62.0, -0.12 * _side)
		_: _shoot(k)


## Once in every cut.
func _when(now: bool, what: Callable) -> void:
	if not now or _heard.has(at): return
	_heard[at] = true
	what.call()
