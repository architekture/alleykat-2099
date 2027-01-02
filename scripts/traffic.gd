class_name Traffic extends Node3D
## Cars and buses on a two-lane-each-way grid with signals. Spawns in a ring around the player.
## Everything cruises faster than a rider can pedal: drivers overtake, honk, and the rude ones do not lift.

const KINDS := {"Sedan": [0.95, 2.25, 19.5], "Pickup": [1.02, 2.75, 19.5], "Robotaxi": [0.92, 1.95, 18.5], "Van": [1.08, 2.8, 18.5], "Bus": [1.30, 5.85, 17.5]}      # half width, half length, cruise m/s
const MIX := ["Sedan", "Sedan", "Sedan", "Pickup", "Pickup", "Robotaxi", "Robotaxi", "Van", "Bus", "Bus"]
## The states a car can be in: just washed, a normal week (two of them), a normal decade (two): endings of its paint, and of its wheels and glass.
const STATE := [["_new", "_new"], ["", ""], ["_b", ""], ["_old", "_old"], ["_old_b", "_old"]]
const BUSES := [Color(1.1, 1.1, 1.1), Color.WHITE, Color.WHITE, Color(0.86, 0.79, 0.7), Color(0.86, 0.79, 0.7)]      # the same for a bus, which has one coat of paint
const LOADS := {"Sedan": [Vector3(0, 1.42, 0.35), "LoadBags", "LoadSofa", "LoadLadder"], "Van": [Vector3(0, 2.5, 0.55), "LoadLadder", "LoadBags"]}      # where its roof is, and what may be tied to it
const ELECTRIC := ["Robotaxi", "Wedge"]
const PAINT := ["d84a3a", "3a6ad8", "e8e4dc", "4a4a54", "7a9a5a", "c8a03a", "8a4a9a", "5ab0b8"]
const GREEN := 15.0         # for the axis the player is riding; the cross street gets GREEN_CROSS
const GREEN_CROSS := 5.0
const CLEAR := 1.8
const OUT := 160.0          # metres: cars going away further off than this make room for new ones
const POP := 225.0          # metres from the camera at which a car is too small for anyone to see it come or go
const LOOP := 9.0           # metres before the end of the mountain road where a car swings round to go back down
const WARNING := 1.2        # seconds of horn before a rude driver will hit you

class Car extends Node3D:
	var kind: String
	var steel := false         # the steel truck: its driver has lines of their own
	var hw: float
	var hl: float
	var cruise: float
	var pos: Vector2
	var facing: Vector2
	var velocity := Vector2.ZERO
	var spd := 0.0
	var ns := true
	var street := 0
	var dir := 1.0
	var lane := 0
	var stunned := 0.0
	var honk := 0.0
	var curve := []            # bezier while turning
	var curve_t := 0.0
	var curve_len := 1.0
	var next := {}
	var rail := false          # on the off-grid mountain road, s metres along the racing line
	var s := 0.0
	var swing := -1.0          # metres into turning round at the end of that road, or -1
	var swing_from := 0.0      # how far to the right of the middle it started
	var gone := false
	var gap := INF
	var waiting := 0.0         # seconds stopped for something other than a red light
	var barge := 0.0           # while > 0, push into a blocked junction or past a rider in the way
	var rude := false
	var lane_f := 0.0          # where it really is between lanes during a lane change
	var change_cd := 0.0
	var warned := 0.0          # seconds the player has been hearing this horn
	var from := -1             # for the replay: its first frame, and where it was from then on: [place, turn] over and over
	var went := PackedVector3Array()
	var beside := 0.0          # race.gd: which side of the player's front wheel it was on last tick

	func to_local2(p: Vector2) -> Vector2:
		var d := p - pos
		return Vector2(d.dot(Vector2(-facing.y, facing.x)), -d.dot(facing))

	func dir_to_world(l: Vector2) -> Vector2:
		return Vector2(-facing.y, facing.x) * l.x - facing * l.y

var cars: Array[Car] = []
var _swinging: Car = null    # whose turn it is at the end of the mountain road
var target := 40
var city: City
var focus := Vector2.ZERO
var view_dir := Vector2.UP
var _phase_ns := true
var _phase_left := 8.0
var muted := false
var _cells := {}           # 40 m buckets, rebuilt every tick
var _tick := 0


