class_name CityMap
## The current level's street grid, race route and 2D collision. +X east, +Z south, metres.
## City streets are axis-aligned, so collision is circles and rects in a hash grid. West of RAIL_X a level may leave
## the grid: there the road simply follows the racing line, with its own elevation ("rail" below).

const LEVELS := ["austin", "tucson", "sf", "montreal", "seattle", "tokyo", "barcelona", "london", "milan", "bogota", "melbourne", "jakarta", "cdmx", "paris", "nyc", "warsaw", "lisbon", "pittsburgh", "kigali", "seoul", "hongkong", "valparaiso", "la", "rome"]         # scripts/level_<name>.gd
const GATE_RADIUS := 26.0
const ROAD_EDGE := 13.0                      # how far off the mountain road's centre you can get
const BRIDGE_EDGE := 9.0                     # ...and on a bridge, where there is a railing
const BANK := 7.0                            # quayside between a riverside street and the water
const FLAT := 12.0                           # hilly streets level out this far either side of a cross street

static var level: GDScript
static var city := ""                 # the one that is loaded, as in LEVELS
static var NS: Array
static var EW: Array
static var ROUTE: Array[Vector2] = []
static var LEG_NAMES: Array
static var LEG_SIGNS: Array
static var LEG_HALF: Array
static var FINISH := 0

static var line := PackedVector2Array()      # rounded racing line, one point every ~4 m
static var line_s := PackedFloat32Array()    # distance along it
static var gate_s := PackedFloat32Array()    # distance along the straight route at each ROUTE point

static var gate_line_s := 0.0                # distance along the racing line at the finish
static var rail_i := -1                      # first racing-line index of the off-grid road, or -1
static var _rail_hash := {}
static var bridge_s := INF                   # the off-grid road is a bridge from here on
static var hilly := false
static var side := 1.0                       # which side of the road traffic keeps to: 1 right, -1 left

const CELL := 16.0
var _hash := {}


static func info(i: int) -> GDScript:
	return load("res://scripts/level_%s.gd" % LEVELS[i])


## What the riding is like: "FLAT", "ROLLING" (up to about one in ten) or "HILLY".
static func terrain(i: int) -> String:
	return info(i).get_script_constant_map().get("TERRAIN", "FLAT")


## A constant that only some cities have.
static func opt(key: String, otherwise: Variant) -> Variant:
	return level.get_script_constant_map().get(key, otherwise)


## City blocks between streets that all run edge to edge, plus a ring of blocks round the outside for the far side of the outer streets.
## zones: "column,row" -> zone or [zone, sides with buildings]; "*" is the default; "N" "E" "S" "W" describe the ring, as a zone or as
## pieces [from, to, zone, sides]. "river" leaves only the quays along the north and south of a block, "none" leaves nothing. ring = how deep each side is. A road out of town (rail_x) leaves westward along the first or last EW street.
static func grid(ns: Array, ew: Array, zones: Dictionary, ring := {}, rail_x := -INF, rail_row := 0) -> Array:
	var out := []
	var spec := func(key: String, sides: String) -> Array:
		var z: Variant = zones.get(key, zones["*"])
		return [z, sides] if z is String else z
	for i in ns.size() - 1:
		for j in ew.size() - 1:
			var z: Array = spec.call("%d,%d" % [i, j], "NESW")
			var r := [ns[i][1] + ns[i][4], ns[i + 1][1] - ns[i + 1][4], ew[j][1] + ew[j][4], ew[j + 1][1] - ew[j + 1][4], z[0], z[1]]
			match z[0]:
				"none": pass
				"river":
					out.append([r[0], r[1], r[2], r[2] + BANK, "plaza", ""])
					out.append([r[0], r[1], r[3] - BANK, r[3], "plaza", ""])
				_: out.append(r)
	var w: float = ns[0][1] - ns[0][4]
	var e: float = ns[-1][1] + ns[-1][4]
	var n: float = ew[0][1] - ew[0][4]
	var s: float = ew[-1][1] + ew[-1][4]
	var d := {"N": 54.0, "E": 54.0, "S": 54.0, "W": 54.0}
	d.merge(ring, true)
	var railed := rail_x > -INF
	var west: float = rail_x if railed else w - d.W
	var north: float = w - d.W
	var south: float = w - d.W
	var top: float = n                                             # the west side stops at the road out of town, which has blocks of its own
	var bottom: float = s
	if railed and rail_row == 0:
		north = west
		top = ew[0][1] + ew[0][4]
		out.append([west, w, top, top + 54.0] + (zones["WR"] if zones.has("WR") else [spec.call("W", "")[0], "N"]))
		top += 54.0
	elif railed:
		south = west
		bottom = ew[-1][1] - ew[-1][4]
		out.append([west, w, bottom - 54.0, bottom] + (zones["WR"] if zones.has("WR") else [spec.call("W", "")[0], "S"]))
		bottom -= 54.0
	for k in ["N", "S", "E", "W"]:
		var a: float = {"N": north, "S": south, "E": n, "W": top}[k]
		var b: float = {"N": e + d.E, "S": e + d.E, "E": s, "W": bottom}[k]
		var z: Variant = zones.get(k, zones["*"])
		for piece in (z if z is Array else [[a, b, z, {"N": "S", "S": "N", "E": "W", "W": "E"}[k]]]):
			var f := maxf(a, piece[0])
			var t := minf(b, piece[1])
			if t - f < 1.0 or piece[2] == "none": continue
			match k:
				"N": out.append([f, t, n - d.N, n, piece[2], piece[3]])
				"S": out.append([f, t, s, s + d.S, piece[2], piece[3]])
				"E": out.append([e, e + d.E, f, t, piece[2], piece[3]])
				"W": out.append([w - d.W, w, f, t, piece[2], piece[3]])
	return out


