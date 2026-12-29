class_name LevelHongkong
## Hong Kong as the neon comes on: along the piers, back down the tram road, up the ladder streets under the escalator, along Hollywood Road
## and Caine Road, and out of the top of town up Old Peak Road to the lookout. The map is folded to fit it in.

const NAME := "HONG KONG"
const CLIMATE := "hot"
const FOLK := {"OFFICE GUY": 4, "EXECUTIVE": 3, "NANA": 3, "STARTUP GUY": 2, "COWBOY": 0}
const PLACE := "HONG KONG, HK"
const FACTS := "3.1 KM, HILLS UP TO 16%"
const TERRAIN := "HILLY"
const FLAVOR := ["THE HARBOR IS FLAT. THAT'S", "THE LAST OF THAT. UP PAST", "THE NEON, UP PAST THE", "ESCALATOR, UP TO THE PEAK."]
const LATLON := Vector2(22.28, 114.16)
const LEFT := true
const MOOD := 20
const VIEW := 520.0
const LIT := 2000.0
const ROADS := {"DES VOEUX": "road_tram"}
const TREES := ["Banyan", "GoodsTrolley", "Banyan"]
const BUS := {"ad_0": "ad_60"}
const CARS := {"Bus": "DingDing", "Robotaxi": "RedTaxi"}
const ART := {
	"upper": {"central": ["f_harbor", "f_glass", "f_harbor", "f_office"], "tram": ["f_tonglau", "f_tonglau2", "f_tonglau", "f_pencil"], "soho": ["f_tonglau", "f_tonglau2"], "mid": ["f_pencil", "f_pencil", "f_tonglau2"]},
	"shop": {"central": ["s_lobby", "s_hkg2", "s_lobby"], "tram": ["s_hkg1", "s_hkg2", "s_hkg4", "s_hkg5", "s_hkg6"], "soho": ["s_hkg3", "s_hkg4", "s_hkg5", "s_hkg1", "s_hkg6"], "mid": ["s_lobby", "s_hkg3", "s_hkg5"]},
	"floors": {"central": [8, 18], "tram": [3, 9], "soho": [3, 6], "mid": [6, 17]},
	"tint": {"f_tonglau": ["ffffff", "f0d0c0", "d0e4d8", "f0e0a8", "d8d4e8"], "f_tonglau2": ["ffffff", "f8d8c0", "d8e0f0"], "f_pencil": ["ffffff", "e8f0e8", "f0e4c8", "d8e4f0"]},
	"front": {"f_tonglau": ["HKNeon1", "HKNeon2", "HKNeon3", "Scaffold"], "f_tonglau2": ["HKNeon2", "HKNeon3", "HKNeon1"]}, "narrow": ["soho", "mid"],
	"signs": [126, 131], "ads": [60, 61], "murals": [72, 74], "neon": ["tram", "soho"], "painted": ["soho", "tram"], "towers": 120.0, "grime": 0.08, "boards": ["central", "tram"],
	"paint": {"soho": [0.14, 0.3, 0.1, 0.05, 0.0], "tram": [0.12, 0.2, 0.0, 0.08, 0.1], "mid": [0.03, 0.1, 0.0, 0.03, 0.0], "central": [0.0, 0.05, 0.0, 0.05, 0.1]}, "edge": "soho"}

const NS := [["WESTERN", -380.0, -400.0, 300.0, 8.0], ["ABERDEEN", -210.0, -400.0, 300.0, 8.0], ["GLENEALY", -40.0, -400.0, 300.0, 8.0], ["POTTINGER", 130.0, -400.0, 300.0, 8.0], ["COTTON TREE", 300.0, -400.0, 300.0, 8.0]]
const EW := [["CONNAUGHT", -400.0, -380.0, 300.0, 8.0], ["DES VOEUX", -260.0, -380.0, 300.0, 8.0], ["QUEENS", -120.0, -380.0, 300.0, 8.0], ["HOLLYWOOD", 20.0, -380.0, 300.0, 8.0],
	["CAINE", 160.0, -380.0, 300.0, 8.0], ["ROBINSON", 300.0, -460.0, 300.0, 8.0]]
const HILLS := [[[-380.0, 5.0], [-210.0, 0.0], [-40.0, 7.0], [130.0, 0.0], [300.0, 5.0]],
	[[-400.0, 0.0], [-260.0, 1.0], [-120.0, 4.0], [20.0, 15.0], [160.0, 27.0], [300.0, 39.0]], [[-400.0, 0.0], [-260.0, 0.15], [-120.0, 0.6], [20.0, 1.0], [300.0, 1.0]]]

const ROUTE := [Vector2(-190, -400), Vector2(130, -400), Vector2(130, -260), Vector2(-210, -260), Vector2(-210, 20), Vector2(130, 20), Vector2(130, 160), Vector2(-40, 160), Vector2(-40, 300),
	Vector2(-540, 300), Vector2(-620, 370), Vector2(-740, 350), Vector2(-820, 450), Vector2(-950, 430), Vector2(-1030, 530), Vector2(-1150, 510)]