func setup(p_city: City, p_focus: Vector2) -> void:
	city = p_city
	focus = p_focus
	stock()
	for i in target * 14:
		if cars.size() < target: _spawn(25.0, 240.0)
	_rebucket()


func near(p: Vector2, r: float) -> Array:
	var out := []
	var reach := r + 6.0
	for x in range(floori((p.x - reach) / 40.0), floori((p.x + reach) / 40.0) + 1):
		for y in range(floori((p.y - reach) / 40.0), floori((p.y + reach) / 40.0) + 1):
			for c in _cells.get(Vector2i(x, y), []):
				if is_instance_valid(c) and c.pos.distance_squared_to(p) < (r + c.hl) * (r + c.hl): out.append(c)
	return out


func _rebucket() -> void:
	_cells.clear()
	for c in cars:
		var k := Vector2i(floori(c.pos.x / 40.0), floori(c.pos.y / 40.0))
		if not _cells.has(k): _cells[k] = []
		_cells[k].append(c)


static func _list(ns: bool) -> Array:
	return CityMap.NS if ns else CityMap.EW


static func _end(s: Array) -> float:
	return s[5] if s.size() > 5 else s[3]


func _green(ns: bool) -> bool:
	return _phase_ns == ns and _phase_left > 0.0


func _signals(dt: float) -> void:
	_phase_left -= dt
	if _phase_left < -CLEAR:
		_phase_ns = not _phase_ns
		_phase_left = GREEN if _phase_ns == (absf(CityMap.leg_dir(get_parent().player.gate).y) > 0.5) else GREEN_CROSS


static func _lane_x(s: Array, dir: float, lane: int, ns: bool) -> float:
	var o: float = s[4] * (0.25 + 0.48 * lane)
	return s[1] + o * (-dir if ns else dir) * CityMap.side      # drive on the right: southbound (+z) keeps west, eastbound (+x) keeps south


func _spawn(rmin: float, rmax: float) -> void:
	if CityMap.rail_i >= 0 and _spawn_rail(rmin, rmax): return
	var ns := randf() < 0.5
	var list := _list(ns)
	var i := randi() % list.size()
	var mine := false
	if randf() < 0.8:                                 # favour the street the player is actually on
		for k in list.size():
			var on := focus.y if ns else focus.x             # two streets can share a line, one after the other
			if absf((focus.x if ns else focus.y) - list[k][1]) < list[k][4] + 5.0 and on > list[k][2] - 30.0 and on < _end(list[k]) + 30.0:
				i = k
				mine = true
	var s: Array = list[i]
	if s[0] == "MALL":
		return
	var t := (focus.y if ns else focus.x) + randf_range(-rmax, rmax)
	if t < s[2] + 12.0 or t > _end(s) - 12.0:
		return
	var dir := 1.0 if randf() < 0.5 else -1.0
	if mine and randf() < 0.85: dir = -signf(t - (focus.y if ns else focus.x))     # heading for the player: overtaking from behind, oncoming from ahead
	var kind: String = MIX[randi() % MIX.size()]
	var lane := 1 if kind == "Bus" else randi() % 2
	var x := _lane_x(s, dir, lane, ns)
	var p := Vector2(x, t) if ns else Vector2(t, x)
	var d := p.distance_to(focus)
	var behind := mine and dir * (t - (focus.y if ns else focus.x)) < 0.0 and not CityMap.on_rail(p) and _ahead(p) < 0.0
	if d < (minf(rmin, 80.0) if behind and not Input.is_action_pressed("look_back") else rmin) or d > rmax:
		return
	for o in _list(not ns):
		if absf(o[1] - t) < o[4] + 9.0: return
	for c in cars:
		if c.pos.distance_to(p) < 16.0: return
	if _in_sight(p, (Vector2(0, dir) if ns else Vector2(dir, 0)) * KINDS[kind][1]): return
	var c := _make(kind)
	c.ns = ns
	c.street = i
	c.dir = dir
	c.lane = lane
	c.lane_f = lane
	c.pos = p
	c.facing = Vector2(0, dir) if ns else Vector2(dir, 0)
	_plan(c)
	_show(c)
	c.reset_physics_interpolation()


