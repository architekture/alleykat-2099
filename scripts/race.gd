class_name Race extends Node3D
## One point-to-point race: countdown, standings, chase camera, skid marks, results.

signal done(action: String)

var city: City                # one that is already built, or a new one
var traffic := Traffic.new()
var crowd := Crowd.new()
var truce := 0.0               # seconds until a rival may swing at you again
const PAID := 0.5              # seconds after the results: the purse lands,
const COUNTS := 1.5            # and your total starts counting up to it
const PHOTO := Vector3(0.66, 4.5, 1.6)      # the finish: camera angle off the road ahead of you, metres away, metres to the side to leave half the screen for the results
const SLOT := 6               # riders in front of you on the grid
const FILES := [0.48, 0.20, 0.76]      # across the road, as a share of our half: 0 is the centre line, 1 the kerb
var bikes: Array[Bike] = []
var player: Bike
var hud: Hud
var voices := Voices.new(self)
var blood := Blood.new(self)
var tape: Replay               # your races only
var time := 0.0
var age := 0.0                 # seconds since the wheels started turning on this screen; time may start later in the race
var countdown := 3.99
var _hush := 6.0                   # until then the dog says nothing
var over := false
var over_time := 0.0
var seen_at := INF             # when you had enough of the trophy
var finished := 0
var purse := 0                 # what you won
var autopilot := false
enum {PLAY, DEMO, FILM}      # DEMO: the computer plays for whoever walks past. FILM: extras and a set; scripts/film.gd holds the camera
var mode := PLAY
var level := Game.level
var star := -1               # who the camera follows when it is not you: a number in Rival.ROSTER
var spot := {}               # start rolling instead of on the grid: at (metres along the route), speed, rows [[metres ahead of that, metres right of the centre line] for each rider, star first]
var riders := Rival.FIELD
var fly: Flyover              # the way in, while it lasts: nothing starts before it lands
var landed := -1              # the frame it did
var rules: Dictionary = Game.DIFFICULTY[Game.difficulty][1]
var cam := Camera3D.new()
var sky: CPUParticles3D       # rain or snow, kept round the camera
var shake := 0.0
var rush := 0.0              # 0..1 speed effect: slipstream or nutrition bar
var overtaken := 0           # cars that have come past the player from behind
var _cam_yaw := PI
var _hero := 0.0              # 0 chasing the player, 1 in front of them after the finish
var _loops := {}
var _marks := ImmediateMesh.new()
var _trails := {}             # bike -> strip of rubber: [point, half width] or null for a gap
var _best := {}
var stats := {}               # of this race, see _count. Empty once they are saved
var cup := ""                 # the one this race is part of, see Cup


func _init(p_autopilot := false, flyover := false) -> void:
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF      # riders and traffic turn it on for themselves
	autopilot = p_autopilot
	if flyover: fly = Flyover.new(self)