const LEG_NAMES := ["CONNAUGHT ROAD", "POTTINGER STREET", "DES VOEUX ROAD", "ABERDEEN STREET", "HOLLYWOOD ROAD", "POTTINGER STREET", "CAINE ROAD", "GLENEALY", "ROBINSON ROAD",
	"OLD PEAK ROAD", "OLD PEAK ROAD", "OLD PEAK ROAD", "OLD PEAK ROAD", "OLD PEAK ROAD", "OLD PEAK ROAD"]
const LEG_SIGNS := [179, 180, 181, 182, 183, 180, 184, 185, 186, 187, 187, 187, 187, 187, 187]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 60.0
const RAIL_X := -460.0
const RAIL_STREET := 5
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 44.0], [80.0, 45.0], [320.0, 64.0], [440.0, 65.0], [700.0, 84.0], [820.0, 85.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "tram", "1,0": ["central", "EW"], "2,0": ["central", "EW"], "3,0": "central", "1,1": ["central", "ESW"], "2,1": "central", "0,3": "soho", "1,3": ["soho", "ESW"], "2,3": "soho", "3,3": ["park", ""],
	"0,4": "mid", "1,4": "mid", "2,4": "mid", "3,4": "mid", "N": [[-900.0, 900.0, "plaza", ""]], "S": "mid", "WR": ["mid", "S"], "W": [[-500.0, -20.0, "tram", "E"], [-20.0, 238.0, "mid", "E"]], "E": [[-500.0, -20.0, "tram", "W"], [-20.0, 400.0, "mid", "W"]]},
	{"N": 14.0}, RAIL_X, 5)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges({"N": 14.0})
	_harbor(c)
	_central(c)
	_escalator(c)
	_peak(c)
	c.backdrop(Rect2(-780, -396, 300, 360), ["f_pencil", "f_tonglau", "f_harbor"], 20, 70)
	c.backdrop(Rect2(370, -396, 260, 760), ["f_pencil", "f_harbor", "f_tonglau"], 20, 90)
	c.backdrop(Rect2(-380, 366, 740, 150), ["f_pencil", "f_pencil", "f_harbor"], 26, 70)