## Which side of the player a point is on: positive ahead, negative behind.
func _ahead(p: Vector2) -> float:
	return (p - focus).dot(CityMap.leg_dir(get_parent().player.gate))


## Would somebody see a car appear or vanish here? Not behind the camera, behind a building or far down the road.
## nose: from its middle to its front bumper.
func _in_sight(p: Vector2, nose: Vector2) -> bool:
	return [p, p + nose, p - nose].any(_seen)


func _seen(p: Vector2) -> bool:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return false
	var eye := Vector2(cam.global_position.x, cam.global_position.z)
	var d := eye.distance_to(p)
	if d > POP or not cam.is_position_in_frustum(Vector3(p.x, CityMap.height(p) + 1.0, p.y)): return false
	for k in range(1, int(d / 3.0)):
		if city.map.blocked(eye.move_toward(p, k * 3.0)): return false
	return true


## A car in the city's own version, about the same size, in any colour and state. how: which entry of STATE, or any. whole: in one piece, see Weld.
static func dressed(kind: String, how := -1, whole := false) -> MeshInstance3D:
	var local: Dictionary = CityMap.opt("CARS", {})
	var object: String = local.get(kind, kind)
	if kind == "Pickup" and CityMap.opt("WEDGE", false) and randf() < 0.35: object = "Wedge"
	if how < 0: how = 0 if randf() < 0.2 else (3 + randi() % 2 if randf() < 0.25 else 1 + randi() % 2)
	var state: Array = STATE[how]
	var model := CityMap.city if local.has(kind) else "vehicles"
	var swap := _worn(model, object, state)
	if randf() < 0.7: swap["ad_0"] = "vansign_%d%s" % [randi() % 6, "_t" if how > 2 or randf() < 0.3 else ""]
	var paint := randi() % PAINT.size()
	var mi := Psx.neon(Psx.part(model, object, swap, _colors(paint, how)))
	if object == "Wedge": mi.set_meta("steel", true)
	if LOADS.has(object) and randf() < 0.25:
		var load_: Array = LOADS[object]
		var tied := Psx.part("vehicles", load_[randi() % (load_.size() - 1) + 1])
		tied.position = load_[0]
		mi.add_child(tied)
	if kind != "Bus" and not object in ELECTRIC and (how > 2 or how > 0 and randf() < 0.35): mi.add_child(_exhaust(mi.mesh.get_aabb().end.z, how > 2))      # some buses are trams
	if whole: Weld.car(mi, "%s %d" % [object, how], Color(PAINT[paint]), swap.get("ad_0", "ad_0"))
	return mi


## Its textures in one of STATE.
static func _worn(model: String, object: String, state: Array) -> Dictionary:
	var swap: Dictionary = CityMap.level.BUS.duplicate()
	var mesh := Psx.mesh(model, object)
	for i in mesh.get_surface_count():
		var id: String = mesh.surface_get_material(i).resource_name
		var bare := id.get_slice("#", 0)
		if bare in ["carpaint", "carwheel", "steel"]: swap[id] = id.replace(bare, bare + state[0 if bare == "carpaint" else 1])
	swap["carglass"] = "carglass" + ("_cab" if object == "Robotaxi" else state[1])
	return swap


static func _colors(paint: int, how: int) -> Dictionary:
	return {"carpaint": Color(PAINT[paint]), "bus_side": BUSES[how], "bus_front": BUSES[how]}


## Every picture any car of this city can wear, fetched before the race: during it, each would cost a hitch.
static func stock() -> void:
	var local: Dictionary = CityMap.opt("CARS", {})
	for kind: String in KINDS:
		var model := CityMap.city if local.has(kind) else "vehicles"
		for object: String in [local.get(kind, kind)] + (["Wedge"] if kind == "Pickup" and CityMap.opt("WEDGE", false) else []):
			for how in STATE.size():
				var swap := _worn(model, object, STATE[how])
				for paint in PAINT.size(): Psx.neon(Psx.part(model, object, swap, _colors(paint, how))).free()
				for advert: String in ["vansign_0", swap.get("ad_0", "ad_0")]:
					var mi := Psx.neon(Psx.part(model, object, swap.merged({"ad_0": advert}, true), _colors(0, how)))
					Weld.car(mi, "%s %d" % [object, how], Color.WHITE, advert)
					mi.free()
	for k in 6: for old in ["", "_t"]:
		Psx.mat("vansign_%d%s" % [k, old])
		Weld.layer(load("res://assets/textures/vansign_%d%s.png" % [k, old]))
	for on: Array in LOADS.values(): for id: String in on.slice(1): Psx.part("vehicles", id).free()
	for sooty in [true, false]: _exhaust(0.0, sooty).free()


