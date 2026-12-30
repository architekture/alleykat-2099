extends "res://tests/reel.gd"
## Films three trailers of about two minutes, each about one side of the game: career | custom | streets. Recorded and looked at the way tests/reel.gd is.
## Slower than the reel, on purpose. A shot is up for three seconds or more, unless all that changes in it is one part. Text stays in one place, long enough to be
## read twice. The camera may swing and lean, but the picture turns no quicker than about 26 degrees a second: people get dizzy above that.

const MOVING := ["glide", "flank", "follow", "reveal", "heli"]      # they go where the rider goes: the race director's shots, but closer in
const SPRINT := [[0.0, 2.6], [-3.0, 4.6], [-4.5, 0.6], [-8.0, 3.6], [-10.5, 1.4], [-14.0, 4.4]]      # wide enough apart to stop next to each other
const BEHIND := Vector3(-0.2, -0.1, 0.4)  # from their chest: where a bag is

## Who wears and rides what, by key: what is not here is what everybody starts with.
const LOOKS := {
	"new": {"WHO": "gus"},
	"paid": {"WHO": "gus", "HEADWEAR": "cap_black", "TOP": "shirt_teal", "RIMS": "box_snow", "GRIPS": "grip#ea2a1e", "BAG": "bag_b"},
	"known": {"WHO": "gus", "HEADWEAR": "cap_black", "TOP": "hoodie_teal", "BOTTOM": "work_rail", "SHOES": "hi_red", "FRAME": "keirin_lugs", "BARS": "bull_black", "RIMS": "deep_pair", "CRANKS": "alloy_black", "TIRES": "gum", "GRIPS": "grip#ea2a1e", "BAG": "bag_b"},
	"champ": {"WHO": "gus", "HEADWEAR": "racer_soda", "TOP": "jersey_never", "BOTTOM": "lycra_never", "GLOVES": "glove_check", "SOCKS": "sock_eggs", "SHOES": "roadshoe", "FRAME": "lopro_wind", "BARS": "drop_black", "RIMS": "tri_five", "CRANKS": "disc_carbon", "CHAIN": "shine_chain#f0b020", "TIRES": "slick_letters", "GRIPS": "brass", "BAG": "bag_royal"},
	"vik": {"WHO": "vik", "HEADWEAR": "knit_mustard", "TOP": "shirt_popsicle", "BOTTOM": "cut_black", "GLOVES": "glove_bones", "SOCKS": "sock_quake", "SHOES": "slip_check", "FRAME": "keirin_curl", "BARS": "bull_gold", "RIMS": "deep_blue", "CRANKS": "alloy_gold", "CHAIN": "chain#2c9cff", "TIRES": "gum_blue", "GRIPS": "grip#2478ff", "BAG": "bag_pigeon"},
	"sol": {"WHO": "sol", "HEADWEAR": "none", "TOP": "tank_rag", "BOTTOM": "work_paint", "GLOVES": "glove_splat", "SOCKS": "sock_sprinkles", "SHOES": "hi_tiger", "FRAME": "keirin_speckle", "BARS": "drop_gold", "RIMS": "deep_white", "CRANKS": "steel_heart", "CHAIN": "chain#ff3ca0", "TIRES": "gum_red", "GRIPS": "swirl", "BAG": "bag_mud"},
	"mina": {"WHO": "mina", "HEADWEAR": "racer_gum", "TOP": "shirt_dinos", "BOTTOM": "run_pink", "GLOVES": "glove_zero", "SOCKS": "sock_bugs", "SHOES": "low_powder", "FRAME": "lopro_gas_pearl", "BARS": "drop", "RIMS": "deep", "CRANKS": "alloy_spider", "CHAIN": "chain#f0f0f0", "TIRES": "pink", "GRIPS": "grip#ff50ac", "BAG": "bag_pack"},
	"odarka": {"WHO": "odarka", "HEADWEAR": "racer_probe", "TOP": "jersey_molto", "BOTTOM": "lycra_molto", "GLOVES": "glove_gel", "SOCKS": "sock_aero", "SHOES": "pearl_road", "FRAME": "lopro_mono", "BARS": "drop_aero", "RIMS": "tri_disc", "CRANKS": "disc_mill", "CHAIN": "chain#2c2c34", "TIRES": "pink_white", "GRIPS": "grip#f6f3ea", "BAG": "none"},
	"walker": {"WHO": "walker", "HEADWEAR": "bucket_denim", "TOP": "shirt_bees", "BOTTOM": "cargo_rust", "GLOVES": "glove_signal", "SOCKS": "sock_odd", "SHOES": "low_rider", "FRAME": "beater_milk", "BARS": "chop_gold", "RIMS": "box_polo", "CRANKS": "alloy_blue", "CHAIN": "chain#7ae022", "TIRES": "pink_lime", "GRIPS": "grip#9eea20", "BAG": "bag_pack_wine"},
	"dave": {"WHO": "dave", "HEADWEAR": "cap_pink", "TOP": "wind_bus", "BOTTOM": "run_gold", "GLOVES": "glove_crochet", "SOCKS": "sock_gym", "SHOES": "low_tape", "FRAME": "keirin_dusk", "BARS": "chop_rise", "RIMS": "deep_gold", "CRANKS": "disc", "CHAIN": "chain#ff7a1c", "TIRES": "gum_skin", "GRIPS": "petrol", "BAG": "bag_pack_gold"}}

var tour := CupIntro.new("flat")         # knows how to film a landmark
var lines := []                          # what is written over the shots: [from, until (seconds), text, color]
var gear := []                           # the part that was just put on: [name, what kind of thing, price]
var gear_at := 0.0
var _turned := [-1, 0.0, []]
var extra: Node                          # the standings, or the title card of a cup
var rivals_seen: Bike                    # somebody who stays in the picture, whatever they are in front of
var _parked := []            # who has crossed the line and been told where to stop
var places := {}                         # who rides where, next to the star: see _hold_places
var _lead := {}                          # the star, as the others see them: metres along the route, to the right of the line, and how fast
var _loose := []                         # who fell off, and rides on their own from then on
var _fresh := 0.0                        # when this street was built
var _met := {}                           # everybody on foot who has been looked at
var _seen := {}                          # with TURNS=1: who was where in the last picture
var foe := -1                            # your nemesis, a number in Rival.ROSTER


class Words extends Ink:
	func _draw() -> void:
		if reel.now < 0: return
		var it: Dictionary = reel.items[reel.now]
		if it.shot in ["credits", "logo", "card"]:
			super()
			return
		var W := size.x
		var H := size.y
		if not it.shot in ["menu", "play", "again", "board", "cupcard"]:
			for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)
			if reel.race: txt(CityMap.level.PLACE, W - 14, 7, DIM, 1, 2)
		var since: float = reel.sec - it.at                    # the first pictures of a new place: nobody sits quite right yet
		if "load" in it and since < 0.16 and not it.shot in ["landmark", "menu", "board", "cupcard"]: draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09, minf(1.0, (0.16 - since) / 0.09)))
		var up: float = reel.sec - reel.gear_at
		if it.shot == "bench" and not reel.gear.is_empty() and up >= 0.0:
			var e := pow(maxf(0.0, 1.0 - up * 7.0), 2.0)
			var x := W - 16.0 + 40.0 * e
			big(reel.gear[1], Vector2(x, 34), 1.0, Color(CYAN, 1.0 - e), 2, "small")
			big(reel.gear[0], Vector2(x, 52), 2.4, Color(INK, 1.0 - e), 2, "loud")
			big(reel.gear[2], Vector2(x, 74), 2.0, Color(YEL, 1.0 - e), 2, "loud")
		for l in reel.lines:
			if reel.sec < l[0] or reel.sec >= l[1]: continue
			var in_: float = pow(maxf(0.0, 1.0 - (reel.sec - l[0]) * 4.0), 2.0)
			var out: float = clampf((l[1] - reel.sec) * 5.0, 0.0, 1.0)
			var s := minf(2.6, 2.6 * (W - 70.0) / big_width(l[2], 2.6))
			var half := big_width(l[2], s) / 2.0 + 12.0
			var mid := Vector2(W / 2.0 - 30.0 * in_, H - (45.0 if it.shot == "again" else 19.0))
			var a := (1.0 - in_) * out
			draw_colored_polygon(PackedVector2Array([mid + Vector2(-half + 4, -13), mid + Vector2(half + 4, -15), mid + Vector2(half - 4, 13), mid + Vector2(-half - 4, 15)]), Color(l[3], a))
			big(l[2], mid, s, Color(Color("1c1226"), a), 1, "loud", 0.0, false)


