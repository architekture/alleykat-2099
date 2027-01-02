extends Node
## Headless gameplay checks, driven through the real input actions. Run all with tests/run.sh
var r: Race
var p: Bike
var fails := 0

## Stand-in for a new player: rides the line but fails to react to about 40% of traffic, and never fights.
class Novice extends Rival:
	func _avoid(b: Bike, v: float) -> void:
		if hash(int(b.race.time * 0.4)) % 100 < 40: _brake = 0.0
		else: super(b, v)

## Stand-in for a player dodging the traffic: rides the right-hand sidewalk (or hugs the curb) and weaves round whatever is there,
## seeing it about a second ahead.
class Cheat extends Rival:
	var hug := false
	var aim := Vector2.ZERO
	func think(b: Bike, dt: float) -> void:
		aim = Vector2.ZERO
		super(b, dt)
		if aim != Vector2.ZERO: b.steer_in = clampf(-3.0 * wrapf(atan2(-aim.x, -aim.y) - b.heading, -PI, PI), -1.0, 1.0)
	func _avoid(b: Bike, v: float) -> void:
		var g := clampi(b.gate, 1, CityMap.FINISH)
		if CityMap.on_rail(b.pos) or b.pos.x < CityMap.level.RAIL_X + 60.0 or b.pos.distance_to(CityMap.ROUTE[g]) < 48.0 or b.pos.distance_to(CityMap.ROUTE[g - 1]) < 32.0:
			lane = clampf(lane, -5.0, 5.0)
			_lane_goal = clampf(_lane_goal, -5.0, 5.0)
			super(b, v)                                    # corners and open road: like everybody else
			return
		_brake = 0.0
		var road: float = CityMap.LEG_HALF[g - 1]
		var d := CityMap.leg_dir(g)
		var rt := Vector2(-d.y, d.x)
		var from: Vector2 = CityMap.ROUTE[g] + d * (b.pos - CityMap.ROUTE[g]).dot(d)
		var now := (b.pos - from).dot(rt)
		var best := INF
		for o in ([-0.45, -0.3, -0.15] if hug else [0.1, 0.8, 1.4, 2.0, 2.6, 3.1, 3.5]):
			var at: float = road + o
			var cost := 0.0 if absf(at - _lane_goal) < 0.1 else 3.0 + absf(at - now) * 0.4      # make your mind up
			if not hug: cost += (3.5 - o) * 0.8                                    # nothing but people along the shop fronts
			var path := func(fwd: float) -> float: return lerpf(now, at, smoothstep(0.0, 4.0 + 4.0 * absf(at - now), fwd))      # it takes a while to get over there
			for k in range(1, 15):
				if b.race.city.map.push_out(from + rt * path.call(k * 1.5) + d * k * 1.5, 0.66) != Vector2.ZERO: cost += 30.0 / (k + 1.0)
			for q in b.race.crowd.near(b.pos + d * 8.0, 9.0):
				var fwd: float = (q.pos - b.pos).dot(d)
				if fwd > 0.5 and absf((q.pos - from).dot(rt) - path.call(fwd)) < 0.8: cost += 12.0 / (1.0 + fwd * 0.3)
			if cost < best:
				best = cost
				_lane_goal = at
		_lane_timer = 0.7
		aim = d * 7.0 + rt * clampf(_lane_goal - now, -1.9, 1.9)

func _ready() -> void:
	for i in 3:
		if Game.DIFFICULTY[i][0].to_lower() in Game.args: Game.difficulty = i
	for i in CityMap.LEVELS.size():
		if CityMap.LEVELS[i] in Game.args: Game.level = i
	for id in Riders.ids():
		if id in Game.args: Game.rider = id
	seed(int(Game.args[1]) if Game.args.size() > 2 else 1)
	AudioServer.set_bus_mute(0, true)
	await call(Game.args[0])
	DirAccess.remove_absolute(Game.save_path)              # --test gives each run its own save files
	for n in Save.SLOTS + 1: Save.erase(n)
	print("%s %s" % ["FAIL" if fails else "PASS", " ".join(Game.args)])
	get_tree().quit(1 if fails else 0)

## Both wheels go round, all the way round, whatever they are made of; and a skid stops the back one only.
func wheels() -> void:
	for w in Game.PARTS.RIMS.size():
		var v := BikeVisual.new()
		add_child(v)
		v.setup({"RIMS": w})
		for worn in [0.0, 0.16]:
			var gone := [0.0, 0.0]
			var skid := [0.0, 0.0]
			for i in 400:
				var was := [v.wheel_f.basis, v.wheel_r.basis]
				v.roll(0.06, i >= 200)
				v.pose(0.2 * sin(i * 0.05), worn)
				for k in 2: (gone if i < 200 else skid)[k] += _rolled(was[k], [v.wheel_f, v.wheel_r][k].basis)
			var due := 200 * 0.06 / 0.34
			check(absf(gone[0] - due) < 0.7 and absf(gone[1] - due) < 0.7, "%s, %s: 12 m of road is %.1f rad; the front wheel does %.1f, the rear %.1f" % [Game.PARTS.RIMS[w][0], "bent" if worn > 0.0 else "straight", due, gone[0], gone[1]])
			check(absf(skid[0] - due) < 0.7 and absf(skid[1]) < 0.01, "  in a skid the front does %.1f and the rear %.1f" % skid)
		v.free()
	var odd := BikeVisual.new()
	add_child(odd)
	odd.setup({"RIMS": Game.PARTS.RIMS.find_custom(func(o: Array) -> bool: return o[1] == "deep_odd")})
	check(odd.wheel_f.mesh != odd.wheel_r.mesh, "the mismatched set has two different wheels")
	odd.setup({"TIRES": Game.PARTS.TIRES.find_custom(func(o: Array) -> bool: return o[1] == "pink_logo")})
	var tread := func(w: MeshInstance3D) -> Material: return w.get_surface_override_material(0)
	check(tread.call(odd.wheel_f) == Psx.mat("tread#ff3a9a") and tread.call(odd.wheel_r) == Psx.mat("tread#38e8ff"), "and those tires are pink in front, aqua behind")
	odd.free()
	for i in Game.PARTS.CRANKS.size(): if not Game.GEAR.has(Game.kind("CRANKS", i)): check(false, "%s has no gear" % Game.PARTS.CRANKS[i][0])
	boot(false, true)                                      # and in a race, on every bike
	await until(func() -> bool: return r.countdown <= 0.0)
	await ticks(120)
	for b in r.bikes: b.hp = 60.0                          # nobody's wheels are straight
	var gone := {}
	var road := {}
	var last := {}
	for i in 240:
		await get_tree().physics_frame
		for b in r.bikes:
			if b.state != Bike.S.RIDE:
				last.erase(b)
				continue
			if last.has(b):
				gone[b] = gone.get(b, 0.0) + _rolled(last[b][0], b.visual.wheel_f.basis)
				road[b] = road.get(b, 0.0) + last[b][1].distance_to(b.pos) / 0.34
			last[b] = [b.visual.wheel_f.basis, b.pos]
	for b in gone: check(road[b] > 5.0 and gone[b] / road[b] > 0.85, "%s: front wheel turned %.0f of %.0f rad" % [b.racer, gone[b], road[b]])
	check(gone.size() >= 8, "%d riders looked at" % gone.size())

## How far a wheel rolled forwards between two poses.
func _rolled(a: Basis, b: Basis) -> float:
	var hub := (a.x + b.x).normalized()
	var u := (a.y - hub * a.y.dot(hub)).normalized()
	var v := (b.y - hub * b.y.dot(hub)).normalized()
	return -u.signed_angle_to(v, hub)

func check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("  %s %s" % ["ok  " if ok else "FAIL", what])

func ticks(n: int) -> void:
	for i in n: await get_tree().physics_frame

func until(f: Callable, limit := 900) -> int:
	for i in limit:
		if f.call(): return i
		await get_tree().physics_frame
	return -1

func boot(solo := true, auto := false) -> void:
	r = Race.new(auto)
	add_child(r)
	p = r.player
	if solo:                                       # empty street, player only
		r.traffic.target = 0
		for c in r.traffic.cars: c.queue_free()
		r.traffic.cars.clear()
		r.crowd.resize(0)
		for b in r.bikes.duplicate():
			if b != p:
				r.bikes.erase(b)
				b.queue_free()
		r.countdown = 0.0
		p.state = Bike.S.RIDE

func put(at: Vector2, dir: Vector2, gate: int, speed := 0.0) -> void:
	p.place_at(at, atan2(-dir.x, -dir.y))
	p.gate = gate
	p.vel = dir * speed

func axis(a: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	Input.parse_input_event(e)

func button(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = down
		Input.parse_input_event(e)
		await ticks(2)

func car_at(at: Vector2, facing: Vector2, kind := "Sedan") -> Traffic.Car:
	var c := Traffic.Car.new()
	var k: Array = Traffic.KINDS[kind]
	c.kind = kind; c.hw = k[0]; c.hl = k[1]; c.cruise = 0.0; c.pos = at; c.facing = facing; c.stunned = 1e9
	c.ns = absf(facing.y) > 0.5; c.street = 1; c.dir = signf(facing.y) if c.ns else signf(facing.x)
	r.traffic.add_child(c)
	r.traffic._plan(c)
	r.traffic.cars.append(c)
	r.traffic._rebucket()
	return c

# ---------------------------------------------------------------- tests
func controls() -> void:
	boot()
	put(Vector2(-134, -1100), Vector2.DOWN, 3)
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.5)
	await ticks(600)
	var half := p.speed()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await ticks(480)
	var full := p.speed()
	check(half > 4 and half < full * 0.65, "right trigger is analog: half %.1f m/s, full %.1f m/s" % [half, full])
	var c0 := p.visual.crank_angle
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	await ticks(10)
	check(p.visual.crank_angle != c0, "no coasting: cranks turn with throttle released")
	var v0 := p.speed()
	axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await ticks(2)
	c0 = p.visual.crank_angle
	await ticks(28)
	check(p.skidding and p.visual.crank_angle == c0, "left trigger skid locks the cranks")
	check(p.speed() < v0 - 3.5, "skid sheds speed: %.1f -> %.1f" % [v0, p.speed()])
	await ticks(150)
	check(p.speed() < 0.5, "skid reaches a full stop")
	axis(JOY_AXIS_TRIGGER_LEFT, 0.0)

func powerslide() -> void:
	boot()
	var yaw := []
	var held := []
	for lt in [0.0, 1.0]:
		put(Vector2(-130, -1000), Vector2.DOWN, 3, 15.0)
		p.steer = 0.0
		axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		axis(JOY_AXIS_TRIGGER_LEFT, lt)
		axis(JOY_AXIS_LEFT_X, 1.0)
		var h := p.heading
		await ticks(36)
		yaw.append(absf(wrapf(p.heading - h, -PI, PI)))
		held.append(absf(p.vel.dot(Vector2(-p.forward().y, p.forward().x))))
	check(yaw[1] > yaw[0] * 1.35, "powerslide turns tighter: %.0f vs %.0f deg" % [rad_to_deg(yaw[1]), rad_to_deg(yaw[0])])
	check(held[1] > 2.5 and held[1] > held[0] * 2.0, "rear end steps out: %.1f vs %.1f m/s sideways" % [held[1], held[0]])
	axis(JOY_AXIS_LEFT_X, 0.0)
	axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	await ticks(2)
	check(p.boost > 0.0, "releasing a held slide gives a boost")
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func stall() -> void:
	for kind in ["Sedan", "Bus"]:
		if r: r.queue_free()
		boot()
		put(Vector2(-134, -1000), Vector2.DOWN, 3, 15.0)
		car_at(Vector2(-134, -975), Vector2.DOWN, kind)
		axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		var seen := {}
		var n := await until(func() -> bool: seen[p.state] = true; return p.state == Bike.S.DOWN, 240)
		check(n >= 0, "%s: hitting it knocks the rider off" % kind)
		check(p.hp < 95.0, "%s: bike damaged to %.0f%%" % [kind, p.hp])
		var t := await until(func() -> bool: seen[p.state] = true; return p.state == Bike.S.RIDE)
		check(seen.has(Bike.S.GETUP) and seen.has(Bike.S.RUN) and seen.has(Bike.S.LIFT), "%s: gets up, runs back, lifts the bike" % kind)
		check(t > 120 and t < 260, "%s: stalled %.1f s" % [kind, t / 60.0])
		await ticks(240)
		check(p.pos.y > -960.0, "%s: rides on past the car" % kind)
		if kind == "Bus": continue
		put(Vector2(-134, -900), Vector2.DOWN, 3, 15.0)
		p.invuln = 0.0
		car_at(Vector2(-134, -880), Vector2.DOWN)
		await until(func() -> bool: return p.state == Bike.S.DOWN, 240)
		var t2 := 0
		while p.state != Bike.S.RIDE and t2 < 400:
			await button(JOY_BUTTON_A)
			t2 += 4
		check(t2 < t * 0.7, "mashing A is faster: %.1f s" % (t2 / 60.0))
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func wreck() -> void:
	boot()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	var hits := 0
	while p.state != Bike.S.WRECKED and hits < 12:       # ride into the Drag storefronts until it folds
		put(Vector2(-134, -1000 + hits * 8), Vector2.LEFT, 3, 14.0)
		p.invuln = 0.0
		p.state = Bike.S.RIDE
		await until(func() -> bool: return p.state != Bike.S.RIDE, 120)
		hits += 1
	check(p.state == Bike.S.WRECKED and p.hp <= 0.0, "bike is totaled after %d wall crashes" % hits)
	check(hits >= 4 and hits <= 9, "takes a sensible number of crashes")
	await ticks(130)
	check(r.over and p.place == 0, "totaling the bike ends the race as a loss")
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func ulock() -> void:
	boot()
	var o := r._add_bike("DUMMY", Rival.ROSTER[0][1])
	o.state = Bike.S.RIDE
	var swings := 0
	while o.state == Bike.S.RIDE and swings < 8:
		put(Vector2(-134, -1000), Vector2.DOWN, 3, 10.0)
		o.place_at(Vector2(-135.6, -1000), PI)            # riding on our right (south-bound, west is right)
		o.gate = 3
		o.vel = Vector2.DOWN * 10.0
		var hp := o.hp
		button(JOY_BUTTON_X)
		await ticks(52)
		swings += 1
		if swings == 1:
			check(p.swing_side == 1, "swings toward the rider alongside")
			check(o.hp < hp and o.balance < 60.0, "hit lands: balance %.0f, bike %.0f%%" % [o.balance, o.hp])
	check(o.state != Bike.S.RIDE and swings == 2, "second hit takes them down (%d swings)" % swings)
	r._add_bike("BULLY", Rival.ROSTER[2][1])
	var b: Bike = r.bikes[-1]
	b.ai = Rival.new(1.0, 1.0, 0.0)
	b.state = Bike.S.RIDE
	var hit := false
	for i in 12:
		if hit: break
		put(Vector2(-130, -900), Vector2.DOWN, 3, 10.0)
		p.invuln = 0.0
		b.place_at(Vector2(-131.4, -900), PI)
		b.gate = 3
		b.vel = Vector2.DOWN * 10.0
		hit = await until(func() -> bool: return p.flinch > 0.0, 60) >= 0
	check(hit, "AI racers swing back")

## Drops when somebody goes down or takes a lock, stains where they land, nothing when it is off or too far to see.
func blood() -> void:
	boot()
	var stains := func() -> int: return r.blood._next[0] + r.blood._next[1]
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 12.0)
	await ticks(5)
	check(r.blood.drops.is_empty() and stains.call() == 0, "a clean road to begin with")
	p.crash("CAR", Vector2.UP, 10.0)
	check(r.blood.drops.size() == 10, "going down sheds %d drops" % r.blood.drops.size())
	await until(func() -> bool: return r.blood._next[0] > 0, 120)
	check(r.blood._next[0] == 1, "one bigger stain where they hit the ground")
	await ticks(90)
	var n: int = stains.call()
	check(n == 17 and r.blood.drops.is_empty() and r.blood._air.visible_instance_count == 0, "every drop lands and stays (%d stains)" % n)
	for at in [p.position, p.position + Vector3(9, 3, 0), Vector3(-40, 9, 300)]:      # road and sidewalk
		var flat := Blood.lie(at, 0.3)
		check(absf(flat.origin.y - CityMap.height(Vector2(at.x, at.z)) - 0.025) < 0.001 and flat.basis.y.normalized().y > 0.95, "a stain lies on the ground at %.0f, %.0f" % [at.x, at.z])
	var o := r._add_bike("DUMMY", Rival.ROSTER[0][1])
	o.state = Bike.S.RIDE
	o.place_at(p.pos + Vector2(2, 4), PI)
	o.struck(p, Vector2.LEFT)
	check(o.state == Bike.S.RIDE and r.blood.drops.size() == 7, "a lock that lands: %d drops, still riding" % r.blood.drops.size())
	await ticks(90)
	n = stains.call()
	o.place_at(p.pos + Vector2(0, 100), PI)
	o.crash("WALL", Vector2.UP, 8.0)
	check(r.blood.drops.is_empty(), "nothing for somebody 100 m away")
	Game.blood = false
	p.state = Bike.S.RIDE
	put(Vector2(-134, -960), Vector2.DOWN, 3, 12.0)
	p.crash("CAR", Vector2.UP, 10.0)
	await ticks(90)
	check(r.blood.drops.is_empty() and stains.call() == n, "nothing at all with BLOOD off")
	Game.blood = true
	for i in 300: r.blood.stain(p.position, 0.2, 1)
	check(r.blood._ground[1].visible_instance_count == Blood.STAINS, "the oldest stains go after %d" % Blood.STAINS)

func jam() -> void:
	boot()
	put(Vector2(-134, -1000), Vector2.DOWN, 3)
	for x in [-136, -133.5, -130.5, -127.5, -124.5]: car_at(Vector2(x, -993), Vector2.DOWN, "Bus")
	await key("reset_bike")
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	await ticks(240)
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	check(p.pos.y > -985.0, "reset clears a wall of buses (z %.0f)" % p.pos.y)
	for c in r.traffic.cars: c.queue_free()
	r.traffic.cars.clear()
	r.traffic.target = 40
	put(Vector2(212, 0), Vector2.RIGHT, 6)                 # sit in the 6th & Trinity junction for four minutes
	var worst := 0.0
	var idle := {}
	for i in 60 * 240:
		p.vel = Vector2.ZERO
		p.state = Bike.S.GRID
		if i % 60 == 0:
			for c in r.traffic.cars:
				idle[c] = idle.get(c, 0) + 1 if c.spd < 0.5 else 0
				worst = maxf(worst, idle[c])
		await get_tree().physics_frame
	check(worst < 60.0, "no permanent gridlock: longest standstill %d s" % worst)

func _look(m: Menu) -> String:                              # which meshes and materials ended up on screen
	var look := ""
	for c in (m.bike if m.section == Menu.BIKE else m.rig).find_children("*", "MeshInstance3D", true, false):
		look += str(c.mesh.get_rid().get_id())
		for k in c.mesh.get_surface_count(): look += "/%d" % c.get_surface_override_material(k).get_instance_id()
	return look

## Everybody can be picked, in the clothes you have on; and whoever it is, is who you look at in the rack, who races and who is there next time.
func _pick_rider(m: Menu) -> void:
	var fit := Game.loadout.duplicate()
	var looks := {}
	var ids := Riders.ids()
	check(ids.size() >= 4 and Game.rider == ids[m.row], "%d riders, starting on the one you are" % ids.size())
	var first := m.row
	for i in ids.size():
		m._move(1)
		check(Game.rider == ids[m.row] and m.rig.who == Game.rider, "down picks " + Riders.all[m.row].name)
		looks[_look(m)] = true
		var it: Dictionary = Riders.all[m.row]
		var lines: Array = Menu.Panel_.fold(it.words, 27)
		check(it.name.length() <= 27 and it.job.length() <= 27 and lines.size() <= 4 and lines.all(func(s: String) -> bool: return s.length() <= 27), "  what there is to say about them fits")
		var g := GearView.new()
		add_child(g)
		g.show_gear("TOP", 0)
		await get_tree().process_frame
		check(g._shown[2] == Game.rider, "  and is who wears it in the rack")
		g.free()
	var tall := Riders.all.map(func(o: Dictionary) -> float: return Riders.height(o.body))
	check(tall.min() > 1.60 and tall.max() < 1.88 and tall.max() - tall.min() > 0.08, "nobody is the same height, nobody too tall for the bike (%.2f to %.2f m)" % [tall.min(), tall.max()])
	check(m.row == first and looks.size() == ids.size(), "the list goes round, and nobody looks like anybody else")
	check(Game.loadout == fit and not m.rig.combed, "nobody changed clothes, but hats are off for the photo")
	m.hold = 0.0
	for i in ids.size():                                          # they strike a pose, facing you, and then stand around
		m._move(1)
		var turned := 0.0
		var posed := 0.0
		var plain := m.rig._plain
		for f in ceili(Poses.LENGTH[Game.rider] * 60) + 5:
			await get_tree().process_frame
			turned = maxf(turned, absf(angle_difference(m.rig.rotation.y, PI)))
			if m._picked < Poses.LENGTH[Game.rider]: posed = maxf(posed, Poses.at(Game.rider, m._picked).k)
		var signs := m.rig._signs.values().filter(func(o: Node3D) -> bool: return o.visible)
		check(turned < 0.01 and posed == 1.0, "%s strikes a pose without turning round" % Game.rider)
		check(m._picked >= Poses.LENGTH[Game.rider] and signs.is_empty() and m.rig.parts.Head.get_surface_override_material(m.rig._face()) == plain, "  and goes back to standing around")
	m._move(1)
	for i in 120: await get_tree().process_frame
	check(m.rig.position.distance_to(Menu.CHART) < 0.01, "they stand at the chart")
	await press(KEY_ENTER)
	check(m.section == Menu.FITS, "Enter goes on to the clothes")
	for i in 120: await get_tree().process_frame
	check(m.rig.position.distance_to(Menu.RIDER) < 0.01 and m._walk == 0.0, "and the rider walks over to the rail")
	check(m.rig.combed == (Game.kind("HEADWEAR", Game.loadout.HEADWEAR) != "none"), "with the hat back on")
	m._pan(-1)

## The left stick turns what is on the turntable, both ways, and only round. Let go, it stays for a moment, then it is turning by itself again.
func _handle(g: GearView) -> void:
	for side in [1.0, -1.0]:
		axis(JOY_AXIS_LEFT_X, side)
		for i in 30: await get_tree().process_frame             # up to speed
		var was := g.turn
		for i in 30: await get_tree().process_frame
		var went := wrapf(g.turn - was, -PI, PI)
		check(absf(went + side * GearView.PUSH * 0.5) < 0.1, "  stick %s: it goes along, %.1f radians in half a second" % ["right" if side > 0.0 else "left", absf(went)])
		axis(JOY_AXIS_LEFT_X, 0.0)
		for i in 32: await get_tree().process_frame
		check(absf(g._speed) < 0.1, "  let go: it stays like that for a moment")
		for i in 180: await get_tree().process_frame
		check(absf(g._speed - GearView.TURN) < 0.02, "  and then it is turning by itself")
	axis(JOY_AXIS_LEFT_Y, 1.0)
	for i in 30: await get_tree().process_frame
	check(absf(g._speed - GearView.TURN) < 0.02 and g._table.rotation.x == 0.0 and g._table.rotation.z == 0.0, "  stick down: nothing happens")
	axis(JOY_AXIS_LEFT_Y, 0.0)
	await get_tree().process_frame


## V and Y open the whole bike, the rider on it or the outfit, turning like the clothes do. Nothing else works until it is closed, and nothing changed.
func _spin(m: Menu) -> void:
	var here := m.section
	var had := [Game.loadout.duplicate(), Game.rider]
	for section in [Menu.BIKE, Menu.WHO, Menu.FITS]:
		m._pan(section - m.section)
		await press(KEY_V)
		var g := m.turntable
		check(m.showing and [g._bike != null, g._rig != null] == {Menu.BIKE: [true, false], Menu.WHO: [true, true], Menu.FITS: [false, true]}[section], "V in %s shows %s" % [Menu.TABS[section], {Menu.BIKE: "only the bike", Menu.WHO: "the rider on the bike", Menu.FITS: "the rider on foot"}[section]])
		var was := g.turn
		for i in 60: await get_tree().process_frame
		check(m.show_t == 1.0 and absf(fposmod(g.turn - was, TAU) - GearView.TURN) < 0.03, "  turning as fast as the clothes on the rack")
		if g._rig: check(g._rig.who == Game.rider and g._rig.combed == (section == Menu.FITS and Game.kind("HEADWEAR", Game.loadout.HEADWEAR) != "none"), "  that is you, dressed as on the screen behind it")
		await _handle(g)
		var row := m.row
		for k in [KEY_S, KEY_D, KEY_E, KEY_ENTER, KEY_R]: await press(k)
		check(m.showing and [m.section, m.row, m.pick] == [section, row, -1], "  and the menu behind it waits")
		await press(KEY_ESCAPE)
		check(not m.showing and m.leave < 0, "  Esc closes it, and only it")
		await button(JOY_BUTTON_Y)
		check(m.showing, "  Y opens it")
		await button(JOY_BUTTON_Y)
		check(not m.showing, "  and closes it")
	m._pan(Menu.RACES - m.section)
	await press(KEY_V)
	check(not m.showing, "V does nothing in RACES")
	check(had == [Game.loadout, Game.rider], "and nothing you ride or wear has changed")
	m._pan(here - m.section)

func garage() -> void:
	var m := Menu.new()
	add_child(m)
	m.page = "garage"
	for part in ["Pelvis", "Torso"]: check(m.rig.parts.has(part), "rider has a " + part)
	for section in [Menu.BIKE, Menu.WHO, Menu.FITS]:
		m._pan(1)
		check(m.section == section, "right pans to " + Menu.TABS[section])
		if section == Menu.WHO:
			await _pick_rider(m)
			continue
		for row in Menu.CATS[section].size():
			var cat: String = Menu.CATS[section][row]
			m.row = row
			var n: int = Game.PARTS[cat].size()
			var stats := {}
			var looks := {}
			var types := Game.kinds(cat)
			var seen := {}
			for i in types.size():                               # every type, and every variant of it
				m._swap(1)
				var first: int = Game.loadout[cat]
				var many := Game.variants(cat, Game.kind(cat, first)).size()
				for k in many:
					seen[Game.loadout[cat]] = true
					await get_tree().process_frame
					stats[str(Game.stats(Game.loadout))] = true
					looks[_look(m)] = true
					if many == 1 and section == Menu.BIKE: continue
					m._open_rack()
					if Game.PARTS[cat][first][1] == "none":
						check(m.pick < 0, "NONE has no rack to open")
						continue
					var had: int = Game.loadout[cat]
					m._browse(1)
					if Game.loadout[cat] != had: check(false, "%s: browsing the rack changes clothes" % cat)
					m._wear(cat, m.rack[m.pick])
					m.pick = -1
				if Game.loadout[cat] != first: check(false, "%s: variants of %s do not come round" % [cat, types[i]])
			check(seen.size() == n, "%s: %d types, all %d pieces can be reached" % [cat, types.size(), n])
			check(looks.size() == n, "%s: all %d options look different" % [cat, n])
			var rides: bool = section == Menu.BIKE and not cat in ["CHAIN", "GRIPS"]
			check(stats.size() == (types.size() if rides else 1), "%s: %s" % [cat, "every type has its own stats, whatever the variant" if rides else "for show, the stats stay as they are"])
			if section == Menu.FITS:
				m._inspect()
				for i in 50: await get_tree().process_frame
				check(m.fuss[cat] > 0.0, "rider checks out the " + cat)
				for i in m.rig.parts: check(m.rig.parts[i].transform.is_finite(), "%s pose is valid: %s" % [cat, i]) if not m.rig.parts[i].transform.is_finite() else null
	m.row = Menu.CATS[Menu.FITS].find("TOP")
	m._wear("TOP", Game.variants("TOP", "wind")[2])
	var names := []
	for i in 8:
		m._swap(1)
		m._wear("TOP", Game.variants("TOP", Game.kind("TOP", Game.loadout.TOP))[-1])      # any variant goes by the name of its type
		names.append(Game.on_row("TOP"))
	for cat in Menu.CATS[Menu.FITS] + ["FRAME", "BARS", "RIMS", "CRANKS", "TIRES"]: check(Game.kinds(cat).all(func(k: String) -> bool: return Game.ON_ROW.has(k) and Game.KINDS.has(k)), cat + " goes by the name of its type")
	check(Game.kinds("BOTTOM") == ["cutoffs", "cargo", "work", "runner", "lycra"], "bottoms come round in order")
	check(names == ["JUST A TEE", "GRAPHIC TEE", "LITTLE LEAGUE TEE", "TANK TOP", "ZIP-UP HOODIE", "SURPLUS JACKET", "CYCLING JERSEY", "CYCLING WINDBREAKER"], "tops come round by type: " + ", ".join(names))
	m.row = Menu.CATS[Menu.FITS].find("BAG")
	m._wear("BAG", 0)
	m.hold = 0.0
	await press(KEY_ENTER)
	check(m.pick == 0 and m.rack.size() == 5, "Enter opens the rack on the bag you have on, five of a kind")
	await press(KEY_S)
	await press(KEY_D)
	check(m.pick == 2 and Game.loadout.BAG == 0, "down and right browse, and change nothing")
	var was: float = m.window.turn
	for i in 60: await get_tree().process_frame
	check(m.open_t == 1.0 and m.window.turn > was, "it is open, and the bag is turning")
	await press(KEY_ESCAPE)
	check(m.pick < 0 and m.leave < 0 and Game.loadout.BAG == 0, "Esc closes it, and only it, with your own bag still on")
	await press(KEY_ENTER)
	await press(KEY_W)
	var last: int = m.rack[4]
	await press(KEY_ENTER)
	check(m.pick < 0 and Game.loadout.BAG == last, "Enter puts on the one you are looking at")
	await _spin(m)
	m._pan(Menu.BIKE - Menu.FITS)
	m.row = 0
	for i in 240: await get_tree().process_frame
	var still := m.cam.global_transform
	check(absf(still.basis.z.dot(m.bike.global_basis.x)) > 0.9999, "bike camera is square to the frame")
	for i in 5:
		m._move(1)
		for k in 20: await get_tree().process_frame
	check(m.cam.global_transform.is_equal_approx(still), "bike camera never moves")
	m._pan(Menu.FITS - Menu.BIKE)
	m.looking = ""
	var lo := Vector3.INF
	var hi := -Vector3.INF
	for i in 540:                                              # nine seconds of standing around
		m.rig.idle(i / 60.0, {})
		var h: Vector3 = m.rig.parts.ForearmR.position
		lo = lo.min(h)
		hi = hi.max(h)
	check((hi - lo).length() > 0.25, "idle rider fidgets (elbow travels %.2f m)" % (hi - lo).length())
	m._pan(2)
	check(m.section == Menu.RACES, "right from OPTIONS goes round to RACES")
	m._pan(-1)
	check(m.section == Menu.OPTIONS, "left from RACES goes round to OPTIONS")
	m._pan(1)
	for i in CityMap.LEVELS.size():                            # every star sits at its city, facing the player once the globe settles
		m._travel(i)
		check(absf(m.spin_goal - m.spin) < PI, "globe takes the short way to %s (%.0f degrees)" % [CityMap.info(i).NAME, rad_to_deg(m.spin_goal - m.spin)])
		m.spin = m.spin_goal
		m.t = 0.0
		await get_tree().process_frame
		var out: Vector3 = (m.stars[i].global_position - m.globe.global_position).normalized()
		check(out.z > 0.6 and m.stars[i].get_meta("size") > 0.0, "globe turns %s to the front (%.2f)" % [CityMap.info(i).NAME, out.z])
	Game.level = 0
	var b := Bike.new()
	b.setup({"FRAME": 2, "BARS": 2, "RIMS": 2, "CRANKS": 2, "TIRES": 0})
	var c := Bike.new()
	c.setup({"FRAME": 0, "BARS": 0, "RIMS": 0, "CRANKS": 0, "TIRES": 0})
	check(b.top > c.top + 2 and b.tough < c.tough, "parts reach the physics: top %.1f vs %.1f m/s, toughness %.2f vs %.2f" % [b.top, c.top, b.tough, c.tough])
	b.free()
	c.free()

