class_name Credits extends CanvasLayer
## Two cards before the film. CRITERIUM GAMES: somebody from the game, dressed at random, skids past the name. Then, made with Claude: a delivery.
## Everything is a matter of `t`, seconds into the card; any button goes on to the next.

signal finished

const LENGTH := [4.6, 5.4]
const FADE := 0.35

## The first card. Metres, the camera looking at the chain side: the rider goes from left to right.
const TALL := 3.3                    # what the picture is high
const GROUND := 0.62                 # and how much of that is under the tyres
const ENTER := 0.25                  # seconds until they come in
const LOCK := 0.26                   # seconds later the back wheel stops
const FAST := 8.0                    # metres a second until then
const SLOW := 3.2                    # and at the end of the skid
const SKID := 1.25                   # seconds from one to the other
const SLIDE := 0.57                  # how far round the back end comes, at the most
const LENS := 42.0                   # degrees: wide, so what comes at you looks it
const NAME := "CRITERIUM"
const FACE := "RacingSansOne"         # theirs, whatever look the game has on
const SHOUT := 1.80                  # when the announcer has seen enough

## The second one. The mark in cells, without its last stroke: that one is delivered in one piece.
const MARK := [
	".........######......", ".........#######.....", "........########.....", "........########.....", "........#########....", ".......##########....",
	".......##########....", ".......#####.#####...", "......#####..#####...", "......#####...#####..", ".....######...#####..", ".....#####....#####..",
	".....#####.....#####.", "....#####......#####.", "....#####......######", "...##################", "...##################", "...###################",
	"..####################", "..#####..........######", ".######...........#####", ".#####............#####", ".#####.............#####", "#####..............#####"]
const STROKE := Vector2i(5, 9)       # cells wide, and how far its top leans over
const FOOT := 29                     # the column it stands in
const WIDE := 34
const CELL := 4.0
const DOT := 3                       # how big the couriers' pixels are
const COURIER := [                   # b: the bag, w: wheels
	["......##......", "......##......", "...bb###......", "...bbb##......", "....b.####....", ".....##..#....", "......##.#....", ".www...#.www..", "w...w.#.w...w.", "w.w.w##.w.w.w.", "w...w...w...w.", ".www.....www.."],
	["......##......", "......##......", "...bb###......", "...bbb##......", "....b.####....", ".....##..#....", ".....##..#....", ".www.#...www..", "w...w#..w...w.", "w.w.w##.w.w.w.", "w...w...w...w.", ".www.....www.."]]
const NIGHT := Color("141413")
const IVORY := Color("faf9f5")
const CLAY := Color("d97757")
const ROAD := 236.0                  # where their tyres are
const TEAM := 6                      # couriers with a bag full of cells
const APART := 0.17                  # seconds between them
const PACE := 520.0                  # units a second
const FLIGHT := 0.42                 # seconds from bag to place
const HAUL := 1.55                   # the last one sets off, with the stroke
const DROP := 2.45                   # puts it down
const LEAN := 2.75                   # and it falls against the rest
const WORDS := "Made with Claude"
const LETTERS := {                   # small letters, which no font of ours has at this size
	"M": ["##.....##", ".##...##.", ".##...##.", ".#.#.#.#.", ".#.#.#.#.", ".#..#..#.", ".#..#..#.", ".#.....#.", "###...###"], "C": ["..###.#", ".#...##", "#.....#", "#......", "#......", "#......", "#.....#", ".#...#.", "..###.."],
	"a": ["", "", "", ".###..", "....#.", ".####.", "#...#.", "#..##.", ".##.##"], "d": ["...##..", "....#..", "....#..", ".####..", "#...#..", "#...#..", "#...#..", "#..##..", ".##.##."],
	"e": ["", "", "", ".###.", "#...#", "#####", "#....", "#...#", ".###."], "w": ["", "", "", "###...###", ".#..#..#.", ".#..#..#.", ".#.#.#.#.", ".#.#.#.#.", "..#...#.."],
	"i": [".#.", "", "", "##.", ".#.", ".#.", ".#.", ".#.", "###"], "t": ["", ".#..", ".#..", "####", ".#..", ".#..", ".#..", ".#.#", "..#."], "l": ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
	"h": ["##.....", ".#.....", ".#.....", ".#.##..", ".##..#.", ".#...#.", ".#...#.", ".#...#.", "###.###"], "u": ["", "", "", "##..##.", ".#...#.", ".#...#.", ".#...#.", ".#..##.", "..##.##"], " ": ["...."]}
