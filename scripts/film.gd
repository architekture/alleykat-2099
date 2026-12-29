class_name Film extends Node
## The opening film. Nothing is pre-rendered: real riders on real streets, different cities every time, cut on the bar to intro.wav.
## Also knows a good stretch of every city, for the demo races.

signal finished

const BAR := 240.0 / 176.0           # seconds; INTRO_BPM in tools/make_audio.py
const LOGO := 31.0                   # the last hit
const END := 34.0

## The cards hide the cities loading, so each one stays up for a bar.
const CARDS := [[0.0, "24 CITIES"], [1.0, "ONE GEAR"], [7.0, "NO BRAKES"], [12.0, "NO PERMITS"], [18.0, "NO INSURANCE"], [24.0, "NO REFUNDS"]]

## Scene: [card it loads behind, kind, [[bar, shot] ...]]
const SCENES := [
	[0.0, "race", [[2.0, "swoop"], [4.0, "bars"], [5.0, "drop"], [6.0, "top"]]],
	[7.0, "race", [[8.0, "fork"], [9.0, "curb"], [10.0, "face"], [11.0, "lead"]]],
	[12.0, "cruise", [[13.0, "orbit"], [15.0, "drop"], [16.0, "crane"]]],
	[18.0, "race", [[19.0, "tail"], [20.0, "bars"], [21.0, "top"], [22.0, "fork"], [22.5, "face"], [23.0, "curb"]]],
	[24.0, "finish", [[25.0, "crane"], [26.0, "tail"], [27.0, "dolly"], [28.0, "skid"], [30.0, "pose0"], [30.1875, "pose1"], [30.375, "pose2"]]]]

## Where to shoot: [city, leg, how far along it]
const RACES := [["nyc", 4, 0.15], ["tokyo", 1, 0.25], ["jakarta", 6, 0.02], ["tucson", 10, 0.1], ["montreal", 10, 0.1], ["london", 7, 0.25], ["sf", 11, 0.04], ["milan", 4, 0.0], ["seattle", 8, 0.1], ["austin", 5, 0.1]]
const CRUISES := [["paris", 5, 0.05], ["cdmx", 4, 0.0], ["melbourne", 4, 0.0], ["barcelona", 2, 0.1], ["warsaw", 6, 0.0], ["bogota", 7, 0.1], ["nyc", 8, 0.1], ["sf", 4, 0.1], ["lisbon", 2, 0.05], ["pittsburgh", 4, 0.05], ["kigali", 3, 0.05], ["seoul", 2, 0.05], ["hongkong", 0, 0.2], ["valparaiso", 6, 0.1], ["la", 0, 0.2], ["rome", 4, 0.1]]
const FINISHES := ["nyc", "paris", "sf", "barcelona", "warsaw", "tokyo", "tucson"]
const DEMOS := {"austin": [5, 0.05], "tucson": [3, 0.1], "sf": [10, 0.6], "montreal": [5, 0.0], "seattle": [5, 0.1], "tokyo": [1, 0.1], "barcelona": [2, 0.0], "london": [7, 0.0], "milan": [3, 0.5], "bogota": [6, 0.2],
	"melbourne": [3, 0.6], "jakarta": [5, 0.7], "cdmx": [3, 0.0], "paris": [3, 0.6], "nyc": [11, 0.0], "warsaw": [6, 0.0], "lisbon": [1, 0.3], "pittsburgh": [1, 0.1], "kigali": [2, 0.1], "seoul": [0, 0.3], "hongkong": [2, 0.2], "valparaiso": [6, 0.1], "la": [2, 0.2], "rome": [4, 0.1]}

const PACK := [[0.0, 2.6], [4.6, 1.2], [6.4, 3.8], [-2.6, 3.9], [-3.4, 1.3], [-6.0, 2.7], [10.0, 2.4], [-8.5, 4.0]]
const FRIENDS := [[0.0, 2.2], [0.7, 3.7], [-2.3, 3.0]]
const CHASE := [[0.0, 2.6], [-2.2, 4.0], [-3.6, 1.3], [-6.0, 3.2], [-8.0, 1.8], [-10.5, 3.8]]
const GOPRO := ["bars", "face", "drop", "tail", "fork"]

