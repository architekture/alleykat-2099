class_name Rival extends RefCounted
## AI rider: follows the racing line, dodges traffic, powerslides tight corners and swings back.

## One from every city: name, bike and clothes, skin and hat tint, skill, temper, home. Number k speaks with voice "r<k>" in assets/voice/lines.json.
const ROSTER := [
	["RAINIER SHINE", {"FRAME": 1, "BARS": 1, "RIMS": 1, "CRANKS": 1, "TIRES": 1, "TOP": 44, "HEADWEAR": 2, "BOTTOM": 3, "SHOES": 0, "BAG": 1}, Color(1.15, 1.05, 1.0), Color(0.4, 0.9, 0.5), 0.97, 0.8, "seattle"],
	["LADY BIRD", {"FRAME": 2, "BARS": 2, "RIMS": 2, "CRANKS": 1, "TIRES": 1, "TOP": 4, "HEADWEAR": 1, "BOTTOM": 2, "SHOES": 2, "BAG": 2}, Color(0.62, 0.52, 0.48), Color(1.0, 0.8, 0.3), 1.0, 0.35, "austin"],
	["KARL FOGG", {"FRAME": 0, "BARS": 0, "RIMS": 1, "CRANKS": 0, "TIRES": 1, "TOP": 3, "HEADWEAR": 2, "BOTTOM": 0, "SHOES": 0, "BAG": 0}, Color(0.85, 0.72, 0.6), Color(0.5, 0.5, 1.0), 0.94, 1.0, "sf"],
	["SONORAN DOG", {"FRAME": 1, "BARS": 0, "RIMS": 0, "CRANKS": 1, "TIRES": 2, "TOP": 1, "HEADWEAR": 3, "BOTTOM": 1, "SHOES": 1, "BAG": 3}, Color(0.75, 0.6, 0.5), Color(1.0, 0.55, 0.2), 0.95, 0.5, "tucson"],
	["MINDY GAP", {"FRAME": 2, "BARS": 1, "RIMS": 1, "CRANKS": 1, "TIRES": 2, "TOP": 2, "HEADWEAR": 5, "BOTTOM": 2, "SHOES": 2, "BAG": 3}, Color(1.1, 0.95, 0.9), Color(0.9, 0.4, 0.9), 0.98, 0.6, "london"],
	["RASPOUTINE", {"FRAME": 1, "BARS": 1, "RIMS": 0, "CRANKS": 2, "TIRES": 0, "TOP": 0, "HEADWEAR": 2, "BOTTOM": 3, "SHOES": 0, "BAG": 0}, Color(1.12, 1.0, 0.95), Color(0.9, 0.25, 0.25), 0.96, 0.9, "montreal"],
	["SHIBUYA LATER", {"FRAME": 1, "BARS": 2, "RIMS": 2, "CRANKS": 1, "TIRES": 2, "TOP": 7, "HEADWEAR": 5, "BOTTOM": 1, "SHOES": 1, "BAG": 1}, Color(1.05, 0.92, 0.8), Color(0.3, 0.9, 1.0), 0.99, 0.45, "tokyo"],
	["RAMBLA ON", {"FRAME": 0, "BARS": 1, "RIMS": 1, "CRANKS": 0, "TIRES": 1, "TOP": 3, "HEADWEAR": 0, "BOTTOM": 0, "SHOES": 0, "BAG": 2}, Color(0.95, 0.8, 0.68), Color(1.0, 0.35, 0.3), 0.95, 0.7, "barcelona"],
	["APEROL FLYNN", {"FRAME": 2, "BARS": 2, "RIMS": 1, "CRANKS": 1, "TIRES": 1, "TOP": 4, "HEADWEAR": 1, "BOTTOM": 2, "SHOES": 2, "BAG": 0}, Color(1.05, 0.9, 0.78), Color(1.0, 0.6, 0.15), 0.99, 0.4, "milan"],
	["AREPA KNIEVEL", {"FRAME": 1, "BARS": 0, "RIMS": 2, "CRANKS": 1, "TIRES": 0, "TOP": 2, "HEADWEAR": 4, "BOTTOM": 1, "SHOES": 1, "BAG": 3}, Color(0.82, 0.66, 0.54), Color(1.0, 0.85, 0.2), 0.96, 0.75, "bogota"],
	["TRAM STOKER", {"FRAME": 0, "BARS": 1, "RIMS": 2, "CRANKS": 1, "TIRES": 1, "TOP": 3, "HEADWEAR": 3, "BOTTOM": 0, "SHOES": 0, "BAG": 1}, Color(1.1, 0.95, 0.86), Color(0.35, 0.85, 0.55), 0.97, 0.65, "melbourne"],
	["JAKARTA BLANCHE", {"FRAME": 2, "BARS": 2, "RIMS": 1, "CRANKS": 1, "TIRES": 2, "TOP": 4, "HEADWEAR": 5, "BOTTOM": 2, "SHOES": 2, "BAG": 0}, Color(0.86, 0.7, 0.56), Color(0.95, 0.95, 0.95), 0.98, 0.4, "jakarta"],
	["CHILANGO FAST", {"FRAME": 1, "BARS": 0, "RIMS": 2, "CRANKS": 2, "TIRES": 0, "TOP": 15, "HEADWEAR": 3, "BOTTOM": 1, "SHOES": 1, "BAG": 2}, Color(0.88, 0.7, 0.56), Color(1.0, 0.35, 0.65), 0.97, 0.85, "cdmx"],
	["EIFFEL OVER", {"FRAME": 0, "BARS": 2, "RIMS": 0, "CRANKS": 0, "TIRES": 1, "TOP": 0, "HEADWEAR": 1, "BOTTOM": 3, "SHOES": 0, "BAG": 3}, Color(1.12, 1.0, 0.92), Color(0.4, 0.5, 1.0), 0.96, 0.5, "paris"],
	["FLATBUSH GORDON", {"FRAME": 1, "BARS": 1, "RIMS": 1, "CRANKS": 2, "TIRES": 2, "TOP": 2, "HEADWEAR": 2, "BOTTOM": 1, "SHOES": 1, "BAG": 1}, Color(0.6, 0.48, 0.42), Color(1.0, 0.8, 0.1), 0.98, 0.95, "nyc"],
	["POLE POSITION", {"FRAME": 2, "BARS": 0, "RIMS": 0, "CRANKS": 1, "TIRES": 1, "TOP": 3, "HEADWEAR": 4, "BOTTOM": 0, "SHOES": 2, "BAG": 3}, Color(1.15, 1.04, 0.98), Color(0.95, 0.25, 0.3), 0.95, 0.6, "warsaw"]]
