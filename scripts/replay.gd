class_name Replay extends Shots
## Your race again. While you ride it writes down where everything is, 30 times a second, and what is heard and said. Afterwards the race stands still and
## its riders, cars and people are put back where they were, with a camera crew that knows what is about to happen.
## Nothing is ridden twice: the same buttons would not give the same race.

const STEP := 2                      # one picture every so many steps of the game
const RATE := 60.0 / STEP
const MOST := int(RATE) * 600        # after ten minutes it stops writing, and there is no replay
const NEAR := 70.0                   # metres from the player. Riders further off keep their pose
const LEAP := 10                     # seconds
const OURS := ["blip", "select", "trophy", "paid", "count"]      # sounds of the menus and the results
const CAMS := [["TV", ""], ["CHASE", "chase"], ["HANDLEBARS", "bars"], ["SELFIE", "face"], ["REAR WHEEL", "drop"], ["SIDECAR", "sidecar"]]
## What the crew likes, and how long they stay on it: seconds.
const TV := {"curb": [3.0, 4.5], "dolly": [2.8, 4.0], "orbit": [3.5, 5.0], "lead": [2.5, 3.5], "swoop": [3.5, 4.5], "top": [2.5, 3.5], "chase": [3.0, 5.0], "bars": [2.5, 3.5], "face": [2.0, 3.0], "drop": [2.0, 3.0], "tail": [2.0, 3.0], "fork": [2.0, 3.0]}
const BIKE := ["pos", "vel", "heading", "state", "skidding", "steer", "tuck", "boost", "fuel", "hop", "_up"]      # what play() changes, to be put back:
const RACE := ["over", "over_time", "time", "countdown", "rush", "shake", "_hero", "_cam_yaw", "_trails"]

class Rider:
	var at: Array[Transform3D] = []            # bike, how it leans, rider: three a picture
	var pose := []                             # two a picture, as in Weld
	var how := PackedVector4Array()            # heading, metres off the ground, speed east and south
	var state := PackedByteArray()             # Bike.S, + 128 in a skid

var on := false                      # playing, not writing
var full := false                    # the race is over
var at := 0.0                        # the picture we are at
var cam := 0                         # which of CAMS
var _ticks := 0
var _riders: Array[Rider] = []
var _cars: Array[Traffic.Car] = []   # everyone who has been on the road,
var _people: Array[Crowd.Ped] = []   # and on the sidewalk
var _you := PackedVector4Array()     # two a picture: time, countdown, rush, shake; steer, tuck, boost, fuel
var _lights := PackedByteArray()
var _notes := []                     # [picture, what, with what], in order
var _said := 0                       # how many of them have been
var _n := -1                         # the picture that is up
var _cuts := []                      # [first picture, shot, side, who]
var _cut := -1
var _saved := []
var _parked := []                    # who was on the sidewalk when the race stopped
var _walking := []                   # [as they are now, as they were]
var _driving := []
var _over_at := 0                    # the last picture before the end of your race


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
		if n == 0 or b.pos.distance_squared_to(p.pos) < NEAR * NEAR:
			for w in b._welds: r.pose.append(w._is)            # not a copy: move() starts a new one every time
		else:
			for k in 2: r.pose.append(r.pose[-2])
		r.how.append(Vector4(b.heading, b.air(), b.vel.x, b.vel.y))
		r.state.append(b.state + (128 if b.skidding else 0))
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
	_n = -1
	_cut = -1
	if _cuts.is_empty(): _plan()
	play(0.0)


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
	if dt > 0.0 and Input.is_action_just_pressed("spin"): next_camera()
	if Input.is_action_just_pressed("opt_next"): leap()
	at = minf(at + dt * RATE, last())
	clock = at / RATE
	var n := mini(int(at), last() - 1)
	while _said < _notes.size() and _notes[_said][0] <= at:
		_perform(_notes[_said])
		_said += 1
	if n != _n: _turn_to(n)
	_between(at - n)
	race._audio()
	_film(dt)


## Ahead, without hearing what is in between. What was left on the road is there all the same.
func leap() -> void:
	var to := minf(at + LEAP * RATE, last() - 1)
	while _said < _notes.size() and _notes[_said][0] <= to:
		if _notes[_said][1] == "stain": race.blood.stain.callv(_notes[_said][2])
		_said += 1
	for n in range(_n + 1, int(to)):
		_put(n)
		race._rub()
	race._draw_marks()
	race.voices.silence()
	at = to
	_cut = -1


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
	race.over = _riders[0].state[n] & 127 in [Bike.S.DONE, Bike.S.WRECKED]
	if not race.over: _over_at = n
	race.over_time = (n - _over_at) / RATE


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
func camera() -> String:
	return CAMS[cam][0]


func next_camera() -> void:
	cam = (cam + 1) % CAMS.size()
	_cut = -1


func chasing() -> bool:
	return shot == "chase"


