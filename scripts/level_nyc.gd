class_name LevelNyc
## New York the hard way round: Brooklyn brownstones, the Bridge at sunset, all of Fifth Avenue, a lap of nobody's business through
## Central Park, and Broadway down to the big screens of Times Square.

const NAME := "NEW YORK"
const FOLK := {"DJ": 4, "OFFICE GUY": 3, "FOREMAN": 3, "COWBOY": 1}
const PLACE := "NEW YORK, NY"
const FACTS := "2.8 KM, FLAT, ONE BRIDGE"
const FLAVOR := ["BROOKLYN TO TIMES SQUARE,", "THE LONG WAY, THROUGH THE", "PARK. EVERYONE IS LATE AND", "IT IS YOUR FAULT."]
const LATLON := Vector2(40.71, -74.0)
const MOOD := 14
const VIEW := 480.0
const LIT := 2000.0
const ROADS := {"MALL": "asphalt"}
const TREES := ["Oak", "HotDogs", "Hydrant", "Steam"]
const BUS := {"bus_side": "bus_side_nyc", "bus_front": "bus_front_nyc", "ad_0": "ad_26"}
const CARS := {"Robotaxi": "YellowCab", "Sedan": "YellowCab"}
const ART := {
	"upper": {"downtown": ["f_setback", "f_glass", "f_limestone", "f_office"], "timessq": ["f_glass2", "f_setback", "f_glass"], "uptown": ["f_limestone", "f_limestone", "f_setback"], "brownstone": ["f_brownstone"], "shops": ["f_tenement", "f_tenement", "f_brownstone"]},
	"shop": {"downtown": ["s_lobby", "s_nyc3", "s_nyc5"], "timessq": ["s_ts1", "s_ts2"], "uptown": ["s_lobby", "s_nyc5", "s_nyc6", "s_nyc3"], "brownstone": ["s_stoop"], "shops": ["s_nyc1", "s_nyc2", "s_nyc4", "s_nyc3", "s_nyc6"]},
	"floors": {"downtown": [6, 14], "timessq": [7, 13], "uptown": [4, 9], "brownstone": [2, 3], "shops": [2, 4]},
	"tint": {"f_brownstone": ["ffffff", "f0d8c8", "d8b8a8", "ffe8d8"], "f_tenement": ["ffffff", "f0e0d0", "e0c8b8"]},
	"front": {"f_brownstone": ["Stoop"]}, "bump": {"Stoop": [-1.8, 0.9, 0.95]}, "top": {"f_tenement": ["WaterTower"], "f_setback": ["WaterTower"], "f_limestone": ["WaterTower"]}, "narrow": ["brownstone"],
	"signs": [90, 95], "ads": [26, 27], "murals": [42, 44], "neon": ["timessq", "shops"], "painted": ["shops"], "towers": 190.0, "grime": 0.11, "boards": ["uptown"],
	"paint": {"shops": [0.28, 0.45, 0.22, 0.1, 0.26], "brownstone": [0.0, 0.12, 0.0, 0.0, 0.0], "downtown": [0.1, 0.25, 0.0, 0.12, 0.2], "timessq": [0.08, 0.2, 0.0, 0.1, 0.0], "uptown": [0.0, 0.08, 0.0, 0.06, 0.0]}}

# Manhattan stops at the river and Brooklyn starts on the other side, so the streets are shorter than the grid
const COLS := [["BROADWAY", -300.0, 0, 0, 8.0], ["SEVENTH", -90.0, 0, 0, 8.0], ["FIFTH", 120.0, 0, 0, 8.0], ["BOWERY", 300.0, 0, 0, 8.0]]
const NS := [["BROADWAY", -300.0, -700.0, -20.0, 8.0], ["COURT ST", -300.0, 250.0, 510.0, 8.0], ["MALL", -190.0, -450.0, -330.0, 7.0], ["SEVENTH AVE", -90.0, -330.0, -20.0, 8.0], ["SMITH ST", -90.0, 250.0, 510.0, 8.0],
	["MALL", 10.0, -620.0, -450.0, 7.0], ["FIFTH AVE", 120.0, -700.0, -20.0, 8.0], ["FLATBUSH AVE", 120.0, 250.0, 510.0, 8.0], ["BROOKLYN BRIDGE", 300.0, -700.0, 510.0, 8.0]]
