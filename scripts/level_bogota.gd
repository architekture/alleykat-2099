class_name LevelBogota
## Bogota, 2600 metres up: Calle 85, La Septima, the TransMilenio on Caracas, Plaza de Bolivar, La Candelaria, and the climb to Monserrate.
## The map is turned round: the mountains, east of the real city, are at -X.

const NAME := "BOGOTA"
const FOLK := {"LINE COOK": 3, "JOGGER": 3, "NANA": 3, "COWBOY": 1}
const PLACE := "BOGOTA, CO"
const FACTS := "3.1 KM, CLIMBS AT 19%"
const TERRAIN := "HILLY"
const FLAVOR := ["2600 METRES CLOSER TO THE", "STARS, WITH A THIRD LESS", "AIR. THE CHURCH ON THE", "HILL IS THE FINISH."]
const LATLON := Vector2(4.71, -74.07)
const MOOD := 9
const VIEW := 520.0
const LIT := 2000.0
const TREES := ["WaxPalm", "Oak", "FruitCart", "Eucalyptus"]
const BUS := {"bus_side": "bus_side_bog", "bus_front": "bus_front_bog", "ad_0": "ad_16"}
const ART := {
	"upper": {"norte": ["f_ladrillo", "f_ladrillo", "f_glass", "f_concreto"], "downtown": ["f_ladrillo", "f_concreto", "f_glass", "f_office"], "barrio": ["f_ladrillo", "f_concreto", "f_stucco"], "candelaria": ["f_colonial"]},
	"shop": {"norte": ["s_bog4", "s_bog2", "s_lobby", "s_bog5"], "downtown": ["s_lobby", "s_bog2", "s_bog6", "s_bog3"], "barrio": ["s_bog1", "s_bog5", "s_bog6", "s_bog4"], "candelaria": ["s_bog1", "s_bog2", "s_bog3", "s_adobe"]},
	"floors": {"norte": [3, 7], "downtown": [4, 9], "barrio": [2, 4], "candelaria": [1, 1]},
	"tint": {"f_colonial": ["ffffff", "ffc84a", "58a8d8", "f07858", "78c890", "f0a0b8", "e85a4a", "f8e090"], "f_ladrillo": ["ffffff", "f0d8c8", "e8c0a8"]},
	"narrow": ["candelaria"], "roof": "tileroof",
	"signs": [60, 65], "ads": [16, 17], "murals": [27, 29], "neon": ["barrio"], "painted": ["barrio", "candelaria", "norte", "downtown"], "towers": 100.0, "grime": 0.1, "boards": ["norte"],
	"paint": {"barrio": [0.24, 0.42, 0.22, 0.06, 0.2], "candelaria": [0.1, 0.3, 0.0, 0.0, 0.0], "norte": [0.1, 0.26, 0.12, 0.08, 0.2], "downtown": [0.14, 0.32, 0.16, 0.1, 0.2]}}

const NS := [["CARRERA 3", -430.0, -450.0, 290.0, 8.0], ["CARRERA 7", -260.0, -450.0, 290.0, 8.0], ["CARRERA 10", -90.0, -450.0, 290.0, 8.0],
	["CARACAS", 80.0, -450.0, 290.0, 10.0], ["CARRERA 30", 270.0, -450.0, 290.0, 8.0]]
const EW := [["CALLE 10", -450.0, -510.0, 270.0, 8.0], ["AV JIMENEZ", -300.0, -430.0, 270.0, 8.0], ["CALLE 26", -150.0, -430.0, 270.0, 8.0],
	["CALLE 53", 0.0, -430.0, 270.0, 8.0], ["CALLE 72", 150.0, -430.0, 270.0, 8.0], ["CALLE 85", 290.0, -430.0, 270.0, 8.0]]
const HILLS := [[[-430.0, 20.0], [-260.0, 9.0], [-90.0, 3.0], [80.0, 0.0], [270.0, 0.0]], [[-450.0, 0.0], [290.0, 0.0]]]

const ROUTE := [Vector2(240, 290), Vector2(-260, 290), Vector2(-260, 0), Vector2(80, 0), Vector2(80, -300), Vector2(-260, -300), Vector2(-260, -450),
	Vector2(-600, -450), Vector2(-700, -380), Vector2(-860, -400), Vector2(-930, -290), Vector2(-1090, -310), Vector2(-1170, -190), Vector2(-1290, -200)]
const LEG_NAMES := ["CALLE 85", "CARRERA 7", "CALLE 53", "AV CARACAS", "AV JIMENEZ", "LA SEPTIMA", "CALLE 10",
	"SUBIDA A MONSERRATE", "SUBIDA A MONSERRATE", "SUBIDA A MONSERRATE", "SUBIDA A MONSERRATE", "SUBIDA A MONSERRATE", "SUBIDA A MONSERRATE"]
