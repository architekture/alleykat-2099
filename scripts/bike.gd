class_name Bike extends Node3D
## A racer: arcade fixed-gear physics, damage, crashes and U-lock combat. Used by the player and the AI alike.

signal event(kind: String, data: Dictionary)

enum S { GRID, RIDE, DOWN, GETUP, RUN, LIFT, WRECKED, DONE }
const RADIUS := 0.55
const SWING_TIME := 0.55
const LENGTH := 1.7           # wheel to wheel
const DRAFT_GAP := 2.0        # metres from your front wheel to the back wheel ahead
const DRAFT_TOP := 0.12       # extra top speed in the slipstream. Yours depend on the difficulty: Game.DIFFICULTY
const MAX_BARS := 3
const CREDIT := 2.0           # a crash this soon after your U-lock lands counts as your takedown
const FUEL_TOP := 0.40        # extra top speed on a nutrition bar when you are far behind
const SLIDE_MIN := 0.15       # seconds sideways before a skid counts as a powerslide
const FUEL_LEAD := 0.20       # and when you are leading
const AERO_TOP := 0.045       # extra top speed in a full aero tuck
const AERO_TURN := 0.14       # and the steering and grip it costs
const AERO_GRIP := 0.12
const KERB := 0.15
const ROLLING := 0.06         # slopes that Game.GEAR is about: a rolling hill, a steep one, and the way down
const STEEP := 0.12
const GEAR_THEM := 0.5        # how much of it rivals feel
const DESCENT := 0.06
const SURE := [0.90, 0.78]    # share of its own top speed up to which a steady bike, and the most nervous one, turns as tightly as you ask
const WIDE := [0.10, 0.34]    # share of the steering that is gone at top speed. A skid gets all of it back
const WIDE_TUCKED := 1.35     # times that, flat over the bars
const LOAD := 230.0           # balance a second that full lock costs, times the steering that is gone. Half as far over costs a quarter
const SETTLE := 20.0          # balance a second that comes back meanwhile. Twice that in a skid, or going straight
const HOP_HIGH := 0.80        # metres and seconds, holding on all the way up
const HOP_TIME := 0.60
const HOP_LEAST := 0.38       # metres, for the shortest tap
const HOP_CUT := 0.05         # seconds it goes on rising once you let go
const HOP_DROP := 45.0        # m/s2 coming down from a tap. The longer you held on, the gentler
const HOP_EARLY := 0.08       # a press this long before touchdown still counts
const RUB := 6.0              # damage a second, leaning on the side of a car
const RUB_GAP := 0.4          # seconds off it before the next touch is a new bump
const HOP_COST := 30.0        # balance
const LAND_TIME := 0.50
const FRESH := 0.35           # seconds before a bike or a person that has just gone down is in anybody's way
const STOP_SPOTS := 1.7        # metres either side of a parked bike that the next finisher keeps clear of
const DURATION := {S.DOWN: 1.15, S.GETUP: 0.45, S.RUN: 0.55, S.LIFT: 0.75}

var racer := "YOU"
var is_player := false
var voice := ""               # line groups in assets/voice/lines.json
var ai: Rival = null
var race: Node
var build := {}

# tuning derived from parts
var top := 18.0
var accel := 7.0
var turn := 1.0
var grip := 8.0
var tough := 1.0
var gear := [0.0, 0.0, 0.0]      # Game.GEAR
var nerve := 0.0          # 0 steady as a tank, 1 fast and nervous

# inputs
var throttle := 0.0
var skid := 0.0
var steer_in := 0.0
var aero := false         # holding the tuck

# state
var state := S.GRID
var pos := Vector2.ZERO
var vel := Vector2.ZERO
var heading := 0.0
var steer := 0.0
var hp := 100.0
var balance := 100.0
var strain := 0.0         # how much of it speed is taking right now. You only
var gate := 1
var finish_time := -1.0
var place := 0
var invuln := 0.0
var skidding := false
var slide := 0.0          # seconds in the current powerslide
var hop := false
var _hop_t := 0.0         # seconds since take-off
var _hold_for := 0.0      # how many of them a rival holds on for
var _high := 0.0          # where it will stop rising, 0 while you hold on
var _top := 0.0           # when it did, 0 until then
var _fall := 0.0          # and how long the way down takes
var _up := 0.0            # metres off the ground
var _rise := 0.0          # and m/s upwards
var _hop_due := 0.0       # pressed in the air: seconds it still counts for
var _off_seat := 0.0      # 0 sitting, 1 up on the pedals, -1 crouched behind the saddle
var _landed := 1.0        # 0..1 through taking the landing
var boost := 0.0
var drafting: Bike = null   # whose slipstream we are in
var draft := 0.0          # 0..1, how much of it we feel: builds fast, fades over about half a second
var bars := 0
var fuel := 0.0           # seconds of nutrition bar left
var fuel_max := 1.0
var fuel_top := FUEL_TOP
var tuck := 0.0           # 0 upright, 1 flat over the bars
var surge := 0.0          # rivals only: extra top speed while chasing (Rival._pace)
var eating := 0.0         # 0 idle, else 0..1 through the bite
var _eat_lock := 0.0      # ignore the button just after remounting: you were mashing it
var swing := 0.0          # 0 idle, else 0..1
var swing_side := 1
var swing_hit := false
var swing_cd := 0.0
var flinch := 0.0
var stage := 0.0          # progress through the current off-bike stage
var crashes := 0
var taken_by: Bike = null     # who gets the credit for the latest crash
var _hit_by: Bike = null
var _hit_at := -INF
var _rub_at := -INF