const FIELD := 10              # riders in a race, you included


## Who turns up: whoever lives here, and as many of the others as fit, leaving out `but`. Returns numbers in ROSTER, in no particular order.
static func lineup(city: String, but := -1) -> Array:
	var home := range(ROSTER.size()).filter(func(k: int) -> bool: return ROSTER[k][6] == city)
	var away := range(ROSTER.size()).filter(func(k: int) -> bool: return ROSTER[k][6] != city)
	away.shuffle()
	var all := (home + away).filter(func(k: int) -> bool: return k != but).slice(0, FIELD - 1)
	all.shuffle()
	return all


const CHASE_FROM := 6.0        # metres behind you where a rival starts to find extra speed, and where it tops out
const CHASE_TO := 90.0
const EASE_FROM := 15.0        # the same for easing off ahead of you
const EASE_TO := 130.0
const KEEN := 0.6              # how far the field raises its game to match a faster bike than its own

const CROWDED := 5.0 / (FIELD - 1)      # of nine rivals, only as many come looking for a fight as when there were five
const LUCK := {"bump": 1.9, "stall": 0.45, "damage": 0.5}      # out of sight behind you: harder to knock off, back up sooner

var skill := 1.0
var upright := false             # never tucks: for the camera
var temper := 0.5
var lane := 0.0
var _at := 0              # index on the racing line
var _lane_goal := 0.0
var _lane_timer := 0.0
var _swing_wait := 1.0
var _stuck := 0.0
var _brake := 0.0


