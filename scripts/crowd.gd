class_name Crowd extends Node3D
## People on the sidewalks: eighteen different adults, all in the way. They walk round their block (never into the road), stop for a
## chat or at the curb, and sometimes jump clear of a bike. Ride into one and you both go down; clip one and it costs you speed.
## Each kind is one MultiMesh and shaders/crowd.gdshader does the walking, so a hundred of them cost about as much as ten.

# what the captions call them, voice (assets/voice/lines.json), walking speed, how likely they are to jump clear, arm held up?
const KINDS := [["OFFICE GUY", "b", 1.6, 0.45, 0], ["EXECUTIVE", "c", 1.5, 0.20, 1], ["TACO DAD", "b", 1.1, 0.30, 0], ["NANA", "a", 0.6, 0.10, 0], ["POPS", "d", 0.7, 0.12, 0], ["JOGGER", "c", 3.0, 0.65, 0],
	["FOREMAN", "b", 1.3, 0.40, 0], ["PUNK", "b", 1.4, 0.55, 0], ["LINE COOK", "b", 1.2, 0.40, 0], ["NURSE", "c", 1.5, 0.50, 0], ["GOTH", "c", 1.1, 0.30, 0], ["COWBOY", "d", 1.1, 0.35, 0],
	["SHOPPER", "a", 1.1, 0.35, 0], ["COMMUTER", "d", 1.4, 0.20, 1], ["TEACHER", "c", 1.3, 0.45, 0], ["STARTUP GUY", "b", 1.5, 0.15, 0], ["TOURIST", "a", 0.9, 0.25, 0], ["DJ", "b", 1.3, 0.35, 0]]
const BONES := {"Body": 0, "ThighL": 1, "ThighR": 2, "ShinL": 3, "ShinR": 4, "ArmL": 5, "ArmR": 6, "ForeL": 7, "ForeR": 8, "Skirt": 9}
const CLOTH := ["f0ece0", "2e3440", "b8443a", "3a62a8", "e0b040", "4a7a52", "8a4a86", "d87a9a", "6a6e78", "c86a34", "5ab0b0", "7a5238", "a8b86a", "1e1e26", "c8b898", "5a3a5e"]
const FAR := 125.0           # nobody further out than this
const FRESH := 85.0          # new people turn up at least this far ahead, where they are three pixels tall
const REACH := 0.58          # sideways distance at which a bike touches somebody
const SQUARE := 0.36         # and at which it is a direct hit
const CELL := 16.0

enum P { WALK, STAND, HOP, DOWN, RISE, RANT }

class Ped extends RefCounted:
	var kind := 0
	var pos := Vector2.ZERO
	var facing := Vector2.UP
	var block := 0
	var side := 0            # 0 north, 1 east, 2 south, 3 west: clockwise round the block
	var t := 0.0             # metres along that side
	var way := 1
	var off := 2.0           # metres in from the curb, and where they would like to be
	var want := 2.0
	var pace := 1.3
	var phase := 0.0
	var wear := 0.0
	var state := P.WALK
	var clock := 0.0         # seconds in this state
	var stay := 0.0          # and how long it lasts
	var hop := 0.0
	var fly := Vector3.ZERO
	var up := 0.0            # height off the ground
	var spin := 0.0
	var tip := 0.0           # 0 standing, 1 flat out
	var wary := 0.0          # seconds until they look out for bikes again
	var size := 1.0
	var tall := 1.75

static var _meshes: Array = []       # [mesh, height] for each kind
static var _look: ShaderMaterial
var peds: Array[Ped] = []
var target := 0
var focus := Vector2.ZERO
var race: Race
var hits := 0                # people the player has ridden into
var _blocks: Array[Rect2] = []
var _spots := {}             # 40 m cells of [block, side, t, on the race route?]
var _cells := {}
var _draw: Array[MultiMesh] = []
var _shade := MultiMesh.new()
var _tick := 0


# ---------------------------------------------------------------- set-up
func setup(p_race: Race, count: int) -> void:
	race = p_race
	focus = race.player.pos
	_build_meshes()
	for k in KINDS.size(): _draw.append(_layer(_meshes[k][0], _look, true))
	var q := PlaneMesh.new()
	q.size = Vector2(0.95, 0.95)
	_shade = _layer(q, Psx.soft("blob", Color(0, 0, 0.02, 0.6)), false)
	for b in CityMap.level.BLOCKS: _blocks.append(Rect2(b[0], b[2], b[1] - b[0], b[3] - b[2]))
	for b in _blocks.size():
		for s in 4:
			var t := 5.0
			while t < _length(b, s) - 5.0:
				if _street(b, s, t):
					var p := _at(b, s, t, 2.0)
					var c := Vector2i((p / 40.0).floor())
					if not _spots.has(c): _spots[c] = []
					_spots[c].append([b, s, t, _on_route(p)])
				t += 4.0
	resize(count)