var visual := BikeVisual.new()
var rig := RiderRig.new()
var _welds: Array[Weld] = []       # both of them in one piece each
var _lean := 0.0
var _rider_pos := Vector3.ZERO
var _rider_vel := Vector3.ZERO
var _rider_yaw := 0.0
var _tumble := 0.0
var _side := 1.0          # which way the bike fell
var _anim := 0.0
var _slope := 0.0
var _tilt := 0.0
var _level := 0.0         # height of the wheels when they are down
var _under := {}          # what is lying where we are: each counts once, as we get there
var _lift_from := Vector2.ZERO
var _lift_to := Vector2.ZERO
var _shadow: MeshInstance3D
var _shadow_up := 0.0
# the skid stop over the finish line: sideways along a curve from the line to a free spot
var stop_to := Vector2.ZERO
var stop_turn := 1.0          # which way the bike comes round: 1 left, -1 right
var stop_style := 0           # RiderRig.POSES
var stop_t := 0.0
var _stop_from := Vector2.ZERO
var _stop_mid := Vector2.ZERO
var _stop_time := 1.0
var _stop_yaw := 0.0          # frame angle at the line, and at rest
var _stop_rest := 0.0
var _stop_push := Vector2.ZERO
var _smoke: CPUParticles3D
var _moved := true            # put somewhere else: do not draw the way there


func setup(p_build: Dictionary, cap := Color.WHITE) -> void:
	build = p_build
	var s := Game.stats(build)
	top = 11.4 + s[0] * 0.33                             # starter bike ~28 mph, fastest build ~34
	accel = 3.0 + s[1] * 0.30
	turn = 0.86 + s[2] * 0.045
	grip = 5.5 + s[2] * 0.55
	tough = 0.70 + s[3] * 0.085
	gear = Game.GEAR[Game.kind("CRANKS", build.get("CRANKS", 0))]
	nerve = clampf((s[0] - 3) / 15.0 + (7 - s[2]) / 12.5, 0.0, 1.0)
	add_child(visual)
	visual.setup(build)
	add_child(rig)
	rig.top_level = true
	rig.setup(build, cap)
	_welds = [Weld.of(visual, visual.bones()), Weld.of(rig, rig.bones())]
	_shadow = Psx.blob(Vector2(1.0, 2.3))
	_shadow_up = _shadow.position.y
	add_child(_shadow)
	_smoke = CPUParticles3D.new()
	_smoke.amount = 14
	_smoke.lifetime = 0.6
	_smoke.emitting = false
	_smoke.local_coords = false
	_smoke.position = Vector3(0, 0.1, 0.5)
	_smoke.direction = Vector3(0, 1, 0.6)
	_smoke.initial_velocity_min = 0.6
	_smoke.initial_velocity_max = 1.8
	_smoke.gravity = Vector3(0, 0.8, 0)
	_smoke.scale_amount_min = 0.5
	_smoke.scale_amount_max = 1.3
	var q := QuadMesh.new()
	q.size = Vector2(0.45, 0.45)
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/textures/soft.png")
	m.albedo_color = Color(0.85, 0.8, 0.9, 0.55)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	q.material = m
	_smoke.mesh = q
	add_child(_smoke)


func place_at(p: Vector2, yaw: float) -> void:
	pos = p
	heading = yaw
	vel = Vector2.ZERO
	_level = _ground()
	_moved = true
	_animate(0.0)


func forward() -> Vector2:
	return Vector2(-sin(heading), -cos(heading))


func speed() -> float:
	return vel.length()


func progress() -> float:
	return CityMap.progress(pos, gate)


func racing() -> bool:
	return state not in [S.WRECKED, S.DONE]


func _physics_process(dt: float) -> void:
	if race == null:
		return
	invuln = maxf(0.0, invuln - dt)
	boost = maxf(0.0, boost - dt)
	flinch = move_toward(flinch, 0.0, dt * 2.5)
	swing_cd = maxf(0.0, swing_cd - dt)
	balance = minf(100.0, balance + 9.0 * dt)
	_hop_due = maxf(0.0, _hop_due - dt)
	if state != S.RIDE: strain = 0.0
	if hop: _hopping(dt)
	match state:
		S.GRID:
			_read_input(dt)
		S.RIDE:
			_read_input(dt)
			_draft(dt)
			_drive(dt)
			_strain(dt)
			_collide(dt)
			_fight(dt)
			_gates()
		S.DONE:
			_skid_stop(dt)
		S.WRECKED:
			_fly(dt)
		_:
			_off_bike(dt)
	_animate(dt)


func _read_input(dt: float) -> void:
	if ai:
		ai.think(self, dt)
	elif is_player:
		throttle = Input.get_action_strength("throttle")
		skid = Input.get_action_strength("skid")
		steer_in = Input.get_axis("left", "right")
		if not Game.aero_toggle: aero = Input.is_action_pressed("aero")
		elif Input.is_action_just_pressed("aero"): aero = not aero
		if Input.is_action_just_pressed("attack"): attack()
		if Input.is_action_just_pressed("eat"): eat()
		if Input.is_action_just_pressed("hop"): _hop_due = HOP_EARLY
		if _hop_due > 0.0: jump()
		if Input.is_action_just_pressed("reset_bike") and state == S.RIDE: respawn()


# ---------------------------------------------------------------- riding
## Slipstream and nutrition bar timers.
func _draft(dt: float) -> void:
	drafting = null
	var reach := _rule("draft", DRAFT_GAP)
	if speed() > 5.0:
		var f := vel.normalized()
		for o in race.bikes:
			if o == self or o.state not in [S.RIDE, S.DONE] or o.speed() < 4.0: continue
			var d: Vector2 = o.pos - pos
			var gap := d.dot(f) - LENGTH
			if gap > -0.6 and gap <= reach and absf(d.cross(f)) < 0.9 and o.forward().dot(f) > 0.8: drafting = o
	draft = move_toward(draft, 1.0 if drafting else 0.0, dt * (4.0 if drafting else 1.8))
	fuel = maxf(0.0, fuel - dt)
	_eat_lock = maxf(0.0, _eat_lock - dt)
	if eating > 0.0: eating = eating + dt / 1.1 if eating < 1.0 else 0.0