func _init() -> void:
	ink = Words.new()


func _exit_tree() -> void:
	super()
	tour.free()


# ---------------------------------------------------------------- the timeline
## Something written over whatever is added next, for so many bars, from `later` bars into it.
func _write(bars: float, text: String, c := PixelUI.YEL, later := 0.0) -> void:
	var from: float = items[-1].at + items[-1].long + later * bar
	lines.append([from, from + bars * bar, text, c])


## The song starts here. After each of these bars it goes on from another one: [bar, bar of the song].
func _tune(id: String, bpm: float, skips: Array) -> void:
	_music(id, bpm)
	var start: float = items[-1].at + items[-1].long
	for j in skips: jumps.append([start + j[0] * bar, j[1] * bar])


func _enter(i: int) -> void:
	super(i)
	var it: Dictionary = items[i]
	if "load" in it: _fresh = sec
	if race and it.shot == "play": _line_out(it)
	if race and race.mode != Race.FILM:
		race.hud.visible = it.shot in ["play", "again"]
		if not race.hud.visible: _cut([shot, it.at / BAR, it.long / BAR])
	if race and "who" in it: who = race.bikes[it.who]
	if race and "side" in it: _side = it.side
	if it.shot == "logo" and "arc" in it:
		shot = "glide"
		who = race.player
		_near = -1                                            # another street than before
		_follow(0.0)
	if not race or shot in ["play", "again"]: return
	_set_down()
	_make_way()
	_line_out(it)


func _ready() -> void:
	super()
	for b in ["AMBIENT", "ANNOUNCER"]: Game.volumes[b] = 8        # a crash may be heard, but not over everything else
	Game.apply_volumes()


func _process(dt: float) -> void:
	super(dt)
	if now < 0 or not is_processing(): return
	var it: Dictionary = items[now]
	var k: float = clampf((sec - it.at) / it.long, 0.0, 1.0)
	if race and (race.mode != Race.FILM and not it.shot in ["play", "again", "logo", "card"] or it.shot == "logo" and "arc" in it):
		_follow(Engine.time_scale / FPS)
		_shoot(k)
	if race:
		_hold_places(Engine.time_scale / FPS)
		_newcomers()
		for b in race.bikes: b._smoke.position.y = 0.1 if sec - _fresh > 1.3 and not b in places else -40.0      # they were put there with a puff, and the pack only looks as if it braked: under the road with it
	if race and it.shot in ["line", "skid", "play"]: _park()
	if it.shot == "bench": _bench_cam(it, k)
	if OS.has_environment("TURNS"):
		_measure(it)
		if race and not it.shot in ["again", "board", "walk"]: _look_for_trouble(it)
	if extra is CupCard:
		extra.t = sec - it.at
		extra.queue_redraw()
		extra.medal.sway(extra.t)


## With TURNS=1: how fast the picture turned at most in every shot of ours, in degrees a second, averaged over a quarter of one.
func _measure(it: Dictionary) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or it.shot in ["play", "again", "menu", "board", "cupcard", "logo"]: return
	if _turned[0] != now:
		if _turned[0] >= 0: print("TURN %5.1f s  %-9s %3d" % [items[_turned[0]].at, items[_turned[0]].shot, _turned[1]])
		_turned = [now, 0.0, []]
	_turned[2].append(cam.global_basis.get_rotation_quaternion())
	if _turned[2].size() > 15: _turned[1] = maxf(_turned[1], rad_to_deg(_turned[2][-1].angle_to(_turned[2].pop_front())) * 4.0)


## Where a camera that stands still is put, once we know where they will be.
func _set_down() -> void:
	if not shot in ["jib", "tele", "line"]: return
	var it: Dictionary = items[now]
	_side = it.get("side", CityMap.side)
	if shot == "line":
		var e := CityMap.leg_dir(CityMap.FINISH)
		var q := CityMap.ROUTE[CityMap.FINISH] + e * 23.0 + e.orthogonal() * 1.0 * _side
		_spot = Vector3(q.x, CityMap.height(q) + 0.8, q.y)
	else:
		var half: float = CityMap.LEG_HALF[clampi(who.gate - 1, 0, CityMap.LEG_HALF.size() - 1)]
		_spot = _over(_s + who.speed() * it.long * it.get("slow", 1.0) * it.get("ahead", 1.35), _side * (half - 0.4), it.get("up", 0.6 if shot == "jib" else 1.5))


## Whatever would come between the camera and them before the next cut is gone before anybody sees it: cars, people, and the other riders.
func _make_way() -> void:
	for b in race.bikes: b.visible = true
	if shot in ["jib", "tele"]:
		var eye := Vector2(_spot.x, _spot.z)
		_send_home(func(q: Crowd.Ped) -> bool: return q.pos.distance_to(eye) < 6.0 or Geometry2D.get_closest_point_to_segment(q.pos, eye, who.pos).distance_to(q.pos) < 2.0)
	if shot == "line":
		for c in race.traffic.cars.duplicate():
			if c.pos.distance_to(Vector2(_spot.x, _spot.z)) > 45.0: continue
			race.traffic.cars.erase(c)
			c.queue_free()
		race.traffic._rebucket()
	if not shot in MOVING: return
	var it: Dictionary = items[now]
	var secs: float = it.long * it.get("slow", 1.0)
	var lines_ := []
	for i in int(secs * 5.0) + 1:
		var t_ := i * 0.2
		var r := _rail(maxf(_s + who.speed() * t_, 5.0))
		var f: Vector2 = r[1]
		var me: Vector2 = r[0] + Vector2(-f.y, f.x) * _lat
		var c := _crew(minf(t_ / secs, 1.0), it)
		lines_.append([me + f * c[0].x + Vector2(-f.y, f.x) * c[0].y, me, c[0]])
	var between := func(p: Vector2, i: int, room: float) -> bool:
		var from: Vector2 = lines_[i][0]
		return Geometry2D.get_closest_point_to_segment(p, from, from.lerp(lines_[i][1], 0.75)).distance_to(p) < room
	for c in race.traffic.cars.duplicate():
		for i in lines_.size():
			if lines_[i][2].z > 3.0: break                       # filmed from over their roofs
			if not between.call(c.pos + c.velocity * i * 0.2, i, 1.6 + maxf(c.hl, c.hw)): continue
			race.traffic.cars.erase(c)
			c.queue_free()
			break
	race.traffic._rebucket()
	var f := who.forward()
	for b in race.bikes:
		if b == who or b == rivals_seen: continue
		var d: Vector2 = b.pos - who.pos
		var at := Vector2(d.dot(f), d.dot(Vector2(-f.y, f.x)))
		b.visible = not lines_.any(func(l: Array) -> bool: return Geometry2D.get_closest_point_to_segment(at, Vector2(l[2].x, l[2].y), Vector2(l[2].x, l[2].y) * 0.35).distance_to(at) < 1.6)


# ---------------------------------------------------------------- cameras
## Where the moving ones are, from the rider: metres ahead, to the right and up from their chest, then the same for what they look at, the lens and the lean.
func _crew(k: float, it: Dictionary) -> Array:
	var e := smoothstep(0.0, 1.0, k)
	var z := _side
	match shot:
		"glide":                                             # part of the way round them. arc: eighths of a turn, 0 = in front, 4 = behind, up to 8 on their left
			var a: float = lerpf(it.arc[0], it.arc[1], lerpf(k, e, 0.4)) * TAU / 8.0
			var d: float = lerpf(it.get("far", [3.4, 3.0])[0], it.get("far", [3.4, 3.0])[1], k)
			var h: float = lerpf(it.get("up", [0.4, 0.1])[0], it.get("up", [0.4, 0.1])[1], k)
			return [Vector3(cos(a) * d, sin(a) * d, h), it.get("on", Vector3.ZERO), it.get("fov", 52.0), it.get("lean", 0.0) * (1.0 - 2.0 * k)]
		"flank": return [Vector3(lerpf(-3.6, 1.4, k), 4.0 * z, lerpf(1.5, 0.5, e)), Vector3(lerpf(1.6, 0.2, k), 0, -0.1), 54.0, 0.05 * z]
		"follow": return [Vector3(lerpf(-5.2, -3.4, e), 1.1 * sin(clock * 0.8), lerpf(1.7, 1.0, e)), Vector3(4.0, 0, 0), 62.0, -0.07 * cos(clock * 0.8)]
		"reveal": return [Vector3(lerpf(-2.8, -9.0, e), 0.9 * z, lerpf(0.1, 4.2, e)), Vector3(lerpf(2.0, 5.0, e), 0, 0), 64.0, 0.0]
	return [Vector3(-8.0 + 2.0 * sin(clock * 0.4), 2.6 * z + sin(clock * 0.3), lerpf(7.0, 5.5, e)), Vector3(2.4, 0, -0.3), 48.0, 0.04 * z]