## Puffs from the tailpipe, much fainter than a skid. sooty: a clunker's.
static func _exhaust(tail: float, sooty: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 14 if sooty else 9
	p.lifetime = 0.9 if sooty else 0.6
	p.randomness = 0.6
	p.local_coords = false
	p.position = Vector3(0.42, 0.32, tail)
	p.direction = Vector3(0, 0.25, 1)
	p.spread = 18.0
	p.initial_velocity_min = 0.5
	p.initial_velocity_max = 1.3
	p.gravity = Vector3(0, 0.7, 0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.2
	var swell := Curve.new()
	for at: Vector2 in [Vector2(0, 0.35), Vector2(0.6, 1.0), Vector2(1, 0.0)]: swell.add_point(at)
	p.scale_amount_curve = swell
	p.mesh = Psx.puff(0.65, Color(0.56, 0.52, 0.55, 0.46)) if sooty else Psx.puff(0.45, Color(0.72, 0.7, 0.76, 0.22))
	p.visibility_range_end = 70.0
	return p


func _make(kind: String) -> Car:
	var c := Car.new()
	var k: Array = KINDS[kind]
	c.kind = kind
	c.hw = k[0]
	c.hl = k[1]
	c.cruise = k[2] * randf_range(0.93, 1.12)
	c.rude = randf() < get_parent().rules.rude
	c.spd = c.cruise
	var body := dressed(kind, -1, true)
	c.steel = body.has_meta("steel")
	c.add_child(body)
	c.add_child(Psx.blob(Vector2(c.hw * 2.6, c.hl * 2.4)))
	c.physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	add_child(c)
	cars.append(c)
	return c


# ---------------------------------------------------------------- mountain road
## Returns true when this spawn attempt belonged to the mountain road (whether or not it found room).
func _spawn_rail(rmin: float, rmax: float) -> bool:
	var start: float = CityMap.line_s[CityMap.rail_i]
	var here := CityMap.rail_at(focus).x if CityMap.on_rail(focus) else start - focus.distance_to(CityMap.line[CityMap.rail_i])
	if here < start - rmax or randf() < 0.25:
		return false
	var up_there := 0
	for c in cars: up_there += int(c.rail)
	if up_there > target * 0.45:                          # one road, not a whole grid: keep it passable
		return CityMap.on_rail(focus)
	var s := here + randf_range(-rmax, rmax)
	if s < start + 4.0 or s > CityMap.line_s[-1] - 6.0 or absf(s - here) < rmin:
		return true
	var kind: String = MIX[randi() % (MIX.size() - 1)]
	var dir := -signf(s - here) if randf() < 0.85 else signf(s - here)
	var lane := 1 if kind == "Bus" else randi() % 2
	var p := _rail_pos(s, dir, lane)
	for c in cars:
		if c.pos.distance_to(p) < 14.0: return true
	if _in_sight(p, CityMap.line_point(s)[1] * KINDS[kind][1]): return true
	var c := _make(kind)
	c.rail = true
	c.s = s
	c.dir = dir
	c.lane = lane
	c.lane_f = lane
	c.pos = p
	c.facing = CityMap.line_point(s)[1] * dir
	_show(c)
	c.reset_physics_interpolation()
	return true


static func _rail_pos(s: float, dir: float, lane: float) -> Vector2:
	var at := CityMap.line_point(s)
	var t: Vector2 = at[1]
	return at[0] + Vector2(-t.y, t.x) * dir * _rail_lane(lane)


## How far to the right of the middle a lane up there is.
static func _rail_lane(lane: float) -> float:
	return 8.0 * (0.25 + 0.48 * lane) * CityMap.side


## Fastest we may go with the end of the road coming up: one at a time swings round, the rest stop short of it until it is their turn.
func _dead_end(c: Car) -> float:
	var left: float = CityMap.line_s[-1] - LOOP - c.s
	var stop := maxf(0.0, left - c.hl - 3.0)
	if stop < 5.0 and _swinging == null: _swinging = c
	return 6.0 + maxf(0.0, left) * 0.4 if _swinging == c else sqrt(stop * 10.0)


## Half a circle from our lane to the outside one on the other side.
func _swing_round(c: Car, dt: float) -> void:
	var to := -_rail_lane(1.0)
	var r := absf(c.swing_from - to) / 2.0
	c.swing += c.spd * dt
	var u := minf(c.swing / (PI * r), 1.0) * PI
	var at := CityMap.line_point(CityMap.line_s[-1] - LOOP)
	var ahead: Vector2 = at[1]
	var right := Vector2(-ahead.y, ahead.x)
	var out := signf(c.swing_from)
	c.s = CityMap.line_s[-1] - LOOP + r * sin(u)
	c.pos = at[0] + ahead * r * sin(u) + right * ((c.swing_from + to) / 2.0 + out * r * cos(u))
	c.facing = ahead * cos(u) - right * out * sin(u)
	if u < PI: return
	_swinging = null
	c.swing = -1.0
	c.dir = -1.0
	c.lane = 1
	c.lane_f = 1.0


func _drive_rail(c: Car, dt: float) -> void:
	if c.swing >= 0.0:
		_swing_round(c, dt)
		return
	c.s += c.dir * c.spd * dt
	if c.dir > 0.0 and c.s > CityMap.line_s[-1] - LOOP:
		if not _in_sight(c.pos, c.facing * c.hl): c.gone = true
		else:
			c.swing = 0.0
			c.swing_from = _rail_lane(c.lane_f)
			c.change_cd = 9.0
		return
	c.pos = _rail_pos(c.s, c.dir, c.lane_f)
	c.facing = CityMap.line_point(c.s)[1] * c.dir
	if c.dir < 0.0 and c.s <= CityMap.line_s[CityMap.rail_i]:      # back into town
		c.rail = false
		c.lane_f = c.lane
		c.ns = false
		c.street = CityMap.level.RAIL_STREET
		c.dir = 1.0
		c.pos = Vector2(CityMap.level.RAIL_X + 0.1, _lane_x(CityMap.EW[c.street], 1.0, c.lane, false))
		c.facing = Vector2.RIGHT
		_plan(c)


## Pick the next intersection and what to do there.
func _plan(c: Car) -> void:
	var t := c.pos.y if c.ns else c.pos.x
	var s: Array = _list(c.ns)[c.street]
	var best := INF
	c.next = {}
	var others := _list(not c.ns)
	for i in others.size():
		var o: Array = others[i]
		if o[0] == "MALL" or s[1] < o[2] - 1.0 or s[1] > _end(o) + 1.0 or o[1] < s[2] - 1.0 or o[1] > s[3] + 1.0:
			continue
		var d: float = (o[1] - t) * c.dir
		if d > o[4] and d < best:
			best = d
			c.next = {"i": i, "at": o[1], "half": o[4]}
	if c.next.is_empty():
		if CityMap.rail_i >= 0 and not c.ns and c.street == CityMap.level.RAIL_STREET and c.dir < 0:
			c.next = {"out": true, "at": CityMap.level.RAIL_X, "half": 0.0, "turn": 0.0}
		return
	var o: Array = others[c.next.i]
	var onward: bool = c.next.at < _end(s) - 2.0 if c.dir > 0 else c.next.at > s[2] + 2.0
	var ways := []
	if s[1] < _end(o) - 2.0: ways.append(1.0)
	if s[1] > o[2] + 2.0: ways.append(-1.0)
	var near_side := (-c.dir if c.ns else c.dir) * CityMap.side         # the turn that crosses nobody's path
	if onward: c.next.turn = near_side if c.lane == 1 and c.kind != "Bus" and near_side in ways and randf() < 0.25 else 0.0      # a bus needs both lanes to get round
	elif ways.size() == 2: c.next.turn = near_side if c.lane == 1 else -near_side
	else: c.next.turn = ways[0] if ways else 0.0


func _physics_process(dt: float) -> void:
	_signals(dt)
	_tick += 1
	_rebucket()
	if city:
		for g in [[city.lamp_ns, _green(true)], [city.lamp_ew, _green(false)]]:
			_lamp(g[0], g[1])
	var about := 0                                             # not counting those on their way out, still in sight
	for i in range(cars.size() - 1, -1, -1):
		var c := cars[i]
		var away := c.pos - focus
		var leaving := away.length() > OUT and away.dot(c.velocity) > 0.0
		if away.length() > 270.0 or (leaving and not _in_sight(c.pos, c.facing * c.hl)) or c.gone or (c.next.is_empty() and c.curve.is_empty() and not c.rail):
			cars.remove_at(i)
			if c == _swinging: _swinging = null
			if get_parent().tape: get_parent().tape.keep(c)
			else: c.queue_free()
			continue
		if not leaving: about += 1
		_drive(c, dt)
	for i in 6:
		if about < target:
			var had := cars.size()
			_spawn(130.0, 250.0)
			about += cars.size() - had


static func _lamp(which: ShaderMaterial, go: bool) -> void:
	which.set_shader_parameter("tint", Color("30ff70") if go else Color("ff3020"))


func _drive(c: Car, dt: float) -> void:
	c.stunned = maxf(0.0, c.stunned - dt)
	c.honk = maxf(0.0, c.honk - dt)
	var want := c.cruise
	var before := c.pos
	var red := false
	c.barge = maxf(0.0, c.barge - dt)
	c.change_cd = maxf(0.0, c.change_cd - dt)
	if c.swing >= 0.0: want = 6.0
	elif c.rail and c.dir > 0.0: want = minf(want, _dead_end(c))
	elif c.rail or c.next.has("out"): pass
	elif c.curve.is_empty():
		var t := c.pos.y if c.ns else c.pos.x
		var stop: float = c.next.half + 4.6 + c.hl
		var d: float = (c.next.at - t) * c.dir - stop
		if d > -1.0 and (not _green(c.ns) or (c.barge <= 0.0 and (_box_taken(c) or _exit_full(c)))):
			want = minf(want, sqrt(maxf(0.0, d) * 2.0 * 5.0))
			red = not _green(c.ns)
		elif c.next.turn != 0.0:
			want = minf(want, 6.0 + maxf(0.0, d) * 0.4)
	else:
		want = 7.0
	want = minf(want, _gap(c))
	if c.stunned > 0.0: want = 0.0
	if c.spd >= 0.5: c.waiting = 0.0                           # a red light pauses their patience, it does not restore it
	elif not red and c.stunned <= 0.0: c.waiting += dt
	if c.waiting > 4.0:
		c.waiting = 0.0
		c.barge = 2.5
	c.spd = move_toward(c.spd, want, dt * ((24.0 if c.stunned > 0.0 else 11.0) if want < c.spd else 5.0))
	var drift := 0.0
	if c.curve.is_empty() and c.swing < 0.0 and c.lane_f != c.lane:
		drift = move_toward(c.lane_f, c.lane, dt * minf(0.9, c.spd * 0.1)) - c.lane_f
		c.lane_f += drift
		if not c.rail: c.pos += Vector2(-c.facing.y, c.facing.x) * drift * _list(c.ns)[c.street][4] * 0.48 * CityMap.side
	if c.rail: _drive_rail(c, dt)
	elif c.curve.is_empty():
		c.pos += c.facing * c.spd * dt
		var t := c.pos.y if c.ns else c.pos.x
		if (t - (c.next.at - c.dir * c.next.half)) * c.dir >= 0.0:
			if c.next.has("out"):
				c.rail = true
				c.dir = 1.0
				c.s = CityMap.line_s[CityMap.rail_i] + 0.1
			elif c.next.turn == 0.0: _plan(c)
			else: _turn(c)
	else:
		c.curve_t += c.spd * dt / c.curve_len
		var u := minf(c.curve_t, 1.0)
		var a: Vector2 = c.curve[0].lerp(c.curve[1], u)
		var b: Vector2 = c.curve[1].lerp(c.curve[2], u)
		c.pos = a.lerp(b, u)
		if a.distance_to(b) > 0.01: c.facing = (b - a).normalized()
		if c.curve_t >= 1.0:
			c.curve = []
			c.facing = Vector2(0, c.dir) if c.ns else Vector2(c.dir, 0)
			_plan(c)
	c.velocity = ((c.pos - before) / dt).limit_length(c.spd + 3.0)      # joining the mountain road can shift a car sideways in one step
	_show(c, drift)


## Put the model where the car is.
func _show(c: Car, drift := 0.0) -> void:
	c.position = Vector3(c.pos.x, CityMap.rail_height(c.s) if c.rail else CityMap.hill(c.pos), c.pos.y)
	c.rotation = Vector3(atan(CityMap.rail_grade(c.s) * c.facing.dot(CityMap.line_point(c.s)[1]) if c.rail else CityMap.slope(c.pos, c.facing)), atan2(-c.facing.x, -c.facing.y) - drift * 7.0 * CityMap.side, 0)


## Don't block the box: wait at the line while crossing or turning traffic is still inside.
func _box_taken(c: Car) -> bool:
	var s: Array = _list(c.ns)[c.street]
	var mid := Vector2(s[1], c.next.at) if c.ns else Vector2(c.next.at, s[1])
	var half := Vector2(s[4], c.next.half) if c.ns else Vector2(c.next.half, s[4])
	for o in near(mid, 18.0):
		if o == c or (o.ns == c.ns and o.curve.is_empty()): continue
		var reach: Vector2 = half + (o.facing * o.hl).abs() + (o.facing.orthogonal() * o.hw).abs()      # nose to tail: a bus is in the way until its rear bumper has left
		if absf(o.pos.x - mid.x) < reach.x and absf(o.pos.y - mid.y) < reach.y: return true
	return false


## Nor stop in it: wait at the line until there is room for all of us on the far side.
func _exit_full(c: Car) -> bool:
	var ahead := Vector2(0, c.dir) if c.ns else Vector2(c.dir, 0)
	var out := Vector2(c.pos.x, c.next.at + c.dir * c.next.half) if c.ns else Vector2(c.next.at + c.dir * c.next.half, c.pos.y)
	if c.next.turn != 0.0:
		out = _turn_end(c)
		ahead = Vector2(c.next.turn, 0) if c.ns else Vector2(0, c.next.turn)
	for o in near(out, c.hl * 2.0 + 8.0):
		var d: Vector2 = o.pos - out
		if o != c and o.spd < 3.0 and o.facing.dot(ahead) > 0.7 and absf(d.cross(ahead)) < c.hw + o.hw:
			var f := d.dot(ahead)
			if f > -o.hl and f - o.hl < c.hl * 2.0 + 1.0: return true
	return false


## Where the turn planned at the next intersection lets go of the car.
func _turn_end(c: Car) -> Vector2:
	var s: Array = _list(c.ns)[c.street]
	var x := _lane_x(_list(not c.ns)[c.next.i], c.next.turn, c.lane, not c.ns)
	var out: float = s[1] + c.next.turn * s[4]
	return Vector2(out, x) if c.ns else Vector2(x, out)


func _turn(c: Car) -> void:
	var nd: float = c.next.turn
	var end := _turn_end(c)
	var mid := Vector2(c.pos.x, end.y) if c.ns else Vector2(end.x, c.pos.y)
	c.curve = [c.pos, mid, end]
	c.lane_f = c.lane
	c.curve_t = 0.0
	c.curve_len = maxf(1.0, (c.pos.distance_to(mid) + mid.distance_to(end)) * 0.85)
	c.ns = not c.ns
	c.street = c.next.i
	c.dir = nd


## Speed that keeps us off the bumper (or rear wheel) in front.
func _gap(c: Car) -> float:
	if (_tick + c.get_instance_id()) % 3 != 0: return c.gap      # looking ahead at 20 Hz is plenty
	c.gap = _look_ahead(c)
	return c.gap


## Fastest we may go and still settle in behind something moving at v, `gap` metres ahead.
static func _follow(v: float, gap: float) -> float:
	return sqrt(maxf(0.0, v * v + 12.0 * gap))


func _look_ahead(c: Car) -> float:
	var r := Vector2(-c.facing.y, c.facing.x)
	var reach := 14.0 + c.spd * 1.8
	var best := INF
	var warning := false
	var slow := false                                          # something in our lane is holding us up
	var left := c.curve_len * (1.0 - c.curve_t)
	var onto := Vector2(0, c.dir) if c.ns else Vector2(c.dir, 0)
	for o in near(c.pos, reach):
		if o == c: continue
		if c.curve:                                            # the street we are turning into
			var e: Vector2 = o.pos - c.curve[2]
			if o.facing.dot(onto) > 0.4 and e.dot(onto) > 0.0 and absf(e.cross(onto)) < c.hw + o.hw + 0.2:
				best = minf(best, _follow(maxf(0.0, o.velocity.dot(onto)), left + e.dot(onto) - c.hl - o.hl - 2.5))
		var d: Vector2 = o.pos - c.pos
		var f := d.dot(c.facing)
		if f > 0.0 and o.facing.dot(c.facing) > 0.4 and absf(d.dot(r)) < c.hw + o.hw + 0.2:
			var v := maxf(0.0, o.velocity.dot(c.facing))
			best = minf(best, _follow(v, f - c.hl - o.hl - 2.5))
			slow = slow or v < c.cruise - 3.0
	for b in (get_parent().bikes if c.barge <= 0.0 else []):
		var d: Vector2 = b.pos - c.pos
		var f := d.dot(c.facing)
		if f <= 0.0 or f > reach or absf(d.dot(r)) > c.hw + 0.7: continue
		var v: float = b.vel.dot(c.facing)
		var gap := f - c.hl - 1.0
		if b.is_player and b.state != Bike.S.DONE and c.spd > 4.0 and gap < maxf(4.0, (c.spd - v) * 2.8): warning = true
		if warning and c.honk <= 0.0 and not muted:
			c.honk = 1.4 if c.rude else 4.0                    # leaning on it means "I am not stopping"
			if randf() < 0.35: get_parent().voices.later(0.45, get_parent().voices.driver.bind(c))
			Game.sfx("horn", -8.0 if c.rude else -14.0, randf_range(0.8, 1.15) * (0.7 if c.kind == "Bus" else 1.0))
		if c.rude and b.is_player and b.state == Bike.S.RIDE and b.invuln <= 0.0 and b.speed() > 7.0:
			if c.warned > WARNING or gap > (c.spd - v) * WARNING: continue      # nobody hits you without fair warning
		var w := _follow(maxf(0.0, v), gap - 1.2)
		if v < -3.0 and b.state == Bike.S.RIDE: w = maxf(w, c.cruise * 0.55)      # salmoning riders get a slower car, not a stopped one
		best = minf(best, w)
		slow = true
	c.warned = c.warned + 0.05 if warning else 0.0             # we are called at 20 Hz
	if slow and c.change_cd <= 0.0 and c.lane_f == c.lane and c.spd > 3.0 and c.curve.is_empty() and best < c.cruise and _lane_free(c, 1 - c.lane):
		c.lane = 1 - c.lane
		c.change_cd = 3.0
		if not c.rail: _plan(c)                                # which way we may turn depends on the lane
	return best


func _lane_free(c: Car, lane: int) -> bool:
	var half := 8.0
	if not c.rail:
		half = _list(c.ns)[c.street][4]
		if c.next.is_empty() or c.next.has("out"): return false
		var to_line: float = (c.next.at - (c.pos.y if c.ns else c.pos.x)) * c.dir - c.next.half
		if to_line < (40.0 if c.next.turn != 0.0 else 12.0): return false
	var r := Vector2(-c.facing.y, c.facing.x)
	var at := c.pos + r * (lane - c.lane) * half * 0.48 * CityMap.side
	for o in near(at, 32.0):
		var d: Vector2 = o.pos - at
		if o == c or absf(d.dot(r)) > c.hw + o.hw + 0.4: continue
		var f := d.dot(c.facing)
		var room: float = c.hl + o.hl
		if f > -room - 4.0 - maxf(0.0, o.spd - c.spd) * 2.0 and f < room + 8.0 + pow(maxf(0.0, c.spd - o.spd), 2.0) / 12.0: return false
	for b in get_parent().bikes:
		var d: Vector2 = b.pos - at
		var f := d.dot(c.facing)
		if absf(d.dot(r)) < c.hw + 0.9 and f > -c.hl - 5.0 and f < c.hl + 14.0: return false
	return true
