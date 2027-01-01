class_name Party extends Node3D
## The house in the ending, and everybody in it. The models are from tools/house_models.py, what people do is in Acts, who they are and what they wear is up to assets/ending.json.
## Floor plan, seen from above, in metres: the living room is x -4..4, z -3..3, the couch against the far wall (-Z) and the camera usually near the other one. The kitchen is behind
## it, x -0.6..4.6, z -6.1..-3.1, through a wide opening at x 0.75..3.35. The hall runs from the front door at x -8.6 to x -4, z 0.1..1.7. Walls can only be seen from inside.

const FILE := "res://assets/ending.json"
const SEAT := 0.36                    # from the front edge of the couch to the hips

## Where everybody is when nothing says otherwise: [x, z, which way they face (degrees, 0 = away from the camera, 180 = at it, 90 = left), what they do, their own number].
## Rivals are "r0" to "r8", in no particular order.
const HOME := {
	"gus": [-2.02, -2.41, 180, "sofa", 0.3], "sol": [-1.40, -2.41, 180, "sofa", 1.4], "mina": [-0.78, -2.41, 180, "sofa", 2.6], "vik": [-2.75, 0.10, -60, "listen", 0.8],
	"walker": [0.28, -2.72, 180, "wall", 0.0], "odarka": [0.55, -0.55, 75, "listen", 1.7], "dave": [1.45, -1.70, 150, "talk", 0.0], "saba": [-3.20, -1.88, 90, "mix", 0.0],
	"r0": [2.35, -2.35, 60, "listen", 3.1], "r1": [1.50, -3.75, -100, "talk", 1.1], "r2": [2.45, -4.05, 80, "listen", 0.5], "r3": [2.95, -3.55, 130, "dance", 2.0], "r4": [1.15, -4.75, 200, "listen", 2.2],
	"r5": [3.25, -4.75, 160, "dance", 0.6], "r6": [2.85, 0.10, 95, "talk", 2.4], "r7": [1.85, 0.30, -80, "listen", 4.0], "r8": [-3.05, 2.10, -110, "listen", 1.0]}

## Who does something else for once.
const SCENES := {
	"hall": {"vik": [-0.30, -1.15, 50, "listen", 0.8], "gus": [-1.15, 0.20, 0, "talk", 0.4], "dave": [-2.02, -2.41, 180, "sofa", 0.3], "r8": [-3.20, 2.25, 40, "dance", 1.0]},
	"steer": {"gus": [-1.15, 0.10, 0, "steer", 0.0], "dave": [-2.02, -2.41, 180, "sofa", 0.3]},
	"bus": {"sol": [-1.15, 0.05, 0, "bus", 0.0]},
	"toss": {"dave": [1.15, -0.10, 12, "toss", 0.0], "odarka": [-0.35, -0.10, -80, "look_up", 1.0], "vik": [3.10, -0.10, 95, "look_up", 2.0], "r0": [1.75, -3.35, 175, "look_up", 3.0], "r7": [2.35, 1.25, 60, "look_up", 0.0], "r6": [0.20, 1.55, -40, "look_up", 2.5]},
	"band": {"odarka": [-0.45, 0.45, -110, "listen", 1.7], "mina": [3.10, -0.95, 90, "drum", 0.0], "vik": [2.60, 0.35, 75, "bass", 0.0], "r6": [2.55, -2.10, 120, "dance", 1.2], "r7": [3.25, 1.45, 80, "dance", 3.0], "dave": [1.35, -2.75, 160, "listen", 0.0], "r0": [2.00, -3.20, 170, "cheer", 1.0]},
	"wrestle": {"odarka": [2.10, 1.10, -90, "wrestle", 1.0], "r6": [3.30, 1.10, 90, "wrestle", -1.0], "r7": [2.55, 0.05, 185, "cheer", 1.0], "vik": [1.75, 0.10, 200, "cheer", 3.0], "r0": [3.35, 0.10, 165, "cheer", 0.4], "dave": [2.10, -0.65, 180, "listen", 0.0], "r2": [2.95, -0.75, 175, "dance", 2.0]},
	"howl": {"gus": [-2.02, -2.41, 180, "howl", 0.0], "sol": [-1.40, -2.41, 180, "howl", 1.8], "mina": [-0.78, -2.41, 180, "howl", 3.6], "vik": [-2.95, -1.30, -110, "listen", 0.8]},
	"dance": {"mina": [1.35, -0.15, 170, "dance", 0.5], "vik": [2.20, -0.60, 195, "dance", 1.4], "dave": [0.60, -0.75, 160, "dance", 2.3], "odarka": [2.80, 0.10, 210, "dance", 3.2], "r0": [1.55, -1.50, 180, "dance", 0.0], "r6": [2.75, -1.70, 190, "cheer", 1.0], "r7": [0.30, 0.55, 140, "cheer", 3.0]},
	"group": {"vik": [0.32, -1.30, 178, "cheer", 0.0], "walker": [0.98, -1.35, 180, "shades", 0.0], "odarka": [1.62, -1.32, 180, "peace", 0.0], "dave": [2.28, -1.30, 182, "cheer", 3.0], "gus": [0.62, -0.40, 176, "crouch", -1.0], "sol": [-0.42, -0.62, 168, "flex", 0.0], "mina": [1.98, -0.42, 186, "crouch", 1.0], "saba": [2.60, -0.32, 190, "crouch", -1.0],
		"r0": [-0.38, -1.62, 178, "lean", 1.0], "r7": [2.92, -1.42, 184, "lean", -1.0], "r6": [2.02, -2.20, 180, "cheer", 1.5], "r1": [0.66, -2.25, 180, "cheer", 0.5], "r2": [1.32, -2.30, 180, "cheer", 3.5], "r3": [2.70, -2.40, 180, "peace", 0.0], "r4": [1.20, -3.55, 180, "cheer", 1.0], "r5": [2.20, -3.60, 180, "dance", 2.0],
		"r8": [3.02, -0.62, 176, "peace", 0.0]}}