func _shoot(k: float) -> void:
	var me := _at(who).origin + Vector3.UP * 0.95
	if who.lying(): me = me.lerp(_at(who.rig).origin + Vector3.UP * 0.5, 0.6)      # the bike and whoever was on it, wherever they end up
	var e := smoothstep(0.0, 1.0, k)
	if shot in MOVING:
		var c := _crew(k, items[now])
		var d: Vector2 = (_rail(maxf(_s + 5.0, 5.0))[1] + _rail(maxf(_s - 2.0, 5.0))[1]).normalized()
		var f := Vector3(d.x, 0, d.y)
		var r := Vector3(-d.y, 0, d.x)
		var from: Vector3 = me + f * c[0].x + r * c[0].y + Vector3.UP * c[0].z
		from.y = maxf(from.y, CityMap.height(Vector2(from.x, from.z)) + 0.25)
		_aim(_clear(from, me), me + f * c[1].x + r * c[1].y + Vector3.UP * c[1].z, c[2], c[3])
		return
	match shot:
		"landmark":
			tour.race = race
			tour._sight(CupIntro.SETS[CityMap.city], k)
		"start": _aim(_over(lerpf(16.5, 13.5, e), lerpf(-2.5, 0.8, k) * CityMap.side, lerpf(2.2, 1.2, e)), _over(5.0, 2.6 * CityMap.side, 0.9), 44.0)      # everybody on the grid, from the front
		"jib": _aim(_spot + Vector3.UP * 4.0 * e, me, clampf(rad_to_deg(2.0 * atan(2.8 / maxf(_spot.distance_to(me), 1.0))), 8.0, 44.0))
		"tele": _aim(_spot, me - Vector3.UP * 0.1, clampf(rad_to_deg(2.0 * atan(1.7 / maxf(_spot.distance_to(me), 1.0))), 6.0, 46.0))
		"line": _aim(_spot, me + Vector3.UP * lerpf(1.4, 0.2, e), lerpf(32.0, 40.0, e), 0.05 * _side)
		_: super(k)


## In the workshop: [to the side of the stand or the rug, how high, how near the wall] of what it looks at, then how far round (eighths of a turn, 0 = from the front),
## how much higher, how far off, and the lens. First and last.
func _bench_cam(it: Dictionary, k: float) -> void:
	var p: Array = range(7).map(func(i: int) -> float: return lerpf(it.cam[0][i], it.cam[1][i], k))
	var at: Vector3 = (Menu.STAND if menu.section == Menu.BIKE else Menu.RIDER) + Vector3(p[0], p[1], p[2])
	var a: float = p[3] * TAU / 8.0
	menu.cam.look_at_from_position(at + Vector3(sin(a) * p[5], p[4], cos(a) * p[5]), at)
	menu.cam.fov = p[6]


# ---------------------------------------------------------------- places
func _strike() -> void:
	super()
	if extra is CupCard: extra.get_parent().free()
	elif extra: extra.free()
	extra = null
	rivals_seen = null
	_parked = []
	gear = []


## Where a part is in Game.PARTS. Clothes go without what kind of thing they are: "bag_b", not "messenger/bag_b".
func _find(cat: String, key: String) -> int:
	for i in Game.PARTS[cat].size(): if Game.PARTS[cat][i][1].get_slice("/", Game.PARTS[cat][i][1].get_slice_count("/") - 1) == key: return i
	push_error("there is no %s %s" % [cat, key])
	return 0


func _look(id: String) -> Dictionary:
	var fit := Save.starters()
	for cat in LOOKS[id]: fit[cat] = LOOKS[id][cat] if cat == "WHO" else _find(cat, LOOKS[id][cat])
	return fit


func _wear(b: Bike, id: String) -> void:
	b.build = _look(id)
	b.racer = Riders.of(b.build.WHO).name.get_slice(" ", 0)
	b.visual.setup(b.build)
	b.rig.setup(b.build)


## Riders already rolling. The first of `cast` is the star; whoever is not in it is one of the rivals. cars: how much of the usual traffic.
func _roll(place_: Array, cast: Array, rows: Array, fast := 14.0, cars := 0.6) -> void:
	_strike()
	race = Race.new(true)
	race.mode = Race.FILM
	race.level = CityMap.LEVELS.find(place_[0])
	race.star = local(place_[0])
	race.rules = Game.DIFFICULTY[1][1].duplicate()
	race.rules.traffic = int(race.rules.traffic * cars)
	race.rules.bars = 3
	if fast < 11.0: race.rules.temper = 0.0
	race.riders = rows.size()
	race.spot = {"at": place(place_[0], place_[1], place_[2]) + 12.0, "speed": fast, "rows": rows}
	add_child(race)
	move_child(race, 0)
	who = race.player
	who.invuln = INF
	who.ai.upright = true
	for i in race.bikes.size():
		race.bikes[i].top = fast + [0.0, 0.3, 0.1, 0.4, 0.2][i % 5]
		if i < cast.size() and cast[i] != "": _wear(race.bikes[i], cast[i])


## A real race, with the computer riding: the race's own camera and everything on the screen, or one of ours and nothing.
func _live(place_: Array, look: String, rows: Array, o := {}) -> void:
	_strike()
	_put_on(look)
	race = Race.new(true)
	race.level = CityMap.LEVELS.find(place_[0])
	race.rules = Game.DIFFICULTY[1][1].duplicate()
	race.rules.bars = 2
	race.rules.traffic = int(race.rules.traffic * o.get("cars", 1.0))
	if place_.size() > 1: race.spot = {"at": place(place_[0], place_[1], place_[2]) + 12.0, "speed": o.get("speed", 13.0), "rows": rows}
	add_child(race)
	move_child(race, 0)
	who = race.player
	who.racer = Riders.of(Game.rider).name.get_slice(" ", 0)
	who.ai.upright = true
	who.invuln = INF
	race.time = o.get("clock", race.time)
	race.age = 7.0
	if "countdown" in o: race.countdown = o.countdown


## The last street, first by a little.
func _home(city: String, look: String, metres: float, clock: float) -> void:
	CityMap.load_level(CityMap.LEVELS.find(city))
	_live(_before_the_line(city, metres), look, SPRINT.map(func(r: Array) -> Array: return [r[0] * 1.6 - (1.5 if r != SPRINT[0] else 0.0), r[1]]), {"clock": clock, "speed": 14.5})


func _before_the_line(city: String, metres: float) -> Array:
	CityMap.load_level(CityMap.LEVELS.find(city))
	var last := CityMap.FINISH
	return [city, last, 1.0 - (metres + 12.0) / (CityMap.near_s(CityMap.ROUTE[last]) - CityMap.near_s(CityMap.ROUTE[last - 1]))]


func _put_on(look: String) -> void:
	var fit := _look(look)
	Game.rider = fit.WHO
	for cat in Game.PARTS: Game.loadout[cat] = fit[cat]


func _sights(city: String) -> void:
	_show_city(city)
	who = race.player


## The workshop, with nothing on the screen.
func _bench(look: String, section: int) -> void:
	_put_on(look)
	_garage()
	menu.ui.visible = false
	menu.section = section
	menu.rig.position = Menu.RIDER
	menu._dress()


## One part after another on the same bike, or the same person. Each is up for as long as the others.
func _parts(bars: float, look: String, cat: String, keys: Array, cam: Array, o := {}) -> void:
	var on_bike: bool = cat in Menu.CATS[Menu.BIKE]
	_add(bars, "bench", {"load": _bench.bind(look, Menu.BIKE if on_bike else Menu.FITS), "cam": cam, "beats": keys.size(), "beat": func(n: int) -> void:
		if n >= keys.size(): return
		var i := _find(cat, keys[n])
		Game.loadout[cat] = i
		if on_bike:
			menu.bike.setup(Game.loadout)
			Game.sfx("clang", -20.0, 1.3 + 0.06 * (n % 4))
		else:
			menu._dress()
			if cat in ["GLOVES", "BAG"]:
				menu.looking = cat
				menu.look_t = 99.0
				menu.fuss[cat] = 1.0
			menu._process(0.0)                                  # whoever has just been put together stands in a heap until somebody poses them
			Game.sfx("blip", -14.0, 0.9 + 0.06 * (n % 4))
		var p: Array = Game.PARTS[cat][i]
		gear = [p[0], Game.on_row(cat), Shop.cash(_price(cat, i))]
		gear_at = sec}.merged(o))