const ROWS := [["110TH ST", -700.0, -300.0, 300.0, 8.0], ["86TH ST", -510.0, 120.0, 300.0, 8.0], ["59TH ST", -330.0, -300.0, 300.0, 8.0], ["42ND ST", -180.0, -300.0, 300.0, 8.0],
	["CANAL ST", -20.0, -300.0, 300.0, 8.0], ["FRONT ST", 250.0, -300.0, 300.0, 8.0], ["FULTON ST", 380.0, -300.0, 300.0, 8.0], ["ATLANTIC AVE", 510.0, -300.0, 300.0, 8.0]]
const EW := [ROWS[0], ["MALL", -620.0, 10.0, 120.0, 7.0], ROWS[1], ["MALL", -450.0, -190.0, 10.0, 7.0], ROWS[2], ROWS[3], ROWS[4], ROWS[5], ROWS[6], ROWS[7]]
const HILLS := []

const ROUTE := [Vector2(-265, 510), Vector2(120, 510), Vector2(120, 380), Vector2(300, 380), Vector2(300, -20), Vector2(120, -20), Vector2(120, -620),
	Vector2(10, -620), Vector2(10, -450), Vector2(-190, -450), Vector2(-190, -330), Vector2(-300, -330), Vector2(-300, -75)]
const LEG_NAMES := ["ATLANTIC AVENUE", "FLATBUSH AVENUE", "FULTON STREET", "BROOKLYN BRIDGE", "CANAL STREET", "FIFTH AVENUE", "CENTRAL PARK", "CENTRAL PARK", "CENTRAL PARK", "CENTRAL PARK", "59TH STREET", "BROADWAY"]
const LEG_SIGNS := [121, 122, 123, 124, 125, 126, 127, 127, 127, 127, 128, 129]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 7.0, 7.0, 7.0, 7.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-82, -172), Vector2(128, -322)]
const LAKE := Rect2(-165, -585, 140, 38)
const DRIVES := [Rect2(3, -627, 109, 14), Rect2(3, -627, 14, 184), Rect2(-197, -457, 214, 14), Rect2(-197, -457, 14, 119)]          # through the park
const PATHS := [LAKE]
const RUNOUT := 50.0
const RAIL_X := -INF
const BRIDGE := -1
const NORTH_BANK := 60.0
const SOUTH_BANK := 12.0

static var BLOCKS := CityMap.grid(COLS, ROWS, {"*": "downtown", "0,0": "none", "1,0": "none", "0,1": "none", "1,1": "none", "2,0": ["uptown", "NES"], "2,1": "uptown", "0,2": ["timessq", "NES"], "1,2": "downtown", "2,2": ["downtown", "NES"], "0,3": ["timessq", "NES"], "2,3": ["downtown", "NE"],
	"0,4": "none", "1,4": "none", "2,4": "none", "0,5": "brownstone", "1,5": "shops", "2,5": "shops", "0,6": "brownstone", "1,6": "brownstone", "2,6": "shops",
	"N": "uptown", "E": [[-708.0, -28.0, "uptown", "W"], [-28.0, 48.0, "plaza", ""], [230.0, 518.0, "shops", "W"]],
	"W": [[-708.0, -486.0, "uptown", "E"], [-486.0, -414.0, "plaza", ""], [-414.0, -356.0, "uptown", "E"], [-356.0, 48.0, "plaza", ""], [230.0, 518.0, "brownstone", "E"]],
	"S": [[-900.0, -190.0, "brownstone", "N"], [-190.0, 82.0, "plaza", ""], [82.0, 900.0, "shops", "N"]]}) + [
	[-292, 112, -692, -627, "park", ""], [17, 112, -613, -338, "park", ""], [-292, 3, -627, -457, "park", ""], [-183, 17, -443, -338, "park", ""], [-292, -197, -457, -338, "park", ""], [-308, 292, -12, 48, "plaza", ""], [-308, 292, 230, 242, "plaza", ""]]


static func dress(c: City) -> void:
	c.edges()
	c.river(4, -1400.0, 1300.0, "ashlar", "gg_rail#707480", NORTH_BANK, SOUTH_BANK)
	_brooklyn(c)
	_downtown(c)
	_park(c)
	_times_square(c)
	c.backdrop(Rect2(-560, -900, 1100, 130), ["f_tenement", "f_limestone"], 14, 40)
	c.backdrop(Rect2(370, -700, 260, 640), ["f_limestone", "f_setback", "f_glass"], 20, 130)
	c.backdrop(Rect2(-640, -330, 260, 330), ["f_setback", "f_glass", "f_glass2"], 40, 190)
	c.backdrop(Rect2(-620, -700, 250, 340), ["f_limestone", "f_brownstone"], 16, 50)
	c.backdrop(Rect2(370, 240, 260, 320), ["f_tenement", "f_brownstone", "f_glass"], 10, 60)
	c.backdrop(Rect2(-640, 250, 260, 300), ["f_tenement", "f_brownstone"], 10, 26)