## Eat a nutrition bar. The further off the lead you are, the longer and harder it works.
func eat() -> void:
	if bars <= 0 or fuel > 0.0 or _eat_lock > 0.0 or state != S.RIDE or swing > 0.0 or slide > SLIDE_MIN:      # it would be lost at once
		return
	bars -= 1
	eating = 0.001
	var need := clampf((race.off_lead(self) - 20.0) / 120.0, 0.0, 1.0)      # helps most when you are out of the race
	fuel_max = lerpf(4.0, 9.0, need)
	fuel_top = lerpf(FUEL_LEAD, FUEL_TOP, need)
	fuel = fuel_max
	event.emit("eat", {})


## Swinging, powersliding, taking a U-lock hit or running hard into something throws the boost away, bar in hand and all.
func _end_boost() -> void:
	fuel = 0.0
	eating = 0.0
	boost = 0.0


func _drive(dt: float) -> void:
	steer = move_toward(steer, steer_in, dt * (7.0 if absf(steer_in) > 0.05 else 9.0))
	var f := forward()
	var v := vel.dot(f)
	skidding = skid > 0.12 and v > 1.5 and not hop
	var flat := aero and not skidding and not hop and swing <= 0.0 and eating <= 0.0 and v > 4.0      # needs both hands and your weight still
	tuck = move_toward(tuck, 1.0 if flat else 0.0, dt * (2.6 if flat else 4.5))
	var worn := lerpf(0.86, 1.0, clampf(hp / 50.0, 0.0, 1.0))
	var vmax := top * worn * (1.0 + surge) * (1.0 + AERO_TOP * tuck) * (1.0 + maxf(0.06 if boost > 0.0 else 0.0, maxf(_rule("pull", DRAFT_TOP) * draft, fuel_top if fuel > 0.0 else 0.0)))
	_slope = CityMap.slope(pos, f)
	vmax *= gearing(_slope)
	var push := 1.0 + maxf(0.9 if boost > 0.0 else 0.0, maxf(0.8 * draft, 1.8 if fuel > 0.0 else 0.0))
	if skidding:                                         # no brakes: lock the cranks and drag the rear tyre
		v -= skid * lerpf(10.5, 4.2, absf(steer)) * dt
		if throttle > 0.1 and absf(steer) > 0.3: v += accel * 0.35 * throttle * dt
	elif hop: pass                                 # nothing to push against
	elif throttle > 0.02 and v < vmax * throttle:
		v += accel * throttle * push * maxf(0.10, 1.0 - pow(maxf(v, 0.0) / vmax, 1.8)) * dt
	else:
		v = move_toward(v, 0.0, (1.6 + 0.05 * v) * dt)       # legs resisting a fixed gear
	v -= 9.8 * 0.35 * _slope * dt
	vmax *= 1.0 + clampf(-_slope * 0.6, 0.0, 0.14)          # spinning out downhill
	if CityMap.on_rail(pos) and not CityMap.on_road(pos): vmax *= 0.72      # loose dirt off the tarmac
	if v > vmax: v = move_toward(v, vmax, 7.0 * dt)         # shoves and slides can't leave you above top speed for long
	if skid > 0.12 and v <= 1.5 and not hop: v = move_toward(v, 0.0, 8.0 * dt)
	var rate := lerpf(2.5, 1.12, clampf(v / 21.0, 0.0, 1.0)) * turn * (1.0 - AERO_TURN * tuck)
	rate *= 1.0 - wide(v, tuck) * (1.0 - skid if skidding else 1.0)
	if skidding: rate *= 1.0 + 0.95 * skid
	if hop: rate *= 0.3
	rate *= clampf(v / 3.0, 0.35, 1.0)
	var side := vel - f * vel.dot(f)
	vel = f * v + side
	heading -= steer * rate * dt
	# tyres pull the velocity back in line with the bike; a locked rear wheel barely tries
	f = forward()
	var along := vel.dot(f)
	var lat := vel - f * along
	var k := grip * (1.0 - AERO_GRIP * tuck) if not skidding else lerpf(grip, 1.5, minf(1.0, skid * 1.3))
	if not skidding: k = lerpf(k, 2.2, loose())
	if hop: k = 0.0
	var kept := lat * exp(-k * dt)
	if along < vmax:                                     # grip turns a slide back into speed, but only up to top speed: rubbing along a car must not be a free boost
		along = minf(vmax, along + (lat.length() - kept.length()) * (0.62 if throttle > 0.1 else 0.3))
	vel = f * along + kept
	if skidding and kept.length() > 1.8:
		slide += dt
		if slide > SLIDE_MIN: _end_boost()                   # a good slide still pays its own boost on the way out
	elif not skidding:
		if slide > 0.40 and throttle > 0.3:
			boost = clampf(slide * 0.9, 0.5, 1.3)
			event.emit("boost", {})
		slide = 0.0
	pos += vel * dt


## Small rings for steep hills, middling ones for rolling country, big ones for the flat. Rivals feel less of it, or whoever has the right ones rides away from the rest.
func gearing(grade: float) -> float:
	var gain: float = lerpf(gear[0], gear[1], minf(1.0, (grade - ROLLING) / (STEEP - ROLLING)))
	if grade <= 0.0: gain = gear[2] * minf(1.0, -grade / DESCENT)
	elif grade < ROLLING: gain = gear[0] * grade / ROLLING
	return 1.0 + gain * (1.0 if is_player else GEAR_THEM)


## How much of the steering is gone at this speed. Fast, nervous bikes start losing it sooner, and lose more.
func wide(v: float, down := 0.0) -> float:
	var sure := lerpf(SURE[0], SURE[1], nerve)
	return minf(0.6, lerpf(WIDE[0], WIDE[1], nerve) * clampf((v / top - sure) / (1.0 - sure), 0.0, 1.6) * lerpf(1.0, WIDE_TUCKED, down))