func _ready() -> void:
	get_tree().physics_interpolation = false             # _process turns it on. Whatever is built while it is on gets drawn in the wrong place
	CityMap.load_level(level)
	add_child(Psx.environment(CityMap.level.MOOD))
	add_child(Psx.sun(CityMap.level.MOOD))
	if city:
		add_child(city)
		city.air()
	else:
		city = City.new()
		add_child(city)
		city.build()
	var dyes := Rival.dyes(riders)
	if mode == PLAY: player = _add_bike("YOU", Game.outfit())
	else:
		player = _add_bike(Rival.ROSTER[star][0], Rival.outfit(star, dyes.pop_back()), Rival.ROSTER[star][2])
	player.is_player = true
	player.bars = rules.bars
	if autopilot:
		player.ai = Rival.new(1.0, 0.8, 0.0)
	for k in (_shuffled(Cup.field(cup)) if cup else Rival.lineup(CityMap.city, star)).filter(func(n: int) -> bool: return n != star).slice(0, riders - 1):
		var r: Array = Rival.ROSTER[k]
		var b := _add_bike(r[0], Rival.outfit(k, dyes.pop_back()), r[2])
		b.ai = Rival.new(r[3] * rules.pace, r[4] * rules.temper, 0.0)
		b.top = lerpf(b.top, maxf(b.top, player.top), Rival.KEEN)
		b.voice = "r%d" % k
	var grid: Array = bikes.slice(1, 1 + SLOT) + [player] + bikes.slice(1 + SLOT)
	for i in grid.size():                                # three files in our own half of the road, each a wheel back from the one beside it
		var d := CityMap.leg_dir(1)
		var side: float = FILES[i % 3] * CityMap.LEG_HALF[0] * CityMap.side
		grid[i].place_at(CityMap.ROUTE[0] + d * (8.0 - i * 1.2) + Vector2(-d.y, d.x) * side, atan2(-d.x, -d.y))
		if grid[i].ai: grid[i].ai.hold(side, randf_range(1.5, 3.0))
	if not spot.is_empty(): launch()
	add_child(traffic)
	traffic.target = rules.traffic
	traffic.setup(city, player.pos)
	Weld.finish()
	if mode == PLAY: Psx.mesh("trophies", "Top_austin")       # off the disk now rather than at the finish
	if not spot.is_empty(): clear_way()
	add_child(crowd)
	crowd.setup(self, rules.crowd)
	cam.fov = 68.0
	cam.near = 0.25                                      # further out = finer depth steps in the distance
	cam.far = Psx.MOODS[CityMap.level.MOOD].far
	add_child(cam)
	cam.make_current()
	if CityMap.opt("WEATHER", "") != "":
		sky = Psx.weather(CityMap.level.WEATHER)
		add_child(sky)
	add_child(voices)
	add_child(blood)
	hud = Hud.new()
	hud.race = self
	add_child(hud)
	for id in ["skid", "wind", "chain"]:
		var p := AudioStreamPlayer.new()
		p.stream = Game.stream(id, true)
		p.volume_db = -80.0
		p.bus = "AMBIENT"
		add_child(p)
		p.play()
		_loops[id] = p
	var mi := MeshInstance3D.new()
	mi.mesh = _marks
	var mm := ShaderMaterial.new()
	mm.shader = load("res://shaders/marks.gdshader")
	mi.material_override = mm
	add_child(mi)
	_marks.surface_begin(Mesh.PRIMITIVE_TRIANGLES)           # same for the first skid mark: draw a speck now
	for k in [Vector3.ZERO, Vector3(0, 0, 0.01), Vector3(0.01, 0, 0)]: _marks.surface_add_vertex(player.position + Vector3.UP * 0.04 + k)
	_marks.surface_end()
	if mode == PLAY:
		tape = Replay.new()
		tape.race = self
		add_child(tape)
	if mode == FILM:
		hud.visible = false
		voices.hush = true
	else:
		next_song()
	_camera(1.0, true)


static func _shuffled(a: Array) -> Array:
	a.shuffle()
	return a


func next_song() -> void:
	var s := Game.race_music()
	hud.now_playing = "%s - %s" % [s[2], s[1]]


## Onto the grid, whether the flyover is done or somebody has seen enough of it.
func land() -> void:
	fly = null
	landed = Engine.get_process_frames()
	_camera(1.0, true)


## Everybody already rolling, somewhere along the route.
func launch() -> void:
	var at: float = spot.at
	countdown = 0.0
	time = at / 12.0
	var order: Array = [player] + bikes.filter(func(b: Bike) -> bool: return b != player)
	for i in order.size():
		var b: Bike = order[i]
		var row: Array = spot.rows[i] if i < spot.rows.size() else [-6.0 - 2.4 * i, [1.5, 4.5, 3.0][i % 3]]
		var s: float = maxf(at + row[0], 1.0)
		var p := CityMap.line_point(s)
		var d: Vector2 = p[1]
		var lane: float = row[1] * CityMap.side
		b.place_at(p[0] + Vector2(-d.y, d.x) * lane, atan2(-d.x, -d.y))
		b.gate = 1
		while b.gate < CityMap.FINISH and CityMap.near_s(CityMap.ROUTE[b.gate]) < s + 3.0: b.gate += 1
		b.state = Bike.S.RIDE
		b.vel = d * float(spot.speed)
		b.balance = 100.0
		if b.ai: b.ai.hold(lane, randf_range(1.5, 3.5))