const DOG := {"": Vector3(-3.10, 0.34, -0.62), "group": Vector3(1.32, -0.06, -0.12)}      # where the backpack with Enzo in it has been put down: in the armchair, mostly
const PIZZA := [1.02, 2.12]           # seconds into the toss: out of Dave's hands, and on somebody's head

static var _told := {}

var guests := {}                      # by name: "gus" to "saba", "r0" to "r8"
var bikes: Array[BikeVisual] = []
var scene := ""
var pie: MeshInstance3D
var record: MeshInstance3D
var enzo: Pup
var _pack: Node3D
var _lamps: Array[OmniLight3D] = []


class Guest extends Node3D:
	var rig := RiderRig.new()
	var act := "listen"
	var k := 0.0
	var cup: MeshInstance3D
	var sticks: Array[MeshInstance3D] = []
	var worn: Node3D                      # a pizza
	var body: Dictionary                  # what they have on

	func dress(build: Dictionary, cap := Color.WHITE) -> void:
		body = build
		add_child(rig)
		rig.setup(build, cap)
		add_child(Psx.blob(Vector2(0.75, 0.65), 0.55))

	func play(t: float) -> void:
		var a := Acts.at(act, t, k)
		rig.act(a)
		var i := 0 if act == "wrestle" else 1
		cup.visible = act in ["listen", "talk", "sofa", "wall", "look_up"] or act == "wrestle" and k > 0.0
		if cup.visible:
			var f := rig.fist(i)
			var tip: float = f.basis.y.z * 0.0
			cup.transform = Transform3D(Basis(Vector3.RIGHT, 0.75 * _sip(a, i) + tip), f.origin + Vector3(0, -0.055, -0.028))
		for n in sticks.size():
			sticks[n].visible = act == "drum"
			if act == "drum":
				var at := rig.fist(n).origin
				var tip_ := Vector3(-0.02 if n else 0.02, 0.40 + maxf(0.0, at.y - 0.62) * 1.3, -0.60)
				sticks[n].transform = Transform3D(Basis(Quaternion(Vector3.UP, (tip_ - at).normalized())), at)

	func _sip(a: Dictionary, i: int) -> float:
		return smoothstep(0.75, 1.0, 1.0 - absf(rig.fist(i).origin.y - (rig.parts.Torso.transform * rig.parts.Head.transform).origin.y) * 6.0) if a.hands[i][0] == "head" or a.hands[i][4] == "" else 0.0


# ---------------------------------------------------------------- who, in what
## assets/ending.json.
static func told() -> Dictionary:
	if _told.is_empty(): _told = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _told