## Leaning hard on the bars where the bike no longer wants to turn eats into your balance. Ease off or skid and it comes back.
## A tuck only makes the turn wider.
func _strain(dt: float) -> void:
	if not is_player or ai: return
	var ask := 0.0
	if not skidding and not hop: ask = LOAD * wide(speed()) * steer * steer * maxf(race.rules.slip, 1.0)
	strain = maxf(0.0, strain + (ask - SETTLE * (2.0 if skidding or absf(steer) < 0.3 else 1.0)) * dt)
	if strain < balance: return
	strain = balance
	if race.rules.slip <= 0.0 or invuln > 0.0: return
	var f := forward()
	crash("SLIDE", Vector2(f.y, -f.x) * signf(steer), 4.0)
	_side = -signf(steer)                                # down on the inside, away it goes on the outside


## What is left of your balance.
func steady() -> float:
	return balance - strain


## 0 while the tires hold, 1 when they are about to go.
func loose() -> float:
	return smoothstep(0.35, 1.0, strain / maxf(balance, 1.0))


func _collide(dt: float) -> void:
	var out: Vector2 = race.city.map.push_out(pos, RADIUS)
	if out != Vector2.ZERO:
		pos += out
		var n := out.normalized()
		var hit := -vel.dot(n)
		if hit > 0.0:
			vel += n * hit * 1.15
			if hit > 2.0 + _rule("bump", 4.5):
				_end_boost()                                 # even in the grace period after remounting, when it does not knock you off
				if invuln <= 0.0:
					crash("WALL", n, hit)
					return
			vel *= 1.0 - minf(0.5, 1.4 * dt)
			if hit > 1.2: hurt(hit * 0.55)
	if race.traffic == null:
		return
	for car in race.traffic.near(pos, 9.0):
		var l: Vector2 = car.to_local2(pos)
		var ex: float = car.hw + RADIUS * 0.75
		var ez: float = car.hl + RADIUS * 0.9
		if absf(l.x) < ex and absf(l.y) < ez:
			var px := ex - absf(l.x)
			var pz := ez - absf(l.y)
			var ln := Vector2(signf(l.x), 0) if px < pz else Vector2(0, signf(l.y))
			var n: Vector2 = car.dir_to_world(ln)
			pos += n * minf(px, pz)
			var rel: Vector2 = vel - car.velocity
			var hit := -rel.dot(n)
			if hit > 0.0:
				var rear: bool = n.dot(car.facing) > 0.7 and forward().dot(car.facing) > 0.3      # it drove into our back wheel
				if hit > _rule("bump", 4.5): _end_boost()
				if hit > _rule("bump", 4.5) and invuln <= 0.0:
					car.stunned = 2.2
					crash("REAR" if rear else ("BUS" if car.kind == "Bus" else "CAR"), n, minf(hit, 13.0))
					if is_player: race.voices.later(1.6, race.voices.driver.bind(car, "hit_", 3))
					return
				if rear: car.stunned = maxf(car.stunned, 0.7)
				vel += n * hit * (0.5 if rear else 1.1)
				var since: float = race.time - _rub_at
				if invuln <= 0.0 and (since < RUB_GAP or hit > 0.8):      # one bump, then wear for as long as you lean on it
					hurt(RUB * since if since < RUB_GAP else 1.5 + hit)
					_rub_at = race.time
	for o in race.bikes:
		if o == self: continue
		var d: Vector2 = pos - o.middle()
		var f: Vector2 = o.forward()
		pass_over(o, o.lying() and absf(d.dot(f)) < 1.2 and absf(d.cross(f)) < 0.75, o._tumble < FRESH)
		if state != S.RIDE: return
	for o in race.bikes:                                    # shoulder to shoulder
		if o != self and o.state == S.RIDE and pos.distance_squared_to(o.pos) < 2.9:
			var d: Vector2 = pos - o.pos                       # an ellipse: bikes are long and thin, so wheels do not overlap in a draft
			var f := forward()
			var r := Vector2(-f.y, f.x)
			var e := Vector2(d.dot(r) / 0.9, d.dot(f) / (LENGTH - 0.05))
			if e.length() >= 1.0: continue
			var n := (r * e.x / 0.9 + f * e.y / LENGTH).normalized() if e.length() > 0.01 else r
			var push := (1.0 - e.length()) * 0.45
			pos += n * push
			o.pos -= n * push
			var rel: float = (vel - o.vel).dot(n)
			if rel < 0.0:
				vel -= n * rel * 0.55
				o.vel += n * rel * 0.55


## Up and over, any time you like, and further the longer you hold on. It costs balance, so the next U-lock finds you wobbling.
func jump(hold := 0.0) -> void:
	if hop or state != S.RIDE: return
	hop = true
	_hop_t = 0.0
	_hold_for = hold
	_high = 0.0
	_hop_due = 0.0
	_top = 0.0
	_up = 0.0
	_rise = 4.0 * HOP_HIGH / HOP_TIME
	balance = maxf(1.0, balance - HOP_COST)
	event.emit("hop", {})
	_hopping(get_physics_process_delta_time())           # off the ground in the same step as the press


## Every hop starts out as a long one. Letting go on the way up cuts it short there and then, and brings you down faster.
func _hopping(dt: float) -> void:
	if _top == 0.0:
		var on := Input.is_action_pressed("hop") if is_player and not ai else _hop_t < _hold_for
		if not on and _high == 0.0:
			_high = minf(HOP_HIGH, maxf(HOP_LEAST, _up + _rise * HOP_CUT * 0.5))
			_fall = sqrt(2.0 * _high / lerpf(HOP_DROP, 8.0 * HOP_HIGH / (HOP_TIME * HOP_TIME), minf(1.0, _hop_t / (HOP_TIME * 0.5))))
		var to := _high if _high > 0.0 else HOP_HIGH
		var pull := _rise * _rise / (2.0 * maxf(0.001, to - _up))      # what stops it exactly there
		_hop_t += dt
		if _rise > pull * dt and to - _up > 0.002:
			_up += (_rise - pull * dt * 0.5) * dt
			_rise -= pull * dt
		else:
			_up = to
			_top = _hop_t
			if _high == 0.0: _fall = HOP_TIME * 0.5
			_high = to
	else:
		_hop_t += dt
		_up = _high * (1.0 - pow((_hop_t - _top) / _fall, 2.0))
	if _top > 0.0 and _hop_t >= _top + _fall:
		hop = false
		event.emit("land", {})


