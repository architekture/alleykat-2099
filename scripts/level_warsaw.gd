class_name LevelWarsaw
## Warsaw in a cold clear autumn: out of Praga past the basket stadium, over the Vistula, round the Palace of Culture, up Krakowskie
## Przedmiescie and through the Barbican into the old town (built 1953, or 1300, depending who you ask).

const NAME := "WARSAW"
const FOLK := {"FOREMAN": 3, "NANA": 3, "PUNK": 4, "COWBOY": 0}
const PLACE := "WARSAW, PL"
const FACTS := "2.7 KM, FLAT, ONE BRIDGE"
const FLAVOR := ["KNOCKED DOWN, PUT BACK, AND", "BETTER THAN BEFORE. LIKE", "YOUR FRONT WHEEL. THE PALM", "TREE IS PLASTIC."]
const LATLON := Vector2(52.23, 21.01)
const MOOD := 15
const VIEW := 480.0
const LIT := 2000.0
const ROADS := {"JEROZOLIMSKIE": "road_tram", "TARGOWA": "road_tram", "JANA PAWLA": "road_tram", "MALL": "cobble", "KRAKOWSKIE": "cobble"}
const TREES := ["Maple", "Kiosk", "Maple"]
const BUS := {"ad_0": "ad_28"}
const CARS := {"Bus": "Tramwaj"}
const ART := {
	"upper": {"downtown": ["f_socreal", "f_glass", "f_office", "f_glass2"], "socreal": ["f_socreal"], "blok": ["f_blok"], "praga": ["f_praga", "f_praga", "f_socreal"], "starowka": ["f_kamienica"]},
	"shop": {"downtown": ["s_lobby", "s_waw1", "s_waw4"], "socreal": ["s_waw1", "s_waw6", "s_waw2", "s_waw5"], "blok": ["s_waw4", "s_waw1", "s_waw3"], "praga": ["s_waw3", "s_waw4", "s_waw5", "s_waw6"], "starowka": ["s_waw2", "s_waw5", "s_waw1"]},
	"floors": {"downtown": [5, 12], "socreal": [4, 5], "blok": [7, 11], "praga": [2, 4], "starowka": [2, 3]},
	"tint": {"f_kamienica": ["f8d078", "e89868", "a8c8a0", "f0b8a8", "d8a070", "a8b8d0", "f4e8c8", "d87860"], "f_blok": ["ffffff", "f0e8d0", "e0e8f0"], "f_praga": ["ffffff", "e8d8d0", "d8c8b8"]},
	"top": {"f_kamienica": ["Gable"]}, "narrow": ["starowka"],
	"signs": [96, 101], "ads": [28, 29], "murals": [45, 47], "neon": ["praga", "socreal"], "painted": ["praga"], "towers": 150.0, "grime": 0.11, "boards": ["socreal"],
	"paint": {"downtown": [0.04, 0.12, 0.0, 0.1, 0.16], "blok": [0.06, 0.24, 0.1, 0.04, 0.12], "praga": [0.24, 0.42, 0.2, 0.06, 0.18], "socreal": [0.06, 0.16, 0.0, 0.06, 0.12]}}

# only two streets get over the river, so the rest have another name on the far bank
const COLS := [["", -430.0, 0, 0, 8.0], ["", -250.0, 0, 0, 8.0], ["", -60.0, 0, 0, 8.0], ["", 120.0, 0, 0, 8.0], ["", 310.0, 0, 0, 8.0], ["", 500.0, 0, 0, 8.0]]
const NS := [["JANA PAWLA", -430.0, -460.0, 0.0, 8.0], ["SREBRNA", -430.0, 190.0, 330.0, 8.0], ["MARSZALKOWSKA", -250.0, -460.0, 330.0, 8.0], ["NOWY SWIAT", -60.0, -460.0, 0.0, 8.0], ["ZABKOWSKA", -60.0, 190.0, 330.0, 8.0],
	["KRAKOWSKIE", 120.0, -460.0, 330.0, 8.0], ["DOBRA", 310.0, -460.0, 0.0, 8.0], ["JAGIELLONSKA", 310.0, 190.0, 330.0, 8.0], ["WILENSKA", 500.0, 190.0, 330.0, 8.0], ["OKRZEI", 500.0, -460.0, 0.0, 8.0]]