var race: Race
var t := 0.0                         # in bars
var sync := true                     # follow the music (tests keep their own time)
var _late := 0.0
var picks := []                      # one [city, leg, along] a scene; filled in if you do not
var card := ""
var shot := ""
var ui := Overlay.new()
var _from := 0.0                     # when the shot started, and how long it is
var _long := 1.0
var _side := 1.0
var _spot := Vector3.ZERO            # where a fixed camera was put down
var _on_card := 0                    # frames the card has been up: it has to be on the screen before a city loads
var _loaded := -1
var _named := -9.0                   # when the name went up
var _cast := []                      # over the line, in order
var who: Bike                        # who the camera is on
var _turn := 0.0
var _s := 0.0                        # the rail: where along the route the camera car is, and how far right of the centre line.
var _lat := 0.0                      # It glides after the rider and never jumps, whatever the rider or the route does
var _near := 0                       # number of the route point nearest to them


class Overlay extends PixelUI:
	var film: Film

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var W := size.x
		var H := size.y
		var t := film.t
		if film.card != "":
			var i := Film.CARDS.map(func(c: Array) -> String: return c[1]).find(film.card)
			var ink: Color = [PixelUI.YEL, PixelUI.HOT, PixelUI.CYAN][i % 3]
			draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09))
			draw_colored_polygon(PackedVector2Array([Vector2(0, 100), Vector2(W, 84), Vector2(W, 170), Vector2(0, 186)]), ink)
			var big := mini(7, int((W - 24) / (film.card.length() * 6)))
			txt(film.card, W / 2, 135 - big * 3.5, PixelUI.INK, big, 1, "card")
			return
		if t >= Film.LOGO:
			draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09, 0.78))
			var slam := maxf(0.0, 1.0 - (t - Film.LOGO) * 9.0)
			txt("ALLEYKAT", W / 2, 84 - slam * 40, PixelUI.HOT, 9, 1, "logo")
			txt("2099", W / 2 + 212, 156 + slam * 60, PixelUI.CYAN, 5, 2, "logo")
			if slam == 0.0: txt("NO BRAKES. NO MASTERS. ONE U-LOCK.", W / 2, 222, PixelUI.INK, 1, 1)
			return
		for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)
		if film.shot in Film.GOPRO:
			if fmod(t, 0.5) < 0.3: draw_circle(Vector2(20, 34), 3.5, Color("ff3030"))
			txt("REC", 28, 31, PixelUI.INK)
			txt("%s CAM" % {"bars": "BAR", "face": "FACE", "drop": "DROPOUT", "tail": "TAIL", "fork": "FORK"}[film.shot], W - 14, 31, PixelUI.INK, 1, 2)
		var up := (t - film._named) * Film.BAR
		if up >= 0.0 and up < 2.2 and film.race:
			var x := 16.0 - 260.0 * pow(maxf(0.0, 1.0 - up * 6.0), 2.0) - 300.0 * pow(maxf(0.0, up - 1.95) * 4.0, 2.0)
			var name_ := film.race.player.racer
			draw_rect(Rect2(x - 6, H - 66, PixelUI.width(name_, 3, "name") + 12, 27), PixelUI.HOT)
			txt(name_, x, H - 63, PixelUI.INK, 3, 0, "name")
			txt(CityMap.level.PLACE, x, H - 35, PixelUI.YEL, 1, 0)
		if fmod(t, 1.0) < 0.6: txt("PRESS ANY BUTTON", W / 2, H - 14, PixelUI.DIM, 1, 1)


static func place(city: String, leg: int, along: float) -> float:
	CityMap.load_level(CityMap.LEVELS.find(city))
	return lerpf(CityMap.near_s(CityMap.ROUTE[leg - 1]), CityMap.near_s(CityMap.ROUTE[leg]), along)


static func local(city: String) -> int:
	for i in Rival.ROSTER.size():
		if Rival.ROSTER[i][5] == city: return i
	return 0


## A race already under way in the best part of town, with the computer riding for you.
static func demo(city: String) -> Race:
	var r := Race.new(true)
	r.mode = Race.DEMO
	r.level = CityMap.LEVELS.find(city)
	r.star = randi() % Rival.ROSTER.size()
	r.rules = Game.DIFFICULTY[1][1].duplicate()
	r.rules.bars = 2
	var rows := PACK.duplicate()
	r.spot = {"at": place(city, DEMOS[city][0], DEMOS[city][1]) + 12.0, "speed": 11.0, "rows": rows}
	return r


