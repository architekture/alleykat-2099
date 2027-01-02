class_name City extends Node3D
## Builds a level from its data file (level_*.gd): roads, blocks, filler buildings, props. Seeded, so it is the same every run.

## Paint on walls: which picture, how many of them are on it, its size, where they start, how many to a row, the size of one. See SHEETS in tools/street_art_tex.py
const SHEET := {"hoard": ["hoard_sheet", 8, Vector2i(256, 344), Vector2i(0, 0), 2, Vector2i(128, 48)], "shutter": ["hoard_sheet", 10, Vector2i(256, 344), Vector2i(0, 192), 3, Vector2i(78, 38)],
	"throw": ["throw_sheet", 8, Vector2i(288, 296), Vector2i(0, 0), 2, Vector2i(144, 56)], "tag": ["throw_sheet", 14, Vector2i(288, 296), Vector2i(0, 224), 6, Vector2i(48, 24)]}
const REPEAT := {"gable": 450.0, "mural": 250.0}      # metres before the same picture may turn up again; 150 for what is not here
const WALK := 4.5
const CHUNK := 160.0           # everything of one texture in a square this big is drawn in one go
var map := CityMap.new()
var pack := Pack.new()
var rng := RandomNumberGenerator.new()
var art: Dictionary
var hung := {}                  # kind of picture -> [which, where] for every one put up so far
var _chunks := {}
var _paved: Array[Rect2] = []      # ground already covered, so nothing is laid underneath it
var _bridges: Array[Rect2] = []
var _props := {}
var _tall := 0.0                # height above sea level of the roof of the building put up last
var terrain: Callable         # ground height beside the off-grid road
var _flush_ids := false     # tests/shots.gd: remember which texture each surface uses
var pave := "sidewalk"      # some cities have their own paving, tarmac and lawns
var lawn_ := "grass"
var lamp_ns: ShaderMaterial
var lamp_ew: ShaderMaterial

const HANGING := ["Blade", "Estendal", "HKNeon", "Scaffold"]      # things on a front that leave the ground floor free
const TILE := {"f_glass": Vector2(16, 16), "f_glass2": Vector2(16, 16), "f_office": Vector2(14, 14), "f_brick": Vector2(12, 8)}


## breathe: called between the pieces, to wait for the next picture when it is time for one. Without it everything is there at once.
func build(breathe := Callable()) -> void:
	rng.seed = 2099
	art = CityMap.level.ART
	air()
	pave = CityMap.opt("PAVE", pave)
	lawn_ = CityMap.opt("LAWN", lawn_)
	lamp_ns = Psx.mat("headlight", Color(0.99, 1, 1)).duplicate()
	lamp_ew = lamp_ns.duplicate()
	for m in [lamp_ns, lamp_ew]: pack.loose(m)
	_roads()
	for b in CityMap.level.BLOCKS:
		_block(Rect2(b[0], b[2], b[1] - b[0], b[3] - b[2]), b[4], b[5])
		if breathe: await breathe.call()
	CityMap.level.dress(self)
	if breathe: await breathe.call()
	_mouth()
	_street_props()
	_route_markers()
	await _flush(breathe)


## How filthy it is here. The shaders know one city at a time: say it again when another one was built in between.
func air() -> void:
	RenderingServer.global_shader_parameter_set("grime", art.get("grime", 0.0))


## Draws all of the city once, from high up, behind whatever is in front of it: the graphics driver needs a moment for everything it has never drawn before.
func rehearse() -> void:
	var before := get_viewport().get_camera_3d()
	var ends := {}
	var flocks := find_children("*", "CPUParticles3D", true, false)
	for p in flocks: p.process_mode = Node.PROCESS_MODE_ALWAYS      # the game is paused meanwhile, and what does not move yet is not drawn: Austin's bats cost 100 ms at the first corner
	for n in get_children():
		if n is GeometryInstance3D:
			ends[n] = n.visibility_range_end
			n.visibility_range_end = 0.0
	var eye := Camera3D.new()
	eye.position.y = 2500.0
	eye.rotation.x = -PI / 2
	eye.fov = 100.0
	eye.far = 4000.0
	add_child(eye)
	eye.make_current()
	for k in 2: await get_tree().process_frame
	for p in flocks: p.process_mode = Node.PROCESS_MODE_INHERIT
	for n in ends: n.visibility_range_end = ends[n]
	eye.free()
	if before: before.make_current()


# ---------------------------------------------------------------- mesh batching
func _batch(p: Vector3, id: String) -> Dictionary:
	var key := Vector2i(floori(p.x / CHUNK), floori(p.z / CHUNK))
	if not _chunks.has(key):
		_chunks[key] = {}
	if not _chunks[key].has(id):
		_chunks[key][id] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "u": PackedVector2Array(), "c": PackedColorArray()}
	return _chunks[key][id]


## a,b,c,d counter-clockwise from the front, a = bottom-left. uv rect has v growing upward.
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, id: String, uv := Rect2(0, 0, 1, 1), col := Color.WHITE, col_top := Color(-1, 0, 0)) -> void:
	var m := _batch((a + c) * 0.5, id)
	var n := (b - a).cross(d - a).normalized()
	var ct := col if col_top.r < 0 else col_top
	var ua := Vector2(uv.position.x, 1.0 - uv.position.y)
	var ub := Vector2(uv.end.x, 1.0 - uv.position.y)
	var uc := Vector2(uv.end.x, 1.0 - uv.end.y)
	var ud := Vector2(uv.position.x, 1.0 - uv.end.y)
	m.v.append_array([a, c, b, a, d, c])          # Godot front faces are clockwise
	m.n.append_array([n, n, n, n, n, n])
	m.u.append_array([ua, uc, ub, ua, ud, uc])
	m.c.append_array([col, ct, col, col, ct, ct])


## A quad that follows the hills.
func drape(a: Vector3, b: Vector3, c: Vector3, d: Vector3, id: String, uv := Rect2(0, 0, 1, 1)) -> void:
	if CityMap.hilly:
		a.y += CityMap.hill(Vector2(a.x, a.z))
		b.y += CityMap.hill(Vector2(b.x, b.z))
		c.y += CityMap.hill(Vector2(c.x, c.z))
		d.y += CityMap.hill(Vector2(d.x, d.z))
	quad(a, b, c, d, id, uv)


## Square-section bar between two points.
func beam(a: Vector3, b: Vector3, w: float, id: String) -> void:
	var f := (b - a).normalized()
	var r := f.cross(Vector3.UP if absf(f.y) < 0.9 else Vector3.RIGHT).normalized() * w * 0.5
	var u := r.cross(f).normalized() * w * 0.5
	var l := a.distance_to(b) / 4.0
	for k in [[r - u, r + u], [r + u, -r + u], [-r + u, -r - u], [-r - u, r - u]]:
		quad(a + k[0], b + k[0], b + k[1], a + k[1], id, Rect2(0, 0, l, 1))


func _flush(breathe := Callable()) -> void:
	for key in _chunks:
		_flush_chunk(key)
		if breathe: await breathe.call()
	_chunks.clear()
	for key in _props:
		_flush_props(key)
		if breathe: await breathe.call()
	_props.clear()
	pack.finish()


func _flush_chunk(key: Vector2i) -> void:
	var parts := []
	for id in _chunks[key]:
		var m: Dictionary = _chunks[key][id]
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = m.v
		arr[Mesh.ARRAY_NORMAL] = m.n
		arr[Mesh.ARRAY_TEX_UV] = m.u
		arr[Mesh.ARRAY_COLOR] = m.c
		var mat: Material
		match id:
			"@pool": mat = Psx.soft("glow", Color(1.0, 0.62, 0.3, 0.42))
			"@fog": mat = Psx.soft("glow", Color(0.85, 0.56, 0.54, 0.16))
			"@lamp_ns": mat = lamp_ns
			"@lamp_ew": mat = lamp_ew
			_: mat = Psx.mat(id)
		parts.append([arr, mat])
	var mesh := pack.mesh(parts)
	var mi := MeshInstance3D.new()
	if _flush_ids: mi.set_meta("ids", _chunks[key].keys())
	mi.mesh = mesh
	mi.visibility_range_end = 1500.0 if CityMap.bridge_s < INF and key.x * CHUNK < CityMap.level.RAIL_X else CityMap.level.VIEW + 56.0      # measured from the middle of the piece: its nearest corner may be this much closer than in one of 80 m
	add_child(mi)


## Repeated props become multimeshes, one per chunk.
func _flush_props(key: String) -> void:
	var p: Dictionary = _props[key]
	var src: MeshInstance3D = Psx.part(Psx.model_of(p.name), p.name, {}, {}, true)
	var mesh := pack.mesh(range(src.mesh.get_surface_count()).map(func(i: int) -> Array: return [src.mesh.surface_get_arrays(i), src.get_surface_override_material(i)]))
	src.free()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = p.xf.size()
	for i in p.xf.size():
		mm.set_instance_transform(i, p.xf[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	var tall: float = mesh.get_aabb().size.y * p.xf.map(func(x: Transform3D) -> float: return x.basis.get_scale().y).max()
	var most: float = 260.0 if CityMap.level.MOOD == 0 else (420.0 if tall < 25.0 else CityMap.level.VIEW)
	mmi.visibility_range_end = 900.0 if p.name == "MoonTower" else minf(most, 80.0 + tall * 96.0)      # gone once it is two pixels high (the 80 m is half a chunk)
	add_child(mmi)


## In town, y is height above the (possibly sloping) ground.
func prop(object: String, pos: Vector3, yaw := 0.0, radius := 0.0, scale_ := 1.0) -> void:
	pos.y += CityMap.hill(Vector2(pos.x, pos.z))
	var key := "%s/%d/%d" % [object, floori(pos.x / 160.0), floori(pos.z / 160.0)]
	if not _props.has(key):
		_props[key] = {"name": object, "xf": []}
	_props[key].xf.append(Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * scale_), pos))
	if radius > 0.0:
		map.add_circle(Vector2(pos.x, pos.z), radius)


