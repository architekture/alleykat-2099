class_name Replay extends Shots
## Your race again. While you ride it writes down where everything is, 30 times a second, and what is heard and said. Afterwards the race stands still and
## its riders, cars and people are put back where they were, with a race director who knows what is about to happen, to you and to everybody else.
## Nothing is ridden twice: the same buttons would not give the same race.

const STEP := 2                      # one picture every so many steps of the game
const RATE := 60.0 / STEP
const MOST := int(RATE) * 600        # after ten minutes it stops writing, and there is no replay
const EARSHOT := 60.0                # metres. What you heard yourself is on the tape; for the others there is ring()
const LEAP := 10.0                   # seconds
const OURS := ["blip", "select", "trophy", "paid", "count"]      # sounds of the menus and the results
## After the director and the ten riders: what is strapped to your bike, or follows it.
const ANGLES := [["YOUR HANDLEBARS", "bars"], ["YOUR FACE", "face"], ["YOUR REAR WHEEL", "drop"], ["YOUR SIDECAR", "sidecar"], ["RIGHT BEHIND YOU", "chase"]]
## What the crew can do: least and most seconds, and how often it is picked. The first lot looks the way the race goes, the second is about the bike and who is on it.
const CREW := {"heli": [3.5, 5.0, 3.0], "drone": [3.0, 5.0, 3.0], "flank": [3.0, 4.5, 3.0], "reveal": [3.5, 4.5, 2.5], "high": [2.5, 3.5, 1.5], "jib": [3.0, 4.0, 2.0], "long": [3.0, 4.0, 2.0], "swoop": [3.5, 4.5, 1.5],
	"dolly": [2.5, 3.5, 2.0], "orbit": [3.5, 5.0, 2.0], "curb": [3.0, 4.0, 2.0], "top": [2.5, 3.5, 1.0], "bars": [2.0, 3.0, 1.5], "drop": [2.0, 3.0, 1.0], "fork": [2.0, 3.0, 1.0], "face": [1.8, 2.5, 0.6], "lead": [2.0, 3.0, 0.6]}
const TUMBLE := ["fall", "fall", "flank", "heli", "orbit"]      # somebody else goes down
const SAFE := ["drone", "heli", "high"]      # when something is in the way of any other
## Where the camera may stand for a fall: metres further along, on which gutter, how high. The first with nothing in the way all the time it lasts, or else the one with the least.
const STANDS := [[6.0, 1.0, 1.1], [-6.0, 1.0, 1.1], [6.0, -1.0, 1.1], [-6.0, -1.0, 1.1], [5.0, 1.0, 2.9], [-5.0, 1.0, 2.9], [5.0, -1.0, 2.9], [-5.0, -1.0, 2.9], [0.0, 1.0, 4.2]]
const TALL := {"Bus": 3.1, "Van": 2.5}       # metres. All other cars: 1.5
const BIKE := ["pos", "vel", "heading", "state", "skidding", "steer", "tuck", "boost", "fuel", "hop", "_up"]      # what play() changes, to be put back:
const RACE := ["over", "over_time", "time", "countdown", "rush", "shake", "_hero", "_cam_yaw", "_trails"]

class Rider:
	var at: Array[Transform3D] = []            # bike, how it leans, rider: three a picture
	var pose := []                             # two a picture, as in Weld
	var how := PackedVector4Array()            # heading, metres off the ground, speed east and south
	var state := PackedByteArray()             # Bike.S, + 128 in a skid
	var gone := PackedFloat32Array()           # metres along the route
	var home := 1 << 30                        # the picture they finished in

var on := false                      # playing, not writing
var full := false                    # the race is over
var at := 0.0                        # the picture we are at
var view := 0                        # 0 the director, then the riders in _order, then ANGLES
var bare := false                    # no text
var told := 0.0                      # seconds the name of the song, or how to get the text back, stays up
var _ticks := 0
var _riders: Array[Rider] = []
var _cars: Array[Traffic.Car] = []   # everyone who has been on the road,
var _people: Array[Crowd.Ped] = []   # and on the sidewalk
var _you := PackedVector4Array()     # two a picture: time, countdown, rush, shake; steer, tuck, boost, fuel
var _lights := PackedByteArray()
var _notes := []                     # [picture, what, with what], in order
var _said := 0                       # how many of them have been
var _events := []                    # [picture, what, who, by whom or -1, how], everybody's
var _rang := 0
var _rubs := PackedInt32Array()      # the pictures that leave rubber on the road
var _order := []                     # you, then the others as they stood on the grid
var _n := -1                         # the picture that is up
var _plans := {}                     # for each view its cuts, made when it is first wanted
var _cuts := []                      # the ones in use: [first picture, shot, side, who]
var _cut := -1
var _stay := false                   # this spot was looked over beforehand: a car that drives through does not matter
var _hidden := 0.0                   # seconds a car has been between the camera and them
var _saved := []
var _parked := []                    # who was on the sidewalk when the race stopped
var _walking := []                   # [as they are now, as they were]
var _driving := []
var _end := 0                        # the picture your race ended in