## How far off the ground.
func air() -> float:
	return _up if hop else 0.0


## In the road, for others to get over or round, until it is picked up.
func lying() -> bool:
	return state in [S.DOWN, S.GETUP, S.RUN, S.WRECKED]


## Where a bike on its side is: it does not lie on top of its wheels, but next to them.
func middle() -> Vector2:
	var f := forward()
	return pos + Vector2(f.y, -f.x) * _side * 0.4


## A bike or a person is lying where we are (or not, any more). Whoever is in the air as they get there is over it.
func pass_over(what: Object, here: bool, fresh: bool) -> void:
	if not here:
		_under.erase(what)
		return
	if what in _under: return
	_under[what] = true
	var v := speed()
	if fresh or hop or invuln > 0.0 or state != S.RIDE or v < 2.0: return
	_end_boost()
	if v > _rule("bump", 4.5) and (race.rules.trip or not is_player):
		if what is Bike and what.is_player and race.rules.trap:
			_hit_by = what
			_hit_at = race.time
		var f := forward()
		crash("TRIP", Vector2(-f.y, f.x) * (1.0 if randf() < 0.5 else -1.0), minf(v * 0.5, 7.0))      # over the bars
		return
	vel *= 0.62
	flinch = 1.0
	balance = maxf(1.0, balance - HOP_COST)
	hurt(2.0)
	event.emit("bump", {})


## Somebody was on the sidewalk (Crowd found the contact). A direct hit puts you both down; clipping a shoulder costs speed, not the boost.
func ran_into(who: Crowd.Ped, f: Vector2, away: Vector2, v: float, direct: bool) -> void:
	if direct: _end_boost()
	if direct and invuln <= 0.0: crash("PED", -f, minf(v * 0.6, 9.0))
	elif state == S.RIDE:
		vel = vel * (0.74 if v > 4.0 else 0.6) - away * 1.4
		flinch = maxf(flinch, 0.6)
		if invuln <= 0.0 and v > 4.0: hurt(3.0)
	event.emit("person", {"who": who, "direct": direct, "speed": v})


func _gates() -> void:
	if gate == CityMap.FINISH:
		var past := pos - CityMap.ROUTE[gate]
		var d := CityMap.leg_dir(gate)
		if past.dot(d) > 0.0 and absf(past.cross(d)) < 14.0 and past.length() < 40.0:
			gate += 1
			state = S.DONE
			swing = 0.0
			invuln = INF                                # nothing can knock you off now
			event.emit("finish", {})
			_plan_stop()
	elif CityMap.past_gate(pos, gate):
		gate += 1
		event.emit("gate", {})


## Crossed the line: pick somewhere clear to end up, and a way to look good getting there.
func _plan_stop() -> void:
	var v := maxf(vel.length(), 1.0)
	var d := vel.normalized() if v > 2.0 else forward()
	var e := CityMap.leg_dir(CityMap.FINISH)
	var rt := Vector2(-e.y, e.x)
	var half: float = CityMap.LEG_HALF[CityMap.FINISH - 1]
	var x0: float = (pos - CityMap.ROUTE[CityMap.FINISH]).dot(rt)
	var best := INF
	stop_to = pos + e * clampf(v * v / 13.0, 0.5, 23.0)     # straight on, if nothing below is within reach (up on the sidewalk, say)
	var turns := [1.0, -1.0] if randf() < 0.5 else [-1.0, 1.0]
	if is_player: turns = [-signf(steer_in)] if absf(steer_in) > 0.3 else ([1.0, -1.0] if x0 > 0.0 else [-1.0, 1.0])      # your call, or else facing the middle of the road
	stop_turn = turns[0]
	for k in 9:
		var far := clampf(lerpf(v * v / 19.0, maxf(v * v / 9.5, v * 1.2), k / 8.0), 0.5, 23.0)
		for j in 15:
			var x := lerpf(-half + 0.9, half - 0.9, j / 14.0)
			if absf(x - x0) > far * 0.45 + 0.3: continue
			var p := CityMap.ROUTE[CityMap.FINISH] + e * ((pos - CityMap.ROUTE[CityMap.FINISH]).dot(e) + far) + rt * x
			var cost := absf(x - x0) * 0.35 + k * 0.15 + randf() * 1.2
			for o in race.bikes:                               # not into somebody who is already showing off there
				if o == self or o.state != S.DONE: continue
				var gap: float = o.stop_to.distance_to(p)
				cost += 40.0 * maxf(0.0, 1.0 - gap / (STOP_SPOTS * 1.35)) + (150.0 if gap < STOP_SPOTS * 0.85 else 0.0)
				cost += 15.0 * maxf(0.0, 1.0 - Geometry2D.get_closest_point_to_segment(o.stop_to, pos, p).distance_to(o.stop_to) / STOP_SPOTS)
				if o.is_player: cost += _in_shot(p, o.stop_to, o.stop_turn)
			for car in race.traffic.near(p, 9.0):
				var l: Vector2 = car.to_local2(p)
				if absf(l.x) < car.hw + 1.2 and absf(l.y) < car.hl + 1.6: cost += 60.0
			for f in [0.4, 0.7, 1.0]:
				if race.city.map.push_out(pos.lerp(p, f), RADIUS + 0.3) != Vector2.ZERO: cost += 60.0
			for turn_ in (turns if is_player else turns.slice(0, 1)):
				var spoilt := 0.0 if turn_ == turns[0] else 2.0
				if is_player:
					for o in race.bikes:
						if o != self and o.state == S.DONE: spoilt += _in_shot(o.stop_to, p, turn_)
				if cost + spoilt < best:
					best = cost + spoilt
					stop_to = p
					stop_turn = turn_
	var reach := maxf(pos.distance_to(stop_to), 0.3)
	_stop_from = pos
	_stop_mid = pos + d * reach * 0.5
	_stop_time = clampf(2.0 * reach / v, 0.5, 3.2)
	_stop_push = Vector2.ZERO
	stop_t = 0.0
	_stop_yaw = heading
	_stop_rest = heading + wrapf(atan2(-e.x, -e.y) - heading, -PI, PI) + stop_turn * randf_range(1.30, 1.62)
	stop_style = RiderRig.POSES.LOCK if place == 1 else (RiderRig.POSES.SPENT if hp < 25.0 else [RiderRig.POSES.HIPS, RiderRig.POSES.BACK, RiderRig.POSES.ARMS][(place + int(race.time)) % 3])