func _ready() -> void:
	var used := picks.map(func(p: Array) -> String: return p[0])
	for i in range(picks.size(), SCENES.size()):
		var pool: Array = {"race": RACES, "cruise": CRUISES, "finish": FINISHES.map(func(c: String) -> Array: return [c, 0, 0.0])}[SCENES[i][1]].filter(func(p: Array) -> bool: return not p[0] in used)
		picks.append(pool.pick_random())
		used.append(picks[-1][0])
	var l := CanvasLayer.new()
	l.layer = 5
	ui.film = self
	l.add_child(ui)
	add_child(l)
	card = CARDS[0][1]
	if sync: Game.music("intro", false)


func _process(dt: float) -> void:
	t += dt / BAR
	var at := Game.music_at() if sync and not OS.has_feature("movie") else -1.0      # a recording runs slower than the clock on the wall, but picture and sound go frame by frame
	if at >= 0.0:                                           # keep up with the music: jump behind a card, but only ever ease on screen
		var late := at / BAR - t
		_late = lerpf(_late, late, 1.0 - exp(-2.0 * dt))    # the reading is jumpy, so go by the average, or fast shots shiver
		if card != "" and late > 0.0:
			t += late
			_late = 0.0
		else: t += clampf(_late * 0.7, -0.04, 0.04) * dt / BAR
	if t >= END:
		set_process(false)
		finished.emit()
		return
	var up := ""
	var scene := 0
	for c in CARDS: if t >= c[0] and t < c[0] + 1.0: up = c[1]
	for i in SCENES.size(): if t >= SCENES[i][0]: scene = i
	if _loaded != scene:                                    # a card is up, or ought to be
		card = up if up != "" else card
		if card == "": card = CARDS.filter(func(c: Array) -> bool: return c[0] == SCENES[scene][0])[0][1]
		_on_card += 1
		if _on_card > 2: _load(scene)
		return
	card = up
	_on_card = 0
	var cut: Array = []
	var shots: Array = SCENES[scene][2]
	for i in shots.size():
		var until: float = shots[i + 1][0] if i + 1 < shots.size() else (SCENES[scene + 1][0] if scene + 1 < SCENES.size() else END)
		if t >= shots[i][0]: cut = [shots[i][1], shots[i][0], until - shots[i][0]]
	if cut.size() > 0 and cut[0] == "skid" and race.player.state != Bike.S.DONE and shot == "dolly": cut = ["dolly", _from, _long]      # not over the line yet: stay with them
	if cut.is_empty(): cut = [shots[0][1], 0.0, 1.0]        # behind the card
	if shot != cut[0] or _from != cut[1]: _cut(cut)
	_follow(dt)
	_shoot(maxf((t - _from) / _long, 0.0))


func _load(scene: int) -> void:
	_loaded = scene
	shot = ""
	_cast = []
	if race: race.free()                                    # before the map changes under it
	var kind: String = SCENES[scene][1]
	var city: String = picks[scene][0]
	race = Race.new(true)
	race.mode = Race.FILM
	race.level = CityMap.LEVELS.find(city)
	race.star = local(city)
	race.rules = Game.DIFFICULTY[1][1].duplicate()
	race.rules.traffic = int(race.rules.traffic * 0.5)
	race.rules.bars = 3
	race.riders = {"race": PACK, "cruise": FRIENDS, "finish": CHASE}[kind].size()
	var fast := 8.5 if kind == "cruise" else 14.5
	if kind == "cruise": race.rules.temper = 0.0
	var at := 0.0
	if kind == "finish":                                    # over the line on the first beat of bar 28
		CityMap.load_level(race.level)
		at = maxf(12.0, CityMap.near_s(CityMap.ROUTE[-1]) - (27.9 - t) * BAR * fast)
	else: at = place(city, picks[scene][1], picks[scene][2]) + 12.0
	race.spot = {"at": at, "speed": fast, "rows": {"race": PACK, "cruise": FRIENDS, "finish": CHASE}[kind]}
	add_child(race)
	move_child(race, 0)
	who = race.player
	race.player.invuln = INF
	race.player.ai.upright = true                            # sits up, so you can see who it is
	for i in race.bikes.size(): race.bikes[i].top = fast + ([0.0, 0.3, 0.1, 0.4, 0.2][i % 5] if kind != "finish" else -0.3 * i)
	_named = SCENES[scene][2][0][0] + (1.0 if scene == 0 else 0.1)