const ROWS := [["SOLIDARNOSCI", -460.0, -430.0, 120.0, 8.0], ["SWIETOKRZYSKA", -300.0, -430.0, 500.0, 8.0], ["JEROZOLIMSKIE", -150.0, -430.0, 500.0, 8.0],
	["WISLOSTRADA", 0.0, -430.0, 500.0, 8.0], ["WYBRZEZE", 190.0, -430.0, 500.0, 8.0], ["TARGOWA", 330.0, -430.0, 500.0, 8.0]]
const EW := [ROWS[0], ["MALL", -460.0, 120.0, 500.0, 8.0], ROWS[1], ROWS[2], ROWS[3], ROWS[4], ROWS[5]]
const HILLS := []

const ROUTE := [Vector2(-400, 330), Vector2(120, 330), Vector2(120, -150), Vector2(-430, -150), Vector2(-430, -300), Vector2(120, -300), Vector2(120, -460), Vector2(450, -460)]
const LEG_NAMES := ["TARGOWA", "MOST PONIATOWSKIEGO", "ALEJE JEROZOLIMSKIE", "JANA PAWLA II", "SWIETOKRZYSKA", "KRAKOWSKIE PRZEDM.", "STARE MIASTO"]
const LEG_SIGNS := [131, 132, 133, 134, 135, 136, 137]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-422, -452)]
const PATHS := []
const RUNOUT := 45.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(COLS, ROWS, {"*": "socreal", "0,0": "downtown", "1,0": ["downtown", "NEW"], "2,0": "downtown", "3,0": ["plaza", ""], "4,0": ["starowka", "ESW"], "0,1": "downtown", "1,1": ["plaza", ""], "3,1": ["socreal", "NE"],
	"0,2": "blok", "2,2": ["park", ""], "0,3": "none", "1,3": "none", "2,3": "none", "3,3": "none", "4,3": "none", "0,4": "praga", "1,4": ["praga", "NW"], "2,4": ["plaza", ""], "3,4": "praga", "4,4": "praga",
	"N": [[-900.0, 112.0, "downtown", "S"], [112.0, 170.0, "plaza", ""], [170.0, 332.0, "starowka", "S"], [332.0, 900.0, "plaza", ""]], "S": "praga",
	"W": [[-468.0, 20.0, "blok", "E"], [170.0, 338.0, "praga", "E"]], "E": [[-468.0, 20.0, "starowka", "W"], [170.0, 338.0, "praga", "W"]]}, {"N": 76.0}) + [
	[-438, -258, 8, 40, "plaza", ""], [-242, 112, 8, 40, "plaza", ""], [128, 508, 8, 40, "plaza", ""], [-438, -258, 170, 182, "plaza", ""], [-242, 112, 170, 182, "plaza", ""], [128, 508, 170, 182, "plaza", ""]]


static func dress(c: City) -> void:
	c.edges({"N": 48.0})
	c.river(3, -1200.0, 1300.0, "granite", "gg_rail#707480", 32.0, 12.0)
	_praga(c)
	_centre(c)
	_old_town(c)
	c.backdrop(Rect2(-780, -560, 280, 560), ["f_blok", "f_blok", "f_socreal"], 26, 44)
	c.backdrop(Rect2(-440, -820, 500, 270), ["f_glass", "f_glass2", "f_blok", "f_socreal"], 26, 130)
	c.backdrop(Rect2(570, -560, 260, 560), ["f_kamienica", "f_socreal", "f_blok"], 10, 34)
	c.backdrop(Rect2(-560, 400, 1200, 200), ["f_praga", "f_blok", "f_blok"], 10, 40)
	c.backdrop(Rect2(570, 180, 220, 210), ["f_praga", "f_blok"], 10, 40)