## Cost of a bike parked at `at` when the player stops at `star`: it must not stand between them and the camera.
func _in_shot(at: Vector2, star: Vector2, turn: float) -> float:
	var lens: Vector2 = race.photo(star, turn)
	var d := Geometry2D.get_closest_point_to_segment(at, star.lerp(lens, 0.25), lens + (lens - star) * 0.3).distance_to(at)
	return 60.0 * maxf(0.0, 1.0 - d / 2.0)


func _skid_stop(dt: float) -> void:
	throttle = 0.0
	steer = move_toward(steer, 0.0, dt * 6.0)
	boost = 0.0
	fuel = 0.0
	tuck = move_toward(tuck, 0.0, dt * 6.0)
	draft = 0.0
	drafting = null
	stop_t += dt
	var t := clampf(stop_t / _stop_time, 0.0, 1.0)
	var u := 1.0 - (1.0 - t) * (1.0 - t)                    # braking evenly to a stop
	heading = _stop_yaw + (_stop_rest - _stop_yaw) * smoothstep(0.0, minf(0.55, _stop_time * 0.7), stop_t)
	var was := pos
	pos = _stop_from.lerp(_stop_mid, u).lerp(_stop_mid.lerp(stop_to, u), u) + _stop_push
	vel = (pos - was) / dt
	skidding = t < 0.97
	var at := pos
	_collide(dt)
	if t >= 1.0 and (_stop_push != Vector2.ZERO or pos != at):                 # a car leaning on you moves you along, but not into somebody else
		for o in race.bikes:
			if o == self or o.state != S.DONE: continue
			var gap := pos.distance_to(o.pos)
			if gap < 1.3: pos += (o.pos.direction_to(pos) if gap > 0.01 else Vector2.from_angle(place)) * (1.3 - gap) * 0.5
	_stop_push += pos - at
	vel = (pos - was) / dt if skidding else Vector2.ZERO


## Difficulty only bends the rules for the player; rivals use `otherwise`, eased when they are too far back for you to see.
## Without this a couple of crashes in traffic (about 50 m each) puts the whole field out of the race.
func _rule(id: String, otherwise: float) -> float:
	if is_player: return race.rules[id]
	return otherwise * lerpf(1.0, Rival.LUCK.get(id, 1.0), ai.lag(self) if ai else 0.0)


func hurt(amount: float) -> void:
	if state == S.DONE or state == S.WRECKED:
		return
	hp = maxf(0.0, hp - amount / tough * _rule("damage", 0.30))
	event.emit("hurt", {"amount": amount})


func crash(kind: String, n: Vector2, hit: float) -> void:
	crashes += 1
	taken_by = _hit_by if race.time - _hit_at < CREDIT else null
	_hit_by = null
	hurt(8.0 + hit * 0.85 + (5.0 if kind == "BUS" else 0.0))
	state = S.WRECKED if hp <= 0.0 else S.DOWN
	stage = 0.0
	swing = 0.0
	_end_boost()
	drafting = null
	draft = 0.0
	tuck = 0.0
	aero = false
	slide = 0.0
	hop = false
	_under.clear()
	skidding = false
	_tumble = 0.0
	_side = 1.0 if randf() < 0.5 else -1.0
	var h: float = _ground()
	_rider_pos = Vector3(pos.x, h + 1.0, pos.y)
	var fly := vel.slide(n) * 0.5 + n * minf(hit * 0.22, 3.0)
	_rider_vel = Vector3(fly.x, 2.6 + minf(hit * 0.10, 2.0), fly.y)
	_rider_yaw = heading
	vel = vel.slide(n) * 0.30 + n * minf(hit * 0.12, 2.0)
	event.emit("wrecked" if state == S.WRECKED else "crash", {"kind": kind, "hit": hit})


# ---------------------------------------------------------------- off the bike
func _fly(dt: float) -> void:
	_tumble += dt
	_rider_vel.y -= 12.0 * dt
	_rider_pos += _rider_vel * dt
	var floor_y := CityMap.height(Vector2(_rider_pos.x, _rider_pos.z)) + 0.20
	if _rider_pos.y < floor_y:
		_rider_pos.y = floor_y
		if _rider_vel.y < -2.0: event.emit("thud", {"at": _rider_pos})
		_rider_vel.y = maxf(0.0, -_rider_vel.y * 0.25 - 0.3)
		_rider_vel.x *= exp(-5.0 * dt)
		_rider_vel.z *= exp(-5.0 * dt)
	var out: Vector2 = race.city.map.push_out(Vector2(_rider_pos.x, _rider_pos.z), 0.4)
	_rider_pos += Vector3(out.x, 0, out.y)
	vel *= exp(-3.0 * dt)
	pos += vel * dt
	pos += race.city.map.push_out(pos, RADIUS)


func _off_bike(dt: float) -> void:
	if state == S.DOWN:
		_fly(dt)
	else:
		_tumble += dt
	stage += dt / (DURATION[state] * _rule("stall", 1.0))
	if is_player and Input.is_action_just_pressed("mash"):
		stage += 0.16
	if stage < 1.0:
		return
	stage = 0.0
	match state:
		S.DOWN: state = S.GETUP
		S.GETUP: state = S.RUN
		S.RUN:
			state = S.LIFT
			_lift_from = pos
			_lift_to = _clear_spot(pos)
		S.LIFT: _remount()