static func load_level(i: int) -> void:
	hilly = not info(i).HILLS.is_empty()          # every time: the menu levels the ground under its workshop
	if level == info(i):
		return
	level = info(i)
	city = LEVELS[i]
	NS = level.NS
	EW = level.EW
	ROUTE.assign(level.ROUTE)
	LEG_NAMES = level.LEG_NAMES
	LEG_SIGNS = level.LEG_SIGNS
	LEG_HALF = level.LEG_HALF
	FINISH = ROUTE.size() - 1
	line.clear()
	line_s.clear()
	gate_s.clear()
	_rail_hash.clear()
	rail_i = -1
	bridge_s = INF
	side = -1.0 if opt("LEFT", false) else 1.0
	gate_s.append(0.0)
	for k in range(1, ROUTE.size()):
		gate_s.append(gate_s[k - 1] + ROUTE[k].distance_to(ROUTE[k - 1]))
	var raw := PackedVector2Array([ROUTE[0]])
	for k in range(1, ROUTE.size() - 1):
		if raw[-1].x > level.RAIL_X and ROUTE[k].x < level.RAIL_X:
			raw.append(Vector2(level.RAIL_X, ROUTE[k].y))
		var a: Vector2 = ROUTE[k] + (ROUTE[k - 1] - ROUTE[k]).normalized() * 17.0
		var b: Vector2 = ROUTE[k] + (ROUTE[k + 1] - ROUTE[k]).normalized() * 17.0
		for j in 7:
			var t := j / 6.0
			raw.append(a.lerp(ROUTE[k], t).lerp(ROUTE[k].lerp(b, t), t))
	raw.append(ROUTE[FINISH])
	raw.append(ROUTE[FINISH] + leg_dir(FINISH) * level.RUNOUT)
	line.append(raw[0])
	line_s.append(0.0)
	for k in range(1, raw.size()):
		var n := maxi(1, int(raw[k].distance_to(raw[k - 1]) / 4.0))
		for j in range(1, n + 1):
			var p := raw[k - 1].lerp(raw[k], float(j) / n)
			line_s.append(line_s[-1] + p.distance_to(line[-1]))
			line.append(p)
		if k == raw.size() - 2: gate_line_s = line_s[-1]
		if rail_i < 0 and raw[k].x == level.RAIL_X: rail_i = line.size() - 1
	if rail_i >= 0:
		for k in range(rail_i, line.size()):
			var c := Vector2i((line[k] / 32.0).floor())
			if not _rail_hash.has(c): _rail_hash[c] = []
			_rail_hash[c].append(k)
	if level.BRIDGE > 0: bridge_s = rail_at(ROUTE[level.BRIDGE]).x