## Who is filmed from where, for the whole race: they have seen it before.
func _plan() -> void:
	var you := _riders[0]
	var state := func(n: int) -> int: return you.state[clampi(n, 0, last())] & 127
	var go := 0
	while go < last() and state.call(go) == Bike.S.GRID: go += 1
	var end := go
	while end < last() and not state.call(end) in [Bike.S.DONE, Bike.S.WRECKED]: end += 1
	_cuts = [[0, "crane", 1.0, 0]]
	var n := go
	var used := ["", "", ""]
	while n < end:
		var pool := TV.keys().filter(func(s: String) -> bool: return not s in used)
		var next: String = pool.pick_random()
		var until := mini(n + int(randf_range(TV[next][0], TV[next][1]) * RATE), end)
		var fell := n
		while fell < until + int(0.8 * RATE) and fell < end and state.call(fell) == Bike.S.RIDE: fell += 1
		if fell < until + int(0.8 * RATE) and (fell < end or state.call(end) == Bike.S.WRECKED):      # somebody is about to go down: get there first, and stay until they are up
			var early := maxi(n, fell - int(1.4 * RATE))
			if early > n + int(0.6 * RATE): _cuts.append([n, next, _any_side(), _whom(n, early)])
			else: early = n
			_cuts.append([early, "fall", CityMap.side, 0])
			n = fell
			while n < end and state.call(n) != Bike.S.RIDE: n += 1
			n += int(0.5 * RATE)
		else:
			if end - until < int(1.2 * RATE): until = end
			_cuts.append([n, next, _any_side(), _whom(n, until)])
			n = until
		used = [used[1], used[2], next]
	if state.call(end) == Bike.S.DONE: _cuts.append([end, "skid", 1.0, 0])


func _any_side() -> float:
	return [-1.0, 1.0].pick_random()


## You, or now and then somebody who rides with you all the while.
func _whom(from: int, to: int) -> int:
	if randf() > 0.3: return 0
	var near := range(1, _riders.size()).filter(func(i: int) -> bool:
		return [from, (from + to) / 2, to].all(func(n: int) -> bool:
			return _riders[i].state[n] & 127 == Bike.S.RIDE and _riders[i].at[n * 3].origin.distance_to(_riders[0].at[n * 3].origin) < 22.0))
	return 0 if near.is_empty() else near.pick_random()


func _film(dt: float) -> void:
	var now := 0
	while now + 1 < _cuts.size() and _cuts[now + 1][0] <= _n: now += 1
	if _cut != now:
		_cut = now
		who = race.bikes[_cuts[now][3] if cam == 0 else 0]
		_side = _cuts[now][2]
		shot = _cuts[now][1] if cam == 0 else CAMS[cam][1]
		_near = -1
		_follow(0.0)
		_near = maxi(_near, 0)
		if shot in ["curb", "fall"]: _set_down(_middle(now))
		if shot == "chase": race._camera(1.0, true)
	elif cam > 0: shot = CAMS[cam][1]
	if cam == 0 and shot != "chase" and _in_the_way(): shot = "chase"
	if shot in GOPRO + ["sidecar"] and who.state != Bike.S.RIDE and who.state != Bike.S.GRID and who.state != Bike.S.DONE: shot = "chase"
	if shot == "chase":
		race.cam.near = 0.25
		race._camera(maxf(dt, 0.0001))
		return
	_follow(dt)
	var until: float = _cuts[now + 1][0] if now + 1 < _cuts.size() else float(last())
	_shoot(clampf((at - _cuts[now][0]) / maxf(until - _cuts[now][0], 1.0), 0.0, 1.0))


## The picture a camera at the roadside waits for.
func _middle(now: int) -> int:
	var from: int = _cuts[now][0]
	var until: int = _cuts[now + 1][0] if now + 1 < _cuts.size() else last()
	if shot == "curb": return int(lerpf(from, until, 0.62))
	var n := from
	while n < until and _riders[0].state[n] & 127 == Bike.S.RIDE: n += 1
	return n


## On the gutter next to where they will be.
func _set_down(n: int) -> void:
	var p := _riders[race.bikes.find(who)].at[n * 3].origin
	var s := CityMap.near_s(Vector2(p.x, p.z))
	var leg := 0
	while leg < CityMap.LEG_HALF.size() - 1 and CityMap.gate_s[leg + 1] < s: leg += 1
	_side = CityMap.side
	_spot = _over(s + (6.0 if shot == "fall" else 0.0), _side * (CityMap.LEG_HALF[leg] - 0.4), 0.45 if shot == "curb" else 1.1)


## Is the camera inside something?
func _in_the_way() -> bool:
	if shot in GOPRO: return false
	var eye := race.cam.position
	var p := Vector2(eye.x, eye.z)
	if at <= _cuts[_cut][0] + 1.0: return false              # it is still where the last shot left it
	if eye.y < CityMap.height(p) + 25.0 and race.city.map.blocked(p): return true
	for c: Traffic.Car in _driving:
		if c.position.distance_squared_to(eye) > 64.0: continue
		var d := c.transform.affine_inverse() * eye
		if absf(d.x) < c.hw + 0.35 and absf(d.z) < c.hl + 0.35 and d.y < 3.2: return true
	return false


func _shoot(k: float) -> void:
	match shot:
		"fall": _aim(_spot, _at(who).origin.lerp(_at(who.rig).origin, 0.7) + Vector3.UP * 0.5, 72.0, 0.08 * _side)
		"sidecar": _aim(_over(_s + 0.3, _lat - CityMap.side * 2.4, 0.75), _at(who).origin + Vector3.UP * 0.8, 66.0)
		_: super(k)