# ---------------------------------------------------------------- streets
func _crossings(ns: bool, i: int) -> Array:
	var s: Array = (CityMap.NS if ns else CityMap.EW)[i]
	var out := []
	for o in (CityMap.EW if ns else CityMap.NS):
		if o[1] >= s[2] - 1 and o[1] <= s[3] + 1 and s[1] >= o[2] - 1 and s[1] <= o[3] + 1:
			if not out.any(func(c: Array) -> bool: return c[0] == o[1]): out.append([o[1], o[4]])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return out


func _strip(ns: bool, c: float, half: float, a: float, b: float, id: String, tile: float) -> void:
	_paved.append(Rect2(c - half, a, half * 2.0, b - a) if ns else Rect2(a, c - half, b - a, half * 2.0))
	var n := maxi(1, roundi((b - a) / (4.0 if CityMap.hilly else 8.0)))
	for i in n:
		var t0 := lerpf(a, b, float(i) / n)
		var t1 := lerpf(a, b, float(i + 1) / n)
		for k in 4:
			var o0 := -half + half * 0.5 * k
			var o1 := o0 + half * 0.5
			var uv := Rect2(k * 0.25, (t0 - a) / tile, 0.25, (t1 - t0) / tile)
			if ns:
				drape(Vector3(c + o0, 0, t1), Vector3(c + o1, 0, t1), Vector3(c + o1, 0, t0), Vector3(c + o0, 0, t0), id, uv)
			else:
				drape(Vector3(t0, 0, c + o0), Vector3(t0, 0, c + o1), Vector3(t1, 0, c + o1), Vector3(t1, 0, c + o0), id, uv)


func _roads() -> void:
	for ns in [true, false]:
		var list: Array = CityMap.NS if ns else CityMap.EW
		for i in list.size():
			var s: Array = list[i]
			var cr := _crossings(ns, i)
			var at: float = s[2]
			for c in cr + [[s[3] + 0.0, 0.0]]:
				var end: float = c[0] - c[1]
				if end - at > 1.0:
					if s[0] == "MALL":
						_strip(ns, s[1], s[4], at, end, CityMap.opt("ROADS", {}).get("MALL", "brickpath"), 8.0)
					else:
						var w0 := 3.2 if at > s[2] + 1.0 or cr[0][0] <= s[2] + 1.0 else 0.0
						var w1 := 3.2 if c[1] > 0.0 else 0.0
						if w0 > 0.0: _strip(ns, s[1], s[4], at, at + w0, _zebra(ns, s[1], at), 3.2)
						_strip(ns, s[1], s[4], at + w0, end - w1, CityMap.opt("ROADS", {}).get(s[0], "road"), 16.0)
						if w1 > 0.0: _strip(ns, s[1], s[4], end - w1, end, _zebra(ns, s[1], end), 3.2)
				at = c[0] + c[1]
				if ns and c[1] > 0.0:                # shared intersection square
					_paved.append(Rect2(s[1] - s[4], c[0] - c[1], s[4] * 2.0, c[1] * 2.0))
					for a in 4:
						for b in 4:
							var x0: float = s[1] - s[4] + s[4] * 0.5 * a
							var z0: float = c[0] - c[1] + c[1] * 0.5 * b
							drape(Vector3(x0, 0, z0 + c[1] * 0.5), Vector3(x0 + s[4] * 0.5, 0, z0 + c[1] * 0.5), Vector3(x0 + s[4] * 0.5, 0, z0), Vector3(x0, 0, z0), "scramble" if art.get("scramble") == Vector2(s[1], c[0]) else "asphalt", Rect2(a * 0.5, b * 0.5, 0.5, 0.5) if art.get("scramble") != Vector2(s[1], c[0]) else Rect2(a * 0.25, 0.75 - b * 0.25, 0.25, 0.25))


func _zebra(ns: bool, across: float, along: float) -> String:
	return "crosswalk_pride" if art.has("pride") and (Vector2(across, along) if ns else Vector2(along, across)).distance_to(art.pride) < 14.0 else "crosswalk"


# ---------------------------------------------------------------- blocks and buildings
func _slab(r: Rect2, y: float, id: String, tile := 4.0, step := 12.0) -> void:
	var nx := maxi(1, roundi(r.size.x / step))
	var nz := maxi(1, roundi(r.size.y / step))
	var w := r.size.x / nx
	var d := r.size.y / nz
	for i in nx:
		for j in nz:
			var x := r.position.x + i * w
			var z := r.position.y + j * d
			drape(Vector3(x, y, z + d), Vector3(x + w, y, z + d), Vector3(x + w, y, z), Vector3(x, y, z), id, Rect2(fposmod(x, tile * 8.0) / tile, -fposmod(z + d, tile * 8.0) / tile, w / tile, d / tile))


## A slab with rectangular holes, so two ground layers never overlap (overlapping layers flicker).
func _slab_around(r: Rect2, holes: Array, y: float, id: String, tile := 4.0, step := 12.0) -> void:
	holes = holes.filter(func(h: Rect2) -> bool: return h.intersects(r))
	var xs := [r.position.x, r.end.x]
	var zs := [r.position.y, r.end.y]
	for h in holes:
		for v in [h.position.x, h.end.x]:
			if v > r.position.x and v < r.end.x and v not in xs: xs.append(v)
		for v in [h.position.y, h.end.y]:
			if v > r.position.y and v < r.end.y and v not in zs: zs.append(v)
	xs.sort()
	zs.sort()
	for j in zs.size() - 1:
		var from := 0
		for i in xs.size():                                  # merge open cells along the row
			var open := false
			if i < xs.size() - 1:
				var mid := Vector2(xs[i] + xs[i + 1], zs[j] + zs[j + 1]) / 2.0
				open = not holes.any(func(h: Rect2) -> bool: return h.has_point(mid))
			if not open:
				if i > from: _slab(Rect2(xs[from], zs[j], xs[i] - xs[from], zs[j + 1] - zs[j]), y, id, tile, step)
				from = i + 1


func _wall(a: Vector3, b: Vector3, h: float, id: String, tile: Vector2, step := 8.0, col := Color.WHITE, col_top := Color(-1, 0, 0), draped := false) -> void:
	var l := a.distance_to(b)
	var n := maxi(1, roundi(l / step))
	var k := maxi(1, roundi(h / 16.0))
	for i in n:
		for j in k:
			var p := a.lerp(b, float(i) / n)
			var q := a.lerp(b, float(i + 1) / n)
			if draped:
				p.y += CityMap.hill(Vector2(p.x, p.z))
				q.y += CityMap.hill(Vector2(q.x, q.z))
			var y0 := Vector3.UP * h * j / k
			var y1 := Vector3.UP * h * (j + 1) / k
			quad(p + y0, q + y0, q + y1, p + y1, id, Rect2(l * i / n / tile.x, h * j / k / tile.y, l / n / tile.x, h / k / tile.y), col, col_top)


func box(r: Rect2, y: float, h: float, id: String, tile := Vector2(8, 8), roof := "roof", col := Color.WHITE, col_top := Color(-1, 0, 0)) -> void:
	var a := Vector3(r.position.x, y, r.end.y)
	var b := Vector3(r.end.x, y, r.end.y)
	var c := Vector3(r.end.x, y, r.position.y)
	var d := Vector3(r.position.x, y, r.position.y)
	_wall(a, b, h, id, tile, 8.0, col, col_top)
	_wall(b, c, h, id, tile, 8.0, col, col_top)
	_wall(c, d, h, id, tile, 8.0, col, col_top)
	_wall(d, a, h, id, tile, 8.0, col, col_top)
	if roof != "":
		var u := Vector3.UP * h
		quad(a + u, b + u, c + u, d + u, roof, Rect2(0, 0, r.size.x / 6.0, r.size.y / 6.0))