# ---------------------------------------------------------------- off-grid road
static func on_rail(p: Vector2) -> bool:
	return rail_i >= 0 and p.x < level.RAIL_X


## x = distance along the racing line, y = metres right of centre. Only meaningful on the off-grid road.
static func rail_at(p: Vector2) -> Vector2:
	var c := Vector2i((p / 32.0).floor())
	var best := INF
	var at := -1
	for x in range(c.x - 1, c.x + 2):
		for y in range(c.y - 1, c.y + 2):
			for k in _rail_hash.get(Vector2i(x, y), []):
				var d := line[k].distance_squared_to(p)
				if d < best:
					best = d
					at = k
	if at < 0:
		return Vector2(line_s[rail_i], INF)
	var i := clampi(at, 1, line.size() - 2)
	var t := (line[i + 1] - line[i - 1]).normalized()
	var d := p - line[at]
	return Vector2(line_s[at] + d.dot(t), d.dot(Vector2(-t.y, t.x)))


static func rail_height(s: float) -> float:
	return level.rail_profile(s - line_s[rail_i], gate_line_s - line_s[rail_i])


static func rail_grade(s: float) -> float:
	return (rail_height(s + 3.0) - rail_height(s - 3.0)) / 6.0


## Distance along the racing line of the point nearest to p.
static func near_s(p: Vector2) -> float:
	var best := 0
	for i in line.size():
		if line[i].distance_squared_to(p) < line[best].distance_squared_to(p): best = i
	return line_s[best]


## Position and direction at a distance along the racing line.
static func line_point(s: float) -> Array:
	var i := clampi(line_s.bsearch(s), 1, line.size() - 1)
	var t := (s - line_s[i - 1]) / maxf(0.01, line_s[i] - line_s[i - 1])
	var dir := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 2, 0)]).normalized()
	return [line[i - 1].lerp(line[i], t), dir]


## Smooth ramps between a list of [position, height], level for FLAT metres around each one.
static func ramps(nodes: Array, v: float, flat := FLAT) -> float:
	if v <= nodes[0][0]: return nodes[0][1]
	for i in range(1, nodes.size()):
		if v < nodes[i][0]: return lerpf(nodes[i - 1][1], nodes[i][1], smoothstep(nodes[i - 1][0] + flat, nodes[i][0] - flat, v))
	return nodes[-1][1]


## City ground height. Every street has its own level, so any crossing is flat and only the blocks between them slope.
## HILLS = heights from west to east, heights from north to south, and if there is water along one side, how much of the first there is
## from north to south: 0 at the water.
static func hill(p: Vector2) -> float:
	return _ground(p) if hilly and not on_rail(p) else 0.0


static func _ground(p: Vector2) -> float:
	return ramps(level.HILLS[0], p.x) * (ramps(level.HILLS[2], p.y) if level.HILLS.size() > 2 else 1.0) + ramps(level.HILLS[1], p.y)


## Metres up per metre travelled in direction `dir`.
static func slope(p: Vector2, dir: Vector2) -> float:
	if on_rail(p):
		var s := rail_at(p).x
		return rail_grade(s) * dir.dot(line_point(s)[1])
	return (_ground(p + dir * 1.5) - _ground(p - dir * 1.5)) / 3.0 if hilly else 0.0


## Riding surface height.
static func height(p: Vector2) -> float:
	if on_rail(p):
		var r := rail_at(p)
		return rail_height(r.x) - (0.0 if r.x > bridge_s else clampf((absf(r.y) - 8.0) / 14.0, 0.0, 0.5))
	return hill(p) + (0.0 if on_road(p) else 0.15)


## Next gate where the street name changes (or the finish): what the HUD should call out.
static func next_turn(gate: int) -> int:
	while gate < FINISH and LEG_NAMES[gate] == LEG_NAMES[gate - 1]: gate += 1
	return gate


## Which way the route goes at a gate: -1 left, 1 right, 0 straight on, where only the name of the street changes.
static func turn(gate: int) -> int:
	var by := leg_dir(gate).angle_to(leg_dir(gate + 1))
	return 0 if absf(by) < 0.5 else int(signf(by))


static func leg_dir(gate: int) -> Vector2:
	var g := clampi(gate, 1, FINISH)
	return (ROUTE[g] - ROUTE[g - 1]).normalized()