static func _brooklyn(c: City) -> void:
	c._landmark("WonderWheel", Vector3(-150, 0.15, 552), Vector2(34, 12), 1.0, PI)
	c._landmark("Coaster", Vector3(-55, 0.15, 548), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-106, 541, 102, 12))
	c._landmark("Parachute", Vector3(40, 0.15, 550), Vector2(12, 12))
	for x in range(-180, 80, 13): c.prop("HotDogs" if x % 3 else "Oak", Vector3(x, 0.15, 524), x, 0.6)
	c._landmark("BrooklynBridge", Vector3(300, 0, 139), Vector2.ZERO)
	for z in [83.0, 195.0]: for s in [-1.0, 1.0]: c.map.add_rect(Rect2(300 + s * 14.4 - 4.2, z - 6.6, 8.4, 13.2))
	for k in 24: c.prop("Oak", Vector3(-290 + k * 24, 0.15, 236), k, 0.4, 0.9)
	c.box(Rect2(-640, 60, 70, 70), -5.0, 5.4, "ashlar", Vector2(8, 5), "grass")          # Liberty Island, rather closer than usual
	c._landmark("Liberty", Vector3(-605, 0.4, 95), Vector2.ZERO, 1.15, PI / 2)
	c.glide("OrangeFerry", Vector3(-900, -4, 175), Vector3(120, -4, 175), 80.0, 6.0)