func key(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		await ticks(2)

## Enter on an empty slot asks how hard, and this takes what it offers.
func _sign_up() -> void:
	await key("accept")
	await ticks(20)
	await key("accept")

## The game as it starts, but past the credits.
func _switch_on() -> Node:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	main.screen.finished.emit()
	return main

## The two cards before the film: on their own, and skipped one at a time.
func credits() -> void:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	var c: Credits = main.screen
	var heard := {}
	check(c._cells.all(func(q: Array) -> bool: return q[2] + Credits.FLIGHT < Credits.LEAN), "every piece of the logo is there before the last stroke leans on it")
	check(Array(Credits.WORDS.split("")).all(func(l: String) -> bool: return Credits.LETTERS.has(l)), "a letter for everything it says")
	var at := [-INF, INF]
	while main.screen == c:
		if c.card == 0:
			if c._tyre.playing and c._tyre.volume_db > -20.0: heard.skid = true
			if c._voice.playing: heard[c._voice.stream.resource_path.get_file()] = c._voice.bus
			at = [maxf(at[0], -c._bike.position.z), minf(at[1], -c._bike.position.z)]
		await ticks(1)
	check(heard.size() == 2 and heard.has("skid") and heard.get("ann_logo_0.wav") == &"ANNOUNCER", "a skid, and the announcer: %s" % heard)
	check(at[1] < -Credits.TALL * 0.9 and at[0] > Credits.TALL * 0.9, "the rider comes from off the picture and leaves it (%.1f to %.1f m)" % [at[1], at[0]])
	check(main.screen is Film, "then the film")
	main.free()
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	main.screen.t = -main.DARK                               # as in fullscreen: black first
	await ticks(50)
	check(main.screen is Credits and main.screen.t < 0.0 and main.screen._done.is_empty(), "a second of black, without a sound")
	await ticks(30)
	await press(KEY_F11)
	check(main.screen is Credits and main.screen.card == 0, "F11 is no reason to leave")
	await press(KEY_SPACE)
	check(main.screen is Credits and main.screen.card == 1, "a button: the next card")
	await key("accept")
	check(main.screen is Film, "another: the film")

## Into each city from the garage.
func flyover() -> void:
	for i in CityMap.LEVELS.size():
		Game.level = i
		r = Race.new(false, true)
		add_child(r)
		var city: String = CityMap.LEVELS[i]
		var bad := {}
		var seen := [0, 0, 0]
		var was := r.cam.global_transform
		var jolt := 0.0
		var said: String = r.voices._out.ann.stream.resource_path if r.voices._out.ann.stream else ""
		while r.fly and seen[2] < 300:
			await get_tree().process_frame
			if not r.fly: break
			if r.fly.shot < 0: continue
			var shot: int = r.fly.shot
			var c := r.cam.global_position
			var at := Vector2(c.x, c.z)
			seen[shot] += 1
			if said == "" and r.voices._out.ann.stream: said = r.voices._out.ann.stream.resource_path
			if c.y < CityMap.height(at) + 1.5: bad.underground = c
			if shot == 2:
				if c.y - CityMap.height(at) < 12.0 and r.city.map.blocked(at): bad["in a wall"] = c
				if seen[2] > 1: jolt = maxf(jolt, c.distance_to(was.origin))
				for k in r.traffic.near(at, 0.0):
					var roof: float = (k.get_child(0) as MeshInstance3D).get_aabb().end.y
					if absf((at - k.pos).dot(k.facing)) < k.hl and absf((at - k.pos).cross(k.facing)) < k.hw and c.y - CityMap.height(at) < roof + 0.1: bad["in a car"] = [k.kind, c]
			was = r.cam.global_transform
		check(said.get_file() == "ann_%s_0.wav" % city and seen.min() > 50 and bad.is_empty(), "%s: two sights and the way down (%s frames) %s" % [city, seen, bad])
		check(r.countdown > 3.9 and r.time == 0.0 and r.bikes.all(func(b: Bike) -> bool: return b.state == Bike.S.GRID), "  nobody has started")
		check(was.origin.distance_to(r.cam.global_position) < 0.6 and jolt < 3.0, "  no jump into the race (%.2f m, fastest %.1f m a frame)" % [was.origin.distance_to(r.cam.global_position), jolt])
		await ticks(30)
		check(r.countdown < 3.6, "  and the count begins")
		r.free()

func flow() -> void:
	var picked := Game.level
	for i in CityMap.LEVELS.size():                             # the workshop, opened with each city picked
		Game.level = i
		var m := Menu.new()
		add_child(m)
		var floor_ := []
		for n in m.find_children("*", "MeshInstance3D", true, false):
			if not n.get_parent() is City: continue
			var pack: Pack = n.get_parent().pack
			for s in n.mesh.get_surface_count():
				if n.get_active_material(s) != pack.mat: continue
				var arr: Array = n.mesh.surface_get_arrays(s)
				for v in arr[Mesh.ARRAY_VERTEX].size():
					if int(arr[Mesh.ARRAY_CUSTOM0][v]) == pack.slot(Psx.mat("sidewalk")): floor_.append((n.global_transform * arr[Mesh.ARRAY_VERTEX][v]).y)
		check(not floor_.is_empty() and absf(floor_.min()) < 0.01 and absf(floor_.max()) < 0.01, "%s: the workshop floor is level, under your feet (%s to %s m)" % [CityMap.LEVELS[i], floor_.min(), floor_.max()])
		m.free()
	Game.level = picked
	var main := _switch_on()
	await ticks(20)
	check(main.screen is Film, "boots to the film")
	await press(KEY_F11)
	check(main.screen is Film and Game.fullscreen != -1, "F11 is fullscreen, and does not skip it")
	await key("accept")
	check(main.screen is Menu and main.screen.page == "title", "a button skips it to the title screen, and no further")
	await ticks(40)
	await key("accept")
	check(main.screen.page == "slots" and Game.tune == "slots", "Enter on CAREER asks who is riding")
	await key("accept")
	check(main.screen.page == "slots" and main.screen.hard == 1, "one more asks somebody new how hard, with NORMAL picked")
	await ticks(20)
	await key("accept")
	check(main.screen.page == "garage" and Game.tune == "menu", "and the next opens the garage")
	check(main.screen.section == Menu.WHO, "somebody new starts by picking a rider")
	await key("menu_left")
	await key("menu_left")
	check(main.screen.section == Menu.RACES, "two over are the races")
	var rows := Menu.courses()
	check(main.screen.row == 0 and main.screen.cup() == "flat" and Game.level == 0, "the first cup is picked")
	await key("menu_down")
	check(main.screen.row == 1 and main.screen.cup() == "" and Game.level == 0, "down picks its first city on its own")
	await key("opt_next")
	check(main.screen.row == 1 + rows.size() / 2, "A / D cross to the other column")
	await key("opt_prev")
	await key("menu_up")
	check(main.screen.row == 0, "and back")
	await key("menu_right")
	check(main.screen.section == Menu.BIKE, "right pans to the bike")
	_rich()
	var before: int = Game.loadout.FRAME
	await key("opt_next")
	check(Game.loadout.FRAME != before, "opt_next swaps the part")
	await key("menu_left")
	check(main.screen.section == Menu.RACES and main.screen.row == 0, "left pans back to the same row")
	for i in rows.size():
		var to: String = rows[i] if rows[i] is String else CityMap.LEVELS[rows[i]]
		check(main.screen.row == i and CityMap.LEVELS[Game.level] == (Cup.city(to) if rows[i] is String else to), "row %d is %s" % [i, to])
		await key("menu_down")
	check(main.screen.row == 0, "the list goes round")
	await key("menu_down")                                    # one race in Austin, with nothing at stake
	await key("menu_left")
	check(main.screen.section == Menu.OPTIONS and main.screen.settings()[main.screen.row] == "SOUND", "left goes round to the options")
	await key("menu_down")
	await key("accept")
	var dif := Game.difficulty
	await key("opt_next")
	check(Game.difficulty == (dif + 1) % 3, "difficulty row changes the difficulty")
	while Game.difficulty != 0: await key("opt_prev")
	await key("go")
	await until(func() -> bool: return main.screen is Race and not main._busy)
	check(main.screen is Race, "R / Start starts the race")
	r = main.screen
	check(r.fly != null and r.countdown > 3.9, "with a look at the city first")
	await key("pause")
	check(r.fly == null and not get_tree().paused and not r.hud.paused, "a button skips that, even the pause button, which does nothing else")
	check(r.rules == Game.DIFFICULTY[0][1] and r.traffic.target == Game.DIFFICULTY[0][1].traffic, "race uses the chosen difficulty")
	check(r.player.build.FRAME == Game.loadout.FRAME, "race uses the garage bike")
	await until(func() -> bool: return r.countdown == 0.0)
	check(r.player.state == Bike.S.RIDE, "countdown releases the riders")
	await key("pause")
	var at := r.time
	await ticks(20)
	check(get_tree().paused and r.time == at, "pause freezes the race")
	await key("pause")
	await ticks(20)
	check(not get_tree().paused and r.time > at, "pause again resumes")
	r.player.hp = 0.5
	r.player.crash("WALL", Vector2.LEFT, 9.0)
	await ticks(150)
	check(r.over, "totaled bike shows results")
	await key("accept")
	await ticks(20)
	check(main.screen is Race and main.screen != r and main.screen.fly == null, "race again reloads a fresh race, straight to the start")
	await until(func() -> bool: return main.screen.countdown == 0.0)
	await ticks(60)
	r = main.screen
	var there := [Game.level, Game.difficulty]
	await key("pause")
	await key("menu_down")
	check(Hud.PAUSE[r.hud.row] == "SKIP SONG", "down picks SKIP SONG")
	var on := {Game.tune: true}
	var where := r.time
	for i in 3:
		await key("accept")
		on[Game.tune] = true
		check(r.hud.now_playing == "%s - %s" % [Game.SONGS[Game.song][2], Game.SONGS[Game.song][1]] and Game.SONGS[Game.song][0] == Game.tune and Game._music.playing, "  on comes %s" % r.hud.now_playing)
	check(on.size() == 4 and get_tree().paused and r.time == where and Hud.PAUSE[r.hud.row] == "SKIP SONG", "  a new one each time, and still paused")
	await key("menu_down")
	check(Hud.PAUSE[r.hud.row] == "GARAGE", "down again picks GARAGE")
	await key("pause")
	check(not get_tree().paused and main.screen == r, "pause again resumes, whatever is picked")
	await button(JOY_BUTTON_START)
	check(get_tree().paused, "Start pauses")
	await button(JOY_BUTTON_B)
	check(not get_tree().paused and main.screen == r, "B resumes")
	await button(JOY_BUTTON_START)
	await button(JOY_BUTTON_START)
	check(not get_tree().paused and main.screen == r, "and so does Start")
	await key("pause")
	check(Hud.PAUSE[r.hud.row] == "RESTART" and get_tree().paused, "RESTART is already picked")
	await key("accept")
	await ticks(20)
	check(main.screen is Race and main.screen != r and main.screen.time == 0.0 and main.screen.countdown > 0.0 and not get_tree().paused, "which puts you back on the grid")
	check([Game.level, Game.difficulty] == there and main.screen.rules == Game.DIFFICULTY[there[1]][1], "  in the same city at the same difficulty")
	await key("pause")
	await key("menu_up")
	await key("accept")
	await ticks(5)
	check(main.screen is Menu and main.screen.page == "garage" and not get_tree().paused, "GARAGE goes to the garage")
	await key("go")
	await ticks(20)
	await key("pause")
	await key("quit_race")
	await ticks(5)
	check(main.screen is Menu and main.screen.page == "garage" and not get_tree().paused, "and so does the quit key")
	var m: Menu = main.screen
	var gone := [0]
	check(m.exit.is_connected(Game.leave), "EXIT GAME quits")
	m.exit.disconnect(Game.leave)                         # but not today
	m.exit.connect(func() -> void: gone[0] += 1)
	await ticks(20)
	for section in Menu.TABS.size():
		await key("back")
		check(m.leave == 0 and m.page == "garage", "Esc in %s asks first" % Menu.TABS[m.section])
		var was := [m.section, m.row]
		await key("menu_down")
		await key("back")
		check(m.leave == -1 and m.page == "garage" and [m.section, m.row] == was, "  Esc again: never mind")
		await key("menu_right")
	await key("back")
	await key("accept")
	check(m.leave == -1 and m.page == "garage" and main.screen == m and gone[0] == 0, "STAY stays")
	await key("back")
	await key("menu_up")
	await key("accept")
	check(gone[0] == 1, "EXIT GAME is one up, and asks once")

## Text over a chunky world: the world at a quarter of the size of the canvas, blown up in hard pixels, and a window that shows the canvas in whole pixels.
func crisp() -> void:
	var v := get_viewport()
	var g := func(k: String) -> Variant: return ProjectSettings.get_setting(k)
	var canvas := Vector2(g.call("display/window/size/viewport_width"), g.call("display/window/size/viewport_height"))
	var shown := Vector2(g.call("display/window/size/window_width_override"), g.call("display/window/size/window_height_override")) / canvas
	check(shown == shown.round() and shown.x == shown.y, "the window shows every pixel at %s" % shown)
	check(canvas * v.scaling_3d_scale == Vector2(480, 270), "the world is %s" % (canvas * v.scaling_3d_scale))
	check(v.scaling_3d_mode == Viewport.SCALING_3D_MODE_NEAREST, "and its pixels are hard (mode %d)" % v.scaling_3d_mode)      # the Mac has its own setting for this
	for k in PixelUI.DETAIL: check(PixelUI.FINE % int(PixelUI.DETAIL[k]) == 0, "%s text: %d pixels to one of the world" % [k, PixelUI.DETAIL[k]])

## A click where it says so on the 480 x 270 grid, or the wheel.
func click(at: Vector2, button := MOUSE_BUTTON_LEFT, let_go := true) -> void:
	for step in [0, 1, 2] if let_go else [0, 1]:
		var e: InputEventMouse = InputEventMouseMotion.new() if step == 0 else InputEventMouseButton.new()
		e.position = get_viewport().get_final_transform() * (at * PixelUI.FINE)
		if step > 0:
			e.button_index = button
			e.pressed = step == 1
		Input.parse_input_event(e)
		await ticks(3)

## Where a tab of the menu is.
func tab(i: int) -> Vector2:
	var before := "".join(Menu.TABS.slice(0, i)).length() * 12.0 + i * 24
	return Vector2(240 - ("".join(Menu.TABS).length() * 12.0 + 24 * (Menu.TABS.size() - 1)) / 2 + before + 12, 10)

## Everything in the menu can be clicked, and nothing else happens when you do.
func mouse() -> void:
	var main := _switch_on()
	await ticks(20)
	await click(Vector2(240, 135))
	await ticks(40)
	check(main.screen is Menu and main.screen.page == "title", "a click ends the film")
	await click(Vector2(100, 194))
	check(main.screen.page == "title" and main.screen.leave == 0, "EXIT GAME on the title asks first")
	await click(Vector2(240, 132))
	check(main.screen.page == "title" and main.screen.leave < 0, "  STAY")
	await click(Vector2(400, 150))
	check(main.screen.page == "title" and main.screen.leave < 0, "beside the rows: nothing")
	await click(Vector2(100, 104))
	var m: Menu = main.screen
	check(m.page == "slots" and m.card == 0, "CAREER asks who is riding, and that is all it does")
	await click(Vector2(100, 137))
	check(m.page == "slots" and m.card == 1, "a card: only looking")
	await click(Vector2(100, 77))
	await click(Vector2(100, 77))
	check(m.page == "slots" and m.hard == 1, "the first, and again: how hard?")
	await ticks(20)
	await click(Vector2(240, 180))
	check(m.page == "garage" and Save.slot == 1 and Game.difficulty == 2, "  HARD, and ride")
	_rich()
	await click(tab(Menu.RACES))
	check(m.section == Menu.RACES and Game.level == 0, "on to the races")
	var tall := Menu.courses().size() / 2
	var step := 126.0 / tall
	await click(Vector2(40, 34 + step * 2 + 3))
	check(CityMap.LEVELS[Game.level] == "cdmx" and m.row == 2, "a city")
	await click(Vector2(40, 34 + step * 2 + 3))
	check(main.screen == m, "  the same one again: no race by accident")
	await click(Vector2(120, 34 + 3))
	check(m.row == tall and m.cup() == "hills", "  one in the other column")
	await click(Vector2(384, 216))
	check(main.screen == m, "  that is locked, so there is no big button")
	await click(Vector2(40, 34 + step + 3))
	for i in [Menu.WHO, Menu.BIKE, Menu.OPTIONS, Menu.FITS]:
		await click(tab(i))
		check(m.section == i, "tab %s" % Menu.TABS[i])
	await click(Vector2(60, 37 + 14 * 5))
	check(m.row == 5 and Game.loadout.SHOES == 0 and m.pick < 0, "FITS: a click picks SHOES")
	await click(Vector2(60, 37 + 14 * 5))
	check(m.pick == 0, "  another opens the variants")
	for i in 40: await get_tree().process_frame
	await click(Vector2(60, 53 + 21 * 2 + 6))
	check(m.pick == 2 and Game.loadout.SHOES == 0, "  one of them: only looking")
	await click(Vector2(60, 53 + 21 * 4 + 6), MOUSE_BUTTON_WHEEL_DOWN)
	check(m.pick == 3, "  the wheel goes through them")
	var seen: int = m.rack[m.pick]
	await click(Vector2(380, 212))
	check(m.pick < 0 and Game.loadout.SHOES == seen, "  WEAR IT")
	await click(Vector2(60, 37 + 14 * 5))
	for i in 40: await get_tree().process_frame
	await click(Vector2(60, 53 + 6))
	await click(Vector2(60, 53 + 6))
	check(m.pick < 0 and Game.loadout.SHOES == m.rack[0], "  or click it twice")
	await click(Vector2(60, 37 + 14 * 5))
	for i in 40: await get_tree().process_frame
	await click(Vector2(475, 120))
	check(m.pick < 0 and m.section == Menu.FITS, "  beside it closes it")
	for i in 20: await get_tree().process_frame
	var type := Game.kind("SHOES", Game.loadout.SHOES)
	await click(Vector2(184, 37 + 14 * 5))
	check(Game.kind("SHOES", Game.loadout.SHOES) != type, "the arrow: the next type")
	await click(tab(Menu.BIKE))
	await click(Vector2(60, 37 + 14))
	await click(Vector2(60, 37 + 14))
	check(m.row == 1 and m.pick == 0 and m.rack.size() == 4 and Game.loadout.BARS == 0, "BIKE: a click picks BARS, another opens the rack of them")
	await key("back")
	await click(tab(Menu.WHO))
	await click(Vector2(60, 37 + 14 * 2))
	check(Game.rider == Riders.all[2].id, "RIDER: a click picks %s" % Riders.all[2].name)
	await click(tab(Menu.OPTIONS))
	for i in 260: await get_tree().process_frame
	var glass := func(p_: Vector2) -> Vector2:                 # a place on the laptop, on the way through the camera
		var px := Vector2(m._glass.size)
		return m.cam.unproject_position(m.screen() * Vector3((p_.x / px.x - 0.5) * Menu.SCREEN.x, (0.5 - p_.y / px.y) * Menu.SCREEN.y, 0)) / PixelUI.FINE
	var y := func(id: String) -> float:
		var i := m.settings().find(id)
		return 28.0 + i * 14 + 4 * maxi(i - 4, 0) if m.folder == "SOUND" else 28.0 + i * 18
	await click(glass.call(Vector2(100, 40)))
	check(m.folder == "SOUND" and m.page == "garage", "OPTIONS: a click opens SOUND, on the laptop")
	await click(glass.call(Vector2(142 + 8 * 3 + 3, y.call("MUSIC"))), MOUSE_BUTTON_LEFT, false)
	check(m.settings()[m.row] == "MUSIC" and Game.volumes.MUSIC == 4, "  a click on the slider (%d)" % Game.volumes.MUSIC)
	for to: Array in [[6, 7], [-4, 0], [9.5, 10]]:
		var e := InputEventMouseMotion.new()
		e.position = get_viewport().get_final_transform() * (glass.call(Vector2(142 + 8 * to[0] + 3, y.call("MUSIC") + 9)) * PixelUI.FINE)
		e.button_mask = MOUSE_BUTTON_MASK_LEFT
		Input.parse_input_event(e)
		await ticks(3)
		check(Game.volumes.MUSIC == to[1], "  dragged to %d (%d)" % [to[1], Game.volumes.MUSIC])
	await click(glass.call(Vector2(200, y.call("SOUND TEST"))))
	check(m.testing and Game.tune == "race_1", "  a click plays the first song")
	await click(glass.call(Vector2(233, y.call("SOUND TEST"))))
	check(m.testing and Game.tune == "race_2", "  the arrow, the next")
	await click(glass.call(Vector2(200, y.call("SOUND TEST"))))
	check(not m.testing and Game.tune == "menu", "  another click stops it")
	await click(glass.call(Vector2(60, y.call("BACK"))))
	check(m.folder == "" and m.row == 0, "  back to the desktop")
	await click(glass.call(Vector2(100, 30 + 34)))
	check(m.folder == "GAME", "  and GAME")
	await click(glass.call(Vector2(220, y.call("DIFFICULTY"))))
	var hard := Game.difficulty
	await click(glass.call(Vector2(170, y.call("DIFFICULTY"))))
	check(posmod(hard - Game.difficulty, Game.DIFFICULTY.size()) == 1, "  difficulty up and down")
	await click(glass.call(Vector2(200, y.call("BLOOD"))))
	check(not Game.blood, "  blood off")
	await click(glass.call(Vector2(Menu.DESKTOP.x - 9, 6)))
	check(m.folder == "", "  the X closes it")
	await click(glass.call(Vector2(100, 30 + 68)))
	check(m.page == "controls", "  the key list")
	for i in 200: await get_tree().process_frame
	await click(glass.call(Vector2(60, 34 + 14 * 4)))
	check(m.crow == 4 and m.waiting == 0.0, "  a click picks the U-lock")
	await click(glass.call(Vector2(60, 34 + 14 * 4)))
	check(m.waiting > 0.0, "  another waits for a key")
	await click(glass.call(Vector2(60, 34)))
	check(m.waiting == 0.0 and m.crow == 4 and Game.binds.attack.key == ["k:%d" % KEY_E], "  and a click is not one")
	await ticks(20)
	await click(glass.call(Vector2(60, 34 + 14 * (Game.ACTIONS.size() + 1))))
	check(m.page == "garage" and m.section == Menu.OPTIONS, "  back to the options")
	await click(tab(Menu.RACES))
	await click(Vector2(60, 102 + step * tall))
	check(m.section == Menu.OPTIONS and m.folder == "GAME" and m.settings()[m.row] == "DIFFICULTY", "the difficulty on RACES leads to its setting")
	await click(tab(Menu.RACES))
	check(PixelUI.mouse.x >= 0.0, "the pointer is out")
	await press(KEY_ESCAPE)
	check(m.leave == 0 and PixelUI.mouse.x < 0.0, "a key puts it away")
	await click(tab(Menu.BIKE))
	check(m.section == Menu.RACES and m.leave == 0, "behind the question nothing can be clicked")
	await click(Vector2(240, 133))
	check(m.leave < 0 and m.page == "garage", "STAY")
	await click(Vector2(384, 216))
	await until(func() -> bool: return main.screen is Race and not main._busy)
	check(main.screen is Race and main.screen.fly != null, "and the big button starts the race")
	await click(Vector2(240, 135))
	check(main.screen.fly == null, "a click skips the way in")
	await ticks(30)
	await press(KEY_ESCAPE)
	check(get_tree().paused and main.screen.hud.paused, "paused")
	var was := Game.tune
	await click(Vector2(240, 133 + 24))
	check(Game.tune != was and get_tree().paused, "  a click skips the song")
	await click(Vector2(240, 228))
	check(not get_tree().paused, "  another goes on")
	await press(KEY_ESCAPE)
	await click(Vector2(240, 133 + 48))
	check(main.screen is Menu and not get_tree().paused, "  another to the garage")
	for ends: Array in [[-50, "RACE AGAIN"], [55, "GARAGE"]]:
		main.race()
		await until(func() -> bool: return main.screen is Race and not main._busy, 120)
		var race: Race = main.screen
		await ticks(20)
		race.player.place = 1
		race.over = true
		race.over_time = race.prize_at()
		race.seen_it()
		race.over_time += 1.0
		await ticks(5)
		await click(Vector2((124.0 if race.player.stop_turn > 0.0 else 480.0 - 124.0) + ends[0], 208))
		await until(func() -> bool: return main.screen != race and not main._busy, 120)
		check(main.screen != race and (main.screen is Race) == (ends[1] == "RACE AGAIN"), "results: %s" % ends[1])

## RESET, under the parts of the bike and the clothes: asks once, and leaves the other section alone.
func reset() -> void:
	var m := Menu.new()
	add_child(m)
	m.page = "garage"
	m.hold = 0.0
	for c in Game.loadout: Game.loadout[c] = 1
	Game.rider = "vik"
	for section in [Menu.BIKE, Menu.FITS]:
		var other: int = Menu.FITS if section == Menu.BIKE else Menu.BIKE
		var rest := str(Menu.CATS[other].map(func(c: String) -> int: return Game.loadout[c]))
		var look := _look(m)
		m._pan(section - m.section)
		m.row = 0
		await press(KEY_UP)
		check(m.cat() == "RESET", "%s: one up from the first row is RESET" % Menu.TABS[section])
		await press(KEY_D)
		check(not m.stock() and not m.sure, "  sideways does nothing")
		await press(KEY_ENTER)
		check(not m.stock() and m.sure, "  Enter asks")
		await press(KEY_UP)
		await press(KEY_DOWN)
		check(m.cat() == "RESET" and not m.sure, "  moving away means no")
		await press(KEY_ENTER)
		await press(KEY_ENTER)
		check(Menu.CATS[section].all(func(c: String) -> bool: return Game.loadout[c] == Save.starters()[c]) and _look(m) != look, "  Enter twice: back to the defaults, and you see it")
		check(rest == str(Menu.CATS[other].map(func(c: String) -> int: return Game.loadout[c])) and Game.rider == "vik", "  and nothing else")
		await press(KEY_ENTER)
		check(m.stock() and not m.sure, "  nothing left to reset")
		for i in 60: await get_tree().process_frame

## Controller buttons are drawn, not spelled: every one the game can name has its picture, and takes the room it is given.
func glyphs() -> void:
	var wide := (load("res://assets/fonts/pads.png") as Texture2D).get_size()
	check(wide == Vector2(PixelUI.CELL.x * PixelUI.PADS.size(), PixelUI.CELL.y) and (load("res://assets/fonts/pads2.png") as Texture2D).get_size() == wide * 2.0, "%d pictures, in two sizes" % PixelUI.PADS.size())
	var ids := Game.PAD_NAMES.keys().map(func(b: int) -> String: return "b:%d" % b) + ["a:%d:1" % JOY_AXIS_TRIGGER_LEFT, "a:%d:1" % JOY_AXIS_TRIGGER_RIGHT]
	for a in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y]: ids += ["a:%d:1" % a, "a:%d:-1" % a]
	check(ids.all(func(id: String) -> bool: return Game.sign_of(id).length() == 1), "one for every button, trigger and stick")
	check(Game.sign_of("b:17") == "BUTTON 17" and Game.sign_of("k:%d" % KEY_X) == "X", "a paddle and a key are still words")
	var as_wide := true
	for role in ["small", "accent"]: as_wide = as_wide and PixelUI.width(PixelUI.buttons("{A}"), 1, role) == 12.0 and PixelUI.width(PixelUI.buttons("{LT}"), 1, role) == 18.0
	PixelUI.plain = true
	as_wide = as_wide and PixelUI.width(PixelUI.buttons("{A} RACE")) == PixelUI.width("AA RACE") and PixelUI.width(PixelUI.buttons("{LT}")) == PixelUI.width("LTT")
	PixelUI.plain = false
	check(as_wide, "they are two or three of our own letters wide, in every small font")
	as_wide = PixelUI.width(PixelUI.buttons("[ENTER]")) == PixelUI.width("ENTER") + 6.0 and PixelUI.buttons("[W] PEDAL").length() == 9
	check(as_wide and Game.label("hop") == PixelUI.buttons("{B}" if Game.has_pad() else "[SPACE]"), "a key is its name with a little around it")
	var bad := []
	for file in ["menu", "hud", "pixel_ui", "game"]:
		for m: RegExMatch in RegEx.create_from_string("\\{([A-Z][A-Z0-9 /-]*)\\}").search_all(FileAccess.get_file_as_string("res://scripts/%s.gd" % file)):
			if m.get_string(1) not in PixelUI.PADS + ["NAME"]: bad.append(m.get_string(1))
	check(bad.is_empty(), "no prompt asks for a picture there is not %s" % [bad])
	var m := Menu.new()
	add_child(m)
	m.page = "garage"
	for i in Menu.TABS.size():
		for row in 6:
			m.row = row
			for pad in [true, false]:
				var room := 0.0
				var all: Array = m.ui._hints(pad) if m.section != Menu.OPTIONS else []
				for it in all: room += PixelUI.width(PixelUI.buttons(it[0]))
				if room + 6 * all.size() > 470: check(false, "%s row %d: prompts are too wide (%d)" % [Menu.TABS[m.section], row, room])
		m.row = 0
		m._pan(1)
	check(true, "the prompts fit in every section")

## Every font is there, no text comes out wider than the room our own letters take or much smaller than the rest.
func fonts() -> void:
	var wide := []
	for f in PixelUI.FACES.values():
		if not ResourceLoader.exists("res://assets/fonts/%s.ttf" % f[0]): wide.append("no " + f[0])
	var words: Array = Rival.ROSTER.map(func(o: Array) -> String: return o[0]) + Film.CARDS.map(func(o: Array) -> String: return o[1]) + ["10", "88", "FINISH!", "BIKE TOTALED", "DEAD LAST", "3RD PLACE", "WRONG WAY", "SIDEWALKS ARE FOR WALKING!"]
	for w in words:
		for k in [3, 4, 7]:
			for role in ["", "card", "name"]:
				if PixelUI.width(w, k, role) > w.length() * 6 * k: wide.append("%s at %d %s" % [w, k, role])
				if PixelUI.width(w, k, role) < w.length() * 1.5 * k: wide.append("%s at %d %s is tiny" % [w, k, role])
	for k in [7, 9]: if PixelUI.width("ALLEYKAT", k, "logo") > 456: wide.append("logo at %d" % k)
	check(wide.is_empty(), "the big fonts fit everywhere %s" % [wide])
	words += Game.PARTS.values().reduce(func(all: Array, cat: Array) -> Array: return all + cat.map(func(o: Array) -> String: return o[0]) + cat.map(func(o: Array) -> String: return o[3]), [])
	for i in CityMap.LEVELS.size():
		var info: Variant = CityMap.info(i)
		words += [info.PLACE, info.FACTS] + Array(info.FLAVOR)
	for role in ["small", "accent"]:
		wide = []
		for w in words:
			for k in [1, 2]:
				if PixelUI.width(w, k, role) > w.length() * 6 * k: wide.append("%s at %d" % [w, k])
				if PixelUI._fit(w, k, role)[1] < PixelUI._fit("I", k, role)[1] * 0.8: wide.append("%s at %d is tiny" % [w, k])
		check(wide.is_empty() and PixelUI.width(PixelUI.buttons("{A} RACE"), 1, role) < 8 * 6, "%s fits everywhere %s" % [PixelUI.FACES[role][0], wide.slice(0, 5)])

func press(k: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.pressed = down
		Input.parse_input_event(e)
		await ticks(2)

func binds() -> void:
	check(Game.name_of(Game.binds.attack.key[0]) == "E" and Game.binds.attack.key.size() == 1, "U-lock defaults to E")
	check(Game.name_of(Game.binds.pause.key[0]) == "ESC" and Game.binds.pause.key.size() == 1, "pause defaults to ESC")
	var main := _switch_on()
	await ticks(20)
	await press(KEY_ENTER)
	await ticks(40)                                          # after a skip the title waits for the hammering to stop
	await press(KEY_ENTER)
	await press(KEY_ENTER)                                   # slot 1: somebody new. How hard?
	await ticks(20)
	await press(KEY_ENTER)                                   # NORMAL, and on to the height chart
	for i in 3: await press(KEY_Q)
	for i in 2: await press(KEY_UP)                          # STATS, CONTROLS
	await press(KEY_ENTER)
	var m: Menu = main.screen
	check(m.page == "controls" and m.section == Menu.OPTIONS, "the laptop opens the controls page")
	for i in 5: await press(KEY_DOWN)                        # to the U-lock row
	await press(KEY_ENTER)
	check(m.waiting > 0.0, "enter waits for a new input")
	await press(KEY_G)
	check(Game.binds.attack.key == ["k:%d" % KEY_G] and m.crow == 5, "keyboard: U-lock moved to G")
	await ticks(20)
	await press(KEY_ENTER)
	await press(KEY_DOWN)                                    # an arrow is also skid's spare key and a menu key
	check(Game.binds.attack.key[0] == "k:%d" % KEY_DOWN and "k:%d" % KEY_DOWN not in Game.binds.skid.key and m.crow == 5, "taking a spare key removes it from the other action")
	await ticks(20)
	await press(KEY_ENTER)
	await press(KEY_Q)
	check(Game.binds.attack.key[0] == "k:%d" % KEY_Q and Game.binds.look_back.key[0] == "k:%d" % KEY_DOWN, "taking a main key swaps the two")
	await ticks(20)
	await press(KEY_ENTER)
	await press(KEY_ESCAPE)
	check(Game.binds.attack.key[0] == "k:%d" % KEY_Q and m.page == "controls" and m.waiting == 0.0, "ESC cancels a change")
	await ticks(20)
	await press(KEY_ENTER)
	axis(JOY_AXIS_TRIGGER_LEFT, 0.9)
	await ticks(3)
	axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	check(Game.binds.attack.pad[0] == "a:%d:1" % JOY_AXIS_TRIGGER_LEFT and Game.binds.skid.pad[0] == "b:%d" % JOY_BUTTON_X, "controller: LT and X swap")
	await ticks(20)
	var c := m.crow
	for i in 8:                                              # a stick held down streams events
		axis(JOY_AXIS_LEFT_Y, 0.7 + i * 0.03)
		await ticks(1)
	axis(JOY_AXIS_LEFT_Y, 0.0)
	await ticks(3)
	check(m.crow == c + 1, "one stick push moves one row")
	check(Game.rebind("pause", "k:%d" % KEY_BACKSPACE).contains("QUITS") and Game.binds.pause.key[0] == "k:%d" % KEY_ESCAPE, "pause cannot take the quit key")
	var saved := str(Game.binds)
	Game.reset_binds()
	Game.load_settings()
	check(str(Game.binds) == saved, "bindings survive a restart")
	main.free()
	boot()                                                   # and they reach the race
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 10.0)
	await press(KEY_Q)
	check(p.swing > 0.0, "remapped key swings the lock in a race")
	await ticks(60)
	await press(KEY_E)
	check(p.swing == 0.0, "old key no longer does")
	var cfg := ConfigFile.new()                               # a save from before nutrition bars, with F already in use
	cfg.set_value("controls", "attack_key", ["k:%d" % KEY_F])
	cfg.save(Game.save_path)
	Game.reset_binds()
	Game.load_settings()
	check(Game.binds.eat.key == ["k:%d" % KEY_G] and Game.binds.attack.key == ["k:%d" % KEY_F] and Game.binds.eat.pad == ["b:%d" % JOY_BUTTON_DPAD_UP], "older saves: new action avoids a key you already use")
	var pad := func(a: String) -> Array: return Game.binds[a].pad.map(func(id: String) -> String: return Game.name_of(id))
	for c_ in [["old defaults move", {}, ["D-PAD UP"], ["A"], ["D-PAD DOWN"], ["X", "RB"]], ["what you chose stays", {"eat": [JOY_BUTTON_B], "aero": [JOY_BUTTON_Y]}, ["B"], ["Y"], ["D-PAD DOWN"], ["X", "RB"]],
			["a button you gave to something else is left alone", {"attack": [JOY_BUTTON_A]}, ["D-PAD UP"], ["Y"], ["D-PAD DOWN"], ["A"]]]:
		cfg = ConfigFile.new()
		for a in Game.ACTIONS:
			if a != "hop": cfg.set_value("controls", a + "_pad", Game.MOVED[a][2] if a in Game.MOVED and Game.MOVED[a][1] == "pad" else Game.ACTIONS[a][2])
		cfg.set_value("controls", "skid_key", Game.MOVED.skid[2])
		for a in c_[1]: cfg.set_value("controls", a + "_pad", c_[1][a].map(func(n: int) -> String: return "b:%d" % n))
		cfg.save(Game.save_path)
		Game.reset_binds()
		Game.load_settings()
		check([pad.call("eat"), pad.call("aero"), pad.call("look_back"), pad.call("attack")] == c_.slice(2), "older saves: %s" % c_[0])
		check(Game.binds.hop.key == ["k:%d" % KEY_SPACE] and Game.binds.skid.key == Game.ACTIONS.skid[1], "  and Space goes from the skid to the hop")
		check(pad.call("hop").size() == 1 and not pad.call("hop")[0] in pad.call("eat") + pad.call("aero") + pad.call("attack"), "  which gets a button of its own: %s" % pad.call("hop")[0])
	Game.reset_binds()
	Game.rebind("eat", "b:%d" % JOY_BUTTON_A)                 # an old default, but chosen today
	Game.reset_binds()
	Game.load_settings()
	check(pad.call("eat") == ["A"] and pad.call("aero") == ["D-PAD UP"], "and today's choices are not mistaken for old ones")
	Game.reset_binds()
	check(Game.name_of(Game.binds.attack.key[0]) == "E" and Game.binds.skid.key.size() == 2, "reset restores defaults")

## Tests outrun the sounds they start: room for the next one.
func _silence() -> void:
	for a in Game._pool: a.stop()

## Is this sound on right now?
func _playing(id: String) -> bool:
	return Game._pool.any(func(p: AudioStreamPlayer) -> bool: return p.playing and p.stream == Game.stream(id))

## Three slots that keep out of each other's way, survive anything short of ERASE, and never touch what 0.4 left in the settings.
## Whoever has the save open owns everything.
func _rich() -> void:
	for cat in Game.PARTS: Save.mine.owned[cat] = Game.PARTS[cat].map(func(o: Array) -> String: return o[1])