## What it costs somebody who has nothing like it yet.
func _price(cat: String, i: int) -> int:
	return Shop.PRICES.get(Game.PARTS[cat][i][1], Shop.PRICES.get(Game.kind(cat, i), Shop.PRICES.get(cat, [0])))[0]


func _worth(look: String) -> int:
	var fit := _look(look)
	var free := Save.starters()
	return Game.PARTS.keys().reduce(func(sum: int, cat: String) -> int: return sum + (0 if fit[cat] == free[cat] or Game.PARTS[cat][fit[cat]][1] == "none" else _price(cat, fit[cat])), 0)


## Somebody with a slot, money, and so many races of a cup behind them.
func _career_so_far(look: String, money: int, places := [], id := "flat", medals := {}) -> void:
	Save.erase(1)
	Save.open(1)
	Save.mine.money = money
	Save.mine.races = 4 + places.size()
	Save.mine.career.medals = medals
	seed(int(OS.get_environment("CUP_SEED")) + 11)
	Cup.pick(id)
	Cup.enter(id)
	for p in places:
		var all: Array = Save.mine.career.runs[id].field.duplicate()
		all.shuffle()
		all.insert(p - 1, Cup.YOU)
		Cup.record(id, all)
	if not places.is_empty():
		var them: String = Save.mine.career.runs[id].field[3]
		Save.mine.career.runs[id].beef = {them: 11}
		foe = Rival.from(them)
	_put_on(look)
	var fit := Save._keys(Game.loadout)
	for cat in fit: if not fit[cat] in Save.mine.owned[cat]: Save.mine.owned[cat].append(fit[cat])
	Save.write()


func _board(look: String, money: int, places: Array) -> void:
	_strike()
	_career_so_far(look, money, places)
	extra = Standings.new("flat")
	add_child(extra)


## The medal of a cup.
func _medal() -> void:
	extra.go()
	extra.prize.opened = ""                                  # what it opens is on the next three cards


func _card(id: String) -> void:
	_strike()
	var l := CanvasLayer.new()
	l.layer = 3
	extra = CupCard.new()
	extra.cup = id
	extra.medal = GearView.new(Vector2i(576, 864))
	l.add_child(extra.medal)
	l.add_child(extra)
	add_child(l)
	extra.medal.hang_medal(id, 1)
	extra.medal.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _title(bars: float, id: String) -> void:
	_add(bars, "cupcard", {"load": _card.bind(id), "say": "ann_cup_" + id, "sfx": "clang", "db": -6.0, "pitch": 0.6})


## Whatever has just happened in this race, once more, with the race director at the camera. cuts: [seconds, shot, side, number of the rider]
func _again(cuts: Array) -> void:
	race.tape.full = true
	race.tape.start()
	race.tape._plans[0] = cuts.map(func(c: Array) -> Array: return [int(c[0] * Replay.RATE)] + c.slice(1))
	race.tape.watch(0)


## The name of the game, over the ride it ends on.
func _logo(bars: float, text: String, ride := Callable()) -> void:
	_add(bars, "logo", {"text": text, "say": "ann_title", "sfx": "clang", "db": -3.0, "pitch": 0.5}.merged({} if ride.is_null() else {"load": ride, "arc": [6.8, 7.4], "far": [4.2, 3.6]}))


# ---------------------------------------------------------------- career: from $45 to a gold medal
func _career() -> void:
	_tune("race_12", 140.0, [[22, 4], [40, 4]])
	_write(1.9, "$45 TO YOUR NAME.", PixelUI.YEL, 0.1)
	_add(2, "glide", {"load": _roll.bind(["austin", 5, 0.1], ["new"], [[0.0, 2.4]], 8.0, 0.4), "arc": [5.6, 6.2], "far": [5.4, 4.0], "up": [1.2, 0.5]})
	_write(1.9, "THE NAME ISN'T WORTH MUCH EITHER.")
	_add(2, "glide", {"arc": [7.0, 7.6], "far": [3.0, 2.5], "up": [-0.2, 0.2]})
	_add(2, "menu", {"load": _cups, "beats": 4, "beat": func(n: int) -> void: if n == 2: menu._move(1)})
	_write(3, "FOUR CUPS. SIX CITIES EACH.", PixelUI.CYAN, 0.1)
	for city in Cup.ALL.flat.CITIES: _add(1, "landmark", {"load": _sights.bind(city)})
	_title(2, "flat")
	_add(1.5, "start", {"load": func() -> void:
		_career_so_far("new", 45)
		_live(["austin"], "new", [], {"countdown": 3.5})})
	_add(1.5, "play")
	_write(2.8, "NOBODY ASKED HOW YOU GOT THE DAY OFF.", PixelUI.HOT, 0.1)
	_add(3, "glide", {"load": _roll.bind(["cdmx", 3, 0.05], ["new"], PACK), "arc": [6.6, 7.5], "far": [4.4, 3.6], "up": [0.8, 0.2]})
	_add(3, "play", {"load": func() -> void:
		_career_so_far("new", 45)
		_home("cdmx", "new", 14.0, 171.0), "each": _hurry, "behind": 4.0, "few": 5})
	_add(3.25, "menu", {"load": _spend, "beats": 8, "beat": func(n: int) -> void:
		if n == 1: menu._open_rack()
		elif n in [2, 3]: menu._browse(1)
		elif n == 5: menu._take()
		elif n == 6: menu._bought(0)})
	_write(1.7, "RENT CAN WAIT.")
	_add(1.75, "glide", {"load": _roll.bind(["cdmx", 4, 0.0], ["paid"], [[0.0, 2.4]], 10.0, 0.4), "arc": [6.3, 5.8], "far": [2.9, 2.5], "up": [-0.4, -0.45], "on": Vector3(0, 0, -0.15)})
	_add(3.75, "board", {"load": _board.bind("paid", 180, [2, 1, 3])})
	_write(3, "SOMEBODY REMEMBERS YOU.", PixelUI.HOT, 0.1)
	_add(3.25, "glide", {"load": _nemesis, "arc": [0.7, 0.1], "far": [4.2, 3.5], "up": [0.1, 0.3], "pack": {1: [Vector2(-0.35, -1.25), Vector2(-0.35, -1.25), 0.0]}})
	_add(3, "play", {"load": func() -> void:
		_career_so_far("paid", 180, [2, 1, 3])
		_live(["nyc", 6, 0.1], "paid", PACK, {"clock": 88.0}), "beats": 6, "pack": {1: [Vector2(-3.4, 1.3), Vector2(0.3, 1.3), bar]}, "beat": func(n: int) -> void: if n == 2: _knock(1, 1)})
	_write(1.9, "YOU GET A FEW CONTINUES.", PixelUI.CYAN)
	_add(2, "glide", {"load": _roll.bind(["tucson", 3, 0.1], ["paid"], [[0.0, 2.4], [-13.0, 0.5], [-17.0, 0.2]]), "slow": 0.6, "arc": [1.3, 0.8], "far": [4.4, 3.8], "up": [0.6, 0.2], "beats": 4, "beat": func(n: int) -> void: if n == 1: _fall()})
	_write(3, "SAME JOB. NEW ZIP CODE.", PixelUI.YEL, 0.1)
	_add(2.75, "flank", {"load": _roll.bind(["la", 2, 0.2], ["known"], PACK)})
	_add(2.75, "tele", {"load": _roll.bind(["nyc", 11, 0.0], ["known"], PACK)})
	_add(2.5, "glide", {"load": _roll.bind(["tucson", 10, 0.1], ["known"], PACK), "arc": [2.3, 1.6], "far": [4.2, 3.4], "up": [0.9, 0.2]})
	_write(2, "LAST ROUND.", PixelUI.HOT, 0.1)
	_add(2.5, "glide", {"load": _roll.bind(["seattle", 8, 0.1], ["champ"], PACK), "arc": [5.4, 6.3], "far": [3.4, 3.0], "up": [0.2, 0.4]})
	_add(1.25, "line", {"load": func() -> void: _roll(_before_the_line("seattle", 20.0), ["champ"], SPRINT, 14.5)})
	_add(1.25, "skid")
	_add(2, "board", {"load": _board.bind("champ", 210, [2, 1, 3, 1, 4, 1])})
	_add(2.25, "board", {"do": _medal})
	_title(1.75, "rolling")
	_title(1.75, "hills")
	_title(1.5, "grime")
	_logo(3.25, "PROMOTIONS HURT.", _roll.bind(["barcelona", 2, 0.1], ["champ"], PACK, 11.0))