func _init() -> void:
	process_physics_priority = 100       # when everybody has moved


func _ready() -> void:
	Game.tape = self


func _exit_tree() -> void:
	if Game.tape == self: Game.tape = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for c in _cars: if is_instance_valid(c) and c.get_parent() == null: c.free()


# ---------------------------------------------------------------- writing it down
func _physics_process(_dt: float) -> void:
	if on or full or race.fly: return
	if race.over and race.over_time > minf(race.results_at(), race.prize_at() + 4.0) or last() >= MOST:
		full = true
		return
	if _ticks % STEP == 0: _take()
	_ticks += 1


## A car has left. It waits here in case it is wanted again.
func keep(c: Traffic.Car) -> void:
	if c.from < 0: c.queue_free()
	else: c.get_parent().remove_child(c)


func note(what: String, with: Array) -> void:
	if on or full or race.fly or what == "sfx" and with[0] in OURS: return
	_notes.append([float(_ticks) / STEP, what, with])


func event(kind: String, data: Dictionary, b: Bike) -> void:
	if on or full or race.fly or not kind in ["crash", "wrecked", "struck", "hop", "person", "finish"]: return
	var by: Bike = data.get("by", b.taken_by if kind in ["crash", "wrecked"] else null)
	_events.append([_ticks / STEP, kind, race.bikes.find(b), race.bikes.find(by), data.get("kind", "")])


func _take() -> void:
	var n := _lights.size()
	var p := race.player
	if n == 0: for b in race.bikes: _riders.append(Rider.new())
	for i in mini(race.bikes.size(), _riders.size()):          # whoever joins later is not in it
		var b := race.bikes[i]
		var r := _riders[i]
		r.at.append(b.transform)
		r.at.append(b.visual.transform)
		r.at.append(b.rig.transform)
		for w in b._welds: r.pose.append(w.pose())
		r.how.append(Vector4(b.heading, b.air(), b.vel.x, b.vel.y))
		r.state.append(b.state + (128 if b.skidding else 0))
		r.gone.append(b.progress())
		if b.state == Bike.S.DONE: r.home = mini(r.home, n)
	for c in race.traffic.cars:
		if c.from < 0:
			c.from = n
			_cars.append(c)
		c.went.append(c.position)
		c.went.append(c.rotation)
	if n % 2 == 0:
		for q in race.crowd.peds:
			if q.seen < 0:
				q.seen = n
				_people.append(q)
			q.was.append(Vector4(q.pos.x, q.pos.y, q.facing.angle(), q.up))
			q.was.append(Vector4(q.tip, q.spin, q.squat, q.read))
			q.was.append(Vector4(q.rage, q.phase, q.go, q.panic))
	_you.append(Vector4(race.time, race.countdown, race.rush, race.shake))
	_you.append(Vector4(p.steer, p.tuck, p.boost, p.fuel))
	_lights.append(int(race.traffic._green(true)) + 2 * int(race.traffic._green(false)))


func last() -> int:
	return _lights.size() - 1


## Is there something to see?
func watchable() -> bool:
	return full and not on and last() > 0 and last() < MOST


# ---------------------------------------------------------------- playing it
func start() -> void:
	on = true
	_saved = race.bikes.map(func(b: Bike) -> Array: return BIKE.map(func(k: String) -> Variant: return b.get(k)))
	_saved.append(RACE.map(func(k: String) -> Variant: return race.get(k)))
	for x: Node in race.bikes + [race.traffic, race.crowd]: x.set_physics_process(false)
	for b in race.bikes: for x: Node3D in [b.visual, b.rig]: x.visible = true
	for c in race.traffic.cars: _stage(c, false)
	_parked = race.crowd.peds
	race.crowd.peds = []
	race.voices.silence()
	race.blood.clean()
	race._trails = {}
	race._marks.clear_surfaces()
	race.hud.flash("", 0.0)
	race._hero = 0.0
	at = 0.0
	_said = 0
	_rang = 0
	_n = -1
	if _order.is_empty(): _look_over()
	watch(view)
	play(0.0)


## Once, before it is shown for the first time.
func _look_over() -> void:
	_order = range(_riders.size())
	_order.sort_custom(func(a: int, b: int) -> bool: return b != 0 and (a == 0 or _riders[a].gone[0] > _riders[b].gone[0]))
	while _end < last() and not _doing(0, _end) in [Bike.S.DONE, Bike.S.WRECKED]: _end += 1
	for n in range(1, last()):
		for i in _riders.size():
			var s := _riders[i].state
			if s[n] < 128 and s[n - 1] < 128 or i > 0 and s[n] & 127 != Bike.S.DONE: continue
			_rubs.append(n)
			break