func _block(r: Rect2, zone: String, sides: String) -> void:
	var green := zone in ["campus", "capitol", "park", "tower", "ua"]
	_paved.append(r)
	if green:
		var g := r.grow(-WALK)
		var lawn := g.size.y > 2.0
		var paths: Array = CityMap.level.PATHS
		var step := 6.0 if CityMap.hilly else 16.0
		_slab_around(r, ([g] if lawn else []) + paths, 0.15, pave, 4.0, step)
		if lawn: _slab_around(g, paths, 0.15, lawn_, 12.0, step)
	elif CityMap.hilly:                                    # fine steps where you can see (and ride), coarse ones under the buildings
		var core := r.grow(-WALK)
		for k in [Rect2(r.position, Vector2(r.size.x, WALK)), Rect2(r.position.x, core.end.y, r.size.x, WALK), Rect2(r.position.x, core.position.y, WALK, core.size.y), Rect2(core.end.x, core.position.y, WALK, core.size.y)]:
			_slab(k, 0.15, pave, 4.0, 4.0)
		_slab(core, 0.15, pave, 4.0, 14.0 if sides != "" else 6.0)
	else:
		_slab(r, 0.15, pave, 4.0)
	var e := Vector3.UP * 0.15
	for w in [[Vector3(r.position.x, 0, r.end.y), Vector3(r.end.x, 0, r.end.y)], [Vector3(r.end.x, 0, r.end.y), Vector3(r.end.x, 0, r.position.y)],
			[Vector3(r.end.x, 0, r.position.y), Vector3(r.position.x, 0, r.position.y)], [Vector3(r.position.x, 0, r.position.y), Vector3(r.position.x, 0, r.end.y)]]:
		_wall(w[0], w[1], e.y, "curb", Vector2(4, 0.15), 4.0 if CityMap.hilly else 16.0, Color.WHITE, Color(-1, 0, 0), CityMap.hilly)
	if sides == "":
		return
	var lot := r.grow(-WALK)
	var depth := 16.0
	if zone in art.get("chamfer", []):                       # blocks with their corners cut off, a corner building on each
		for k in 4:
			var o: Vector2 = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)][k]
			var needs: String = ["NW", "NE", "SE", "SW"][k]
			if needs[0] not in sides or needs[1] not in sides: continue
			var at := lot.get_center() + o * (lot.size - Vector2(depth, depth)) / 2.0
			prop("Chamfer%d" % (rng.randi() % 3), Vector3(at.x, 0.15 if not CityMap.hilly else 0.0, at.y), -PI / 2 * k)
			map.add_circle(at - o * 1.6, 9.2)
	for s in sides:
		var vertical := s in "EW"
		var from := lot.position.y if vertical else lot.position.x
		var to := lot.end.y if vertical else lot.end.x
		var cut: bool = zone in art.get("chamfer", [])
		if (vertical and "N" in sides) or (cut and "W" in sides and not vertical): from += depth
		if (vertical and "S" in sides) or (cut and "E" in sides and not vertical): to -= depth
		_frontage(lot, s, from, to, depth, zone if zone != "park" else art.edge)      # buildings along the edge of a park
	if zone == "downtown" and lot.size.x > 70 and lot.size.y > 70:      # skyline core
		var c := lot.get_center()
		var landmark: bool = r.position in CityMap.level.KEEP_CLEAR
		if not landmark:
			for i in (2 if lot.size.x > 150 else 1):
				var w := rng.randf_range(26, 38)
				var p := c + Vector2((i * 2 - 1) * 40 if lot.size.x > 150 else 0, rng.randf_range(-8, 8))
				var id: String = ["f_glass", "f_glass2", "f_office"][rng.randi() % 3]
				var h := rng.randf_range(art.towers * 0.42, art.towers)
				var g := CityMap.hill(p) - (4.0 if CityMap.hilly else 0.0)
				h -= g
				box(Rect2(p - Vector2(w, w) / 2, Vector2(w, w)), g, h, id, TILE[id], "roof", Color.WHITE, Color(1.1, 0.85, 1.0))
				if rng.randf() < 0.6: box(Rect2(p - Vector2(w, w) * 0.3, Vector2(w, w) * 0.6), g + h, 9, "headlight#" + ["ff5ac8", "38e8ff", "ffb03a"][rng.randi() % 3], Vector2(8, 8))


func _frontage(lot: Rect2, side: String, from: float, to: float, depth: float, zone: String) -> void:
	var at := from
	while at < to - 1.0:
		var w: float = [8.0, 16.0, 16.0, 24.0][rng.randi() % 4]
		if zone in ["campus", "ua"]: w = [32.0, 40.0][rng.randi() % 2]
		if zone in ["vict", "marina"] or zone in art.get("narrow", []): w = 8.0                                # narrow lots stepping up the hill
		if to - at - w < (4.0 if w == 8.0 and CityMap.hilly else 10.0): w = to - at
		var r: Rect2
		match side:
			"N": r = Rect2(at, lot.position.y, w, depth)
			"S": r = Rect2(at, lot.end.y - depth, w, depth)
			"W": r = Rect2(lot.position.x, at, depth, w)
			"E": r = Rect2(lot.end.x - depth, at, depth, w)
		var z := zone
		var c := r.get_center()
		if zone == "downtown" and art.floors.has("sixth") and absf(c.y) < 26.0 and c.x > 0: z = "sixth"
		var ends: Array[Vector3] = []
		if side in "NS" and z in art.get("gable", art.painted):                # the last house in the row shows its bare side to the cross street
			if is_equal_approx(r.position.x, lot.position.x): ends.append(Vector3.LEFT)
			if is_equal_approx(r.end.x, lot.end.x): ends.append(Vector3.RIGHT)
		_building(r, z, side, ends)
		at += w
		if zone in ["campus", "ua"]: at += rng.randf_range(14, 24)
		elif rng.randf() < 0.12 and to - at > 20: at += 5.0


func _building(r: Rect2, zone: String, side: String, ends: Array[Vector3]) -> void:
	map.add_rect(r)
	var floors: int = rng.randi_range(art.floors[zone][0], art.floors[zone][1])
	var up: String = art.upper[zone][rng.randi() % art.upper[zone].size()]
	var shop: String = art.shop[zone][rng.randi() % art.shop[zone].size()]
	var tint := Color.from_hsv(rng.randf(), rng.randf_range(0, 0.18), rng.randf_range(0.85, 1.1))
	if up in ["f_vict", "f_stucco"]: tint = Color(["f4b8a8", "f6dc98", "a8d0d8", "f4f0e8", "c8b0dc", "a8cca0", "ec9c84", "88a8d0", "f0c8d8"][rng.randi() % 9])
	if up == "f_adobe": tint = Color(["f0a890", "f4d8a0", "8cc8c4", "e8e0d0", "e0785a", "c8a0c8", "f0c070"][rng.randi() % 7])
	if art.get("tint", {}).has(up): tint = Color(art.tint[up][rng.randi() % art.tint[up].size()])
	var h := 4.2
	var parapet := 1.0 if floors == 0 else 0.0
	var g := 0.0                                                         # ground height under the building
	if CityMap.hilly:
		g = CityMap.hill(r.get_center())
		var low := g
		for k in [r.position, r.end, Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y)]: low = minf(low, CityMap.hill(k))
		if g - low > 0.05: box(r, low, g - low + 0.15, "curb", Vector2(8, 4), "")
	if parapet > 0: box(r, g + h + 0.15, parapet, "f_metal", Vector2(8, 8), "roof", tint * 0.9)
	_tall = g + 0.15 + h + parapet + floors * 4.0
	# street-facing dressing
	var out: Vector3 = {"N": Vector3.FORWARD, "S": Vector3.BACK, "E": Vector3.RIGHT, "W": Vector3.LEFT}[side]
	var along := Vector3(-out.z, 0, out.x)
	var c := r.get_center()
	var face := Vector3(c.x, g, c.y) + out * (r.size.x if side in "EW" else r.size.y) * 0.5
	var width := r.size.y if side in "EW" else r.size.x
	var free := true                                                     # nothing stands in front of the ground floor
	if art.get("front", {}).has(up) and rng.randf() < 0.85:              # things that stick out of the front: stairs, balconies, awnings
		var kind: Array = art.front[up]
		var id: String = kind[rng.randi() % kind.size()]
		free = HANGING.any(id.begins_with)
		prop(id, Vector3(face.x, 0.15 if not CityMap.hilly else 0.15 + g - CityMap.hill(Vector2(face.x, face.z)), face.z) + out * 0.02, atan2(out.x, out.z))
		if art.get("bump", {}).has(id):                                    # solid ones: metres to the right, metres out, radius
			var b: Array = art.bump[id]
			map.add_circle(Vector2(face.x, face.z) + Vector2(out.z, -out.x) * b[0] + Vector2(out.x, out.z) * b[1], b[2])
	var attic := 0.0
	if art.get("attic", {}).has(up):                                     # one more storey in the roof, set back a little
		box(r.grow(-0.7), g + h + 0.15 + floors * 4.0, 3.4, art.attic[up], Vector2(8, 3.4), "zinc")
		attic = 3.4
	if art.get("top", {}).has(up) and rng.randf() < 0.6:                 # and on the roof: water tanks, gables, chimney pots
		var kind: Array = art.top[up]
		prop(kind[rng.randi() % kind.size()], Vector3(c.x, g - CityMap.hill(c) + h + 0.15 + parapet + floors * 4.0 + attic, c.y), atan2(out.x, out.z))
	if up == "f_vict" and width < 13.0:                                  # bay window and gable
		var top := h + 0.15 + floors * 4.0
		var bay := face + out * 0.55
		var half := Vector3(absf(along.x) * 1.5 + absf(out.x) * 0.55, 0, absf(along.z) * 1.5 + absf(out.z) * 0.55)
		var side_: float = 1.9 * (1.0 if rng.randf() < 0.5 else -1.0)
		bay += along * side_
		box(Rect2(bay.x - half.x, bay.z - half.z, half.x * 2.0, half.z * 2.0), g + h - 0.4, floors * 4.0 + 0.1, up, Vector2(3.4, 4.0), "curb", tint, tint)
		var l := face - along * width * 0.5 + Vector3.UP * top
		var m := face + along * width * 0.5 + Vector3.UP * top
		if (m - l).cross(Vector3.UP).dot(out) < 0: var t := l; l = m; m = t
		var peak := (l + m) * 0.5 + Vector3.UP * 2.8
		quad(l, m, peak, peak, up, Rect2(0, 0.4, 1, 0.3), tint)
		quad(m, m - out * 9.0, peak - out * 9.0, peak, "tileroof#8a8088")
		quad(l - out * 9.0, l, peak, peak - out * 9.0, "tileroof#8a8088")
	if zone in art.neon or (zone not in ["campus", "ua", "vict", "marina"] and rng.randf() < 0.35):
		var id := "sign_%d" % rng.randi_range(art.signs[0], art.signs[1])
		var p := face + along * rng.randf_range(-width * 0.35, width * 0.35) + Vector3.UP * 5.2
		var q := p + out * 2.6
		quad(p, q, q + Vector3.UP * 1.3, p + Vector3.UP * 1.3, id)
		quad(q, p, p + Vector3.UP * 1.3, q + Vector3.UP * 1.3, id)
	var tile: Vector2 = TILE.get(up, Vector2(8, 8))
	var walled: Array[Rect2] = []                                        # parts of the front without a shop or a window, in metres from its lower left corner
	var walled_up: Array[Rect2] = []
	var mural: bool = zone in art.painted and rng.randf() < 0.45 and width >= 16.0
	var picture: int = rng.randi_range(art.murals[0], art.murals[1]) if mural else 0
	if art.get("paint", {}).has(zone):
		if mural and free:
			var wide := _bays(width, 8.0, 15.0)
			walled.append(Rect2(0, 0, wide, h))
			var right := Vector3.UP.cross(out)
			var a := face + right * (wide * 0.5 - width * 0.5 - 7.0) + out * 0.06 + Vector3.UP * 0.15
			_wall(a, a + right * 14.0, 4.1, _mural(face, _dice(face), picture), Vector2(14, 4.1), 3.5)
		walled += _paint(face, out, width, art.paint[zone], free and not mural, zone in art.painted and zone in art.get("narrow", []))
		if floors in [1, 2, 3, 4] and width >= 15.0 and not art.get("attic", {}).has(up) and not art.get("top", {}).has(up): _roof_ad(Vector3(face.x, _tall, face.z), out, art.paint[zone][4])
	if shop in ["s_ware", "s_lane1"]:                                     # a garage door that somebody has been at, or a lane where no two walls are the same
		var right := Vector3.UP.cross(out)
		for bay in floori(width / 8.0):
			var p := face + right * (bay * 8.0 - width * 0.5) + out * 0.02 + Vector3.UP * 0.15
			if shop == "s_lane1": quad(p, p + right * 8.0, p + right * 8.0 + Vector3.UP * h, p + Vector3.UP * h, "s_lane%d" % (1 + _fresh("lane", p, _dice(p), range(14))), Rect2(0, 0, 1, 1))
			elif _dice(p).randf() < 0.6 and not walled.any(func(q: Rect2) -> bool: return q.has_point(Vector2(bay * 8.0 + 2.0, 1.0))): _picture("throw", p + right * 0.55 + Vector3.UP * 0.9, right * 3.1, 1.2, _dice(p))
	var ad := ""
	if zone == "downtown" and floors > 4 and rng.randf() < 0.45 and width > 12.5:
		ad = _ad(face, _dice(face), rng.randi_range(art.get("ads", [0, 3])[0], art.get("ads", [0, 3])[1]))
	elif zone in art.get("boards", []) and floors > 3 and width > 12.5 and _dice(face + out).randf() < 0.3:
		ad = _ad(face, _dice(face), int(art.ads[0]))
	if ad != "":
		var wide := _bays(width, tile.x, 12.5)
		walled_up.append(Rect2(0, 4, wide, 8))
		_billboard(face + Vector3.UP.cross(out) * (wide - width) * 0.5, out, ad)
	var bare := up.replace("f_", "b_")
	if not ResourceLoader.exists("res://assets/textures/%s.png" % bare): bare = "b_concrete"
	var blind := ends.filter(func(end: Vector3) -> bool: return _gable(r, end, _tall))
	_storeys(r, g + 0.15, h, shop, Vector2(8, 4.2), bare, tile, "" if floors > 0 else "roof", tint, tint, blind, out, walled)
	if floors > 0: _storeys(r, g + h + 0.15, floors * 4.0, up, tile, bare, tile, "tileroof" if zone in ["campus", "ua"] else art.get("roof", "roof"), tint, tint * Color(1.05, 0.9, 0.98), blind, out, walled_up)