func shop() -> void:
	check([Shop.cash(5), Shop.cash(1240), Shop.cash(28445), Shop.cash(1000000)] == ["$5", "$1,240", "$28,445", "$1,000,000"], "money is written with commas")
	check(range(11).map(Shop.purse) == [0, 100, 50, 25, 0, 0, 0, 0, 0, 0, 0], "$100, $50, $25, and nothing for the rest or a totaled bike")
	Save.open(1)
	Save.mine.money = 33625
	var bought := 0
	for cat in Game.PARTS:
		for i in Game.PARTS[cat].size():
			if Save.owns(i, cat): continue
			var cost := Shop.price(cat, i)
			var money: int = Save.mine.money
			check(cost > 0 and Save.buy(cat, i) and Save.mine.money == money - cost and not Save.buy(cat, i), "%s %s: $%d, once" % [cat, Game.PARTS[cat][i][0], cost])
			bought += 1
	check(bought == 280 and Save.mine.money == 0 and Save.count(Save.read(1)) == Save.total(), "all %d of them come to $33,625 (%d left)" % [bought, Save.mine.money])
	Save.erase(1)
	Save.open(1)
	var cranks := Shop.price("CRANKS", Game.variants("CRANKS", "alloy")[0])
	check(Save.CASH + Shop.purse(1) + Shop.purse(3) >= cranks and Save.CASH + 2 * Shop.purse(2) < cranks, "a win and any other podium buy the first alloy cranks, two seconds do not")
	var m := Menu.new()
	m.page = "garage"
	m.section = Menu.BIKE
	add_child(m)
	await ticks(20)
	var look := func() -> String: return _look(m)
	var own := _look(m)
	await key("opt_next")
	check(Game.kind("FRAME", m.fit().FRAME) == "keirin" and Game.loadout.FRAME == 0 and look.call() != own, "right on FRAME: a keirin on the stand, the beater still yours")
	Game.save_settings()
	check(Save.read(1).loadout.FRAME == "beater", "  and that is what gets saved")
	await key("menu_down")
	check(m.trial.is_empty() and look.call() == own, "the next row: your own frame is back")
	await key("menu_up")
	await key("opt_next")
	await key("menu_right")
	await key("menu_left")
	check(m.trial.is_empty() and look.call() == own, "so it is when you leave for another section")
	await key("opt_prev")
	check(m.trial.size() == 1 and Game.kind("FRAME", m.fit().FRAME) == Game.kinds("FRAME")[-1], "left: the last type, not yours either")
	await key("opt_next")
	check(m.trial.is_empty() and Game.loadout.FRAME == 0, "round to the beater, which is")
	await key("opt_next")
	await key("accept")
	await ticks(30)
	check(m.pick == 0 and m.rack.size() == 7 and m.trial.size() == 1, "Enter opens the keirin rack on it")
	await key("accept")
	check(m.buying < 0 and m.short > 0.0 and Save.mine.money == Save.CASH and m.pick == 0, "$500 with $45 in your pocket: no")
	await key("spin")
	check(m.showing and m.pick == 0, "V: the whole bike")
	await key("back")
	check(not m.showing and m.pick == 0, "  Esc: back to the rack")
	Save.mine.money = 900
	await key("menu_down")
	await key("accept")
	check(m.buying == 0 and Save.mine.money == 900, "enough money: it asks")
	await ticks(20)
	await key("back")
	check(m.buying < 0 and m.pick == 1 and Save.mine.money == 900, "  Esc: not now")
	await key("accept")
	await ticks(20)
	await key("menu_down")
	await key("accept")
	check(m.buying < 0 and Save.mine.money == 900, "  nor with NOT NOW")
	await key("accept")
	await ticks(20)
	_silence()
	await key("accept")
	var frame: int = Game.loadout.FRAME
	check(Save.mine.money == 400 and Game.PARTS.FRAME[frame][0] == "SILENT TREATMENT" and m.pick < 0 and m.trial.is_empty() and Save.read(1).money == 400, "BUY IT: $500 gone, on the bike, on file")
	check(m.spent[0] == 500 and _playing("spend") and m.wallet > 400.0, "  you hear it, and the money box runs down to it")
	await ticks(120)
	check(m.wallet == 400.0, "  all the way")
	check(Shop.price("FRAME", frame + 1) == 375, "the next keirin is $375")
	await ticks(20)
	await key("opt_prev")
	await key("opt_next")
	check(Game.loadout.FRAME == frame, "off and on again: the one that is yours, not the first of its kind")
	for cat in ["BARS", "GRIPS", "CHAIN"]:
		m._move(Menu.CATS[Menu.BIKE].find(cat) - m.row)
		await key("accept")
		await ticks(10)
		check(m.rack == Game.rack(cat, Game.loadout[cat]) and m.rack.size() == {"BARS": 4, "GRIPS": 11, "CHAIN": 8}[cat], "%s have a rack of their own" % cat)
		await key("back")
	await key("opt_next")
	m._race()
	check(m.trial.is_empty() and Save.owns(Game.loadout.CHAIN, "CHAIN"), "you race on what you own")
	m.queue_free()
	Save.mine.owned.FRAME.erase(Game.PARTS.FRAME[frame][1])
	check(Save.outfit(Save.mine).FRAME == 0, "a file wearing what it does not own: back to the beater")
	Save.erase(1)
	Save.slot = 0


func saves() -> void:
	var old := ConfigFile.new()
	old.set_value("garage", "TOP", 4)
	old.save(Game.save_path)
	Game.load_settings()
	check(Game.PARTS.TOP[Game.loadout.TOP][0] == "JUST A SHIRT" and Save.starters().values().count(0) == 13, "everybody starts from nothing, in a white shirt")
	check(Save.total() == 294 and Save.count(Save.fresh()) == 14, "294 things to own, 14 of them free")
	for cat in Game.PARTS:
		var keys: Array = Game.PARTS[cat].map(func(o: Array) -> String: return o[1])
		check(keys.all(func(k: String) -> bool: return keys.count(k) == 1), "%s: every item is saved under a name of its own" % cat)
	var main := _switch_on()
	await ticks(20)
	await key("accept")
	await ticks(40)
	await key("accept")
	var m: Menu = main.screen
	check(m.page == "slots" and m.saves == [{}, {}, {}], "three empty slots")
	await key("erase")
	check(m.wipe < 0, "nothing to erase")
	await key("back")
	check(m.page == "title" and Game.tune == "menu", "Esc: back to the title")
	m.exit.disconnect(Game.leave)
	var gone := [0]
	m.exit.connect(func() -> void: gone[0] += 1)
	await key("back")
	check(m.page == "title" and m.leave == 0, "Esc again asks if you are leaving")
	await key("back")
	check(m.page == "title" and m.leave < 0, "  and again: never mind")
	await key("back")
	await key("accept")
	check(m.page == "title" and m.leave < 0 and gone[0] == 0, "  STAY stays")
	await key("back")
	await key("menu_down")
	await key("accept")
	check(m.page == "title" and gone[0] == 1, "  EXIT GAME exits, with no save opened")
	await key("accept")
	await key("menu_up")
	check(m.card == 2, "up from the first slot is the third")
	await key("accept")
	check(m.page == "slots" and m.hard == 1, "Enter on an empty one asks how hard, with NORMAL picked")
	await ticks(20)
	await key("menu_down")
	await key("back")
	check(m.page == "slots" and m.hard < 0 and m.card == 2 and Save.slot == 0 and Save.read(3).is_empty(), "  Esc: never mind, and nobody has been saved")
	await key("accept")
	await ticks(20)
	await key("menu_down")
	await key("menu_down")
	check(m.hard == 0, "  down goes round to EASY")
	await key("accept")
	check(Game.difficulty == 0 and Save.read(3).difficulty == "EASY", "  Enter: on EASY, and on file")
	Cup.pick("")                                               # one-off races, in a city they have been to
	Save.mine.career.kept = ["jakarta"]
	m._rows[Menu.RACES] = Menu.courses().find(11)
	check(m.page == "garage" and Save.slot == 3 and Save.read(3).money == 45, "somebody new in slot 3, with $45")
	Game.level = 11                                           # what they get up to
	Game.difficulty = 2
	Game.rider = "sol"
	_rich()
	for cat in Game.loadout: Game.loadout[cat] = Game.PARTS[cat].size() - 1
	var had := str([Game.loadout, Game.rider, Game.level, Game.difficulty])
	await key("go")
	await until(func() -> bool: return main.screen is Race and not main._busy)
	var q: Race = main.screen
	q.land()
	q.player.place = 1
	q._finish_race()
	q._finish_race()
	check(Save.read(3).wins == 1 and Save.read(3).money == 145 and q.purse == 100 and Save.read(3).races == 1 and Save.read(3).log[0].city == "jakarta", "a win is on file the moment you cross the line, once")
	await until(func() -> bool: return q.over_time > q.prize_at() + 0.5)
	q.seen_it()
	await until(func() -> bool: return q.over_time > q.results_at() + Race.PAID - 0.05)
	_silence()
	await ticks(6)
	check(_playing("paid") and not _playing("count") and q.paying(), "the purse lands first")
	await until(func() -> bool: return q.over_time > q.results_at() + Race.COUNTS - 0.05)
	_silence()
	await ticks(6)
	check(_playing("count"), "then your total counts up to it")
	main.race()
	await until(func() -> bool: return main.screen != q and main.screen is Race and not main._busy)
	main.screen.player.hp = 0.5
	main.screen.stats = {"hop": 2, "top": 9.0, "rivals": {"LADY BIRD": {"hit": 1}}}
	main.screen.player.crash("WALL", Vector2.LEFT, 9.0)
	await until(func() -> bool: return main.screen.over)
	check(Save.read(3).wins == 1 and Save.read(3).races == 2 and Save.read(3).money == 145 and Save.read(3).log[1].place == 0, "a totaled bike is a race, not a win, and pays nothing")
	main.race()
	await until(func() -> bool: return main.screen is Race and not main.screen.over and not main._busy)
	main.screen.stats = {"hop": 1, "top": 12.5, "rivals": {"LADY BIRD": {"hit": 2}}}
	main.menu("garage")
	await ticks(20)
	var st: Dictionary = Save.read(3).stats
	check(Save.read(3).races == 2 and st.hop == 3 and st.top == 12.5 and st.rivals["LADY BIRD"].hit == 3 and st.down.WALL == 1 and st.totaled == 1, "lifetime stats: the race you finish and the one you walk out on both count, once")
	m = main.screen
	check(m.page == "garage" and str([Game.loadout, Game.rider, Game.level, Game.difficulty]) == had, "back in the garage, nothing has changed")
	await key("back")
	await key("menu_down")
	await key("accept")
	await ticks(5)
	await key("accept")
	check(m.page == "slots" and m.saves[2].rider == "sol" and m.saves[0].is_empty(), "by way of the title: they are in slot 3")
	await _sign_up()
	check(Save.slot == 1 and Game.rider == "gus" and Game.level == 0 and Game.difficulty == 1 and Game.loadout == Save.starters(), "somebody new in slot 1 has none of that")
	check(m.bike.get_child_count() > 0 and m.rig.who == "gus" and m.row == 0, "  and it is them in the garage")
	Game.save_settings()
	check(Save.open(3) and str([Game.loadout, Game.rider, Game.level, Game.difficulty]) == had, "slot 3 is as it was: city, difficulty, rider and all %d pieces" % Game.PARTS.size())
	for id in Riders.ids():
		Game.rider = id
		Save.write()
		check(Save.read(3).rider == id, "%s is remembered" % id)
	old = ConfigFile.new()
	old.load(Game.save_path)
	check(old.get_value("garage", "TOP", 0) == 4 and old.has_section_key("sound", "MUSIC"), "the settings still have what 0.4 put there")
	# from before there were gloves, socks and grips, and in things that are no longer made
	var worn: Dictionary = Save.fresh()
	for cat in ["GLOVES", "SOCKS", "GRIPS"]:
		worn.owned.erase(cat)
		worn.loadout.erase(cat)
	worn.owned.TOP += ["league/shirt_lug", "wind/wind_zebra"]
	worn.loadout.TOP = "wind/wind_zebra"
	worn.owned.FRAME += ["keirin", "keirin_photo"]
	worn.owned.CRANKS.append("disc_vinyl")
	worn.loadout.merge({"FRAME": "keirin_photo", "CRANKS": "disc_vinyl"}, true)
	var attic := FileAccess.open(Save.path(2), FileAccess.WRITE)
	attic.store_string(JSON.stringify(worn))
	attic.close()
	var now := Save.read(2)
	check(now.owned.SOCKS == ["crew/sock_gym"] and now.owned.GLOVES == ["mitt_band/glove"] and now.owned.GRIPS == ["stock"] and Save.count(now) == 19, "an old save gets the first socks, gloves and grips, and keeps everything it paid for")
	check(Game.PARTS.TOP[Save.outfit(now).TOP][0] == "STATION FLOOR" and "league/shirt_bees" in now.owned.TOP, "  what is gone became what took its place, and is still on")
	check(Game.PARTS.FRAME[Save.outfit(now).FRAME][0] == "SILENT TREATMENT" and Game.PARTS.CRANKS[Save.outfit(now).CRANKS][0] == "CARBON DATING" and "keirin_dusk" in now.owned.FRAME, "  the bike too")
	DirAccess.remove_absolute(Save.path(2))
	# files that got hurt
	Save.mine.money = 777
	Save.write()
	Save.write()
	var spoil := func(end: String, what: String) -> void:
		var f := FileAccess.open(Save.path(3) + end, FileAccess.WRITE)
		f.store_string(what)
		f.close()
	for what in ["", "{\"money\": 5", "[1, 2]", "{\"money\": 5}"]:
		spoil.call("", what)
		check(Save.read(3).get("money") == 777, "a file with '%s' in it: the backup is there" % what)
	check(Save.open(3) and Save._parse(Save.path(3)).money == 777, "  and mends it")
	DirAccess.remove_absolute(Save.path(3))
	check(Save.read(3).get("money") == 777, "no file at all, as after a power cut between the two: the backup again")
	var d := Save.read(3)
	d.loadout.TOP = "gone/for_good"
	d.owned.TOP.append("gone/for_good")
	d.erase("wins")
	spoil.call("", JSON.stringify(d))
	check(Save.open(3) and Game.PARTS.TOP[Game.loadout.TOP][0] == "JUST A SHIRT" and Save.mine.wins == 0 and "gone/for_good" in Save.read(3).owned.TOP, "a shirt the game no longer has: back in the white one, and still theirs if it returns")
	spoil.call("", "?")
	spoil.call(".bak", "?")
	Save.slot = 0
	m.enter()
	m._deal(2)
	check(m.saves[2] == {"broken": true} and not Save.open(3) and FileAccess.get_file_as_string(Save.path(3)) == "?", "both files spoiled: it says so, and leaves them alone")
	await ticks(5)
	await key("accept")
	check(m.page == "slots" and m.wipe == 0, "Enter on it asks to erase, with NO picked")
	await key("accept")
	check(m.wipe < 0 and not Save.read(3).is_empty(), "NO keeps it")
	await key("erase")
	await key("menu_down")
	await key("back")
	check(m.wipe < 0 and not Save.read(3).is_empty(), "Esc keeps it, even with YES picked")
	await key("erase")
	await key("menu_down")
	await key("accept")
	check(m.saves[2].is_empty() and not FileAccess.file_exists(Save.path(3) + ".bak") and not Save.read(1).is_empty(), "YES erases it, backup and all, and nobody else")
	Save.slot = 0
	Game.save_settings()
	Save.raced(1, 60.0)
	check(Save.read(3).is_empty(), "with no slot open nothing is written")

## The laptop: every slider moves its own sounds and nothing else, subtitles go off and on, and it is all remembered.
## Left alone it goes round like an arcade cabinet, any button gets you out, and none of it touches your things.
func attract() -> void:
	Game.level = 3
	Game.difficulty = 2
	var mine := str([Game.level, Game.difficulty, Game.loadout, Game.binds, Game.volumes])
	var main := _switch_on()
	main.screen.sync = false                                  # faster than the music
	var rooms := []
	var built := func(n: Node) -> void: if n is Menu: rooms.append(get_tree().physics_interpolation)
	get_tree().node_added.connect(built)
	await until(func() -> bool: return not main.screen is Film, 4000)
	check(main.screen is Menu and main.screen.page == "title" and main.patience == 30.0, "the film ends on the title screen")
	check(main.screen._shout.playing and main.screen._shout.stream.resource_path.contains("ann_title") and main.screen._shout.bus == "ANNOUNCER", "ALLEYKAT! TWENTY! NINETY-NINE! as it comes up, nothing pressed")
	await ticks(2)
	check(not get_tree().physics_interpolation, "and leaves the races running as they always did")
	await ticks(60 * 28)
	check(main.screen is Menu, "which waits 30 seconds")
	await ticks(60 * 3)
	var seen := []
	for i in 2:
		await until(func() -> bool: return not main._busy)
		check(main.screen is Race and main.screen.mode == Race.DEMO, "then a demo race")
		if not main.screen is Race: return
		r = main.screen
		seen.append(CityMap.city)
		check(r.bikes.size() == Rival.FIELD and r.bikes.map(func(b: Bike) -> String: return b.racer).all(func(n: String) -> bool: return n != "YOU" and r.bikes.filter(func(b: Bike) -> bool: return b.racer == n).size() == 1), "  in %s, %s against nine others" % [CityMap.city, r.player.racer])
		await ticks(60)
		r.age = main.DEMO - 0.5
		await ticks(60)
		check(main.screen is Menu and main.screen.page == "title" and main.patience == 15.0, "  and back to the title, for a shorter wait")
		main.idle = main.patience - 0.5
		await ticks(60)
	check(seen[0] != seen[1], "a different city each time")
	check(main.screen is Film, "and round to the film")
	main.show = 0
	main.attract()                                            # from the top
	var film_: Film = main.screen
	await until(func() -> bool: return film_._building)
	await ticks(1)
	check(film_._building and film_.race == null and film_.card == "24 CITIES", "24 CITIES is up, and the first one is still being built")
	await press(KEY_SPACE)
	check(main.screen is Menu and main.screen.page == "title", "any key, even then: title")
	await ticks(10)
	await press(KEY_DOWN)
	check(main.screen.first == 1, "  where up and down work at once")
	for i in 8:                                              # one press every eighth of a second
		await press(KEY_SPACE if i % 2 else KEY_ESCAPE)
		await ticks(4)
	check(main.screen.page == "title" and main.screen.leave < 0 and main.screen.first == 1, "  still hammering the button: still the title")
	await ticks(24)
	await press(KEY_UP)
	await press(KEY_SPACE)
	check(main.screen.page == "slots", "  a rest, and then it counts")
	main.show = 0
	main.attract()
	await ticks(4)
	await press(KEY_SPACE)
	var hits := 0
	while main.screen.page == "title" and hits < 40:
		await press(KEY_SPACE)
		await ticks(4)
		hits += 1
	check(main.screen.page == "slots" and hits > 9 and hits < 18, "  and nobody hammers longer than a second and a half (%d presses)" % hits)
	main.show = 0
	var late := []
	var skip := func() -> void:                              # a real button comes before the film's next step, not after it like ours
		var up: Array = main.screen.find_children("*", "MeshInstance3D", true, false) if main.screen is Film and main.screen._building else []
		if up.is_empty(): return
		up[0].get_parent().child_entered_tree.connect(late.append)
		main._curtain(main.PATIENCE)
	get_tree().process_frame.connect(skip)
	main.attract()
	await until(func() -> bool: return main.screen is Menu)
	await ticks(5)
	get_tree().process_frame.disconnect(skip)
	check(main.screen is Menu and late.is_empty(), "  and not one piece more of a city that is off the map (%d)" % late.size())
	main.idle = main.patience
	await ticks(20)
	await until(func() -> bool: return not main._busy)
	check(main.screen is Race, "another demo")
	await press(KEY_K)
	check(main.screen is Menu and main.screen.page == "title" and not get_tree().paused, "any key: title")
	main.idle = main.patience
	await ticks(20)
	await until(func() -> bool: return not main._busy)
	for i in 6:                                              # a stick pushed over and let go streams events
		axis(JOY_AXIS_LEFT_X, 0.65 + i * 0.05)
		await ticks(1)
	axis(JOY_AXIS_LEFT_X, 0.0)
	await ticks(2)
	check(main.screen is Menu and main.screen.page == "title", "a shove of the stick: title, and no further")
	main.screen._shout.stop()
	check(str([Game.level, Game.difficulty, Game.loadout, Game.binds, Game.volumes]) == mine, "your city, difficulty, bike and settings are as you left them")
	await ticks(40)
	await press(KEY_ESCAPE)
	await ticks(60 * 35)
	check(main.screen is Menu and main.screen.page == "title" and main.screen.leave == 0, "Esc asks if you are leaving, and no demo starts while it does")
	await press(KEY_ESCAPE)
	await press(KEY_K)
	check(main.screen.page == "title" and main.screen.leave < 0 and main.idle < 0.5, "a key that does nothing here only starts the wait over")
	await key("accept")
	check(main.screen.page == "slots", "Enter: who is riding")
	check(not main.screen._shout.playing, "no announcer on the way in")
	check(range(1, Save.SLOTS + 1).all(func(n: int) -> bool: return Save.read(n).is_empty()), "no slot was touched")
	await ticks(60 * 35)
	check(main.screen is Menu and main.screen.page == "slots", "no demo starts while you make up your mind")
	await _sign_up()
	await ticks(60 * 35)
	check(main.screen is Menu and main.screen.page == "garage", "or while you are in the garage")
	get_tree().node_added.disconnect(built)
	check(rooms.size() > 3 and not true in rooms, "no room was built with the film's smoothing on (%d built): the rug would stand up" % rooms.size())
	check(not FileAccess.file_exists(Game.save_path), "no settings were saved")
	await key("back")
	await key("menu_down")
	await key("accept")
	check(main.screen.page == "title" and main.screen._shout.playing, "back out to the title and the announcer calls it again")

## Looks through the film's camera once everything has moved: how suddenly does it change speed?
class Steady extends Node:
	var f: Film
	var was := Vector3.ZERO
	var v := Vector3.INF
	var shot := ""
	var cuts := 0
	var t := 0.0
	var back := 0
	var worst := {}
	func _ready() -> void: process_priority = 100
	func _process(dt: float) -> void:
		back += int(f.t < t)
		t = f.t
		var now := "%s %s" % [f.shot, f._from] if f.card == "" and f.race and f.shot != "" else ""
		var p := f.race.cam.global_position - f.who.get_global_transform_interpolated().origin if now != "" else Vector3.ZERO
		if now != shot:
			cuts += int(now != "")
			v = Vector3.INF
		elif now != "":
			var w := (p - was) / dt
			if v != Vector3.INF: worst[f.shot] = maxf(worst.get(f.shot, 0.0), (w - v).length())
			v = w
		shot = now
		was = p

## film <n>: every place in the film gets a turn over films 0 to 7. The camera is never in a wall or the ground, and has somebody to look at.
func film() -> void:
	var n := int(Game.args[1])
	var f := Film.new()
	f.sync = false
	f.picks = [Film.RACES[n * 3 % 10], Film.RACES[(n * 3 + 1) % 10], Film.CRUISES[n % 8], Film.RACES[(n * 3 + 2) % 10], [Film.FINISHES[n % 7], 0, 0.0]]
	add_child(f)
	var eye := Steady.new()
	eye.f = f
	add_child(eye)
	var bad := {}
	var frames := {}
	var over := -1.0
	while f.is_processing():
		await get_tree().process_frame
		if f.card != "" or f.race == null: continue
		var c := f.race.cam
		var at := Vector2(c.global_position.x, c.global_position.z)
		var up := c.global_position.y - CityMap.height(at)
		frames[f.shot] = frames.get(f.shot, 0) + 1
		var where := "%s in %s" % [f.shot, CityMap.city]
		if up < 0.12: bad[where + " underground"] = bad.get(where + " underground", 0) + 1
		if up < 1.6 and not f.race.traffic.near(at, 0.0).is_empty() and f.race.traffic.near(at, 0.0).any(func(k_: Object) -> bool: return absf((at - k_.pos).dot(k_.facing)) < k_.hl and absf((at - k_.pos).cross(k_.facing)) < 1.0): bad[where + " in a car"] = bad.get(where + " in a car", 0) + 1
		if up < 12.0 and f.race.city.map.blocked(at): bad[where + " in a wall"] = bad.get(where + " in a wall", 0) + 1
		if not f.shot in ["bars", "drop", "tail", "curb"] and not c.is_position_in_frustum(f.who.get_global_transform_interpolated().origin + Vector3.UP * 0.9): bad[where + " looks at nobody"] = bad.get(where + " looks at nobody", 0) + 1
		if f.who == f.race.player and not f.who.state in [Bike.S.RIDE, Bike.S.DONE]: bad[where + " star is off the bike"] = 1
		if over < 0.0 and f.race.over: over = f.t
	print("  FILM %d %s, over the line at bar %.2f: %s" % [n, f.picks.map(func(p_: Array) -> String: return p_[0]), over, bad])
	check(frames.size() == 14 + 2, "%d kinds of shot" % frames.size())
	check(eye.cuts == 24 and eye.back == 0, "24 cuts, each made once (%d)" % eye.cuts)
	check(eye.worst.values().max() < 12.0, "the camera glides: no jolt over 12 m/s in a frame %s" % str(eye.worst.keys().filter(func(k: String) -> bool: return eye.worst[k] > 6.0).map(func(k: String) -> String: return "%s %.1f" % [k, eye.worst[k]])))
	check(absf(over - 27.9) < 0.35, "the finish lands on the beat")
	check(bad.values().all(func(k: int) -> bool: return k < 12) and not bad.keys().any(func(k: String) -> bool: return "off the bike" in k), "every shot is a clear one")

## demo <seed> <city>: something is going on for the whole 45 seconds.
func demo() -> void:
	r = Film.demo(CityMap.LEVELS[Game.level])
	add_child(r)
	p = r.player
	check(p.ai != null and p.state == Bike.S.RIDE and p.speed() > 8.0 and r.countdown == 0.0, "already rolling")
	var from := p.progress()
	var rode := 0
	while r.age < 45.0 and r.over_time < 8.0:
		await get_tree().physics_frame
		rode += int(p.state == Bike.S.RIDE and p.speed() > 5.0 or p.state == Bike.S.DONE)
	print("  DEMO %s: %s went %.0f m in %.0f s, rolling %.0f%% of it, %d crashes, place %d" % [CityMap.city, p.racer, p.progress() - from, r.age, rode / r.age / 0.6, p.crashes, r.standings().find(p) + 1])
	check(p.progress() - from > 200.0, "gets somewhere")
	check(rode / r.age / 60.0 > 0.55, "and is mostly on the bike")

func options() -> void:
	var main := _switch_on()
	await ticks(20)
	await press(KEY_ENTER)
	await ticks(40)                                          # after a skip the title waits for the hammering to stop
	await press(KEY_ENTER)
	await press(KEY_ENTER)                                   # slot 1: somebody new. How hard?
	await ticks(20)
	await press(KEY_ENTER)                                   # NORMAL, and on to the height chart
	for i in 3: await press(KEY_Q)
	var m: Menu = main.screen
	check(m.section == Menu.OPTIONS, "options are one step left of the races")
	var db := func(b: String) -> float: return AudioServer.get_bus_volume_db(AudioServer.get_bus_index(b))
	var mute := func(b: String) -> bool: return AudioServer.is_bus_mute(AudioServer.get_bus_index(b))
	for b in Game.BUSES: check(Game.volumes[b] == Game.LOUDEST and db.call(b) == 0.0 and not mute.call(b), "%s starts at full volume" % b)
	check(m.folder == "" and m.settings() == ["SOUND", "GAME", "CONTROLS", "STATS"], "the laptop opens on four things")
	await press(KEY_D)
	check(m.folder == "", "  sideways does nothing")
	await press(KEY_ENTER)
	check(m.folder == "SOUND" and m.page == "garage", "Enter opens SOUND")
	for i in m.settings().size():
		var id: String = m.settings()[i]
		check(m.row == i, "row %d is %s" % [i, id])
		if id in Game.BUSES:
			var before := Game.BUSES.map(db)
			await press(KEY_A)
			check(Game.volumes[id] == 9 and db.call(id) < 0.0, "A turns %s down (%.1f dB)" % [id, db.call(id)])
			check(Game.BUSES.all(func(b: String) -> bool: return b == id or db.call(b) == before[Game.BUSES.find(b)]), "  and nothing else")
			if id in ["ANNOUNCER", "OPPONENTS", "DRIVERS"]:
				await until(func() -> bool: return m._voice.playing, 60)
				check(m._voice.playing and m._voice.bus == id and m._heard != "", "  you hear one at the new volume: %s" % m._heard)
			hold(KEY_A, true)
			await ticks(120)
			hold(KEY_A, false)
			await ticks(2)
			check(Game.volumes[id] == 0 and mute.call(id), "  held down it goes to silent and stays there")
			for k in 3: await press(KEY_D)
			check(Game.volumes[id] == 3 and not mute.call(id), "  and back up")
		elif id == "SUBTITLES":
			check(Game.subtitles, "subtitles are on to begin with")
			await press(KEY_D)
			check(not Game.subtitles, "  and can be turned off")
		elif id == "SOUND TEST":
			var heard := {}
			for k in Game.SONGS.size():
				await press(KEY_D)
				if m.testing and Game._music.playing: heard[Game.tune] = true
			check(heard.size() == Game.SONGS.size() and Game.SONGS.all(func(s: Array) -> bool: return heard.has(s[0])) and m.track == 0, "D plays them all, %d songs, and goes round" % heard.size())
			await press(KEY_A)
			check(m.track == Game.SONGS.size() - 1 and Game.tune == Game.SONGS[-1][0], "A goes the other way")
			await press(KEY_ENTER)
			check(not m.testing and Game.tune == "menu", "Enter stops it, and the garage has its own music back")
			await press(KEY_ENTER)
			check(m.testing and Game.tune == Game.SONGS[-1][0], "  and plays it again")
		await press(KEY_DOWN)
	check(m.row == 0 and m.testing, "the rows go round, with the song still on")
	await press(KEY_ESCAPE)
	check(m.folder == "" and m.row == 0 and m.leave < 0 and not m.testing and Game.tune == "menu", "Esc closes the window, and only it, and stops the song")
	await press(KEY_ENTER)
	m.row = 6
	await press(KEY_ENTER)
	await press(KEY_E)
	check(m.section == Menu.RACES and not m.testing and Game.tune == "menu", "so does walking off")
	await press(KEY_Q)
	check(m.folder == "", "  and you come back to the desktop")
	await press(KEY_DOWN)
	await press(KEY_ENTER)
	check(m.folder == "GAME" and m.settings() == ["DIFFICULTY", "AERO", "BLOOD", "BACK"], "GAME has the difficulty, the tuck and the blood")
	var hard := Game.difficulty
	await press(KEY_D)
	check(Game.difficulty != hard, "  D changes the difficulty")
	await press(KEY_A)
	await press(KEY_DOWN)
	check(not Game.aero_toggle, "the tuck is for as long as you hold it to begin with")
	await press(KEY_D)
	check(Game.aero_toggle, "  and can be a toggle")
	await press(KEY_A)
	await press(KEY_DOWN)
	check(Game.blood, "blood is on to begin with")
	await press(KEY_D)
	check(not Game.blood, "  and can be turned off")
	await press(KEY_DOWN)
	await press(KEY_ENTER)
	check(m.folder == "" and m.row == 1, "BACK goes back")
	var at := m.screen()
	for i in 200: await get_tree().process_frame
	var wide := m.ui.size.y / (2.0 * tan(deg_to_rad(m.cam.fov) / 2.0)) / (m.cam.global_position - at.origin).dot(at.basis.z) * Menu.SCREEN.x
	check(absf(wide - Menu.DESKTOP.x) < 0.5 and m.cam.global_basis.z.dot(at.basis.z) > 0.99999, "the camera sits square to the laptop, pixel for pixel (%.2f of %d wide)" % [wide, Menu.DESKTOP.x])
	Game.fullscreen = 1
	Game.save_settings()
	for b in Game.BUSES: Game.volumes[b] = 10
	Game.subtitles = true
	Game.blood = true
	Game.fullscreen = -1
	Game.load_settings()
	check(Game.BUSES.all(func(b: String) -> bool: return Game.volumes[b] == 3) and not Game.subtitles and db.call("MUSIC") < -15.0, "volumes and subtitles survive a restart")
	check(Game.fullscreen == 1, "so does fullscreen")
	check(not Game.blood, "and blood, or the lack of it")
	Game.blood = true
	main.free()
	boot()
	check(r._loops.values().all(func(a: AudioStreamPlayer) -> bool: return a.bus == "AMBIENT") and Game._pool.all(func(a: AudioStreamPlayer) -> bool: return a.bus == "AMBIENT") and Game._music.bus == "MUSIC", "every sound in a race goes through a slider")
	for k in [["ann", "ann_go", "ANNOUNCER"], ["street", "r3_taunt", "OPPONENTS"], ["street", "driver_a", "DRIVERS"], ["street", "ped_a", "DRIVERS"]]:
		r.voices._say(k[0], k[1], "", PixelUI.INK)
		check(r.voices._out[k[0]].bus == k[2], "%s lines follow %s" % [k[1], k[2]])
	for b in Game.BUSES: check(AudioServer.get_bus_index(b) > 0, "%s exists" % b) if AudioServer.get_bus_index(b) <= 0 else null
	Game.volumes.ANNOUNCER = 0
	Game.apply_volumes()
	r.voices.captions.clear()
	r.voices.announce("ann_go", 9)
	for i in 40: await ticks(1)
	check(absf(Game._music.volume_db - Game.MUSIC_DB) < 0.05, "the music does not dip for a voice that is off")

func dummy(at: Vector2, speed: float) -> Bike:
	var o := r._add_bike("DUMMY", Rival.ROSTER[0][1])
	o.state = Bike.S.RIDE
	o.place_at(at, PI)
	o.gate = 3
	o.vel = Vector2.DOWN * speed
	return o