## Back to the results, and whoever is still out there rides on.
func leave() -> void:
	for i in race.bikes.size():
		var b := race.bikes[i]
		for k in BIKE.size(): b.set(BIKE[k], _saved[i][k])
		b._moved = true                                    # from the replay to here is not a way anybody rode
	for k in RACE.size(): race.set(RACE[k], _saved[-1][k])
	for x: Node in race.bikes + [race.traffic, race.crowd]: x.set_physics_process(true)
	for c in _cars: _stage(c, false)
	for c in race.traffic.cars:
		_stage(c, true)
		race.traffic._show(c)
		c.reset_physics_interpolation()
	race.crowd.peds = _parked
	_walking = []
	_driving = []
	for note_ in _notes.slice(_said): if note_[1] == "stain": race.blood.stain.callv(note_[2])
	race._draw_marks()
	race.voices.silence()
	race.hud.flash("", 0.0)
	race.cam.near = 0.25
	on = false
	race._camera(1.0, true)


func play(dt: float) -> void:
	get_tree().physics_interpolation = false               # everything is put where it belongs for every picture
	if Input.is_action_just_pressed("back") or at >= last():
		leave()
		return
	if dt > 0.0: _buttons()
	told = maxf(0.0, told - dt)
	at = minf(at + dt * RATE, last())
	clock = at / RATE
	var n := mini(int(at), last() - 1)
	while _said < _notes.size() and _notes[_said][0] <= at:
		if _with_you(): _perform(_notes[_said])
		_said += 1
	while _rang < _events.size() and _events[_rang][0] <= at:
		_ring(_events[_rang])
		_rang += 1
	if n != _n: _turn_to(n)
	_between(at - n)
	if who != race.player: race.rush = 0.0
	race._audio()
	_film(dt)


func _buttons() -> void:
	var hit := func(a: String) -> bool: return Input.is_action_just_pressed(a)
	if hit.call("spin") or hit.call("menu_down"): watch(view + 1)
	elif hit.call("menu_up"): watch(view - 1)
	if hit.call("opt_next"): leap(LEAP)
	elif hit.call("opt_prev"): leap(-LEAP)
	elif hit.call("go"): seek(0.0)
	if hit.call("menu_right"): skip_song()
	if hit.call("menu_left"): strip()


func skip_song() -> void:
	race.next_song()
	told = 3.0


func strip() -> void:
	bare = not bare
	told = 2.5 if bare else 0.0


func leap(seconds: float) -> void:
	seek(clampf(at + seconds * RATE, 0.0, last() - 1))


## To another picture, without hearing what is in between. What was left on the road by then is there all the same.
func seek(to: float) -> void:
	var from := _n + 1
	if to < at:
		from = 0
		_said = 0
		_rang = 0
		race.blood.clean()
		race._trails = {}
	while _said < _notes.size() and _notes[_said][0] <= to:
		if _notes[_said][1] == "stain": race.blood.stain.callv(_notes[_said][2])
		_said += 1
	while _rang < _events.size() and _events[_rang][0] <= to: _rang += 1
	for n in _rubs:
		if n < from: continue
		if n >= int(to): break
		_put(n)
		race._rub()
	race._draw_marks()
	race.voices.silence()
	race.hud.flash("", 0.0)
	at = to
	_cut = -1


## Is this about where you are? You can not hear what goes on ten blocks away.
func _with_you() -> bool:
	return who == null or who.position.distance_to(race.player.position) < EARSHOT


## What happened out of your earshot, but in theirs.
func _ring(e: Array) -> void:
	var it := race.bikes[e[2]].position
	var far := it.distance_to(who.position)
	if far > EARSHOT or it.distance_to(race.player.position) < EARSHOT: return
	var loud := -far * 0.45
	match e[1]:
		"crash", "wrecked": Game.sfx("crash", loud, randf_range(0.9, 1.1))
		"struck": Game.sfx("clang", loud, randf_range(0.9, 1.1))
	if e[1] in ["struck", "person"]: Game.sfx("grunt", loud - 5.0, randf_range(0.8, 1.3))


func _perform(what: Array) -> void:
	match what[1]:
		"sfx": Game.sfx.callv(what[2])
		"speak": race.voices.speak.callv(what[2])
		"flash": race.hud.flash.callv(what[2])
		"spray": race.blood.spray.callv(what[2])
		"stain": race.blood.stain.callv(what[2])


