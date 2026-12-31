class_name Rival extends RefCounted
## AI rider: follows the racing line, dodges traffic, powerslides tight corners and swings back.

const NO_HAT := 35
## One from every city: name, whose body they have (assets/characters.json) in what colors with which bike and clothes, hat tint, skill, temper, home.
## A rival shares a face with somebody you can pick, so never lighten it: skin is that person's own shade or darker, give or take a little.
## Number k speaks with voice "r<k>" in assets/voice/lines.json.
const ROSTER := [
	["RAINIER SHINE", {"WHO": "walker", "SKIN": "f0bc98", "HAIR": "b8562a", "FRAME": 14, "BARS": 1, "GRIPS": 7, "RIMS": 6, "CRANKS": 1, "CHAIN": 3, "TIRES": 5, "TOP": 44, "HEADWEAR": 2, "BOTTOM": 3, "SHOES": 0, "BAG": 1, "GLOVES": 8, "SOCKS": 2}, Color(0.4, 0.9, 0.5), 0.97, 0.8, "seattle"],
	["LADY BIRD", {"WHO": "sol", "SKIN": "6b4029", "HAIR": "1c1412", "FRAME": 12, "BARS": 8, "RIMS": 2, "CRANKS": 6, "CHAIN": 0, "TIRES": 6, "TOP": 5, "HEADWEAR": NO_HAT, "BOTTOM": 2, "SHOES": 2, "BAG": 2, "GLOVES": 1, "SOCKS": 6}, Color(1.0, 0.8, 0.3), 1.0, 0.35, "austin"],
	["KARL FOGG", {"WHO": "gus", "SKIN": "74482f", "HAIR": "1c1412", "FRAME": 3, "BARS": 3, "RIMS": 7, "CRANKS": 0, "CHAIN": 1, "TIRES": 7, "TOP": 3, "HEADWEAR": 2, "BOTTOM": 0, "SHOES": 0, "BAG": 0, "GLOVES": 0, "SOCKS": 1}, Color(0.5, 0.5, 1.0), 0.94, 1.0, "sf"],
	["SONORAN DAWG", {"WHO": "vik", "SKIN": "94603a", "HAIR": "1c1412", "FRAME": 8, "BARS": 0, "GRIPS": 2, "RIMS": 3, "CRANKS": 7, "CHAIN": 4, "TIRES": 8, "TOP": 1, "HEADWEAR": NO_HAT, "BOTTOM": 1, "SHOES": 1, "BAG": 3, "GLOVES": 6, "SOCKS": 5}, Color(1.0, 0.55, 0.2), 0.95, 0.5, "tucson"],
	["MINDY GAP", {"WHO": "mina", "SKIN": "b5825c", "HAIR": "2a1a14", "FRAME": 13, "BARS": 7, "GRIPS": 8, "RIMS": 8, "CRANKS": 8, "CHAIN": 7, "TIRES": 9, "TOP": 2, "HEADWEAR": 5, "BOTTOM": 2, "SHOES": 26, "BAG": 3, "GLOVES": 8, "SOCKS": 8}, Color(0.9, 0.4, 0.9), 0.98, 0.6, "london"],
	["RASPOUTINE", {"WHO": "odarka", "SKIN": "f2caa8", "HAIR": "3a241a", "FRAME": 15, "BARS": 1, "RIMS": 4, "CRANKS": 2, "CHAIN": 2, "TIRES": 3, "TOP": 40, "HEADWEAR": NO_HAT, "BOTTOM": 3, "SHOES": 0, "BAG": 0, "GLOVES": 10, "SOCKS": 1}, Color(0.9, 0.25, 0.25), 0.96, 0.9, "montreal"],
	["SHIBUYA LATER", {"WHO": "walker", "SKIN": "c58f62", "HAIR": "1c1614", "FRAME": 7, "BARS": 2, "GRIPS": 3, "RIMS": 9, "CRANKS": 1, "CHAIN": 5, "TIRES": 10, "TOP": 7, "HEADWEAR": 5, "BOTTOM": 1, "SHOES": 1, "BAG": 1, "GLOVES": 5, "SOCKS": 3}, Color(0.3, 0.9, 1.0), 0.99, 0.45, "tokyo"],
	["RAMBLA ON", {"WHO": "sol", "SKIN": "c98a5e", "HAIR": "3a241a", "FRAME": 5, "BARS": 1, "GRIPS": 6, "RIMS": 1, "CRANKS": 3, "CHAIN": 0, "TIRES": 1, "TOP": 6, "HEADWEAR": 0, "BOTTOM": 0, "SHOES": 0, "BAG": 2, "GLOVES": 10, "SOCKS": 12}, Color(1.0, 0.35, 0.3), 0.95, 0.7, "barcelona"],
	["APEROL FLYNN", {"WHO": "gus", "SKIN": "d69b75", "HAIR": "3a241a", "FRAME": 10, "BARS": 2, "GRIPS": 5, "RIMS": 6, "CRANKS": 6, "CHAIN": 4, "TIRES": 5, "TOP": 24, "HEADWEAR": 1, "BOTTOM": 2, "SHOES": 28, "BAG": 0, "GLOVES": 1, "SOCKS": 8}, Color(1.0, 0.6, 0.15), 0.99, 0.4, "milan"],
	["EVA KNIEVEL", {"WHO": "vik", "SKIN": "7e5234", "HAIR": "1c1412", "FRAME": 8, "BARS": 5, "RIMS": 10, "CRANKS": 7, "CHAIN": 7, "TIRES": 4, "TOP": 16, "HEADWEAR": 4, "BOTTOM": 1, "SHOES": 1, "BAG": 3, "GLOVES": 4, "SOCKS": 0}, Color(1.0, 0.85, 0.2), 0.96, 0.75, "bogota"],
	["TRAM STOKER", {"WHO": "dave", "SKIN": "d49b7e", "HAIR": "c89f56", "FRAME": 16, "BARS": 1, "RIMS": 11, "CRANKS": 8, "CHAIN": 1, "TIRES": 6, "TOP": 14, "HEADWEAR": 3, "BOTTOM": 0, "SHOES": 0, "BAG": 1, "GLOVES": 0, "SOCKS": 9}, Color(0.35, 0.85, 0.55), 0.97, 0.65, "melbourne"],
	["MONAS LISA", {"WHO": "vik", "SKIN": "ae7449", "HAIR": "1c1412", "FRAME": 11, "BARS": 8, "GRIPS": 4, "RIMS": 7, "CRANKS": 1, "CHAIN": 6, "TIRES": 2, "TOP": 20, "HEADWEAR": 5, "BOTTOM": 2, "SHOES": 2, "BAG": 0, "GLOVES": 3, "SOCKS": 5}, Color(0.95, 0.95, 0.95), 0.98, 0.4, "jakarta"],
	["CHILANGO FAST", {"WHO": "gus", "SKIN": "a87048", "HAIR": "1c1412", "FRAME": 6, "BARS": 0, "GRIPS": 7, "RIMS": 2, "CRANKS": 9, "CHAIN": 3, "TIRES": 0, "TOP": 15, "HEADWEAR": NO_HAT, "BOTTOM": 1, "SHOES": 1, "BAG": 2, "GLOVES": 7, "SOCKS": 4}, Color(1.0, 0.35, 0.65), 0.97, 0.85, "cdmx"],
	["EIFFEL OVER", {"WHO": "mina", "SKIN": "d6a57c", "HAIR": "1c1614", "FRAME": 4, "BARS": 2, "RIMS": 5, "CRANKS": 4, "CHAIN": 0, "TIRES": 7, "TOP": 0, "HEADWEAR": NO_HAT, "BOTTOM": 3, "SHOES": 0, "BAG": 3, "GLOVES": 2, "SOCKS": 10}, Color(0.4, 0.5, 1.0), 0.96, 0.5, "paris"],
	["FLATBUSH GORDON", {"WHO": "gus", "SKIN": "4f3022", "HAIR": "15100e", "FRAME": 6, "BARS": 7, "GRIPS": 10, "RIMS": 8, "CRANKS": 10, "CHAIN": 7, "TIRES": 8, "TOP": 8, "HEADWEAR": NO_HAT, "BOTTOM": 1, "SHOES": 1, "BAG": 1, "GLOVES": 4, "SOCKS": 7}, Color(1.0, 0.8, 0.1), 0.98, 0.95, "nyc"],
	["POLE POSITION", {"WHO": "walker", "SKIN": "e2af8d", "HAIR": "4a2c1c", "FRAME": 9, "BARS": 4, "GRIPS": 2, "RIMS": 0, "CRANKS": 6, "CHAIN": 2, "TIRES": 1, "TOP": 36, "HEADWEAR": 4, "BOTTOM": 0, "SHOES": 27, "BAG": 3, "GLOVES": 8, "SOCKS": 8}, Color(0.95, 0.25, 0.3), 0.95, 0.6, "warsaw"],
	["LISBON VOYAGE", {"WHO": "odarka", "SKIN": "a8744e", "HAIR": "2a1a14", "FRAME": 4, "BARS": 2, "RIMS": 9, "CRANKS": 2, "CHAIN": 5, "TIRES": 3, "TOP": 35, "HEADWEAR": 13, "BOTTOM": 4, "SHOES": 1, "BAG": 2, "GLOVES": 10, "SOCKS": 12}, Color(0.35, 0.6, 1.0), 0.97, 0.7, "lisbon"],
	["STEEL THE SHOW", {"WHO": "dave", "SKIN": "9c6844", "HAIR": "1c1412", "FRAME": 14, "BARS": 0, "RIMS": 3, "CRANKS": 9, "CHAIN": 4, "TIRES": 9, "TOP": 13, "HEADWEAR": 19, "BOTTOM": 1, "SHOES": 0, "BAG": 0, "GLOVES": 9, "SOCKS": 2}, Color(1.0, 0.75, 0.15), 0.96, 0.9, "pittsburgh"],
	["HILL REPEATER", {"WHO": "sol", "SKIN": "4a2c1e", "HAIR": "15100e", "FRAME": 9, "BARS": 10, "GRIPS": 4, "RIMS": 5, "CRANKS": 5, "CHAIN": 6, "TIRES": 4, "TOP": 25, "HEADWEAR": 36, "BOTTOM": 0, "SHOES": 2, "BAG": 3, "GLOVES": 3, "SOCKS": 8}, Color(0.4, 0.95, 0.5), 1.0, 0.3, "kigali"],
	["SEOUL SURVIVOR", {"WHO": "mina", "SKIN": "dfb48e", "HAIR": "17151a", "FRAME": 12, "BARS": 6, "GRIPS": 9, "RIMS": 4, "CRANKS": 4, "CHAIN": 1, "TIRES": 0, "TOP": 32, "HEADWEAR": 24, "BOTTOM": 2, "SHOES": 1, "BAG": 2, "GLOVES": 6, "SOCKS": 10}, Color(0.75, 0.55, 1.0), 0.99, 0.55, "seoul"],
	["VICTORIA PIQUE", {"WHO": "mina", "SKIN": "c8966e", "HAIR": "17151a", "FRAME": 13, "BARS": 10, "RIMS": 3, "CRANKS": 5, "CHAIN": 5, "TIRES": 6, "TOP": 34, "HEADWEAR": 3, "BOTTOM": 3, "SHOES": 0, "BAG": 1, "GLOVES": 5, "SOCKS": 1}, Color(0.95, 0.3, 0.35), 0.98, 0.75, "hongkong"],
	["VAL PARADIZZY", {"WHO": "sol", "SKIN": "9a6440", "HAIR": "1c1412", "FRAME": 5, "BARS": 0, "GRIPS": 8, "RIMS": 11, "CRANKS": 3, "CHAIN": 2, "TIRES": 2, "TOP": 30, "HEADWEAR": 0, "BOTTOM": 1, "SHOES": 1, "BAG": 2, "GLOVES": 7, "SOCKS": 7}, Color(1.0, 0.45, 0.6), 0.97, 0.9, "valparaiso"],
	["WILL SHIRE", {"WHO": "vik", "SKIN": "885a3a", "HAIR": "14100e", "FRAME": 9, "BARS": 6, "RIMS": 7, "CRANKS": 4, "CHAIN": 3, "TIRES": 4, "TOP": 27, "HEADWEAR": 2, "BOTTOM": 4, "SHOES": 2, "BAG": 0, "GLOVES": 2, "SOCKS": 11}, Color(1.0, 0.6, 0.25), 0.98, 0.8, "la"],
	["NERO BRAKES", {"WHO": "gus", "SKIN": "b57c58", "HAIR": "2a1c14", "FRAME": 2, "BARS": 2, "GRIPS": 10, "RIMS": 6, "CRANKS": 1, "CHAIN": 0, "TIRES": 1, "TOP": 41, "HEADWEAR": 5, "BOTTOM": 0, "SHOES": 3, "BAG": 1, "GLOVES": 1, "SOCKS": 9}, Color(0.9, 0.25, 0.25), 0.99, 0.65, "rome"]]
