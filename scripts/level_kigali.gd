class_name LevelKigali
## Kigali after the morning rain: one long roller after another through town, then the cobbled climb of Kimihurura to the dome,
## the way the world championships finished.

const NAME := "KIGALI"
const CLIMATE := "hot"
const FOLK := {"JOGGER": 3, "TEACHER": 3, "OFFICE GUY": 3, "NURSE": 3, "NANA": 3, "COWBOY": 0, "PUNK": 1}
const PLACE := "KIGALI, RW"
const FACTS := "3 KM, ROLLER AFTER ROLLER"
const TERRAIN := "ROLLING"
const FLAVOR := ["LAND OF A THOUSAND HILLS.", "YOU GET ABOUT TEN. THE", "LAST ONE IS COBBLED, AND", "THE WHOLE CITY IS OUT."]
const LATLON := Vector2(-1.95, 30.06)
const MOOD := 18
const VIEW := 520.0
const LIT := 2000.0
const ROADS := {"RAIL": "setts_lava"}
const TREES := ["Banana0", "FlameTree", "Banana1", "FlameTree", "FruitStand"]
const BUS := {"bus_side": "bus_side_kgl", "bus_front": "bus_front_kgl", "ad_0": "ad_34"}
const CARS := {"Robotaxi": "Twegerane"}
const ART := {
	"upper": {"town": ["f_newglass", "f_painted", "f_newglass", "f_concreto"], "market": ["f_painted", "f_painted", "f_clay"], "hood": ["f_clay", "f_painted", "f_clay"]},
	"shop": {"town": ["s_lobby", "s_kig2", "s_kig5", "s_kig1"], "market": ["s_kig6", "s_kig4", "s_kig5", "s_kig1", "s_kig3"], "hood": ["s_kig3", "s_kig4", "s_kig2", "s_kig6"]},
	"floors": {"town": [3, 9], "market": [1, 3], "hood": [1, 1]},
	"tint": {"f_painted": ["ffffff", "f8d848", "f07848", "68b8e0", "88cc88", "f0a8b8", "f4e4c0"], "f_clay": ["ffffff", "f0d8c0", "ffe8d0"]},
	"front": {"f_painted": ["Veranda"], "f_clay": ["Veranda"]}, "top": {"f_clay": ["TinRoof"]}, "narrow": ["hood"], "roof": "ironroof",
	"signs": [114, 119], "ads": [34, 35], "murals": [54, 56], "neon": ["market"], "painted": ["market", "hood"], "towers": 70.0, "grime": 0.08, "boards": ["town"],
	"paint": {"market": [0.12, 0.16, 0.08, 0.08, 0.28], "hood": [0.06, 0.12, 0.0, 0.05, 0.12], "town": [0.0, 0.06, 0.0, 0.1, 0.22]}, "edge": "market"}

const NS := [["KN 1", -400.0, -440.0, 300.0, 8.0], ["KG 11", -220.0, -440.0, 300.0, 8.0], ["KG 2", -50.0, -440.0, 300.0, 8.0], ["KG 7", 130.0, -440.0, 300.0, 8.0], ["KG 9", 300.0, -440.0, 300.0, 8.0]]
const EW := [["KIMIHURURA", -440.0, -480.0, 300.0, 8.0], ["KN 8", -290.0, -400.0, 300.0, 8.0], ["KN 4", -130.0, -400.0, 300.0, 8.0], ["KN 3", 30.0, -400.0, 300.0, 8.0],
	["KN 7", 180.0, -400.0, 300.0, 8.0], ["KN 5", 300.0, -400.0, 300.0, 8.0]]
const HILLS := [[[-400.0, 8.0], [-220.0, 0.0], [-50.0, 10.0], [130.0, 1.0], [300.0, 11.0]], [[-440.0, 9.0], [-290.0, 1.0], [-130.0, 9.0], [30.0, 0.0], [180.0, 8.0], [300.0, 2.0]]]

const ROUTE := [Vector2(270, 300), Vector2(-220, 300), Vector2(-220, 30), Vector2(130, 30), Vector2(130, -290), Vector2(-50, -290), Vector2(-50, -440),
	Vector2(-560, -440), Vector2(-650, -520), Vector2(-760, -490), Vector2(-850, -590), Vector2(-990, -560), Vector2(-1080, -660), Vector2(-1180, -650)]
const LEG_NAMES := ["KN 5 ROAD", "KG 11 AVENUE", "KN 3 ROAD", "KG 7 AVENUE", "KN 8 AVENUE", "KG 2 AVENUE",
	"KIMIHURURA", "KIMIHURURA", "KIMIHURURA", "KIMIHURURA", "KIMIHURURA", "KIMIHURURA", "KIMIHURURA"]