## Every bike as it was: what the camera, the sounds and the rubber go by.
func _put(n: int) -> void:
	for i in _riders.size():
		var r := _riders[i]
		var b := race.bikes[i]
		var how := r.how[n]
		b.position = r.at[n * 3].origin
		b.pos = Vector2(b.position.x, b.position.z)
		b.heading = how.x
		b.hop = how.y > 0.0
		b._up = how.y
		b.vel = Vector2(how.z, how.w)
		b.state = r.state[n] & 127 as Bike.S
		b.skidding = r.state[n] > 127


## The next picture: who is in it, and how they stand.
func _turn_to(n: int) -> void:
	_n = n
	_put(n)
	if race._rub(): race._draw_marks()
	for i in _riders.size():
		var b := race.bikes[i]
		for k in 2: b._welds[k].play(_riders[i].pose[n * 2 + k], _riders[i].pose[n * 2 + 2 + k])
		b._smoke.emitting = b.skidding and b.state in [Bike.S.RIDE, Bike.S.DONE]
	for x in [[race.city.lamp_ns, 1], [race.city.lamp_ew, 2]]: Traffic._lamp(x[0], _lights[n] & x[1] > 0)
	_driving = []
	for c in _cars:
		var here := n >= c.from and n < c.from + c.went.size() / 2
		_stage(c, here)
		if here: _driving.append(c)
	var before := {}
	for w in _walking: before[w[0]] = w[1]
	_walking = []
	for q in _people:
		if n < q.seen or n >= q.seen + q.was.size() / 3 * 2: continue
		var g: Crowd.Ped = before.get(q)
		if g == null:
			g = Crowd.Ped.new()
			for k in ["kind", "look", "block", "wear", "size", "tall"]: g.set(k, q.get(k))
		_walking.append([q, g])
	race.crowd.peds.assign(_walking.map(func(w: Array) -> Crowd.Ped: return w[1]))
	race.over = n >= _end
	race.over_time = maxf(0.0, (n - _end) / RATE)


func _stage(c: Traffic.Car, here: bool) -> void:
	if here == (c.get_parent() != null): return
	if here: race.traffic.add_child(c)
	else: c.get_parent().remove_child(c)


## Everybody on their way from this picture to the next, f of it done.
func _between(f: float) -> void:
	RenderingServer.global_shader_parameter_set("between", f)
	for i in _riders.size():
		var r := _riders[i]
		var b := race.bikes[i]
		var far := r.at[_n * 3].origin.distance_squared_to(r.at[_n * 3 + 3].origin) > 9.0      # put back on the road somewhere else
		var g := 0.0 if far else f
		b.transform = r.at[_n * 3].interpolate_with(r.at[_n * 3 + 3], g)
		b.visual.transform = r.at[_n * 3 + 1].interpolate_with(r.at[_n * 3 + 4], g)
		b.rig.transform = r.at[_n * 3 + 2].interpolate_with(r.at[_n * 3 + 5], g)
		b.heading = lerp_angle(r.how[_n].x, r.how[_n + 1].x, g)
		b._shadow.position.y = b._shadow_up - lerpf(r.how[_n].y, r.how[_n + 1].y, g)
	for c: Traffic.Car in _driving:
		var k := (_n - c.from) * 2
		var on_ := k + 3 < c.went.size()
		c.position = c.went[k].lerp(c.went[k + 2], f) if on_ else c.went[k]
		c.rotation = c.went[k + 1] if not on_ else Vector3(lerp_angle(c.went[k + 1].x, c.went[k + 3].x, f), lerp_angle(c.went[k + 1].y, c.went[k + 3].y, f), 0)
	for w in _walking:
		var q: Crowd.Ped = w[0]
		var g: Crowd.Ped = w[1]
		var k := (_n - q.seen) / 2 * 3
		var j := k + 3 if k + 3 < q.was.size() else k
		var e := (_n % 2 + f) / 2.0
		var a := q.was[k].lerp(q.was[j], e)
		var b := q.was[k + 1].lerp(q.was[j + 1], e)
		var c := q.was[k + 2].lerp(q.was[j + 2], e)
		g.pos = Vector2(a.x, a.y)
		g.facing = Vector2.from_angle(lerp_angle(q.was[k].z, q.was[j].z, e))
		g.up = a.w
		g.tip = b.x
		g.spin = q.was[k + 1].y
		g.squat = b.z
		g.read = b.w
		g.rage = c.x
		g.phase = c.y
		g.go = c.z
		g.panic = c.w
	race.crowd._show()
	var y := _you[_n * 2].lerp(_you[_n * 2 + 2], f)
	race.time = y.x
	race.countdown = y.y
	race.rush = y.z
	race.shake = y.w
	y = _you[_n * 2 + 1].lerp(_you[_n * 2 + 3], f)
	for k in 4: race.player.set(["steer", "tuck", "boost", "fuel"][k], y[k])


# ---------------------------------------------------------------- the crew
func views() -> int:
	return 1 + _order.size() + ANGLES.size()