func _cups() -> void:
	_strike()
	_career_so_far("new", 45)
	_garage()
	menu.cheats = null


func _spend() -> void:
	_strike()
	_career_so_far("new", 260)
	_garage()
	menu.section = Menu.BIKE
	menu.row = Menu.CATS[Menu.BIKE].find("RIMS")
	menu.cheats = null


## The two of you, side by side, and not by accident.
func _nemesis() -> void:
	_career_so_far("paid", 180, [2, 1, 3])
	_roll(["nyc", 4, 0.15], ["paid"], [[0.0, 3.0], [-0.35, 1.75], [-9.0, 2.0], [-13.0, 3.2]], 11.5)
	rivals_seen = race.bikes[1]
	var b := race.bikes[1]
	b.build = Rival.outfit(foe)
	b.racer = Rival.ROSTER[foe][0]
	b.visual.setup(b.build)
	b.rig.setup(b.build)


func _fall() -> void:
	who.invuln = 0.0
	who.crash("TRIP", Vector2(-who.forward().y, who.forward().x), 6.0)


# ---------------------------------------------------------------- custom: where the money goes
const WHOLE := [0.0, 0.86, 0.0, 0.0, 0.0, 2.3, 46.0]      # the bike, square on


func _custom() -> void:
	_tune("race_19", 138.0, [[22, 4], [40, 4]])
	_write(1.9, "THIS ONE WAS FREE.")
	_write(1.8, "IT SHOWS.", PixelUI.HOT, 2.1)
	_add(4, "bench", {"load": _bench.bind("new", Menu.BIKE), "cam": [[-0.45, 0.80, 0.0, -0.5, 0.1, 1.3, 46.0], [0.35, 0.95, 0.0, 0.3, 0.2, 1.7, 46.0]]})
	_add(4, "menu", {"load": _shopping, "beats": 8, "beat": func(n: int) -> void:
		if n == 1: menu._swap(1)
		elif n == 2: menu._open_rack()
		elif n in [3, 4]: menu._browse(1)
		elif n == 5: menu._take()
		elif n == 6: menu._bought(0)})
	_write(3.8, "%d FRAMES. ONE OF THEM IS YOURS." % Game.PARTS.FRAME.size(), PixelUI.CYAN)
	_parts(4, "known", "FRAME", ["beater_milk", "keirin_speckle", "lopro_lime", "lopro_gas_pearl"], [[-0.05, 0.86, 0.0, -0.35, 0.10, 2.0, 46.0], [0.05, 0.86, 0.0, 0.35, 0.05, 1.9, 46.0]])
	_parts(3, "mina", "RIMS", ["deep_blue", "tri_five", "tri_disc"], [[0.42, 0.78, 0.0, 0.7, 0.10, 1.25, 46.0], [0.46, 0.78, 0.0, 0.2, 0.05, 1.15, 46.0]])
	_write(2.8, "YES, IT CHANGES HOW IT RIDES.")
	_parts(3, "vik", "CRANKS", ["steel_heart", "alloy_red", "disc_saw"], [[-0.02, 0.70, 0.0, -0.6, 0.12, 0.85, 46.0], [0.0, 0.70, 0.0, 0.0, 0.05, 0.80, 46.0]])
	_parts(2, "sol", "BARS", ["bull_gold", "drop_aero"], [[0.46, 1.36, 0.0, 1.5, 0.30, 0.90, 46.0], [0.46, 1.36, 0.0, 0.9, 0.22, 0.85, 46.0]])
	_parts(2, "walker", "GRIPS", ["swirl", "petrol"], [[0.40, 1.38, 0.05, 0.9, 0.25, 0.75, 46.0], [0.40, 1.38, 0.05, 0.6, 0.20, 0.70, 46.0]])
	_add(2, "follow", {"load": _roll.bind(["barcelona", 2, 0.1], ["odarka"], [[0.0, 2.4]], 12.0, 0.5)})
	_add(2, "glide", {"arc": [6.4, 5.8], "far": [2.6, 2.3], "up": [-0.3, -0.35], "on": Vector3(0, 0, -0.2)})
	_write(3.8, "DRESS FOR THE JOB YOU'LL BE LATE TO.", PixelUI.HOT)
	_parts(4, "dave", "HEADWEAR", ["cone_wreck", "knit_ski", "racer_apple", "helmet_melon"], [[0.0, 1.62, 0.0, 0.5, 0.05, 1.15, 40.0], [0.0, 1.62, 0.0, -0.2, 0.0, 1.05, 40.0]])
	_parts(4, "sol", "TOP", ["shirt_guppies", "wind_hilite", "jersey_post", "hoodie_door"], [[0.0, 1.20, 0.0, -0.5, 0.05, 1.75, 42.0], [0.0, 1.20, 0.0, 0.3, 0.05, 1.65, 42.0]])
	_parts(2, "mina", "GLOVES", ["glove_stop", "glove_bolt"], [[0.0, 1.27, 0.0, 0.2, 0.12, 1.15, 40.0], [0.0, 1.27, 0.0, -0.1, 0.12, 1.05, 40.0]])
	_parts(2, "vik", "SOCKS", ["sock_eggs", "sock_quake"], [[0.0, 0.32, 0.0, 0.8, 0.25, 1.35, 40.0], [0.0, 0.32, 0.0, 0.5, 0.20, 1.25, 40.0]])
	_parts(2, "walker", "SHOES", ["low_lawn", "slip_fire"], [[0.0, 0.16, 0.0, -0.8, 0.30, 1.05, 40.0], [0.0, 0.16, 0.0, -0.5, 0.25, 0.95, 40.0]])
	_parts(3, "odarka", "BAG", ["bag_thanks", "bag_abc", "bag_pack"], [[0.0, 1.24, 0.0, 0.3, 0.10, 1.60, 42.0], [0.0, 1.24, 0.0, -0.1, 0.10, 1.50, 42.0]])
	_write(2.6, "YOU CAN BRING THE DOG.", PixelUI.CYAN, 0.1)
	_add(2.75, "glide", {"load": _roll.bind(["paris", 5, 0.05], ["mina", "walker"], [[0.0, 1.8], [5.5, 3.0]], 9.0, 0.4), "fov": 42.0, "arc": [4.7, 5.3], "far": [1.9, 1.6], "up": [0.5, 0.4], "on": BEHIND, "do": func() -> void: Game.sfx("bark", -8.0)})
	_add(2.25, "glide", {"load": _roll.bind(["lisbon", 2, 0.05], ["dave"], [[0.0, 2.2]], 9.0, 0.4), "fov": 42.0, "arc": [5.2, 4.6], "far": [1.9, 1.6], "up": [0.5, 0.45], "on": BEHIND})
	for k in [["seoul", 2, 0.05, "vik", [0.9, 1.6]], ["tokyo", 1, 0.25, "sol", [6.4, 7.2]], ["melbourne", 4, 0.0, "odarka", [2.0, 1.2]]]:
		_write(2.5, "ALL OF THIS: %s" % Shop.cash(_worth(k[3])), INKS[k[3]], 0.1)
		_add(2.66, "glide", {"load": _roll.bind([k[0], k[1], k[2]], [k[3]], [[0.0, 2.4], [-7.0, 1.6], [-10.0, 3.4]], 11.5, 0.5), "arc": k[4], "far": [3.6, 2.9], "up": [0.5, 0.0]})
	_write(4.5, "FIRST PLACE PAYS $%d." % Shop.PURSE[0], PixelUI.HOT, 0.3)
	_add(2.52, "walk", {"load": _roll.bind(["rome", 4, 0.1], ["dave", "vik", "sol", "mina", "walker", "odarka"], SIX, 9.0), "do": _line_up, "slow": 0.7, "close": -0.6})
	_add(2.5, "glide", {"load": _roll.bind(["valparaiso", 6, 0.1], ["dave", "vik", "sol", "mina", "walker", "odarka"], SIX, 10.0, 0.4), "arc": [7.2, 7.8], "far": [6.0, 5.0], "up": [1.2, 0.5]})
	_add(2, "reveal", {"side": 1.0})
	_logo(3, "YOUR SAVINGS HAD A GOOD RUN.")


## Money, and nothing to show for it.
func _shopping() -> void:
	_strike()
	_career_so_far("new", 1165)
	_garage()
	menu.section = Menu.BIKE
	menu.row = 0
	menu.cheats = null


