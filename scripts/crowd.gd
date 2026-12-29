class_name Crowd extends Node3D
## People: eighteen different adults, all in the way, most of them looking at a phone. They walk round their block (never into the road), stop for
## a chat or at the curb, and sometimes jump clear of a bike. Ride into one and you both go down; clip one and it costs you speed.
## Streets without cars belong to them, curb to curb, but for a winding gap that most of them stay out of.
## Each kind is one MultiMesh and shaders/crowd.gdshader does the walking, so a hundred of them cost about as much as ten.

# what the captions call them, voice (assets/voice/lines.json), walking speed, how likely they are to jump clear, and to be on their phone
const KINDS := [["OFFICE GUY", "b", 1.6, 0.45, 0.8], ["EXECUTIVE", "c", 1.5, 0.35, 0.95], ["TACO DAD", "b", 1.1, 0.30, 0.6], ["NANA", "a", 0.6, 0.10, 0.25], ["POPS", "d", 0.7, 0.12, 0.3], ["JOGGER", "c", 3.0, 0.65, 0.0],
	["FOREMAN", "b", 1.3, 0.40, 0.6], ["PUNK", "b", 1.4, 0.55, 0.8], ["LINE COOK", "b", 1.2, 0.40, 0.8], ["NURSE", "c", 1.5, 0.50, 0.8], ["GOTH", "c", 1.1, 0.30, 0.85], ["COWBOY", "d", 1.1, 0.35, 0.3],
	["SHOPPER", "a", 1.1, 0.35, 0.8], ["COMMUTER", "d", 1.4, 0.35, 0.95], ["TEACHER", "c", 1.3, 0.45, 0.7], ["STARTUP GUY", "b", 1.5, 0.30, 0.9], ["TOURIST", "a", 0.9, 0.25, 0.85], ["DJ", "b", 1.3, 0.35, 0.8]]
const HEADS_DOWN := 0.6      # how much of their chance to jump clear is left with a phone in front of it
const RIGHT := [1, 5, 12, 13]      # kinds with the phone in the right hand, as in tools/build_models.py
const LONG := [[10, 0], [10, 2], [12, 1], [14, 0], [14, 1], [14, 2]]      # kinds and looks in a skirt down to the ground
const BONES := {"Body": 0, "ThighL": 1, "ThighR": 2, "ShinL": 3, "ShinR": 4, "ArmL": 5, "ArmR": 6, "ForeL": 7, "ForeR": 8, "Skirt": 9, "PhoneL": 11, "PhoneR": 10}
const CLOTH := ["f0ece0", "3c4456", "b8443a", "3a62a8", "e0b040", "4a7a52", "8a4a86", "d87a9a", "6a6e78", "c86a34", "5ab0b0", "7a5238", "a8b86a", "34343e", "c8b898", "5a3a5e"]
# how many go out in their everyday clothes, in something light and in something warm, by a city's CLIMATE
const LOOKS := {"hot": [2, 3, 0], "mild": [3, 2, 1], "cold": [1, 0, 4]}
const FEW := 2                # of every kind, out of forty or so, unless a city's FOLK says otherwise. Together they stay about as quick, as nimble and as distracted everywhere
const FAR := 125.0           # nobody further out than this
const FRESH := 85.0          # new people turn up at least this far ahead, where they are three pixels tall
const REACH := 0.58          # sideways distance at which a bike touches somebody
const SQUARE := 0.36         # and at which it is a direct hit
const CELL := 16.0
const MOST := 90             # people on the car-free streets in sight, at the very most
const STRAYS := 0.08         # how many of them do not care about the gap
const GET_UP := 1.5          # seconds

enum P { WALK, STAND, HOP, DOWN, RISE, RANT }

