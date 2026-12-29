class_name LevelSf
## San Francisco: up Market from the Ferry Building, through the Castro, over the Divisadero hills, out Lombard,
## the winding road through the Presidio, and across the Golden Gate Bridge into the fog.

const NAME := "SAN FRANCISCO"
const FOLK := {"STARTUP GUY": 5, "JOGGER": 3, "PUNK": 3, "COWBOY": 0}
const PLACE := "SAN FRANCISCO, CA"
const FACTS := "3.3 KM, HILLS UP TO 24%"
const TERRAIN := "HILLY"
const FLAVOR := ["EVERY HILL IS PERSONAL. THE", "FOG HAS A NAME. THE CARS", "DRIVE THEMSELVES, BADLY.", "FINISH ON THE GOLDEN GATE."]
const LATLON := Vector2(37.77, -122.42)      # where the star goes on the menu globe
const MOOD := 2
const VIEW := 520.0
const TREES := ["Oak", "Oak", "Palm"]
const WEDGE := true
const BUS := {"bus_side": "bus_side_sf", "bus_front": "bus_front_sf"}
const ART := {
	"upper": {"downtown": ["f_ribbon", "f_office", "f_glass", "f_brick", "f_glass2"], "soma": ["f_brick", "f_office", "f_ribbon"], "castro": ["f_vict", "f_vict", "f_stucco"], "vict": ["f_vict"], "marina": ["f_stucco", "f_stucco", "f_vict"]},
	"shop": {"downtown": ["s_lobby", "s_sf6", "s_sf4", "s_lobby"], "soma": ["s_sf3", "s_sf5", "s_sf6", "s_sf4"], "castro": ["s_sf1", "s_sf2", "s_sf3", "s_sf1"], "vict": ["s_vict"], "marina": ["s_vict", "s_vict", "s_sf5"]},
	"floors": {"downtown": [3, 10], "soma": [1, 4], "castro": [1, 2], "vict": [2, 2], "marina": [1, 2]},
	"signs": [18, 23], "murals": [6, 8], "neon": ["castro", "soma"], "painted": ["soma", "castro"], "towers": 110.0, "grime": 0.09,
	"paint": {"soma": [0.24, 0.4, 0.22, 0.1, 0.28], "castro": [0.1, 0.22, 0.0, 0.05, 0.0], "downtown": [0.05, 0.14, 0.0, 0.1, 0.24]},
	"pride": Vector2(-300, 150)}           # the crossing with rainbow crosswalks

const NS := [["DIVISADERO", -480.0, -450.0, 150.0, 8.0], ["CASTRO", -300.0, -450.0, 150.0, 8.0], ["VAN NESS", -80.0, -450.0, 150.0, 8.0],
	["POWELL", 120.0, -450.0, 150.0, 8.0], ["3RD", 300.0, -450.0, 150.0, 8.0], ["EMBARCADERO", 500.0, -450.0, 150.0, 8.0]]
const EW := [["LOMBARD", -450.0, -640.0, 500.0, 8.0], ["CALIFORNIA", -300.0, -480.0, 500.0, 8.0], ["GEARY", -150.0, -480.0, 500.0, 8.0],
	["MARKET", 0.0, -480.0, 500.0, 10.0], ["18TH", 150.0, -480.0, 500.0, 8.0]]
# height of each north-south street, then what each cross street adds
const HILLS := [[[-480.0, 14.0], [-300.0, 10.0], [-80.0, 3.0], [120.0, 6.0], [300.0, 1.0], [500.0, 0.0]],
	[[-450.0, 0.0], [-300.0, 20.0], [-150.0, 9.0], [0.0, 0.0], [150.0, 8.0]]]

const ROUTE := [Vector2(470, 0), Vector2(-300, 0), Vector2(-300, 150), Vector2(-480, 150), Vector2(-480, -450), Vector2(-740, -450),
	Vector2(-830, -540), Vector2(-960, -560), Vector2(-1040, -660), Vector2(-1170, -670), Vector2(-1250, -740), Vector2(-1810, -1160)]