static func _downtown(c: City) -> void:
	c._landmark("OneWorld", Vector3(-20, 0, 20), Vector2(43, 43))
	for r in [[Rect2(-150, -4, 38, 44), 150.0, "f_setback"], [Rect2(36, -2, 34, 42), 118.0, "f_glass"], [Rect2(150, -4, 40, 44), 172.0, "f_setback"], [Rect2(206, 0, 32, 38), 128.0, "f_glass2"], [Rect2(-222, 0, 34, 36), 96.0, "f_limestone"]]:
		c.tower(r[0], 0.0, r[1], r[2])
		c.map.add_rect(r[0])
	for x in [84, 98, 112, 126, 140, 250, 262, 274, -170, -180]: c.prop("Oak", Vector3(x, 0.15, 14 + absi(x) % 5 * 5), x, 0.4, 1.1)
	c._landmark("Rat", Vector3(103, 0.15, 0), Vector2(6, 5), 1.0, PI)
	c._landmark("EmpireState", Vector3(12, 0, -98), Vector2(60, 44))
	c._landmark("Flatiron", Vector3(150, 0.15, -64), Vector2.ZERO)
	c.map.add_rect(Rect2(134, -92, 32, 26))
	c.map.add_rect(Rect2(141, -66, 18, 32))
	var lot := c.block_at(2, 3).grow(-City.WALK)
	c._frontage(lot, "W", lot.position.y + 16.0, -96.0, 16.0, "downtown")
	c._frontage(lot, "S", 174.0, lot.end.x - 16.0, 16.0, "downtown")
	c.front_gap(c.block_at(2, 2), "W", -304.0, -262.0, "downtown")
	c._landmark("StPats", Vector3(134, 0.15, -283), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(134, -299, 48, 32))
	c._landmark("Chrysler", Vector3(243, 0, -232), Vector2(44, 44))
	c.front_gap(c.block_at(2, 0), "W", -648.0, -572.0, "uptown")
	c._landmark("Guggenheim", Vector3(152, 0.15, -622), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_circle(Vector2(152, -622), 17.0)
	c.map.add_rect(Rect2(134, -608, 40, 32))
	for s in CityMap.LEG_NAMES.size():                                   # stairs down to the trains, near the corners
		if s in [3, 6, 7, 8, 9]: continue
		var d := CityMap.leg_dir(s + 1)
		var p: Vector2 = ROUTE[s + 1] - d * 36.0 + d.orthogonal() * 11.0 * (1.0 if s % 2 else -1.0)
		if not c.map.blocked(p): c.prop("Subway", Vector3(p.x, 0.15, p.y), atan2(d.x, d.y), 1.4)


static func _park(c: City) -> void:
	c.sea(LAKE, -0.35)
	for w in [[LAKE.position, Vector2(LAKE.end.x, LAKE.position.y)], [Vector2(LAKE.end.x, LAKE.position.y), LAKE.end], [LAKE.end, Vector2(LAKE.position.x, LAKE.end.y)], [Vector2(LAKE.position.x, LAKE.end.y), LAKE.position]]:
		c._wall(Vector3(w[0].x, -0.4, w[0].y), Vector3(w[1].x, -0.4, w[1].y), 0.55, "schist", Vector2(4, 1), 8.0)
	c.map.add_rect(LAKE)
	c._landmark("BowBridge", Vector3(-62, 0.1, -566), Vector2.ZERO, 1.0, PI / 2)
	c._landmark("Bethesda", Vector3(37, 0.15, -428), Vector2.ZERO, 1.0, -PI * 0.75)
	c.map.add_circle(Vector2(37, -428), 10.2)
	c._landmark("Belvedere", Vector3(-76, 0.1, -500), Vector2(32, 24))
	for r in DRIVES:                                          # lamps along the drives
		var ns: bool = r.size.y > r.size.x
		var n := int((r.size.y if ns else r.size.x) / 24.0)
		for k in n:
			var t: float = (k + 0.5) * 24.0
			var side := 1.0 if k % 2 else -1.0
			var p: Vector2 = Vector2(r.get_center().x + side * 8.2, r.position.y + t) if ns else Vector2(r.position.x + t, r.get_center().y + side * 8.2)
			if not CityMap.on_road(p): c.prop("StreetLight", Vector3(p.x, 0.15, p.y), (PI if side > 0 else 0.0) if ns else (PI / 2 if side > 0 else -PI / 2), 0.16)
	for r in DRIVES:                                          # and a row of old trees behind them
		var ns: bool = r.size.y > r.size.x
		for side in [-1.0, 1.0]:
			var m: Vector2 = r.get_center()
			var a := Vector2(m.x + side * 11.5, r.position.y + 4) if ns else Vector2(r.position.x + 4, m.y + side * 11.5)
			var b := Vector2(a.x, r.end.y - 4) if ns else Vector2(r.end.x - 4, a.y)
			var n := int(a.distance_to(b) / 11.0)
			for k in n + 1:
				var p := a.lerp(b, float(k) / n)
				if DRIVES.any(func(o: Rect2) -> bool: return o.grow(3.0).has_point(p)) or LAKE.grow(2.0).has_point(p) or p.distance_to(Vector2(37, -428)) < 14.0 or not Rect2(-284, -686, 388, 342).has_point(p): continue
				c.prop("Oak", Vector3(p.x, 0.15, p.y), k * 2.1, 0.5, c.rng.randf_range(1.35, 1.8))
	for k in 380:
		var p := Vector2(c.rng.randf_range(-284, 104), c.rng.randf_range(-684, -346))
		if LAKE.grow(4.0).has_point(p) or p.distance_to(Vector2(37, -428)) < 17.0 or Rect2(-98, -518, 44, 36).has_point(p): continue
		if DRIVES.any(func(r: Rect2) -> bool: return r.grow(5.2).has_point(p)): continue
		if Rect2(-160, -410, 110, 50).has_point(p): continue            # Sheep Meadow
		c.prop("Oak", Vector3(p.x, 0.15, p.y), k, 0.45, c.rng.randf_range(0.9, 1.7))
	c._landmark("SanRemo", Vector3(-334, 0, -450), Vector2(26, 58), 1.0, PI / 2)
	c._landmark("Columbus", Vector3(-331, 0.15, -330), Vector2(9, 9), 1.0, PI / 2)


static func _times_square(c: City) -> void:
	var k := 0
	for z in range(0, 11):                                               # the west side of Broadway is all screens
		c.prop("Screens%d" % (k % 3), Vector3(-313, 0.15, -290.0 + z * 25.2), PI / 2, 0.0, 1.0)
		k += 1
	c.map.add_rect(Rect2(-333, -303, 20, 280))
	for z0 in [-289.0, -139.0]:
		for i in 4:
			c.prop("Screens%d" % ((k + 1) % 3), Vector3(-287, 0.15, z0 + i * 25.2), -PI / 2, 0.0, 1.0)
			k += 1
		c.map.add_rect(Rect2(-287, z0 - 12.5, 20, 101))
	c._landmark("TimesTower", Vector3(-300, 0.15, 20), Vector2(22, 31), 1.0, PI)
	c._landmark("RedSteps", Vector3(-268, 0.15, 14), Vector2(14, 14), 1.0, PI)
	for x in [-322.0, -278.0]: for i in 3: c.prop("HotDogs", Vector3(x, 0.15, -8 + i * 6), i, 0.8)