class Ped extends RefCounted:
	var kind := 0
	var look := 0
	var pos := Vector2.ZERO
	var facing := Vector2.UP
	var block := 0
	var side := 0            # 0 north, 1 east, 2 south, 3 west: clockwise round the block
	var t := 0.0             # metres along that side
	var way := 1
	var off := 2.0           # metres in from the curb, and where they would like to be
	var want := 2.0
	var from := 2.0          # where a jump started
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
	var phone := 0           # 0 none, 1 in the right hand, -1 in the left
	var stray := false
	var speed := 0.0         # along the street, now: negative while they turn on their heel
	# the pose, as in shaders/crowd.gdshader: everything here moves a little each tick, never at once
	var read := 0.0
	var go := 0.0
	var panic := 0.0
	var squat := 0.0
	var rage := 0.0
	var wary := 0.0          # seconds until they look out for bikes again
	var size := 1.0
	var tall := 1.75
	# for the replay: their first frame, and how they were in every other one from then on, see Replay
	var seen := -1
	var was := PackedVector4Array()

static var _meshes: Array = []       # [the mesh of each look, height] for each kind
static var _look: ShaderMaterial
var peds: Array[Ped] = []
var target := 0              # people on sidewalks
var busy := 0.0              # people for every 4 m of car-free street
var gap := 1.7               # metres of it left open, either side of the middle of the gap
var focus := Vector2.ZERO
var race: Race
var hits := 0                # people the player has ridden into
var _blocks: Array[Rect2] = []      # and after those, from _malls on, the pieces of car-free street
var _malls := 0
var _bends := []             # for each piece: where its gap starts to wind
var _open := []              # [metres along that piece, 1 start or -1 finish] if the race does that there
var _spots := {}             # 40 m cells of [block, side, t, on the race route?]
var _lanes := {}             # the same cells of [piece, side, t, how full], for the car-free streets
var _cells := {}
var _draw := []              # for each kind, for each look: everybody who has it
var _odds := []
var _who := []               # every kind, as often as it is met here
var _shade := MultiMesh.new()
var _tick := 0


# ---------------------------------------------------------------- set-up
func setup(p_race: Race, count: int) -> void:
	race = p_race
	focus = race.player.pos
	_build_meshes()
	for k in KINDS.size(): _draw.append(_meshes[k][0].map(func(m: Mesh) -> MultiMesh: return _layer(m, _look, true)))
	_odds = LOOKS[CityMap.opt("CLIMATE", "mild")]
	_who = folk()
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
	_malls = _blocks.size()
	for ns in [true, false]:
		var list: Array = CityMap.NS if ns else CityMap.EW
		for i in list.size():
			if list[i][0] == "MALL": _add_mall(ns, i)
	resize(count)


## A street without cars, cut into the pieces between its crossings.
func _add_mall(ns: bool, i: int) -> void:
	var s: Array = (CityMap.NS if ns else CityMap.EW)[i]
	var from: float = s[2]
	for c in race.city._crossings(ns, i) + [[s[3], 0.0]]:
		var to: float = c[0] - c[1]
		if to - from > 12.0:
			_blocks.append(Rect2(s[1] - s[4], from, s[4] * 2.0, to - from) if ns else Rect2(from, s[1] - s[4], to - from, s[4] * 2.0))
			var b := _blocks.size() - 1
			var side := 1 if ns else 0
			_bends.append(randf() * TAU)
			var ends := []
			for e in [[CityMap.ROUTE[0], 1], [CityMap.ROUTE[CityMap.FINISH], -1]]:
				if _blocks[b].has_point(e[0]): ends = [(e[0] - _at(b, side, 0.0, 0.0)).dot(_along(side)), e[1]]
			_open.append(ends)
			var t := 3.0
			while t < to - from - 2.0:
				var w := _room(b, t).y
				var c2 := Vector2i((_at(b, side, t, 2.0) / 40.0).floor())
				if not _lanes.has(c2): _lanes[c2] = []
				if w > 0.0: _lanes[c2].append([b, side, t, w])
				t += 4.0
		from = c[0] + c[1]