const FIELD := 10              # riders in a race, you included


const DYES := ["e8248c", "28b8d8", "52cc48", "7a3ae0", "d8242c", "ff7a1e", "2a52d8", "ece0c4", "f0d020", "c890e8"]


## A hair color for each of `n` riders, no two the same. "" is the one they were born with.
static func dyes(n: int) -> Array:
	var bright := DYES.duplicate()
	bright.shuffle()
	var out := range(n).map(func(i: int) -> String: return bright[i / 2] if i % 2 else "")
	out.shuffle()
	return out


static func outfit(k: int, dye := "") -> Dictionary:
	return ROSTER[k][1] if dye == "" else ROSTER[k][1].merged({"HAIR": dye}, true)


const TONES := [0.145, 0.26, 0.467]            # where deep skin ends, then brown, then medium, by luminance

## The number of whoever is from there.
static func from(city: String) -> int:
	return ROSTER.find_custom(func(r: Array) -> bool: return r[5] == city)


## Who turns up: whoever lives here, and as many of the others as fit, leaving out `but`. Returns numbers in ROSTER, in no particular order.
static func lineup(city: String, but := -1) -> Array:
	return field([city], but)


## The same for a whole cup: everybody from any of these cities.
static func field(cities: Array, but := -1) -> Array:
	var home := range(ROSTER.size()).filter(func(k: int) -> bool: return ROSTER[k][5] in cities and k != but)
	var away := range(ROSTER.size()).filter(func(k: int) -> bool: return not ROSTER[k][5] in cities and k != but)
	var all := []
	while not mixed(all):
		away.shuffle()
		all = (home + away).slice(0, FIELD - 1)
	all.shuffle()
	return all