## The first whole bays of a front that come to at least so many metres, or all of it if next to nothing would be left over.
func _bays(width: float, bay: float, least: float) -> float:
	var wide := ceilf(least / bay) * bay
	return width if width - wide < 4.0 else wide


## box(), for houses: bare wall on the blind sides, and on the walled parts of the front.
func _storeys(r: Rect2, y: float, h: float, id: String, tile: Vector2, bare: String, bare_tile: Vector2, roof: String, col: Color, col_top: Color, blind: Array, out: Vector3, walled: Array[Rect2]) -> void:
	var c := r.get_center()
	for side: Vector3 in [Vector3.BACK, Vector3.RIGHT, Vector3.FORWARD, Vector3.LEFT]:
		var right := Vector3.UP.cross(side)
		var w := absf(right.x) * r.size.x + absf(right.z) * r.size.y
		var a := Vector3(c.x, y, c.y) + side * (r.size.x if side.x != 0.0 else r.size.y) * 0.5 - right * w * 0.5
		if side in blind: _wall(a, a + right * w, h, bare, bare_tile, 8.0, col, col_top)
		elif side != out or walled.is_empty(): _wall(a, a + right * w, h, id, tile, 8.0, col, col_top)
		else:
			var xs := _cuts(w, 8.0, walled.map(func(q: Rect2) -> Array: return [q.position.x, q.end.x]))
			var ys := _cuts(h, 16.0, walled.map(func(q: Rect2) -> Array: return [q.position.y, q.end.y]))
			for i in xs.size() - 1:
				for j in ys.size() - 1:
					var cell := Rect2(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j])
					var is_bare := walled.any(func(q: Rect2) -> bool: return q.has_point(cell.get_center()))
					var t := bare_tile if is_bare else tile
					var p := a + right * cell.position.x + Vector3.UP * cell.position.y
					quad(p, p + right * cell.size.x, p + right * cell.size.x + Vector3.UP * cell.size.y, p + Vector3.UP * cell.size.y, bare if is_bare else id, Rect2(cell.position / t, cell.size / t), col, col_top)
	if roof != "":
		var u := y + h
		quad(Vector3(r.position.x, u, r.end.y), Vector3(r.end.x, u, r.end.y), Vector3(r.end.x, u, r.position.y), Vector3(r.position.x, u, r.position.y), roof, Rect2(Vector2.ZERO, r.size / 6.0))


## Where to cut a length into pieces: at every step, and wherever a walled part starts or ends.
func _cuts(length: float, step: float, edges: Array) -> Array:
	var cuts := [0.0, length]
	for i in range(1, ceili(length / step)): cuts.append(i * step)
	for e in edges: cuts += e.map(func(v: float) -> float: return minf(v, length))
	cuts.sort()
	var kept := [0.0]
	for v: float in cuts: if v > kept[-1] + 0.01: kept.append(v)
	return kept


func _billboard(face: Vector3, out: Vector3, id: String) -> void:
	var a := face + out * 0.4 + Vector3.UP * 9.35 - Vector3.UP.cross(out) * 6.0
	var b := a + Vector3.UP.cross(out) * 12.0
	quad(a, b, b + Vector3.UP * 6, a + Vector3.UP * 6, id)


## Paint and paper roll their own dice, so that a city's houses and lamp posts stay where they are whatever gets stuck on them.
func _dice(at: Vector3) -> RandomNumberGenerator:
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(Vector2i(roundi(at.x), roundi(at.z)))
	return dice


## Which of these pictures to put up here: any, as long as the same one is not already up within REPEAT. If they all are, the one that is furthest off.
## first: the one to take if it can be had, half the time.
func _fresh(kind: String, at: Vector3, dice: RandomNumberGenerator, all: Array, first := -1) -> int:
	var up: Array = hung.get_or_add(kind, [])
	var gap := {}
	for i: int in all: gap[i] = INF
	for one: Array in up:
		if gap.has(one[0]): gap[one[0]] = minf(gap[one[0]], at.distance_to(one[1]))
	var free := all.filter(func(i: int) -> bool: return gap[i] > REPEAT.get(kind, 150.0))
	var luck := dice.randi()
	var pick: int = free[luck % free.size()] if not free.is_empty() else all.reduce(func(a: int, b: int) -> int: return a if gap[a] >= gap[b] else b)
	if first in free and luck >> 16 & 1: pick = first
	up.append([pick, at])
	return pick


## A mural: one of the city's own, or one of the twelve that turn up everywhere.
func _mural(at: Vector3, dice: RandomNumberGenerator, first: int) -> String:
	return "mural_%d" % _fresh("mural", at, dice, range(art.murals[0], art.murals[1] + 1) + range(60, 72), first)


## An advert: the city's own (which) or one of the ten or so everywhere-brands that are running a campaign here.
func _ad(at: Vector3, dice: RandomNumberGenerator, which: int) -> String:
	return "ad_%d" % _fresh("ad", at, dice, [which] + range(10).map(func(k: int) -> int: return 40 + (int(art.murals[0]) / 3 * 7 + k) % 20), which)


## One picture off a sheet. p: its lower left corner. along: its lower edge.
func _picture(kind: String, p: Vector3, along: Vector3, tall: float, dice: RandomNumberGenerator) -> void:
	var k: Array = SHEET[kind]
	var i := _fresh(kind, p, dice, range(k[1]))
	var cell := Vector2(k[5]) / Vector2(k[2])
	var at := Vector2(k[3]) / Vector2(k[2]) + cell * Vector2(i % k[4], i / k[4])
	quad(p, p + along, p + along + Vector3.UP * tall, p + Vector3.UP * tall, k[0], Rect2(at.x, 1.0 - at.y - cell.y, cell.x, cell.y))


## Street art on the front of a building, and the bays of it that are bare wall for that. odds: a painted garage door (each bay), a tag (each bay, on anything),
## big letters (each bay), a wall of posters (each bay), a billboard on the roof (each low building). A front of two bays or more keeps at least one shop.
## small: these houses are too narrow for a mural of the usual size, so half of the bare bays get one that fits
func _paint(face: Vector3, out: Vector3, width: float, odds: Array, bays: bool, small: bool) -> Array[Rect2]:
	var dice := _dice(face)
	var right := Vector3.UP.cross(out)
	var left := face - right * width * 0.5 + Vector3.UP * 0.15
	var put := func(kind: String, x: float, y: float, w: float, tall: float, off: float) -> void: _picture(kind, left + right * x + Vector3.UP * y + out * off, right * w, tall, dice)
	var walled: Array[Rect2] = []
	var count := floori(width / 8.0)
	for bay in count:
		var x := bay * 8.0
		var luck := dice.randf()
		if bays and luck < odds[3] + odds[0] * 0.7 + odds[2] * 0.6 and walled.size() < maxi(1, count - 1):
			walled.append(Rect2(x, 0, 8, 4.2))
			if small and dice.randf() < 0.5:
				var p := left + right * (x + 0.2) + Vector3.UP * 0.2 + out * 0.05
				_wall(p, p + right * 7.6, 2.4, _mural(face, dice, art.murals[0] + dice.randi_range(0, 2)), Vector2(7.6, 2.4), 3.8)
			elif luck < odds[3]: put.call("hoard", x + 0.2, 0.25, 7.6, 2.85, 0.05)
			elif luck < odds[3] + odds[0] * 0.7:
				var p := left + right * (x + 1.3) + out * 0.03
				quad(p, p + right * 5.4, p + right * 5.4 + Vector3.UP * 2.85, p + Vector3.UP * 2.85, "curb", Rect2(0, 0, 0.7, 0.7), Color(0.5, 0.5, 0.52))
				put.call("shutter", x + 1.5, 0.0, 5.0, 2.65, 0.07)
			else: put.call("throw", x + 0.4, 0.5, 7.2, 2.8, 0.05)
		elif dice.randf() < odds[1]: put.call("tag", x + dice.randf_range(0.3, 5.6), dice.randf_range(0.35, 1.1), 2.0, 1.0, 0.08)
	return walled