## Through a gate: close to it, or already on the street after it, however you got there. The finish has a line of its own.
static func past_gate(p: Vector2, gate: int) -> bool:
	if p.distance_to(ROUTE[gate]) < GATE_RADIUS: return true
	var d := leg_dir(gate + 1)
	var on := p - ROUTE[gate]
	return on.dot(d) > 0.0 and on.dot(d) < ROUTE[gate].distance_to(ROUTE[gate + 1]) and absf(on.cross(d)) < LEG_HALF[gate] + 4.0


## Riding away from the next gate, or down a street the route does not take. Not at a junction, where you may well turn late or wide, and on the winding off-grid road it is the road that counts.
static func wrong_way(p: Vector2, v: Vector2, gate: int) -> bool:
	if on_rail(p): return v.normalized().dot(line_point(rail_at(p).x)[1]) < -0.3
	var off := p - Geometry2D.get_closest_point_to_segment(p, ROUTE[gate - 1], ROUTE[gate])
	if off.length() > LEG_HALF[gate - 1] + 10.0 and v.normalized().dot(off.normalized()) > 0.7: return true
	if minf(p.distance_to(ROUTE[gate - 1]), p.distance_to(ROUTE[gate])) < 45.0: return false
	return v.normalized().dot((ROUTE[gate] - p).normalized()) < -0.1


static func progress(pos: Vector2, gate: int) -> float:
	if gate > FINISH:
		return gate_s[FINISH]
	return maxf(gate_s[gate] - pos.distance_to(ROUTE[gate]), 0.0)


# ---------------------------------------------------------------- collision
func add_rect(r: Rect2) -> void:
	_insert(r, r)


func add_circle(c: Vector2, radius: float) -> void:
	_insert(Rect2(c - Vector2.ONE * radius, Vector2.ONE * radius * 2.0), Vector3(c.x, c.y, radius))


func _insert(b: Rect2, shape: Variant) -> void:
	for x in range(floori(b.position.x / CELL), floori(b.end.x / CELL) + 1):
		for y in range(floori(b.position.y / CELL), floori(b.end.y / CELL) + 1):
			var k := Vector2i(x, y)
			if not _hash.has(k):
				_hash[k] = []
			_hash[k].append(shape)


## Push-out vector for a circle, or ZERO when clear.
func push_out(p: Vector2, r: float) -> Vector2:
	var total := Vector2.ZERO
	if on_rail(p):
		var at := rail_at(p)
		if at.y == INF: return line[rail_i] - p
		var edge := BRIDGE_EDGE if at.x > bridge_s else ROAD_EDGE
		if absf(at.y) > edge:
			var t: Vector2 = line_point(at.x)[1]
			total = Vector2(-t.y, t.x) * (signf(at.y) * edge - at.y)
	for x in range(floori((p.x - r) / CELL), floori((p.x + r) / CELL) + 1):
		for y in range(floori((p.y - r) / CELL), floori((p.y + r) / CELL) + 1):
			for s in _hash.get(Vector2i(x, y), []):
				var q := p + total
				if s is Vector3:
					var d := q - Vector2(s.x, s.y)
					var l := d.length()
					if l < r + s.z:
						total += (d / l if l > 0.001 else Vector2.RIGHT) * (r + s.z - l)
				else:
					var c := q.clamp(s.position, s.end)
					if c == q:
						var m := [q.x - s.position.x, s.end.x - q.x, q.y - s.position.y, s.end.y - q.y]
						var i := m.find(m.min())
						total += [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN][i] * (m[i] + r)
					elif c.distance_to(q) < r:
						total += (q - c).normalized() * (r - c.distance_to(q))
	return total


func blocked(p: Vector2) -> bool:
	for s in _hash.get(Vector2i(floori(p.x / CELL), floori(p.y / CELL)), []):
		if s is Rect2 and s.has_point(p):
			return true
	return false


static func on_road(p: Vector2) -> bool:
	if on_rail(p): return absf(rail_at(p).y) <= 8.0
	for s in NS:
		if absf(p.x - s[1]) <= s[4] and p.y >= s[2] - 8.0 and p.y <= s[3] + 8.0:
			return true
	for s in EW:
		if absf(p.y - s[1]) <= s[4] and p.x >= s[2] - 8.0 and p.x <= s[3] + 8.0:
			return true
	return false