func draft() -> void:
	boot()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	var got := {}
	for gap in [INF, 1.5, 3.5, 3.9, -99.0]:                   # alone, tucked in, just near enough, just too far, riding alongside
		put(Vector2(-134, -1100), Vector2.DOWN, 3, 11.0)
		p.draft = 0.0
		var o: Bike = null
		if gap != INF: o = dummy(p.pos + (Vector2(0, Bike.LENGTH + gap) if gap > 0.0 else Vector2(1.4, 0)), 11.0)
		for i in 240:
			if o:                                                # hold the leader at exactly this gap
				o.pos = p.pos + (Vector2(0, Bike.LENGTH + gap) if gap > 0.0 else Vector2(1.4, 0))
				o.vel = p.vel
				o.hp = 100.0
			await get_tree().physics_frame
		got[gap] = p.speed()
		if gap == 1.5:
			check(p.drafting == o and r.rush > 0.9, "1.5 m off the wheel ahead: drafting, speed effect on")
			o.pos = Vector2(-134, -400)
			await ticks(50)
			check(p.drafting == null and p.draft == 0.0, "pulling out ends it")
		if o:
			r.bikes.erase(o)
			o.queue_free()
	check(got[3.5] > got[INF] * 1.08, "  and at 3.5 m on NORMAL")
	check(got[1.5] > got[INF] * 1.08, "draft is faster: %.1f vs %.1f m/s alone" % [got[1.5], got[INF]])
	check(absf(got[3.9] - got[INF]) < 0.2 and absf(got[-99.0] - got[INF]) < 0.4, "no draft at 3.9 m (%.1f) or side by side (%.1f)" % [got[3.9], got[-99.0]])
	put(Vector2(-134, -1100), Vector2.DOWN, 3, 11.0)             # and for real: ride up behind someone slower and sit there
	var o := dummy(Vector2(-134, -1094), 9.0)
	var n := 0
	for i in 300:
		o.throttle = 1.0
		o.vel = o.vel.normalized() * 10.0
		await get_tree().physics_frame
		n += int(p.drafting != null)
	check(n > 150 and p.state == Bike.S.RIDE and p.crashes == 0, "catching a wheel holds the draft (%.1f s) without a crash" % (n / 60.0))
	check((o.pos - p.pos).length() > Bike.LENGTH * 0.8, "wheels do not overlap (%.2f m apart)" % (o.pos - p.pos).length())
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func bar() -> void:
	boot()
	check(Bike.FUEL_LEAD < Bike.FUEL_TOP * 0.6, "a bar does less for a leader")
	check([0, 1, 2].map(func(i: int) -> int: return Game.DIFFICULTY[i][1].bars) == [3, 1, 0] and p.bars == r.rules.bars, "start with 3 bars on Easy, 1 on Normal, 0 on Hard")
	p.bars = 3
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
	await ticks(240)
	var plain := p.speed()
	put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
	await press(KEY_F)
	check(p.fuel > 3.5 and p.fuel < 4.2 and p.bars == 2, "F eats one: %.1f s when you are leading" % p.fuel_max)
	await ticks(20)
	check(p.rig.bar.visible, "bar is in the rider's hand")
	await press(KEY_F)
	check(p.bars == 2, "cannot eat two at once")
	await ticks(150)
	check(p.speed() > plain * 1.12 and p.speed() < plain * 1.25, "leading, boosted to %.1f from %.1f m/s" % [p.speed(), plain])
	await ticks(400)
	check(p.speed() < plain * 1.03 and not p.rig.bar.visible, "wears off")
	var o := dummy(p.pos + Vector2(0, 200), 0.0)
	await button(JOY_BUTTON_DPAD_UP)
	check(p.fuel_max > 8.5, "D-pad up works, and it lasts %.1f s from 200 m back" % p.fuel_max)
	check(is_equal_approx(p.fuel_top, Bike.FUEL_TOP), "and hits full strength from back there")
	o.queue_free()
	r.bikes.erase(o)
	while p.bars > 0:
		p.fuel = 0.0
		p.eat()
	p.fuel = 0.0
	await press(KEY_F)
	check(p.fuel == 0.0, "none left, no boost")
	p.bars = 1
	p.crash("WALL", Vector2.LEFT, 6.0)
	while p.state != Bike.S.RIDE: await button(JOY_BUTTON_A)
	await button(JOY_BUTTON_A)
	check(p.bars == 1, "mashing A to get up does not eat a bar")
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func voices() -> void:
	boot()
	var files := 0
	var missing := []
	for g in Voices.lines:
		if g.begins_with("_"): continue
		for i in Voices.lines[g].lines.size():
			files += 1
			if not ResourceLoader.exists(Voices.path(g, i)): missing.append("%s_%d" % [g, i])
	check(missing.is_empty(), "all %d lines are recorded %s" % [files, missing])
	var v := r.voices
	var start := p.bars
	check(start == (3 if "easy" in Game.args else 0), "start with %d bars" % start)
	p.bars = mini(p.bars, 2)
	start = p.bars
	var o := dummy(Vector2(-135.6, -1000), 10.0)
	o.voice = "r0"
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 10.0)
	o.struck(p, Vector2.LEFT)
	check(p.bars == start and v.captions.street[0].begins_with("DUMMY: "), "one hit: no bar yet, but they yell: %s" % v.captions.street[0])
	o.struck(p, Vector2.LEFT)
	check(o.state == Bike.S.DOWN and p.bars == start + 1, "knocking a rider down earns a bar (%d -> %d)" % [start, p.bars])
	check(v.captions.ann[0] in v.lines.ann_takedown.lines.map(func(s: String) -> String: return s.get_slice("|", 0)), "announcer calls it: %s" % v.captions.ann[0])
	o.state = Bike.S.RIDE
	o.balance = 100.0
	p.bars = 3
	o.struck(p, Vector2.LEFT)
	o.crash("CAR", Vector2.LEFT, 6.0)
	check(o.taken_by == p and p.bars == 3, "knocking them into a car counts too, and 3 is the limit")
	p.bars = 1
	o.state = Bike.S.RIDE
	await ticks(180)
	o.state = Bike.S.RIDE
	o.crash("WALL", Vector2.LEFT, 6.0)
	check(p.bars == 1, "no bar when they crash on their own")
	await ticks(200)
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 15.0)
	p.state = Bike.S.RIDE
	p.invuln = 0.0
	car_at(Vector2(-134, -985), Vector2.DOWN)
	await until(func() -> bool: return p.state == Bike.S.DOWN, 200)
	check(v.captions.has("ann"), "announcer on your crash: %s" % v.captions.get("ann", ["-"])[0])
	await until(func() -> bool: return v.captions.get("street", ["-"])[0].begins_with("DRIVER"), 150)
	check(v.captions.get("street", ["-"])[0].begins_with("DRIVER: "), "driver after you hit them: %s" % v.captions.get("street", ["-"])[0])
	var at_wheel := car_at(Vector2(-134, -700), Vector2.DOWN)
	for steel in [true, false]: for mood in ["", "hit_"]:
		at_wheel.steel = steel
		var theirs: Array = v.lines["driver_%ssteel" % mood].lines.map(func(s: String) -> String: return "DRIVER: " + s.get_slice("|", 0))
		var own := 0
		for k in 20:
			v.captions.erase("street")
			v.driver(at_wheel, mood, 3)
			own += int(v.captions.street[0] in theirs)
		check(own == (20 if steel else 0), "%s: %d of 20 lines are the steel truck's%s" % ["in the steel truck" if steel else "in any other car", own, ", after a crash" if mood else ""])
	await until(func() -> bool: return v.captions.is_empty(), 400)
	var back := await until(func() -> bool: return v.captions.is_empty() and absf(Game._music.volume_db - Game.MUSIC_DB) < 0.05, 300)      # it fades up over a few frames
	check(back >= 0, "music comes back to full volume afterwards (%d frames)" % back)
	r.time = 10.0                                             # places: 2nd, then 1st
	v._place = 6
	v._place_cd = 0.0
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 0.0)
	o.state = Bike.S.RIDE
	o.place_at(Vector2(-131, -900), PI)
	o.vel = Vector2.ZERO
	await ticks(60)
	check(v.captions.has("ann") and v._place == 2, "moving into 2nd: %s" % v.captions.get("ann", ["-"])[0])
	await until(func() -> bool: return v._place_cd <= 0.0, 500)
	put(Vector2(-134, -880), Vector2.DOWN, 3, 0.0)
	await ticks(60)
	check(v.captions.has("ann") and v._place == 1, "moving into 1st: %s" % v.captions.get("ann", ["-"])[0])
	v.captions.clear()
	v._quiet = 0.0
	v._leech = 0.0
	v._taunt = 99.0
	v._side[o] = true
	put(Vector2(-134, -1000), Vector2.DOWN, 3, 11.0)
	p.state = Bike.S.RIDE
	o.state = Bike.S.RIDE
	o.place_at(Vector2(-134, -996.6), PI)
	o.vel = p.vel
	await until(func() -> bool: return v.captions.has("street"), 60)
	check(v.captions.get("street", ["-"])[0].trim_prefix("DUMMY: ") in v.lines.r0_draft.lines, "drafting someone annoys them: %s" % v.captions.get("street", ["-"])[0])
	r._on_event("finish", {}, p)
	check(p.place == 1 and v.captions.ann[0] in v.lines.ann_win.lines, "announcer on a win: %s" % v.captions.ann[0])

func nudge() -> void:
	boot()
	put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
	var c := car_at(Vector2(0, 0), Vector2.DOWN)
	r.traffic.set_physics_process(false)
	var bill := [0.0]
	p.event.connect(func(kind: String, d: Dictionary) -> void:
		if kind == "hurt": bill[0] += d.amount)
	var lean := func(ticks: int, off: float) -> float:       # beside it at the same speed, pushing 2 m/s sideways into it
		var was: float = bill[0]
		for i in ticks:
			c.velocity = Vector2(0, 11.0)
			p.invuln = 0.0
			c.pos = p.pos + Vector2(c.hw + Bike.RADIUS * 0.75 - 0.02 + off, 0.0)
			r.traffic._rebucket()
			p.vel = Vector2(2.0, 11.0)
			await get_tree().physics_frame
		return bill[0] - was
	await lean.call(30, 3.0)
	var bump: float = await lean.call(5, 0.0)
	check(bump > 2.0 and bump < 6.0, "touching a car is one bump (%.1f)" % bump)
	var rub: float = await lean.call(180, 0.0)
	check(p.state == Bike.S.RIDE and absf(rub - 3.0 * Bike.RUB) < 2.0, "leaning on it for three seconds more is wear, not a hundred bumps (%.1f)" % rub)
	await lean.call(60, 3.0)
	var again: float = await lean.call(5, 0.0)
	check(again > 2.0 and again < 6.0, "coming back a second later is a new bump (%.1f)" % again)
	c.queue_free()
	r.traffic.cars.clear()


func drivers() -> void:
	boot()
	var quick := Bike.new()
	quick.setup({"FRAME": 2, "BARS": 2, "RIMS": 2, "CRANKS": 2, "TIRES": 0})
	var slowest := INF
	for k in Traffic.KINDS: slowest = minf(slowest, Traffic.KINDS[k][2] * 0.93)
	check(slowest > quick.top, "slowest driver cruises at %d mph, fastest bike tops out at %d" % [int(slowest * 2.237), int(quick.top * 2.237)])
	quick.free()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	for rude in [false, true]:
		put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
		p.invuln = 0.0
		p.state = Bike.S.RIDE
		var road: Array = CityMap.NS[1]
		for k in CityMap.NS.size():
			if absf(CityMap.NS[k][1] + 134.0) < CityMap.NS[k][4]: road = CityMap.NS[k]
		var c := car_at(Vector2(0, -1240), Vector2.DOWN)
		c.stunned = 0.0
		c.cruise = 19.0
		c.spd = 19.0
		c.rude = rude
		c.street = CityMap.NS.find(road)
		c.lane = 1
		c.lane_f = 1
		c.pos.x = Traffic._lane_x(road, 1.0, 1, true)
		p.pos.x = c.pos.x
		r.traffic._plan(c)
		c.next.turn = 0.0
		r.traffic._phase_ns = true
		r.traffic._phase_left = 99.0
		var was := r.overtaken
		var end := await until(func() -> bool: return p.state != Bike.S.RIDE or r.overtaken > was, 1200)
		if rude: check(p.state == Bike.S.DOWN, "a rude driver runs you down if you hold the lane (%.1f s)" % (end / 60.0))
		else: check(r.overtaken == was + 1 and p.state == Bike.S.RIDE and c.lane == 0, "a normal driver changes lanes and overtakes (%.1f s)" % (end / 60.0))
		c.queue_free()
		r.traffic.cars.clear()
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

## The first seven seconds of a race, up to the first corner, eight times over: nobody should meet a car before they have got going.
## A start on a car-free street is full of people, and about 3% of riders run into one. That takes more starts to measure, and has a limit of its own. Austin is meant to be chaos.
func grid() -> void:
	var hits := []
	var folk := []
	var wrong := 0
	var solid := 0
	var riders := 0
	var busy := false
	var first := []                                                               # riders, and who ran into a person, before any extra starts
	var k := -1
	while true:
		if k + 1 == (24 if busy else 8):
			first = [riders, folk.duplicate()]
			if hits.size() <= riders * 0.02: break
			print("  MORE STARTS %s: %d of %d riders hit by traffic, so 24 other starts before we call it" % [CityMap.LEVELS[Game.level], hits.size(), riders])      # one car can hit two people. tests/run.sh lists these at the end
		if k + 1 == (48 if busy else 32): break
		k += 1
		seed(int(Game.args[1]) * 100 + k)
		boot(false, true)
		busy = range(r.crowd._malls, r.crowd._blocks.size()).any(func(b: int) -> bool: return r.crowd._blocks[b].has_point(CityMap.ROUTE[0]))
		var names := {}
		for b in r.bikes: names[b.racer] = true
		var local: Array = Rival.ROSTER.filter(func(o: Array) -> bool: return o[5] == CityMap.LEVELS[Game.level])
		if names.size() != Rival.FIELD or local.is_empty() or not names.has(local[0][0]): check(false, "ten different riders, the local among them: %s" % [names.keys()])
		var d := CityMap.leg_dir(1)
		var rt := Vector2(-d.y, d.x) * CityMap.side
		for b in r.bikes:
			riders += 1
			wrong += int((b.pos - CityMap.ROUTE[0]).dot(rt) < 0.8)                  # on or over the centre line
			solid += int(r.city.map.push_out(b.pos, 0.5) != Vector2.ZERO)
			for o in r.bikes: solid += int(o != b and o.pos.distance_to(b.pos) < 1.0)
			b.event.connect(func(kind: String, data: Dictionary) -> void:
				if kind in ["crash", "wrecked"] and data.get("kind", "") in ["CAR", "BUS", "REAR"]: hits.append("%s %.1f s" % [b.racer, r.time])
				if kind in ["crash", "wrecked"] and data.get("kind", "") == "PED": folk.append("%s %.1f s" % [b.racer, r.time]))
		while r.time < 7.0: await get_tree().physics_frame
		r.free()
	print("  GRID %s: %d riders, %d over the line, %d hit by traffic: %s" % [CityMap.LEVELS[Game.level], riders, wrong, hits.size(), hits.slice(0, 8)])
	check(wrong == 0 and solid == 0, "everyone lines up on their own side of the road, clear of walls and each other")
	check(hits.size() <= riders * 0.02, "the start is clear of traffic (%d of %d riders hit in seven seconds)" % [hits.size(), riders])
	riders = first[0]
	folk = first[1]
	check(folk.size() <= riders * (0.10 if CityMap.LEVELS[Game.level] == "austin" else 0.06 if busy else 0.04), "and of people (%d of %d ran into one) %s" % [folk.size(), riders, folk.slice(0, 6)])

## Everybody over the line at once, a few times over: sideways, clear of each other, and nobody in front of the camera.
func finish() -> void:
	var angles := []
	var gaps := []
	var lengths := []
	var times := []
	var walls := 0
	var blocked := 0
	var feet := 0.0
	var early := 0
	var cars := 0
	for go in 6:
		seed(go + 1)
		boot(false, true)
		r.countdown = 0.0
		var e := CityMap.leg_dir(CityMap.FINISH)
		var rt := Vector2(-e.y, e.x)
		for i in r.bikes.size():
			var b := r.bikes[i]
			var back: float = [14, 2, 5, 9, 12, 18, 24, 33, 40, 48][(i * 7 + go * 3) % 10]
			b.state = Bike.S.RIDE
			b.place_at(CityMap.ROUTE[CityMap.FINISH] - e * back + rt * randf_range(-3.0, 6.0) * CityMap.side, atan2(-e.x, -e.y))
			b.gate = CityMap.FINISH
			b.vel = e * randf_range(4.0 if i == 3 else 9.0, 19.0)
			b.bars = 0
		var over := {}
		for i in 900:
			await get_tree().physics_frame
			for b in r.bikes:
				if b.state == Bike.S.DONE and not over.has(b): over[b] = [b.pos, b.vel.length()]
				if b.state == Bike.S.DONE and over[b].size() == 2 and b.stop_t > 0.2 and not b.skidding: over[b] += [b.stop_t]
			if r.bikes.all(func(b: Bike) -> bool: return over.has(b) and over[b].size() == 3): break
		await ticks(60)
		if over.size() < r.bikes.size(): early += r.bikes.size() - over.size()
		var lens := r.photo(p.stop_to, p.stop_turn)
		for b in over:
			lengths.append(b.pos.distance_to(over[b][0]))
			times.append(over[b][2] if over[b].size() == 3 else 99.0)
			angles.append(rad_to_deg(absf(wrapf(b.heading - atan2(-e.x, -e.y), -PI, PI))))
			if r.city.map.push_out(b.pos, 0.35) != Vector2.ZERO: walls += 1
			for car in r.traffic.near(b.pos, 8.0):
				var l: Vector2 = car.to_local2(b.pos)
				cars += int(absf(l.x) < car.hw + 0.2 and absf(l.y) < car.hl + 0.2)
			for o in over:
				if o != b: gaps.append(b.pos.distance_to(o.pos))
			if b != p and Geometry2D.get_closest_point_to_segment(b.pos, p.pos.lerp(lens, 0.3), lens).distance_to(b.pos) < 0.9: blocked += 1
			var sole: Vector3 = b.rig.parts["FootL" if b.stop_turn > 0.0 else "FootR"].global_position - b.global_position
			feet = maxf(feet, absf(sole.y - 0.10))
		r.free()
		await ticks(2)
	lengths.sort()
	times.sort()
	angles.sort()
	gaps.sort()
	check(early == 0, "everybody gets there")
	boot()                                                   # a race has its own endless skid, wind and chain...
	var endless := []
	for f in DirAccess.get_files_at("res://assets/audio"):
		var id := f.get_slice(".", 0)
		if id.begins_with("race_") or id == "menu" or id in endless: continue
		Game.sfx(id)
		for a in Game._pool:
			if a.stream and a.stream.loop_mode != AudioStreamWAV.LOOP_DISABLED and id not in endless: endless.append(id)
			a.stop()
			a.stream = null
	check(endless.is_empty(), "...but every one-shot sound ends by itself %s" % [endless])
	check(r._loops.values().all(func(a: AudioStreamPlayer) -> bool: return a.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD and a.stream.loop_end > 1000 and a.stream.get_length() > 0.0), "the riding sounds do loop")
	var way := CityMap.leg_dir(CityMap.FINISH)
	var end: Vector2 = CityMap.ROUTE[CityMap.FINISH]
	for k in [[0.0, 14.0], [12.5, 3.0], [-12.5, 3.0], [12.5, 16.0], [-12.5, 16.0]]:      # down the middle, then creeping and flying over at the very edges
		p.state = Bike.S.RIDE
		p.invuln = 0.0
		r.over = false
		put(end - way * 0.1 + Vector2(-way.y, way.x) * k[0], way, CityMap.FINISH, k[1])
		await until(func() -> bool: return p.state == Bike.S.DONE, 60)
		await ticks(260)
		check(p.state == Bike.S.DONE and p.speed() < 0.1 and p.pos.distance_to(end) < 32.0, "over the line %.0f m off centre at %.0f m/s: stopped %.0f m from it" % [k[0], k[1], p.pos.distance_to(end)])
		check(r._loops.skid.volume_db < -70.0 and r._loops.chain.volume_db < -70.0, "  and your own skid is quiet")
	check(times[-1] < 3.4, "stopped within %.1f s (typically %.1f)" % [times[-1], times[times.size() / 2]])
	check(lengths[-1] < 27.0, "and within %.0f m (typically %.0f)" % [lengths[-1], lengths[lengths.size() / 2]])
	check(angles[0] > 45.0, "sideways on: %.0f to %.0f degrees" % [angles[0], angles[-1]])
	check(gaps[0] > 1.1, "nobody parked in anybody else: %.1f m between the closest two" % gaps[0])
	check(walls == 0, "%d in a wall" % walls)
	check(cars == 0, "%d in a car" % cars)
	check(blocked == 0, "%d of 6 pictures spoilt by somebody in front" % blocked)
	check(feet < 0.12, "a foot on the ground (%.0f cm off at worst)" % (feet * 100))

## Cars in each other's bodywork near the player, over a whole race; and nothing solid stands where cars drive.
func traffic() -> void:
	boot()
	p.ai = Rival.new(1.0, 0.0, 0.0)
	r.traffic.target = r.rules.traffic
	r.traffic.setup(r.city, p.pos)
	var met := {}
	var known := {}
	var popped := []
	var astray := 0
	var t := 0
	while t < 60 * 400 and p.racing():
		await get_tree().physics_frame
		t += 1
		p.hp = 100.0
		p.invuln = 1.0
		for c in r.traffic.cars:
			if Vector2(c.position.x, c.position.z).distance_to(c.pos) > 0.1: astray += 1
			if t > 5 and not known.has(c.get_instance_id()) and r.traffic._seen(c.pos): popped.append("%s in at %s" % [c.kind, c.pos.round()])
		var now := {}
		for c in r.traffic.cars: now[c.get_instance_id()] = c.pos
		for id in known:
			if t > 5 and not now.has(id) and r.traffic._seen(known[id]): popped.append("one out at %s" % known[id].round())
		known = now
		if t % 6: continue
		for c in r.traffic.near(p.pos, 100.0):
			for o in r.traffic.near(c.pos, 7.0):
				if o.get_instance_id() > c.get_instance_id() and _bumped(c, o) and not met.has([c, o]): met[[c, o]] = "%s and %s at %s" % [c.kind, o.kind, c.pos.round()]
	check(p.place > 0, "round the course in %d s" % (t / 60))
	check(astray == 0, "every car is drawn where it is (%d times not)" % astray)
	check(popped.size() <= 8, "%d cars came or went in plain sight: %s" % [popped.size(), popped])
	check(met.size() <= 12, "%d cars drove into each other: %s" % [met.size(), met.values()])

func _bumped(a: Traffic.Car, b: Traffic.Car) -> bool:
	for k in [[a, b], [b, a]]:
		for u in [-0.92, -0.46, 0.0, 0.46, 0.92]: for v in [-0.85, 0.85]:
			var d: Vector2 = k[0].pos + k[0].facing * k[0].hl * u + k[0].facing.orthogonal() * k[0].hw * v - k[1].pos
			if absf(d.dot(k[1].facing)) < k[1].hl * 0.92 and absf(d.cross(k[1].facing)) < k[1].hw * 0.85: return true
	return false

## Landmarks that reach into a road at a rider's height where nothing stops you, and where.
func _ghosts(c: City) -> Dictionary:
	var out := {}
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false).filter(func(q: Node) -> bool: return q.is_in_group("landmark")):
		var f := m.global_transform * m.mesh.get_faces()
		for i in range(0, f.size(), 3):
			var a := f[i]
			var g := CityMap.height(Vector2(a.x, a.z))
			if minf(a.y, minf(f[i + 1].y, f[i + 2].y)) > g + 6.0 or maxf(a.y, maxf(f[i + 1].y, f[i + 2].y)) < g + 0.5: continue
			var k := clampi(ceili(maxf(a.distance_to(f[i + 1]), a.distance_to(f[i + 2])) / 0.8), 1, 60)
			for x in k + 1:
				for y in k + 1 - x:
					var p := a + (f[i + 1] - a) * x / k + (f[i + 2] - a) * y / k
					var q := Vector2(p.x, p.z)
					var up := p.y - CityMap.height(q)
					if up > 0.5 and up < 3.0 and CityMap.on_road(q) and c.map.push_out(q, 0.35) == Vector2.ZERO: out[String(m.name)] = q.round()
	return out

## Things to bump into that reach into a street. Freeway pillars may: they stand between the two directions.
func _strays(c: City) -> Array:
	var there := {}
	for k in c.map._hash: for s in c.map._hash[k]: there[s] = s if s is Rect2 else Rect2(s.x - s.z, s.y - s.z, s.z * 2.0, s.z * 2.0)
	var stray := []
	for ns in [true, false]:
		for s in (CityMap.NS if ns else CityMap.EW):
			if s[0] == "MALL": continue
			var a := Vector2(s[1] - s[4] + 0.5, s[2])
			var b := Vector2(s[1] + s[4] - 0.5, Traffic._end(s))
			var road := Rect2(a, b - a) if ns else Rect2(a.y, a.x, b.y - a.y, b.x - a.x)
			var middle := Rect2(s[1] - 1.5, s[2], 3.0, b.y - a.y) if ns else Rect2(s[2], s[1] - 1.5, b.y - a.y, 3.0)
			for box in there.values(): if road.intersects(box) and not middle.encloses(box): stray.append("%s %s" % [s[0], box])
	return stray

func levels() -> void:                                     # all of them, or the ones named
	for i in CityMap.LEVELS.size():
		if Game.args.size() > 2 and CityMap.LEVELS[i] not in Game.args: continue
		CityMap.load_level(i)
		var n: String = CityMap.level.NAME
		check(CityMap.LEG_NAMES.size() == CityMap.FINISH and CityMap.LEG_SIGNS.size() == CityMap.FINISH and CityMap.LEG_HALF.size() == CityMap.FINISH, n + ": route data lines up")
		check(CityMap.gate_s[CityMap.FINISH] > 2700 and CityMap.gate_s[CityMap.FINISH] < 3400, "%s: %d m" % [n, int(CityMap.gate_s[CityMap.FINISH])])
		var c := City.new()
		add_child(c)
		c.build()
		var bad := []
		for k in CityMap.line.size():
			if CityMap.line_s[k] < CityMap.gate_line_s and c.map.push_out(CityMap.line[k], 1.5) != Vector2.ZERO: bad.append(CityMap.line[k].round())
		check(bad.is_empty(), "%s: racing line is clear of obstacles %s" % [n, bad.slice(0, 4)])
		var low := INF
		var high := -INF
		var steep := 0.0
		var step := 0.0
		var was := CityMap.height(CityMap.line[0])
		for s in range(1, int(CityMap.gate_line_s)):
			var at := CityMap.line_point(s)
			var y := CityMap.height(at[0])
			steep = maxf(steep, absf(CityMap.slope(at[0], at[1])))
			step = maxf(step, absf(y - was))
			low = minf(low, y)
			high = maxf(high, y)
			was = y
		check(step < 0.5, "%s: road from %d to %d m up, no steps in it" % [n, int(low), int(high)])
		check(steep < {"tucson": 0.10, "sf": 0.27, "montreal": 0.14, "seattle": 0.26, "bogota": 0.21, "lisbon": 0.25, "pittsburgh": 0.30, "kigali": 0.11, "seoul": 0.11, "hongkong": 0.17, "valparaiso": 0.20, "la": 0.115, "rome": 0.115}.get(CityMap.LEVELS[i], 0.01), "%s: steepest grade %.1f%%" % [n, steep * 100.0])
		var land := "FLAT" if steep < 0.04 else ("ROLLING" if steep < 0.115 else "HILLY")
		check(land == CityMap.terrain(i), "%s: %s, and the city screen says so" % [n, land])
		var ghosts := _ghosts(c)
		check(ghosts.is_empty(), "%s: no landmark stands in a road without something to bump into %s" % [n, ghosts])
		var stray := _strays(c)
		check(stray.is_empty(), "%s: nothing to bump into in the road %s" % [n, stray])
		c.queue_free()
	var heard := {}
	var last := ""
	var repeat := false
	for i in Game.SONGS.size() * 3:
		var s: String = Game.race_music()[0]
		if i == Game.SONGS.size() - 1: check(heard.size() == i, "every song once before any comes back")
		repeat = repeat or s == last
		last = s
		heard[s] = true
	check(heard.size() == Game.SONGS.size() and not repeat, "all %d songs come up, never twice in a row" % heard.size())

## Who is up against your bike in this step, and from which side: {"HILL REPEATER behind": steps}. Is anybody pushing from behind?
func _leaning(l: Dictionary) -> bool:
	var f := p.forward()
	var pushed := false
	for o in r.bikes:
		var d := o.pos - p.pos
		if o != p and o.state == Bike.S.RIDE and Vector2(d.cross(f) / 0.9, d.dot(f) / Bike.LENGTH).length() < 1.05:
			var k := "%s %s" % [o.racer, "behind" if d.dot(f) < -0.6 else ("ahead" if d.dot(f) > 0.6 else "beside")]
			l[k] = l.get(k, 0) + 1
			pushed = pushed or k.ends_with("behind")
	for c: Traffic.Car in r.traffic.near(p.pos, 0.0):
		var q := c.to_local2(p.pos)
		if absf(q.x) < c.hw + 0.5 and absf(q.y) < c.hl + 1.0:
			var k := "a %s %s" % [c.kind, "behind" if (c.pos - p.pos).dot(f) < 0.0 else "ahead"]
			l[k] = l.get(k, 0) + 1
			pushed = pushed or k.ends_with("behind")
	return pushed

func race() -> void:
	boot(false, true)
	if "novice" in Game.args: p.ai = Novice.new(0.95, 0.0, 0.0)
	var fastest := 0.0
	var over := 0
	var longest := 0
	var shove := 0
	var shoved := 0
	var leaning := {}
	var why := []
	var said := {"ann": 0, "street": 0}
	var takedowns := [0]
	var spots := []
	for b in r.bikes: b.event.connect(func(kind: String, _d: Dictionary) -> void:
		if kind in ["crash", "wrecked"]: spots.append("%s@%s leg %d" % [_d.get("kind", "?"), b.pos.round(), b.gate])
		if kind in ["crash", "wrecked"] and b != p and b.taken_by == p: takedowns[0] += 1)
	var had := {}
	p.event.connect(func(kind: String, d: Dictionary) -> void:
		if kind in ["crash", "wrecked"]: why.append(d.kind))
	var met := 0.0
	var t := 0
	while t < 60 * 420 and r.bikes.any(func(b: Bike) -> bool: return b.racing()):
		await get_tree().physics_frame
		fastest = maxf(fastest, p.speed())
		var gain := maxf(p.fuel_top if p.fuel > 0.0 else 0.0, maxf(r.rules.pull * p.draft, 0.06 if p.boost > 0.0 else 0.0))
		var limit := p.top * (1.0 + gain) * (1.0 + Bike.AERO_TOP * p.tuck) * (1.0 + clampf(-p._slope * 0.6, 0.0, 0.14)) * p.gearing(p._slope)
		var pushed := false
		if p.state == Bike.S.RIDE and p.vel.dot(p.forward()) > limit + 0.3:      # a boost running out may exceed it for a moment
			pushed = _leaning(leaning)                       # a shove from the pack is racing: that time does not count, but it is told
			if pushed: shove += 1
			else: over += 1
		else:
			over = 0
			shove = 0
			leaning.clear()
		longest = maxi(longest, over)
		shoved = maxi(shoved, shove)
		if not pushed and over in [30, 60, 90]:                               # what is going on when it does
			print("  OVER %.1f s: %.1f m/s, limit %.1f, at %s leg %d, slope %.2f, fuel %.1f, draft %.2f, tuck %.2f, side %.1f, cars %s, touching you %s" % [over / 60.0, p.vel.dot(p.forward()), limit, p.pos.round(), p.gate, p._slope, p.fuel, p.draft, p.tuck, p.vel.cross(p.forward()), r.traffic.near(p.pos, 5.0).map(func(c: Traffic.Car) -> String: return "%s %.1f" % [c.kind, c.spd]), leaning])
		if t % 60 == 0 and p.racing():                       # cars on our own street, within 120 m
			var d := CityMap.leg_dir(p.gate)
			for c in r.traffic.near(p.pos, 120.0): met += int(c.rail or absf((c.pos - p.pos).cross(d)) < 14.0)
		for who in said:
			var has: bool = r.voices.captions.has(who)
			said[who] += int(has and not had.get(who, false))
			had[who] = has
		t += 1
	print("  ", " | ".join(r.standings().map(func(b: Bike) -> String: return "%s %s %d%% x%d" % [b.racer, PixelUI.clock(b.finish_time) if b.place else "TOTALED@%d" % int(b.progress()), int(b.hp), b.crashes])))
	print("  YOU: place %d, bike %d%%, crashes %d, top %d mph, %.0f cars on the street around you, %d came past from behind %s, %d bars left, %d takedowns, said %s" % [r.standings().find(p) + 1, int(p.hp), p.crashes, int(fastest * 2.237), met / maxf(1.0, (p.finish_time if p.place else t / 60.0)), r.overtaken, why, p.bars, takedowns[0], said])
	for b in r.bikes:
		if b.racing(): print("  STUCK %s state %d pos %s gate %d" % [b.racer, b.state, b.pos, b.gate])
	if "where" in Game.args: print("  WHERE ", "\n  WHERE ".join(spots))
	check(t < 60 * 420, "every racer finishes or is totaled")
	check(r.finished >= r.bikes.size() * 2 / 3, "%d of %d finish" % [r.finished, r.bikes.size()])
	var best: float = r.standings()[0].finish_time
	var mean: float = CityMap.gate_s[CityMap.FINISH] / best      # routes differ in length: three minutes for 2.9 km is the quickest a win should be
	check(mean < 16.1 and best < 330, "winning time %s, %.1f m/s on average" % [PixelUI.clock(best), mean])
	check(longest < 90, "never stays above what the boosts allow (%.1f s at most, %.1f s more with somebody pushing; peak %d mph on a %d mph bike)" % [longest / 60.0, shoved / 60.0, int(fastest * 2.237), int(p.top * 2.237)])
	check((1.0 + Bike.FUEL_TOP) * (1.0 + Bike.AERO_TOP) < 1.5, "full boost on the flat is under half again the bike's top speed")
	if "novice" in Game.args: check(p.place > 0, "a clumsy rider still finishes on this difficulty")


## What throws a nutrition bar boost away, and what does not.
func unboost() -> void:
	boot()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
	await ticks(240)
	var plain := p.speed()
	var foe := dummy(Vector2(-134, -400), 0.0)
	for how in ["nothing", "straight skid", "swing", "powerslide", "hit", "swing mid-bite"]:
		put(Vector2(-134, -1200), Vector2.DOWN, 3, plain)
		p.bars = 1
		p.balance = 100.0
		p.boost = 0.0
		p.slide = 0.0
		await ticks(60)
		await press(KEY_F)
		await ticks(20 if how == "swing mid-bite" else 100)
		check(p.fuel > 0.0 and r.rush > 0.7, "%s: boosting at %.1f m/s" % [how, p.speed()])
		match how:
			"swing", "swing mid-bite": await press(KEY_E)
			"hit": p.struck(foe, Vector2.RIGHT)
			"straight skid":
				axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
				await ticks(12)
				axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
			"powerslide":
				axis(JOY_AXIS_LEFT_X, 1.0)
				axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
				await until(func() -> bool: return p.slide > Bike.SLIDE_MIN, 60)
				await ticks(1)
		var kept: bool = how in ["nothing", "straight skid"]
		check((p.fuel > 0.0) == kept and (kept or p.eating == 0.0 and p.boost == 0.0), "%s %s the boost" % [how, "keeps" if kept else "ends"])
		if how in ["swing", "powerslide"]:                     # and you cannot start a new one in the middle of it
			p.bars = 1
			p.eat()
			check(p.bars == 1 and p.fuel == 0.0, "no eating during a %s" % how)
		axis(JOY_AXIS_LEFT_X, 0.0)
		axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
		if not kept:
			await ticks(45)
			check(r.rush < 0.05 and not p.rig.bar.visible, "%s: speed lines and bar are gone" % how)
			if how != "powerslide": check(p.speed() < plain * 1.05, "%s: back to normal speed (%.1f, normally %.1f m/s)" % [how, p.speed(), plain])
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