## A painting over the whole blind side of a house: the city's own, or one of those that turn up everywhere. False if this side has windows instead.
func _gable(r: Rect2, out: Vector3, top: float) -> bool:
	var dice := _dice(Vector3(r.position.x, 0, r.position.y) + out)
	if dice.randf() > 0.6: return false
	var x := r.position.x if out.x < 0 else r.end.x
	var low := 0.4
	if CityMap.hilly: low += maxf(CityMap.hill(Vector2(x, r.position.y)), CityMap.hill(Vector2(x, r.end.y)))
	var size := minf(minf(14.0, r.size.y - 1.0), top - low - 0.3)
	if size < 7.0: return false
	var right := Vector3.UP.cross(out)
	var p := Vector3(x, low, r.get_center().y) + out * 0.06 - right * size * 0.5
	var own := int(art.murals[0]) / 3
	var id := "gable_%d" % _fresh("gable", p, dice, [own] + range(20, 34), own)
	_wall(p, p + right * size, size, id, Vector2(size, size), 5.0)
	return true


## Two adverts back to back on posts, sideways on to the street so that they face whoever is coming.
func _roof_ad(edge: Vector3, out: Vector3, odds: float) -> void:
	var dice := _dice(edge + out)
	if dice.randf() > odds: return
	var local := int(art.get("ads", [0, 3])[0])
	var side := Vector3.UP.cross(out)
	var a := edge - out * 1.0 + Vector3.UP * 1.3
	var b := a - out * 10.0
	for p in [a - out * 1.5, b + out * 1.5]: beam(p + Vector3.DOWN * 1.4, p + Vector3.UP * 5.0, 0.3, "taillight#2a2830")
	for k in [[a, b, side], [b, a, -side]]:
		var u: Vector3 = k[0] + k[2] * 0.18
		var v: Vector3 = k[1] + k[2] * 0.18
		if (v - u).cross(Vector3.UP).dot(k[2]) < 0: var t := u; u = v; v = t
		quad(u, v, v + Vector3.UP * 5.0, u + Vector3.UP * 5.0, _ad(a + k[2], dice, local + dice.randi_range(0, 1)))


## One of a kind. For anything a city has several of use prop(): each of these is drawn on its own, from any distance.
func _landmark(object: String, p: Vector3, footprint: Vector2, scale_ := 1.0, yaw := 0.0) -> void:
	var mi := Psx.part(Psx.model_of(object), object, {}, {}, true)
	mi.position = p + Vector3.UP * CityMap.hill(Vector2(p.x, p.z))
	mi.basis = Basis(Vector3.UP, yaw).scaled(Vector3.ONE * scale_)
	mi.add_to_group("landmark")
	add_child(mi)
	if footprint != Vector2.ZERO: map.add_rect(Rect2(p.x - footprint.x / 2, p.z - footprint.y / 2, footprint.x, footprint.y))


## One side of a block, with a hole in the row of buildings from a to b for something special.
func front_gap(r: Rect2, side: String, a: float, b: float, zone: String) -> void:
	var lot := r.grow(-WALK)
	var from := (lot.position.x if side in "NS" else lot.position.y) + 16.0
	var to := (lot.end.x if side in "NS" else lot.end.y) - 16.0
	if a - from > 7.0: _frontage(lot, side, from, a, 16.0, zone)
	if to - b > 7.0: _frontage(lot, side, b, to, 16.0, zone)


## The block between two streets, by column and row of the grid.
func block_at(i: int, j: int) -> Rect2:
	var cols: Array = CityMap.opt("COLS", CityMap.NS)           # a city whose streets do not all run edge to edge has its grid here
	var rows: Array = CityMap.opt("ROWS", CityMap.EW)
	var w: Array = cols[i]
	var e: Array = cols[i + 1]
	var n: Array = rows[j]
	var s: Array = rows[j + 1]
	return Rect2(w[1] + w[4], n[1] + n[4], e[1] - e[4] - w[1] - w[4], s[1] - s[4] - n[1] - n[4])


## Something beside the off-grid road, facing it. s = metres along it from the edge of town, lat = metres right of centre.
func roadside(object: String, s: float, lat: float, scale_ := 1.0, up := 0.0, turn := 0.0) -> Vector3:
	s += CityMap.line_s[CityMap.rail_i]
	var at := CityMap.line_point(s)
	var d: Vector2 = at[1]
	var p: Vector2 = at[0] + Vector2(-d.y, d.x) * lat
	var face := Vector2(d.y, -d.x) * signf(lat)
	var y: float = terrain.call(p) if absf(lat) > 15.0 else CityMap.rail_height(s) - (absf(lat) - 8.0) / 14.0      # the verge covers the ground beside the road
	var o := Vector3(p.x, y + up, p.y)
	_landmark(object, o, Vector2.ZERO, scale_, atan2(face.x, face.y) + turn)
	return o


## Invisible walls either side of where the mountain road leaves town: past that line it is the only place to be.
func _mouth() -> void:
	if CityMap.rail_i < 0: return
	var p: Vector2 = CityMap.line[CityMap.rail_i]
	var wide := CityMap.ROAD_EDGE + 0.5
	for z in [p.y - wide - 90.0, p.y + wide]: map.add_rect(Rect2(p.x - 9.0, z, 9.5, 90.0))


## Invisible walls round the outside of a town laid out with CityMap.grid(). d = how far past the outer streets, per side.
func edges(d := {}) -> void:
	var far := {"N": 21.0, "E": 21.0, "S": 21.0, "W": 21.0}
	far.merge(d, true)
	var w: float = CityMap.NS[0][1] - CityMap.NS[0][4]
	var e: float = CityMap.NS[-1][1] + CityMap.NS[-1][4] + far.E
	var n: float = CityMap.EW[0][1] - CityMap.EW[0][4] - far.N
	var s: float = CityMap.EW[-1][1] + CityMap.EW[-1][4] + far.S
	var x: float = CityMap.level.RAIL_X
	var first: bool = x > -INF and CityMap.level.RAIL_STREET == 0
	var last: bool = x > -INF and not first
	var nw: float = x - 10.0 if first else w - far.W
	var sw: float = x - 10.0 if last else w - far.W
	map.add_rect(Rect2(nw, n - 8.0, e - nw + 8.0, 8.0))
	map.add_rect(Rect2(sw, s, e - sw + 8.0, 8.0))
	map.add_rect(Rect2(e, n, 8.0, s - n))
	var top: float = n
	var bottom: float = s
	if first:
		top = CityMap.EW[0][1] + CityMap.EW[0][4] + 21.0
		map.add_rect(Rect2(nw, top, w - far.W - nw, 8.0))
	if last:
		bottom = CityMap.EW[-1][1] - CityMap.EW[-1][4] - 21.0
		map.add_rect(Rect2(sw, bottom - 8.0, w - far.W - sw, 8.0))
	map.add_rect(Rect2(w - far.W - 8.0, top, 8.0, bottom - top))


## Open water, or anything else flat and big.
func sea(r: Rect2, y := -4.0, id := "water", tile := 25.0) -> void:
	var nx := ceili(r.size.x / 60.0)
	var nz := ceili(r.size.y / 60.0)
	var q := Vector2(r.size.x / nx, r.size.y / nz)
	for i in nx:
		for j in nz:
			var a := Vector3(r.position.x + i * q.x, y, r.position.y + j * q.y)
			quad(a + Vector3(0, 0, q.y), a + Vector3(q.x, 0, q.y), a + Vector3(q.x, 0, 0), a, id, Rect2(0, 0, roundf(q.x / tile), roundf(q.y / tile)))


## Quay wall from a to b with a railing on top. `out` points at the water.
func quay(a: Vector2, b: Vector2, out: Vector2, rail := "gg_rail#707480", stone := "curb", y := -4.0) -> void:
	if (b - a).cross(out) < 0.0:                             # wall faces are to the right of the way they are drawn
		var t := a
		a = b
		b = t
	var p := Vector3(a.x, 0, a.y)
	var q := Vector3(b.x, 0, b.y)
	var proud := Vector3(out.x, 0, out.y) * 0.04 + Vector3.UP * y                    # a touch in front of the kerb that may be there already
	_wall(p + proud, q + proud, 0.15 - y, stone, Vector2(8, 4), 16.0)
	var o := Vector3(out.x, 0, out.y) * -0.35 + Vector3.UP * 0.15
	var l := a.distance_to(b)
	var n := maxi(1, roundi(l / 16.0))
	for i in n:
		var u := p.lerp(q, float(i) / n) + o
		var v := p.lerp(q, float(i + 1) / n) + o
		var uv := Rect2(0, 0, roundf(l / n / 1.3), 1)
		quad(u, v, v + Vector3.UP * 1.1, u + Vector3.UP * 1.1, rail, uv)
		quad(v, u, u + Vector3.UP * 1.1, v + Vector3.UP * 1.1, rail, uv)
	map.add_rect(Rect2(a, Vector2.ZERO).expand(b).grow_individual(0.5 if out.x >= 0 else 0.0, 0.5 if out.y >= 0 else 0.0, 0.5 if out.x <= 0 else 0.0, 0.5 if out.y <= 0 else 0.0))