const TYPE := 3.15                   # when they start to come

var card := 0
var t := 0.0
var ui := Picture.new()
var _stage := SubViewport.new()
var _cam := Camera3D.new()
var _bike := BikeVisual.new()
var _rig := RiderRig.new()
var _gone := 0.0                     # metres ridden
var _voice := AudioStreamPlayer.new()
var _tyre := AudioStreamPlayer.new()
var _done := {}                      # sounds made, and cells that have landed
var _rubber := PackedVector2Array()  # the mark they leave
var _puffs := []                     # smoke: [where, which way, age]
var _cells := []                     # [column, row, when it is thrown, from where]


class Picture extends PixelUI:
	var show: Credits

	func _draw() -> void:
		if show.card == 0: show._company(self)
		else: show._claude(self)
		var left: float = LENGTH[show.card] - show.t
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 1.0 - clampf(minf(show.t, left) / FADE, 0.0, 1.0)))


func _ready() -> void:
	layer = 5
	_stage.own_world_3d = true
	_stage.transparent_bg = true
	_stage.scaling_3d_scale = 1.0
	_stage.size = Vector2i(960, 540)
	add_child(_stage)
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.68, 0.80)
	_cam.environment = e
	_cam.fov = LENS
	_stage.add_child(_cam)
	_cam.look_at_from_position(Vector3(_away(), TALL / 2 - GROUND, 0), Vector3(0, TALL / 2 - GROUND, 0))
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.7
	sun.rotation = Vector3(-0.7, 1.1, 0)
	_stage.add_child(sun)
	var who := {"WHO": Riders.ids().pick_random()}
	for part in Game.PARTS: who[part] = randi() % Game.PARTS[part].size()
	_stage.add_child(_bike)
	_bike.setup(who)
	_stage.add_child(_rig)
	_rig.setup(who)
	ui.show = self
	add_child(ui)
	add_child(_voice)
	add_child(_tyre)
	_tyre.stream = Game.stream("skid", true)
	_tyre.bus = "AMBIENT"
	for y in MARK.size():
		for x in MARK[y].length():
			if MARK[y][x] != "#": continue
			var k := clampi(TEAM - 1 - y * TEAM / MARK.size() + randi_range(-1, 1), 0, TEAM - 1)      # from the ground up, more or less
			var at: float = (ui.size.x - WIDE * CELL) / 2.0 + x * CELL + randf_range(-60.0, 20.0)
			_cells.append([x, y, 0.3 + k * APART + (at + 40.0) / PACE, at])
	_ride(0.0)


func skip() -> void:
	_next()


func _next() -> void:
	_voice.stop()
	_tyre.stop()
	_done.clear()
	t = 0.0
	card += 1
	if card == LENGTH.size():
		card -= 1
		set_process(false)
		finished.emit()
	else:
		_stage.render_target_update_mode = SubViewport.UPDATE_DISABLED
		ui.queue_redraw()


func _process(dt: float) -> void:
	dt = minf(dt, 0.05)                                       # the first frame comes after all the loading
	t += dt
	if t >= LENGTH[card]:
		_next()
		return
	if card == 0: _ride(dt)
	ui.queue_redraw()


## Once a card.
func _once(what: Variant, at: float) -> bool:
	if t < at or _done.has(what): return false
	_done[what] = true
	return true