## Where to set the bike down so we don't remount nose-first into whatever we just hit.
func _clear_spot(from: Vector2, reach := 0.0) -> Vector2:
	var d := CityMap.leg_dir(gate)
	var r := Vector2(-d.y, d.x)
	var fwd := 0.0
	while fwd <= reach:
		for x in [0.0, 2.0, -2.0, 3.0, -3.0, 4.5, -4.5, 6.0, -6.0]:
			var p: Vector2 = from + r * x + d * fwd
			if race.city.map.push_out(p, RADIUS + 0.2) != Vector2.ZERO:
				continue
			var clear := true
			for car in race.traffic.near(p, 12.0):
				for ahead in [0.0, 2.5, 5.0, 7.5]:
					var l: Vector2 = car.to_local2(p + d * ahead)
					clear = clear and not (absf(l.x) < car.hw + 0.9 and absf(l.y) < car.hl + 0.9)
			if race.crowd: clear = clear and race.crowd.near(p + d * 1.5, 2.2).is_empty()
			if clear:
				return p
		fwd += 4.0
	return from


func _remount() -> void:
	state = S.RIDE
	_eat_lock = 0.8
	invuln = _rule("grace", 2.2)
	balance = 100.0
	vel = forward() * 3.5
	steer = 0.0
	event.emit("remount", {})


## Reset key, or an AI that got stuck: back onto the route, facing the next turn.
func respawn() -> void:
	var d := CityMap.leg_dir(gate)
	var a: Vector2 = CityMap.ROUTE[mini(gate, CityMap.FINISH) - 1]
	var t := clampf((pos - a).dot(d), 0.0, a.distance_to(CityMap.ROUTE[mini(gate, CityMap.FINISH)]) - 8.0)
	var rt := Vector2(-d.y, d.x)
	pos = _clear_spot(a + d * t + rt * 5.0 * CityMap.side, 24.0)
	pos += race.city.map.push_out(pos, RADIUS)
	heading = atan2(-d.x, -d.y)
	vel = d * 3.0
	invuln = 2.5
	hop = false
	_moved = true


# ---------------------------------------------------------------- combat
func attack(side := 0) -> void:
	if swing > 0.0 or swing_cd > 0.0 or state != S.RIDE:
		return
	if side == 0:                                         # swing toward the closest rider
		side = 1
		var best := 6.0
		var r := Vector2(-forward().y, forward().x)
		for o in race.bikes:
			if o != self and o.state == S.RIDE and pos.distance_to(o.pos) < best:
				best = pos.distance_to(o.pos)
				side = 1 if (o.pos - pos).dot(r) >= 0.0 else -1
	swing_side = side
	swing = 0.001
	swing_hit = false
	_end_boost()
	event.emit("swing", {})


func _fight(dt: float) -> void:
	if swing <= 0.0:
		return
	swing += dt / SWING_TIME
	if swing > 0.30 and swing < 0.66 and not swing_hit:
		var f := forward()
		var r := Vector2(-f.y, f.x)
		for o in race.bikes:
			if o == self or o.state != S.RIDE or o.invuln > 0.0:
				continue
			var d: Vector2 = o.pos - pos
			var x := d.dot(r) * swing_side
			if x > -0.2 and x < 2.4 and absf(d.dot(f)) < 1.9:
				swing_hit = true
				o.struck(self, r * swing_side)
				event.emit("hit", {"victim": o})
				break
	if swing >= 1.0:
		swing = 0.0
		swing_cd = 0.25


func struck(by: Bike, push: Vector2) -> void:
	flinch = 1.0
	_end_boost()
	_hit_by = by
	_hit_at = race.time
	vel = vel * 0.84 + push * 3.0
	balance -= 58.0 if by.is_player else 38.0 * _rule("shove", 1.0)
	hurt(4.0)
	event.emit("struck", {"by": by})
	if steady() <= 0.0 and state == S.RIDE:
		crash("U-LOCK", push, 6.0)


# ---------------------------------------------------------------- presentation
func _ground() -> float:
	return CityMap.height(pos)


func _animate(dt: float) -> void:
	_pose(dt)
	for w in _welds: if is_instance_valid(w): w.move(_moved)
	if _moved: reset_physics_interpolation()
	_moved = false