## Everything that happens the moment we cut to a shot.
func _cut(cut: Array) -> void:
	shot = cut[0]
	_from = cut[1]
	_long = cut[2]
	_side = [-1.0, 1.0].pick_random()
	who = race.player
	if shot == "lead":                                        # whoever is out in front
		for o in race.bikes: if o.state == Bike.S.RIDE and o.progress() > who.progress(): who = o
		who.invuln = maxf(who.invuln, _long * BAR)             # nobody falls off in their own close-up
	var b := who
	_near = -1
	_follow(0.0)
	var s := _s
	if shot == "curb":                                        # put down on the gutter, just up the road
		var half: float = CityMap.LEG_HALF[clampi(b.gate - 1, 0, CityMap.LEG_HALF.size() - 1)]
		_side = CityMap.side
		_spot = _over(s + b.speed() * _long * BAR * 0.62, _side * (half - 0.4), 0.45)
	_clear_road(45.0 if shot == "skid" or shot.begins_with("pose") else 12.0, b.speed() * _long * BAR + 14.0)
	if shot in ["top", "lead"] and race.rules.temper > 0.0: b.attack()
	if shot == "face": b.eat()
	if shot.begins_with("pose") and _cast.is_empty():
		_cast = race.bikes.filter(func(o: Bike) -> bool: return o.state == Bike.S.DONE)
		_cast.sort_custom(func(x: Bike, y: Bike) -> bool: return x.place < y.place)
		if _cast.is_empty(): _cast = [race.player]
	if shot.begins_with("pose"):                              # from whichever side nobody is standing in the way
		who = _cast[int(shot[4]) % _cast.size()]
		var most := -1.0
		for a in 24:
			var off := absf(wrapf(a * TAU / 24.0, -PI, PI))
			if off > 2.3: continue                                # not their back
			var at := who.pos + Vector2(-sin(who.heading + a * TAU / 24.0), -cos(who.heading + a * TAU / 24.0)) * 2.4
			var room := 4.0
			for o in race.bikes: if o != who: room = minf(room, Geometry2D.get_closest_point_to_segment(o.pos, at, who.pos).distance_to(o.pos) if (o.pos - at).length() > 1.6 else 0.0)
			if race.city.map.blocked(at) or not race.traffic.near(at, 1.5).is_empty(): room = 0.0
			room += randf() * 0.4 - off * 0.15
			if room > most:
				most = room
				_turn = a * TAU / 24.0


## Take away the cars that would end up between us and the riders, or on top of us: our side of the road, and the side streets we are about to cross.
## And whatever is about to run into one of them, or into a camera swinging round over the other lane:
## the star cannot fall, and would bounce off a bus. On a cut nobody sees them go. The rest of the oncoming traffic stays.
func _clear_road(behind: float, ahead: float) -> void:
	var paths := race.bikes.filter(func(o: Bike) -> bool: return o.state == Bike.S.RIDE).map(_path)
	if shot == "orbit":
		var ride := _path(who)
		paths.append(range(ride.size()).map(func(i: int) -> Vector2: return ride[i] + _round(minf(i * 0.1 / (_long * BAR), 1.0), _rail(_s + who.speed() * i * 0.1)[1])))
	if shot == "skid":
		var stand := race.photo(who.stop_to, who.stop_turn)
		paths.append(range(int(_long * BAR * 10.0) + 1).map(func(_i: int) -> Vector2: return stand))
	for c in race.traffic.cars.duplicate():
		if shot.begins_with("pose") and c.pos.distance_to(who.pos) < 130.0:      # nobody drives through the last picture, from any side: it stays up for 5 seconds, behind the logo
			race.traffic.cars.erase(c)
			c.queue_free()
			continue
		if paths.any(_hits.bind(c)):
			race.traffic.cars.erase(c)
			c.queue_free()
			continue
		for i in range(int((behind + ahead) / 4.0) + 1):
			var p := _rail(maxf(_s - behind + i * 4.0, 5.0))
			var d: Vector2 = c.pos - p[0]
			if absf(d.dot(p[1])) > 4.0: continue
			var right: float = p[1].cross(d) * CityMap.side
			var with: float = c.facing.dot(p[1])
			if right > -1.0 and right < 9.0 or absf(with) < 0.7 and absf(right) < 34.0:
				race.traffic.cars.erase(c)
				c.queue_free()
				break
	race.traffic._rebucket()