# ---------------------------------------------------------------- Criterium Games
func _ride(dt: float) -> void:
	var on := t - ENTER - LOCK                                # seconds into the skid
	var v := lerpf(SLOW, FAST, pow(1.0 - clampf(on / SKID, 0.0, 1.0), 2.0))
	if t > ENTER: _gone += v * dt
	var x := _gone - TALL * 0.5 * ui.size.x / 270.0 - 1.1
	var loose := smoothstep(0.0, 0.2, on) * (1.0 - smoothstep(SKID, SKID + 0.3, on))
	var slew := SLIDE * smoothstep(0.0, 0.32, on) * (1.0 - smoothstep(SKID * 0.75, SKID + 0.2, on))      # the back end comes round at you, and back
	_bike.roll(v * dt, on > 0.0)
	_bike.pose(slew * 0.8, 0.0)
	var turned := Basis(Vector3.UP, slew) * Basis(Vector3.BACK, slew * 0.22)
	var front := Vector3(0, 0, BikeVisual.AXLE_F.z)           # the front wheel holds its line
	_bike.transform = Transform3D(turned, Vector3(0, 0, -x) + front - Basis(Vector3.UP, slew) * front)
	_rig.transform = _bike.transform
	_rig.ride(_bike, 0.5 * (1.0 - loose), 0.2 * sin(_bike.crank_angle) * (1.0 - loose), 0.0, 1, loose * 0.25, -0.45 * loose)
	var back := _spot(_bike.transform * Vector3(0, 0, BikeVisual.AXLE_R.z))
	if _once("in", ENTER): Game.sfx("whoosh", -4.0, 0.6)
	if _once("skid", ENTER + LOCK): _tyre.play()
	_tyre.volume_db = linear_to_db(maxf(loose, 0.0001)) - 5.0
	if loose > 0.0: _rubber.append(back)
	if loose > 0.3:
		for i in 3: _puffs.append([back + Vector2(randf_range(-8, 4), randf_range(-6, 0)), Vector2(randf_range(-20, 70), randf_range(-46, -6)), 0.0])
	for p in _puffs:
		p[0] += p[1] * dt
		p[2] += dt
	_puffs = _puffs.filter(func(p: Array) -> bool: return p[2] < 0.9)
	if _once("name", SHOUT):
		Voices.shout(_voice, "ann_logo")
		Game.sfx("sting", -5.0)


## From the camera to the line they ride along.
func _away() -> float:
	return TALL / 2 / tan(deg_to_rad(LENS / 2))


## Where something on the stage is in the picture.
func _spot(p: Vector3) -> Vector2:
	var near := 270.0 / TALL * _away() / (_away() - p.x)
	return Vector2(ui.size.x / 2 - p.z * near, 135.0 - (p.y - TALL / 2 + GROUND) * near)


func _company(c: PixelUI) -> void:
	_stage.size = Vector2i(int(c.size.x) * 2, int(c.size.y) * 2)
	var W := c.size.x
	var H := c.size.y
	var mid := W / 2
	var floor_ := _spot(Vector3.ZERO).y
	c.draw_rect(Rect2(0, 0, W, H), Color("120a22"))
	for i in 5: c.draw_rect(Rect2(0, floor_ - 44 + i * 9, W, 9), Color("120a22").lerp(Color("4a1a58"), (i + 1) / 5.0))
	c.draw_rect(Rect2(0, floor_ - 1, W, H), Color("1c1430"))
	var at := _spot(_bike.position)
	var hit := maxf(0.0, 1.0 - (t - SHOUT) * 4.0) if t > SHOUT else 0.0
	_ring(c, Vector2(mid, 104), 74.0, _bike.crank_angle, PixelUI.HOT.lerp(Color.WHITE, hit) if t > SHOUT else Color("3c2458"))
	var face := PixelUI.face(FACE)
	var x := mid - _span(face, NAME, 340) / 2.0
	for i in NAME.length():                                    # each letter lights up as they come past it
		var since := maxf(0.0, (at.x - x) / 80.0)
		var pop := sin(clampf(since, 0.0, 1.0) * PI) * 9.0
		_type(c, face, NAME[i], Vector2(x, 114 - pop - hit * 4.0), 340, (PixelUI.YEL if since > 0.0 else Color("54347a")).lerp(Color.WHITE, hit))
		x += _span(face, NAME[i], 340)
	if t > SHOUT:
		c.draw_rect(Rect2(mid - 92, 124, 184, 32), Color("120a22"))
		for side in [mid - 200.0, mid + 104.0]: for y in [133.0, 141.0]: c.draw_rect(Rect2(side, y, 96, 4), PixelUI.CYAN)
		x = mid - (_span(face, "GAMES", 200) + 4 * 10.0) / 2.0
		for l in "GAMES":
			_type(c, face, l, Vector2(x, 151 + hit * 14.0), 200, PixelUI.INK)
			x += _span(face, l, 200) + 10.0
	if _rubber.size() > 1: c.draw_polyline(_rubber, Color("07040d"), 5.0)
	c.draw_texture_rect(_stage.get_texture(), Rect2(0, 0, W, H), false)
	for p in _puffs:
		var r := roundf(3.0 + p[2] * 16.0)
		c.draw_rect(Rect2((p[0] - Vector2.ONE * r / 2.0).round(), Vector2(r, r)), Color(0.86, 0.80, 0.92, 0.42 * (1.0 - p[2] / 0.9)))