## Nobody starts inside a car, or a second away from one.
func clear_way() -> void:
	for c in traffic.cars.duplicate():
		if bikes.any(func(b: Bike) -> bool: return (c.pos - b.pos).dot(b.forward()) > -9.0 and c.pos.distance_to(b.pos) < 24.0):
			traffic.cars.erase(c)
			c.queue_free()
	traffic._rebucket()


func _add_bike(racer: String, build: Dictionary, cap := Color.WHITE) -> Bike:
	var b := Bike.new()
	b.racer = racer
	b.race = self
	b.physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	add_child(b)
	b.setup(build, cap)
	b.event.connect(_on_event.bind(b))
	bikes.append(b)
	return b


func standings() -> Array:
	var s := bikes.duplicate()
	s.sort_custom(func(a: Bike, b: Bike) -> bool:
		if a.place != b.place and (a.place > 0 or b.place > 0): return a.place > 0 and (b.place == 0 or a.place < b.place)
		if (a.state == Bike.S.WRECKED) != (b.state == Bike.S.WRECKED): return b.state == Bike.S.WRECKED
		return a.progress() > b.progress())
	return s


## Metres behind whoever is leading.
func off_lead(b: Bike) -> float:
	var lead := 0.0
	for o in bikes:
		if o.state != Bike.S.WRECKED: lead = maxf(lead, o.progress())
	return maxf(0.0, lead - b.progress())


## Cars going by: a gust as they pass, and a tally of the ones that came from behind.
func _passing() -> void:
	for car in traffic.near(player.pos, 6.0):
		var d: Vector2 = car.pos - player.pos
		var f := player.vel.normalized() if player.speed() > 2.0 else player.forward()
		var side := signf(d.dot(f))
		var rel: float = (car.velocity - player.vel).dot(f)
		if car.beside * side < 0.0 and absf(rel) > 3.0 and absf(d.cross(f)) < 5.0 and player.state == Bike.S.RIDE:
			Game.sfx("whoosh", -9.0, randf_range(0.42, 0.55) if absf(rel) < 14.0 else randf_range(0.6, 0.75))
			if side > 0.0 and car.facing.dot(f) > 0.7: overtaken += 1
			if absf(d.cross(f)) < 2.6 and randf() < 0.35: voices.driver(car)      # that was close
		car.beside = side


func _physics_process(dt: float) -> void:
	if watching(): return
	if fly: pass
	elif countdown > 0.0:
		var n := int(countdown)
		countdown -= dt
		if int(countdown) != n or countdown <= 0.0:
			Game.sfx("go" if countdown <= 1.0 else "beep", -4.0)
		if countdown <= 1.0:
			countdown = 0.0
			for b in bikes: b.state = Bike.S.RIDE
			_tick("starts")
			hud.flash("GO!", 1.0)
			voices.announce("ann_go", 1)
	else:
		age += dt
		time += dt                        # keeps running after you finish so rivals get real times
		_ridden(dt)
	if over:
		over_time += dt
		if trophy() > 0 and over_time >= prize_at() + 0.1 and over_time - dt < prize_at() + 0.1: Game.sfx("trophy", -2.0, [1.0, 0.944, 0.891][trophy() - 1])
		if purse > 0:
			for cue in [[PAID, "paid", -3.0], [COUNTS, "count", -5.0]]:
				var at: float = results_at() + cue[0]
				if over_time >= at and over_time - dt < at: Game.sfx(cue[1], cue[2])
	truce = maxf(0.0, truce - dt)
	traffic.focus = player.pos
	_passing()
	rush = move_toward(rush, maxf(player.draft, 1.0 if player.fuel > 0.0 and player.state == Bike.S.RIDE else 0.0), dt * 2.5)
	shake = move_toward(shake, 0.0, dt * 1.6)
	_audio()
	_skid_marks()


## Is this the replay?
func watching() -> bool:
	return tape != null and tape.on