const LEG_SIGNS := [163, 164, 165, 166, 167, 168, 169, 169, 169, 169, 169, 169, 169]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-42, -282)]
const PATHS := []
const RUNOUT := 60.0
const RAIL_X := -480.0
const RAIL_STREET := 0
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 17.0], [60.0, 18.0], [310.0, 32.0], [430.0, 33.0], [650.0, 45.0], [820.0, 46.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "market", "0,0": "hood", "0,1": "hood", "0,2": "hood", "1,0": "town", "1,1": "town", "2,0": ["park", "S"], "2,1": "town", "2,2": ["plaza", ""], "3,1": "town", "3,2": "town",
	"1,2": ["market", "NSW"], "0,4": "hood", "0,3": "hood", "1,3": ["park", "S"], "3,4": "hood", "WR": ["hood", "N"], "N": "hood", "W": [[-440.0, -20.0, "hood", "E"], [-20.0, 400.0, "hood", "E"]], "S": "hood", "E": "market"}, {}, RAIL_X)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges()
	_town(c)
	for p in [Vector3(-780, 0, 330), Vector3(-860, 0, 40), Vector3(770, 0, -220), Vector3(800, 0, 200), Vector3(-150, 0, 780), Vector3(360, 0, 780), Vector3(100, 0, -880), Vector3(560, 0, -760)]:
		c._landmark("Umusozi", p, Vector2.ZERO, 1.0 + 0.12 * (int(p.x) % 3), atan2(p.x, p.z))
	c.backdrop(Rect2(-480, 354, 860, 90), ["f_painted", "f_clay"], 4, 9, 34.0)
	c.backdrop(Rect2(356, -520, 90, 860), ["f_painted", "f_clay"], 4, 9, 34.0)
	_climb(c)


static func _town(c: City) -> void:
	c._landmark("Arena", Vector3(40, 0.15, -50), Vector2.ZERO, 1.0, PI)
	c.map.add_circle(Vector2(40, -50), 40.0)
	c.map.add_rect(Rect2(-7, -84, 94, 68))
	c._landmark("CityTower", Vector3(-160, 0, -210), Vector2(36, 36), 1.0, PI / 2)
	c._landmark("Silverback", Vector3(-20, 0.0, -362), Vector2(9, 9), 1.3, -PI / 4)
	c._landmark("Crane", Vector3(102, 0.0, -10), Vector2(3, 3), 1.5, PI)
	c._landmark("Agaseke", Vector3(-192, 0.0, 58), Vector2(6, 6), 1.3)
	c._landmark("KingsHut", Vector3(-128, 0.0, 90), Vector2(12, 12), 1.0, PI)
	for k in 40:
		var home := Rect2(-206, 44, 142, 76) if k % 2 else Rect2(-36, -426, 152, 92)
		var p := home.position + Vector2(c.rng.randf(), c.rng.randf()) * home.size
		if p.distance_to(Vector2(-20, -362)) > 24.0 and p.distance_to(Vector2(-192, 58)) > 14.0 and p.distance_to(Vector2(-128, 90)) > 15.0:
			c.prop(["Banana0", "FlameTree", "Umunyinya", "Banana1"][k / 2 % 4], Vector3(p.x, 0.0, p.y), k, 0.4, c.rng.randf_range(0.9, 1.25))
	for p in [Vector2(-32, 12), Vector2(0, 14), Vector2(66, 14)]: c.prop("MilkBar", Vector3(p.x, 0.15, p.y), 0.0, 2.4)
	for k in 24:
		var p := Vector2(40, -50) + Vector2.from_angle(k * TAU / 24.0 + 0.1) * Vector2(66.0 + k % 3 * 5.0, 54.0 + k % 2 * 6.0)
		c.prop(["Umunyinya", "FlameTree", "Banana0", "FruitStand"][k % 4], Vector3(p.x, 0.15, p.y), k if k % 4 < 3 else 0, 0.6, 1.1)
	for x in range(-390, 290, 57):                                       # whatever is parked along the kerbs
		if NS.all(func(s: Array) -> bool: return absf(s[1] - x) > 13.0): c.prop(["BananaBike", "FlameTree", "FruitStand"][absi(x) % 3], Vector3(x, 0.15, 289.4), PI / 2 if absi(x) % 3 == 0 else 0.0, 0.5)


static func _climb(c: City) -> void:
	c.mountain_road([Rect2(-1500, -1020, 990, 960)], 34.0, "redearth", "terraces", [["Banana0", 0.38], ["Banana1", 0.3], ["Umunyinya", 0.22], ["FlameTree", 0.1]], 1300, 9.0)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 62.0
	c._landmark("Convention", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]), p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	c.map.add_circle(p, 46.0)
	for k in 44: c.roadside("Board", 420.0 + k * 8.2, 10.6 * (1 if k % 2 else -1))
	for k in 7: c.roadside(["BananaBike", "FruitStand"][k % 2], 70.0 + k * 52.0, 11.6 * (1 if k % 2 else -1))