func resize(count: int) -> void:
	target = count
	focus = race.player.pos
	peds.clear()
	for m in _draw: m.instance_count = target
	_shade.instance_count = target
	_populate(8.0, target)
	_bucket()
	_show()


func _layer(mesh: Mesh, material: Material, custom: bool) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = custom
	m.use_colors = custom                             # left out, the vertex colours come out black
	m.mesh = mesh
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.material_override = material
	node.custom_aabb = AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return m


## Everybody's body parts, welded into one mesh each, with the bone and the colour written on every vertex.
static func _build_meshes() -> void:
	if not _meshes.is_empty(): return
	_look = ShaderMaterial.new()
	_look.shader = load("res://shaders/crowd.gdshader")
	var tex: Texture2D = load("res://assets/textures/peds.png")
	_look.set_shader_parameter("tex", tex)
	_look.set_shader_parameter("tex_far", tex)
	var cloth := PackedVector3Array()
	for c in CLOTH: cloth.append(Vector3(Color(c).r, Color(c).g, Color(c).b))
	_look.set_shader_parameter("cloth", cloth)
	Psx._load("peds")
	for k in KINDS.size():
		var out := []
		out.resize(Mesh.ARRAY_MAX)
		var v := PackedVector3Array()
		var n := PackedVector3Array()
		var uv := PackedVector2Array()
		var uv2 := PackedVector2Array()
		var col := PackedColorArray()
		var idx := PackedInt32Array()
		var tall := 1.75
		for id: String in Psx._scenes.peds:
			if not id.begins_with("Ped%02dx" % k): continue
			tall = float(id.get_slice("x", 1).get_slice("_", 0)) / 100.0
			var mesh: Mesh = Psx._scenes.peds[id]
			var bone: int = BONES[id.get_slice("_", 1)]
			if KINDS[k][4] and bone in [6, 8]: bone = 10 if bone == 6 else 11
			for s in mesh.get_surface_count():
				var a := mesh.surface_get_arrays(s)
				var hue: String = mesh.surface_get_material(s).resource_name.get_slice("#", 1)
				var slot := 1 if hue == "fefefe" else (2 if hue == "fdfdfd" else 0)
				var from := v.size()
				v.append_array(a[Mesh.ARRAY_VERTEX])
				n.append_array(a[Mesh.ARRAY_NORMAL])
				uv.append_array(a[Mesh.ARRAY_TEX_UV])
				for i in v.size() - from:
					uv2.append(Vector2(bone + slot * 16, tall))
					col.append(Color(hue))
				for i in a[Mesh.ARRAY_INDEX]: idx.append(from + i)
		out[Mesh.ARRAY_VERTEX] = v
		out[Mesh.ARRAY_NORMAL] = n
		out[Mesh.ARRAY_TEX_UV] = uv
		out[Mesh.ARRAY_TEX_UV2] = uv2
		out[Mesh.ARRAY_COLOR] = col
		out[Mesh.ARRAY_INDEX] = idx
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
		_meshes.append([m, tall])


# ---------------------------------------------------------------- where the sidewalks are
static func _along(side: int) -> Vector2:
	return [Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT, Vector2.UP][side]


func _length(b: int, side: int) -> float:
	return _blocks[b].size.x if side % 2 == 0 else _blocks[b].size.y


## A point on a block's sidewalk: metres along one side (clockwise) and metres in from the curb.
func _at(b: int, side: int, t: float, off: float) -> Vector2:
	var r := _blocks[b]
	var d := _along(side)
	return [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)][side] + d * t + Vector2(-d.y, d.x) * off


## Is there a street on the other side of this curb? If not it is somebody's back wall.
func _street(b: int, side: int, t: float) -> bool:
	var p := _at(b, side, t, -1.5)
	return CityMap.on_road(p) and not CityMap.on_rail(p)


static func _on_route(p: Vector2) -> bool:
	for k in range(1, CityMap.ROUTE.size()):
		if Geometry2D.get_closest_point_to_segment(p, CityMap.ROUTE[k - 1], CityMap.ROUTE[k]).distance_to(p) < CityMap.LEG_HALF[k - 1] + 5.0: return true
	return false