func _process(dt: float) -> void:
	if watching():
		tape.play(dt)
		_weather()
		_lamps()
		return
	get_tree().physics_interpolation = true              # everybody moves 60 times a second, and many screens draw twice as often
	RenderingServer.global_shader_parameter_set("between", Engine.get_physics_interpolation_fraction())
	if mode != FILM: _camera(dt, fly != null)
	if fly and fly.shoot(dt): land()
	_weather()
	_lamps()
	if mode == PLAY and over and over_time > prize_at() + 0.4 and over_time < results_at():
		if Input.is_action_just_pressed("accept") or Input.is_action_just_pressed("back"): seen_it()
	elif mode == PLAY and over and over_time > results_at() + 0.4:
		if Input.is_action_just_pressed("accept"): done.emit("standings" if cup else "retry")
		elif Input.is_action_just_pressed("back"): done.emit("standings" if cup else "garage")
		elif Input.is_action_just_pressed("erase") and can_continue(): done.emit("retry")
		elif Input.is_action_just_pressed("spin") and tape.watchable(): tape.start()


## The three lights over the start count with the numbers, then turn green.
func _lamps() -> void:
	Psx.gate().set_shader_parameter("lamps", 0 if fly else 4 - int(countdown) if countdown > 1.0 else 4)


## Rain and snow come along with the camera.
func _weather() -> void:
	if sky: sky.position = cam.position - cam.basis.z * (5.0 + player.speed() * (0.9 if CityMap.level.WEATHER == "snow" else 0.35)) + Vector3.UP * (4.5 if CityMap.level.WEATHER == "snow" else 6.0)


## Your dog has seen that. Not every time, and then nothing for a while: it is not that kind of dog.
const QUIET := 19.0                # seconds
func _woof(at: Bike) -> void:
	var pup := player.rig.pup
	if pup == null or time < _hush or player.state != Bike.S.RIDE or over or randf() > 0.6: return
	_hush = time + QUIET
	pup.bark(pup.global_transform.affine_inverse() * at.global_position)
	Game.sfx("bark", -5.0, randf_range(0.96, 1.06))


func _on_event(kind: String, data: Dictionary, b: Bike) -> void:
	if tape: tape.event(kind, data, b)
	_count(kind, data, b)
	var dist := b.pos.distance_to(player.pos)
	var vol := -dist * 0.45
	blood.on_event(kind, data, b)
	match kind:
		"crash", "wrecked":
			if dist < 60.0: Game.sfx("crash", vol, randf_range(0.9, 1.1))
			if b == player:
				shake = 1.0
				if Game.has_pad() and mode == PLAY: Input.start_joy_vibration(Input.get_connected_joypads()[0], 0.8, 1.0, 0.45)
				voices.announce("ann_crash" if kind == "crash" else "ann_total", 2 if kind == "crash" else 4)
				if kind == "crash": hud.flash({"BUS": "FLATTENED BY A BUS!", "CAR": "DOORED!", "U-LOCK": "KNOCKED OFF!", "REAR": "REAR-ENDED! LOOK BACK!", "PED": "SIDEWALKS ARE FOR WALKING!", "SLIDE": "LOST THE FRONT!", "TRIP": "HOP OVER IT NEXT TIME!"}.get(data.kind, "WIPEOUT!"), 1.6, Color("ff4a4a"))
			elif b.taken_by == player and not over: _takedown(b)
			elif kind == "wrecked": hud.flash(b.racer + " IS OUT!", 2.0, Color("ffb03a"))
			elif data.kind == "U-LOCK" and dist < 12.0: hud.flash(b.racer + " TAKEN DOWN!", 1.8, Color("a8ff48"))
			if kind == "wrecked" and b == player: _finish_race()
		"person":
			if dist < 40.0:
				Game.sfx("grunt", vol - 3.0, randf_range(0.8, 1.35))
				if data.speed > 4.0: Game.sfx("clang", vol - 14.0, randf_range(0.5, 0.6))
			if b == player:
				voices.later(1.1 if data.direct else 0.25, voices.person.bind(data.who, "hit_" if data.speed > 4.0 else "", 3 if data.direct else 2))
				shake = maxf(shake, 0.45)
				if Game.has_pad() and mode == PLAY: Input.start_joy_vibration(Input.get_connected_joypads()[0], 0.4, 0.5, 0.2)
		"swing":
			if dist < 30.0: Game.sfx("whoosh", vol - 2.0, randf_range(0.9, 1.15))
			if b != player and dist < 5.0: _woof(b)
		"struck":
			if dist < 60.0:
				Game.sfx("clang", vol, randf_range(0.9, 1.1))
				Game.sfx("grunt", vol - 6.0, randf_range(0.8, 1.2))
			if data.by == player and b.balance > 0.0: voices.rider(b, "hurt", 2)
			if b == player:
				if randf() < 0.6: voices.rider(data.by, "hit", 2)
				shake = maxf(shake, 0.55)
				if Game.has_pad() and mode == PLAY: Input.start_joy_vibration(Input.get_connected_joypads()[0], 0.5, 0.6, 0.2)
		"hop":
			if dist < 25.0: Game.sfx("whoosh", vol - 11.0, randf_range(1.35, 1.5))
		"land":
			if dist < 25.0: Game.sfx("clang", vol - 19.0, randf_range(0.42, 0.5))
			if b == player and Game.has_pad() and mode == PLAY: Input.start_joy_vibration(Input.get_connected_joypads()[0], 0.2, 0.35, 0.10)
		"bump":
			if dist < 40.0: Game.sfx("clang", vol - 8.0, randf_range(0.5, 0.6))
			if b == player: shake = maxf(shake, 0.6)
		"boost":
			if b == player: hud.flash("SLIDE BOOST", 0.7, Color("38e8ff"))
		"eat":
			if b == player:
				Game.sfx("munch", -3.0)
				hud.flash("CARBO-LOAD!", 0.9, Color("ffb03a"))
		"gate":
			if b == player and mode != FILM:
				if b.gate <= CityMap.FINISH and CityMap.LEG_NAMES[b.gate - 1] != CityMap.LEG_NAMES[b.gate - 2]: 
					Game.sfx("checkpoint", -8.0)
					hud.flash(CityMap.LEG_NAMES[b.gate - 1], 1.4, Color("ffe83a"))
		"finish":
			finished += 1
			b.place = finished
			b.finish_time = time
			if b != player and dist < 60.0: Game.sfx("skid", vol - 5.0, randf_range(0.9, 1.15))
			if b == player:
				voices.announce("ann_win" if b.place == 1 else "ann_finish", 5)
				_finish_race()