func _pose(dt: float) -> void:
	_anim += dt
	var ground := _ground()                              # eased over a kerb, but never further from the road than that
	_level = clampf(move_toward(_level, ground, maxf(dt, 0.02) * 2.5), ground - KERB, ground + KERB)
	position = Vector3(pos.x, _level + air(), pos.y)
	_tilt = lerpf(_tilt, atan(_slope), 1.0 - exp(-8.0 * dt))
	var pitch := 0.10 * smoothstep(0.0, 0.07, _hop_t) * (1.0 - smoothstep(0.07, 0.20, _hop_t)) if hop else 0.0      # front wheel up a touch first, level from the top on, so both land together
	_landed = 0.0 if hop else move_toward(_landed, 1.0, dt / LAND_TIME)
	if hop: _off_seat = move_toward(_off_seat, 1.0, dt / 0.09)
	else: _off_seat = 1.0 - 2.0 * smoothstep(0.0, 0.28, _landed) + 1.5 * smoothstep(0.28, 0.65, _landed) - 0.5 * smoothstep(0.65, 1.0, _landed)      # the legs give, push back, then sit
	var bow := pitch + 0.45 * maxf(0.0, -_off_seat)       # and the elbows with them
	rotation = Vector3(_tilt + pitch, heading, 0)
	var v := vel.dot(forward())
	var up := state in [S.GRID, S.RIDE, S.DONE]
	var worn := 1.0 - hp / 100.0
	if up and state != S.DONE:
		var target := -steer * clampf(v / 14.0, 0.0, 1.0) * (0.62 if skidding else 0.48)
		_lean = lerpf(_lean, target, 1.0 - exp(-9.0 * dt))
		visual.roll(v * dt, skidding)
	elif state == S.DONE: visual.roll(vel.length() * 0.25 * dt, true)      # the front wheel scrubs round
	var slip := atan2(vel.dot(Vector2(-forward().y, forward().x)), maxf(v, 2.0)) if up else 0.0
	var shimmy := sin(_anim * 34.0) * 0.16 * loose()
	visual.pose(steer * lerpf(0.55, 0.14, clampf(v / 14.0, 0, 1)) + slip * 0.55 + shimmy, worn * worn * 0.16)
	var blink := invuln > 0.0 and invuln < INF and int(invuln * 12.0) % 2 == 0 and is_player
	visual.visible = not blink
	rig.visible = not blink
	_smoke.emitting = (skidding or loose() > 0.5) and state in [S.RIDE, S.DONE] or state == S.GRID and _anim < 0.3      # a puff on the start line: the first smoke ever drawn costs a 90 ms hitch, so not mid-race
	var flat := Basis(Vector3.RIGHT, -pitch)
	_shadow.transform = Transform3D(flat, flat * Vector3(0, _shadow_up - air(), 0))
	if state == S.DONE:
		_slope = CityMap.slope(pos, forward())
		var down := smoothstep(0.05, 0.40, stop_t)                                        # laid over, inside foot out
		var rest := smoothstep(_stop_time - 0.30, _stop_time + 0.25, stop_t)              # back up on that foot
		var wag := sin(maxf(0.0, stop_t - _stop_time) * 13.0) * exp(-5.0 * maxf(0.0, stop_t - _stop_time)) * 0.07 * rest      # rocks as it bites
		visual.pose(stop_turn * lerpf(0.75, 0.40, rest) * down, worn * worn * 0.16 * (1.0 - rest))
		visual.transform = Transform3D(Basis(Vector3.BACK, lerpf(_lean, stop_turn * (lerpf(0.60, 0.13, rest) + wag), down)), Vector3.ZERO)
		rig.global_transform = global_transform * visual.transform
		rig.skid_stop(visual, stop_turn, down, rest, stop_style, smoothstep(_stop_time + 0.10, _stop_time + 0.65, stop_t), _anim, smoothstep(0.0, 1.0, tuck))
		return
	if up:
		var sway := sin(visual.crank_angle) * throttle * (1.0 - clampf(v / 12.0, 0.0, 0.75))
		visual.transform = Transform3D(Basis(Vector3.BACK, _lean - sway * 0.09 + sin(_anim * 40.0) * flinch * 0.08 + shimmy * 0.6), Vector3.ZERO)
		rig.global_transform = global_transform * visual.transform
		var effort := clampf(throttle * (1.25 - v / top), 0.0, 1.0)
		rig.ride(visual, effort, sway, swing, swing_side, flinch, -steer * 0.35, eating, smoothstep(0.0, 1.0, tuck), _off_seat, bow)
		return
	var fall := 1.0
	if state == S.LIFT: fall = 1.0 - smoothstep(0.15, 0.85, stage)
	if state == S.DOWN: fall = smoothstep(0.0, 0.3, stage)
	visual.transform = Transform3D(Basis(Vector3.BACK, _side * fall * 1.42), Vector3(0, 0.12 * fall, 0))
	var mount := Vector3(pos.x, 0, pos.y) + Basis(Vector3.UP, heading) * Vector3(-0.45, 0, 0.0)
	var g := _ground()
	match state:
		S.DOWN, S.WRECKED:
			var t := smoothstep(0.0, 0.9, _tumble)
			var limp := smoothstep(0.7, 1.2, _tumble)
			rig.global_transform = Transform3D(Basis(Vector3.UP, _rider_yaw) * Basis(Vector3.RIGHT, -t * (PI * 0.5 + TAU)), _rider_pos)
			rig.tumble(_tumble, limp)
		S.GETUP:
			var p := Vector3(_rider_pos.x, CityMap.height(Vector2(_rider_pos.x, _rider_pos.z)), _rider_pos.z)
			rig.global_transform = Transform3D(Basis(Vector3.UP, _rider_yaw) * Basis(Vector3.RIGHT, -PI * 0.5 * (1.0 - smoothstep(0.0, 0.8, stage))), p)
			rig.stand(0.0, 0.0, 1.0 - stage)
		S.RUN:
			var from := Vector3(_rider_pos.x, CityMap.height(Vector2(_rider_pos.x, _rider_pos.z)), _rider_pos.z)
			var to := Vector3(mount.x, g, mount.z)
			var d := to - from
			if d.length() > 0.2: _rider_yaw = lerp_angle(_rider_yaw, atan2(-d.x, -d.z), 0.3)
			rig.global_transform = Transform3D(Basis(Vector3.UP, _rider_yaw), from.lerp(to, stage))
			rig.stand(stage * DURATION[S.RUN] * 15.0, 1.0, 0.1)
			var goal := CityMap.leg_dir(gate)               # turn the bike back toward the route while nobody is looking
			heading = lerp_angle(heading, atan2(-goal.x, -goal.y), 0.12)
		S.LIFT:
			pos = _lift_from.lerp(_lift_to, smoothstep(0.3, 1.0, stage))
			var goal := CityMap.leg_dir(gate)
			heading = lerp_angle(heading, atan2(-goal.x, -goal.y), 0.2)
			_rider_yaw = lerp_angle(_rider_yaw, heading, 0.25)
			rig.global_transform = Transform3D(Basis(Vector3.UP, _rider_yaw), Vector3(mount.x, g, mount.z))
			var inv := rig.global_transform.affine_inverse() * global_transform * visual.transform
			rig.stand(0.0, 0.0, fall, [inv * visual.grip(0), inv * visual.grip(1)], smoothstep(0.0, 0.25, stage))