func watch(v: int) -> void:
	view = posmod(v, views())
	if not _plans.has(view):
		if view == 0: _plans[view] = _direct()
		elif view <= _order.size(): _plans[view] = _plan(_order[view - 1], CREW.keys())
		else: _plans[view] = _plan(0, [ANGLES[view - 1 - _order.size()][1]])
	_cuts = _plans[view]
	_cut = -1


func camera() -> String:
	if view == 0: return "RACE DIRECTOR"
	if view > _order.size(): return ANGLES[view - 1 - _order.size()][0]
	return _name(_order[view - 1])


func _name(i: int) -> String:
	return race.bikes[i].racer if i else "YOU"


## Who is on screen: [their place at the moment, name].
func star() -> Array:
	var i := race.bikes.find(who)
	return [_place(i, maxi(_n, 0)), _name(i)]


func _place(i: int, n: int) -> int:
	var score := func(r: Rider) -> float: return 1e6 - r.home if r.home <= n else r.gone[n]
	var mine: float = score.call(_riders[i])
	return 1 + _riders.filter(func(r: Rider) -> bool: return score.call(r) > mine).size()


func chasing() -> bool:
	return shot == "chase"


func _doing(i: int, n: int) -> Bike.S:
	return _riders[i].state[clampi(n, 0, last())] & 127 as Bike.S


func _where(i: int, n: int) -> Vector3:
	return _riders[i].at[clampi(n, 0, last()) * 3].origin


func _off_the_grid() -> int:
	var go := 0
	while go < last() and _doing(0, go) == Bike.S.GRID: go += 1
	return go


## The whole race of one rider, by whoever is in `crew`. When they are home before you are, the director takes over.
func _plan(i: int, crew: Array) -> Array:
	var one := crew.size() == 1
	var n := _off_the_grid()
	var end := n
	while end < last() and not _doing(i, end) in [Bike.S.DONE, Bike.S.WRECKED]: end += 1
	var cuts := [[0, crew[0] if one else "grid", _any_side(), i]]
	if not one: n += int(1.2 * RATE)
	while n < end:
		var next := _pick(crew, cuts)
		var until := end if one else mini(n + _length(next), end)
		var fell := n
		while fell < until + int(0.8 * RATE) and fell < end and _doing(i, fell) == Bike.S.RIDE: fell += 1
		if fell < until + int(0.8 * RATE) and (fell < end or _doing(i, end) == Bike.S.WRECKED):      # about to go down: get there first, and stay until they are up
			var early := maxi(n, fell - int(1.4 * RATE))
			if early > n + int(0.6 * RATE): cuts.append([n, next, _any_side(), i])
			else: early = n
			cuts.append([early, "fall", CityMap.side, i])
			n = fell
			while n < end and _doing(i, n) != Bike.S.RIDE: n += 1
			n += int(0.5 * RATE)
		else:
			if end - until < int(1.2 * RATE): until = end
			cuts.append([n, next, _any_side(), i])
			n = until
	if i == 0:
		if _doing(0, end) == Bike.S.DONE: cuts.append([end, "skid", 1.0, 0])
	elif end < last():
		cuts.append([end, "orbit" if _doing(i, end) == Bike.S.DONE else "fall", _any_side(), i])
		n = end + int(3.5 * RATE)
		if not _plans.has(0): _plans[0] = _direct()
		var now: Array = _plans[0].filter(func(c: Array) -> bool: return c[0] <= n).back()
		if n < last(): cuts.append([n] + now.slice(1))
		cuts.append_array(_plans[0].filter(func(c: Array) -> bool: return c[0] > n))
	return cuts


## The race itself, wherever it happens: what is worth seeing first, best first, then the rest of the time whoever is worth following.
func _direct() -> Array:
	var go := _off_the_grid() + int(1.2 * RATE)
	var found := _highlights(go)
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0] or a[0] == b[0] and a[1] < b[1])      # hit twice: from the first one on
	var in_ := []
	for f in found:
		f[1] = maxi(f[1], go)
		f[2] = mini(f[2], _end)
		if f[0] == 100:                                      # down again before the last time was over: on from there
			for g in in_:
				if g[0] != 100 or f[1] >= g[2] or f[2] <= g[1]: continue
				if f[2] - g[2] < int(1.2 * RATE): g[2] = maxi(g[2], f[2])
				f[1] = maxi(f[1], g[2])
		var breath := int(6.0 * RATE) if f[0] < 80 and f[3] == TUMBLE else 0      # one pile-up at a time, unless you had a hand in it
		if f[2] - f[1] < int(1.2 * RATE) or in_.any(func(g: Array) -> bool: return f[1] < g[2] and f[2] > g[1] or breath > 0 and g[3] == TUMBLE and absi(f[1] - g[1]) < breath): continue
		in_.append(f)
	in_.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	in_.append([0, _end, _end, [], 0])
	var cuts := [[0, "grid", _any_side(), 0]]
	var n := go
	for f in in_:
		while f[1] - n > int(1.5 * RATE):
			var next := _pick(CREW.keys(), cuts)
			var until := n + _length(next)
			if f[1] - until < int(1.5 * RATE): until = f[1]
			cuts.append([n, next, _any_side(), _worth_following(n, until, cuts[-1][3])])
			n = until
		if f[3].is_empty(): break
		cuts.append([n, f[3].pick_random(), _any_side(), f[4]])
		n = f[2]
	if _doing(0, _end) == Bike.S.DONE: cuts.append([_end, "skid", 1.0, 0])
	return cuts