## How wide the gap is there, either side, and how full the street around it (0..1). Wider at crossings, where riders cut the corner.
## Wide and empty where the race starts, so ten riders can get going, and where it ends.
func _room(b: int, t: float) -> Vector2:
	var o: Array = _open[b - _malls]
	var free := minf(_deep(b) / 2.0 - 1.5, gap + 2.8 * (1.0 - smoothstep(3.0, 24.0, minf(t, maxf(_blocks[b].size.x, _blocks[b].size.y) - t))))
	if o.is_empty(): return Vector2(free, 1.0)
	var way := signf((CityMap.leg_dir(1 if o[1] > 0 else CityMap.FINISH)).dot(_along(1 if _blocks[b].size.y > _blocks[b].size.x else 0)))
	var d: float = (t - o[0]) * way * o[1]                                    # metres after the start, or before the finish
	var full := smoothstep(12.0, 110.0, d)
	if o[1] > 0 and d > 45.0: full = maxf(full, 0.35)                          # people who came to watch, along the edges
	return Vector2(lerpf(_deep(b) / 2.0 - 1.5, free, smoothstep(40.0, 130.0, d)), full)


## The middle of the gap, in metres from the side.
func _gap(b: int, t: float) -> float:
	var l := maxf(_blocks[b].size.x, _blocks[b].size.y)
	return _deep(b) / 2.0 + (_deep(b) / 2.0 - 4.2) * sin(t / 14.0 + _bends[b - _malls]) * smoothstep(0.0, 25.0, minf(t, l - t))


## For riders: the middle of the gap beside this point, or INF where there is no need for one: no people, or room all over.
func way_through(p: Vector2) -> Vector2:
	if busy <= 0.0: return Vector2.INF
	for b in range(_malls, _blocks.size()):
		if not _blocks[b].has_point(p): continue
		var side := 1 if _blocks[b].size.y > _blocks[b].size.x else 0
		var t := (p - _at(b, side, 0.0, 0.0)).dot(_along(side))
		return _at(b, side, t, _gap(b, t)) if _room(b, t).x < _deep(b) / 2.0 - 2.5 else Vector2.INF
	return Vector2.INF


## How far in from the curb people walk.
func _deep(b: int) -> float:
	return minf(_blocks[b].size.x, _blocks[b].size.y) if b >= _malls else 4.5


func resize(count: int) -> void:
	target = count
	busy = race.rules.mall if count > 0 else 0.0
	gap = race.rules.gap
	focus = race.player.pos
	peds.clear()
	for looks in _draw: for m: MultiMesh in looks: m.instance_count = target + MOST
	_shade.instance_count = target + MOST
	_populate(8.0, target)
	_populate_malls(8.0, MOST)
	_bucket()
	_show()


## The kinds of people in this city, each as often as it turns up.
static func folk() -> Array:
	var out := []
	for k in KINDS.size(): for n in CityMap.opt("FOLK", {}).get(KINDS[k][0], FEW): out.append(k)
	return out


## What they have on today.
func _dress() -> int:
	var n: int = randi() % (_odds[0] + _odds[1] + _odds[2])
	return 0 if n < _odds[0] else (1 if n < _odds[0] + _odds[1] else 2)


func _layer(mesh: Mesh, material: Material, custom: bool) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = custom
	m.use_colors = custom
	m.mesh = mesh
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.material_override = material
	node.custom_aabb = AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return m


## Everybody's body parts, welded into one mesh for each thing they wear, with the bone and the colour written on every vertex.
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
		var looks := []
		var tall := 1.75
		for look in ["a", "b", "c"]:
			var parts: Array = Psx._scenes.peds.keys().filter(func(id: String) -> bool: return id.begins_with("Ped%02d%sx" % [k, look]))
			if parts.is_empty(): continue
			tall = float(parts[0].get_slice("x", 1).get_slice("_", 0)) / 100.0
			looks.append(_weld(parts, tall))
		_meshes.append([looks, tall])