## Where a rider will be until the next cut, every tenth of a second, if they follow the route.
func _path(b: Bike) -> Array:
	var s := CityMap.near_s(b.pos)
	var here := _rail(s)
	var lat: float = here[1].cross(b.pos - here[0])
	return range(int((_long * BAR + 0.4) * 10.0) + 1).map(func(i: int) -> Vector2:
		var p := _rail(s + b.speed() * i * 0.1)
		return p[0] + Vector2(-p[1].y, p[1].x) * lat)


## Will this car be where they are, at any point?
func _hits(path: Array, c: Traffic.Car) -> bool:
	for i in path.size():
		var d: Vector2 = path[i] - c.pos - c.velocity * i * 0.1
		if absf(d.dot(c.facing)) < c.hl + 2.0 and absf(d.cross(c.facing)) < c.hw + 1.0: return true
	return false


## Where somebody is right now, between one physics step and the next.
func _at(b: Node3D) -> Transform3D:
	return b.get_global_transform_interpolated()


## Keep the rail level with whoever we are filming. Straight to them on a cut (dt 0), smoothly after that.
func _follow(dt: float) -> void:
	var o := _at(who).origin
	var p := Vector2(o.x, o.z)
	var line := CityMap.line
	var from := maxi(_near - 4, 0) if _near >= 0 else 0
	var to := mini(_near + 5, line.size()) if _near >= 0 else line.size()      # after that only nearby: the route may cross itself
	_near = from
	for i in range(from, to): if line[i].distance_squared_to(p) < line[_near].distance_squared_to(p): _near = i
	var best := INF
	var s := 0.0
	var lat := 0.0
	for i in range(maxi(_near, 1), mini(_near + 2, line.size())):      # and between the points, not on one: they are 4 m apart
		var a := line[i - 1]
		var q := Geometry2D.get_closest_point_to_segment(p, a, line[i])
		if q.distance_squared_to(p) < best:
			best = q.distance_squared_to(p)
			s = CityMap.line_s[i - 1] + a.distance_to(q)
			lat = (line[i] - a).normalized().cross(p - q)
	if dt <= 0.0:
		_s = s
		_lat = lat
		return
	_s += who.speed() * dt
	_s = lerpf(_s, s, 1.0 - exp(-5.0 * dt))
	_lat = lerpf(_lat, lat, 1.0 - exp(-3.0 * dt))


## The route with its corners rounded off: a point on it, and which way it goes there.
func _rail(s: float) -> Array:
	var a: Vector2 = CityMap.line_point(maxf(s - 4.0, 0.0))[0]
	var b: Vector2 = CityMap.line_point(maxf(s, 0.5))[0]
	var c: Vector2 = CityMap.line_point(s + 4.0)[0]
	return [(a + b * 2.0 + c) / 4.0, (c - a).normalized()]


## A point above the route: metres along it, to the right of the centre line, and up.
func _over(s: float, lat: float, up: float) -> Vector3:
	var p := _rail(maxf(s, 5.0))
	var q: Vector2 = p[0] + Vector2(-p[1].y, p[1].x) * lat
	return Vector3(q.x, CityMap.height(q) + up, q.y)


func _aim(from: Vector3, to: Vector3, fov: float, cant := 0.0, near := 0.2) -> void:
	race.cam.position = from
	race.cam.look_at(to, _at(who.visual).basis.y if shot in GOPRO else Vector3.UP)
	race.cam.rotate_object_local(Vector3.BACK, cant)
	race.cam.fov = fov
	race.cam.near = near
	race.cam.h_offset = 0.0