## [how good, first picture, last picture, shots that suit it, who]
func _highlights(go: int) -> Array:
	var all := []
	var s := RATE
	for e in _events:
		var n: int = e[0]
		var i: int = e[2]
		if n < go: continue
		match e[1]:
			"crash", "wrecked":
				var up := n + 1
				while up < last() and not _doing(i, up) in [Bike.S.RIDE, Bike.S.WRECKED]: up += 1
				all.append([100 if i == 0 else 60 + (25 if e[3] == 0 else 0) + (10 if e[4] in ["U-LOCK", "BUS"] else 0), n - int(1.4 * s), up + int(0.4 * s) if i == 0 else mini(up, n + int(2.6 * s)), ["fall"] if i == 0 else TUMBLE, i])
			"struck": all.append([60 if i == 0 or e[3] == 0 else 45, n - int(1.0 * s), n + int(1.6 * s), ["flank", "orbit", "dolly", "drone"], i])
			"hop": all.append([24 if i == 0 else 14, n - int(0.9 * s), n + int(1.4 * s), ["curb", "dolly", "fork"], i])
			"finish": if i > 0 and _place(i, n) <= 3: all.append([96 - _place(i, n), n - int(2.4 * s), n + int(1.6 * s), ["line"], i])
	if _doing(0, _end) == Bike.S.DONE: all.append([99, _end - int(2.4 * s), _end, ["line"], 0])
	var lead := -1
	var mine := 0
	for n in range(go, _end, int(s / 3.0)):
		var order := _order.duplicate()
		order.sort_custom(func(a: int, b: int) -> bool: return _riders[a].gone[n] > _riders[b].gone[n])
		if lead >= 0 and order[0] != lead: all.append([50, n - int(1.8 * s), n + int(1.6 * s), ["drone", "flank", "heli", "long"], order[0]])
		if mine > order.find(0): all.append([36, n - int(1.8 * s), n + int(1.4 * s), ["flank", "drone", "dolly"], 0])
		lead = order[0]
		mine = order.find(0)
		for c in _cars:                                      # that was close
			var k := (n - c.from) * 2
			if k < 0 or k + 3 >= c.went.size(): continue
			for i in _riders.size():
				if c.went[k].distance_squared_to(_where(i, n)) > 9.0 or _doing(i, n) != Bike.S.RIDE: continue
				if ((c.went[k + 2] - c.went[k]) * RATE - (_where(i, n + 1) - _where(i, n)) * RATE).length() > 9.0: all.append([40 if i == 0 else 28, n - int(1.3 * s), n + int(1.5 * s), ["drone", "heli", "long", "reveal"], i])
	return all


## You more than anybody, whoever leads, and those with company. Less often somebody so far from you that nobody is in the street.
func _worth_following(from: int, until: int, last_one: int) -> int:
	var mid := (from + until) / 2
	var odds := []
	for i in _riders.size():
		var w := 3.0 if i == 0 else 1.0
		if _place(i, mid) == 1: w += 1.0
		if range(_riders.size()).any(func(j: int) -> bool: return j != i and _where(i, mid).distance_squared_to(_where(j, mid)) < 81.0): w += 1.5
		if _where(i, mid).distance_to(_where(0, mid)) > 110.0: w *= 0.35
		if i == last_one: w *= 0.5
		if _doing(i, from) != Bike.S.RIDE or _doing(i, until) != Bike.S.RIDE: w = 0.0
		odds.append(w)
	return _draw_lots(odds) if odds.max() > 0.0 else 0


func _pick(crew: Array, cuts: Array) -> String:
	var used := cuts.slice(-3).map(func(c: Array) -> String: return c[1])
	return crew[_draw_lots(crew.map(func(s: String) -> float: return CREW[s][2] * (0.01 if s in used else 1.0)))] if crew.size() > 1 else crew[0]


static func _draw_lots(odds: Array) -> int:
	var x: float = randf() * odds.reduce(func(sum: float, w: float) -> float: return sum + w, 0.0)
	for i in odds.size():
		x -= odds[i]
		if x < 0.0: return i
	return odds.size() - 1