static func _weld(parts: Array, tall: float) -> ArrayMesh:
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var col := PackedByteArray()
	var idx := PackedInt32Array()
	for id: String in parts:
		var mesh: Mesh = Psx._scenes.peds[id]
		var bone: int = BONES[id.get_slice("_", 1)]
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
				for q in [Color(hue).r8, Color(hue).g8, Color(hue).b8, 255]: col.append(q)
			for i in a[Mesh.ARRAY_INDEX]: idx.append(from + i)
	out[Mesh.ARRAY_VERTEX] = v
	out[Mesh.ARRAY_NORMAL] = n
	out[Mesh.ARRAY_TEX_UV] = uv
	out[Mesh.ARRAY_TEX_UV2] = uv2
	out[Mesh.ARRAY_CUSTOM0] = col
	out[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m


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
	if b >= _malls: return true
	var p := _at(b, side, t, -1.5)
	return CityMap.on_road(p) and not CityMap.on_rail(p)


static func _on_route(p: Vector2) -> bool:
	for k in range(1, CityMap.ROUTE.size()):
		if Geometry2D.get_closest_point_to_segment(p, CityMap.ROUTE[k - 1], CityMap.ROUTE[k]).distance_to(p) < CityMap.LEG_HALF[k - 1] + 5.0: return true
	return false


# ---------------------------------------------------------------- coming and going
func _populate(nearest: float, most: int) -> void:
	var room: int = target - peds.reduce(func(n: int, q: Ped) -> int: return n + int(q.block < _malls), 0)
	if room <= 0 or _spots.is_empty(): return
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
		if room <= 0: return
		var from: Array = route if randf() < 0.85 and not route.is_empty() else other      # out on a long bridge the route has no pavement near enough
		if from.is_empty(): continue
		var s: Array = from.pick_random()
		room -= _add(s[0], s[1], s[2] + randf_range(-2.0, 2.0), room)


func _populate_malls(nearest: float, most: int) -> void:
	if busy <= 0.0 or _lanes.is_empty(): return
	var f := race.player.forward()
	var spots := []
	var want := 0.0
	for x in range(floori((focus.x - FAR) / 40.0), floori((focus.x + FAR) / 40.0) + 1):
		for y in range(floori((focus.y - FAR) / 40.0), floori((focus.y + FAR) / 40.0) + 1):
			for s in _lanes.get(Vector2i(x, y), []):
				var d := _at(s[0], s[1], s[2], 7.0) - focus
				if d.length() > FAR - 5.0 or d.dot(f) < -20.0: continue
				want += busy * s[3]
				if d.length() > nearest: spots.append(s)
	if spots.is_empty(): return
	var room: int = mini(MOST, roundi(want)) - peds.reduce(func(n: int, q: Ped) -> int: return n + int(q.block >= _malls), 0)
	for i in most:
		if room <= 0: return
		var s: Array = spots.pick_random()
		if randf() < s[3]: room -= _add(s[0], s[1], s[2] + randf_range(-2.0, 2.0), room)


## Somebody new, or two or three who walk abreast. Returns how many.
func _add(b: int, side: int, t: float, most: int) -> int:
	var roll := randf()
	var way := 1 if randf() < 0.5 else -1
	var party := mini(most, 1 if roll > 0.24 else (2 if roll > 0.05 else 3))
	var pace := randf_range(1.0, 1.4)
	var first := randf_range(1.0, 1.4) if party == 3 else randf_range(1.2, 3.9 if party == 1 else 2.8)
	var mall := b >= _malls
	var stray := mall and party == 1 and randf() < STRAYS
	var fans := false                                    # they came to watch the start
	if mall:
		var free := _room(b, t)
		var mid := _gap(b, t)
		fans = free.x > _deep(b) / 2.0 - 2.5
		var left := mid - free.x - 1.0 - (party - 1) * 1.15             # room for them on either side of the gap
		var right := _deep(b) - mid - free.x - 1.0 - (party - 1) * 1.15
		if stray and not fans: first = randf_range(1.0, _deep(b) - 1.0)
		elif maxf(left, right) < 0.0: return 0
		elif randf() * (maxf(left, 0.0) + maxf(right, 0.0)) < left: first = 0.6 + randf() * left
		else: first = mid + free.x + 0.4 + randf() * right
	var n := 0
	for k in party:
		var q := Ped.new()
		q.kind = _who[randi() % _who.size()]
		q.look = _dress()
		q.block = b
		q.side = side
		q.t = t + randf_range(-0.2, 0.2) * k
		q.way = way
		q.off = first + k * 1.15
		q.want = q.off
		q.pace = KINDS[q.kind][2] * randf_range(0.85, 1.2) if party == 1 else pace
		q.stray = stray
		if randf() < KINDS[q.kind][4]:
			q.phone = 1 if q.kind in RIGHT else -1
			q.read = q.phone
			if party == 1: q.pace *= 0.8
		q.phase = randf() * TAU
		q.wear = randi() % 16 * 16 + randi() % 16
		q.size = randf_range(0.96, 1.04)
		q.tall = _meshes[q.kind][1] * q.size
		if party == 1 and roll > 0.72 or fans and roll > 0.15:                       # not everybody is going somewhere
			q.state = P.STAND
			q.stay = randf_range(6.0, 25.0)
			if roll > 0.84 and not mall: q.off = 0.12                      # toes over the curb, waiting for a ride: the gutter is not free either
			q.want = q.off
		_place(q)
		q.facing = _along(side) * way
		if q.state == P.STAND: q.facing = q.facing.orthogonal() * float(way) if q.off < 0.5 else Vector2.from_angle(randf() * TAU)
		if fans and q.state == P.STAND: q.facing = Vector2(-_along(side).y, _along(side).x) * (1.0 if q.off < _deep(b) / 2.0 else -1.0)
		if q.state == P.WALK:
			q.speed = q.pace
			q.go = _stride(q)
		var out := race.city.map.push_out(q.pos, 0.3)
		if out != Vector2.ZERO: continue
		peds.append(q)
		n += 1
	return n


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
	if race == null or target == 0 and busy == 0.0 and peds.is_empty(): return
	focus = race.player.pos
	var f := race.player.forward()
	for i in range(peds.size() - 1, -1, -1):
		var q := peds[i]
		var d := q.pos - focus
		if d.length() > FAR or d.dot(f) < -60.0 and not Input.is_action_pressed("look_back"): peds.remove_at(i)
		else: _step(q, dt, (i + _tick) % 6 == 0)
	if _tick % 10 == 0: _populate(FRESH, 6)
	if _tick % 10 == 5: _populate_malls(FRESH, 12)
	_bucket()
	for b in race.bikes:
		if b.state == Bike.S.RIDE or b.state == Bike.S.DONE: _bike(b)
	_show()


func _step(q: Ped, dt: float, think: bool) -> void:
	var was := [q.side, q.t]
	q.clock += dt
	q.wary = maxf(0.0, q.wary - dt)
	var go := 0.0
	var panic := 0.0
	var rage := 0.0
	match q.state:
		P.WALK:
			var d := _along(q.side) * q.way
			_turn(q, d, 6.0, dt)
			q.speed = move_toward(q.speed, q.pace * maxf(0.0, q.facing.dot(d)), dt * maxf(3.0, q.pace * q.pace * 0.6))      # look where you are going, then go. Joggers too stop within a metre
			go = _stride(q)
			q.phase = fmod(q.phase + absf(q.speed) * dt * 4.4 / q.tall, TAU)
			q.off = move_toward(q.off, q.want, dt * 0.8 * minf(1.0, maxf(0.0, q.speed)))
			q.t += q.speed * q.way * dt
			var end := _length(q.block, q.side)
			var mall := q.block >= _malls
			if mall:
				if q.t > end - 1.0 if q.way > 0 else q.t < 1.0: _about(q)
			elif q.t > end - q.off if q.way > 0 else q.t < q.off:                    # round the corner, or back if there is no street there
				var next := posmod(q.side + q.way, 4)
				var t := q.off if q.way > 0 else _length(q.block, next) - q.off
				if _street(q.block, next, t + 6.0 * q.way):
					q.side = next
					q.t = t
				else: _about(q)
			if think:
				if not _street(q.block, q.side, clampf(q.t + 3.0 * q.way, 1.0, end - 1.0)): _about(q)
				if mall and not q.stray:
					var x := q.off - _gap(q.block, q.t + 1.5 * q.way)
					var free := _room(q.block, q.t).x
					if absf(x) < free + 0.3: q.want = clampf(q.off - x + (free + 0.6) * (1.0 if x >= 0.0 else -1.0), 0.6, _deep(q.block) - 0.6)
				var ahead := _at(q.block, q.side, q.t + 1.1 * q.way, q.off)
				if race.city.map.push_out(ahead, 0.32) != Vector2.ZERO:                   # step round lamp posts and trees
					var way_round := false
					for o in [0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.4]:
						if q.off + o > 0.4 and q.off + o < _deep(q.block) - 0.4 and race.city.map.push_out(_at(q.block, q.side, q.t + 1.1 * q.way, q.off + o), 0.32) == Vector2.ZERO:
							q.want = q.off + o
							way_round = true
							break
					if not way_round: _about(q)
			_place(q)
		P.STAND:
			if q.clock > q.stay: _go(q)
		P.HOP:
			q.off = lerpf(q.from, q.want, smoothstep(0.0, 0.35, q.clock))
			q.up = sin(minf(q.clock / 0.4, 1.0) * PI) * 0.28
			q.phase += dt * 14.0
			panic = float(q.clock < 0.4)
			_place(q)
			if q.clock > 0.55: _enter(q, P.RANT)
		P.DOWN:
			q.fly.y -= 12.0 * dt
			q.up += q.fly.y * dt
			q.tip = minf(1.0, q.tip + dt * 3.2)
			q.phase += dt * 11.0 * maxf(0.0, 1.0 - q.clock)
			panic = 1.0 if q.clock < 0.6 else 0.05
			if q.up < 0.0:
				q.up = 0.0
				q.fly = Vector3(q.fly.x * 0.55, maxf(0.0, -q.fly.y * 0.3 - 0.4), q.fly.z * 0.55)
			if q.up <= 0.0: q.fly *= exp(-6.0 * dt)
			var r := _blocks[q.block].grow(-0.3)                                    # they land on the sidewalk, not under a bus
			q.pos = (q.pos + Vector2(q.fly.x, q.fly.z) * dt).clamp(r.position, r.end)
			q.pos += race.city.map.push_out(q.pos, 0.3)
			if q.clock > q.stay: _enter(q, P.RISE)
		P.RISE:                                                                        # knees under them, up on their haunches, then straighten
			var k := q.clock / GET_UP
			q.up = move_toward(q.up, 0.0, dt)
			q.squat = smoothstep(0.0, 0.35, k) * (1.0 - smoothstep(0.62, 1.0, k))
			q.tip = 1.0 - smoothstep(0.20, 0.68, k)
			if k >= 1.0: _enter(q, P.RANT)
		P.RANT:
			q.phase += dt * 6.0
			rage = float(q.clock < 1.7)
			if race.player.pos.distance_to(q.pos) < 60.0: _turn(q, (race.player.pos - q.pos).normalized(), 5.0, dt)
			if q.clock > 2.0: _go(q)
	if q.state != P.WALK: q.speed = 0.0
	q.go = move_toward(q.go, go, dt * 5.0)
	q.panic = move_toward(q.panic, panic, dt * (12.0 if panic > q.panic else 3.5))
	q.rage = move_toward(q.rage, rage, dt * 4.0)
	q.read = move_toward(q.read, float(q.phone) if q.state == P.WALK or q.state == P.STAND else 0.0, dt * (2.5 if q.state == P.WALK or q.state == P.STAND else 9.0))
	if (q.state == P.WALK or q.state == P.HOP) and race.city.map.blocked(q.pos):          # brushed a food truck: no further, slide out toward the curb
		if q.side == was[0]: q.t = was[1]
		q.off = maxf(0.3, q.off - 3.0 * dt)
		q.want = minf(q.want, q.off)
		_place(q)


func _enter(q: Ped, s: P) -> void:
	q.state = s
	q.clock = 0.0


## Round the short way, slower as they get there.
func _turn(q: Ped, to: Vector2, rate: float, dt: float) -> void:
	q.facing = q.facing.rotated(clampf(q.facing.angle_to(to) * (1.0 - exp(-rate * dt)), -5.0 * dt, 5.0 * dt))


## Back the way they came: they stop, turn and set off again.
func _about(q: Ped) -> void:
	q.way = -q.way
	q.speed = -q.speed


func _stride(q: Ped) -> float:
	var v := absf(q.speed)
	return (0.55 + 0.35 * minf(1.0, v / 1.4) + maxf(0.0, v - 2.0) * 0.3) * minf(1.0, v / 0.5) * (0.6 if [q.kind, q.look] in LONG else 1.0)      # long skirts, short steps


## Back to walking from wherever they ended up.
func _go(q: Ped) -> void:
	var d := _along(q.side)
	var rel := q.pos - _at(q.block, q.side, 0.0, 0.0)
	q.t = rel.dot(d)
	q.off = rel.dot(Vector2(-d.y, d.x))
	q.want = clampf(q.off, 1.2, _deep(q.block) - 0.7)
	_enter(q, P.WALK)


# ---------------------------------------------------------------- bikes
func _bike(b: Bike) -> void:
	var v := b.speed()
	if v < 0.5: return
	var f := b.vel / v
	var r := Vector2(-f.y, f.x)
	for q in near(b.pos + f * 6.0, 9.0):
		var d := q.pos - b.pos
		if q.state == P.DOWN or q.state == P.RISE:                                  # nobody gets run over twice, but you can fall over them
			b.pass_over(q, q.state == P.DOWN and d.length() < 0.9, q.clock < Bike.FRESH)
			continue
		var x := d.dot(r)
		var ahead := d.dot(f)
		if absf(x) < REACH and ahead > -0.7 and ahead < 1.05 and q.up < 0.6:
			_touch(b, q, f, r, x, v)
			if b.state != Bike.S.RIDE and b.state != Bike.S.DONE: return
		elif ahead > 1.0 and ahead < v * 0.85 and v > 4.0 and absf(x) < 1.0 and q.state != P.HOP and (q.wary <= 0.0 or b != race.player):
			if b == race.player:
				q.wary = 1.6                                                              # one chance to notice you
				var sees := q.facing.dot(f) < 0.3                                         # it is harder with your back turned
				if randf() > KINDS[q.kind][3] * (1.25 if sees else 0.7) * lerpf(1.0, HEADS_DOWN, absf(q.read)): continue
			_hop(q, r * (1.0 if x >= 0.0 else -1.0))
		elif b == race.player and absf(x) < 1.5 and ahead < 0.0 and ahead > -1.0 and v > 6.0 and q.wary < 1.5 and randf() < 0.3:
			q.wary = 2.0
			race.voices.person(q)


func _hop(q: Ped, away: Vector2) -> void:
	var d := _along(q.side)
	var way := signf(away.dot(Vector2(-d.y, d.x)))
	var to := clampf(q.off + (way if way != 0.0 else 1.0) * 1.35, 0.35, _deep(q.block) - 0.5)
	q.want = to if absf(to - q.off) > 0.5 else q.off                              # nowhere to go: they just throw their hands up
	q.from = q.off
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
	used.resize(KINDS.size() * 3)
	for i in peds.size():
		var q := peds[i]
		var ground := CityMap.hill(q.pos) + (0.15 if q.block < _malls else 0.0)
		var lie := q.tip * PI / 2
		var turn := Basis(Vector3.UP, atan2(-q.facing.x, -q.facing.y)) * Basis(Vector3.RIGHT, lie * q.spin)
		var thick := lerpf(0.17, 0.42, q.squat) if q.spin < 0.0 else 0.17                     # on hands and knees their back is further from the ground
		var mid := Vector3(q.pos.x, ground + q.up + q.tall * 0.5 * cos(lie) + thick * sin(lie), q.pos.y)
		var at := Transform3D(turn.scaled(Vector3.ONE * q.size), mid - turn * Vector3(0, q.tall * 0.5, 0))
		var k := used[q.kind * 3 + q.look]
		used[q.kind * 3 + q.look] += 1
		var m: MultiMesh = _draw[q.kind][q.look]
		m.set_instance_transform(k, at)
		m.set_instance_color(k, Color(q.read, q.squat, smoothstep(0.0, 1.0, q.rage), 1.0))
		m.set_instance_custom_data(k, Color(fmod(q.phase, TAU), q.go, smoothstep(0.0, 1.0, q.panic), q.wear))
		_shade.set_instance_transform(i, Transform3D(Basis(Vector3.RIGHT, 0), Vector3(q.pos.x, ground + 0.02, q.pos.y)))
	for k in KINDS.size(): for l in _draw[k].size(): _draw[k][l].visible_instance_count = used[k * 3 + l]
	_shade.visible_instance_count = peds.size()