## Letters of the company's own, `size_` points on the big screen: how wide, and there they are, standing on `at`.
func _span(face: Array, s: String, size_: int) -> float:
	return face[0].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_ / 2).x / 2.0


func _type(c: PixelUI, face: Array, s: String, at: Vector2, size_: int, ink: Color) -> void:
	for k in 2:
		c.draw_set_transform(at + Vector2.ONE * (0.0 if k else 2.5), 0, Vector2.ONE / 2.0)
		c.draw_string(face[0], Vector2.ZERO, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_ / 2, ink if k else Color(0.03, 0.01, 0.06))
	c.draw_set_transform(Vector2.ZERO)


## A chainring: it turns with the pedals, so it stops when they do.
func _ring(c: PixelUI, mid: Vector2, r: float, turn: float, col: Color) -> void:
	var teeth := 40
	var rim := PackedVector2Array()
	for i in teeth * 4:
		var a := turn + i * TAU / (teeth * 4)
		rim.append(mid + Vector2(cos(a), sin(a)) * (r + (3.0 if i % 4 < 2 else -3.0)))
	c.draw_colored_polygon(rim, col)
	c.draw_circle(mid, r - 11.0, Color("120a22"))
	for i in 5:
		var a := turn + i * TAU / 5.0
		c.draw_line(mid, mid + Vector2(cos(a), sin(a)) * (r - 6.0), col, 11.0)
	c.draw_circle(mid, 17.0, col)
	c.draw_circle(mid, 7.0, Color("120a22"))