func _shoot(k: float) -> void:
	var b := who
	var x := _at(b.visual)
	var here := _at(b).origin
	var s := _s
	var lat := _lat
	var along: Vector2 = _rail(maxf(s, 5.0))[1]
	var me := here + Vector3.UP * 0.95
	var e := smoothstep(0.0, 1.0, k)
	var z := _side
	var secs := t * BAR
	var buzz := Vector3(sin(secs * 71.0), sin(secs * 93.0 + 1.0), sin(secs * 57.0)) * 0.006 * clampf(b.speed() / 12.0, 0.0, 1.0)
	var tilt := 0.02 * sin(secs * 13.0) + 0.012 * sin(secs * 41.0)
	match shot:
		# strapped to the bike
		"bars": _aim(x * (Vector3(0.0, 1.04, -0.30) + buzz), x * Vector3(0.0, 0.66, -2.4), 98.0, 0.13 * z + tilt, 0.08)
		"face": _aim(x * (Vector3(0.13 * z, 0.97, -0.80) + buzz), x * Vector3(0.0, 1.20, 0.10), 86.0, 0.16 * z + tilt, 0.08)
		"drop": _aim(x * (Vector3(0.24 * z, 0.27, 0.86) + buzz), x * Vector3(0.03 * z, 0.50, -0.90), 88.0, -0.24 * z + tilt, 0.06)
		"tail": _aim(x * (Vector3(0.24 * z, 0.40, 0.20) + buzz), x * Vector3(0.10 * z, 0.66, 3.4), 90.0, 0.20 * z + tilt, 0.06)
		"fork": _aim(x * (Vector3(0.40 * z, 0.22, -1.20) + buzz), x * Vector3(0.0, 0.66, 0.0), 80.0, -0.18 * z + tilt, 0.08)
		# in the air
		"swoop": _aim(_over(s - lerpf(46.0, 4.6, e), lerpf(0.0, lat, e), lerpf(58.0, 1.5, sin(e * PI / 2.0))), _over(s + lerpf(26.0, 3.0, e), lerpf(0.0, lat, e), 1.0), lerpf(58.0, 82.0, e), lerpf(0.55 * z, 0.0, e))
		"crane": _aim(_over(s + lerpf(38.0, 3.9, e), lerpf(0.0, lat + z, e), lerpf(40.0, 0.7, sin(e * PI / 2.0))), me, lerpf(52.0, 66.0, e), lerpf(-0.45 * z, 0.10 * z, e))
		"top":
			var f := Vector3(along.x, 0, along.y)
			race.cam.near = 0.25
			race.cam.fov = 70.0
			race.cam.transform = Transform3D(Basis.looking_at(Vector3.DOWN + f * 0.12, f.rotated(Vector3.UP, z * lerpf(0.75, 0.25, k))), here + f * 1.5 + Vector3.UP * lerpf(7.0, 4.5, k))
		# on the road
		"orbit":
			var off := _round(k, along)
			_aim(_clear(me + Vector3(off.x, 0, off.y) + Vector3.UP * lerpf(1.4, -0.35, e), me), me + Vector3.UP * lerpf(0.0, 0.1, e), 58.0, 0.12 * z)
		"dolly": _aim(_over(s + lerpf(-1.6, 2.0, k), lat - CityMap.side * 2.5, 0.5), me - Vector3.UP * 0.1, 62.0, 0.14 * z)
		"lead": _aim(_over(s + lerpf(4.0, 2.3, k), lat + 0.8 * z, 0.4), me, 64.0, -0.16 * z)
		"curb": _aim(_spot, me, 66.0, 0.2 * z)
		"skid":
			var q := race.photo(b.stop_to, b.stop_turn)
			_aim(Vector3(q.x, CityMap.height(q) + lerpf(0.5, 1.0, e), q.y), me.lerp(here + Vector3.UP * 0.8, e), lerpf(66.0, 50.0, e), 0.1 * z)
		"pose0", "pose1", "pose2":
			var i := int(shot[4])
			var a := b.heading + _turn
			var at := here + Vector3.UP * 0.9
			_aim(at + Vector3(-sin(a), 0, -cos(a)) * (2.5 - 0.5 * k) + Vector3.UP * [-0.5, 0.7, -0.3][i], at + Vector3.UP * 0.1, 56.0, [0.25, -0.2, 0.18][i])


## Where the orbiting camera is, seen from the rider: from behind them round to the front.
func _round(k: float, along: Vector2) -> Vector2:
	var e := smoothstep(0.0, 1.0, k)
	var a := atan2(-along.x, -along.y) + _side * lerpf(2.5, 0.45, e)
	return Vector2(-sin(a), -cos(a)) * lerpf(3.8, 2.5, e)


## Closer in rather than inside a building.
func _clear(from: Vector3, to: Vector3) -> Vector3:
	for i in 8:
		if not race.city.map.blocked(Vector2(from.x, from.z)): break
		from = from.lerp(to, 0.12)
	return from