## Same question for running into things: solid hits end the boost, nudges do not.
func impacts() -> void:
	boot()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	var hits := [0]
	p.event.connect(func(kind: String, _d: Dictionary) -> void: hits[0] += int(kind == "hurt"))
	for how in ["scrape a wall", "clip a parked car", "bump shoulders", "hit a wall", "hit a parked car", "rear-ended", "hit a car just after remounting"]:
		for c in r.traffic.cars: c.queue_free()
		r.traffic.cars.clear()
		p.state = Bike.S.RIDE
		p.hp = 100.0
		p.invuln = 0.0
		p.slide = 0.0
		put(Vector2(-134, -1000), Vector2.DOWN, 3, 14.0)
		var foe: Bike = null
		match how:
			"scrape a wall": put(Vector2(-134, -1000), Vector2(-0.25, 1).normalized(), 3, 14.0)
			"clip a parked car": put(Vector2(-134, -1000), Vector2(-0.2, 1).normalized(), 3, 14.0)
			"hit a wall": put(Vector2(-134, -1000), Vector2.LEFT, 3, 14.0)
		if how == "clip a parked car": car_at(Vector2(-137.2, -989), Vector2.DOWN)
		if how in ["hit a parked car", "hit a car just after remounting"]: car_at(Vector2(-134, -985), Vector2.DOWN)
		if how == "bump shoulders": foe = dummy(p.pos + Vector2(0.7, 0), 14.0)
		if "remounting" in how: p.invuln = 5.0
		p.fuel = 8.0
		p.fuel_max = 8.0
		p.fuel_top = Bike.FUEL_TOP
		hits[0] = 0
		var touched := false
		for i in 130:
			if how == "rear-ended" and i == 20: p.crash("REAR", Vector2.DOWN, 8.0)
			if foe: touched = touched or (foe.pos - p.pos).length() > 0.72
			await get_tree().physics_frame
		touched = touched or hits[0] > 0 or "remounting" in how
		var soft: bool = how in ["scrape a wall", "clip a parked car", "bump shoulders"]
		var fell: bool = p.state != Bike.S.RIDE
		check(touched and fell == (not soft and "remounting" not in how), "%s: %s" % [how, "wiped out" if fell else "stayed on"])
		check((p.fuel > 0.0) == soft, "%s %s the boost" % [how, "keeps" if soft else "ends"])
		if fell:
			while p.state != Bike.S.RIDE: await press(KEY_E)
			check(p.fuel == 0.0 and r.rush < 0.05, "%s: no boost left after getting up" % how)
		if foe:
			r.bikes.erase(foe)
			foe.queue_free()
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)

func hold(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = down
	Input.parse_input_event(e)

func aero() -> void:
	boot()
	var o := dummy(Vector2(-134, -900), 0.0)                   # the rubber band: a straight line from nothing to a cap
	o.ai = Rival.new(0.95, 0.0, 0.0)
	var seen := []
	for gap in [0.0, 5.0, 27.0, 48.0, 69.0, 90.0, 400.0]:
		put(Vector2(-134, -1000), Vector2.DOWN, 3)
		o.gate = 3
		o.pos = p.pos - Vector2(0, gap)
		o.ai._pace(o)
		seen.append(o.surge)
	var top: float = r.rules.chase
	check(seen[0] == 0.0 and seen[1] == 0.0, "a rival alongside gets no extra speed")
	check(absf(seen[2] - top * 0.25) < 0.002 and absf(seen[3] - top * 0.5) < 0.002 and absf(seen[4] - top * 0.75) < 0.002, "it grows evenly with distance %s" % [seen.map(func(v: float) -> String: return "%.3f" % v)])
	check(is_equal_approx(seen[5], top) and is_equal_approx(seen[6], top) and top < 0.2, "and stops at +%d%%" % roundi(top * 100))
	var stall := []
	for gap in [-50.0, 0.0, 30.0, 90.0]:
		o.pos = p.pos - Vector2(0, gap)
		stall.append(o._rule("stall", 1.0))
	check(stall[0] == 1.0 and stall[1] == 1.0 and stall[2] == 1.0 and stall[3] < 0.5, "rivals near you crash by the normal rules; only the ones out of sight get up faster %s" % [stall])
	r.bikes.erase(o)
	o.queue_free()
	var speed := []
	var turned := []
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	for down in [false, true]:
		hold(KEY_SHIFT, down)
		put(Vector2(-134, -1200), Vector2.DOWN, 3, 11.0)
		await ticks(420)
		speed.append(p.speed())
		check((p.tuck > 0.99) == down, "Shift %s" % ("tucks" if down else "up: sitting up"))
		put(Vector2(-134, -1100), Vector2.DOWN, 3, 12.0)
		p.tuck = float(down)
		var h := p.heading
		axis(JOY_AXIS_LEFT_X, 0.4)
		await ticks(24)
		axis(JOY_AXIS_LEFT_X, 0.0)
		await ticks(1)
		turned.append(absf(wrapf(p.heading - h, -PI, PI)))
	check(speed[1] > speed[0] * 1.03 and speed[1] < speed[0] * 1.06, "tuck is a little faster: %.1f vs %.1f m/s" % [speed[1], speed[0]])
	check(turned[1] < turned[0] * 0.92 and turned[1] > turned[0] * 0.78, "and turns a little less: %.0f vs %.0f degrees" % [rad_to_deg(turned[1]), rad_to_deg(turned[0])])
	axis(JOY_AXIS_TRIGGER_LEFT, 1.0)
	await ticks(20)
	check(p.tuck == 0.0, "skidding sits you up")
	axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	hold(KEY_SHIFT, false)

## A strong player: fast bike, never crashes, eats every bar straight away. Does the pack still give them a race?
func pack() -> void:
	Game.loadout.merge({"FRAME": 2, "BARS": 2, "RIMS": 2, "CRANKS": 2, "TIRES": 1} if "fast" in Game.args else {"FRAME": 1, "BARS": 1, "RIMS": 2, "CRANKS": 0, "TIRES": 1}, true)
	boot(false, true)
	p.ai.temper = 0.0
	var led := 0
	var n := 0
	var behind := []                                           # metres back to second place, while we lead
	var spread := []                                           # second to fifth: whoever is out in front may get away, the rest are a pack
	var gone := []                                             # and how far that is, when it is not us
	var close := 0
	var lead_was := false
	var changes := 0
	var was := {}
	var passes := []                                           # how much faster a rival was as it came by while we were at full speed
	var calm := 0.0
	while n < 60 * 420 and p.racing():
		await get_tree().physics_frame
		if r.countdown > 0.0: continue
		n += 1
		p.invuln = 1.0
		p.balance = 100.0
		if r.time > 6.0: p.eat()
		calm = calm + 1.0 / 60 if p.throttle > 0.9 and p.fuel <= 0.0 and p.speed() > p.top * 0.88 else 0.0
		var s := r.standings()
		for b in r.bikes:
			if b == p or not b.racing(): continue
			var d: float = b.progress() - p.progress()
			if was.get(b, -1.0) <= 0.0 and d > 0.0 and calm > 1.0 and r.time > 15.0 and b.pos.distance_to(p.pos) < 15.0:
				passes.append(b.speed() - p.speed())
				if passes[-1] > 2.5: print("  FAST PASS %s %.1f vs %.1f m/s: surge %.2f draft %.1f tuck %.1f boost %.1f slope %.2f, %.0f m to the side, gate %d, own top %.1f" % [b.racer, b.speed(), p.speed(), b.surge, b.draft, b.tuck, b.boost, b._slope, absf((b.pos - p.pos).cross(p.forward())), b.gate, b.top])
			was[b] = d
		if r.time < 15.0 or p.state != Bike.S.RIDE: continue
		if (s[0] == p) != lead_was: changes += 1
		lead_was = s[0] == p
		if s[0] == p:
			led += 1
			behind.append(p.progress() - s[1].progress())
			close += int(behind[-1] < 25.0)
		else: gone.append(s[0].progress() - s[1].progress())
		spread.append(s[1].progress() - s[4].progress())
	print("  RIVALS ", ", ".join(r.bikes.filter(func(b: Bike) -> bool: return b != p).map(func(b: Bike) -> String: return "%s x%d%s %d m" % [b.racer.get_slice(" ", 0), b.crashes, " OUT" if b.state == Bike.S.WRECKED else "", b.progress() - p.progress()])))
	behind.sort()
	spread.sort()
	gone.sort()
	passes.sort()
	var mid := func(a: Array, q: float) -> float: return a[int((a.size() - 1) * q)] if a else 0.0
	check(mid.call(behind, 0.5) < 130.0, "somebody stays in touch while you lead (%.0f m back)" % mid.call(behind, 0.5))
	check(mid.call(spread, 0.5) < 200.0, "the pack holds together (second to fifth %.0f m)" % mid.call(spread, 0.5))
	check(mid.call(gone, 0.5) < 200.0, "whoever gets away from it can be caught (%.0f m ahead)" % mid.call(gone, 0.5))
	check(mid.call(passes, 0.5) < 2.5, "nobody zips past a rider at full speed (typically +%.1f m/s)" % mid.call(passes, 0.5))
	print("  PACK %s: place %d, led %d%%, second place back: median %.0f m, 90%% %.0f m, within 25 m %d%% of the lead; second-to-fifth median %.0f m; a rival ahead of the rest by median %.0f m; lead changes %d; passed %d times, at most %.1f m/s faster; time %.0f" % [" ".join(Game.args), r.standings().find(p) + 1, 100 * led / maxi(1, spread.size()), mid.call(behind, 0.5), mid.call(behind, 0.9), 100 * close / maxi(1, led), mid.call(spread, 0.5), mid.call(gone, 0.5), changes, passes.size(), mid.call(passes, 1.0), r.time])


# ---------------------------------------------------------------- lifetime stats
## The STATS window on the laptop: the right numbers, all of them within reach, and room for them.
func lifetime() -> void:
	check(Stats.many(1234567) == "1,234,567" and Stats.many(999.0) == "999" and Stats.many(0) == "0", "commas where they belong")
	check(Stats.far(100.0) == "328 FT" and Stats.far(16093.44) == "10.0 MILES" and Stats.far(1609344.0) == "1,000 MILES", "feet, then miles")
	check(Stats.spell(125.0) == "2 MIN" and Stats.spell(7500.0) == "2 H 05 MIN", "minutes, then hours")
	Save.open(1)
	var none := Stats.rows(Save.mine)
	check(none.all(func(l: Array) -> bool: return not "*" in l[0]) and none[-1][1] == "NOBODY YET", "somebody new has a list of nothing (%d rows)" % none.size())
	var says := func(called: String) -> String:
		for l in Stats.rows(Save.mine, not Save.arcade): if l[0].trim_suffix("*") == called: return l[1]
		return "NOT THERE"
	for l in [["austin", 1, 100], ["tokyo", 3, 40], ["tokyo", 0, 0], ["tokyo", 7, 0]]: Save.mine.log.append({"at": "", "city": l[0], "place": l[1], "won": l[2]})
	Save.mine.log.append({"bought": "x", "for": 60})
	Save.mine.log.append({"cup": "flat", "medal": 1, "won": 1200})
	Save.mine.merge({"races": 4, "wins": 1}, true)
	check(Stats.rows(Save.mine).any(func(l: Array) -> bool: return l[0] == "HOPS*") and Stats.rows(Save.mine)[0][0] == "RACES", "races from before anything was counted: the list says so where it matters")
	Save.mine.stats = {"starts": 5, "metres": 16093.44, "secs": 7500.0, "skidded": 100.0, "top": 15.0, "swing": 8, "hit": 6, "struck": 5, "hop": 1234, "boost": 3, "eat": 9, "person": 2, "takedowns": 2, "totaled": 1,
		"down": {"CAR": 11, "BUS": 2, "REAR": 3, "TRIP": 4, "PED": 5, "WALL": 6, "U-LOCK": 7, "SLIDE": 8},
		"rivals": {"LADY BIRD": {"hit": 1, "struck": 1}, "OTHER": {"hit": 5, "struck": 4, "takedowns": 2, "downed": 1}}}
	Save.write()
	Save.open(1)                                              # JSON only knows fractions
	for l in [["RACES", "4"], ["WINS", "1"], ["PODIUMS", "2"], ["DISTANCE", "10.0 MILES"], ["TIME IN THE SADDLE", "2 H 05 MIN"], ["TOP SPEED", "33 MPH"], ["MONEY WON", Shop.cash(1340)], ["MONEY SPENT", Shop.cash(60)], ["MOST RACED CITY", "TOKYO"],
			["HIT BY CARS", "11"], ["HIT BY BUSES", "2"], ["HIT FROM BEHIND", "3"], ["TRIPPED OVER A CRASH", "4"], ["RAN INTO SOMEBODY", "5"], ["RODE INTO A WALL", "6"], ["TAKEN OUT BY A U-LOCK", "7"], ["SLID OUT", "8"], ["BIKES TOTALED", "1"], ["ALL OF IT TOGETHER", "46"],
			["U-LOCK HITS", "6"], ["SWINGS THAT LANDED", "75%"], ["RIDERS TAKEN DOWN", "2"], ["PEDESTRIANS BUMPED", "2"], ["DISTANCE SKIDDED", "328 FT"], ["SLIDE BOOSTS", "3"], ["HOPS", "1,234"], ["BARS EATEN", "9"],
			["YOU KEEP FIGHTING", "OTHER"], ["YOU HIT THEM", "5"], ["THEY HIT YOU", "4"], ["YOU PUT THEM DOWN", "2"], ["THEY PUT YOU DOWN", "1"]]:
		check(says.call(l[0]) == l[1], "%s: %s (%s)" % [l[0], l[1], says.call(l[0])])
	var kinds := RegEx.create_from_string('"([A-Z-]+)"')
	for line in FileAccess.get_file_as_string("res://scripts/bike.gd").split("\n"):
		if "\tcrash(" in line: for k in kinds.search_all(line): check(Stats.PAGE[1][1].any(func(l: Array) -> bool: return l[1] == "down/" + k.get_string(1)), "%s has a row" % k.get_string(1))
	var main := _switch_on()
	await ticks(20)
	main.menu("garage")
	await ticks(20)
	var m: Menu = main.screen
	while m.section != Menu.OPTIONS: await press(KEY_Q)
	await press(KEY_UP)
	await press(KEY_ENTER)
	check(m.folder == "STATS" and m.row == 0 and m.settings().size() == Stats.rows(Save.mine).size() + 1, "STATS is the last thing on the laptop")
	for f in m.facts: check(PixelUI.width(f[0] + "  " + f[1]) <= 258 and PixelUI.width(f[2]) <= 300, "  %s fits" % f[0])
	var tops := []
	for i in 5:
		tops.append(m.settings()[m.row])
		await press(KEY_D)
	check(tops == ["RACES", "HIT BY CARS", "U-LOCK HITS", "YOU KEEP FIGHTING", "BACK"] and m.row == 0, "D skips from part to part and goes round")
	await press(KEY_A)
	check(m.settings()[m.row] == "BACK", "  A the other way")
	await press(KEY_D)
	hold(KEY_DOWN, true)
	await ticks(60)
	hold(KEY_DOWN, false)
	check(m.row > 4 and m.row < m.facts.size(), "held down it scrolls (row %d after a second)" % m.row)
	await press(KEY_ESCAPE)
	check(m.folder == "" and m.settings()[m.row] == "STATS" and m.leave < 0, "Esc closes it")
	await press(KEY_ENTER)
	await press(KEY_UP)
	await press(KEY_ENTER)
	check(m.folder == "", "  and so does BACK")


## Everything that is counted, done once each, and nothing after the end.
func stats() -> void:
	boot(false, true)
	p.ai = null
	var rival: Bike = r.bikes.filter(func(b: Bike) -> bool: return b != p)[0]
	for b in r.bikes:
		if b != p: b.ai = null
	while r.time < 0.5: await get_tree().physics_frame
	check(r.stats.get("starts") == 1, "a start is counted at GO")
	var was: float = r.stats.get("metres", 0.0)
	var from := r.time
	p.vel = p.forward() * 10.0
	var gone := 0.0
	while r.time < from + 1.0:
		var at := p.pos
		await get_tree().physics_frame
		gone += p.pos.distance_to(at)
	check(gone > 3.0 and absf(r.stats.metres - was - gone) < 0.5 and r.stats.top >= 9.9 and r.stats.top < 11.0, "every metre counts (%.1f of %.1f, top speed %.1f m/s)" % [r.stats.metres - was, gone, r.stats.top])
	p.balance = 1000.0
	p.invuln = 0.0
	p.struck(rival, Vector2.RIGHT)
	p.balance = 1.0
	p.struck(rival, Vector2.RIGHT)
	var them: Dictionary = r.stats.rivals[rival.racer]
	check(r.stats.struck == 2 and them.struck == 2 and r.stats.down == {"U-LOCK": 1} and them.downed == 1, "hit twice by the same rival, and down once (%s)" % r.stats)
	rival.balance = 1.0
	rival.struck(p, Vector2.RIGHT)
	check(r.stats.takedowns == 1 and them.takedowns == 1, "taking them down counts for both of you")
	p.state = Bike.S.RIDE
	p.hp = 0.1
	p.crash("BUS", Vector2.LEFT, 9.0)
	check(r.over and r.stats.is_empty(), "totaled: the race is over and its stats are handed in")
	p.event.emit("hop", {})
	check(r.stats.is_empty(), "nothing counts after that")


# ---------------------------------------------------------------- clothes and hands must not pass through each other
var _solids := {}

## [name, points (corners and edge middles), triangle corners] for each surface of a mesh, in its own space.
const SLAB := 0.02
func _surfaces(mesh: Mesh) -> Array:
	if not _solids.has(mesh):
		var list := []
		for i in mesh.get_surface_count():
			var a := mesh.surface_get_arrays(i)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var tris := PackedVector3Array()
			for k in (a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else range(v.size())): tris.append(v[k])
			var pts := {}
			for k in range(0, tris.size(), 3):
				for j in 3:
					pts[tris[k + j].snappedf(0.0005)] = true
					pts[((tris[k + j] + tris[k + (j + 1) % 3]) / 2).snappedf(0.0005)] = true
			var slabs := {}                                    # the same triangles by height, two centimetres each: every ray here is level
			for k in range(0, tris.size(), 3):
				for h in range(floori(minf(tris[k].y, minf(tris[k + 1].y, tris[k + 2].y)) / SLAB), floori(maxf(tris[k].y, maxf(tris[k + 1].y, tris[k + 2].y)) / SLAB) + 1):
					if not slabs.has(h): slabs[h] = []
					slabs[h].append_array([tris[k], tris[k + 1], tris[k + 2]])
			list.append([mesh.surface_get_material(i).resource_name, PackedVector3Array(pts.keys()), tris, slabs])
		_solids[mesh] = list
	return _solids[mesh]

## How deep p is inside a closed shell (0 = outside). Rays go sideways, because sleeves and trouser legs are open at the ends.
func _depth(p: Vector3, shell: Array) -> float:
	var tris: Array = shell[3].get(floori(p.y / SLAB), [])
	var nearest := INF
	for d in [Vector3.RIGHT, Vector3.FORWARD, Vector3.LEFT, Vector3.BACK, Vector3(1, 0, 1).normalized(), Vector3(-1, 0, 1).normalized()]:
		var hits := 0
		for k in range(0, tris.size(), 3):
			var h: Variant = Geometry3D.ray_intersects_triangle(p, d, tris[k], tris[k + 1], tris[k + 2])
			if h != null:
				hits += 1
				nearest = minf(nearest, p.distance_to(h))
		if hits == 0: return 0.0
	return nearest

## Deepest any point of `a` gets into `b`. Only surfaces whose name starts with `skin_b` count, if given.
func _overlap(a: MeshInstance3D, b: MeshInstance3D, only_a := "", only_b := "") -> float:
	var worst := 0.0
	var to := b.global_transform.affine_inverse() * a.global_transform
	for sb in _surfaces(b.mesh):
		if not sb[0].begins_with(only_b) or sb[0].begins_with("strap"): continue
		var box := AABB(sb[2][0], Vector3.ZERO)
		for v in sb[2]: box = box.expand(v)
		for sa in _surfaces(a.mesh):
			if not sa[0].begins_with(only_a): continue
			for v in sa[1]:
				var p: Vector3 = to * v
				if box.has_point(p): worst = maxf(worst, _depth(p, sb))
	return worst

## The same for a forearm and the hand on it, whatever it wears.
func _arm(rig: RiderRig, s: String, b: MeshInstance3D, only_b := "") -> float:
	return maxf(_overlap(rig.parts["Forearm" + s], b, "", only_b), _overlap(rig.hands[int(s == "R")], b, "", only_b))

## How far hips, belt and buckle stick out through a shirt, above its hem.
func _poke(rig: RiderRig) -> float:
	var worst := 0.0
	var to: Transform3D = rig.parts.Torso.global_transform.affine_inverse() * rig.parts.Pelvis.global_transform
	var shirt: Array = _surfaces(rig.parts.Torso.mesh).filter(func(s: Array) -> bool: return not s[0].begins_with("skin") and s[0] != "neck")[0]
	var hem := INF
	for v in shirt[2]: hem = minf(hem, v.y)
	for s in _surfaces(rig.parts.Pelvis.mesh):
		for v in s[1]:
			var p: Vector3 = to * v
			if p.y < hem + 0.004 or _depth(p, shirt) > 0.0: continue
			var out := Vector3(p.x, 0, p.z)
			var h := 0.0
			var near: Array = shirt[3].get(floori(p.y / SLAB), [])
			for k in range(0, near.size(), 3):                # cloth between this point and the spine: it is outside by that much
				var x: Variant = Geometry3D.ray_intersects_triangle(p, -out.normalized(), near[k], near[k + 1], near[k + 2])
				if x != null and p.distance_to(x) < out.length(): h = maxf(h, 0.0001) if h == 0.0 else h; h = p.distance_to(x) if h <= 0.0001 else minf(h, p.distance_to(x))
			worst = maxf(worst, h)
	return worst

## Nobody twitches on the bike: every joint glides from one frame to the next, for every body on every pair of bars, in the garage and while steering and tucking in a race. `smooth vik`: only one of them.
func smooth() -> void:
	for id in ([Game.args[1]] if Game.args.size() > 1 and Game.args[1] in Riders.ids() else Riders.ids()):
		for bars in Game.PARTS.BARS.size():
			var fit := Game.outfit().merged({"WHO": id, "BARS": bars}, true)
			var g := GearView.new()
			add_child(g)
			g.show_all("WHO", fit)
			var garage_ := _twitch(g._rig, 600, func(_i: int) -> void: g._pose(1.0 / 60.0))
			var rig := g._rig
			var bike := g._bike
			var race_ := _twitch(rig, 900, func(i: int) -> void:
				var a := i / 60.0
				bike.roll(9.0 / 60.0, false)
				bike.pose(0.30 * sin(a * 1.7), 0.0)
				rig.ride(bike, 0.5 + 0.5 * sin(a * 0.9), 0.4 * sin(bike.crank_angle), 0.0, 1, 0.0, 0.3 * sin(a), 0.0, smoothstep(0.0, 1.0, 0.5 + 0.7 * sin(a * 1.1))))
			var swing_ := _twitch(rig, 120, func(i: int) -> void:
				bike.roll(9.0 / 60.0, false)
				bike.pose(0.0, 0.0)
				var k := clampf((i - 30) / 60.0 / Bike.SWING_TIME, 0.0, 1.0)
				rig.ride(bike, 0.3, 0.0, k if k < 1.0 else 0.0, 1), ["Torso", "Head", "Pelvis"])
			check(swing_[0] < 0.030, "  and swings a lock without a jolt (%.1f mm, %s)" % [swing_[0] * 1000, swing_[1]])
			check(garage_[0] < 0.004 and race_[0] < 0.006, "%s on %s: %.1f mm at worst in the garage (%s), %.1f mm in a race (%s)" % [id, Game.PARTS.BARS[bars][0], garage_[0] * 1000, garage_[1], race_[0] * 1000, race_[1]])
			g.free()
		_fidgets(id)

## Standing around, and seeing to each piece of gear and back as fast as in the menu. No arm goes up elbow first with the forearm dangling from it.
func _fidgets(id: String) -> void:
	var rig := RiderRig.new()
	add_child(rig)
	rig.setup(Game.outfit().merged({"WHO": id}, true))
	for what in ["idle", "POSE"] + Menu.CATS[Menu.FITS]:
		var limp := [0.0]
		var jerk := _twitch(rig, 1080 if what == "idle" else 180, func(i: int) -> void:
			rig.idle(i / 60.0, {} if what == "idle" else {what: i / 60.0} if what == "POSE" else {what: smoothstep(0.0, 1.0, clampf(minf(i, 150 - i) / 60.0 * 2.4, 0.0, 1.0))})
			for s in ["L", "R"]:
				var elbow: Transform3D = rig.parts["Forearm" + s].transform
				var top: float = rig._shoulder(1 if s == "R" else 0).y
				if (elbow * Vector3(0, -0.3, 0)).y < top: limp[0] = maxf(limp[0], elbow.origin.y - top), ["UpperArmL", "UpperArmR", "ForearmL", "ForearmR", "Head", "Torso"])
		check(limp[0] < 0.03 and jerk[0] < {"idle": 0.006, "POSE": 0.015}.get(what, 0.015), "%s, %s: elbow at most %.1f cm above the shoulder with the hand hanging, no jerk (%.1f mm, %s)" % [id, what, limp[0] * 100, jerk[0] * 1000, jerk[1]])
	rig.free()

## How far any part strays from where it was heading, between two frames: [metres, which].
func _twitch(rig: RiderRig, n: int, step: Callable, only := []) -> Array:
	var worst := [0.0, ""]
	var was := {}
	for i in n:
		step.call(i)
		for part in only if only else rig.parts.keys():
			var at: Transform3D = rig.parts[part].transform if rig.parts[part].get_parent() == rig else rig.parts.Torso.transform * rig.parts[part].transform
			var p := at * Vector3(0, -0.2, 0)                      # turning counts too
			var old: Array = was.get(part, [])
			if old.size() == 2 and i > 2:
				var off: float = (p - old[1] - (old[1] - old[0])).length()
				if off > worst[0]: worst = [off, part]
			was[part] = [old[-1] if old else p, p]
	return worst

## The dog in the backpack: it moves, never with a jerk, barks at whoever swings at you, and mostly keeps it to herself.
func pup() -> void:
	Game.loadout.BAG = Game.PARTS.BAG.find_custom(func(o: Array) -> bool: return o[1] == "pack/bag_pack")
	boot()
	r._add_bike("DUMMY", Rival.ROSTER[0][1])
	await ticks(5)
	var dog: Pup = r.player.rig.pup
	check(dog != null and r.player.rig.bones().size() == 19 and r.player.rig.bones().size() < Weld.MOST, "the dog is in the bag, and moves in a race")
	var jerk := 0.0
	var turned := {}
	var was: Array[Vector3] = []
	for i in 3600:
		dog.sit(i / 60.0, 0.6)
		var nose: Vector3 = dog.head.transform * Vector3(0, 0.05, 0.07)
		was.append(nose)
		if i > 1: jerk = maxf(jerk, (was[i] - 2.0 * was[i - 1] + was[i - 2]).length())
		turned[snappedf(atan2(dog.head.basis.z.x, dog.head.basis.z.z), 0.5)] = true
		if i % 60 == 0: turned[["", "pant"][int(dog.mouth.visible)]] = true
	check(jerk < 0.006 and turned.size() > 5 and turned.has("pant"), "it looks round and pants, without a jerk (%.1f mm)" % (jerk * 1000))
	var heard := []
	var them: Bike = r.bikes[1]
	r.time = 100.0
	r.player.state = Bike.S.RIDE
	for i in 6000:                                          # five minutes next to somebody who never stops swinging
		r.time += 0.05
		them.pos = r.player.pos + Vector2(1.5, 0)
		var had: float = r._hush
		if i % 20 == 0: r._on_event("swing", {}, them)
		if r._hush != had: heard.append(r.time)
	var gaps := range(1, heard.size()).map(func(i: int) -> float: return heard[i] - heard[i - 1])
	check(heard.size() >= 8 and heard.size() <= 16 and gaps.min() >= Race.QUIET, "five minutes beside a brawler: the dog barks %d times, never twice in %d seconds" % [heard.size(), Race.QUIET])
	r._hush = 0.0
	them.pos = r.player.pos + Vector2(30, 0)
	for i in 40: r._on_event("swing", {}, them)
	r._on_event("swing", {}, r.player)
	check(r._hush == 0.0, "not at somebody far away, and not at you")
	dog.bark(Vector3(1, 0, 0))
	for i in 20:
		dog.sit(dog._was + 1.0 / 60.0)
	check(dog.head.basis.z.x > 0.8, "it turns to whoever it is")

## Clothes, bags and hands on one body: `clip vik`. Whoever is not named is Gus.
func clip() -> void:
	var him := {"WHO": Game.args[1] if Game.args.size() > 1 and Game.args[1] in Riders.ids() else Riders.ids()[0]}
	var arms := 0.0
	var legs := 0.0
	var rig := RiderRig.new()
	add_child(rig)
	var bike := BikeVisual.new()
	add_child(bike)
	var worst := {}
	var note := func(what: String, d: float, who: String) -> void:
		if d > worst.get(what, [-1.0])[0]: worst[what] = [d, who]
	var combos := []                                           # clothes that touch: every top with every bag, every top with every bottom
	for top in Game.PARTS.TOP.size():
		if Game.PARTS.TOP[top][1] not in ["tee/shirt", "tank/tank", "jersey/jersey", "wind/wind_grey", "hoodie/hoodie_grey", "surplus/surplus_olive"]: continue      # same cut, other print
		for bag in [0, 2, 3, 5, 14]: combos.append({"TOP": top, "BAG": bag, "BOTTOM": (top + bag) % 4})
		for b in Game.kinds("BOTTOM").map(func(k: String) -> int: return Game.variants("BOTTOM", k)[0]): combos.append({"TOP": top, "BAG": 0, "BOTTOM": b})
		combos.append({"TOP": top, "BAG": Game.variants("BAG", "none")[0], "BOTTOM": combos.size() % 4})      # no bag: the lock is in the back pocket
	for i in combos.size(): combos[i].merge({"GLOVES": [8, 0, 1, 4, 10][i % 5], "SOCKS": [0, 3, 10][i % 3]})
	for build in combos:
		rig.setup(build.merged(him))
		bike.setup(build)
		var who := "%s, %s, %s" % [Game.option("TOP", build)[0], Game.option("BOTTOM", build)[0], Game.option("BAG", build)[0]]
		var bare: bool = not rig.parts.has("Bag")
		for sh in [] if bare else _surfaces(rig.parts.Bag.mesh):               # strap lies on the shirt, not in it
			if sh[0] == "strap" or sh[0].begins_with("buckle"):      # "strap#..." is its edges, which go down into the cloth
				for v in sh[1]:
					if v.z < 0.0:
						for t in _surfaces(rig.parts.Torso.mesh):
							if t[0] != "hoodie_grey_arm": note.call("strap in the chest", _depth(v, t), who)      # it does run under a hood
		var modes := {"idle": {}}
		for k: float in [0.04, 0.07, 0.10, 0.2, 0.35, 0.5, 0.65, 0.8, 0.85, 0.9, 0.95]: modes["posing %d%%" % (k * 100)] = {"POSE": Poses.LENGTH[him.WHO] * k}
		for a in Menu.CATS[Menu.FITS]:
			modes[a] = {a: 1.0}
			for w in [0.25, 0.5, 0.75]: modes["%s %d%%" % [a, w * 100]] = {a: w}
			for c in Menu.CATS[Menu.FITS]:
				if a < c: modes["%s to %s" % [a, c]] = {a: 0.5, c: 0.5}
		for mode in modes:
			for f in (30 if mode == "idle" else 1 if "POSE" in modes[mode] else (6 if mode in Menu.CATS[Menu.FITS] else 2)):
				rig.idle(f * (0.3 if mode == "idle" else 0.37), modes[mode])
				for s in ["L", "R"]:
					for part in ["Pelvis", "Torso", "ThighL", "ThighR", "Head"] + ([] if bare else ["Bag"]):
						note.call("%s: hand %s in %s" % [mode, s, part], _arm(rig, s, rig.parts[part], "buckle" if part == "Bag" else ""), who)
					if bare: note.call("%s: hand %s in the lock" % [mode, s], _arm(rig, s, rig.lock_bag), who)
				if "POSE" in modes[mode]:                             # hands meet other hands and arms only here
					for a in rig._signs.values():
						for part in ["Head", "Torso"]: if a.visible: note.call("%s: fingers in %s" % [mode, part], _overlap(a, rig.parts[part]), who)
					for part in ["ForearmL", "UpperArmL"]: note.call("%s: right arm in %s" % [mode, part], _arm(rig, "R", rig.parts[part]), who)
					note.call(mode + ": left arm in UpperArmR", _arm(rig, "L", rig.parts.UpperArmR), who)
				if bare: note.call(mode + ": lock in the back", _overlap(rig.lock_bag, rig.parts.Torso), who)
				note.call(mode + ": hips through the shirt", _poke(rig), who)
		for f in 4:
			bike.crank_angle = f * 1.6
			bike.pose(0, 0)
			rig.ride(bike, 0.5, 0.0)
			note.call("riding: hips through the shirt", _poke(rig), who)
			for tuck in [0.0, 1.0]:
				rig.ride(bike, 0.2, 0.0, 0.0, 1, 0.0, 0.0, 0.0, tuck)
				var how := "tucked" if tuck > 0.0 else "riding"
				note.call(how + ": hips through the shirt", _poke(rig), who)
				if bare: note.call(how + ": lock in the back", _overlap(rig.lock_bag, rig.parts.Torso), who)
				for s in ["L", "R"]:
					note.call("%s: knee %s in the chest" % [how, s], _overlap(rig.parts["Shin" + s], rig.parts.Torso), who)
					for part in ["Torso", "ThighL", "ThighR", "Head"]: note.call("%s: arm %s in %s" % [how, s, part], _arm(rig, s, rig.parts[part]), who)
	for hat in Game.PARTS.HEADWEAR.size():
		rig.setup({"HEADWEAR": hat}.merged(him))
		bike.setup({"BARS": 2})
		rig.setup({"HEADWEAR": hat, "BAG": 14, "SOCKS": 3}.merged(him))
		for tuck in [0.0, 1.0]:                               # she does not get a helmet in the ear, whatever you do
			for f in 6:
				rig.ride(bike, 0.2, 0.0, 0.0, 1, 0.0, f * 0.2 - 0.5, 0.0, tuck)
				rig.pup.sit(f * 2.0, 1.0)
				note.call("%s: %s on the dog" % ["tucked" if tuck > 0.0 else "riding", Game.PARTS.HEADWEAR[hat][0]], maxf(_overlap(rig.pup.head, rig.hat_node), _overlap(rig.hat_node, rig.pup.head)), str(f))
		rig.setup({"HEADWEAR": hat}.merged(him))
		for f in 40:
			rig.idle(f * 0.3, {"HEADWEAR": 1.0} if f < 8 else {})
			for s in ["L", "R"]: note.call("hand %s in the %s, %s" % [s, Game.PARTS.HEADWEAR[hat][0], "adjusting" if f < 8 else "idle"], _arm(rig, s, rig.hat_node)  , str(f))
	for what in worst:
		if worst[what][0] > 0.002: check(worst[what][0] < (0.02 if " in the NONE" in what or "NONE on the dog" in what else 0.006),       # fingers do go into hair, and hair onto dogs
			 "%s: %.1f cm (%s)" % [what, worst[what][0] * 100, worst[what][1]])
	rig.setup(him)
	for bars in Game.PARTS.BARS.size():                          # everybody reaches everything on every bike
		bike.setup({"BARS": bars})
		for f in 24:
			for tuck in [0.0, 0.5, 1.0]:
				bike.crank_angle = f * TAU / 24
				rig.ride(bike, f % 2, 0.0, 0.0, 1, 0.0, 0.0, 0.0, tuck)
				for i in 2:
					arms = maxf(arms, rig._shoulder(i).distance_to(bike.grip(i)) / ((RiderRig.UPPER + RiderRig.FORE) * rig.body.arm))
					var hip: Vector3 = rig.parts.Pelvis.position + Vector3((1 if i else -1) * rig.body.hip, -0.03, 0.0)
					legs = maxf(legs, hip.distance_to(bike.pedal(i) + Vector3(0, 0.115, 0.09)) / ((RiderRig.THIGH + RiderRig.SHIN) * rig.body.leg))
	check(arms < 1.0 and legs < 1.0, "%s reaches the bars (%.0f%% of the arm) and the pedals (%.0f%% of the leg)" % [Riders.of(him.WHO).name, arms * 100, legs * 100])
	check(worst.size() > 40, "%d kinds of contact measured on %d outfits" % [worst.size(), combos.size()])


## How far does hiding from the traffic get you? "walk" = sidewalk, "hug" = curb, "road" = like everybody else; "empty" = nobody about.
func cheat() -> void:
	Game.loadout.merge({"FRAME": 1, "BARS": 1, "RIMS": 2, "CRANKS": 0, "TIRES": 1}, true)
	boot(false, true)
	if "road" not in Game.args:
		p.ai = Cheat.new(1.0, 0.0, 0.0)
		p.ai.hug = "hug" in Game.args
	p.ai.temper = 0.0
	if "empty" in Game.args: r.crowd.resize(0)
	var why := {}
	for b in r.bikes:
		b.event.connect(func(kind: String, data: Dictionary) -> void:
			if kind in ["crash", "wrecked"]:
				var id: String = ("me " if b == p else "them ") + data.kind
				why[id] = why.get(id, 0) + 1)
	await until(func() -> bool: return not p.racing(), 60 * 400)
	print("  CHEAT %s place %d time %.0f hits %d hp %d crashes %s" % [" ".join(Game.args), p.place, r.time, r.crowd.hits, p.hp, why])

## One long street, alone in traffic: average speed (crashes included) riding the road, the sidewalk or the curb. Args: style, crowd size or "auto".
func _street_speed(style: String, crowd: int, gate: int) -> Array:
	var a: Vector2 = CityMap.ROUTE[gate - 1]
	var d := CityMap.leg_dir(gate)
	var rt := Vector2(-d.y, d.x)
	p.ai = Rival.new(1.0, 0.0, 3.0)
	if style != "road":
		p.ai = Cheat.new(1.0, 0.0, 3.0)
		p.ai.hug = style == "hug"
	p.state = Bike.S.RIDE
	put(a + d * 45.0 + rt * (CityMap.LEG_HALF[gate - 1] + 3.5 if style == "walk" else 4.0), d, gate, 10.0)
	p.crashes = 0
	p.invuln = 0.0
	r.crowd.hits = 0
	r.crowd.resize(crowd)
	r.traffic.target = r.rules.traffic
	r.traffic.focus = p.pos
	for c in r.traffic.cars: c.queue_free()
	r.traffic.cars.clear()
	r.traffic.setup(r.city, p.pos)
	var from := p.pos
	var n := 0
	while p.pos.distance_to(CityMap.ROUTE[gate]) > 55.0 and n < 60 * 150:
		await get_tree().physics_frame
		n += 1
		p.hp = 100.0
		p.bars = 0
	return [from.distance_to(p.pos), n / 60.0, p.crashes, r.crowd.hits]

func streets() -> void:
	boot()
	var gates: Array = {"austin": [3, 5, 6], "tucson": [2, 3, 5], "sf": [1, 4]}.get(CityMap.LEVELS[Game.level], [1, 3, 6])
	var quick := "quick" in Game.args                      # the check in run.sh: one street a city
	if quick:
		var g := 1 if Game.level > 1 else 3
		gates.resize(clampi(ceili(1800.0 / CityMap.ROUTE[g].distance_to(CityMap.ROUTE[g - 1])), 3, 6))      # more goes on a short street, where one bad stretch of traffic decides
		gates.fill(g)
	var pace := {}
	for style in (["road", "walk"] if quick else ["road", "walk", "hug"]):
		for crowd in ([r.rules.crowd] if style == "road" else [0, r.rules.crowd]):
			var sum := [0.0, 0.0, 0, 0]
			for g in gates:
				var o: Array = await _street_speed(style, crowd, g)
				for i in 4: sum[i] += o[i]
			print("  STREET %s %d m %.0f s %.0f crashes %d hits %d" % [style, crowd, sum[0], sum[1], sum[2], sum[3]])
			pace[style + ("" if crowd else " empty")] = sum[0] / sum[1]
	check(pace.walk < pace.road * (0.95 if quick else 0.85), "the sidewalk is no way round the traffic (%.1f m/s against %.1f on the road, %.1f with nobody about)" % [pace.walk, pace.road, pace["walk empty"]])

## Somebody standing on a sidewalk of the street we are on, too busy to notice bikes.
func person_at(block: int, side: int, t: float, off := 2.5) -> Crowd.Ped:
	var q := Crowd.Ped.new()
	q.block = block
	q.side = side
	q.t = t
	q.off = off
	q.want = off
	q.state = Crowd.P.STAND
	q.stay = 999.0
	q.wary = 999.0
	q.kind = 3
	r.crowd._place(q)
	r.crowd.peds.append(q)
	return q

func crowd() -> void:
	boot()
	r.crowd._build_meshes()
	var talls := Crowd._meshes.map(func(m: Array) -> float: return m[1])
	check(Crowd._meshes.size() == 18 and talls.min() >= 1.5 and talls.max() <= 1.95, "eighteen adults, %.2f to %.2f m tall" % [talls.min(), talls.max()])
	var tris := []
	for m in Crowd._meshes: for look: ArrayMesh in m[0]: tris.append(look.surface_get_array_index_len(0) / 3)
	check(tris.min() > 200 and tris.max() < 1000, "low-poly: %d to %d triangles" % [tris.min(), tris.max()])
	for k in Crowd.KINDS: check(Voices.lines.has("ped_" + k[1]) and Voices.lines.has("ped_hit_" + k[1]), k[0] + " has something to say")
	# they fill the sidewalks round you, and never set foot in the road
	r.crowd.resize(r.rules.crowd)
	check(r.crowd.peds.size() > r.rules.crowd * 0.5, "%d people at the start line" % r.crowd.peds.size())
	var strayed := 0
	var where := {}
	var far := 0.0
	var least := 999
	var lonely := Vector2.ZERO
	var walked := 0
	for g in range(1, CityMap.FINISH + 1):
		if CityMap.ROUTE[g].x < CityMap.level.RAIL_X: break
		var a: Vector2 = CityMap.ROUTE[g - 1]
		var d := CityMap.leg_dir(g)
		for k in 3:
			put(a.lerp(CityMap.ROUTE[g], [0.1, 0.4, 0.7][k]), d, g)
			r.crowd.resize(r.rules.crowd)
			for i in 200:
				p.vel = Vector2.ZERO
				await get_tree().physics_frame
				if i % 10: continue
				if r.crowd.peds.size() < least:
					least = r.crowd.peds.size()
					lonely = p.pos
				for q in r.crowd.peds:
					walked += 1
					var bad: bool = CityMap.on_road(q.pos) and not r.crowd._blocks[q.block].has_point(q.pos) or r.city.map.blocked(q.pos)
					strayed += int(bad)
					if bad: where[q.pos.snapped(Vector2(8, 8))] = true
					far = maxf(far, q.pos.distance_to(p.pos))
	check(strayed == 0, "nobody in the road or inside a wall (%d sightings) %s" % [walked, where.keys().slice(0, 6)])
	check(least >= r.rules.crowd * 0.5 and far < 140.0, "at least %d of %d about on every street, none further than %.0f m (fewest at %s)" % [least, r.rules.crowd, far, lonely.round()])
	if Game.level != 0: return
	# Congress Avenue, west side of block 3: what happens when you meet
	r.crowd.target = 0
	var spot := func(off: float) -> Vector2: return r.crowd._at(3, 3, 100.0, off)
	var why := []
	p.event.connect(func(kind: String, data: Dictionary) -> void: if kind == "crash": why.append(data.kind))
	for c in [["head on at full speed", 0.0, 13.0, 0.0, true], ["a clipped shoulder", 0.48, 13.0, 0.0, false], ["head on at walking pace", 0.0, 3.5, 0.0, false], ["head on in the grace period", 0.0, 13.0, 9.0, false], ["passing at arm's length", 1.0, 13.0, 0.0, false]]:
		r.crowd.peds.clear()
		why.clear()
		var q: Crowd.Ped = person_at(3, 3, 100.0)
		put(spot.call(2.5) + Vector2(c[1], 8.0), Vector2.UP, 5, c[2])
		p.state = Bike.S.RIDE
		p.hp = 100.0
		p.fuel = 5.0
		p.fuel_max = 5.0
		p.invuln = c[3]
		var before := r.crowd.hits
		for i in 200:
			p.throttle = 0.0
			if p.state == Bike.S.RIDE: p.vel = p.vel.normalized() * maxf(p.speed(), c[2]) if r.crowd.hits == before else p.vel
			await get_tree().physics_frame
			if r.crowd.hits > before or p.pos.y < q.pos.y - 3.0: break
		check((p.state == Bike.S.DOWN) == c[4] and (why == ["PED"]) == c[4], c[0] + (": you both go down" if c[4] else ": you stay up"))
		check((p.fuel > 0.0) == (c[1] > 0.0 or c[2] < 5.0), "  the boost is " + ("kept" if p.fuel > 0.0 else "gone"))
		if c[1] < 0.9: check(p.speed() < c[2] * 0.85, "  and it costs speed (%.1f to %.1f m/s)" % [c[2], p.speed()])
		if c[4]:
			await ticks(10)
			check(q.state == Crowd.P.DOWN, "  so does the pedestrian")
			await until(func() -> bool: return q.state == Crowd.P.WALK, 900)
			check(q.state == Crowd.P.WALK and q.tip == 0.0 and not CityMap.on_road(q.pos), "  who gets up, shouts and walks on")
			check(r.voices.captions.has("street") or r.voices._weight.street == 3, "  with something to say about it")
			await until(func() -> bool: return p.state == Bike.S.RIDE)
	# some of them jump clear, and they always jump clear of a rival
	var jumped := 0
	for i in 40:
		r.crowd.peds.clear()
		var q := person_at(3, 3, 100.0)
		q.kind = 5
		q.wary = 0.0
		put(spot.call(2.5) + Vector2(0, 9.0), Vector2.UP, 5, 13.0)
		p.invuln = 5.0
		for k in 25: await get_tree().physics_frame
		jumped += int(q.state == Crowd.P.HOP)
	check(jumped > 4 and jumped < 36, "a jogger jumps clear some of the time (%d of 40)" % jumped)


## The car-free streets on this city's route: full of people, with a way through that a rider can follow.
func mall() -> void:
	CityMap.load_level(Game.level)
	var legs := 0
	for g in range(1, CityMap.FINISH + 1):
		var a := CityMap.ROUTE[g - 1]
		var b := CityMap.ROUTE[g]
		var ahead := []
		var most := 0
		var inside := 0
		var seen := 0
		var down := []
		var off := []
		var rides := 0
		for go in 3:
			seed(int(Game.args[1]) * 100 + go)
			r = Race.new(true)
			if g > 1: r.spot = {"at": CityMap.near_s(a) + 14.0, "speed": 11.0, "rows": []}
			add_child(r)
			p = r.player
			var c := r.crowd
			var piece := range(c._malls, c._blocks.size()).filter(func(k: int) -> bool: return [0.0, 0.25, 0.5].any(func(f: float) -> bool: return c._blocks[k].has_point(a.lerp(b, f)) and CityMap.leg_dir(g).dot(Vector2.RIGHT if c._blocks[k].size.x > c._blocks[k].size.y else Vector2.DOWN) != 0.0))
			if piece.is_empty():
				r.free()
				break
			var home: Rect2 = c._blocks[piece[0]]
			for o in r.bikes: o.event.connect(func(kind: String, data: Dictionary) -> void:
				if kind in ["crash", "wrecked"] and home.has_point(o.pos): (down if data.get("kind", "") == "PED" else off).append("%s %s" % ["YOU" if o == p else "", o.pos.round()]))
			rides += r.bikes.size()
			var t := 0
			while t < 60 * 45 and p.gate <= g:
				await get_tree().physics_frame
				t += 1
				if t % 30 or p.state != Bike.S.RIDE: continue
				var here := c.peds.filter(func(q: Crowd.Ped) -> bool: return q.block >= c._malls and q.pos.distance_to(p.pos) < 90.0 and (q.pos - p.pos).dot(p.forward()) > 0.0)
				var far := p.pos + CityMap.leg_dir(g) * 60.0
				if p.pos.distance_to(CityMap.ROUTE[0]) > 90.0 and far.distance_to(CityMap.ROUTE[CityMap.FINISH]) > 90.0 and c._blocks.slice(c._malls).any(func(o: Rect2) -> bool: return o.has_point(far)): ahead.append(here.size())
				most = maxi(most, here.size())
				for q in here:
					if q.block != piece[0] or q.stray or q.state != Crowd.P.WALK or q.clock < 3.0: continue
					seen += 1
					var side := 1 if home.size.y > home.size.x else 0
					inside += int(absf(q.off - c._gap(q.block, q.t)) < c._room(q.block, q.t).x - 0.4)
			r.free()
		if rides == 0: continue
		legs += 1
		var usual: float = ahead.reduce(func(n: int, k: int) -> int: return n + k, 0) / maxf(1.0, ahead.size())
		print("  MALL %s leg %d: %d people in the next 90 m, %d at most, %d of %d in the gap; of %d riders %d ran into one, %d fell some other way %s" % [CityMap.city, g, usual, most, inside, seen, rides, down.size(), off.size(), down])
		if not ahead.is_empty(): check(usual >= 12 * r_mall(), "there is a crowd ahead")
		check(inside <= seen * 0.04, "nearly everybody keeps out of the gap")
		check(down.size() <= rides * 0.35, "most riders get through on their wheels")
	check(legs > 0, "%d car-free streets on the way" % legs)


func r_mall() -> float:
	return Game.DIFFICULTY[Game.difficulty][1].mall


## A pedestrian from walking to flat on the ground and back to walking: nothing about the pose ever jumps, and neither do they.
func blend() -> void:
	boot()
	r.crowd.set_physics_process(false)
	var on := 0
	r.crowd.resize(r.rules.crowd)
	for k in 10:
		r.crowd.resize(r.rules.crowd)
		on += r.crowd.peds.reduce(func(n: int, q: Crowd.Ped) -> int: return n + int(q.phone != 0), 0)
	var share := float(on) / (10 * r.crowd.peds.size())
	check(share > 0.5 and share < 0.85, "%d%% of them have their head in a phone" % roundi(share * 100.0))
	for what in ["knocked over backwards", "knocked down from behind", "jumping clear", "turning round"]:
		r.crowd.peds.clear()
		var q := person_at(3, 3, 100.0)
		q.phone = -1
		q.read = -1.0
		q.stay = 0.5
		q.facing = Vector2.UP
		var worst := {}
		var was := {}
		var path := []
		for i in 900:
			if i == 120:
				if what == "jumping clear": r.crowd._hop(q, Vector2.RIGHT)
				elif what == "turning round": r.crowd._about(q)
				else:
					q.fly = Vector3(0, 3, 6.0 if "backwards" in what else -6.0)
					q.spin = 1.0 if "backwards" in what else -1.0
					q.stay = 2.0
					r.crowd._enter(q, Crowd.P.DOWN)
			r.crowd._step(q, 1.0 / 60.0, i % 6 == 0)
			if path.is_empty() or path[-1] != q.state: path.append(q.state)
			var now := {"phone": q.read, "stride": q.go, "arms": q.panic, "knees": q.squat, "fist": q.rage, "tip": q.tip, "height": q.up, "turn": q.facing, "place": q.pos}
			for k in now:
				if was.has(k): worst[k] = maxf(worst.get(k, 0.0), was[k].distance_to(now[k]) if now[k] is Vector2 else absf(was[k] - now[k]))
			was = now
		var most := {"phone": 0.16, "stride": 0.09, "arms": 0.21, "knees": 0.06, "fist": 0.07, "tip": 0.06, "height": 0.08, "turn": 0.09, "place": 0.13}
		check(worst.keys().all(func(k: String) -> bool: return worst[k] <= most[k]), "%s: no jumps %s" % [what, worst])
		check(q.state == Crowd.P.WALK and q.read == -1.0 and q.go > 0.5 and q.tip == 0.0 and q.squat == 0.0 and q.rage == 0.0, "  and back to walking, on the phone %s" % [path])


## The field: whose bodies they have, and in what colors.
func rivals() -> void:
	var women := [1, 4, 5, 7, 13, 16, 18, 19, 20, 21]                                 # by their voices
	var bodies := {}
	var tones := {}
	for k in Rival.ROSTER.size():
		var o: Dictionary = Rival.ROSTER[k][1]
		bodies[o.WHO] = true
		tones[o.SKIN] = true
		check(o.WHO in Riders.ids() and (o.WHO in ["sol", "mina", "odarka", "saba"]) == (k in women), "%s has the body for the voice: %s" % [Rival.ROSTER[k][0], o.WHO])
	check(bodies.size() >= 7 and tones.size() == Rival.ROSTER.size(), "%d bodies and %d skin tones between %d of them" % [bodies.size(), tones.size(), Rival.ROSTER.size()])
	for k in 50:
		var dyes := Rival.dyes(Rival.FIELD)
		var bright := dyes.filter(func(c: String) -> bool: return c != "")
		if bright.any(func(c: String) -> bool: return bright.count(c) > 1) or bright.size() != Rival.FIELD / 2: check(false, "half of them dye their hair, no two alike: %s" % [dyes])
	for id in Riders.ids():
		for hat in ["none", "cap", "helmet_hairnet"]:
			var rig := RiderRig.new()
			add_child(rig)
			rig.setup({"WHO": id, "SKIN": "5e3a28", "HAIR": "28b8d8", "HEADWEAR": Game.variants("HEADWEAR", hat.get_slice("_", 0)).filter(func(i: int) -> bool: return Game.PARTS.HEADWEAR[i][1].begins_with(hat))[0]})
			var plain := []
			for m: MeshInstance3D in rig.find_children("*", "MeshInstance3D", true, false):
				for s in m.mesh.get_surface_count():
					var part: String = m.mesh.surface_get_material(s).resource_name
					if part == "face" or part.begins_with("fro") or part.begins_with("hair_") or part.begins_with("buzz"):
						var look: ShaderMaterial = m.get_surface_override_material(s)
						if look.get_shader_parameter("dye") == null and look.get_shader_parameter("tint") == Color.WHITE: plain.append(m.name + "/" + part)
			check(plain.is_empty(), "%s, %s: every hair is dyed %s" % [id, hat, plain])
			rig.free()
	Game.rider = "sol"
	boot(false, true)
	check(not r.player.build.has("SKIN") and not r.player.build.has("HAIR"), "you stay as you are")
	var them := r.bikes.filter(func(b: Bike) -> bool: return b != p)
	check(them.all(func(b: Bike) -> bool: return b.build.has("SKIN") and b.rig.who == b.build.WHO), "they all ride in bodies of their own")


## Lightness of a skin tone, 0..100, and the four bands the field has to cover.
func light(hex: String) -> float:
	var c := Color(hex).srgb_to_linear()
	return 116.0 * pow(0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b, 1.0 / 3.0) - 16.0


func band(hex: String) -> String:
	var l := light(hex)
	return "deep" if l < 45.0 else ("brown" if l < 58.0 else ("medium" if l < 74.0 else "light"))


func _skin_of(rig: RiderRig) -> Array:
	var out := []
	for m: MeshInstance3D in rig.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			if m.mesh.surface_get_material(s).resource_name in ["skin", "neck", "face", "arm"]: out.append(m.get_surface_override_material(s).get_shader_parameter("tint"))
	return out


## Nobody's skin rubs off on anybody else, nobody's face is painted lighter than the person it belongs to, and every field is a mixed one.
func looks() -> void:
	var men := []
	var bands := {}
	for go in 2:                                                  # the rivals dress first, then you do
		Psx._mats.clear()
		var wrong := []
		for turn in ([0, 1] if go == 0 else [1, 0]):
			for k in Rival.ROSTER.size():
				if turn: continue
				var o := Rival.outfit(k, Rival.DYES[k % Rival.DYES.size()])
				var rig := RiderRig.new()
				add_child(rig)
				rig.setup(o)
				var to := Riders.tint(o.WHO, o.SKIN)
				if _skin_of(rig).any(func(c: Color) -> bool: return not c.is_equal_approx(to)): wrong.append(Rival.ROSTER[k][0])
				rig.free()
			for id in Riders.ids():
				if not turn: continue
				var rig := RiderRig.new()
				add_child(rig)
				rig.setup({"WHO": id})
				if _skin_of(rig).any(func(c: Color) -> bool: return c != Color.WHITE): wrong.append("YOUR " + id.to_upper())
				rig.free()
		check(wrong.is_empty(), "everybody keeps their own skin, whoever gets dressed first %s" % [wrong])
	var paled := []
	var twins := []
	for k in Rival.ROSTER.size():
		var o: Dictionary = Rival.ROSTER[k][1]
		var t := Riders.tint(o.WHO, o.SKIN)
		if maxf(t.r, maxf(t.g, t.b)) > 1.12: paled.append("%s on %s" % [Rival.ROSTER[k][0], o.WHO])
		if not bands.has(band(o.SKIN)): bands[band(o.SKIN)] = []
		bands[band(o.SKIN)].append(Rival.ROSTER[k][0])
		if not o.WHO in ["sol", "mina", "odarka", "saba"]: men.append(k)
		for j in k:
			var u: Dictionary = Rival.ROSTER[j][1]
			if u.TOP == o.TOP or (u.WHO == o.WHO and absf(light(u.SKIN) - light(o.SKIN)) < 2.5): twins.append([Rival.ROSTER[j][0], Rival.ROSTER[k][0]])
	check(paled.is_empty(), "no face is painted lighter than its owner %s" % [paled])
	check(twins.is_empty(), "no two in the same top, or with the same body and the same skin %s" % [twins])
	check(bands.size() == 4 and bands.values().all(func(a: Array) -> bool: return a.size() >= 3 and a.size() <= 7), "skin tones from deep to light, none of them rare: %s" % [bands])
	var least := {"tones": 9, "bodies": 9, "women": 9, "darker half": 9}
	for city in CityMap.LEVELS:
		for go in 200:
			var field := Rival.lineup(city, go % (Rival.ROSTER.size() + 1) - 1)          # -1 leaves nobody out
			var t := {}
			var b := {}
			var dark := 0
			for k in field:
				t[band(Rival.ROSTER[k][1].SKIN)] = true
				b[Rival.ROSTER[k][1].WHO] = true
				dark += int(band(Rival.ROSTER[k][1].SKIN) in ["deep", "brown"])
			var women := field.filter(func(k: int) -> bool: return not k in men).size()
			for o in [["tones", t.size()], ["bodies", b.size()], ["women", women], ["darker half", dark]]: least[o[0]] = mini(least[o[0]], o[1])
	check(least.tones >= 3 and least.bodies >= 5 and least.women >= 2 and least["darker half"] >= 3, "in %d fields, the least mixed one: %s" % [200 * CityMap.LEVELS.size(), least])


## Nobody rides off the edge of the world: everywhere a bike can get to is on a street, on the mountain road, or within 25 m of the paving.
func edges() -> void:
	for city in Game.args:
		if not city in CityMap.LEVELS: continue
		CityMap.load_level(CityMap.LEVELS.find(city))
		var c := City.new()
		add_child(c)
		c.build()
		var near := {}                                            # 5 m squares with paving within 25 m
		for r: Rect2 in c._paved:
			var g := r.grow(25.0)
			for x in range(floori(g.position.x / 5.0), ceili(g.end.x / 5.0)): for y in range(floori(g.position.y / 5.0), ceili(g.end.y / 5.0)): near[Vector2i(x, y)] = true
		var start := Vector2i(CityMap.ROUTE[0].round())
		var seen := {start: true}
		var todo := [start]
		var at := 0
		var out := Vector2.INF
		while at < todo.size() and out == Vector2.INF:
			var q: Vector2i = todo[at]
			at += 1
			for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var w: Vector2i = q + d
				if seen.has(w): continue
				seen[w] = true
				var p := Vector2(w)
				if c.map.push_out(p, Bike.RADIUS).length() > 0.3: continue
				if not near.has(Vector2i((p / 5.0).floor())) and not CityMap.on_rail(p) and not CityMap.on_road(p): out = p
				todo.append(w)
		check(out == Vector2.INF and todo.size() > 200000, "%s: no way out, %d square metres to ride%s" % [city, todo.size(), "" if out == Vector2.INF else ", but there is one at %s" % out])
		c.free()


## Every junction in every city: turning late, wide or tight is not the wrong way, turning back is, and no way round a corner misses the gate.
func signs() -> void:
	for i in CityMap.LEVELS.size():
		CityMap.load_level(i)
		var bad := []
		for off in [-8.0, 0.0, 8.0]:                                # along the whole route
			var g := 1
			var s := 2.0
			while s < CityMap.gate_line_s - 2.0:
				var at: Array = CityMap.line_point(s)
				var p: Vector2 = at[0] + Vector2(-at[1].y, at[1].x) * off
				while g < CityMap.FINISH and CityMap.past_gate(p, g): g += 1
				if CityMap.wrong_way(p, at[1], g): bad.append("%d m along, %+d m to the side" % [s, off])
				s += 2.0
			if g != CityMap.FINISH: bad.append("%d gates of %d" % [g - 1, CityMap.FINISH - 1])
		for g in range(1, CityMap.FINISH):
			var c: Vector2 = CityMap.ROUTE[g]
			var a := CityMap.leg_dir(g)
			var b := CityMap.leg_dir(g + 1)
			for w in range(-25, 17): if CityMap.wrong_way(c + a * w, a, g + 1): bad.append("gate %d, %d m past the turn" % [g, w])
			if absf(a.angle_to(b)) > 1.0 and not CityMap.on_rail(c + a * 24.0):
				for way in [a, -b]: if not CityMap.wrong_way(c + way * 24.0, way, g + 1): bad.append("gate %d, not told 24 m down the wrong street" % g)
			for w in [30.0, 45.0]: if not CityMap.past_gate(c + b * w + a * 7.0, g): bad.append("gate %d, cut to %d m after it" % [g, w])
			if CityMap.past_gate(c - a * 40.0, g): bad.append("gate %d counts too soon" % g)
			var half: Vector2 = CityMap.ROUTE[g].lerp(CityMap.ROUTE[g + 1], 0.5)
			if c.distance_to(half) > 46.0 and not CityMap.on_rail(half) and not CityMap.wrong_way(half, -b, g + 1): bad.append("gate %d, turning back after it" % g)
		check(bad.is_empty(), "%s: %d gates, none can be missed, and WRONG WAY only when it is %s" % [CityMap.LEVELS[i], CityMap.FINISH - 1, bad.slice(0, 6)])


## Put anywhere, by a reset or anything else, a bike is on the road and not under or over it.
func grounded() -> void:
	for city in ["sf", "bogota", "montreal", "tucson", "seattle", "lisbon", "pittsburgh", "kigali", "seoul", "hongkong", "valparaiso", "la", "rome"]:
		if r: r.free()
		Game.level = CityMap.LEVELS.find(city)
		boot()
		await ticks(5)
		var off := 0.0
		for g in range(1, CityMap.FINISH + 1):
			for back in 3:                                            # on the way to this gate, and further on than it, having missed it
				var k := mini(g + back, CityMap.FINISH)
				var d := CityMap.leg_dir(k)
				put(CityMap.ROUTE[k - 1].lerp(CityMap.ROUTE[k], 0.6), d if back != 1 else -d, g, 12.0)
				if back: p.respawn()
				for i in 12:
					await get_tree().physics_frame
					off = maxf(off, absf(p.position.y - CityMap.height(p.pos)))
		check(off < 0.3, "%s: never more than %.2f m off the ground, resets and all" % [city, off])


## The workshop floor is level. The race that starts from it has its hills all the same, in the city the menu opened on too, and the mountain road starts where the town ends.
func seam() -> void:
	for i in CityMap.LEVELS.size():
		if CityMap.info(i).HILLS.is_empty(): continue
		Game.level = i
		var m := Menu.new()
		m.page = "garage"
		add_child(m)
		await get_tree().process_frame
		m.free()
		r = Race.new()
		add_child(r)
		var top: float = CityMap.ROUTE.map(func(q: Vector2) -> float: return CityMap._ground(q)).max()
		var step := 0.0
		for k in range(1, CityMap.line.size()):
			step = maxf(step, absf(CityMap.height(CityMap.line[k]) - CityMap.height(CityMap.line[k - 1])))
		check(CityMap.hilly and top > 5.0, "%s: straight from the garage, the town still has its hills (%d m)" % [CityMap.city, top])
		check(step < 1.6, "%s: no step in the road from the start to the finish (%.2f m in 4 m at most)" % [CityMap.city, step])
		r.free()
		r = null


## The slipstream reaches further, and pulls harder, the easier it is. For you: the others always get the same.
func slipstream() -> void:
	var got := []
	for k in 3:
		Game.difficulty = k
		if r: r.free()
		boot()
		var far := 0.0
		for gap in [2.2, 2.6, 3.5, 3.9, 5.8, 6.2]:
			put(Vector2(-134, -1100), Vector2.DOWN, 3, 11.0)
			var o := dummy(p.pos + Vector2(0, Bike.LENGTH + gap), 11.0)
			await get_tree().physics_frame
			if p.drafting == o: far = gap
			r.bikes.erase(o)
			o.queue_free()
		got.append([far, r.rules.pull])
		var a := dummy(Vector2(-134, -900), 11.0)
		a.ai = Rival.new(1.0, 0.0, 0.0)
		check(a._rule("draft", Bike.DRAFT_GAP) == Bike.DRAFT_GAP and a._rule("pull", Bike.DRAFT_TOP) == Bike.DRAFT_TOP, "%s: a rival's slipstream is always the same" % Game.DIFFICULTY[k][0])
	check(got == [[5.8, 0.20], [3.5, 0.17], [2.2, 0.14]], "yours reaches 6, 3.7 and 2.4 m, for 20, 17 and 14%%: %s" % [got])


## Hold it, or press it on and off.
func tuck() -> void:
	boot()
	axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
	for toggle in [false, true]:
		Game.aero_toggle = toggle
		p.aero = false
		put(Vector2(-134, -1100), Vector2.DOWN, 3, 11.0)
		hold(KEY_SHIFT, true)
		await ticks(40)
		check(p.tuck > 0.9, "%s: down on the bars" % ("toggle" if toggle else "hold"))
		hold(KEY_SHIFT, false)
		await ticks(40)
		check((p.tuck > 0.9) == toggle, "  let go: %s" % ("still down" if toggle else "up again"))
		if toggle:
			hold(KEY_SHIFT, true)
			await ticks(40)
			hold(KEY_SHIFT, false)
			check(p.tuck < 0.1, "  press again: up")
			hold(KEY_SHIFT, true)
			await ticks(2)
			hold(KEY_SHIFT, false)
			p.crash("WALL", Vector2.UP, 3.0)
			check(not p.aero, "  a crash sits you up for good")
	Game.save_settings()
	Game.aero_toggle = false
	Game.load_settings()
	check(Game.aero_toggle, "and it is remembered")
	Game.aero_toggle = false
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)