## Lifetime stats: what happens to you between GO and the end of your race.
##   starts, metres, secs, skidded (metres), top (m/s), swing, hit, struck, hop, boost, eat, bump, person (knocked over or clipped), takedowns, totaled
##   down      what put you on the ground: {"CAR": times, ...}, by the kind Bike.crash gets
##   rivals    {name: {"hit", "takedowns": you to them, "struck", "downed": they to you}}
func _count(kind: String, data: Dictionary, b: Bike) -> void:
	if b != player:
		if kind in ["crash", "wrecked"] and b.taken_by == player: _tick("takedowns", b)
		return
	match kind:
		"crash", "wrecked":
			_tick(data.kind, null, "down")
			if kind == "wrecked": _tick("totaled")
			if data.kind == "U-LOCK": _tick("downed", player.taken_by)
		"struck": _tick("struck", data.by)
		"hit": _tick("hit", data.victim)
		"swing", "hop", "boost", "eat", "bump", "person": _tick(kind)


func _tick(what: String, rival: Bike = null, group := "") -> void:
	if mode != PLAY or over: return
	var to: Dictionary = stats.get_or_add(group, {}) if group else stats
	to[what] = to.get(what, 0) + 1
	if rival:
		var them: Dictionary = stats.get_or_add("rivals", {}).get_or_add(rival.racer, {})
		them[what] = them.get(what, 0) + 1


func _ridden(dt: float) -> void:
	if mode != PLAY or over or player.state != Bike.S.RIDE: return
	var v := player.speed()
	stats.metres = stats.get("metres", 0.0) + v * dt
	stats.secs = stats.get("secs", 0.0) + dt
	stats.top = maxf(stats.get("top", 0.0), v)
	if player.skidding: stats.skidded = stats.get("skidded", 0.0) + v * dt


func _exit_tree() -> void:
	if not over: walk_out()


## You put them on the ground: that pays one nutrition bar, up to a full pocket.
func _takedown(b: Bike) -> void:
	var room := player.bars < Bike.MAX_BARS
	if room:
		player.bars += 1
		Game.sfx("checkpoint", -6.0, 1.2)
	hud.flash(b.racer + (" DOWN! +1 BAR" if room else " DOWN! BARS FULL"), 2.0, Color("a8ff48"))
	voices.announce("ann_takedown", 3)
	voices.later(0.5, voices.rider.bind(b, "down", 3))