static func _harbor(c: City) -> void:
	c.sea(Rect2(-1500, -1522, 3000, 1100))
	c.quay(Vector2(-442, -422), Vector2(362, -422), Vector2.UP, "gg_rail#8ab0a0")
	for r in [Rect2(-900, -422, 458, 62), Rect2(362, -422, 460, 62)]: c.box(r, -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")
	c._landmark("Kowloon", Vector3(0, -4, -930), Vector2.ZERO)
	c._landmark("StarPier", Vector3(-60, 0.15, -437), Vector2.ZERO)
	c.box(Rect2(196, -474, 74, 52), -4.6, 4.7, "ashlar", Vector2(8, 4), "sidewalk")
	c._landmark("HarborWheel", Vector3(233, 0.1, -446), Vector2.ZERO)
	c.glide("StarFerry", Vector3(-60, -4, -482), Vector3(-110, -4, -820), 60.0, 7.0)
	c.glide("StarFerry", Vector3(-20, -4, -810), Vector3(10, -4, -486), 63.0, 5.0)
	c.glide("Junk", Vector3(420, -4, -560), Vector3(-460, -4, -640), 150.0, 3.0, true)
	for x in range(-430, 350, 24):
		if absf(x + 60) > 28 and absf(x + 190) > 12: c.prop("Banyan" if x % 5 else "DaiPaiDong", Vector3(x, 0.15, -415.5), x if x % 5 else 0, 0.35, 0.8 if x % 5 else 1.0)


static func _central(c: City) -> void:
	c._landmark("FinTower", Vector3(-125, 0.15, -328), Vector2(48, 48))
	c._landmark("PrismTower", Vector3(45, 0.15, -330), Vector2(52, 52))
	c._landmark("RibTower", Vector3(-125, 0.15, -190), Vector2(56, 34))
	for s in [-1.0, 1.0]: c.prop("BankLion", Vector3(-125 + s * 14.0, 0.15, -213), 0.0 if s > 0 else PI, 1.4, 1.2)
	for x in [-125.0, 45.0]:                                             # trees and stalls between the towers and the street
		for z in [-385.0, -275.0]: c.avenue("Banyan", Vector2(x - 52, z), Vector2(x + 52, z), 17.0, 0.5, 1.1)
		for z in [-372.0, -288.0]: for k in 4: c.prop("DaiPaiDong" if k % 2 else "GoodsTrolley", Vector3(x - 42 + k * 27, 0.15, z), 0.0 if z > -300 else PI, 1.2 if k % 2 else 0.5)
	c.avenue("Banyan", Vector2(-177, -243), Vector2(-73, -243), 17.0, 0.5, 1.1)
	c.front_gap(c.block_at(1, 3), "N", -150.0, -110.0, "soho")
	c._landmark("OldTemple", Vector3(-130, 0.15, 44), Vector2(27, 20), 1.0, PI)
	for k in 26:                                                         # the gardens
		var p := Vector2(c.rng.randf_range(150, 280), c.rng.randf_range(40, 142))
		c.prop("Banyan", Vector3(p.x, 0.15, p.y), k, 0.6, c.rng.randf_range(0.9, 1.3))


## The covered escalator over the east kerb of Aberdeen Street, all the way up from Queen's Road.
static func _escalator(c: City) -> void:
	var x := -204.0
	var floor_ := func(z: float) -> float: return CityMap.hill(Vector2(-210, z)) + 5.2
	for k in 35:
		var z := 8.0 - k * 7.5
		var a: float = floor_.call(z)
		var b: float = floor_.call(z - 7.5)
		var lo := Vector3(0, 0, z)
		var hi := Vector3(0, 0, z - 7.5)
		var at := func(side: float, end: Vector3, y: float) -> Vector3: return Vector3(x + side * 1.4, y, end.z)
		for o in [[0.0, "metal"], [2.7, "tinroof"]]:                     # deck and roof, from above and from below
			c.quad(at.call(-1.0, lo, a + o[0]), at.call(1.0, lo, a + o[0]), at.call(1.0, hi, b + o[0]), at.call(-1.0, hi, b + o[0]), o[1], Rect2(0, 0, 1, 2))
			c.quad(at.call(-1.0, hi, b + o[0] - 0.3), at.call(1.0, hi, b + o[0] - 0.3), at.call(1.0, lo, a + o[0] - 0.3), at.call(-1.0, lo, a + o[0] - 0.3), "curb", Rect2(0, 0, 1, 2))
		for s in [-1.0, 1.0]:
			for o in [[-0.3, 1.0, "metal"], [2.3, 2.7, "headlight#ffe0a0"]]:
				var q := [at.call(s, lo, a + o[0]), at.call(s, hi, b + o[0]), at.call(s, hi, b + o[1]), at.call(s, lo, a + o[1])]
				if s < 0: q = [q[1], q[0], q[3], q[2]]
				c.quad(q[0], q[1], q[2], q[3], o[2], Rect2(0, 0, 3, 1))
				c.quad(q[1], q[0], q[3], q[2], o[2], Rect2(0, 0, 3, 1))
			c.beam(at.call(s, lo, a + 1.0), at.call(s, lo, a + 2.4), 0.12, "metal")
		if k % 2 == 0 and absf(z + 120.0) > 12.0 and absf(z - 20.0) > 12.0 and z > -248.0:
			var foot := Vector3(-201.3, CityMap.hill(Vector2(-201.3, z)), z)
			c.beam(foot, Vector3(foot.x, a - 0.2, z), 0.4, "metal")
			c.beam(Vector3(foot.x, a - 0.5, z), Vector3(x - 1.0, a - 0.4, z), 0.3, "metal")
			c.map.add_circle(Vector2(foot.x, z), 0.3)


static func _peak(c: City) -> void:
	c._landmark("PeakRidge", Vector3(-60, 20, 940), Vector2.ZERO)
	c.mountain_road([Rect2(-1470, 0, 1000, 960)], 40.0, "andes", "andesrock", [["Banyan", 0.7], ["Boulder", 0.1], ["Oak", 0.2]], 1500, 9.0)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 26.0
	c._landmark("PeakTower", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]), p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	c.map.add_circle(p, 16.0)
	c.roadside("Pavilion", 716.0, -13.5, 0.9)
	for k in [0, 1, 2, 3, 5]: c.roadside("DaiPaiDong", 640.0 + k * 19.0, 12.4 * (1 if k % 2 else -1))
	var r := Vector2(-f.y, f.x) * 20.0                                   # the last of the tram's track, over the trees beside the finish straight
	var y := CityMap.rail_height(CityMap.line_s[-1]) + 9.5
	var a: Vector2 = CityMap.ROUTE[-2] + f * 22.0 + r
	var b: Vector2 = p - f * 24.0 + r
	for s in [-1.0, 1.0]: c.beam(Vector3(a.x, y, a.y) + Vector3(r.x, 0, r.y) * s * 0.05, Vector3(b.x, y, b.y) + Vector3(r.x, 0, r.y) * s * 0.05, 0.5, "metal")
	for k in 9:
		var q := a.lerp(b, k / 8.0)
		c.beam(Vector3(q.x, y - 14.0, q.y), Vector3(q.x, y, q.y), 0.8, "curb")
	c.glide("PeakTram", Vector3(a.x, y + 0.1, a.y), Vector3(b.x, y + 0.1, b.y), 14.0, 6.0)