## All of them on foot, coming at us.
func _line_up() -> void:
	_stand([["sol", 0.0, 0.0, 0.0], ["vik", 0.95, 0.5, 1.7], ["mina", -0.95, 0.5, 0.6], ["dave", 1.9, 1.0, 2.9], ["odarka", -1.9, 1.0, 2.2], ["walker", 2.85, 1.5, 1.1]].map(func(k: Array) -> Array: return ["gus"] + k.slice(1)), 30.0)
	for i in rigs.size(): rigs[i].rig.setup(_look(["sol", "vik", "mina", "dave", "odarka", "walker"][i]))


# ---------------------------------------------------------------- streets: how a race goes
func _streets() -> void:
	_tune("race_9", 158.0, [[24, 4], [44, 4]])
	_write(1.9, "TEN RIDERS. ONE FINISH LINE.")
	_add(2, "start", {"load": _live.bind(["nyc"], "vik", [], {"countdown": 3.99})})
	_add(2, "play")
	_add(2.5, "heli", {"load": _roll.bind(["paris", 3, 0.5], ["vik"], PACK)})
	_add(2.5, "glide", {"load": _roll.bind(["barcelona", 2, 0.0], ["odarka"], PACK), "arc": [6.2, 7.0], "far": [4.2, 3.4]})
	_write(2.9, "DRAFT. LET SOMEBODY ELSE DO THE WORK.", PixelUI.CYAN, 0.1)
	_add(3, "flank", {"load": func() -> void: _roll(["melbourne", 3, 0.5], ["mina"], [[0.0, 2.2], [2.7, 2.2], [-9.0, 2.2], [-12.0, 3.0]], 13.5), "pack": {1: [Vector2(2.7, 0.0), Vector2(2.7, 0.0), 0.0]}})
	_add(3, "play", {"load": _live.bind(["warsaw", 6, 0.0], "mina", PACK, {"clock": 52.0}), "pack": {1: [Vector2(3.0, 0.1), Vector2(3.0, 0.1), 0.0]}})
	_write(2.9, "U-LOCKS ALSO LOCK BIKES.", PixelUI.HOT, 0.1)
	_add(3, "glide", {"load": _roll.bind(["nyc", 4, 0.2], ["sol"], [[0.0, 2.4], [-2.8, 3.7], [-5.5, 0.6], [-8.0, 2.1], [-11.0, 0.8]]), "arc": [0.5, -0.1], "far": [4.4, 3.7], "slow": 0.6, "beats": 6, "beat": func(n: int) -> void: if n == 2: _knock(1, 1),
		"pack": {1: [Vector2(-2.8, 1.3), Vector2(0.3, 1.3), bar]}, "do": func() -> void: rivals_seen = race.bikes[1]})
	_add(4, "play", {"load": _live.bind(["london", 7, 0.0], "sol", PACK, {"clock": 111.0}), "beats": 8, "beat": func(n: int) -> void: if n in [1, 5]: _knock(1 + n / 5, 1 if n == 1 else -1),
		"pack": {1: [Vector2(2.6, 1.3), Vector2(0.3, 1.3), bar * 0.5], 2: [Vector2(9.0, -1.3), Vector2(0.3, -1.3), bar * 2.5]}})
	_write(2.4, "HOP OVER THINGS. SOME THINGS ARE PEOPLE.", PixelUI.YEL, 0.1)
	_add(2.5, "glide", {"load": _roll.bind(["la", 2, 0.2], ["walker"], [[0.0, 2.4], [40.0, 2.4], [-12.0, 3.0]]), "arc": [1.7, 1.3], "far": [4.6, 4.2], "up": [-0.1, -0.3], "slow": 0.5, "do": func() -> void: _hurdle(1, 14.0), "each": func() -> void:
		_straight()
		_hop_it()})
	_add(3.5, "play", {"load": _live.bind(["seattle", 8, 0.1], "walker", [[0.0, 2.6], [17.0, 2.6], [26.0, 2.6], [5.0, 0.8], [-3.0, 3.9], [-6.0, 1.3]], {"clock": 120.0}), "beats": 7, "beat": func(n: int) -> void: if n in [1, 4]: _trip(1 + n / 4), "each": _hop_it,
		"pack": {1: [Vector2(17.0, 0.0), Vector2(17.0, 0.0), 0.0], 2: [Vector2(26.0, 0.0), Vector2(17.0, 0.0), bar * 2.0]}})
	_write(3, "RED MEANS SOMETHING TO SOMEBODY.", PixelUI.CYAN, 0.1)
	_add(2.5, "follow", {"load": _roll.bind(["nyc", 6, 0.1], ["dave"], PACK, 13.0, 1.8)})
	_add(2.5, "glide", {"load": _roll.bind(["jakarta", 5, 0.7], ["dave"], PACK, 13.0, 1.6), "arc": [0.9, 0.2], "far": [4.2, 3.4], "up": [0.6, 0.2]})
	_add(3, "play", {"load": _live.bind(["cdmx", 3, 0.0], "dave", PACK, {"clock": 66.0, "cars": 1.4})})
	_write(2.6, "UPHILL, YOU SUFFER.", PixelUI.YEL, 0.1)
	_add(2.75, "tele", {"load": _roll.bind(["lisbon", 5, 0.15], ["mina"], PACK, 8.5)})
	_write(2.6, "DOWNHILL, EVERYBODY DOES.", PixelUI.HOT, 0.1)
	_add(2.75, "follow", {"load": _roll.bind(["valparaiso", 6, 0.02], ["mina"], PACK, 16.0)})
	_add(2.5, "glide", {"load": _roll.bind(["pittsburgh", 4, 0.05], ["walker"], PACK, 14.0), "arc": [6.9, 6.1], "far": [3.6, 3.2]})
	_add(3, "play", {"load": _live.bind(["hongkong", 2, 0.2], "vik", PACK, {"clock": 74.0}), "beats": 6, "pack": {1: [Vector2(-3.4, 1.3), Vector2(0.3, 1.3), bar]}, "beat": func(n: int) -> void:
		if n == 2: _knock(1, 1)
		elif n == 4: _fall()})
	_write(2.8, "THEN WATCH IT AGAIN.", PixelUI.CYAN, 0.1)
	_add(3, "again", {"do": func() -> void: _again([[0.0, "lead", 1.0, 0], [2.4, "fall", CityMap.side, 0]])})
	_write(3, "RAIN. SNOW. SAME EXCUSES.", PixelUI.YEL, 0.1)
	_add(2.5, "glide", {"load": _roll.bind(["seattle", 5, 0.1], ["odarka"], PACK), "arc": [6.9, 6.2]})
	_add(2.5, "jib", {"load": _roll.bind(["montreal", 5, 0.0], ["sol"], PACK)})
	_add(3, "reveal", {"load": _roll.bind(["kigali", 2, 0.1], ["dave"], PACK)})
	_add(2, "face", {"load": _roll.bind(["la", 0, 0.2], ["vik"], PACK), "each": _straight})
	_write(2.8, "LAST ONE HOME BUYS TUBES.", PixelUI.HOT, 0.1)
	_add(2.5, "play", {"load": _home.bind("rome", "vik", 85.0, 183.0)})
	_add(1.5, "line", {"load": func() -> void: _roll(_before_the_line("rome", 20.0), ["vik"], SPRINT, 14.5)})
	_add(1.5, "skid")
	_logo(3, "LOOK BOTH WAYS. PICK ONE.", _roll.bind(["paris", 5, 0.05], ["vik", "sol", "mina", "dave", "walker", "odarka"], SIX, 11.0))


# ---------------------------------------------------------------- the pack
## Metres along the route, metres to the right of it, and the number of the nearest point.
func _whereabouts(p: Vector2, near := -1) -> Array:
	var line := CityMap.line
	var from := maxi(near - 12, 1) if near >= 0 else 1
	var to := mini(near + 13, line.size()) if near >= 0 else line.size()
	var best := [0.0, 0.0, 1]
	var least := INF
	for i in range(from, to):
		var q := Geometry2D.get_closest_point_to_segment(p, line[i - 1], line[i])
		if q.distance_squared_to(p) >= least: continue
		least = q.distance_squared_to(p)
		best = [CityMap.line_s[i - 1] + line[i - 1].distance_to(q) + (minf((p - q).dot((line[i] - line[i - 1]).normalized()), 0.0) if i == 1 else 0.0), (line[i] - line[i - 1]).normalized().cross(p - q), i]
	return best