## At least five different bodies, two of them women's, three of the four skin tone bands, and between three and six riders with brown skin or darker.
static func mixed(field: Array) -> bool:
	var bodies := {}
	var tones := {}
	var dark := 0
	for k in field:
		var tone := TONES.bsearch(Color(ROSTER[k][1].SKIN).srgb_to_linear().get_luminance())
		bodies[ROSTER[k][1].WHO] = true
		tones[tone] = true
		dark += int(tone < 2)
	return bodies.size() >= 5 and ["sol", "mina", "odarka", "saba"].filter(func(w: String) -> bool: return w in bodies).size() >= 2 and tones.size() >= 3 and dark >= 3 and dark <= 6


const CHASE_FROM := 6.0        # metres behind you where a rival starts to find extra speed, and where it tops out
const CHASE_TO := 90.0
const EASE_FROM := 15.0        # the same for easing off ahead of you
const EASE_TO := 130.0
const KEEN := 0.6              # how far the field raises its game to match a faster bike than its own

const CROWDED := 5.0 / (FIELD - 1)      # of nine rivals, only as many come looking for a fight as when there were five
const HOPS := 0.8              # how often they get over something lying in the road that they could not get round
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
var _judged := {}         # what is lying ahead and has been jumped, or not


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
	var way: Vector2 = b.race.crowd.way_through(b.pos + f * maxf(v * 0.9, 5.0))      # on a street full of people: where they leave room
	if way != Vector2.INF:
		_lane_goal = offset_of(way) + (temper - 0.6) * 1.6
		_lane_timer = 0.3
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
	for q in b.race.crowd.near(b.pos + f * 9.0, 9.0):
		var d: Vector2 = q.pos - b.pos
		var ttc := d.dot(f) / maxf(v, 1.0)
		if ttc < 0.0 or ttc > 1.2 or q.state in [Crowd.P.DOWN, Crowd.P.RISE]: continue
		for i in lines.size():
			if absf(lines[i] - lane - d.dot(r)) < 0.8:
				cost[i] += 2.4 - 1.4 * ttc
				if i == 1: threat = true
	var lying: Array = b.race.bikes.filter(func(o: Bike) -> bool: return o != b and o.lying() and o.pos.distance_to(b.pos) < 24.0)
	lying += b.race.crowd.near(b.pos + f * 6.0, 9.0).filter(func(q: Crowd.Ped) -> bool: return q.state == Crowd.P.DOWN)
	if lying.is_empty(): _judged.clear()
	for o in lying:
		var d: Vector2 = (o.middle() if o is Bike else o.pos) - b.pos
		var fwd := d.dot(f)
		if fwd < 0.0 or fwd > v * 1.6: continue
		for i in lines.size():
			if absf(lines[i] - lane - d.dot(r)) < 1.1:
				cost[i] += 2.6
				if i == 1: threat = true
		if absf(d.dot(r)) < 1.0 and fwd < 1.3 + v * 0.15 and not o in _judged:      # too late to go round
			_judged[o] = true
			if randf() < HOPS: b.jump(randf() * Bike.HOP_TIME * 0.5)
	if threat or cost[0] > 2.0:
		var best := 0
		for i in lines.size():
			if cost[i] < cost[best]: best = i
		_lane_goal = lines[best]
		_lane_timer = 0.7
		lane = move_toward(lane, _lane_goal, 0.10)
		if close and cost[best] > 1.5: _brake = 0.7