## What one of us has on, and rides: as the file says, and otherwise anything.
static func look(id: String) -> Dictionary:
	var say: Variant = told().RIDERS[id].LOOKS
	if id == Game.rider and str(told().YOU) != "": say = told().YOU
	if say is String and say == "yours": return Game.outfit().merged({"WHO": id}, true)
	var fit := {"WHO": id}
	for cat: String in Game.PARTS:
		fit[cat] = randi() % Game.PARTS[cat].size()
		if say is Dictionary and cat in say:
			var at := number(cat, str(say[cat]))
			if at < 0: push_warning("ending.json: %s has no %s called %s" % [id, cat, say[cat]])
			else: fit[cat] = at
	return fit


## Where something is in Game.PARTS, by its name in the shop or by its file's.
static func number(cat: String, called: String) -> int:
	return Game.PARTS[cat].find_custom(func(p: Array) -> bool: return p[0] == called.to_upper() or p[1] == called or p[1].get_slice("/", 1) == called)


## The same, once the bag and the helmet are in the hall.
static func indoors(fit: Dictionary) -> Dictionary:
	var out := fit.merged({"BAG": Save.place("BAG", "none")}, true)
	var hat: String = Game.option("HEADWEAR", fit)[1]
	if hat.begins_with("helmet") or hat.begins_with("racer"): out.HEADWEAR = Save.place("HEADWEAR", "none")
	return out


## Which rivals come: those who have to, and then as good a mix as in a race.
static func crowd() -> Array:
	var sure: Array = told().GUESTS.map(func(c: String) -> int: return Rival.from(c)).filter(func(k: int) -> bool: return k >= 0)
	var all := sure.duplicate()
	for k: int in Rival.field([]): if not k in all: all.append(k)
	return all.slice(0, clampi(int(told().CROWD), 0, 9))


# ---------------------------------------------------------------- the house
## looks: by rider. rivals: numbers in Rival.ROSTER.
func build(looks: Dictionary, rivals: Array, breathe := Callable()) -> void:
	_rooms()
	_lights()
	for id: String in looks:
		_invite(id, indoors(looks[id]))
		if breathe: await breathe.call()
	var dyes := Rival.dyes(maxi(rivals.size(), 1))
	for i in rivals.size():
		_invite("r%d" % i, indoors(Rival.outfit(rivals[i], dyes[i])), Rival.ROSTER[rivals[i]][2])
		if breathe: await breathe.call()
	_park(looks)
	if breathe: await breathe.call()
	pie = _put("Pizza", Vector3.ZERO)
	set_scene("hall")


func _invite(id: String, fit: Dictionary, cap := Color.WHITE) -> void:
	var g := Guest.new()
	add_child(g)
	g.dress(fit, cap)
	g.cup = Psx.part("house", ["Cup", "Cup", "Can_cog", "Can_patch", "Can_doors"][guests.size() % 5])
	g.add_child(g.cup)
	if id == "mina":
		for n in 2:
			g.sticks.append(Psx.part("house", "Stick"))
			g.add_child(g.sticks[n])
	guests[id] = g


func _put(what: String, at: Vector3, turn := 0.0, on: Node3D = self) -> MeshInstance3D:
	var m := Psx.part("house", what)
	on.add_child(m)
	m.position = at
	m.rotation.y = deg_to_rad(turn)
	return m


## A picture on a wall: any texture, or the part of it that is `of`.
func _hang(tex: String, at: Vector3, turn: float, size_: Vector2, tilt := 0.0, of := Rect2(0, 0, 1, 1)) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 3:
		for j in 2:
			for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var q := (Vector2(i, j) + c) / Vector2(3, 2)
				st.set_normal(Vector3.BACK)
				st.set_uv(of.position + q * of.size)
				st.add_vertex(Vector3((q.x - 0.5) * size_.x, (0.5 - q.y) * size_.y, 0))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = Psx.mat(tex)
	add_child(m)
	m.position = at
	m.rotation = Vector3(0, deg_to_rad(turn), tilt)