# ---------------------------------------------------------------- made with Claude
func _claude(c: PixelUI) -> void:
	var W := c.size.x
	c.draw_rect(Rect2(Vector2.ZERO, c.size), NIGHT)
	c.draw_rect(Rect2(0, ROAD, W, 1), Color("3a3936"))
	var o := Vector2(roundf((W - WIDE * CELL) / 2.0), 52)
	var fall := clampf((t - LEAN) / 0.28, 0.0, 1.0)              # the stroke tips over, faster and faster, and bounces off the A
	var lean := fall * fall
	if t > LEAN + 0.28: lean = 1.0 - absf(sin((t - LEAN - 0.28) * 15.0)) * 0.22 * exp(-(t - LEAN - 0.28) * 7.0)
	var bump := 1.0 if t > LEAN + 0.28 and t < LEAN + 0.36 else 0.0
	for k in _cells.size():
		var q: Array = _cells[k]
		var f: float = (t - q[2]) / FLIGHT
		if f <= 0.0: continue
		var home := o + Vector2(q[0], q[1]) * CELL - Vector2(bump * 2.0, 0)
		if f < 1.0:
			var p := Vector2(q[3], ROAD - 9.0 * DOT).lerp(home, f)
			p.y -= sin(f * PI) * 34.0
			c.draw_rect(Rect2(p.round(), Vector2(3, 3)), CLAY)
		else:
			c.draw_rect(Rect2(home, Vector2(CELL, CELL)), CLAY.lerp(IVORY, clampf((f - 1.0) * 2.0, 0.0, 1.0)))
	for k in TEAM:
		if _once("bag%d" % k, 0.62 + k * APART): Game.sfx("blip", -13.0, 0.75 * pow(2.0, [0, 4, 7, 12, 16, 19][k] / 12.0))
		var x := (t - 0.3 - k * APART) * PACE - 50.0
		if x > -50.0 and x < W + 10.0: _courier(c, x, k, true)
	var stop := o.x + FOOT * CELL - 6.0 * DOT                         # the last one brakes under the place for it
	var came := clampf((t - HAUL) / 0.75, 0.0, 1.0)
	var x := lerpf(-60.0, stop, 1.0 - (1.0 - came) * (1.0 - came))
	if t > LENGTH[1] - 1.45: x += 900.0 * pow(t - LENGTH[1] + 1.45, 2.0)
	if t > HAUL: _courier(c, x, 0, came < 1.0 or t > LENGTH[1] - 1.45)
	if _once("brake", HAUL + 0.4): Game.sfx("skid", -14.0, 1.5)
	if t > HAUL:
		var up := smoothstep(HAUL + 0.72, DROP, t)                # held upright on the back, then hoisted into place
		var foot := Vector2(x + 3.0 * DOT, ROAD - 11.0 * DOT).lerp(o + Vector2(FOOT, MARK.size()) * CELL, up)
		foot.y -= sin(up * PI) * 14.0
		for y in MARK.size():
			var dx := -roundf(STROKE.y * lean * (1.0 - y / 23.0)) + (roundf(sin(t * 34.0)) * (1.0 - y / 23.0) if came < 1.0 else 0.0)
			c.draw_rect(Rect2(foot.round() + Vector2(dx, y - MARK.size()) * CELL, Vector2(STROKE.x * CELL, CELL)), CLAY.lerp(IVORY, smoothstep(LEAN, LEAN + 0.5, t)))
	if _once("thud", DROP): Game.sfx("clang", -12.0, 0.45)
	if _once("lean", LEAN + 0.28):
		Game.sfx("clang", -8.0, 0.8)
		Game.sfx("chime", -3.0)
	if t > TYPE:
		var wide := -2.0
		for l in WORDS: wide += (LETTERS[l].back().length() + 1) * 2.0
		var pen := Vector2(roundf((W - wide) / 2.0), 168)
		var said := mini(int((t - TYPE) / 0.04), WORDS.length())
		for l in WORDS.left(said):
			for y in LETTERS[l].size():
				for i in LETTERS[l][y].length():
					if LETTERS[l][y][i] == "#": c.draw_rect(Rect2(pen + Vector2(i, y) * 2.0, Vector2(2, 2)), IVORY)
			pen.x += (LETTERS[l].back().length() + 1) * 2.0
		if said < WORDS.length() or fmod(t, 0.6) < 0.35: c.draw_rect(Rect2(pen + Vector2(2, 0), Vector2(9, 18)), CLAY)
	for i in range(0, WORDS.length(), 3):
		if _once("key%d" % i, TYPE + 0.04 * i): Game.sfx("blip", -20.0, 1.6)


func _courier(c: PixelUI, x: float, k: int, going: bool) -> void:
	var rows: Array = COURIER[(int(t * 14.0) + k) % 2 if going else 0]
	for y in rows.size():
		for i in rows[y].length():
			if rows[y][i] != ".": c.draw_rect(Rect2(roundf(x) + i * DOT, ROAD - (rows.size() - y) * DOT, DOT, DOT), {"#": IVORY, "b": CLAY, "w": Color("9a988f")}[rows[y][i]])