static func _praga(c: City) -> void:
	c._landmark("Narodowy", Vector3(30, 0.15, 258), Vector2.ZERO, 0.98)
	c.map.add_rect(Rect2(-28, 212, 116, 92))
	for k in 14: c.prop("Maple", Vector3(-46 + k * 11.5, 0.15, 315), k, 0.4, 1.0)
	c._landmark("Cerkiew", Vector3(-112, 0.15, 290), Vector2(28, 28))
	c.map.add_rect(Rect2(-117, 304, 10, 3))
	c.front_gap(c.block_at(1, 4), "S", -152.0, -66.0, "praga")
	for k in 8: c.prop("Maple", Vector3(-146 + k * 9, 0.15, 312), k, 0.4, 1.0)
	c._landmark("Zubr", Vector3(-134, 0.15, 312.5), Vector2(5, 3))
	c._landmark("Swieto", Vector3(-250, 0, 95), Vector2.ZERO)
	for s in [-1.0, 1.0]: for z in [35.0, 175.0]: c._landmark("PontTower", Vector3(120 + s * 16.5, 0.15, z), Vector2(8, 8))
	for x in range(-420, 500, 17): for z in [14.0, 30.0, 176.0]:
		if absf(x - 120) > 26: c.avenue("Maple", Vector2(x, z), Vector2(x, z), 9.0, 0.4, 0.95)


static func _centre(c: City) -> void:
	c._landmark("Lazienki", Vector3(28, 0.15, -72), Vector2(75, 47), 1.0)
	c._landmark("Chopin", Vector3(98, 0.15, -128), Vector2(4, 4), 1.4, PI / 2)
	for k in 60:
		var p := Vector2(c.rng.randf_range(-44, 104), c.rng.randf_range(-136, -14))
		if not Rect2(-14, -100, 84, 56).has_point(p) and p.distance_to(Vector2(98, -128)) > 7.0: c.prop("Maple", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.5))
	c._landmark("Palma", Vector3(136, 0.15, -166), Vector2.ZERO, 1.3)
	c.map.add_circle(Vector2(136, -166), 6.6)
	var lot := c.block_at(3, 1).grow(-City.WALK)
	c._frontage(lot, "W", lot.position.y + 16.0, -182.0, 16.0, "socreal")
	c._frontage(lot, "S", 150.0, lot.end.x - 16.0, 16.0, "socreal")
	c._landmark("Palac", Vector3(-155, 0, -224), Vector2(104, 78))
	for k in 26: c.prop("Maple", Vector3(-232 + (k % 13) * 12.6, 0.15, -286.0 if k < 13 else -164.0), k, 0.4, 1.0)
	c._landmark("Zlota", Vector3(-155, 0, -362), Vector2(40, 24), 1.0, 0.0)
	c._landmark("Varso", Vector3(-340, 0, -384), Vector2(34, 30))
	for s in [-1.0, 1.0]: c.avenue("Maple", Vector2(120 + s * 10.2, -285), Vector2(120 + s * 10.2, -190), 15.0, 0.4, 1.0)


static func _old_town(c: City) -> void:
	c._landmark("Zamek", Vector3(166, 0.15, -388), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(165, -432, 18, 88))
	c.map.add_rect(Rect2(165, -432, 62, 12))
	c.map.add_rect(Rect2(165, -356, 62, 12))
	c._frontage(c.block_at(3, 0).grow(-City.WALK), "N", 240.0, 297.0, 16.0, "starowka")
	c._landmark("Zygmunt", Vector3(142, 0.15, -484), Vector2(8, 8), 1.1)
	c._landmark("Barbakan", Vector3(346, 0, -460), Vector2.ZERO, 1.0, PI / 2)
	for s in [-1.0, 1.0]:
		c.map.add_rect(Rect2(340, -460 + s * 13.4 - 4.0, 12, 8))
		for k in [-6.0, 6.0]: c.map.add_circle(Vector2(346 + k, -460 + s * 15.0), 4.7)
		c.map.add_rect(Rect2(343, -460 + s * 24.0 - 8.0, 6, 16))
	c.front_gap(c.block_at(4, 0), "N", 330.0, 364.0, "starowka")
	c._frontage(Rect2(360, -544, 160, 32), "S", 360, 520, 16.0, "starowka")               # the market square
	c._landmark("Syrenka", Vector3(424, 0.15, -494), Vector2(9.6, 9.6))
	for k in 9: c.prop("Kiosk", Vector3(376 + k * 5.2 + (30 if k > 5 else 0), 0.15, -505), 0.0, 1.2)
	for x in range(366, 500, 16): c.prop("Maple", Vector3(x, 0.15, -473.6), x, 0.4, 0.9)