func _init(p_skill: float, p_temper: float, p_lane: float) -> void:
	skill = p_skill
	temper = p_temper
	lane = p_lane
	_lane_goal = p_lane


## Ride along this line for a while.
func hold(at: float, secs: float) -> void:
	lane = at
	_lane_goal = at
	_lane_timer = secs


func think(b: Bike, dt: float) -> void:
	var line := CityMap.line
	var best := INF
	var from := maxi(0, _at - 4)
	for i in range(from, mini(line.size(), _at + 14)):
		var d := line[i].distance_squared_to(b.pos)
		if d < best:
			best = d
			_at = i
	if best > 45.0 * 45.0:                               # lost: relocalise
		for i in line.size():
			if line[i].distance_squared_to(b.pos) < best:
				best = line[i].distance_squared_to(b.pos)
				_at = i
	var v := b.speed()
	_lane_timer -= dt
	if _lane_timer <= 0.0:
		_lane_timer = randf_range(1.5, 4.0)
		_lane_goal = randf_range(-2.0, 6.5) * CityMap.side     # mostly on our own side: oncoming traffic is quick
		for o in b.race.bikes:                               # tuck in behind whoever is just ahead
			var lead: float = (o.pos - b.pos).dot(b.forward())
			if lead > 1.0 and lead < 16.0 and o.state == Bike.S.RIDE and randf() < 0.4: _lane_goal = offset_of(o.pos)
		if b.is_player and b.race.off_lead(b) > 45.0: b.eat()
		if temper * CROWDED > randf() * 1.4 and absf(race_gap(b)) < 14.0:   # drift toward the player to pick a fight
			_lane_goal = clampf(offset_of(b.race.player.pos), -6.0, 6.0) + signf(lane - offset_of(b.race.player.pos)) * 1.5
	_avoid(b, v)
	lane = move_toward(lane, _lane_goal, dt * (4.5 if v > 4.0 else 1.5))
	var ahead := mini(_at + 2 + int(v * 0.16), line.size() - 2)
	var dir := (line[ahead + 1] - line[ahead]).normalized()
	var goal := line[ahead] + Vector2(-dir.y, dir.x) * lane
	var want := goal - b.pos
	var err := wrapf(atan2(-want.x, -want.y) - b.heading, -PI, PI)
	b.steer_in = clampf(-err * 2.6, -1.0, 1.0)
	# slow for the sharpest bit of line coming up
	var bend := 0.0
	var here := (line[mini(_at + 1, line.size() - 1)] - line[_at]).normalized()
	for i in range(_at + 1, mini(_at + 2 + int(v * 0.30), line.size() - 1)):
		bend = maxf(bend, absf(here.angle_to((line[i + 1] - line[i]).normalized())))
	var limit := lerpf(b.top * 1.5, 9.5 + 2.5 * skill, clampf(bend / 1.1, 0.0, 1.0))
	b.throttle = (1.0 if v < limit else 0.0) * _pace(b)
	b.skid = clampf((v - limit) * 0.35, 0.0, 1.0) if v > limit + 1.0 else 0.0
	if _brake > 0.0:
		b.throttle = 0.0
		b.skid = maxf(b.skid, _brake)
	b.aero = not upright and bend < 0.25 and _brake <= 0.0 and absf(b.steer_in) < 0.35 and v > b.top * 0.6      # tuck on the straights
	if b.state != Bike.S.RIDE:
		return
	_stuck = _stuck + dt if v < 1.5 else 0.0
	if _stuck > 2.5:
		_stuck = 0.0
		b.respawn()
	_swing_wait -= dt
	if _swing_wait <= 0.0:
		for o in b.race.bikes:
			var weight: float = (temper if b.race.truce <= 0.0 else 0.0) if o.is_player else temper * 0.25
			if o != b and o.state == Bike.S.RIDE and o.invuln <= 0.0 and b.pos.distance_to(o.pos) < 2.3 and randf() < weight:
				b.attack()
				if o.is_player: b.race.truce = randf_range(2.0, 4.0) / b.race.rules.temper      # one at a time, please
				_swing_wait = randf_range(1.6, 3.2)
				return
		_swing_wait = 0.25