const LEG_SIGNS := [69, 70, 71, 72, 73, 74, 75, 76, 76, 76, 76, 76, 76]
const LEG_HALF := [8.0, 8.0, 8.0, 10.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-252, -292)]
const PATHS := []
const RUNOUT := 70.0
const RAIL_X := -510.0
const RAIL_STREET := 0
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 20.0], [90.0, 23.0], [330.0, 50.0], [600.0, 84.0], [860.0, 114.0], [1100.0, 116.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "barrio", "0,0": "candelaria", "0,1": "candelaria", "0,2": "candelaria", "1,0": ["plaza", ""], "1,1": "downtown", "1,2": ["park", ""], "2,0": "downtown", "2,1": "downtown", "2,2": "downtown",
	"3,1": ["barrio", "NES"], "3,2": ["barrio", "NES"], "0,4": "norte", "1,4": "norte", "2,4": "norte", "3,4": "norte", "0,3": "norte", "1,3": "norte",
	"WR": ["candelaria", "N"], "N": "candelaria", "W": [[-450.0, -20.0, "candelaria", "E"], [-20.0, 400.0, "norte", "E"]], "S": "norte", "E": "barrio"}, {}, RAIL_X)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges()
	c._landmark("Catedral", Vector3(-158, 0.15, -372), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(-168, -396, 66, 48))
	c._landmark("Capitolio", Vector3(-212, 0.15, -423), Vector2.ZERO, 0.72)
	c.map.add_rect(Rect2(-248, -438, 72, 18))
	c._landmark("Libertador", Vector3(-205, 0.15, -372), Vector2(6, 6), 1.2, -PI / 2)
	for p in [Vector2(-235, -325), Vector2(-205, -325), Vector2(-175, -325), Vector2(-145, -325), Vector2(-115, -325)]: c.prop("WaxPalm", Vector3(p.x, 0.15, p.y), p.x, 0.35)
	for k in 7: c.prop("FruitCart", Vector3(-248 + (k % 2) * 3, 0.15, -400 + k * 11), k, 0.8)
	c._landmark("Colpatria", Vector3(-172, 0, -225), Vector2(30, 30))
	c._landmark("Plazatoros", Vector3(-175, 0.15, -78), Vector2(66, 72))
	for k in 34:
		var p := Vector2(c.rng.randf_range(-244, -106), c.rng.randf_range(-136, -14))
		if absf(p.x + 175) > 38: c.prop("Eucalyptus" if k % 2 else "WaxPalm", Vector3(p.x, 0.0, p.y), k, 0.4, c.rng.randf_range(0.7, 1.1))
	for j in [1, 2]:                                                     # stations along Caracas
		var z := -225.0 if j == 1 else -75.0
		c.front_gap(c.block_at(3, j), "W", z - 17.0, z + 17.0, "barrio")
		c._landmark("Station", Vector3(98.5, 0.15, z), Vector2(6, 31))
		c.map.add_rect(Rect2(108, z - 18, 4, 36))
	for s in [-1.0, 1.0]: c.avenue("WaxPalm", Vector2(80 + s * 11.2, -285), Vector2(80 + s * 11.2, 280), 25.0, 0.35, 0.9)
	c.backdrop(Rect2(-480, 360, 860, 230), ["f_ladrillo", "f_concreto", "f_glass"], 14, 60)
	c.backdrop(Rect2(350, -560, 230, 900), ["f_ladrillo", "f_concreto"], 10, 30)
	c.backdrop(Rect2(-430, -760, 760, 230), ["f_colonial", "f_ladrillo"], 8, 20)
	_mountain(c)


static func _mountain(c: City) -> void:
	c.mountain_road([Rect2(-1590, -840, 1080, 960)], 40.0, "andes", "andesrock", [["Eucalyptus", 0.62], ["WaxPalm", 0.14], ["Oak", 0.18], ["Boulder", 0.06]], 1900, 10.0)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 34.0
	c._landmark("Monserrate", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]), p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	c.map.add_circle(p, 26.0)
	c.glide("Gondola", Vector3(-520, 62, -230), Vector3(p.x + 30, 128, p.y + 34), 70.0, 5.0)
	c.glide("Gondola", Vector3(p.x + 30, 128, p.y + 42), Vector3(-520, 62, -222), 70.0, 5.0)
	c.beam(Vector3(-520, 67.4, -230), Vector3(p.x + 30, 133.4, p.y + 34), 0.12, "metal")
	c.beam(Vector3(-520, 67.4, -222), Vector3(p.x + 30, 133.4, p.y + 42), 0.12, "metal")
	for k in 6: c.roadside("FruitCart", 120.0 + k * 130.0, 12.4 * (1 if k % 2 else -1))