## Every ring has its own country: 46T steep hills, 48T rolling ones, 53T the flat. Ridden, not calculated.
func gears() -> void:
	var v := {}
	for ring in 3:
		for hill in ["flat", "rolling", "up", "down"]:
			Game.loadout.CRANKS = ring
			Game.level = CityMap.LEVELS.find({"flat": "austin", "rolling": "tucson"}.get(hill, "sf"))
			if r: r.free()
			boot()
			axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
			if hill == "flat": put(Vector2(-134, -1100), Vector2.DOWN, 3, 11.0)
			elif hill == "rolling":
				var at := CityMap.line_point(CityMap.gate_line_s - 700.0)
				put(at[0], at[1], CityMap.FINISH, 11.0)
				p.ai = Rival.new(1.0, 0.0, 0.0)
				p.ai.upright = true
			else: put(Vector2(-484, -448 if hill == "up" else -290), Vector2.DOWN, 4, 11.0)
			var last := 0.0
			for i in 330:
				await get_tree().physics_frame
				if hill == "flat" or (hill == "rolling" and absf(p._slope - Bike.ROLLING) < 0.01): last = p.speed()
				elif hill != "rolling" and absf(p._slope) > (0.17 if hill == "up" else 0.11): last = p.speed()
			v[[ring, hill]] = last
	for hill in ["flat", "rolling", "up", "down"]: print("  %-8s 46T %.1f, 48T %.1f, 53T %.1f mph" % [hill, v[[0, hill]] * 2.237, v[[1, hill]] * 2.237, v[[2, hill]] * 2.237])
	check(v[[0, "up"]] > v[[1, "up"]] * 1.05 and v[[1, "up"]] > v[[2, "up"]] * 1.02, "steep: 46T, then 48T, then 53T")
	check(v[[1, "rolling"]] > v[[0, "rolling"]] and v[[1, "rolling"]] > v[[2, "rolling"]] * 1.02, "rolling: 48T")
	for hill in ["flat", "down"]: check(v[[2, hill]] > v[[1, hill]] * 1.02 and v[[1, hill]] > v[[0, hill]] * 1.01, "%s: 53T, then 48T, then 46T" % hill)
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)