## A river along one row of the grid ("river" zones), with a bridge on every north-south street that gets across. west, east = how far
## the water goes; north, south = depth of the banks, if they are not the narrow ones that CityMap.grid() makes.
func river(row: int, west := -1100.0, east := 1100.0, stone := "granite", rail := "gg_rail#707480", north := CityMap.BANK, south := CityMap.BANK) -> void:
	var rows: Array = CityMap.opt("ROWS", CityMap.EW)
	var z0: float = rows[row][1] + rows[row][4] + north
	var z1: float = rows[row + 1][1] - rows[row + 1][4] - south
	sea(Rect2(west, z0, east - west, z1 - z0))
	var at := west
	for s in CityMap.NS.filter(func(k: Array) -> bool: return k[2] < z0 and k[3] > z1) + [["", east, 0, 0, 0.0]]:
		var wide: float = s[4] + 2.6
		quay(Vector2(at, z0), Vector2(s[1] - wide if s[4] > 0.0 else east, z0), Vector2.DOWN, rail, stone)
		quay(Vector2(at, z1), Vector2(s[1] - wide if s[4] > 0.0 else east, z1), Vector2.UP, rail, stone)
		at = s[1] + wide
		if s[4] <= 0.0: continue
		_bridges.append(Rect2(s[1] - wide, z0, wide * 2.0, z1 - z0))
		var n := maxi(2, roundi((z1 - z0) / 30.0))
		for side in [-1.0, 1.0]:
			var x: float = s[1] + side * s[4]
			var o: float = s[1] + side * wide
			box(Rect2(minf(x + side * 0.03, o), z0, 2.57, z1 - z0), -1.3, 1.45, stone, Vector2(8, 4), pave)      # just behind the kerb
			box(Rect2(minf(o, o - side * 0.4), z0, 0.4, z1 - z0), 0.15, 1.0, stone, Vector2(4, 4), "curb")
			map.add_rect(Rect2(minf(o - side * 0.4, o + side * 1.0), z0 - 0.5, 1.4, z1 - z0 + 1.0))
			for i in range(1, n):
				var z := lerpf(z0, z1, float(i) / n)
				box(Rect2(minf(o, o - side * 3.4), z - 1.7, 3.4, 3.4), -4.5, 3.2, stone, Vector2(8, 4), "")
				if i % 2 == 0: prop("StreetLight", Vector3(o - side * 0.8, 0.15, z), PI if side > 0 else 0.0)


## Elevated track over a north-south street, on frames that stand on the kerbs.
func viaduct(x: float, half: float, z0: float, z1: float, beams: Array, y := 7.4, id := "curb", every := 26.0) -> void:
	for b in beams:                                          # [offset, width, height]
		box(Rect2(x + b[0] - b[1] / 2.0, z0, b[1], z1 - z0), y, b[2], id, Vector2(8, 4), id)
		var n := int((z1 - z0) / 12.0)
		for i in n:
			var z := lerpf(z0, z1, float(i) / n)
			var e := lerpf(z0, z1, float(i + 1) / n)
			quad(Vector3(x + b[0] - b[1] / 2, y, z), Vector3(x + b[0] + b[1] / 2, y, z), Vector3(x + b[0] + b[1] / 2, y, e), Vector3(x + b[0] - b[1] / 2, y, e), id, Rect2(0, 0, 1, 3), Color(0.5, 0.48, 0.6))
	var z := z0 + every / 2.0
	while z < z1:
		if CityMap.EW.all(func(s: Array) -> bool: return absf(z - s[1]) > s[4] + 5.0):
			for side in [-1.0, 1.0]:
				var c: float = x + side * (half + 0.55)
				var g := CityMap.hill(Vector2(c, z))
				box(Rect2(c - 0.45, z - 0.45, 0.9, 0.9), g, y - 0.8 - g, id, Vector2(4, 4), "")
				map.add_rect(Rect2(c - 0.45, z - 0.45, 0.9, 0.9))
			box(Rect2(x - half - 1.5, z - 0.7, half * 2.0 + 3.0, 1.4), y - 0.8, 0.8, id, Vector2(8, 4), id)
			quad(Vector3(x - half - 1.5, y - 0.8, z - 0.7), Vector3(x + half + 1.5, y - 0.8, z - 0.7), Vector3(x + half + 1.5, y - 0.8, z + 0.7), Vector3(x - half - 1.5, y - 0.8, z + 0.7), id, Rect2(0, 0, 4, 0.4), Color(0.5, 0.48, 0.6))
		z += every


## Something that goes back and forth for ever: a train, a ferry, a gondola.
func glide(object: String, a: Vector3, b: Vector3, seconds: float, wait := 3.0, turn := false) -> void:
	var mi := Psx.part(Psx.model_of(object), object)
	mi.name = object
	mi.set_meta("glide", [a, b])
	mi.position = a
	mi.rotation.y = atan2(a.x - b.x, a.z - b.z)
	add_child(mi)
	if not is_inside_tree(): return
	var there := mi.rotation.y
	var tw := mi.create_tween().set_loops()
	tw.tween_property(mi, "position", b, seconds).from(a)
	tw.tween_interval(wait)
	if turn: tw.tween_property(mi, "rotation:y", there + PI, 0.01)
	tw.tween_property(mi, "position", a, seconds).from(b)
	tw.tween_interval(wait)
	if turn: tw.tween_property(mi, "rotation:y", there, 0.01)


## Rows of plain buildings beyond the edge of town, so there is a city behind the city. ids = facades.
func backdrop(r: Rect2, ids: Array, low: float, high: float, gap := 46.0, y := 0.0) -> void:
	_slab(r, y - 0.5, "asphalt", 8.0, 60.0)
	for i in int(r.size.x / gap):
		for j in int(r.size.y / gap):
			if rng.randf() < 0.12: continue
			var w := Vector2(rng.randf_range(0.55, 0.85), rng.randf_range(0.55, 0.85)) * gap
			var p := r.position + Vector2(i + 0.5, j + 0.5) * gap + Vector2(rng.randf_range(-4, 4), rng.randf_range(-4, 4))
			var id: String = ids[rng.randi() % ids.size()]
			var tone := Color(1, 1, 1) * rng.randf_range(0.75, 1.0)
			tower(Rect2(p - w / 2.0, w), CityMap.hill(p) - 3.0 + y, lerpf(low, high, pow(rng.randf(), 1.8)) + 3.0, id, tone)


func tower(r: Rect2, y: float, h: float, id: String, col := Color.WHITE) -> void:
	var t: Vector2 = TILE.get(id, Vector2(8, 8))
	var k := [Vector3(r.position.x, y, r.end.y), Vector3(r.end.x, y, r.end.y), Vector3(r.end.x, y, r.position.y), Vector3(r.position.x, y, r.position.y)]
	for i in 4: _wall(k[i], k[(i + 1) % 4], h, id, t, 30.0, col)
	var u := Vector3.UP * h
	quad(k[0] + u, k[1] + u, k[2] + u, k[3] + u, "roof", Rect2(0, 0, r.size.x / 6.0, r.size.y / 6.0), col)


## Trees (or anything) in a line, keeping off the streets that cross it.
func avenue(object: String, a: Vector2, b: Vector2, gap: float, radius := 0.4, scale_ := 1.0, turn := INF) -> void:
	var n := int(a.distance_to(b) / gap)
	for i in n + 1:
		var p := a.lerp(b, float(i) / maxi(1, n))
		if CityMap.on_road(p) or CityMap.on_road(p + Vector2(2, 0)) or CityMap.on_road(p - Vector2(2, 0)) or CityMap.on_road(p + Vector2(0, 2)) or CityMap.on_road(p - Vector2(0, 2)): continue
		prop(object, Vector3(p.x, 0.15, p.y), rng.randf() * TAU if turn == INF else turn, radius, scale_)


## Elevated interstate running north-south over the street grid.
func highway(x: float, z0: float, length: float) -> void:
	var r := Rect2(x - 11, z0, 22, length)
	box(r, 7.2, 1.3, "curb", Vector2(8, 1.3), "asphalt")
	for i in int(length / 12.0):                                                         # underside + neon edge
		var z := r.position.y + i * 12.0
		quad(Vector3(x - 11, 7.2, z), Vector3(x + 11, 7.2, z), Vector3(x + 11, 7.2, z + 12), Vector3(x - 11, 7.2, z + 12), "sidewalk", Rect2(0, 0, 5, 3), Color(0.5, 0.45, 0.6))
	box(Rect2(x - 11.3, z0, 0.3, length), 8.5, 0.25, "headlight#38e8ff", Vector2(8, 8))
	box(Rect2(x + 11, z0, 0.3, length), 8.5, 0.25, "headlight#ff5ac8", Vector2(8, 8))
	for z in range(int(z0) + 40, int(z0 + length) - 90, 25):
		var clear := true
		for s in CityMap.EW: clear = clear and absf(z - s[1]) > s[4] + 5.0
		if clear:
			box(Rect2(x - 1.1, z - 1.1, 2.2, 2.2), 0, 7.2, "column", Vector2(4, 4), "")
			map.add_rect(Rect2(x - 1.1, z - 1.1, 2.2, 2.2))