## Which trophy you won, if any.
func trophy() -> int:
	return player.place if mode == PLAY and player.place in [1, 2, 3] else 0


## Seconds from the end of your race to the trophy: long enough to see the skid.
func prize_at() -> float:
	return 2.8 if player.place > 0 else 1.2


## And to the results: with a trophy, whenever you have seen enough of it.
func results_at() -> float:
	return seen_at if trophy() > 0 else prize_at()


func seen_it() -> void:
	seen_at = minf(seen_at, over_time)


## While you win something the music steps back.
func paying() -> bool:
	return trophy() > 0 and over_time > prize_at() - 0.2 and over_time < prize_at() + 2.2 or purse > 0 and over_time > results_at() + PAID - 0.3 and over_time < results_at() + COUNTS + 0.8


func _finish_race() -> void:
	if over:
		return
	over = true
	if player.place > 0 and mode != FILM: Game.sfx("go", -3.0)
	if mode == PLAY:
		if cup:
			Cup.fight(cup, stats.get("rivals", {}))
			Cup.record(cup, order())
		purse = Save.raced(player.place, time, stats)
		stats = {}


## Everybody as Cup writes them down, first to last.
func order() -> Array:
	return standings().map(func(b: Bike) -> String: return Cup.YOU if b == player else Rival.ROSTER.filter(func(r: Array) -> bool: return r[0] == b.racer)[0][5])


## Is there another try in it, after a race you did not win?
func can_continue() -> bool:
	return cup != "" and over and player.place != 1 and Cup.continues(cup) > 0


## Would leaving now cost you something? From the grid on, countdown included: the cranks you brought are the cranks you ride.
func at_stake() -> bool:
	return cup != "" and fly == null and not over


## Before the end. In a cup that has its price.
func walk_out() -> void:
	if mode == PLAY:
		if at_stake():
			Cup.fight(cup, stats.get("rivals", {}))
			Cup.walk_out(cup, order())
			Save.write()
		Save.left(stats)
	stats = {}
	cup = ""


# ---------------------------------------------------------------- presentation
## Where the camera ends up when the player stops at `star`.
func photo(star: Vector2, turn: float) -> Vector2:
	var e := CityMap.leg_dir(CityMap.FINISH)
	var a := atan2(-e.x, -e.y) + turn * PHOTO.x
	var d := Vector2(-sin(a), -cos(a))
	return star + d * PHOTO.y + Vector2(-d.y, d.x) * PHOTO.z * turn


func _camera(dt: float, snap := false) -> void:
	var v := player.speed()
	var ride := player.state in [Bike.S.RIDE, Bike.S.GRID]
	var goal_yaw := player.heading
	if ride and v > 4.0:                                  # look where we are sliding, not where the frame points
		goal_yaw = lerp_angle(player.heading, atan2(-player.vel.x, -player.vel.y), 0.45)
	var stopped := over and player.place > 0
	_hero = move_toward(_hero, 1.0 if stopped else 0.0, dt * 0.75)
	var hero := smoothstep(0.0, 1.0, _hero)
	if stopped:                                           # swing round in front and low: you, and behind you the line and everybody still coming
		var e := CityMap.leg_dir(CityMap.FINISH)
		goal_yaw = atan2(-e.x, -e.y) + PI + player.stop_turn * (PHOTO.x + 0.08 * sin(over_time * 0.35))      # on the side you face
	elif over: goal_yaw = _cam_yaw + 0.5
	_cam_yaw = goal_yaw if snap else lerp_angle(_cam_yaw, goal_yaw, 1.0 - exp(-(2.2 if stopped else (1.0 if over else 5.5)) * dt))
	var yaw := _cam_yaw + (PI if ride and Input.is_action_pressed("look_back") else 0.0)
	var back := Vector3(sin(yaw), 0, cos(yaw))
	var fast := clampf(v / 20.0, 0.0, 1.0)
	var eye := player.get_global_transform_interpolated().origin + Vector3.UP * (1.15 - 0.10 * player.tuck - 0.6 * player.air())
	var dist := lerpf(3.5, 4.1, fast) + (1.0 if not ride else 0.0) - rush * 0.75 - player.tuck * 0.20      # lean in when it gets fast
	for k in 6:                                           # pull in rather than clip through a building
		var p := eye + back * (dist + 0.4)
		if not city.map.blocked(Vector2(p.x, p.z)): break
		dist -= 0.5
	var at := eye + back * maxf(dist, 1.0) + Vector3.UP * lerpf(1.05, 0.0, hero)
	var j := Vector3(sin(time * 71.0), sin(time * 93.0 + 1.0), 0) * (shake * shake * 0.35 + fast * fast * 0.008 + rush * 0.010)
	cam.position = at + j
	cam.look_at(eye - back * 3.4 + Vector3.UP * lerpf(0.12, 0.05, hero) + j * 0.5)
	cam.h_offset = -PHOTO.z * player.stop_turn * smoothstep(0.35, 1.0, _hero)
	cam.rotate_object_local(Vector3.BACK, -player.steer * 0.045 * fast if ride else 0.0)
	cam.fov = lerpf(cam.fov, lerpf(66.0, 84.0, fast * fast) + (7.0 if player.boost > 0.0 else 0.0) + 2.5 * player.tuck + (9.0 if player.fuel > 0.0 and ride else -3.0 * rush), 1.0 - exp(-5.0 * dt))