func _length(s: String) -> int:
	return int(randf_range(CREW[s][0], CREW[s][1]) * RATE)


func _any_side() -> float:
	return [-1.0, 1.0].pick_random()


func _film(dt: float) -> void:
	var now := 0
	while now + 1 < _cuts.size() and _cuts[now + 1][0] <= _n: now += 1
	var fresh := _cut != now
	if fresh:
		_cut = now
		who = race.bikes[_cuts[now][3]]
		_side = _cuts[now][2]
		shot = _cuts[now][1]
		_near = -1
		_follow(0.0)
		_near = maxi(_near, 0)
		_stay = false
		if shot in ["curb", "fall", "jib", "long", "line"]: _set_down(now)
		if shot == "chase": race._camera(1.0, true)
	if shot == "chase":
		race.cam.near = 0.25
		if not fresh: race._camera(maxf(dt, 0.0001))
		return
	if not fresh: _follow(dt)
	if shot in GOPRO + ["sidecar"] and not who.state in [Bike.S.RIDE, Bike.S.GRID, Bike.S.DONE]: shot = SAFE[0]
	var until: float = _cuts[now + 1][0] if now + 1 < _cuts.size() else float(last())
	var k := clampf((at - _cuts[now][0]) / maxf(until - _cuts[now][0], 1.0), 0.0, 1.0)
	_shoot(k)
	if view > _order.size() or shot in GOPRO or _stay: return
	_hidden = _hidden + maxf(dt, 0.001) if _behind_a_car() else 0.0
	if fresh and _hidden > 0.0 or _hidden > 0.3: _hidden = 1.0      # one that only drives through the picture may stay
	for s in SAFE:
		if _hidden < 1.0 and not _in_the_way(): break
		shot = s
		_shoot(k)
		_hidden = float(_behind_a_car())


## A camera that stands somewhere: on the gutter next to where they will be, or where they come from.
func _set_down(now: int) -> void:
	var i := race.bikes.find(who)
	var from: int = _cuts[now][0]
	var until: int = _cuts[now + 1][0] if now + 1 < _cuts.size() else last()
	var n := from
	match shot:
		"line":
			var e := CityMap.leg_dir(CityMap.FINISH)
			var q := CityMap.ROUTE[CityMap.FINISH] + e * 13.0 + e.orthogonal() * 3.6 * _side
			_spot = Vector3(q.x, CityMap.height(q) + 0.7, q.y)
			return
		"curb", "jib": n = int(lerpf(from, until, 0.6))
		"fall": while n < until and _doing(i, n) == Bike.S.RIDE: n += 1
	var p := _where(i, n)
	var s := CityMap.near_s(Vector2(p.x, p.z))
	var leg := 0
	while leg < CityMap.LEG_HALF.size() - 1 and CityMap.gate_s[leg + 1] < s: leg += 1
	_side = CityMap.side
	var lat: float = CityMap.LEG_HALF[leg] - 0.4
	if shot == "fall":
		var least := INF
		var about: Array[Traffic.Car] = []                   # only they can be in the way
		for c in _cars:
			for k in range(maxi(from, c.from), mini(until, c.from + c.went.size() / 2), 6):
				if c.went[(k - c.from) * 2].distance_squared_to(p) > 900.0: continue
				about.append(c)
				break
		for st in STANDS:
			var eye := _over(s + st[0], CityMap.side * st[1] * lat, st[2])
			var bad := _spoiled(eye, i, from, until, about)
			if bad >= least: continue
			least = bad
			_spot = eye
			_side = CityMap.side * st[1]
			if bad == 0.0: break
		_stay = least < 0.35
		return
	_spot = _over(s + (-9.0 if shot == "long" else 0.0), _side * lat, {"curb": 0.45, "jib": 0.5, "long": 1.7}[shot])


## How much of the time from one picture to another somebody can not be seen from here. It is all on the tape, so a camera need not find out the hard way.
func _spoiled(eye: Vector3, i: int, from: int, until: int, about: Array[Traffic.Car]) -> float:
	var bad := 0
	var all := 0
	for n in range(from, mini(until, from + int(8.0 * RATE)), 3):
		all += 1
		var them := _where(i, n) + Vector3.UP
		if _walled(eye, them):
			bad += 1
			continue
		for c in about:
			var k := (n - c.from) * 2
			if k < 0 or k + 1 >= c.went.size(): continue
			var there := Transform3D(Basis.from_euler(c.went[k + 1]), c.went[k])
			if _inside(c, there, eye) or _between_us(c, there, eye, them):
				bad += 1
				break
	return float(bad) / maxi(all, 1)