# ---------------------------------------------------------------- dressing
func _street_props() -> void:
	for ns in [true, false]:
		var list: Array = CityMap.NS if ns else CityMap.EW
		for i in list.size():
			var s: Array = list[i]
			if s[0] == "MALL": continue
			var cr := _crossings(ns, i)
			var t: float = s[2] + 26.0
			var side := 1.0
			while t < minf(s[3], CityMap.opt("LIT", 262.0)) - 12.0:
				var clear := true
				for c in cr: clear = clear and absf(t - c[0]) > c[1] + 7.0
				if clear:
					var off: float = side * (s[4] + 0.7)
					var p := Vector3(s[1] + off, 0.15, t) if ns else Vector3(t, 0.15, s[1] + off)
					var yaw := (PI if side > 0 else 0.0) if ns else (PI / 2 if side > 0 else -PI / 2)
					prop("StreetLight", p, yaw, 0.16)
					var pool := Vector3(p.x, 0.05, p.z) - (Vector3(side * 2.5, 0, 0) if ns else Vector3(0, 0, side * 2.5))
					var n := 4 if CityMap.hilly else 1
					var w := 10.0 / n
					for k in n * n:
						var o := pool + Vector3(k % n * w - 5.0, 0, k / n * w - 5.0)
						drape(o + Vector3(0, 0, w), o + Vector3(w, 0, w), o + Vector3(w, 0, 0), o, "@pool", Rect2(float(k % n) / n, 1.0 - (k / n + 1.0) / n, 1.0 / n, 1.0 / n))
					var q := p + (Vector3(side * 0.4, 0, 7) if ns else Vector3(7, 0, side * 0.4))
					var roll := rng.randf()
					if roll < 0.18: prop("Trash", q, 0, 0.36)
					elif roll < 0.34: prop("Scooter", q, rng.randf() * TAU, 0.35)
					elif roll < 0.60:
						var kind: String = CityMap.level.TREES[rng.randi() % CityMap.level.TREES.size()]
						var turn := rng.randf() * TAU
						if not _bridges.any(func(b: Rect2) -> bool: return b.has_point(Vector2(q.x, q.z))):      # too wide for the footway of a bridge
							prop(kind, q + (Vector3(side * 0.9, 0, 0) if ns else Vector3(0, 0, side * 0.9)), turn, 0.4, 0.8)
				side = -side
				t += 15.0
	for n in CityMap.NS:                                                 # signals on the far right of each approach
		for e in CityMap.EW:
			if n[0] == "MALL" or e[0] == "MALL" or e[1] < n[2] - 1 or e[1] > n[3] + 1 or n[1] < e[2] - 1 or n[1] > e[3] + 1: continue
			for k in 4:
				var a := k * PI / 2
				var f := Vector3(-sin(a), 0, -cos(a))
				var rt := Vector3(cos(a), 0, -sin(a))
				var is_ns := absf(f.z) > 0.5
				var p: Vector3 = Vector3(n[1], 0.15, e[1]) + f * ((e[4] if is_ns else n[4]) + 0.9) + rt * ((n[4] if is_ns else e[4]) + 0.9)
				prop("SignalPole", p, a + PI, 0.18)
				for x in [2.4, 4.4]:                                     # lamp faces oncoming traffic
					var c: Vector3 = p - rt * x + Vector3.UP * 5.1 - f * 0.19
					c.y += CityMap.hill(Vector2(p.x, p.z))
					quad(c - rt * 0.17 - Vector3.UP * 0.4, c + rt * 0.17 - Vector3.UP * 0.4, c + rt * 0.17 + Vector3.UP * 0.4, c - rt * 0.17 + Vector3.UP * 0.4, "@lamp_ns" if is_ns else "@lamp_ew")


## Two posts and a board across the route. Base height comes from p.y, so it works on the mountain road too.
func _gantry(p: Vector3, f: Vector3, half: float, id := "gate_board", back := "gate_board") -> void:
	var rt := Vector3(-f.z, 0, f.x)
	for s in [-1.0, 1.0]:
		var c: Vector3 = p + rt * s * (half + 0.5)
		box(Rect2(c.x - 0.2, c.z - 0.2, 0.4, 0.4), p.y - 0.4, 8.4, "gate_post", Vector2(0.4, 8.4))
		map.add_circle(Vector2(c.x, c.z), 0.25)
	var up := Vector3.UP
	var a := p - rt * (half + 0.4) + up * 5.6
	var b := p + rt * (half + 0.4) + up * 5.6
	quad(a, b, b + up * 2.0, a + up * 2.0, id)
	quad(b, a, a + up * 2.0, b + up * 2.0, back)


func _sign(p: Vector3, f: Vector3, id: String) -> void:
	var rt := Vector3(-f.z, 0, f.x) * 3.0
	quad(p - rt + Vector3.UP * 7.7, p + rt + Vector3.UP * 7.7, p + rt + Vector3.UP * 9.2, p - rt + Vector3.UP * 9.2, id)


## Lights for one gate, see gate.gdshader for the parts.
class Lights:
	var st := SurfaceTool.new()

	func _init() -> void:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)

	## Corners as in quad(). hue: at its left and right end.
	func add(q: Array, part: int, uv: Rect2, hue := Vector2.ZERO) -> void:
		for k in [0, 2, 1, 0, 3, 2]:
			var far := int(k in [1, 2])
			st.set_uv(uv.position + uv.size * Vector2(far, int(k > 1)))
			st.set_uv2(Vector2(part, hue[far]))
			st.add_vertex(q[k])

	## w wide and h high around c.
	func panel(c: Vector3, rt: Vector3, w: float, h: float, part: int, uv: Rect2, hue := Vector2.ZERO) -> void:
		var x := rt * w * 0.5
		var y := Vector3.UP * h * 0.5
		add([c - x - y, c + x - y, c + x + y, c - x + y], part, uv, hue)

	func hang(on: Node3D) -> void:
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = Psx.gate()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 270.0
		on.add_child(mi)


## A checkpoint: the street it leads onto, and which way that is.
func _checkpoint(gate: int) -> void:
	var v3 := func(q: Vector2) -> Vector3: return Vector3(q.x, CityMap.height(q), q.y)
	var d := CityMap.leg_dir(gate)
	var at: Vector2 = CityMap.ROUTE[gate] - d * 21.0
	var half: float = CityMap.LEG_HALF[gate - 1]
	while CityMap.on_road(at + d.orthogonal() * (half + 0.5)): half += 1.0      # the street can be wider here than where the leg began
	var p: Vector3 = v3.call(at)
	var f := Vector3(d.x, 0, d.y)
	var rt := Vector3(-f.z, 0, f.x)
	_gantry(p, f, half)
	_sign(p, f, "street_%d" % CityMap.LEG_SIGNS[gate])
	var lit := Lights.new()
	var up := Vector3.UP
	var turn := CityMap.turn(gate)
	var hue := Vector2(0.0, 0.10) + Vector2.ONE * gate * 0.21
	var face := p + up * 6.6 - f * 0.05
	lit.panel(face, rt, minf(half * 2.0, 17.0), 1.8, 1 if turn == 0 else 0, Rect2(0, 0, 5, 1) if turn >= 0 else Rect2(5, 0, -5, 1), hue)
	for s in [-1.0, 1.0]:
		lit.panel(face + up * s * 0.96, rt, half * 2.0, 0.10, 3, Rect2(0, 0, roundf(half * 2.0), 1), Vector2.ONE * hue.x)
	for i in 4: for k in 4:                                           # a little of it on the street, 8 m long
		var o := func(x: int, y: int) -> Vector3: return v3.call(at + Vector2(-d.y, d.x) * (x / 2.0 - 1.0) * half + d * (y - 2.0) * 2.0) + up * 0.05
		lit.add([o.call(k, i), o.call(k + 1, i), o.call(k + 1, i + 1), o.call(k, i + 1)], 2, Rect2(k / 2.0 - 1.0, i / 2.0 - 1.0, 0.5, 0.5), hue)
	if turn != 0:
		var e := CityMap.leg_dir(gate + 1)
		for k in 3:                                                      # and on the outside of the corner
			var c: Vector2 = CityMap.ROUTE[gate] + d * 11.5 + e * (k * 3.4 - 3.4)
			if CityMap.on_road(c): continue
			var o: Vector3 = v3.call(c) + up * 1.7
			quad(o - rt * 1.5 - up * 0.8, o + rt * 1.5 - up * 0.8, o + rt * 1.5 + up * 0.8, o - rt * 1.5 + up * 0.8, "gate_board", Rect2(k * 0.25, 0, 0.1875, 1))
			lit.panel(o - f * 0.05, rt, 2.8, 1.4, 0, Rect2(k, 0, 1, 1) if turn > 0 else Rect2(k + 1, 0, -1, 1), hue)
	lit.hang(self)


## Where it begins: three lights out of old traffic lights, see Race._lamps.
func _start_line() -> void:
	var d := CityMap.leg_dir(1)
	var at: Vector2 = CityMap.ROUTE[0] + d * 18.0                       # far enough out that you see it from the grid
	var p := Vector3(at.x, CityMap.height(at), at.y)
	var f := Vector3(d.x, 0, d.y)
	var rt := Vector3(-f.z, 0, f.x)
	var half: float = CityMap.LEG_HALF[0]
	_gantry(p, f, half, "gate_start")
	var lit := Lights.new()
	var face := p + Vector3.UP * 6.6 - f * 0.05
	for k in 3: lit.panel(face + rt * (k - 1) * 1.75, rt, 1.5, 1.5, 4, Rect2(-1, -1, 2, 2), Vector2.ONE * k)
	for s in [-1.0, 1.0]: lit.panel(face + Vector3.UP * s * 0.96, rt, half * 2.0, 0.10, 3, Rect2(0, 0, roundf(half * 2.0), 1), Vector2.ONE * 0.13)
	lit.hang(self)