func _audio() -> void:
	var b := tape.who if watching() and tape.who else player
	var v := b.speed()
	var on := b.state in [Bike.S.RIDE, Bike.S.DONE]
	_loops.skid.volume_db = -9.0 if on and b.skidding else (lerpf(-28.0, -12.0, b.loose()) if on and b.loose() > 0.02 else -80.0)      # tires complain before they go
	_loops.skid.pitch_scale = 0.8 + v * 0.02
	_loops.wind.volume_db = linear_to_db(clampf(v / 18.0, 0.001, 1.0)) - 7.0 + rush * 5.0
	_loops.wind.pitch_scale = 1.0 + rush * 0.45
	_loops.chain.volume_db = -16.0 if on and v > 1.0 and not b.skidding else -80.0
	_loops.chain.pitch_scale = clampf(v / 11.0, 0.3, 2.2)


## Yours all race long; everybody's when they skid across the line.
func _skid_marks() -> void:
	if _rub(): _draw_marks()


## Puts down rubber. Returns whether there is any to draw.
func _rub() -> bool:
	var fresh := false
	for b in bikes:
		if b != player and b.state != Bike.S.DONE: continue
		var trail: Array = _trails.get_or_add(b, [])
		if b.skidding and b.state in [Bike.S.RIDE, Bike.S.DONE]:
			var f := b.forward()
			var p := b.pos - f * 0.5
			if b != player and not trail.is_empty() and trail[-1] != null and trail[-1][0].distance_to(Vector3(p.x, b.position.y + 0.035, p.y)) < 0.35: continue
			var across := Vector3(-f.y, 0, f.x) * 0.035
			if b.state == Bike.S.DONE and b.speed() > 0.5:     # sideways: as wide as the patch of tyre being dragged
				var m := b.vel.normalized()
				across = Vector3(-m.y, 0, m.x) * lerpf(0.035, 0.085, absf(m.cross(f)))
			trail.append([Vector3(p.x, b.position.y + 0.035, p.y), across])
		elif not trail.is_empty() and trail[-1] != null: trail.append(null)
		else: continue
		fresh = true
		if trail.size() > 700: _trails[b] = trail.slice(100)
	return fresh


func _draw_marks() -> void:
	_marks.clear_surfaces()
	var quads := []
	for trail in _trails.values():
		for i in range(1, trail.size()):
			if trail[i] != null and trail[i - 1] != null: quads.append([trail[i - 1], trail[i]])
	if quads.is_empty():
		return
	_marks.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in quads:
		var a: Array = k[0]
		var b: Array = k[1]
		for q in [a[0] - a[1], b[0] - b[1], b[0] + b[1], a[0] - a[1], b[0] + b[1], a[0] + a[1]]:
			_marks.surface_add_vertex(q)
	_marks.surface_end()