## Everybody gets a place in the pack and keeps it, so nobody rides through anybody, or up to the lens. "pack" in a shot: {number: [[metres ahead of the star,
## metres to their right], the same at the end, seconds until then]} for those who are up to something.
func _line_out(it: Dictionary) -> void:
	if "load" in it:
		places.clear()
		_loose.clear()
		_lead.clear()
		for w in race.find_children("*", "CPUParticles3D", false, false):      # through a long lens a flake just in front of it is as big as a head
			var m: StandardMaterial3D = w.mesh.surface_get_material(0) as StandardMaterial3D
			if m == null: continue
			m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
			m.distance_fade_min_distance = 9.0 if shot in ["jib", "tele"] else 1.5
			m.distance_fade_max_distance = 14.0 if shot in ["jib", "tele"] else 3.0
	if who.state != Bike.S.RIDE: return
	_take_places(it)
	who.ai.hold(_lead.lat, 99.0)                             # not offset_of: a rider who has only just been put here does not know yet where along the route that is
	var secs: float = it.long * it.get("slow", 1.0)
	var ways := []                                          # where everybody is going to be, five times a second
	for i in int(secs * 5.0) + 2:
		var t_ := i * 0.2
		var all := {who: _spot_at(_lead.s + _lead.v * t_, _lead.lat)}
		for b in places: all[b] = _spot_at(_lead.s + _lead.v * t_ + places[b].at + places[b].drift * t_, places[b].lane)
		ways.append(all)
	for b in race.bikes: b.visible = true
	if shot in MOVING or shot in ["tele", "jib"]:
		for i in ways.size():
			var me: Vector2 = ways[i][who][0]
			var f: Vector2 = ways[i][who][1]
			var k := minf(i * 0.2 / secs, 1.0)
			var eye := Vector2(_spot.x, _spot.z)
			if shot in MOVING:
				var then := clock
				clock += k * it.long                              # some of them sway
				var c: Vector3 = _crew(k, it)[0]
				clock = then
				if c.z > 3.0: continue
				eye = me + f * c.x + Vector2(-f.y, f.x) * c.y
			elif shot == "jib" and k > 0.5: continue           # over their heads by now
			for b in places:
				if b == rivals_seen or "to" in places[b]: continue
				var at: Vector2 = ways[i][b][0]
				if Geometry2D.get_closest_point_to_segment(at, eye, eye.lerp(me, 0.75)).distance_to(at) < (1.4 if shot in MOVING else 0.9) or shot in MOVING and at.distance_to(eye) < (3.2 if it.shot == "logo" else 2.1): b.visible = false
	for c in race.traffic.cars.duplicate():
		if c.pos.distance_to(who.pos) > 160.0 or not _in_the_way(c, ways): continue
		race.traffic.cars.erase(c)
		c.queue_free()
	race.traffic._rebucket()
	_met.clear()
	var eyes := []
	if shot in MOVING or shot in ["tele", "jib", "line"]:
		for i in ways.size():
			var me: Vector2 = ways[i][who][0]
			var f: Vector2 = ways[i][who][1]
			var c := Vector3.ZERO
			if shot in MOVING: c = _crew(minf(i * 0.2 / secs, 1.0), it)[0]
			if c.z > 3.0: continue
			eyes.append([me + f * c.x + Vector2(-f.y, f.x) * c.y if shot in MOVING else Vector2(_spot.x, _spot.z), me])
	_send_home(func(q: Crowd.Ped) -> bool:
		for i in ways.size() - 1:
			for b in ways[i]:
				if Geometry2D.get_closest_point_to_segment(q.pos, ways[i][b][0], ways[i + 1][b][0]).distance_to(q.pos) < (1.6 if b == who else 1.2): return true
		for i in eyes.size() - 1:                            # the strip of street between the camera and the star
			if Geometry2D.get_closest_point_to_segment(q.pos, eyes[i][0], eyes[i + 1][0]).distance_to(q.pos) < 1.4: return true
			var strip := PackedVector2Array([eyes[i][0], eyes[i + 1][0], eyes[i + 1][1], eyes[i][1]])
			for d in [-4.0, -2.0, 0.0, 2.0, 4.0]: if Geometry2D.is_point_in_polygon(q.pos + (eyes[i + 1][1] - eyes[i][1]).normalized() * d, strip): return true      # they walk on meanwhile
		return false)
	for q in race.crowd.peds: _met[q] = true


## People on foot who would be ridden over, or stand in front of the camera. Moving them is no use: whoever walks is put back on their pavement at the next tick.
func _send_home(unwanted: Callable) -> void:
	race.crowd.peds.assign(race.crowd.peds.filter(func(q: Crowd.Ped) -> bool: return not unwanted.call(q)))
	race.crowd._bucket()
	race.crowd._show()


## Whoever turns up later does so far down the road, and not where the riders are going.
func _newcomers() -> void:
	if _lead.is_empty() or race.crowd.peds.all(func(q: Crowd.Ped) -> bool: return q in _met): return
	var lanes := [_lead.lat]
	for b in places: lanes.append(places[b].now)
	_send_home(func(q: Crowd.Ped) -> bool:
		if q in _met: return false
		_met[q] = true
		var lat: float = _whereabouts(q.pos)[1]
		return lanes.any(func(l: float) -> bool: return absf(l - lat) < 1.5))


func _in_the_way(c: Node, ways: Array) -> bool:
	for i in ways.size():
		for b in ways[i]:
			var f: Vector2 = ways[i][b][1]
			var along: bool = absf(c.facing.dot(f)) > 0.7
			for p in [c.pos, c.pos + c.velocity * i * 0.2]:     # whether it waits or drives on
				var d: Vector2 = p - ways[i][b][0]
				if absf(d.dot(f)) < (c.hl if along else c.hw) + 2.5 and absf(d.cross(f)) < (c.hw if along else c.hl) + 0.8: return true
	return false


func _spot_at(s: float, lat: float) -> Array:
	var r := _rail(maxf(s, 5.0))
	return [r[0] + r[1] * minf(s - 5.0, 0.0) + Vector2(-r[1].y, r[1].x) * lat, r[1]]      # the grid is before the first point


func _take_places(it: Dictionary) -> void:
	var w := _whereabouts(who.pos)
	_lead = {"s": w[0], "lat": w[1], "v": who.speed(), "near": w[2]}
	for b in race.bikes:
		if b == who or b in _loose or b in places or b.state != Bike.S.RIDE: continue
		var o := _whereabouts(b.pos)
		var at: float = o[0] - w[0]
		var p := {"at": at, "lane": o[1], "now": o[1], "drift": 0.0}
		if it.shot == "play":                                 # the race's own camera is right behind: nobody else there. And we are the faster ones
			p.drift = -0.8
			if at < -1.0 and "load" in it: p.at -= it.get("behind", 9.0)
			elif at < -1.0: p.drift = -3.5
		if race.bikes.find(b) >= it.get("few", 99): p.at -= 45.0      # the rest of them come in later
		b.invuln = INF                                        # and nobody falls over a passer-by
		places[b] = p
	for n in it.get("pack", {}):
		var b := race.bikes[n]
		if not b in places: continue
		var go: Array = it.pack[n]
		places[b].merge({"from": go[0], "to": go[1], "by": maxf(go[2], 0.01), "since": sec}, true)
		places[b].at = go[0].x
		b.invuln = 0.0
		places[b].lane = _lead.lat + go[0].y
		places[b].now = places[b].lane