# ---------------------------------------------------------------- coming and going
func _populate(nearest: float, most: int) -> void:
	if peds.size() >= target or _spots.is_empty(): return
	var route := []
	var other := []
	var f := race.player.forward()
	for x in range(floori((focus.x - FAR) / 40.0), floori((focus.x + FAR) / 40.0) + 1):
		for y in range(floori((focus.y - FAR) / 40.0), floori((focus.y + FAR) / 40.0) + 1):
			for s in _spots.get(Vector2i(x, y), []):
				var d := _at(s[0], s[1], s[2], 2.0) - focus
				if d.length() > FAR - 5.0 or d.length() < nearest or d.dot(f) < -20.0: continue
				(route if s[3] else other).append(s)
	for i in most:
		if peds.size() >= target: return
		var from: Array = route if randf() < 0.85 else other
		if from.is_empty(): continue
		var s: Array = from.pick_random()
		_add(s[0], s[1], s[2] + randf_range(-2.0, 2.0))


func _add(b: int, side: int, t: float) -> void:
	var roll := randf()
	var way := 1 if randf() < 0.5 else -1
	var party := 1 if roll > 0.24 else (2 if roll > 0.05 else 3)       # couples and gangs of three walk abreast
	var pace := randf_range(1.0, 1.4)
	var first := randf_range(1.0, 1.4) if party == 3 else randf_range(1.2, 3.9 if party == 1 else 2.8)
	for k in mini(party, target - peds.size()):
		var q := Ped.new()
		q.kind = randi() % KINDS.size()
		q.block = b
		q.side = side
		q.t = t + randf_range(-0.2, 0.2) * k
		q.way = way
		q.off = first + k * 1.15
		q.want = q.off
		q.pace = KINDS[q.kind][2] * randf_range(0.85, 1.2) if party == 1 else pace
		q.phase = randf() * TAU
		q.wear = randi() % 16 * 16 + randi() % 16
		q.size = randf_range(0.96, 1.04)
		q.tall = _meshes[q.kind][1] * q.size
		if party == 1 and roll > 0.72:                       # not everybody is going somewhere
			q.state = P.STAND
			q.stay = randf_range(6.0, 25.0)
			if roll > 0.84: q.off = 0.12                      # toes over the curb, waiting for a ride: the gutter is not free either
			q.want = q.off
		_place(q)
		q.facing = _along(side) * way
		if q.state == P.STAND: q.facing = q.facing.orthogonal() * float(way) if q.off < 0.5 else Vector2.from_angle(randf() * TAU)
		var out := race.city.map.push_out(q.pos, 0.3)
		if out != Vector2.ZERO: continue
		peds.append(q)


func _place(q: Ped) -> void:
	q.pos = _at(q.block, q.side, q.t, q.off)


func near(p: Vector2, r: float) -> Array[Ped]:
	var out: Array[Ped] = []
	for x in range(floori((p.x - r) / CELL), floori((p.x + r) / CELL) + 1):
		for y in range(floori((p.y - r) / CELL), floori((p.y + r) / CELL) + 1):
			for q: Ped in _cells.get(Vector2i(x, y), []):
				if q.pos.distance_squared_to(p) < r * r: out.append(q)
	return out


func _bucket() -> void:
	_cells.clear()
	for q in peds:
		var c := Vector2i((q.pos / CELL).floor())
		if not _cells.has(c): _cells[c] = []
		_cells[c].append(q)


# ---------------------------------------------------------------- a tick
func _physics_process(dt: float) -> void:
	_tick += 1
	if race == null or target == 0 and peds.is_empty(): return
	focus = race.player.pos
	var f := race.player.forward()
	for i in range(peds.size() - 1, -1, -1):
		var q := peds[i]
		var d := q.pos - focus
		if d.length() > FAR or d.dot(f) < -60.0 and not Input.is_action_pressed("look_back"): peds.remove_at(i)
		else: _step(q, dt, (i + _tick) % 6 == 0)
	if _tick % 10 == 0: _populate(FRESH, 6)
	_bucket()
	for b in race.bikes:
		if b.state == Bike.S.RIDE or b.state == Bike.S.DONE: _bike(b)
	_show()