func _rooms() -> void:
	_put("House", Vector3.ZERO)
	_put("Window", Vector3.ZERO)
	_put("FrontDoor", Vector3(-8.60, 0, 0.90))
	_put("Couch", Vector3(-1.40, 0, -2.05))
	_put("Armchair", Vector3(-2.75, 0, -0.62), 90)
	_put("Spool", Vector3(-1.40, 0, -0.95))
	_put("PizzaBox", Vector3(-1.72, 0.505, -0.76), -62)
	for c in [["Can_doors", -1.13, -0.72], ["Can_cog", -1.18, -1.22], ["Cup", -1.22, -0.58], ["Cup", -1.05, -0.95]]: _put(c[0], Vector3(c[1], 0.505, c[2]))
	_put("Spool", Vector3(2.70, 0, 1.10)).scale.y = 1.3            # one size up: knees go under it
	for x in [2.10, 3.30]: _put("CrateSeat", Vector3(x, 0, 1.10))
	_put("CrateSeat", Vector3(3.10, 0, -0.95))
	_put("Bucket", Vector3(2.52, 0, -0.95))
	_put("Stereo", Vector3(-3.74, 0, -1.90), 90)
	record = _put("Record", Vector3(-3.74, 0.64, -1.90))
	_put("RecordCrate", Vector3(-3.60, 0, -2.72), 80)
	_put("FloorLamp", Vector3(-2.85, 0, -2.70))
	_put("PizzaStack", Vector3(0.10, 0, 2.70), 12)
	_put("Counter", Vector3(2.35, 0, -6.08))
	_put("Fridge", Vector3(4.20, 0, -3.95), -90)
	_put("TrashBag", Vector3(-0.15, 0, -5.60))
	_put("PizzaBox", Vector3(1.10, 0.93, -5.78), 8)
	for c in [["Cup", 2.75], ["Cup", 2.90], ["Can_patch", 3.08], ["Cup", 0.72], ["Can_cog", 0.60]]: _put(c[0], Vector3(c[1], 0.92, -5.72))
	for b in [[Vector3(0.0, 2.72, -2.2), 0], [Vector3(0.6, 2.72, 0.4), 22], [Vector3(-6.3, 2.60, 0.9), 0], [Vector3(2.0, 2.72, -4.6), -12], [Vector3(2.1, 2.72, 2.2), -8]]: _put("Bulbs", b[0], b[1])
	_hang("house_banner", Vector3(2.05, 2.50, -2.955), 0, Vector2(2.3, 0.42), -0.02)
	_hang("house_rules", Vector3(0.27, 1.92, -2.965), 0, Vector2(0.62, 0.80), 0.03)
	# what used to be on lamp posts: [which one, where, which way it hangs, tilt]
	for f in [[0, -3.55, 1.78, -2.965, 0, -0.06], [6, -2.62, 1.92, -2.965, 0, 0.04], [2, -1.98, 1.66, -2.965, 0, -0.03], [1, -1.42, 1.94, -2.965, 0, 0.05], [4, -0.86, 1.70, -2.965, 0, -0.05], [7, -0.32, 1.92, -2.965, 0, 0.02],
			[3, 2.9, 1.72, 2.965, 180, 0.05], [6, 2.0, 1.86, 2.965, 180, -0.03], [5, 1.3, 1.66, 2.965, 180, 0.04], [0, 0.72, 1.90, 2.965, 180, -0.05], [7, -0.2, 1.80, 2.965, 180, 0.03], [2, -0.95, 1.64, 2.965, 180, -0.04], [1, -1.52, 1.92, 2.965, 180, 0.05], [4, -2.3, 1.70, 2.965, 180, -0.02],
			[7, -3.965, 1.80, 2.35, 90, 0.03], [3, -3.965, 1.66, -0.35, 90, -0.04], [5, 3.965, 1.70, 1.10, -90, 0.04], [6, 3.965, 1.82, 1.95, -90, -0.03], [2, -5.0, 1.75, 1.665, 180, 0.04], [6, -5.9, 1.82, 1.665, 180, -0.03], [1, -7.0, 1.70, 1.665, 180, 0.05]]:
		var loud: bool = f[0] > 5
		_hang(["poster_a", "poster_b"][f[0] - 6] if loud else "flyers", Vector3(f[1], f[2], f[3]), f[4], Vector2(0.56, 0.84) if loud else Vector2(0.34, 0.50), f[5], Rect2(0, 0, 1, 1) if loud else Rect2(f[0] % 3 * 43 / 128.0, f[0] / 3 * 0.5, 42 / 128.0, 0.5))
	var bag: String = "bag_pack"
	_pack = Psx.part("rider", "Bag_pack", {"bag": bag, "bag_c": bag, "bag_roll": bag, "bag_pack": bag})
	add_child(_pack)
	enzo = Pup.new(bag)
	_pack.add_child(enzo)