func _hold_places(dt: float) -> void:
	var it: Dictionary = items[now]
	if not (shot in MOVING or it.shot in ["play", "tele", "jib", "line", "skid", "face"]) or it.shot == "walk": return
	if _lead.is_empty():
		if who.state == Bike.S.RIDE: _take_places(it)
		return
	var w := _whereabouts(who.pos, _lead.near)
	_lead.near = w[2]
	_lead.s += _lead.v * dt
	who.ai._swing_wait = 9.0
	if who.state == Bike.S.RIDE:
		_lead.v = who.speed()
		_lead.s = lerpf(_lead.s, w[0], 1.0 - exp(-8.0 * dt))
		_lead.lat = lerpf(_lead.lat, w[1], 1.0 - exp(-8.0 * dt))
	for i in race.bikes.size():
		var b := race.bikes[i]
		if b == who or b in _loose or not b in places: continue
		if b.state != Bike.S.RIDE:
			places.erase(b)
			_loose.append(b)
			continue
		var p: Dictionary = places[b]
		var lane: float = p.lane
		var at: float = p.at + 0.3 * sin(clock * 0.7 + i * 1.9)
		if "to" in p:
			var k := clampf((sec - p.since) / p.by, 0.0, 1.0)
			var rel: Vector2 = p.from.lerp(p.to, k)
			at = rel.x
			lane = _lead.lat + rel.y
			p.now = lane
		else:
			p.at += p.drift * dt
			if absf(_lead.s + at - w[0]) < 2.6 and absf(lane - w[1]) < 1.25: lane = w[1] + 1.25 * (1.0 if p.now > w[1] else -1.0)
			for o in race.bikes:                                  # round whoever is lying there
				if not o.lying(): continue
				var d: Vector2 = o.middle() - b.pos
				var there: float = p.now + b.forward().cross(d)
				if d.dot(b.forward()) > -2.5 and d.dot(b.forward()) < 16.0 and absf(there - lane) < 1.9: lane = there + 1.9 * (1.0 if p.now > there else -1.0)
			for j in i:                                            # and not into each other
				var o := race.bikes[j]
				if o == who or not o in places or absf(places[o].at - p.at) > 2.4 or absf(places[o].now - lane) > 1.0: continue
				lane = places[o].now + 1.0 * (1.0 if p.now > places[o].now else -1.0)
			p.now = move_toward(p.now, lane, 3.0 * dt)
		var q := _spot_at(_lead.s + at, p.now)
		b.pos = q[0]
		b.vel = q[1] * (_lead.v + p.drift)
		b.heading = atan2(-q[1].x, -q[1].y)
		b.ai.hold(p.now, 9.0)
		b.ai._swing_wait = 9.0


## The next swing of the lock puts them down. They have ridden up by themselves.
func _knock(n: int, side: int) -> void:
	race.bikes[n].balance = 5.0
	race.bikes[n].ai.temper = 0.0
	race.player.swing = 0.0                                   # whatever they were up to themselves
	race.player.swing_cd = 0.0
	race.player.attack(side)


## Down they go, up the road, in front of the star.
func _trip(n: int) -> void:
	var b := race.bikes[n]
	b.vel = Vector2.ZERO
	b.crash("TRIP", Vector2(-b.forward().y, b.forward().x), 1.0)
	b.vel = Vector2.ZERO
	who.ai.hold(who.ai.offset_of(b.pos), 2.0)


## Behind the winner, each on a spot of their own, and on a way there that nobody else needs at the same moment.
func _park() -> void:
	if who.state != Bike.S.DONE: return
	var e := CityMap.leg_dir(CityMap.FINISH)
	var rt := Vector2(-e.y, e.x)
	var line_: Vector2 = CityMap.ROUTE[CityMap.FINISH]
	var lens := race.photo(who.stop_to, who.stop_turn)
	var half: float = CityMap.LEG_HALF[CityMap.FINISH - 1] - 0.9
	for b in race.bikes:
		if b == who or b.state != Bike.S.DONE or b in _parked: continue
		var best := INF
		var goal: Vector2 = b.stop_to
		var x0: float = (b.pos - line_).dot(rt)
		var v: float = maxf(b.speed(), 1.0)
		var d: Vector2 = b.vel.normalized()
		var others := []
		for o in _parked + [who]: others.append(range(13).map(func(i: int) -> Vector2: return _braking(o._stop_from, o._stop_mid, o.stop_to, o._stop_time, o.stop_t + i * 0.2)))
		for back in range(2, 20):
			for j in 13:
				var x := lerpf(-half, half, j / 12.0)
				var p: Vector2 = line_ + e * ((who.stop_to - line_).dot(e) - back) + rt * x
				var far: float = (p - b.pos).dot(e)
				if far < 2.0: continue
				var cost := absf(x - x0) * 0.6 + back * 0.15 + 30.0 * maxf(0.0, absf(x - x0) - far * 0.45)
				cost += 80.0 * maxf(0.0, 1.0 - Geometry2D.get_closest_point_to_segment(p, who.stop_to, lens).distance_to(p) / 1.8)
				var reach_: float = b.pos.distance_to(p)
				for i in 13:
					if cost >= best: break
					var at := _braking(b.pos, b.pos + d * reach_ * 0.5, p, clampf(2.0 * reach_ / v, 0.5, 3.2), i * 0.2)
					for o in others: cost += 60.0 * maxf(0.0, 1.9 - at.distance_to(o[i]))
				if cost < best:
					best = cost
					goal = p
		_parked.append(b)
		b.stop_to = goal
		var reach: float = maxf(b.pos.distance_to(goal), 0.3)
		b._stop_mid = b.pos + d * reach * 0.5
		b._stop_time = clampf(2.0 * reach / v, 0.5, 3.2)
		b._stop_from = b.pos
		b._stop_yaw = b.heading
		b.stop_t = 0.0


## As in Bike._skid_stop.
func _braking(from: Vector2, mid: Vector2, to_: Vector2, secs: float, t_: float) -> Vector2:
	var t1 := clampf(t_ / secs, 0.0, 1.0)
	var u := 1.0 - (1.0 - t1) * (1.0 - t1)
	return from.lerp(mid, u).lerp(mid.lerp(to_, u), u)


## With TURNS=1: riders inside each other or inside a car, right at the lens, or somewhere else from one picture to the next.
func _look_for_trouble(it: Dictionary) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam != race.cam: return
	var found := []
	var here := {}
	for b in race.bikes:
		var at: Vector3 = b.get_global_transform_interpolated().origin
		if not b.visible or not cam.is_position_in_frustum(at + Vector3.UP) and not cam.is_position_in_frustum(at + Vector3.UP * 0.3): continue
		here[b] = at
	for b in here:
		var p := Vector2(here[b].x, here[b].z)
		var f: Vector2 = b.forward()
		if b != who and cam.global_position.distance_to(here[b] + Vector3.UP) < 1.1: found.append("LENS %s  %s" % [b.racer, [places.get(b), _lead, who.speed()]])
		if sec - it.at > 0.16 and b in _seen and _seen[b].distance_to(here[b]) > 0.8: found.append("JUMP %s %.2f" % [b.racer, _seen[b].distance_to(here[b])])
		if b.lying(): continue
		for o in here:
			if o == b or not o.lying() and o.get_instance_id() < b.get_instance_id(): continue
			if o.lying() and b.air() > 0.1: continue
			var d := Vector2(here[o].x, here[o].z) - p
			if absf(d.dot(f)) < 1.5 and absf(d.cross(f)) < 0.5: found.append("INSIDE %s %s%s  ahead %.1f side %.1f, %s" % [b.racer, o.racer, " (down)" if o.lying() else "", d.dot(f), -d.cross(f), [places.get(b), places.get(o)]])
		for c in race.traffic.cars:
			var l: Vector2 = c.to_local2(p)
			if absf(l.x) < c.hw + 0.2 and absf(l.y) < c.hl + 0.5: found.append("CAR %s" % b.racer)
		for q in race.crowd.near(p, 1.5):
			var d: Vector2 = q.pos - p
			if absf(d.dot(f)) < 0.9 and absf(d.cross(f)) < 0.4 and b.air() < 0.5: found.append("FOOT %s %s" % [b.racer, Crowd.KINDS[q.kind][0]])
	var eye := Vector2(cam.global_position.x, cam.global_position.z)
	var star := Vector2(who.global_position.x, who.global_position.z)
	if who in here and cam.global_position.y - who.global_position.y < 2.5:
		for q in race.crowd.peds:
			if Geometry2D.get_closest_point_to_segment(q.pos, eye, star).distance_to(q.pos) < 0.5 and q.pos.distance_to(star) > 0.9: found.append("BLOCK %s" % Crowd.KINDS[q.kind][0])
	_seen = here
	if who.state == Bike.S.RIDE and it.shot != "start" and race.countdown <= 0.0 and sec - it.at > 1.5 and who.speed() < 6.0: found.append("SLOW %s" % who.racer)
	if who.state == Bike.S.RIDE and absf(_whereabouts(who.pos)[1]) > CityMap.LEG_HALF[clampi(who.gate - 1, 0, CityMap.LEG_HALF.size() - 1)]: found.append("OFF THE ROAD %s" % who.racer)
	if sec - it.at > 0.16: for t_ in found: print("TROUBLE %.2f %s: %s" % [sec, it.shot, t_])


## The star keeps to one line down the road, whatever lies there.
func _straight() -> void:
	var f: Vector2 = _rail(maxf(_s, 5.0))[1]
	who.heading = atan2(-f.x, -f.y)
	who.vel = f * who.vel.length()
	who.steer = 0.0