func offset_of(p: Vector2) -> float:
	var d := (CityMap.line[mini(_at + 1, CityMap.line.size() - 1)] - CityMap.line[maxi(_at - 1, 0)]).normalized()
	return (p - CityMap.line[_at]).dot(Vector2(-d.y, d.x))


func race_gap(b: Bike) -> float:
	return b.progress() - b.race.player.progress()


## 0 within 35 m behind the player or anywhere ahead, 1 from 90 m back.
func lag(b: Bike) -> float:
	return clampf((-race_gap(b) - 35.0) / 55.0, 0.0, 1.0)


## Rubber band. Measured from the player and always a straight line: nothing when level, more with every metre, capped.
## So a chaser reels you in, then has no extra speed left to fly past with. Also sets the bike's `surge`.
func _pace(b: Bike) -> float:
	if b.is_player:
		return 1.0
	var gap := race_gap(b)
	b.surge = b.race.rules.chase * clampf((-gap - CHASE_FROM) / (CHASE_TO - CHASE_FROM), 0.0, 1.0)
	return skill - b.race.rules.band * clampf((gap - EASE_FROM) / (EASE_TO - EASE_FROM), 0.0, 1.0)


## Score a few lines across the road (gutters, between lanes, centre line) by what is about to be in them, and take the best.
func _avoid(b: Bike, v: float) -> void:
	_brake = 0.0
	if b.race.traffic == null:
		return
	var f := b.vel.normalized() if v > 2.0 else b.forward()
	var r := Vector2(-f.y, f.x)
	var road: float = CityMap.LEG_HALF[clampi(b.gate - 1, 0, CityMap.LEG_HALF.size() - 1)]
	var lines := [_lane_goal, lane, road * 0.95, road * 0.49, 0.0, -road * 0.49, -road * 0.95]
	var cost := []
	for l in lines: cost.append(absf(l - lane) * 0.10 + (1.6 if l * CityMap.side < -0.5 else 0.0) + (0.0 if l == _lane_goal else 0.25))
	var threat := false
	var close := false
	for car in b.race.traffic.near(b.pos, 70.0):
		var d: Vector2 = car.pos - b.pos
		var closing: float = v - car.velocity.dot(f)
		var fwd := d.dot(f)
		var along: bool = absf(car.facing.dot(f)) > 0.7
		var chased: bool = car.rude and b.is_player and along and fwd < 0.0 and closing < -2.0      # that horn is for us
		if fwd < -2.0 and not chased:
			continue
		var gap: float = absf(fwd) - (car.hl if along else car.hw)
		var ttc := maxf(gap, 0.0) / maxf(absf(closing) if along else v, 1.0)
		if ttc > 2.6 or (closing <= 0.5 and not chased and gap > 3.0):
			continue
		if not along:                                         # crossing traffic: slow down and go round the back
			var x: float = d.dot(r) + car.velocity.dot(r) * minf(ttc, 2.0)
			if absf(x) < car.hl + 1.1:
				if car.spd > 2.0 and fwd > 2.0 and v > 6.0: _brake = maxf(_brake, 0.8 if fwd < 18.0 else 0.35)
				_lane_goal = clampf(lane + x + (-1.0 if x > 0.0 else 1.0) * (car.hl + 1.6), -road * 1.15, road * 1.15)
				_lane_timer = 0.7
			continue
		var at: float = lane + d.dot(r)
		for i in lines.size():
			var clear: float = absf(lines[i] - at) - car.hw - 0.55
			if clear < 0.0: cost[i] += 5.0 - 1.4 * ttc
			elif clear < 0.35: cost[i] += 0.3
			if i == 1 and clear < 0.0:
				threat = true
				if fwd > 0.0 and gap < 3.5 and closing > 5.0: close = true
	if threat or cost[0] > 2.0:
		var best := 0
		for i in lines.size():
			if cost[i] < cost[best]: best = i
		_lane_goal = lines[best]
		_lane_timer = 0.7
		lane = move_toward(lane, _lane_goal, 0.10)
		if close and cost[best] > 1.5: _brake = 0.7