## Is the camera inside something, or is a house between it and them?
func _in_the_way() -> bool:
	var eye := race.cam.position
	var them := _at(who).origin + Vector3.UP
	return _walled(eye, them) or _driving.any(func(c: Traffic.Car) -> bool: return _inside(c, c.transform, eye))


func _walled(eye: Vector3, them: Vector3) -> bool:
	for f in [0.0, 0.2, 0.4, 0.6, 0.8]:
		var q := eye.lerp(them, f)
		if q.y < CityMap.height(Vector2(q.x, q.z)) + 25.0 and race.city.map.blocked(Vector2(q.x, q.z)): return true
	return false


## The camera, in or on a car that stands `there`.
func _inside(c: Traffic.Car, there: Transform3D, eye: Vector3) -> bool:
	if there.origin.distance_squared_to(eye) > 64.0: return false
	var d := there.affine_inverse() * eye
	return absf(d.x) < c.hw + 0.35 and absf(d.z) < c.hl + 0.35 and d.y < TALL.get(c.kind, 1.5) + 1.2      # there may be a sofa on it


func _behind_a_car() -> bool:
	var eye := race.cam.position
	var them := _at(who).origin + Vector3.UP
	return _driving.any(func(c: Traffic.Car) -> bool: return _between_us(c, c.transform, eye, them))


## Does a car that stands `there` hide them?
func _between_us(c: Traffic.Car, there: Transform3D, eye: Vector3, them: Vector3) -> bool:
	if there.origin.distance_to((eye + them) / 2.0) > eye.distance_to(them) / 2.0 + c.hl: return false
	var in_ := there.affine_inverse()
	return AABB(Vector3(-c.hw, 0.3, -c.hl), Vector3(c.hw * 2.0, TALL.get(c.kind, 1.5) - 0.4, c.hl * 2.0)).intersects_segment(in_ * eye, in_ * them.move_toward(eye, 0.8)) != null


func _shoot(k: float) -> void:
	var here := _at(who).origin
	var me := here + Vector3.UP * 0.95
	var e := smoothstep(0.0, 1.0, k)
	var z := _side
	match shot:
		# the way the race goes
		"grid": _aim(_over(_s + lerpf(-10.0, -3.4, e), _lat + 2.4 * z * (1.0 - e), lerpf(5.0, 1.6, e)), _over(_s + 14.0, 0.0, 2.4), lerpf(58.0, 72.0, e))
		"heli": _aim(_over(_s - 19.0 + 5.0 * sin(clock * 0.4), 4.5 * z + 2.0 * sin(clock * 0.27), 15.0), _over(_s + 5.0, _lat * 0.6, 0.6), 44.0, 0.05 * z)
		"drone":
			var sway := sin(clock * 0.9)
			_aim(_over(_s - lerpf(8.5, 5.0, e), _lat * 0.7 + 1.5 * sway, lerpf(4.0, 2.9, e)), _over(_s + 8.0, _lat * 0.8, 0.9), 70.0, -0.10 * cos(clock * 0.9))
		"flank": _aim(_over(_s - lerpf(6.5, 1.5, k), 6.8 * z, lerpf(5.2, 3.6, e)), _over(_s + lerpf(4.0, 1.0, k), _lat, 0.8), 62.0, 0.06 * z)
		"reveal": _aim(_over(_s - lerpf(2.8, 17.0, e), _lat * (1.0 - e) + 0.7 * z, lerpf(0.75, 9.5, e)), _over(_s + lerpf(2.0, 11.0, e), _lat * (1.0 - e), 1.0), 72.0)
		"high":
			var f := Vector3(_rail(maxf(_s, 5.0))[1].x, 0, _rail(maxf(_s, 5.0))[1].y)
			race.cam.near = 0.5
			race.cam.h_offset = 0.0
			race.cam.fov = 50.0
			race.cam.transform = Transform3D(Basis.looking_at(Vector3.DOWN + f * 0.15, f.rotated(Vector3.UP, z * lerpf(0.30, 0.0, k))), _over(_s + 2.0, 0.0, lerpf(34.0, 27.0, k)))
		# from where somebody stands
		"jib": _aim(_spot + Vector3.UP * 8.0 * e, me, 58.0)
		"long": _aim(_spot, me, clampf(rad_to_deg(2.0 * atan(2.6 / maxf(_spot.distance_to(me), 1.0))), 9.0, 58.0))
		"line": _aim(_spot, me + Vector3.UP * lerpf(2.6, 0.8, e), 62.0, 0.05 * z)
		"fall": _aim(_spot, here.lerp(_at(who.rig).origin, 0.7) + Vector3.UP * 0.5, 72.0, 0.08 * _side)
		"sidecar": _aim(_over(_s + 0.3, _lat - CityMap.side * 2.4, 0.75), here + Vector3.UP * 0.8, 66.0)
		_: super(k)