## Where it ends. Readable from behind as well: that is where you stop.
func _finish_line() -> void:
	var d := CityMap.leg_dir(CityMap.FINISH)
	var at: Vector2 = CityMap.ROUTE[CityMap.FINISH]
	var end := Vector3(at.x, CityMap.height(at), at.y)
	var f := Vector3(d.x, 0, d.y)
	var r := Vector3(-f.z, 0, f.x)
	_gantry(end, f, 8.0, "gate_finish", "gate_finish")
	var lit := Lights.new()
	for way in [-1.0, 1.0]:
		var face: Vector3 = end + Vector3.UP * 6.6 + f * way * 0.05
		for s in [-1.0, 1.0]: lit.panel(face + r * s * 5.4, r, 4.8, 1.8, 5, Rect2(0, 0, 8, 3))
	lit.hang(self)
	for k in 4:
		var a := end + r * (k * 4.0 - 8.0) + Vector3.UP * 0.05
		quad(a - f * 1.5, a + r * 4.0 - f * 1.5, a + r * 4.0 + f * 1.5, a + f * 1.5, "checker_road", Rect2(k * 0.25, 0, 0.25, 1))


func _route_markers() -> void:
	var v3 := func(p: Vector2) -> Vector3: return Vector3(p.x, CityMap.height(p), p.y)
	for i in range(1, CityMap.FINISH):
		if CityMap.LEG_NAMES[i] != CityMap.LEG_NAMES[i - 1]:
			_checkpoint(i)
			continue
		var turn := CityMap.turn(i)
		if turn == 0: continue
		var d := CityMap.leg_dir(i)
		var e := CityMap.leg_dir(i + 1)
		var rt := Vector3(-d.y, 0, d.x)
		for k in 3:                                                      # a plain bend: road signs on the outside of it
			var o: Vector3 = v3.call(CityMap.ROUTE[i] + (d - e).normalized() * 7.5 + (d + e).normalized() * (k - 1) * 4.5)
			quad(o - rt * 1.5 + Vector3.UP * 1.0, o + rt * 1.5 + Vector3.UP * 1.0, o + rt * 1.5 + Vector3.UP * 2.4, o - rt * 1.5 + Vector3.UP * 2.4, "arrows", Rect2(1, 0, -1, 1) if turn < 0 else Rect2(0, 0, 1, 1))
	_start_line()
	_finish_line()


# ---------------------------------------------------------------- off-grid mountain road
func _tuft(soil: String, at: Vector3, dice: RandomNumberGenerator) -> void:
	var a := dice.randf() * PI
	var size := dice.randf_range(0.7, 1.3)
	for k in 2:
		var w := Vector3(cos(a + k * PI / 2), 0, sin(a + k * PI / 2)) * size * 0.75
		for s in [w, -w]:
			quad(at - s, at + s, at + s + Vector3.UP * size, at - s + Vector3.UP * size, "tuft_" + soil, Rect2(0, 0, 1, 1), Color(0.8, 0.8, 0.8), Color.WHITE)


## Road, shoulders and terrain along the part of the racing line that leaves the grid.
## soil / steep = ground textures (tools/nature_tex.py); land(s, point) = 1 on dry land, 0 where the ground drops into the sea; plants = [prop, weight] ...
func mountain_road(areas: Array, peaks: float, soil: String, steep: String, plants: Array, count: int, cliff := 6.0, land := func(_s: float, _p: Vector2) -> float: return 1.0) -> void:
	var n := CityMap.line.size()
	var edge := func(i: int, lat: float, dy: float) -> Vector3:
		var t := (CityMap.line[mini(i + 1, n - 1)] - CityMap.line[i - 1]).normalized()
		var p := CityMap.line[i] + Vector2(-t.y, t.x) * lat
		return Vector3(p.x, CityMap.rail_height(CityMap.line_s[i]) + dy, p.y)
	for i in range(CityMap.rail_i, n - 1):
		var v0 := CityMap.line_s[i] / 16.0
		var v1 := CityMap.line_s[i + 1] / 16.0
		var side := Rect2(0, v0 * 1.25, 1, (v1 - v0) * 1.25)
		for k in 4:
			var a := k * 4.0 - 8.0
			quad(edge.call(i, a, 0.0), edge.call(i, a + 4.0, 0.0), edge.call(i + 1, a + 4.0, 0.0), edge.call(i + 1, a, 0.0), CityMap.opt("ROADS", {}).get("RAIL", "road"), Rect2(k * 0.25, v0, 0.25, v1 - v0))
		if CityMap.line_s[i + 1] > CityMap.bridge_s: continue            # the level builds its own bridge deck
		quad(edge.call(i, 8.0, 0.0), edge.call(i, 15.0, -0.5), edge.call(i + 1, 15.0, -0.5), edge.call(i + 1, 8.0, 0.0), soil + "_edge", side)
		quad(edge.call(i, -15.0, -0.5), edge.call(i, -8.0, 0.0), edge.call(i + 1, -8.0, 0.0), edge.call(i + 1, -15.0, -0.5), soil + "_edge", Rect2(1, side.position.y, -1, side.size.y))
		var turn := (CityMap.line[i] - CityMap.line[i - 1]).angle_to(CityMap.line[i + 1] - CityMap.line[i])
		if absf(turn) > 0.05:                                            # guardrail on the outside of bends
			var o := -13.6 * signf(turn)
			var a: Vector3 = edge.call(i, o, 0.1)
			var b: Vector3 = edge.call(i + 1, o, 0.1)
			quad(a, b, b + Vector3.UP * 0.7, a + Vector3.UP * 0.7, "metal", Rect2(0, 0, 2, 1))
			quad(b, a, a + Vector3.UP * 0.7, b + Vector3.UP * 0.7, "metal", Rect2(0, 0, 2, 1))
	var ridge := FastNoiseLite.new()
	ridge.seed = 7
	ridge.frequency = 0.011
	ridge.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	ridge.fractal_octaves = 3
	var fin := CityMap.gate_line_s
	var ground := func(p: Vector2) -> float:
		var best := INF
		var s := 0.0
		for i in range(CityMap.rail_i, n, 3):
			var d := CityMap.line[i].distance_squared_to(p)
			if d < best:
				best = d
				s = CityMap.line_s[i]
		var d := sqrt(best)
		var open := 1.0 if CityMap.bridge_s < INF else 1.0 - 0.92 * smoothstep(fin - 30.0, fin + 90.0, s)          # canyon opens onto the valley past the finish
		var town := smoothstep(CityMap.line_s[CityMap.rail_i], CityMap.line_s[CityMap.rail_i] + 170.0, s)
		var h := CityMap.rail_height(s) - 0.7 - 1.3 * (1.0 - smoothstep(9.0, 21.0, d))      # well clear of the underside of the road
		h += open * town * (maxf(0.0, d - 17.0) * CityMap.opt("RISE", 0.30) + (0.5 + 0.5 * ridge.get_noise_2dv(p)) * peaks * smoothstep(16.0, 90.0, d))
		return lerpf(-14.0, h, land.call(s, p))
	terrain = ground
	var wild := RandomNumberGenerator.new()                              # its own dice: what grows by the road moves nothing else
	wild.seed = 5
	for i in range(CityMap.rail_i + 4, n - 2):
		if CityMap.line_s[i + 1] > CityMap.bridge_s: break
		for k in roundi((CityMap.line_s[i + 1] - CityMap.line_s[i]) * wild.randf_range(0.0, 0.32)):
			var lat := 9.0 + 6.0 * sqrt(wild.randf())
			_tuft(soil, edge.call(i, lat if wild.randf() < 0.5 else -lat, (8.0 - lat) / 14.0), wild)
	var cell := 12.0
	for area: Rect2 in areas:
		var nx := int(area.size.x / cell)
		var nz := int(area.size.y / cell)
		var hs := PackedFloat32Array()
		for j in nz + 1:
			for i in nx + 1: hs.append(ground.call(area.position + Vector2(i, j) * cell))
		for j in nz:
			for i in nx:
				var q := area.position + Vector2(i, j) * cell
				var h := [hs[(j + 1) * (nx + 1) + i], hs[(j + 1) * (nx + 1) + i + 1], hs[j * (nx + 1) + i + 1], hs[j * (nx + 1) + i]]
				if h.max() < -6.0: continue                              # sea bed
				var c := Color(1, 1, 1) * rng.randf_range(0.88, 1.05)
				quad(Vector3(q.x, h[0], q.y + cell), Vector3(q.x + cell, h[1], q.y + cell), Vector3(q.x + cell, h[2], q.y), Vector3(q.x, h[3], q.y), steep if h.max() - h.min() > cliff * 1.25 else soil + "_mix" if h.max() - h.min() > cliff * 0.8 else soil, Rect2(0, 0, 1, 1), c)
				if h.max() - h.min() > cliff * 1.25 or absf(CityMap.rail_at(q + Vector2(6, 6)).y) > 60.0: continue
				for k in wild.randi_range(0, 4):
					var f := Vector2(wild.randf(), wild.randf())
					var p := q + f * cell
					if absf(CityMap.rail_at(p).y) < 16.0: continue
					var y: float = h[3] + (h[2] - h[3]) * f.x + (h[1] - h[2]) * f.y if f.x > f.y else h[3] + (h[1] - h[0]) * f.x + (h[0] - h[3]) * f.y
					if y > -1.0: _tuft(soil, Vector3(p.x, y, p.y), wild)
	for k in count:                                                      # forest, of trees or of saguaros
		var i := rng.randi_range(CityMap.rail_i + 6, n - 2)
		var lat := rng.randf_range(15.5, 85.0) * (1.0 if rng.randf() < 0.5 else -1.0)
		var e: Vector3 = edge.call(i, lat, 0.0)
		var p := Vector2(e.x, e.z)
		if not areas.any(func(r: Rect2) -> bool: return r.grow(-cell).has_point(p)) or absf(CityMap.rail_at(p).y) < 15.0 or land.call(CityMap.line_s[i], p) < 0.9: continue
		var roll := rng.randf()
		for w in plants:
			roll -= w[1]
			if roll < 0.0:
				prop(w[0], Vector3(p.x, ground.call(p) - 0.25, p.y), rng.randf() * TAU, 0.0, rng.randf_range(0.8, 1.35))
				break