## Leaning hard near top speed: it runs wide, then it wobbles, then it goes. A skid is the way round. Riding straight costs nothing, tucked or not.
func slideout() -> void:
	var rides := {"starter": {"FRAME": 0, "RIMS": 0, "BARS": 0, "CRANKS": 0}, "middle": {"FRAME": 1, "RIMS": 1, "BARS": 0, "CRANKS": 2}, "fastest": {"FRAME": 2, "RIMS": 2, "BARS": 2, "CRANKS": 2}}
	var go := func(v: float, turn: float, skid: float, flat: bool, most: int) -> Dictionary:      # seconds to a fall (or INF), to the first real wobble, to a quarter turn, and how wide that was
		put(Vector2(0, -600), Vector2.DOWN, 3, v)
		p.balance = 100.0
		p.strain = 0.0
		p.invuln = 0.0
		p.hp = 100.0
		p.steer = turn
		axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)
		axis(JOY_AXIS_TRIGGER_LEFT, skid)
		axis(JOY_AXIS_LEFT_X, turn)
		hold(KEY_SHIFT, flat)
		var out := {"fall": INF, "wobble": INF, "quarter": INF, "wide": INF, "v": 0.0}
		var from := p.pos
		for i in most:
			await get_tree().physics_frame
			if p.state == Bike.S.DOWN:
				out.fall = i / 60.0
				break
			if p.loose() > 0.05 and out.wobble == INF: out.wobble = i / 60.0
			if out.quarter == INF and absf(p.vel.x) > absf(p.vel.y) * 12.0:
				out.quarter = i / 60.0
				out.wide = absf(p.pos.y - from.y)
				out.v = p.speed()
				if turn != 0.0 and most < 200: break
		axis(JOY_AXIS_TRIGGER_LEFT, 0.0)
		axis(JOY_AXIS_LEFT_X, 0.0)
		hold(KEY_SHIFT, false)
		await until(func() -> bool: return p.state == Bike.S.RIDE, 400)
		return out
	var got := {}
	for k in 3:
		Game.difficulty = k
		for id in rides:
			for part in rides[id]: Game.loadout[part] = rides[id][part]
			if r: r.free()
			boot()
			r.city.map._hash.clear()
			var top := p.top
			got[[k, id]] = [await go.call(top, 1.0, 0.0, false, 199), await go.call(top, 1.0, 1.0, false, 199), await go.call(top * 1.04, 0.0, 0.0, true, 1200), await go.call(top * 1.04, 1.0, 0.0, true, 199), await go.call(11.0, 1.0, 0.0, false, 199), await go.call(top, 0.5, 0.0, false, 199)]
			var g: Array = got[[k, id]]
			print("  %s %s, nerve %.2f, %.0f mph" % [Game.DIFFICULTY[k][0], id, p.nerve, top * 2.237])
			for j in 6: print("    %-14s fall %.1f s, wobble %.1f s, quarter turn %.1f s, %.1f m wide, out at %.0f mph" % [["full lock", "with a skid", "tucked", "tucked + lock", "at 25 mph", "half stick"][j], g[j].fall, g[j].wobble, g[j].quarter, g[j].wide, g[j].v * 2.237])
	for k in 3:
		var id: String = Game.DIFFICULTY[k][0]
		for ride in rides:
			var g: Array = got[[k, ride]]
			check(g[1].fall == INF and g[1].wide < 10.0 and g[1].wide < minf(99.0, g[0].wide) * 0.8, "%s, %s: a skid gets you round in %.1f m and never drops you" % [id, ride, g[1].wide])
			check(g[2].fall == INF and g[2].wobble == INF, "  tucked in a straight line it stays put")
			check(minf(99.0, g[3].wide) > minf(99.0, g[0].wide) * 1.2 or g[3].fall < INF, "  a tuck turns wider still")
			check(g[3].fall == INF or g[3].fall > minf(g[0].fall, 2.0) * 0.75, "  and costs no balance of its own")
			if k == 0: check(g.all(func(o: Dictionary) -> bool: return o.fall == INF), "  no way to fall")
		check(got[[k, "starter"]][0].fall == INF and got[[k, "starter"]][3].fall == INF and got[[k, "starter"]][0].wobble > got[[k, "starter"]][0].quarter, "%s: the starter bike takes a corner flat out" % id)
		if k == 0: continue
		var fast: Array = got[[k, "fastest"]]
		check(fast[0].fall > 1.0 and fast[0].fall < 2.2 and fast[0].wobble < fast[0].fall - 0.3, "  the fastest goes in %.1f s, after wobbling from %.1f" % [fast[0].fall, fast[0].wobble])
		if k == 1: check(fast[4].quarter < INF, "  but not from 25 mph")
		check(fast[5].fall == INF, "  nor with the stick halfway")
	check(got[[2, "fastest"]][0].fall < got[[1, "fastest"]][0].fall, "less time on HARD than on NORMAL")
	p.strain = 80.0
	await ticks(150)
	check(p.strain == 0.0, "sitting up settles it")


## Whatever is lying in the road has to be hopped over: bikes, and people.
func hops() -> void:
	var wave := func(hold: int) -> Dictionary:                     # one jump on the flat, with the button down for so many ticks
		put(Vector2(0, -600), Vector2.DOWN, 3, 12.0)
		p.balance = 100.0
		Input.action_press("hop")
		var out := {"high": 0.0, "long": 0, "h": p.heading, "shadow": 0.0, "nose": 0.0, "level": 0.0, "drop": 0.0}
		var last := 0.0
		for i in 40:
			if i == hold: Input.action_release("hop")
			await get_tree().physics_frame
			out.high = maxf(out.high, p.position.y - CityMap.height(p.pos))
			out.shadow = maxf(out.shadow, absf((p.transform * p._shadow.transform.origin).y - p._level - p._shadow_up) + absf((p.transform.basis * p._shadow.basis).y.y - 1.0))
			out.long += int(p.hop)
			out.drop = maxf(out.drop, last - p.air())
			last = p.air()
			if i == 1: out.first = p.air()
			out.nose = maxf(out.nose, absf(p.basis.z.y))
			if p.hop and p._top > 0.0 and p._hop_t > 0.2: out.level = maxf(out.level, absf(p.basis.z.y))
		return out
	for k in 3:
		Game.difficulty = k
		if r: r.free()
		boot()
		r.city.map._hash.clear()
		var id: String = Game.DIFFICULTY[k][0]
		var o: Bike = r._add_bike("LYING", Game.outfit())
		if k == 0:
			o.place_at(Vector2(200, -600), 0.0)
			var one: Dictionary = await wave.call(4)
			check(one.high < 0.45 and one.long in range(14, 18) and one.first > 0.05 and one.shadow < 0.01, "a tap leaves the ground at once, is %.2f m high and takes %.2f s, and the shadow stays down" % [one.high, one.long / 60.0])
			check(one.nose > 0.03 and one.nose < 0.12 and one.level < 0.005, "  the front wheel leads by %.0f degrees at most, and both land together" % rad_to_deg(asin(one.nose)))
			check(p.balance < 80.0 and p.balance > 60.0 and p.speed() > 9.0, "  it costs balance (%d left)" % p.balance)
			Input.action_press("hop")
			await ticks(2)
			Input.action_release("hop")
			while p.hop: await get_tree().physics_frame
			var low := INF
			var back := 0.0
			for i in 40:
				await get_tree().physics_frame
				var y: float = p.rig._shoulder(1).y
				if y < low: back = 0.0
				low = minf(low, y)
				back = maxf(back, y - low)
			check(back > 0.12 and back < 0.30, "  the legs take the landing, and push back up %.0f cm" % (back * 100.0))
			var got := []
			for t in range(1, 25): got.append(await wave.call(t))
			var highs := got.map(func(o_: Dictionary) -> float: return snappedf(o_.high, 0.01))
			var longs := got.map(func(o_: Dictionary) -> int: return o_.long)
			var rising := range(1, got.size()).all(func(n: int) -> bool: return highs[n] >= highs[n - 1] and longs[n] >= longs[n - 1] - 1)
			check(rising and highs[-1] == 0.8 and longs[-1] in range(35, 38) and highs[7] < 0.65 and longs[7] < 26 and got.all(func(o_: Dictionary) -> bool: return o_.drop < 0.15), "  the longer you hold on, the higher and longer: %s m, %s ticks" % [highs, longs])
			put(Vector2(0, -600), Vector2.DOWN, 3, 12.0)
			Input.action_press("hop")
			await ticks(2)
			Input.action_release("hop")
			while p._top == 0.0 or p._hop_t < p._top + p._fall - 0.05: await get_tree().physics_frame
			Input.action_press("hop")
			await ticks(2)
			Input.action_release("hop")
			await ticks(8)
			check(p.hop and p._hop_t < 0.2, "  pressed just before touching down, it goes up again")
			await ticks(40)
		var ride := func(v: float, early: float, across: bool, them := 0) -> Dictionary:      # early: seconds before we get there that we jump, or -1. them: 0 a bike, 1 a person
			var at := Vector2(0, -560)
			o.state = Bike.S.DOWN if them == 0 else Bike.S.GRID
			o.place_at(at if them == 0 else Vector2(200, -600), PI / 2 if across else 0.0)
			o.stage = -100.0
			o._tumble = 5.0
			r.crowd.peds.clear()
			if them == 1:
				at = r.crowd._blocks[0].get_center()
				var q := Crowd.Ped.new()
				q.pos = at
				q.state = Crowd.P.DOWN
				q.tip = 1.0
				q.clock = 1.0
				q.stay = 100.0
				r.crowd.peds.append(q)
			var start := at + Vector2(0, -(v * 1.0 + 1.3))
			p.state = Bike.S.RIDE
			p.hp = 100.0
			p.invuln = 0.0
			p.balance = 100.0
			p.crashes = 0
			p._under.clear()
			put(start, Vector2.DOWN, 3, v)
			axis(JOY_AXIS_TRIGGER_RIGHT, clampf(v / p.top, 0.0, 1.0))
			var slow := v
			for i in 100:
				p.vel = Vector2.DOWN * maxf(p.speed(), 0.0) if p.state == Bike.S.RIDE else p.vel
				if early >= 0.0 and i == int((1.0 - early) * 60.0): Input.action_press("hop")
				if early >= 0.0 and i == int((1.0 - early) * 60.0) + 6: Input.action_release("hop")      # a tap
				await get_tree().physics_frame
				slow = minf(slow, p.speed())
				if p.pos.y > at.y + 2.5 or p.crashes > 0: break
			axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
			Input.action_release("hop")
			return {"down": p.crashes > 0, "v": slow}
		for them in 2:
			var what := "a person" if them else "a bike"
			var hit: Dictionary = await ride.call(11.0, -1.0, false, them)
			if k == 0: check(not hit.down and hit.v < 8.5, "%s: %s in the road costs speed (%.1f of 11 m/s left), and does not put you down" % [id, what, hit.v])
			else: check(hit.down, "%s: riding into %s puts you down" % [id, what])
			var over: Dictionary = await ride.call(11.0, 0.12, false, them)
			check(not over.down and over.v > 9.5, "  a hop clears it")
			var slow_: Dictionary = await ride.call(3.0, -1.0, false, them)
			check(not slow_.down, "  and so does walking pace")
		if k == 1:
			var good := []
			for i in 13:
				var e := i * 0.05
				var a: Dictionary = await ride.call(12.0, e, true)
				if not a.down: good.append(e)
			check(good.size() >= 5, "  with a tap, you can jump anywhere from %.2f to %.2f s before it" % [good[0], good[-1]])
		p.state = Bike.S.RIDE                                      # and the other way round: somebody rides into yours
		o.is_player = false
		o.place_at(Vector2(0, -575), PI)
		o.state = Bike.S.RIDE
		o.vel = Vector2.DOWN * 11.0
		o.gate = 3
		p.crashes = 0
		put(Vector2(0, -562), Vector2.DOWN, 3)
		p.state = Bike.S.DOWN
		p.stage = -100.0
		p._tumble = 5.0
		var had := p.bars
		await until(func() -> bool: return o.crashes > 0, 150)
		check(o.crashes > 0 and p.bars - had == int(k == 1), "%s: a rival falls over your bike, %s" % [id, "and that is your takedown" if k == 1 else "for nothing"])
		o.crashes = 0
	put(Vector2(0, -600), Vector2.DOWN, 3, 11.0)
	p.state = Bike.S.RIDE
	p.pass_over(p, true, true)
	await ticks(2)
	check(p.state == Bike.S.RIDE, "what has only just gone down is in nobody's way yet")


## Drawn between physics steps on fast screens, in the first race and after a restart, without anybody streaking in from somewhere else.
func fluid() -> void:
	var main := _switch_on()
	await ticks(10)
	var town: City
	for go in 2:
		main.race(true)
		await until(func() -> bool: return main.screen is Race and not main._busy and main.screen.age > 1.0)
		check(main.get_children().all(func(n: Node) -> bool: return not n is Loading or n.is_queued_for_deletion()), "  the loading screen is gone")
		if go: check(main.screen.city == town and town.is_inside_tree(), "a restart keeps the city")
		town = main.screen.city
		check(not get_tree().paused and main.screen.cam.current, "  the race is on, seen from behind the player")
		await ticks(10)
		check(get_tree().physics_interpolation, "%s: smoothing is on" % ("after a restart" if go else "first race"))
		var q: Race = main.screen
		check(([q.cam, q.crowd, q.blood, q.city] + q.city.get_children()).all(func(n: Node) -> bool: return not n.is_physics_interpolated()), "  not for what moves every frame anyway, or not at all")
		check((q.bikes + q.traffic.cars).all(func(n: Node) -> bool: return n.is_physics_interpolated()), "  but for every rider and car")
		check(q.traffic.cars.all(func(c: Traffic.Car) -> bool: return Vector2(c.position.x, c.position.z).distance_to(c.pos) < 0.1), "  no car is drawn on its way in from nowhere")
	main.menu("garage")
	await ticks(5)
	check(not get_tree().physics_interpolation, "and it is off in the garage")
	main.free()
	get_tree().physics_interpolation = true
	r = Race.new()
	add_child(r)
	check(not get_tree().physics_interpolation, "and while a city is built, or its landmarks are drawn in the middle of the map (tests/shots.gd drawn)")


## Boats and trains go back and forth for ever: nothing they pass may be in the way.
func gliders() -> void:
	for n in Game.args.slice(1):
		if not n in CityMap.LEVELS: continue
		CityMap.load_level(CityMap.LEVELS.find(n))
		var c := City.new()
		add_child(c)
		c.build()
		var moving := c.get_children().filter(func(m: Node) -> bool: return m.has_meta("glide"))
		var still := c.find_children("*", "MeshInstance3D", true, false).filter(func(m: Node) -> bool: return not m in moving)
		check(not moving.is_empty(), "%s: %d boats, trains and cabins" % [n, moving.size()])
		for g: MeshInstance3D in moving:
			var ends: Array = g.get_meta("glide")
			var from := Transform3D(g.basis, ends[0])
			var way: Vector3 = g.basis.inverse() * (ends[1] - ends[0])
			var hull := g.mesh.get_aabb().grow(-0.4)
			hull = hull.intersection(AABB(Vector3(-500, maxf(0.6, -3.4 - ends[0].y), -500), Vector3.ONE * 1000))      # from just above the water, or the rail
			var hits := {}
			for m: MeshInstance3D in still:
				var here := from.affine_inverse() * m.global_transform
				if not _in_the_way(here * m.mesh.get_aabb(), hull, way): continue
				var f := here * m.mesh.get_faces()
				for i in range(0, f.size(), 3):
					var at := _touches(f[i], f[i + 1], f[i + 2], hull, way)
					if at != Vector3.INF: hits["%s %s" % [m.name, (from * at).snapped(Vector3.ONE * 10)]] = true
			check(hits.is_empty(), "%s: nothing in the way of the %s from %s to %s %s" % [n, g.name, ends[0], ends[1], hits.keys().slice(0, 12)])
		c.free()


## Where a box that slides along this way first meets a triangle, to within half a metre.
func _touches(a: Vector3, b: Vector3, d: Vector3, hull: AABB, way: Vector3) -> Vector3:
	var box := AABB(a, Vector3.ZERO).expand(b).expand(d)
	if not _in_the_way(box, hull, way): return Vector3.INF
	if box.get_longest_axis_size() < 0.5: return box.get_center()
	var ab := (a + b) * 0.5
	var bd := (b + d) * 0.5
	var da := (d + a) * 0.5
	for t: Array in [[a, ab, da], [ab, b, bd], [da, bd, d], [ab, bd, da]]:
		var at := _touches(t[0], t[1], t[2], hull, way)
		if at != Vector3.INF: return at
	return Vector3.INF


func _in_the_way(box: AABB, hull: AABB, way: Vector3) -> bool:
	var first := 0.0
	var last := 1.0
	for k in 3:
		var s := box.position[k] - hull.end[k]
		var e := box.end[k] - hull.position[k]
		if absf(way[k]) < 0.01:
			if s > 0.0 or e < 0.0: return false
			continue
		first = maxf(first, minf(s / way[k], e / way[k]))
		last = minf(last, maxf(s / way[k], e / way[k]))
	return first <= last


## A city built behind the loading screen, with pauses for the next picture, is the same as one built in one go.
func pieces() -> void:
	for n in Game.args.slice(1):
		if not n in CityMap.LEVELS: continue
		CityMap.load_level(CityMap.LEVELS.find(n))
		var made := []
		for breathe: Callable in [Callable(), func() -> void: await get_tree().process_frame]:
			var c := City.new()
			add_child(c)
			var from := Engine.get_process_frames()
			await c.build(breathe)
			var corners := 0
			for m in c.find_children("*", "MeshInstance3D", true, false): for k in m.mesh.get_surface_count(): corners += m.mesh.surface_get_array_len(k)
			made.append([c.get_child_count(), corners, c.rng.state])
			check((Engine.get_process_frames() > from) == breathe.is_valid(), "%s: built %s" % [n, "with pauses" if breathe.is_valid() else "in one go"])
			c.free()
		check(made[0] == made[1], "%s: the same city either way: %d pieces, %d corners" % [n, made[0][0], made[0][1]])


## No frame runs into the front tyre.
func tubes() -> void:
	const TYRE := 0.3395
	for i in Game.PARTS.FRAME.size():
		var b := BikeVisual.new()
		add_child(b)
		b.setup({"FRAME": i, "BARS": 0, "RIMS": 0, "CRANKS": 0, "TIRES": 0})
		b.pose(0, 0)
		var axle := b.wheel_f.global_position
		var least := INF
		for mi: MeshInstance3D in [b.frame] + b.frame.find_children("*", "MeshInstance3D", true, false):
			if mi == b.fork or b.fork.is_ancestor_of(mi) or b.steer_node.is_ancestor_of(mi): continue
			var f := mi.mesh.get_faces()
			for k in range(0, f.size(), 3):
				for u in 13:
					for v in 13 - u:
						var p := mi.global_transform * (f[k] + (f[k + 1] - f[k]) * u / 12.0 + (f[k + 2] - f[k]) * v / 12.0) - axle
						if absf(p.x) < 0.0135: least = minf(least, Vector2(p.y, p.z).length())
		check(least - TYRE > 0.010 and least < 1.0, "%s: %.1f cm between the frame and the front tyre" % [Game.PARTS.FRAME[i][0], (least - TYRE) * 100.0])
		b.free()


## Everybody who might turn up, in one piece each: nothing gets lost on the way, every corner hangs on its own bone, and the pictures fit on one pile.
func welded() -> void:
	var pieces := func(root: Node) -> Array: return root.find_children("*", "MeshInstance3D", true, false)
	var corners := func(all: Array) -> int:
		var n := 0
		for m: MeshInstance3D in all: if m.mesh: for k in m.mesh.get_surface_count(): n += m.mesh.surface_get_array_len(k)
		return n
	var loose := {}
	var lost := []
	var astray := []
	for k in Rival.ROSTER.size():
		var b := BikeVisual.new()
		var r := RiderRig.new()
		add_child(b)
		add_child(r)
		var fit := Rival.outfit(k, Rival.DYES[k % Rival.DYES.size()])
		b.setup(fit)
		r.setup(fit)
		for root: Node3D in [b, r]:
			var before: int = corners.call(pieces.call(root))
			var bones: Array[Node3D] = root.bones()
			if bones.size() >= Weld.MOST: astray.append("%s has too many bones" % Rival.ROSTER[k][0])
			b.pose(0.2, 0.0)
			r.ride(b, 0.5, 0.3)
			var spot := func(m: MeshInstance3D) -> Vector3: return root.global_transform.affine_inverse() * m.global_transform * m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX][0]
			var first: MeshInstance3D = pieces.call(root).filter(func(m: MeshInstance3D) -> bool: return m.is_visible_in_tree() and Weld._fits(m))[-1]
			var at: Vector3 = spot.call(first)
			var w := Weld.of(root, bones)
			if corners.call(pieces.call(root)) != before: lost.append(Rival.ROSTER[k][0])
			for m: MeshInstance3D in pieces.call(root): if m != w and m.mesh: loose[m.name] = true
			var arr := w.mesh.surface_get_arrays(0)
			var close := INF
			for i in arr[Mesh.ARRAY_VERTEX].size():
				var row := int(arr[Mesh.ARRAY_CUSTOM0][i * 4]) * 3
				var v: Vector3 = arr[Mesh.ARRAY_VERTEX][i]
				var c := [w._is[row], w._is[row + 1], w._is[row + 2]]
				close = minf(close, at.distance_to(Vector3(c[0].x, c[0].y, c[0].z) * v.x + Vector3(c[1].x, c[1].y, c[1].z) * v.y + Vector3(c[2].x, c[2].y, c[2].z) * v.z + Vector3(c[0].w, c[1].w, c[2].w)))
			if close > 0.001: astray.append("%s, %s" % [Rival.ROSTER[k][0], first.name])
		b.free()
		r.free()
	check(lost.is_empty(), "%d riders and their bikes in one piece, not a corner missing %s" % [Rival.ROSTER.size(), lost])
	check(astray.is_empty(), "  and everything where it was %s" % [astray])
	check(loose.keys().all(func(id: String) -> bool: return id.begins_with("Frame") or id.begins_with("Fork")), "  only the frames with the biggest pictures are drawn apart: %s" % [loose.keys()])
	var riders := Weld._layers.duplicate()
	var most := 0
	for l in CityMap.LEVELS.size():
		CityMap.load_level(l)
		Weld.forget()
		Traffic.stock()
		most = maxi(most, riders.merged(Weld._layers).size())
	CityMap.load_level(0)
	check(most < 256, "%d pictures on everybody and every car of a city: any graphics card takes 256" % most)


## Nothing is fetched from disk to dress a car once the race is on: that is a hitch.
func stocked() -> void:
	for n in Game.args.slice(1):
		if not n in CityMap.LEVELS: continue
		Psx._mats.clear()
		CityMap.load_level(CityMap.LEVELS.find(n))
		Traffic.stock()
		var ready := Psx._mats.size() + Weld._layers.size() + Weld._fleet.size()
		var loose := {}
		for k in 1500:
			var car := Traffic.dressed(Traffic.MIX[k % Traffic.MIX.size()], -1, true)
			if car.mesh.get_surface_count() > 1: loose[car.name] = true
			car.free()
		check(loose.is_empty(), "%s: every car is drawn in one go %s" % [n, loose.keys()])
		var now := Psx._mats.size() + Weld._layers.size() + Weld._fleet.size()
		check(now == ready, "%s: %d looks ready before the start, %d more turned up later" % [n, ready, now - ready])


## Every vehicle of every city, in every state it can be in, has all of its pictures; and the washed and the wrecked are the few.
## No picture hangs next to itself: posters, letters, tags, shutters, murals, whole house ends and adverts, on every wall of every city.
func pictures() -> void:
	var used := {}
	for l in CityMap.LEVELS.size():
		CityMap.load_level(l)
		var c := City.new()
		add_child(c)
		c.build()
		var twins := []
		var count := 0
		for kind: String in c.hung:
			var up: Array = c.hung[kind]
			count += up.size()
			for one: Array in up:
				used["%s_%d" % [kind, one[0]]] = true
				var next := INF
				var twin := INF
				for other: Array in up:
					if is_same(one, other): continue
					var d: float = one[1].distance_to(other[1])
					next = minf(next, d)
					if other[0] == one[0]: twin = minf(twin, d)
				if twin < {"gable": 200.0, "lane": 40.0}.get(kind, 50.0) or (twin <= next and twin < 150.0): twins.append("%s_%d, %d m" % [kind, one[0], int(twin)])
		check(twins.is_empty(), "%s: %d pictures, none next to itself or within 50 m of itself (a whole house end 200, a wall in the lane 40) %s" % [CityMap.LEVELS[l], count, twins.slice(0, 5)])
		c.free()
	var missing := []
	for kind: String in ["mural", "gable", "lane"]: for i in {"mural": 72, "gable": 34, "lane": 14}[kind]:
		if not used.has("%s_%d" % [kind, i]): missing.append("%s_%d" % [kind, i])
	for kind: String in City.SHEET: for i: int in City.SHEET[kind][1]:
		if not used.has("%s_%d" % [kind, i]): missing.append("%s_%d" % [kind, i])
	check(missing.is_empty(), "every picture hangs somewhere %s" % [missing])
	CityMap.load_level(0)


func states() -> void:
	var gone := {}
	for l in CityMap.LEVELS.size():
		CityMap.load_level(l)
		for kind in Traffic.KINDS: for how in Traffic.STATE.size(): for again in 8:
			var car := Traffic.dressed(kind, how)
			for m: MeshInstance3D in [car] + car.find_children("*", "MeshInstance3D", true, false): for i in m.mesh.get_surface_count():
				var skin: ShaderMaterial = m.get_surface_override_material(i)
				if skin.get_shader_parameter("tex") == null: gone["%s %s: %s" % [CityMap.LEVELS[l], kind, m.mesh.surface_get_material(i).resource_name]] = true
			car.free()
	check(gone.is_empty(), "every car has its paint, glass and wheels %s" % [gone.keys()])
	CityMap.load_level(0)
	var seen := {}
	for k in 2000:
		var car := Traffic.dressed("Sedan")
		for i in car.mesh.get_surface_count():
			if car.mesh.surface_get_material(i).resource_name != "carpaint": continue
			var id: String = car.get_surface_override_material(i).get_shader_parameter("tex").resource_path.get_file()
			seen[id] = seen.get(id, 0) + 1
		car.free()
	var clean: int = seen.get("carpaint_new.png", 0)
	var rough: int = seen.get("carpaint_old.png", 0) + seen.get("carpaint_old_b.png", 0)
	check(absi(clean - 400) < 90 and absi(rough - 400) < 90, "one in five just washed (%d of 2000), one in five a wreck (%d), the rest in between" % [clean, rough])
	var smoky := func(kind: String, how: int) -> int:
		var n := 0
		for k in 200:
			var car := Traffic.dressed(kind, how)
			n += car.find_children("*", "CPUParticles3D", true, false).size()
			car.free()
		return n
	check(smoky.call("Sedan", 0) == 0 and smoky.call("Sedan", 3) == 200 and smoky.call("Sedan", 4) == 200, "every clunker smokes, nothing just washed does")
	check(absi(smoky.call("Sedan", 1) - 70) < 35, "and some of the cars in between")
	var steel := []
	for l in CityMap.LEVELS.size():
		CityMap.load_level(l)
		var n := 0
		for k in 60:
			var car := Traffic.dressed("Pickup")
			n += int(range(car.mesh.get_surface_count()).any(func(i: int) -> bool: return car.mesh.surface_get_material(i).resource_name == "steel"))
			car.free()
		if n > 0: steel.append(CityMap.LEVELS[l])
	CityMap.load_level(0)
	check(steel == ["austin", "tucson", "sf", "la"], "the steel truck lives in %s" % [steel])
	var told := 0
	for k in 60:
		var car := Traffic.dressed("Pickup", -1, true)
		told += int(car.has_meta("steel"))
		car.free()
	check(told > 5 and told < 40, "%d of 60 pickups in Austin are one, and its driver knows" % told)
	check(smoky.call("Robotaxi", 4) == 0 and smoky.call("Bus", 4) == 0, "robot cabs and buses do not")


## Who you meet depends on the city, but not how hard it is to get past them: they walk, jump clear and stare at phones about as much everywhere.
func trophies() -> void:
	Save.open(1)
	var pairs := [[3, 3], [1, 1], [2, 1], [7, 1], [0, 1]]
	Game.level = 4
	for p in pairs:
		Save.raced(p[0], 100.0)
		check(Save.trophy(4) == p[1] and Save.read(1).trophies == {"seattle": p[1]}, "place %d in Seattle: the best one stays (%d)" % [p[0], Save.trophy(4)])
	Save.slot = 0
	check(Save.trophy(4) == 0, "nothing on the shelf without a slot")
	Save.open(1)
	Save.mine.erase("trophies")                                 # a file from before there were any
	Save.mine.log.append({"city": "rome", "place": 2, "time": 90.0, "won": 50})
	var f := FileAccess.open(Save.path(1), FileAccess.WRITE)
	f.store_string(JSON.stringify(Save.mine))
	f.close()
	check(Save.read(1).trophies == {"seattle": 1, "rome": 2}, "older saves get the trophies they won: %s" % Save.read(1).trophies)
	Save.open(1)
	Cup.pick("")                                               # a one-off race in Seattle, not the next city of a cup
	var m := Menu.new()
	add_child(m)
	m.page = "garage"
	await ticks(3)
	check(m.trophies.keys() == [4, 23] and m.trophies[4].position == Menu.WON and m.trophies[23].position.x < Menu.SHELF.x + 0.9 and m.trophies[23].position.y < 0.3, "Seattle's is on the desk, Rome's at the end of the bottom plank")
	m._travel(23)
	check(m.trophies[23].position == Menu.WON and m.trophies[4].position.y > 1.4, "  and the other way round")
	m.free()
	check(Trophy.CITIES.keys() == Array(CityMap.LEVELS), "every city has one of its own")
	var wide := []
	var high := []
	var long := []
	for i in CityMap.LEVELS.size():
		var last := 9.0
		for place in [1, 2, 3]:
			var it := Trophy.make(place, i)
			var box := AABB()
			for part in it.get_children(): if part is MeshInstance3D: box = box.merge(part.transform * part.get_aabb())
			if box.size.x * 0.86 > 0.212 or box.end.y * 0.86 > 0.56 or box.position.y < -0.001: wide.append("%s %d: %s" % [CityMap.LEVELS[i], place, box.size])
			if it.get_meta("tall") >= last: high.append(CityMap.LEVELS[i])
			last = it.get_meta("tall")
			it.free()
		if PixelUI.width(Trophy.says(i), 1, "accent") > 244: long.append(Trophy.says(i))
	check(wide.is_empty(), "each fits its place on the shelf: %s" % [wide])
	check(high.is_empty(), "the better the place, the taller: %s" % [high])
	check(long.is_empty(), "what it says fits under it: %s" % [long])
	for place in [1, 2, 3, 4, 0]:
		boot(false, true)
		r.countdown = 0.0
		if place > 0: r.player.place = place
		_silence()
		r._finish_race()
		check(is_inf(r.results_at()) == (place in [1, 2, 3]), "place %d: %s" % [place, "a trophy, for as long as you like" if place in [1, 2, 3] else "straight to the results"])
		while r.over_time < r.prize_at() + 0.3: await get_tree().physics_frame
		check(_playing("trophy") == (place in [1, 2, 3]) and (r.hud.ui.prize != null) == (place in [1, 2, 3]), "  heard and seen, or not")
		if place == 1:
			while r.over_time < r.prize_at() + 12.0: await get_tree().physics_frame
			check(is_inf(r.results_at()) and not r.paying(), "  twelve seconds later it is still there, and the music is back")
		elif place == 2:
			while r.over_time < r.prize_at() + 0.6: await get_tree().physics_frame
			await key("accept")
			check(is_instance_valid(r) and r.over_time >= r.results_at() and r.over_time < r.results_at() + 0.3, "  a button: on to the results, and no further")
		r.free()
	Save.erase(1)

## Everything you can hear in a race is in memory before it starts: reading it then costs a hitch.
func sounds() -> void:
	check(not Game.fetching() and Game._kept.is_empty(), "nothing is fetched until somebody asks")
	Game.fetch()
	Game.fetch()
	while Game.fetching(): OS.delay_msec(5)      # by the clock: frames here are quicker than any disk
	boot(false, true)
	var cold := []
	var n := 0
	for group in Voices.lines:
		if not Voices.lines[group] is Dictionary: continue      # a remark in the file
		for i in Voices.lines[group].lines.size():
			n += 1
			if not ResourceLoader.has_cached(Voices.path(group, i)): cold.append(Voices.path(group, i))
	for id in ["beep", "go", "whoosh", "clang", "grunt", "crash", "munch", "checkpoint", "horn", "bark", "skid", "wind", "chain", "trophy", "paid", "count"]:
		if not ResourceLoader.has_cached("res://assets/audio/%s.wav" % id): cold.append(id)
	check(n > 500 and cold.is_empty(), "%d voice lines and the sounds of a race are in memory, missing: %s" % [n, cold])
	var mb := 0.0
	for a: AudioStreamWAV in Game._kept: mb += a.data.size() / 1048576.0
	check(mb < 12.0, "they take %.1f MB" % mb)
	check(not range(1, 39).any(func(k: int) -> bool: return ResourceLoader.has_cached("res://assets/audio/race_%d.wav" % k) and k != Game.song + 1), "the songs still come one at a time")