func _step(q: Ped, dt: float, think: bool) -> void:
	q.clock += dt
	q.wary = maxf(0.0, q.wary - dt)
	match q.state:
		P.WALK:
			q.phase = fmod(q.phase + q.pace * dt * 4.4 / q.tall, TAU)
			q.off = move_toward(q.off, q.want, dt * 0.8)
			q.t += q.pace * q.way * dt
			var end := _length(q.block, q.side)
			if q.t > end - q.off if q.way > 0 else q.t < q.off:                      # round the corner, or back if there is no street there
				var next := posmod(q.side + q.way, 4)
				var t := q.off if q.way > 0 else _length(q.block, next) - q.off
				if _street(q.block, next, t + 6.0 * q.way):
					q.side = next
					q.t = t
				else: q.way = -q.way
			elif think:
				if not _street(q.block, q.side, clampf(q.t + 3.0 * q.way, 1.0, end - 1.0)): q.way = -q.way
				var ahead := _at(q.block, q.side, q.t + 1.1 * q.way, q.off)
				if race.city.map.push_out(ahead, 0.32) != Vector2.ZERO:                   # step round lamp posts and trees
					var way_round := false
					for o in [0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.4]:
						if q.off + o > 0.4 and q.off + o < 4.1 and race.city.map.push_out(_at(q.block, q.side, q.t + 1.1 * q.way, q.off + o), 0.32) == Vector2.ZERO:
							q.want = q.off + o
							way_round = true
							break
					if not way_round: q.way = -q.way
			_place(q)
			var d := _along(q.side)
			q.facing = q.facing.slerp(d * q.way, 1.0 - exp(-7.0 * dt)) if q.facing.dot(d * q.way) > -0.95 else q.facing.rotated(dt * 4.0)
		P.STAND:
			if q.clock > q.stay: _go(q)
		P.HOP:
			q.off = lerpf(q.off, q.want, 1.0 - exp(-9.0 * dt))
			q.up = sin(minf(q.clock / 0.4, 1.0) * PI) * 0.28
			q.phase += dt * 14.0
			_place(q)
			if q.clock > 0.55: _rant(q)
		P.DOWN:
			q.fly.y -= 12.0 * dt
			q.up += q.fly.y * dt
			q.tip = minf(1.0, q.tip + dt * 3.2)
			q.phase += dt * 11.0 * maxf(0.0, 1.0 - q.clock)
			if q.up < 0.0:
				q.up = 0.0
				q.fly = Vector3(q.fly.x * 0.55, maxf(0.0, -q.fly.y * 0.3 - 0.4), q.fly.z * 0.55)
			if q.up <= 0.0: q.fly *= exp(-6.0 * dt)
			var r := _blocks[q.block].grow(-0.3)                                    # they land on the sidewalk, not under a bus
			q.pos = (q.pos + Vector2(q.fly.x, q.fly.z) * dt).clamp(r.position, r.end)
			q.pos += race.city.map.push_out(q.pos, 0.3)
			if q.clock > q.stay: _enter(q, P.RISE)
		P.RISE:
			q.tip = 1.0 - smoothstep(0.0, 0.8, q.clock)
			if q.clock > 0.8: _rant(q)
		P.RANT:
			q.phase += dt * 6.0
			if race.player.pos.distance_to(q.pos) < 60.0: q.facing = q.facing.slerp((race.player.pos - q.pos).normalized(), 1.0 - exp(-6.0 * dt)) if q.facing.dot((race.player.pos - q.pos).normalized()) > -0.95 else q.facing.rotated(dt * 5.0)
			if q.clock > 1.8: _go(q)
	if (q.state == P.WALK or q.state == P.HOP) and race.city.map.blocked(q.pos):          # brushed a food truck: slide out toward the curb
		q.off = maxf(0.3, q.off - 3.0 * dt)
		q.want = minf(q.want, q.off)
		_place(q)


func _enter(q: Ped, s: P) -> void:
	q.state = s
	q.clock = 0.0


func _rant(q: Ped) -> void:
	q.up = 0.0
	q.tip = 0.0
	_enter(q, P.RANT)


## Back to walking from wherever they ended up.
func _go(q: Ped) -> void:
	var r := _blocks[q.block]
	var d := _along(q.side)
	var rel := q.pos - _at(q.block, q.side, 0.0, 0.0)
	q.t = clampf(rel.dot(d), 1.0, _length(q.block, q.side) - 1.0)
	q.off = clampf(rel.dot(Vector2(-d.y, d.x)), 0.3, minf(4.2, minf(r.size.x, r.size.y)))
	q.want = clampf(q.off, 1.2, 3.8)
	_enter(q, P.WALK)