const LEG_NAMES := ["MARKET ST", "CASTRO ST", "18TH ST", "DIVISADERO ST", "LOMBARD ST", "THE PRESIDIO", "THE PRESIDIO", "THE PRESIDIO", "THE PRESIDIO", "THE PRESIDIO", "GOLDEN GATE BRIDGE"]
const LEG_SIGNS := [14, 15, 16, 17, 18, 19, 19, 19, 19, 19, 20]
const LEG_HALF := [10.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -640.0
const RAIL_STREET := 0
const BRIDGE := 10                         # ROUTE point where the bridge starts
const TOWERS := [180.0, 660.0]             # metres along the bridge
const RAIL_PROFILE := [[0.0, 14.0], [430.0, 52.0], [700.0, 46.0], [960.0, 49.0], [1220.0, 46.0]]

const BLOCKS := [
	[-472, -308, -442, -308, "vict", "NESW"], [-292, -88, -442, -308, "vict", "NESW"], [-72, 112, -442, -308, "vict", "NESW"], [128, 292, -442, -308, "vict", "NESW"], [308, 492, -442, -308, "soma", "NESW"],
	[-472, -308, -292, -158, "vict", "NESW"], [-292, -88, -292, -158, "vict", "NESW"], [-72, 112, -292, -158, "downtown", "NESW"], [128, 292, -292, -158, "downtown", "NESW"], [308, 492, -292, -158, "downtown", "NESW"],
	[-472, -308, -142, -10, "vict", "NESW"], [-292, -88, -142, -10, "castro", "NESW"], [-72, 112, -142, -10, "downtown", "NESW"], [128, 292, -142, -10, "soma", "NESW"], [308, 492, -142, -10, "downtown", "NESW"],
	[-472, -308, 10, 142, "castro", "NSW"], [-292, -88, 10, 142, "castro", "NESW"], [-72, 112, 10, 142, "soma", "NESW"], [128, 292, 10, 142, "soma", "NESW"], [308, 492, 10, 142, "downtown", "NESW"],
	[-560, -496, -512, -458, "marina", "S"], [-496, -464, -512, -458, "plaza", ""], [-464, 508, -512, -458, "marina", "S"], [-640, -560, -530, -458, "park", ""], [-640, -488, -442, -388, "marina", "N"], [-542, -488, -388, 212, "vict", "E"],
	[-488, 508, 158, 212, "castro", "N"], [508, 538, -512, 212, "plaza", ""]]


## s = metres along the road out of town
static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	for x in range(-2700, 1000, 50):                                      # the bay and the ocean
		for z in range(-2100, 400, 50):
			if x < -640 or z < -500 or x >= 500:
				c.quad(Vector3(x, -3, z + 50), Vector3(x + 50, -3, z + 50), Vector3(x + 50, -3, z), Vector3(x, -3, z), "water", Rect2(0, 0, 4, 4))
	c._wall(Vector3(538, -3, 212), Vector3(538, -3, -512), 3.15, "curb", Vector2(8, 4), 16.0)
	_downtown(c)
	_castro(c)
	_presidio(c)
	_bridge(c)
	for r in [Rect2(-642, -540, 84, 9.5), Rect2(-559.5, -540, 1100, 27.5), Rect2(-642, -387.5, 99.5, 9), Rect2(-552, -387.5, 9.5, 600)]: c.map.add_rect(r)      # behind the last buildings
	c._landmark("SutroHill", Vector3(-900, 4, 130), Vector2.ZERO)
	c._landmark("CoitHill", Vector3(390, -1, -640), Vector2.ZERO)
	c._landmark("Alcatraz", Vector3(-400, -14, -1010), Vector2.ZERO)
	for r in [Rect2(536, -520, 10, 740), Rect2(-560, -494, 1100, 8), Rect2(-650, -540, 95, 14), Rect2(-560, 190, 1100, 8), Rect2(-530, -390, 8, 600), Rect2(-650, -412, 122, 8)]:
		c.map.add_rect(r)


static func _downtown(c: City) -> void:
	c._landmark("FerryBuilding", Vector3(551, 0, 0), Vector2(26, 112), 1.0, -PI / 2)
	c._landmark("Pyramid", Vector3(210, 0.15, -76), Vector2(42, 42), 0.95)
	c._landmark("GlassBullet", Vector3(210, 0.15, 76), Vector2(34, 34))
	for z in range(-430, 205, 24):                                        # palms along the Embarcadero
		if absf(z) > 13 and absf(z - 150) > 12 and absf(z + 150) > 12 and absf(z + 300) > 12: c.prop("Palm", Vector3(512, 0.15, z), z * 1.7, 0.3, 1.0)
	for p in [Vector3(100, 0.15, -12.7), Vector3(-196, 0.15, -302.0 - 8.7 - 2.0)]:
		c.prop("CableCar", p, PI / 2)
		c.map.add_rect(Rect2(p.x - 4.2, p.z - 1.2, 8.4, 2.4))
	for p in [Vector3(-9.8 + 120, 0.15, -120), Vector3(309.8, 0.15, 60)]: c.prop("Dumpster", p, 0, 1.0)


static func _castro(c: City) -> void:
	var lot := Rect2(-472, 10, 164, 132).grow(-City.WALK)                 # the theatre gets a gap in the row of shops
	c._frontage(lot, "E", lot.position.y + 16.0, 64.5, 16.0, "castro")
	c._frontage(lot, "E", 87.5, lot.end.y - 16.0, 16.0, "castro")
	c._landmark("CastroTheatre", Vector3(-321.4, 0.15, 76), Vector2.ZERO, 1.0, PI / 2)
	c.map.add_rect(Rect2(-338, 64.5, 25.5, 23))
	for z in range(24, 140, 19):
		c.prop("PrideFlag", Vector3(-308.8, 0.15, z), PI, 0.16)
		c.prop("PrideFlag", Vector3(-291.2, 0.15, z), 0.0, 0.16)
	for x in range(-280, -100, 26): c.prop("PrideFlag", Vector3(x, 0.15, 10.8), PI / 2, 0.16)


static func _presidio(c: City) -> void:
	c._landmark("FineArts", Vector3(-600, 0.15, -498), Vector2.ZERO, 0.75)
	c.map.add_circle(Vector2(-600, -498), 12.5)
	c.map.add_circle(Vector2(-600, -477), 14.5)
	var south := Rect2(-1456, -1004, 816, 804)
	var north := Rect2(-2620, -1920, 1044, 1200)
	var land := func(s: float, p: Vector2) -> float:                      # coastline, and cliffs at both ends of the bridge
		var u := s - CityMap.bridge_s
		var shore := 0.0
		if p.x > -1500.0: shore = minf(p.x - south.position.x, p.y - south.position.y)
		else: shore = minf(minf(p.x - north.position.x, north.end.x - p.x), minf(p.y - north.position.y, north.end.y - p.y))
		shore -= 22.0 + 14.0 * sin(p.x * 0.021) + 12.0 * sin(p.y * 0.027 + 1.0)
		return minf(1.0 - smoothstep(-25.0, 45.0, u) + smoothstep(700.0, 790.0, u), smoothstep(0.0, 75.0, shore)) * (smoothstep(0.0, 45.0, maxf(-668.0 - p.x, p.y + 550.0)) if p.x > -1500.0 else 1.0)
	c.mountain_road([south, north], 22.0, "meadow", "cliff",
		[["Cypress", 0.36], ["Eucalyptus", 0.50], ["Boulder", 0.14]], 1700, 13.0, land)
	var y := CityMap.rail_height(CityMap.line_s[CityMap.rail_i])
	for side in [-1.0, 1.0]:                                              # gateposts
		c.box(Rect2(-645, -450 + side * 11.2 - 1.2, 2.4, 2.4), y - 1.0, 6.0, "granite", Vector2(8, 8), "roof")
		c.box(Rect2(-645.4, -450 + side * 11.2 - 1.6, 3.2, 3.2), y + 5.0, 0.6, "noise#d8ccb4", Vector2(4, 4), "noise#d8ccb4")
		c.map.add_rect(Rect2(-645, -450 + side * 11.2 - 1.2, 2.4, 2.4))
	for k in [[150.0, 34.0], [195.0, 34.0], [330.0, -36.0], [375.0, -36.0], [520.0, 36.0]]:      # old officers' quarters
		var at := CityMap.line_point(CityMap.line_s[CityMap.rail_i] + k[0])
		var d: Vector2 = at[1]
		var p: Vector2 = at[0] + Vector2(-d.y, d.x) * k[1]
		var face := Vector2(d.y, -d.x) * signf(k[1])
		c._landmark("Barracks", Vector3(p.x, c.terrain.call(p) - 1.0, p.y), Vector2.ZERO, 1.0, atan2(face.x, face.y))


## Height of the main cable above the deck, u metres along the bridge.
static func _cable(u: float) -> float:
	if u < TOWERS[0]: return 3.0 + 93.0 * pow(maxf(u, 0.0) / TOWERS[0], 1.7)
	if u > TOWERS[1]: return 3.0 + 93.0 * pow(clampf((TOWERS[1] + TOWERS[0] - u) / TOWERS[0], 0.0, 1.0), 1.7)
	var half: float = (TOWERS[1] - TOWERS[0]) / 2.0
	return 9.0 + 87.0 * pow((u - TOWERS[0] - half) / half, 2.0)


static func _bridge(c: City) -> void:
	var end := CityMap.line_s[-1]
	var at := func(u: float, lat: float, up: float) -> Vector3:
		var s := minf(CityMap.bridge_s + u, end)
		var d := CityMap.leg_dir(CityMap.FINISH)
		var p: Vector2 = CityMap.line_point(s)[0] + Vector2(-d.y, d.x) * lat
		return Vector3(p.x, CityMap.rail_height(s) + up, p.y)
	var length := end - CityMap.bridge_s
	var n := int(length / 6.0)
	var w := length / n
	for i in n:
		var u := i * w
		var v := u + w
		for side in [-1.0, 1.0]:
			var a: float = minf(side * 8.0, side * 14.8)
			var b: float = maxf(side * 8.0, side * 14.8)
			c.quad(at.call(u, a, 0.0), at.call(u, b, 0.0), at.call(v, b, 0.0), at.call(v, a, 0.0), "sidewalk", Rect2(0, u / 4.0, 1.7, w / 4.0))
			for r in [[9.75, 0.0, 1.15, "gg_rail"], [14.7, 0.0, 1.3, "gg_rail"], [14.8, -7.0, 0.0, "gg_truss"]]:
				var tile := 1.3 if r[3] == "gg_rail" else 14.0
				c.quad(at.call(u, side * r[0], r[1]), at.call(v, side * r[0], r[1]), at.call(v, side * r[0], r[2]), at.call(u, side * r[0], r[2]), r[3], Rect2(u / tile, 0, w / tile, 1))
				c.quad(at.call(v, side * r[0], r[1]), at.call(u, side * r[0], r[1]), at.call(u, side * r[0], r[2]), at.call(v, side * r[0], r[2]), r[3], Rect2(u / tile, 0, w / tile, 1))
			c.beam(at.call(u, side * 12.2, _cable(u)), at.call(v, side * 12.2, _cable(v)), 0.9, "gg")
			if i % 3 == 0 and _cable(u) > 5.0 and absf(u - TOWERS[0]) > 5.0 and absf(u - TOWERS[1]) > 5.0:
				c.beam(at.call(u, side * 12.2, 0.0), at.call(u, side * 12.2, _cable(u)), 0.2, "gg")
			if i % 8 == 4:
				var f := CityMap.leg_dir(CityMap.FINISH)
				c.prop("StreetLight", at.call(u, side * 10.3, 0.0), atan2(-f.x, -f.y) + (PI if side > 0.0 else 0.0))
		c.quad(at.call(v, -14.8, -0.6), at.call(v, 14.8, -0.6), at.call(u, 14.8, -0.6), at.call(u, -14.8, -0.6), "gg", Rect2(0, 0, 6, 1), Color(0.6, 0.55, 0.65))
	var f := CityMap.leg_dir(CityMap.FINISH)
	for u in TOWERS: c._landmark("GGTower", at.call(u, 0.0, 0.0), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	for k in 26:                                                          # the fog pours in under the deck
		var p: Vector3 = at.call(c.rng.randf_range(20.0, 760.0), c.rng.randf_range(-260.0, 200.0), 0.0)
		var r := c.rng.randf_range(70.0, 130.0)
		p.y = c.rng.randf_range(4.0, 32.0)
		c.quad(p + Vector3(-r, 0, r), p + Vector3(r, 0, r), p + Vector3(r, 0, -r), p + Vector3(-r, 0, -r), "@fog")