## The replay shows the race that was ridden, and changes nothing about how it ended.
func replay() -> void:
	Save.open(1)
	boot(false, true)
	var log_ := {}
	var see := func() -> void:
		if r.tape.full or r.tape._ticks % 2 == 0: return
		var cars := {}
		for c in r.traffic.cars: cars[c] = c.transform
		log_[r.tape.last()] = [r.bikes.map(func(b: Bike) -> Transform3D: return b.transform), r.bikes.map(func(b: Bike) -> Transform3D: return b.rig.transform), p._welds[1]._is.duplicate(), cars, r.crowd.peds.map(func(q: Crowd.Ped) -> Vector2: return q.pos), p.state]
	for i in 60 * 22:
		await get_tree().physics_frame
		see.call()
	p.crash("CAR", Vector2(1, 0), 6.0)
	for i in 60 * 7:
		await get_tree().physics_frame
		see.call()
	check(p.crashes >= 1 and r.tape._cars.size() > r.traffic.cars.size(), "%d cars have come by, %d are still here" % [r.tape._cars.size(), r.traffic.cars.size()])
	p.place_at(CityMap.ROUTE[-1] - CityMap.leg_dir(CityMap.FINISH) * 30.0, atan2(-CityMap.leg_dir(CityMap.FINISH).x, -CityMap.leg_dir(CityMap.FINISH).y))
	p.gate = CityMap.FINISH
	p.state = Bike.S.RIDE
	while not r.tape.full:
		await get_tree().physics_frame
		see.call()
	check(r.over and p.place == 1, "over the line")
	r.seen_it()                          # the trophy is in the way of the results
	await ticks(90)
	var heard: int = r.tape._notes.size()
	var money: int = Save.mine.money
	var was := [r.over_time, r.time, r.standings().map(func(b: Bike) -> String: return b.racer), p.pos, p.state, r.bikes[3].pos, r.traffic.cars.size(), r.crowd.peds.size(), r.tape.last()]
	print("  %d pictures, %d notes, %d people" % [r.tape.last(), heard, r.tape._people.size()])
	await key("spin")
	check(r.watching() and not r.over, "V: the replay")
	var off := [0.0, 0.0, 0.0, 0.0, 0, 0.0]
	var seen := 0
	var shots := {}
	var down := [0, 0, 0]                # pictures of you on the ground, those with you in them, and those from the camera put there for it
	var strays := 0
	while r.watching():
		await get_tree().process_frame
		if not r.watching(): break
		var t := r.tape
		shots[t.shot] = true
		if p.state in [Bike.S.DOWN, Bike.S.GETUP]:
			down[0] += 1
			down[1] += int(t.who == p)
			down[2] += int(t.who == p and t.shot == "fall")
		if absf(t.at - t._n) > 0.01 or not log_.has(roundi(t.at)): continue
		var l: Array = log_[roundi(t.at)]
		seen += 1
		for i in r.bikes.size():
			off[0] = maxf(off[0], r.bikes[i].position.distance_to(l[0][i].origin))
			off[1] = maxf(off[1], r.bikes[i].rig.position.distance_to(l[1][i].origin))
		for k in Weld.MOST * 3:
			var j := k - k % 3                                  # what is only there from the next picture on is shown at once
			if (l[2][j] == Vector4.ZERO) == (p._welds[1]._was[j] == Vector4.ZERO): off[2] = maxf(off[2], (p._welds[1]._was[k].lerp(p._welds[1]._is[k], t.at - t._n) - l[2][k]).length())
		for c: Traffic.Car in l[3]: off[3] = maxf(off[3], c.position.distance_to(l[3][c].origin) if c.is_inside_tree() else 99.0)
		strays += absi(t._driving.size() - l[3].size())
		if t._n % 2 == 0:               # they are written down half as often
			off[4] = maxi(off[4], absi(r.crowd.peds.size() - l[4].size()))
			for at: Vector2 in l[4]: off[5] = maxf(off[5], r.crowd.peds.map(func(q: Crowd.Ped) -> float: return q.pos.distance_to(at)).min())
	check(seen > 800, "%d pictures compared" % seen)
	check(off[0] < 0.01 and off[1] < 0.01 and off[2] < 0.01, "everybody rides where they rode: off by %.3f m, riders %.3f m, joints %.3f" % off.slice(0, 3))
	check(off[3] < 0.01 and strays == 0, "so does the traffic: %.3f m, %d too many or too few" % [off[3], strays])
	check(off[4] == 0 and off[5] < 0.01, "and the people: %d more or fewer, %.3f m" % off.slice(4))
	check(down[0] > 20 and down[1] == down[0] and down[2] > down[0] * 0.8, "your fall is in it, in full view: %d pictures of you on the ground, you are in %d, %d from the camera at the roadside" % down)
	check(r.tape._said == heard and shots.has("fall") and shots.has("skid") and shots.size() > 4 and not shots.has("chase"), "all %d sounds and messages, shots: %s" % [heard, " ".join(shots.keys())])
	var seen_ := {}
	for c in r.tape._cuts: seen_[c[3]] = seen_.get(c[3], 0) + 1
	check(r.tape.camera() == "RACE DIRECTOR" and seen_.size() > 1 and seen_.get(0, 0) * 4 > r.tape._cuts.size(), "the director shows you and others: %s of %d" % [seen_, r.tape._cuts.size()])
	var is_ := [r.over_time, r.time, r.standings().map(func(b: Bike) -> String: return b.racer), p.pos, p.state, r.bikes[3].pos, r.traffic.cars.size(), r.crowd.peds.size(), r.tape.last()]
	check(is_[0] - was[0] < 0.3 and is_[1] - was[1] < 0.3 and is_[2] == was[2] and is_[3].distance_to(was[3]) < 0.3 and is_[4] == was[4] and is_[5].distance_to(was[5]) < 6.0 and absi(is_[6] - was[6]) < 6 and absi(is_[7] - was[7]) < 12 and is_[8] == was[8], "back to the same results: %s" % [is_.slice(0, 2)])
	check(Save.mine.money == money, "and nothing paid twice")
	await ticks(10)
	var c0: Array = r.traffic.cars.map(func(c: Traffic.Car) -> bool: return c.is_inside_tree())
	check(not false in c0 and p._welds[1]._was.size() == Weld.MOST * 3, "the street goes on")
	await key("spin")
	check(r.watching() and r.tape.at < 5.0, "again, from the start")
	var by_grid := r.bikes.slice(1)
	by_grid.sort_custom(func(a: Bike, b: Bike) -> bool: return r.tape._riders[r.bikes.find(a)].gone[0] > r.tape._riders[r.bikes.find(b)].gone[0])
	var wants: Array = ["YOU"] + by_grid.map(func(b: Bike) -> String: return b.racer) + Replay.ANGLES.map(func(a: Array) -> String: return a[0]) + ["RACE DIRECTOR"]
	for i in wants.size():
		await key("spin" if i % 2 else "menu_down")
		await ticks(3)
		var whom: Bike = by_grid[i - 1] if i > 0 and i < 10 else (p if i < wants.size() - 1 else r.tape.who)
		check(r.tape.camera() == wants[i] and r.tape.who == whom and r.cam.position.distance_to(whom.position) < 60.0, "camera %s, %.1f m away" % [r.tape.camera(), r.cam.position.distance_to(whom.position)])
	await key("menu_up")
	check(r.tape.camera() == wants[-2], "and one back")
	await key("menu_down")
	var before := r.tape.at
	await key("opt_next")
	check(r.tape.at - before > 290.0 and r.tape.at - before < 330.0, "ten seconds on")
	await key("opt_next")
	before = r.tape.at
	var stood: Vector3 = p.position
	await ticks(120)
	await key("opt_prev")
	check(before - r.tape.at > 150.0 and before - r.tape.at < 260.0, "ten seconds back")
	while r.tape.at < before: await get_tree().process_frame
	check(p.position.distance_to(stood) < 1.0, "and everybody rides there again: off by %.2f m" % p.position.distance_to(stood))
	await key("go")
	check(r.tape.at < 5.0 and r.watching(), "from the top")
	var playing: String = r.hud.now_playing
	await key("menu_right")
	check(r.hud.now_playing != playing, "another song")
	await key("menu_left")
	check(r.tape.bare, "without the text")
	await key("menu_left")
	check(not r.tape.bare, "and with it")
	await key("back")
	check(not r.watching() and is_instance_valid(r) and r.over_time > r.results_at(), "out, and the results are still there")
	r.free()
	check(Game.tape == null, "gone with the race")
	boot(false, true)
	await until(func() -> bool: return r.time > 6.0)
	r.tape.full = true
	var bytes := OS.get_static_memory_usage()
	var t0 := Time.get_ticks_usec()
	for i in 1800: r.tape._take()                              # a minute of it
	var each := (Time.get_ticks_usec() - t0) / 1800.0
	var mb := (OS.get_static_memory_usage() - bytes) / 1048576.0
	print("  %.0f us a picture, every other step; %.0f MB a minute, with nobody moving" % [each, mb])
	check(each < 1500.0, "writing it down takes next to no time")
	r.over = true
	r.over_time = 99.0
	r.tape.start()
	t0 = Time.get_ticks_usec()
	for i in 600: r.tape.play(1.0 / 120.0)
	each = (Time.get_ticks_usec() - t0) / 600.0
	check(each < 4000.0, "playing it back: %.1f ms a frame" % [each / 1000.0])
	r.free()
	Save.erase(1)

func folk() -> void:
	var mean := func(who: Array, what: int) -> float: return who.reduce(func(sum: float, k: int) -> float: return sum + Crowd.KINDS[k][what], 0.0) / who.size()
	var even := range(Crowd.KINDS.size())
	var names := Crowd.KINDS.map(func(k: Array) -> String: return k[0])
	for l in CityMap.LEVELS.size():
		CityMap.load_level(l)
		check(CityMap.opt("FOLK", {}).keys().all(func(k: String) -> bool: return k in names), CityMap.LEVELS[l] + " knows its people")
		var here := Crowd.folk()
		var off: Array = [2, 3, 4].map(func(what: int) -> float: return mean.call(here, what) / mean.call(even, what) - 1.0)
		check(off.all(func(d: float) -> bool: return absf(d) < 0.1), "  pace %+.0f%%, jumps %+.0f%%, phones %+.0f%%" % off.map(func(d: float) -> float: return d * 100.0))
	Crowd._build_meshes()
	check(Crowd._meshes.all(func(m: Array) -> bool: return m[0].size() == 3), "everybody has something for any day, for the heat and for the cold")
	check(Crowd.LOOKS.hot[2] == 0 and Crowd.LOOKS.cold[1] == 0, "no coats in the heat, no bare arms in the snow")

## The rules of a cup, on paper.
func cup() -> void:
	var all := []
	for id in Cup.IDS: all.append_array(Cup.ALL[id].CITIES)
	check(all.size() == 24 and CityMap.LEVELS.all(func(c: String) -> bool: return all.count(c) == 1), "every city is in one cup")
	Save.open(1)
	check(Cup.now() == "flat" and Cup.IDS.map(Cup.is_open) == [true, false, false, false], "somebody new starts in FLAT BROKE, and nothing else is open")
	check(Cup.city_open("nyc") and not Cup.city_open("tokyo"), "  its cities are, for one-off races too")
	for id in Cup.IDS:
		for k in 12:
			Cup.drop(id)
			Cup.enter(id)
			var f := Cup.field(id)
			var home: bool = Cup.ALL[id].CITIES.all(func(c: String) -> bool: return Rival.from(c) in f)
			if not (f.size() == 9 and home and Rival.mixed(f)): check(false, "%s: the field is off %s" % [id, f])
	check(true, "all four: the six locals and three guests, a good mix every time")
	Cup.drop("flat")
	Cup.enter("flat")
	var they: Array = Save.mine.career.runs.flat.field.duplicate()
	var at := func(place_: int, first: Array) -> Array:             # you in this place, these in front of the others
		var o: Array = first + Save.mine.career.runs[Cup.now()].field.filter(func(w: String) -> bool: return not w in first)
		o.insert(place_ - 1, Cup.YOU)
		return o
	var foe: String = they[0]
	Cup.record("flat", at.call(1, []))
	Cup.record("flat", at.call(2, [foe]))
	var t := Cup.table("flat")
	check(t[0][0] == foe and t[1][0] == Cup.YOU and t[0][1] == t[1][1], "a win each and a second each: whoever won last")
	Cup.record("flat", at.call(4, [they[1], foe]))
	t = Cup.table("flat")
	check(t[0][0] == foe and t[1][0] == Cup.YOU and t[2][0] == they[1], "three with one win each: whoever has more behind it")
	check(t[0][3] == 11 and t[1][3] == 8 and t[2][3] == 7 and Cup.points("flat") == 8, "  11, 8 and 7 points: 5 for a win, 3 for second, 1 for third and nothing for fourth")
	check(Cup.done("flat") == 3 and Cup.city("flat") == "nyc" and Cup.place("flat", 2) == 4 and Cup.place("flat", 3) == 0, "three down, NYC is next")
	var run: Dictionary = Save.mine.career.runs.flat
	var real: Array = run.results
	var rest := they.slice(2)
	run.results = [[Cup.YOU, they[1], they[0]] + rest, rest + [they[0], they[1], Cup.YOU], [they[1], they[0], rest[0], Cup.YOU] + rest.slice(1), rest.slice(1) + [they[0], rest[0], they[1], Cup.YOU]]
	t = Cup.table("flat", 3)
	check(t[0][0] == they[1] and t[0][3] == 8 and Cup.points("flat") == 5, "points come before wins")
	run.results = [[they[0], they[1], Cup.YOU] + rest, [rest[0], Cup.YOU, they[1], they[0]] + rest.slice(1), [rest[0], rest[1], they[1], Cup.YOU, they[0]] + rest.slice(2)]
	t = Cup.table("flat")
	var tied := t.filter(func(row: Array) -> bool: return row[3] == 5).map(func(row: Array) -> String: return row[0])
	check(tied == [they[0], they[1]] and t[0][0] == rest[0] and t[0][3] == 10, "level on points, the one with the win is ahead")
	run.results = real
	Game.difficulty = 1
	Cup.again("flat")
	check(Cup.done("flat") == 2 and Cup.continues("flat") == 3, "a continue takes the last race back: three of NORMAL's four left")
	Cup.walk_out("flat", at.call(3, []))
	Cup.walk_out("flat", at.call(3, []))
	check(Cup.done("flat") == 2 and Cup.continues("flat") == 1, "leaving in the middle costs one, and the race is still to come")
	var left := []
	for d in [0, 1, 2]:
		Game.difficulty = d
		left.append(Cup.continues("flat"))
	check(left == [3, 1, 0], "three used is three used: of EASY's 6, NORMAL's 4 and HARD's 3 that leaves %s" % [left])
	Cup.walk_out("flat", at.call(3, []))
	check(Cup.done("flat") == 3 and Cup.place("flat", 2) == 10 and Cup.continues("flat") == 0, "  with none left it is last place")
	Game.difficulty = 1
	run.erase("used")                                                # a cup from before there were different numbers of them
	run.continues = 1.0
	check(Cup.continues("flat") == 2, "a cup from 0.6.2 with one of three left has two of four now")
	Cup.walk_out("flat", at.call(3, []))
	check(Cup.continues("flat") == 1 and Cup.done("flat") == 3, "  and counts on from there")
	check(Cup.nemesis("flat")[0] == "", "nobody has it in for you")
	var name_ := Cup.title(they[4])
	Cup.fight("flat", {name_: {"hit": 2, "struck": 1, "takedowns": 1}, Cup.title(they[5]): {"hit": 2}})
	check(Cup.nemesis("flat")[0] == "", "three hits: still nobody")
	Cup.fight("flat", {name_: {"struck": 1}})
	check(Cup.nemesis("flat") == [they[4], 4], "%s has: four hits between you" % name_)
	for k in 3: Cup.record("flat", at.call(1, []))
	Save.write()
	Save.open(1)
	check(Cup.done("flat") == 6 and Cup.table("flat")[0][0] == Cup.YOU and Cup.nemesis("flat")[1] == 4, "all of it survives a trip to the disk")
	var had: int = Save.mine.money
	var won := Cup.finish("flat")
	check(won == {"place": 1, "won": 200, "opened": "rolling"} and Save.mine.money == had + 200 and Cup.medal("flat") == 1, "gold: $200, and ROLLING BLACKOUT is open")
	check(Cup.now() == "rolling" and not Cup.started("flat") and Cup.city_open("rome") and not Cup.city_open("tokyo"), "  and picked")
	Cup.pick("flat")
	Cup.enter("flat")
	they = Save.mine.career.runs.flat.field.duplicate()
	for k in 6: Cup.record("flat", at.call(3, [they[0], they[1]]))
	won = Cup.finish("flat")
	check(won == {"place": 3, "won": 50, "opened": ""} and Cup.medal("flat") == 1, "bronze the next time: paid, but the gold one stays on the wall")
	Cup.pick("rolling")
	Cup.enter("rolling")
	they = Save.mine.career.runs.rolling.field.duplicate()
	for k in 6: Cup.record("rolling", at.call(9, []))
	won = Cup.finish("rolling")
	check(won.won == 0 and won.opened == "" and Cup.medal("rolling") == 0 and not Cup.is_open("hills") and Cup.done("rolling") == 0, "no medal: nothing opens, and the cup starts over")
	var old := Save.fresh()                                          # somebody from 0.5
	old.erase("career")
	old.merge({"money": 512, "log": [{"at": "", "city": "tokyo", "place": 2.0, "time": 200.0, "won": 50.0}, {"at": "", "city": "bogota", "place": 0.0}, {"at": "", "bought": "beanie", "for": 40.0}]}, true)
	var f := FileAccess.open(Save.path(2), FileAccess.WRITE)
	f.store_string(JSON.stringify(old))
	f.close()
	check(Save.open(2) and Cup.now() == "flat" and Save.mine.money == 512, "a save from 0.5 starts in FLAT BROKE and keeps its money")
	check(Cup.city_open("tokyo") and Cup.city_open("bogota") and not Cup.city_open("seoul") and not Cup.is_open("hills"), "  and may still go wherever it has raced")
	Save.mine.career.cup = ""
	Save.write()
	Save.open(2)
	check(Cup.now() == "" and Cup.city_open("tokyo"), "  the next time as well")


## The same with a race around it: what continues, quitting and the screens do.
func career() -> void:
	var main := _switch_on()
	await ticks(20)
	await key("accept")
	await ticks(40)
	await key("accept")
	await _sign_up()
	var m: Menu = main.screen
	check(m.page == "garage" and m.section == Menu.WHO and Save.slot == 1, "somebody new, who first decides who they are")
	m._pan(-2)
	check(m.cup() == "flat" and Game.level == 0 and Menu.courses().size() == 28, "the first row is FLAT BROKE")
	m._touch(Menu.courses().find("hills"))
	await key("accept")
	await ticks(5)
	check(main.screen == m and m.short > 0.0 and Cup.now() == "flat", "HILLS TO PAY stays shut, and you are still in FLAT BROKE")
	m._touch(Menu.courses().find(CityMap.LEVELS.find("tokyo")))
	m._race()
	check(main.screen == m and not main._busy, "and so does Tokyo")
	m._pan(1)
	m._race()
	check(main.screen == m and m.section == Menu.RACES and not main._busy, "  from another section too, which takes you back to see why")
	m._touch(0)
	var racing := func() -> bool: return main.screen is Race and not main._busy
	m._race()
	var opening := func() -> bool: return main.screen is CupIntro and not main._busy
	await until(opening, 4000)
	check(main.screen.cup == "flat" and Cup.started("flat"), "somebody new gets the way in first")
	await key("accept")
	check(main.screen is CupIntro and main.screen.at == Cup.RACES and main.screen.card_.visible, "  any button: straight to the title card")
	await ticks(30)
	await key("accept")
	await until(racing)
	var q: Race = main.screen
	check(q.fly != null and q.city.get_parent() == q, "  again: Austin's own, on streets that were standing already")
	check(not q.at_stake(), "nothing is at stake on the way in")
	q.land()
	check(q.cup == "flat" and CityMap.city == "austin" and q.bikes.size() == 10, "the first race, in Austin")
	check(q.age == 0.0 and q.at_stake() and q.hud.choices() == Hud.PAUSE, "on the grid it is, before the lights as much as after")
	main._pause(true)
	main._on_pause_menu(q.hud.choices().find("GARAGE"))
	await ticks(20)
	check(main.screen is Menu and Cup.continues("flat") == 3 and Cup.done("flat") == 0, "  so back to the garage for other cranks takes a continue")
	main.screen._race()
	await until(racing)
	check(main.screen is Race, "  and the way in is not shown twice")
	main.screen.land()
	for left in [2, 1, 0]:
		main._pause(true)
		main._on_pause_menu(main.screen.hud.choices().find("RESTART"))
		await until(func() -> bool: return racing.call() and main.screen.age == 0.0 and main.screen.cup == "flat")
		check(Cup.continues("flat") == left and Save.read(1).career.runs.flat.used == 4 - left, "  and so does RESTART: %d left" % left)
	check(main.screen.age == 0.0 and not "RESTART" in main.screen.hud.choices(), "  and with none left it is not on the menu")
	Save.mine.career.runs.flat.used = 1
	q = main.screen
	var names := q.bikes.slice(1).map(func(b: Bike) -> String: return b.racer)
	names.sort()
	await until(func() -> bool: return q.age > 0.2)
	var was := q.get_instance_id()
	main._pause(true)
	main._on_pause_menu(q.hud.choices().find("RESTART"))
	await until(func() -> bool: return main.screen.get_instance_id() != was and racing.call())
	check(Cup.continues("flat") == 2 and Save.read(1).career.runs.flat.used == 2, "RESTART takes a continue, on file at once")
	q = main.screen
	var again := q.bikes.slice(1).map(func(b: Bike) -> String: return b.racer)
	again.sort()
	check(again == names, "  against the same nine")
	await until(func() -> bool: return q.age > 0.2)
	main._pause(true)
	main._on_pause_menu(q.hud.choices().find("GARAGE"))
	await ticks(20)
	check(main.screen is Menu and Cup.continues("flat") == 1 and Cup.done("flat") == 0, "so does GARAGE")
	main.race()
	await until(racing)
	q = main.screen
	q.bikes[1].place = 1
	q.player.place = 2
	q.stats = {"rivals": {q.bikes[1].racer: {"hit": 4}}}
	q._finish_race()
	check(Cup.done("flat") == 1 and Cup.place("flat", 0) == 2 and q.purse == 50 and Save.read(1).trophies.austin == 2, "second place: in the standings, and paid like any race")
	check(q.can_continue(), "and you may try again")
	was = q.get_instance_id()
	main._on_race("retry")
	await until(func() -> bool: return main.screen.get_instance_id() != was and racing.call())
	q = main.screen
	check(Cup.done("flat") == 0 and Cup.continues("flat") == 0, "  for the last continue")
	await until(func() -> bool: return q.age > 0.2)
	check(not "RESTART" in q.hud.choices() and "GARAGE" in q.hud.choices(), "with none left there is no RESTART")
	q.player.place = 1
	q._finish_race()
	check(not q.can_continue(), "nobody wants a win back")
	main._on_race("standings")
	await ticks(30)
	var s: Standings = main.screen
	check(s.rows[0][0] == Cup.YOU and s.done == 1 and Cup.title(s.foe[0]) in names, "the standings: you lead, and %s has it in for you" % Cup.title(s.foe[0]))
	was = s.get_instance_id()
	await key("accept")
	await until(func() -> bool: return main.screen.get_instance_id() != was and racing.call())
	q = main.screen
	check(CityMap.city == "cdmx" and q.fly != null, "Enter: on to Mexico City, flyover and all")
	q.land()
	await until(func() -> bool: return q.age > 0.2)
	main._pause(true)
	main._on_pause_menu(q.hud.choices().find("GARAGE"))
	await ticks(20)
	check(Cup.done("flat") == 2 and Cup.place("flat", 1) == 10, "leaving with no continues: last place")
	m = main.screen
	check(m.cup() == "flat" and CityMap.LEVELS[Game.level] == "la", "the garage is ready for Los Angeles")
	m._touch(Menu.courses().find(CityMap.LEVELS.find("austin")))
	m._race()
	await until(racing)
	q = main.screen
	q.land()
	await until(func() -> bool: return q.age > 0.2)
	check(q.cup == "" and not q.at_stake() and "RESTART" in q.hud.choices(), "a one-off race in between: restarts are free")
	q.player.place = 1
	q._finish_race()
	check(q.purse == 100 and Cup.done("flat") == 2, "  it pays, and the cup has nothing to do with it")
	main.menu("garage")
	await ticks(20)
	m = main.screen
	m._touch(0)
	var they: Array = Save.mine.career.runs.flat.field
	for k in 4: Cup.record("flat", [Cup.YOU] + they)
	var had: int = Save.mine.money
	m._race()
	await ticks(30)
	check(main.screen is Standings and main.screen.done == 6, "all six behind you: RACE goes to the standings")
	await key("accept")
	await ticks(5)
	check(main.screen.prize == {"place": 1, "won": 200, "opened": "rolling"} and Save.read(1).money == had + 200, "then the medal, and the money")
	await ticks(30)
	await key("accept")
	await ticks(20)
	m = main.screen
	check(m is Menu and m.cup() == "rolling" and CityMap.LEVELS[Game.level] == "barcelona" and m.medals.size() == 1, "and home: it hangs on the wall, and the next cup is picked")
	m._race()
	await until(opening, 4000)
	check(main.screen.cup == "rolling", "which has a way in of its own")
	for k in 2:
		await key("accept")
		await ticks(30)
	await until(racing)
	main.screen.land()
	await until(func() -> bool: return main.screen.age > 0.2)
	main.menu("garage")
	await ticks(20)
	m = main.screen
	await key("erase")
	check(m.afresh == 0, "X asks if you want to start the cup over")
	await key("menu_down")
	await key("accept")
	check(m.afresh < 0 and not Cup.started("rolling") and Cup.continues("rolling") == 4 and Save.read(1).money == had + 200, "  it does, and you keep your money")


## A cup's way in from the first shot to the start of its first race, with nobody touching anything: `intro hills`.
func intro() -> void:
	var id: String = Game.args[1]
	var main := _switch_on()
	Save.open(1)
	for o in Cup.IDS: Save.mine.career.medals[o] = 1
	Cup.pick(id)
	main.race(false, true)
	await until(func() -> bool: return main.screen is CupIntro and not main._busy, 4000)
	var i: CupIntro = main.screen
	check(i.stops.size() == 6 and i.home == i.stops[0].city, "all six cities are standing before the first shot")
	var seen := []
	var rush := {}                                        # degrees a second the picture turns, city by city
	var before := Basis()
	var clock_ := 0.0
	var stuck := []
	var alone := true
	while main.screen == i and i.at < Cup.RACES:
		var now := i.race.cam.basis.orthonormalized()
		if seen.is_empty() or seen[-1] != CityMap.city:
			seen.append(CityMap.city)
			rush[CityMap.city] = 0.0
			alone = alone and get_tree().get_nodes_in_group("landmark").all(func(n: Node) -> bool: return i.race.city.is_ancestor_of(n))
		elif i.t > clock_: rush[CityMap.city] = maxf(rush[CityMap.city], rad_to_deg((before.inverse() * now).get_rotation_quaternion().get_angle()) / ((i.t - clock_) * Film.BAR))
		before = now
		clock_ = i.t
		var eye := i.race.cam.position
		var low := eye.y < CityMap.height(Vector2(eye.x, eye.z)) + 0.5
		if low or eye.y < 9.0 and i.race.city.map.blocked(Vector2(eye.x, eye.z)): stuck.append(CityMap.city)
		await get_tree().process_frame
	check(seen == Cup.ALL[id].CITIES, "each of them comes up once, in order: %s" % [seen])
	check(rush.values().max() < 30.0, "and nobody gets dizzy: degrees a second %s" % [rush.values().map(func(d: float) -> int: return roundi(d))])
	check(alone, "  and one city at a time")
	check(stuck.is_empty(), "the camera is never in a wall or in the ground %s" % [stuck])
	var alike := []
	for c in CupIntro.SETS: for d in CupIntro.SETS:
		if c < d:                                         # how the picture starts, and how it changes
			var gap := 0.0
			for k in 7:
				gap += absf((CupIntro.SETS[c][2][k] - CupIntro.SETS[c][1][k]) - (CupIntro.SETS[d][2][k] - CupIntro.SETS[d][1][k])) / [0.4, 0.3, 0.3, 0.15, 0.4, 10.0, 8.0][k]
				if k > 0: gap += absf(CupIntro.SETS[c][1][k] - CupIntro.SETS[d][1][k]) / [1.0, 0.5, 0.5, 0.3, 0.5, 20.0, 10.0][k]
			if gap < 0.8: alike.append([c, d, snappedf(gap, 0.01)])
	check(CupIntro.SETS.size() == 24 and alike.is_empty(), "24 landmarks, and no two are filmed alike %s" % [alike])
	check(main.screen == i and i.card_.visible and i.race == null, "the title card")
	await until(func() -> bool: return i._said, 200)
	check(i._voice.stream == load(Voices.path("ann_cup_" + id, 0)), "  with its name called out")
	await ticks(5)
	check(i.stops.slice(0, 6).all(func(r_: Variant) -> bool: return not is_instance_valid(r_)), "  and all six put away again")
	var streets := i.home
	await until(func() -> bool: return main.screen is Race and not main._busy, 2000)
	r = main.screen
	check(r.cup == id and CityMap.city == Cup.ALL[id].CITIES[0] and r.city == streets and r.fly != null, "then the first race, on the same streets")
	var they := r.bikes.slice(1).map(func(b: Bike) -> String: return b.racer)
	they.sort()
	var signed := Cup.field(id).map(func(k: int) -> String: return Rival.ROSTER[k][0])
	signed.sort()
	check(they == signed and Cup.done(id) == 0 and Cup.continues(id) == Cup.allowed(), "  against the nine who signed up, and it has cost you nothing")
	await until(func() -> bool: return r.age > 1.0, 2000)
	check(r.age > 1.0 and r.bikes.all(func(b: Bike) -> bool: return b.pos.is_finite()), "  which starts")
	main.race(false, true)
	await ticks(5)
	await until(func() -> bool: return not main._busy, 4000)
	check(main.screen is Race, "once is enough")
	Save.erase(1)
	Save.slot = 0


## ARCADE: everything there is, and nothing to win.
func arcade() -> void:
	Save.open(1)
	Game.loadout.TOP = 0
	Save.write()
	var career_ := FileAccess.get_file_as_string(Save.path(1))
	var main := _switch_on()
	await ticks(20)
	await key("accept")
	await ticks(40)
	var m: Menu = main.screen
	check(m.page == "title" and m.first == 0, "the title starts on CAREER")
	await key("menu_down")
	await key("accept")
	check(m.page == "garage" and Save.arcade and Save.slot == 0 and m.section == Menu.RACES, "ARCADE goes straight to the races")
	check(Menu.courses().size() == 24 and Menu.courses().all(Menu.can_ride) and Cup.now() == "", "all 24 cities, no cups")
	check(range(Game.PARTS.FRAME.size()).all(func(i: int) -> bool: return Save.owns(i, "FRAME")), "every bike is yours")
	Game.loadout.FRAME = Game.PARTS.FRAME.size() - 1
	Game.rider = "walker"
	m._touch(5)
	m._race()
	await until(func() -> bool: return main.screen is Race and not main._busy)
	var q: Race = main.screen
	q.land()
	await until(func() -> bool: return q.age > 0.2)
	check(q.cup == "" and "RESTART" in q.hud.choices(), "a race without a cup")
	q.player.place = 1
	q._finish_race()
	check(q.purse == 0 and Save.trophy(5) == 0, "a win pays nothing, and there is no trophy")
	main.menu("garage")
	await ticks(20)
	Game.save_settings()
	check(FileAccess.get_file_as_string(Save.path(1)) == career_, "your career has not noticed")
	var own: Dictionary = Save.read(0)
	check(own.races == 1 and own.wins == 1 and own.stats.get("starts") == 1 and own.trophies.is_empty() and own.money == Save.CASH, "ARCADE keeps a count of its own")
	check(not Stats.rows(own, false).any(func(l: Array) -> bool: return "MONEY" in l[0]), "  without any money in it")
	Save.open(1)
	check(not Save.arcade and Game.rider == "gus" and Game.loadout.FRAME == 0 and not Save.owns(Game.PARTS.FRAME.size() - 1, "FRAME"), "  and is as you left it")
	check(Save.mine.races == 0 and Save.mine.stats.is_empty(), "  with nothing in its stats")
	Save.open_arcade()
	check(Game.rider == "walker" and Game.loadout.FRAME == Game.PARTS.FRAME.size() - 1 and Game.level == 5, "ARCADE remembers what you had on")


## Gold in the last cup: the party, the credits, and home again. Then once more from the laptop, skipped. `ending`
func ending() -> void:
	var told := Party.told()
	check(told.RIDERS.keys() == Riders.ids() and told.RIDERS.values().all(func(o: Dictionary) -> bool: return o.NOW.size() in [1, 2]), "assets/ending.json knows all of them")
	var names := ["FRAME", "TOP", "HEADWEAR", "SHOES"]
	var picked := {}
	for cat: String in names: picked[cat] = Game.PARTS[cat][-1][0]
	var had: Variant = told.RIDERS.vik.LOOKS
	told.RIDERS.vik.LOOKS = picked
	Game.rider = "gus"
	Game.loadout.TOP = 3
	var fit := Party.look("vik")
	check(names.all(func(cat: String) -> bool: return fit[cat] == Game.PARTS[cat].size() - 1) and fit.size() == Game.PARTS.size() + 1, "clothes and parts may be told by name, and the rest is up to chance")
	told.RIDERS.vik.LOOKS = had
	check(Party.look("gus") == Game.outfit(), "you come as you are")
	told.YOU = ""
	check(Party.look("gus") != Game.outfit(), "  unless the file says otherwise")
	told.YOU = "yours"
	var inside := Party.indoors({"WHO": "vik", "BAG": 0, "HEADWEAR": Save.place("HEADWEAR", "helmet/helmet")})
	check(Game.option("BAG", inside)[1] == "none" and Game.option("HEADWEAR", inside)[1] == "none", "bags and helmets stay in the hall")
	for id: String in Riders.ids():
		for line: String in told.RIDERS[id].NOW: if PixelUI.big_width(line, 1.25, "small") > 240.0: check(false, "too long for the credits: " + line)
	var wide := Ending.ROLL.filter(func(l: Array) -> bool: return l[0] in ["head", "line", "note"] and PixelUI.big_width(l[1], 1.4 if l[0] == "line" else 1.0, "small") > 212.0)
	check(wide.is_empty(), "every line of the credits fits %s" % [wide])

	var main := _switch_on()
	Save.open(1)
	Game.loadout.TOP = 3
	for o: String in Cup.IDS.slice(0, -1): Save.mine.career.medals[o] = 1
	check(not "ENDING" in Menu.desktop(), "nothing on the laptop gives it away")
	var last: String = Cup.IDS[-1]
	Cup.pick(last)
	Cup.enter(last)
	for k in Cup.RACES: Cup.record(last, [Cup.YOU] + Cup._run(last).field)
	main.standings()
	await ticks(30)
	await key("accept")
	await ticks(30)
	check(main.screen is Standings and main.screen.finale(), "gold in THE GRIME TRIALS")
	await key("accept")
	await until(func() -> bool: return main.screen is Ending and not main._busy, 6000)
	var e: Ending = main.screen
	check(e is Ending and e.is_processing(), "leads to the party")
	check(Riders.ids().all(func(id: String) -> bool: return "party " + id in e.prints and "race " + id in e.prints) and "enzo" in e.prints, "two photographs of everybody, and one of the dog, before the first shot")
	check(e.party.guests.size() == Riders.ids().size() + int(told.CROWD) and e.reels.size() == Ending.REELS.size(), "the whole crew, and %d rivals" % int(told.CROWD))
	check(e.order.size() == Riders.ids().size() and e.order[-1] == Game.rider, "in the credits you go last")
	check(e.looks[Game.rider] == Game.outfit(), "  in what you have on")
	var rush := {}                                        # degrees a second the picture turns, shot by shot
	var before := Basis()
	var was := -1
	var clock_ := 0.0
	var seen := {}
	var lens := []                                        # who stands in front of the camera
	var walls := []
	while main.screen == e and e.t < Ending.CREDITS:
		var cam := get_viewport().get_camera_3d()
		var now := cam.global_basis.orthonormalized()
		var c: Dictionary = Ending.CUTS[e.at]
		if e.at == was and e.t > clock_ + 0.0001 and not e._still:
			var d := rad_to_deg((before.inverse() * now).get_rotation_quaternion().get_angle()) / ((e.t - clock_) * Ending.MEASURE)
			if c.in is String: rush[e.at] = maxf(rush.get(e.at, 0.0), d)
		if not e._still and c.in is String:
			for id: String in e.party.guests:
				var g: Party.Guest = e.party.guests[id]
				if (g.rig.global_transform * g.rig.parts.Torso.transform * g.rig.parts.Head.transform).origin.distance_to(cam.global_position) < 0.45: lens.append([c.do, id])
			var p := cam.global_position
			if p.y < 0.2 or p.y > 2.7 or absf(p.z) > 2.98 and p.z > 0.0 or p.x < -8.5 or p.x > 3.95: walls.append(c.do)
		before = now
		was = e.at
		clock_ = e.t
		seen[e.at] = true
		if not c.has("snap") and not c.in is String and e.t > c.at + 0.05 and e.who.state != Bike.S.RIDE: lens.append(["down", e.who.racer])
		await get_tree().process_frame
	check(seen.size() == Ending.CUTS.size(), "all %d cuts of the film" % Ending.CUTS.size())
	check(rush.values().max() < 26.0, "and nobody gets dizzy at the house: degrees a second %s" % [rush.values().map(func(d: float) -> int: return roundi(d))])
	check(lens.is_empty(), "nobody in front of the lens, and nobody on the ground %s" % [lens.slice(0, 5)])
	check(walls.is_empty(), "the camera stays inside the house %s" % [walls.slice(0, 5)])
	check(Ending.CUTS.size() - 1 in e.prints, "the group photograph is taken")
	var shown := {}
	while main.screen == e and e.t < Ending.LAST:
		shown[mini(int((e.t - Ending.CREDITS) / Ending.EACH), e.order.size() - 1)] = true
		await get_tree().process_frame
	check(shown.size() == e.order.size() and e.party.scene == "dance" and e.race == null, "an update on everybody, while the party goes on")
	await until(func() -> bool: return main.screen is Menu, 2000)
	check(main.screen is Menu and main.screen.page == "garage", "and home to the garage")
	var m: Menu = main.screen
	check(Menu.desktop()[-1] == "ENDING", "where it is on the laptop from now on")
	m._pan(posmod(Menu.OPTIONS - m.section, 5))
	await ticks(30)
	m.row = 4
	await key("accept")
	await until(func() -> bool: return main.screen is Ending and not main._busy, 6000)
	e = main.screen
	check(e is Ending, "Enter: once more")
	await ticks(30)
	await key("accept")
	await ticks(3)
	check(main.screen == e and e.t >= Ending.CREDITS and e.t < Ending.CREDITS + 1.0 and Ending.CUTS.size() - 1 in e.prints, "any button: straight to the credits, group photograph and all")
	await ticks(60)
	await key("accept")
	await until(func() -> bool: return main.screen is Menu, 200)
	check(main.screen is Menu, "and another one: home")
	Save.erase(1)
	Save.slot = 0