# ---------------------------------------------------------------- bikes
func _bike(b: Bike) -> void:
	var v := b.speed()
	if v < 0.5: return
	var f := b.vel / v
	var r := Vector2(-f.y, f.x)
	for q in near(b.pos + f * 6.0, 9.0):
		if q.state == P.DOWN or q.state == P.RISE: continue                         # nobody gets run over twice
		var d := q.pos - b.pos
		var x := d.dot(r)
		var ahead := d.dot(f)
		if absf(x) < REACH and ahead > -0.7 and ahead < 1.05 and q.up < 0.6:
			_touch(b, q, f, r, x, v)
			if b.state != Bike.S.RIDE and b.state != Bike.S.DONE: return
		elif ahead > 1.0 and ahead < v * 0.85 and v > 4.0 and q.wary <= 0.0 and absf(x) < 1.0 and q.state != P.HOP:
			q.wary = 1.6                                                              # one chance to notice this bike
			var sees := q.facing.dot(f) < 0.3                                         # it is harder with your back turned
			if b != race.player or randf() < KINDS[q.kind][3] * (1.25 if sees else 0.7): _hop(q, r * (1.0 if x >= 0.0 else -1.0))
		elif b == race.player and absf(x) < 1.5 and ahead < 0.0 and ahead > -1.0 and v > 6.0 and q.wary < 1.5 and randf() < 0.3:
			q.wary = 2.0
			race.voices.person(q)


func _hop(q: Ped, away: Vector2) -> void:
	var d := _along(q.side)
	var way := signf(away.dot(Vector2(-d.y, d.x)))
	var to := clampf(q.off + (way if way != 0.0 else 1.0) * 1.35, 0.35, 4.0)
	q.want = to if absf(to - q.off) > 0.5 else q.off                              # nowhere to go: they just throw their hands up
	_enter(q, P.HOP)


func _touch(b: Bike, q: Ped, f: Vector2, r: Vector2, x: float, v: float) -> void:
	var flat_out := absf(x) < SQUARE
	var fast := v > b._rule("bump", 4.5)
	var away := r * (1.0 if x >= 0.0 else -1.0)
	if b == race.player and (fast or q.state != P.HOP): hits += 1
	if fast:
		q.fly = Vector3(f.x, 0, f.y) * v * (0.55 if flat_out else 0.25) + Vector3(away.x, 0, away.y) * (0.6 if flat_out else 2.2) + Vector3.UP * (3.0 if flat_out else 2.0)
		q.spin = 1.0 if q.facing.dot(f) < 0.0 else -1.0                             # over backwards if it came from the front
		q.stay = randf_range(2.0, 3.4)
		_enter(q, P.DOWN)
	else: _hop(q, away)
	b.ran_into(q, f, away, v, flat_out and fast)


# ---------------------------------------------------------------- drawing
func _show() -> void:
	var used := PackedInt32Array()
	used.resize(KINDS.size())
	for i in peds.size():
		var q := peds[i]
		var ground := CityMap.hill(q.pos) + 0.15
		var panic := 0.0
		var go := 0.0
		match q.state:
			P.WALK: go = 0.55 + 0.35 * minf(1.0, q.pace / 1.4) + maxf(0.0, q.pace - 2.0) * 0.3
			P.HOP: panic = 1.0 - smoothstep(0.35, 0.55, q.clock)
			P.DOWN: panic = 1.0 - 0.95 * smoothstep(0.5, 1.2, q.clock)
			P.RISE: panic = 0.05
			P.RANT: panic = 0.45 * sin(minf(1.0, q.clock / 1.8) * PI)
		if KINDS[q.kind][0] == "GOTH" or KINDS[q.kind][0] == "TEACHER": go *= 0.6      # long skirts, short steps
		var turn := Basis(Vector3.UP, atan2(-q.facing.x, -q.facing.y)) * Basis(Vector3.RIGHT, q.tip * PI / 2 * q.spin)
		var mid := Vector3(q.pos.x, ground + q.up + lerpf(q.tall * 0.5, 0.17, q.tip), q.pos.y)
		var at := Transform3D(turn.scaled(Vector3.ONE * q.size), mid - turn * Vector3(0, q.tall * 0.5, 0))
		var k := used[q.kind]
		used[q.kind] += 1
		_draw[q.kind].set_instance_transform(k, at)
		_draw[q.kind].set_instance_color(k, Color.WHITE)
		_draw[q.kind].set_instance_custom_data(k, Color(fmod(q.phase, TAU), go, panic, q.wear))
		_shade.set_instance_transform(i, Transform3D(Basis(Vector3.RIGHT, 0), Vector3(q.pos.x, ground + 0.02, q.pos.y)))
	for k in KINDS.size(): _draw[k].visible_instance_count = used[k]
	_shade.visible_instance_count = peds.size()