## Everybody's bike, in the hall. They lean on the wall and on each other, and two hang on it.
func _park(looks: Dictionary) -> void:
	var n := 0
	var floor_ := looks.size() - 2                          # and the last two go up
	for id: String in looks:
		var b := BikeVisual.new()
		add_child(b)
		b.setup(looks[id])
		b.crank_angle = n * 1.9
		b.pose([0.5, -0.4, 0.3, -0.6][n % 4], 0.0)
		if n < floor_: b.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0 + (180.0 if n % 2 else 0.0))) * Basis(Vector3.BACK, -0.16 if n % 2 else 0.16), Vector3(-7.75 + n * 3.2 / (floor_ - 1), 0, 0.42 + 0.10 * (n % 2)))
		else: b.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(90)) * Basis(Vector3.BACK, 0.05), Vector3(-7.2 + (n - floor_) * 1.9, 1.25, 0.30))
		bikes.append(b)
		n += 1


func _lights() -> void:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("0c0818")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.62, 0.50, 0.66)
	e.ambient_light_energy = 0.62
	we.environment = e
	add_child(we)
	for l in [[Vector3(-2.8, 1.75, -2.4), "ffb870", 1.5, 5.5], [Vector3(0.4, 2.45, 0.2), "ffc080", 1.15, 6.0], [Vector3(2.0, 2.4, -4.6), "ffe8c0", 1.5, 4.8], [Vector3(-6.3, 2.35, 0.9), "ff9a60", 1.4, 4.6], [Vector3(3.2, 1.9, -0.4), "ff4a9a", 0.8, 4.0], [Vector3(-2.6, 1.2, 2.4), "38c8ff", 0.6, 4.0]]:
		var o := OmniLight3D.new()
		o.position = l[0]
		o.light_color = Color(l[1])
		o.light_energy = l[2]
		o.omni_range = l[3]
		o.set_meta("energy", l[2])
		add_child(o)
		_lamps.append(o)


# ---------------------------------------------------------------- what goes on
func set_scene(what: String) -> void:
	scene = what
	var other: Dictionary = SCENES.get(what, {})
	for id: String in guests:
		var h: Array = other.get(id, HOME[id])
		var g: Guest = guests[id]
		g.position = Vector3(h[0], 0, h[1])
		g.rotation.y = deg_to_rad(h[2])
		g.act = h[3]
		g.k = h[4]
	_pack.position = DOG.get(what, DOG[""])


## Everything `t` seconds into the scene.
func play(t: float) -> void:
	for id: String in guests: guests[id].play(t)
	record.rotation.y = -t * 3.49                            # 33 a minute
	enzo.sit(t + 1.0)
	for i in _lamps.size(): if i > 3: _lamps[i].light_energy = _lamps[i].get_meta("energy") * (0.75 + 0.5 * pow(absf(cos(t / Acts.BEAT * PI / 2.0 + i)), 3.0))
	_pizza(t)


## Up from Dave's hands, a long time under the ceiling, and down on Walker, who wears it from then on.
func _pizza(t: float) -> void:
	pie.visible = scene == "toss" and "dave" in guests and "walker" in guests
	if not pie.visible: return
	var from: Guest = guests.dave
	var to: Guest = guests.walker
	var hands := from.transform * ((from.rig.fist(0).origin + from.rig.fist(1).origin) / 2.0 + Vector3(0, 0.06, -0.02))
	var head: Transform3D = to.transform * to.rig.parts.Torso.transform * to.rig.parts.Head.transform
	if t < PIZZA[0]: pie.transform = Transform3D(Basis(Vector3.UP, t * 5.0), hands)
	elif t < PIZZA[1]:
		var k := (t - PIZZA[0]) / (PIZZA[1] - PIZZA[0])
		var up := from.transform * Vector3(0, 1.95, -0.28)
		pie.position = up.lerp(head * Vector3(0, 0.27, 0), k) + Vector3(0, 1.9 * k * (1.0 - k), 0)
		pie.basis = Basis(Vector3.RIGHT, 0.25 * sin(t * 9.0)) * Basis(Vector3.UP, t * 14.0)
	else:
		var flop := exp(-(t - PIZZA[1]) * 6.0) * sin((t - PIZZA[1]) * 30.0)
		pie.transform = Transform3D(head.basis.orthonormalized() * Basis(Vector3.BACK, 0.12 + 0.25 * flop) * Basis(Vector3.RIGHT, 0.10), head * Vector3(0, 0.245, 0.0))
