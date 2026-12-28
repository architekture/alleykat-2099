class_name LevelMilan
## Milan at aperitivo time: Porta Nuova, straight through the Galleria, the Duomo, the castle, the Arch of Peace, and along the canal.

const NAME := "MILAN"
const FOLK := {"EXECUTIVE": 5, "SHOPPER": 3, "JOGGER": 3, "COWBOY": 0, "STARTUP GUY": 1}
const PLACE := "MILAN, IT"
const FACTS := "3.0 KM, FLAT, TRAM TRACKS"
const FLAVOR := ["EVERYONE HERE IS BETTER", "DRESSED THAN YOU. RIDE", "THROUGH THE GALLERIA AND", "LAST ONE BUYS THE SPRITZ."]
const LATLON := Vector2(45.46, 9.19)
const MOOD := 8
const VIEW := 480.0
const LIT := 2000.0
const PAVE := "ashlar"
const ROADS := {"VIA DANTE": "road_tram", "PIAZZA DEL DUOMO": "road_tram", "CORSO SEMPIONE": "road_tram", "GIOIA": "road_tram", "MALL": "cobble"}
const TREES := ["Oak", "Oak", "Scooter"]
const BUS := {"ad_0": "ad_14"}
const CARS := {"Bus": "Tram"}
const ART := {
	"upper": {"centro": ["f_palazzo", "f_milano", "f_palazzo"], "brera": ["f_milano", "f_ringhiera", "f_milano"], "navigli": ["f_ringhiera", "f_milano", "f_ringhiera"], "porta": ["f_glass", "f_palazzo", "f_office", "f_glass2"]},
	"shop": {"centro": ["s_mil3", "s_mil1", "s_mil4", "s_mil3"], "brera": ["s_mil1", "s_mil2", "s_mil4", "s_mil5"], "navigli": ["s_mil1", "s_mil5", "s_mil6", "s_mil2"], "porta": ["s_lobby", "s_mil3", "s_lobby"]},
	"floors": {"centro": [3, 5], "brera": [2, 4], "navigli": [2, 3], "porta": [5, 11]},
	"tint": {"f_milano": ["ffffff", "ffe0b0", "f0c8b0", "fff0d0", "e8d0c0"], "f_ringhiera": ["ffffff", "ffd8a0", "f0c0b0", "e8d8b0"]},
	"roof": "tileroof",
	"signs": [54, 59], "ads": [14, 15], "murals": [24, 26], "neon": ["navigli", "brera"], "painted": ["navigli"], "towers": 80.0, "grime": 0.07, "boards": ["porta", "centro"],
	"paint": {"navigli": [0.18, 0.34, 0.12, 0.05, 0.0], "brera": [0.08, 0.18, 0.0, 0.05, 0.0], "centro": [0.02, 0.06, 0.0, 0.06, 0.0], "porta": [0.0, 0.1, 0.0, 0.1, 0.18]}}

const NS := [["CORSO SEMPIONE", -430.0, -430.0, 300.0, 8.0], ["VIA DANTE", -260.0, -430.0, 300.0, 8.0], ["VIA MANZONI", -80.0, -430.0, 300.0, 8.0],
	["MALL", 110.0, -430.0, 300.0, 7.0], ["CORSO VENEZIA", 300.0, -430.0, 300.0, 8.0]]
const EW := [["GIOIA", -430.0, -430.0, 300.0, 8.0], ["MOSCOVA", -280.0, -430.0, 300.0, 8.0], ["MONTENAPOLEONE", -130.0, -430.0, 300.0, 8.0],
	["PIAZZA DEL DUOMO", 20.0, -430.0, 300.0, 8.0], ["MOLINO", 160.0, -430.0, 300.0, 8.0], ["NAVIGLIO GRANDE", 300.0, -430.0, 300.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(270, -430), Vector2(-80, -430), Vector2(-80, -280), Vector2(110, -280), Vector2(110, 20), Vector2(-260, 20), Vector2(-260, -280),
	Vector2(-430, -280), Vector2(-430, 300), Vector2(130, 300)]
const LEG_NAMES := ["VIA GIOIA", "VIA MANZONI", "VIA MOSCOVA", "GALLERIA V. EMANUELE", "PIAZZA DEL DUOMO", "VIA DANTE", "VIA MOSCOVA ", "CORSO SEMPIONE", "NAVIGLIO GRANDE"]
const LEG_SIGNS := [61, 62, 63, 64, 65, 66, 63, 67, 68]
const LEG_HALF := [8.0, 8.0, 8.0, 7.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "centro", "0,0": "brera", "1,0": "brera", "2,0": "porta", "3,0": "porta", "0,1": "brera", "1,1": "brera", "2,1": "centro", "3,1": "centro", "0,2": ["park", ""],
	"2,2": ["centro", "W"], "3,2": ["centro", "E"], "2,3": ["plaza", ""], "0,4": "navigli", "1,4": "navigli", "2,4": "navigli", "3,4": "navigli", "0,3": "brera",
	"S": [[-900.0, 900.0, "plaza", ""]], "N": [[-900.0, 158.0, "porta", "S"], [158.0, 242.0, "park", ""], [242.0, 900.0, "porta", "S"]],
	"W": [[-438.0, -314.0, "brera", "E"], [-314.0, -246.0, "park", ""], [-246.0, 308.0, "navigli", "E"]], "E": "centro"}, {"S": 8.0, "N": 90.0})


static func dress(c: City) -> void:
	c.edges({"S": 8.0, "N": 24.0})
	_porta_nuova(c)
	_centre(c)
	_canal(c)
	c._landmark("SanSiro", Vector3(-640, 0, 110), Vector2.ZERO, 1.0, PI / 2)
	c.backdrop(Rect2(-900, -640, 390, 580), ["f_milano", "f_palazzo", "f_office"], 14, 34)
	c.backdrop(Rect2(370, -530, 230, 790), ["f_palazzo", "f_milano", "f_office"], 14, 44)
	c.backdrop(Rect2(-480, 400, 860, 180), ["f_ringhiera", "f_milano"], 10, 22)


static func _porta_nuova(c: City) -> void:
	c._landmark("Bosco", Vector3(200, 0.15, -468), Vector2.ZERO)
	c.map.add_rect(Rect2(168, -484, 64, 34))
	c._landmark("NeedleTower", Vector3(60, 0, -600), Vector2.ZERO)
	c._landmark("SlimTower", Vector3(-190, 0, -560), Vector2.ZERO)
	for k in 20: c.prop("Oak", Vector3(c.rng.randf_range(162, 238), 0.15, c.rng.randf_range(-448, -443)), k, 0.4, 0.8)
	c.backdrop(Rect2(-480, -760, 260, 220), ["f_glass", "f_office"], 20, 70)
	c.backdrop(Rect2(230, -760, 230, 220), ["f_glass", "f_glass2"], 30, 110)


static func _centre(c: City) -> void:
	c._landmark("Galleria", Vector3(110, 0, -55), Vector2.ZERO)
	for s in [-1.0, 1.0]: c.map.add_rect(Rect2(110 + s * 23.6 - 12.0, -120, 24, 130))
	for v in [[c.block_at(2, 2), 72.0, 0], [c.block_at(3, 2), 148.0, 1]]:                     # the streets either side of the arcade
		var lot: Rect2 = v[0].grow(-City.WALK)
		for side in ["N", "S"]:
			if v[2] == 0: c._frontage(lot, side, lot.position.x + 16.0, v[1], 16.0, "centro")
			else: c._frontage(lot, side, v[1], lot.end.x - 16.0, 16.0, "centro")
	c._landmark("Duomo", Vector3(8, 0.15, 58), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-36, 46, 88, 94))
	for x in range(-64, 100, 14): c.prop("StreetLight", Vector3(x, 0.15, 40), PI / 2, 0.16)
	c._landmark("Velasca", Vector3(-170, 0, 90), Vector2(28, 24))
	c._landmark("Castello", Vector3(-250, 0.15, -55), Vector2.ZERO, 1.0, PI / 2)
	c.map.add_rect(Rect2(-332, -119, 46, 128))
	c.map.add_rect(Rect2(-299, -64, 18, 18))
	for s in [-1.0, 1.0]: c.map.add_circle(Vector2(-290, -55 + s * 51.9), 11.0)
	for k in 30: c.prop("Oak", Vector3(c.rng.randf_range(-412, -340), 0.15, c.rng.randf_range(-116, 6)), k, 0.45, c.rng.randf_range(1.0, 1.5))
	c._landmark("ArcoPace", Vector3(-458, 0.15, -280), Vector2(12, 28), 1.0, PI / 2)
	for s in [-1.0, 1.0]: c.avenue("Oak", Vector2(-430 + s * 9.2, -230), Vector2(-430 + s * 9.2, 285), 16.0, 0.4, 1.0)
	c._landmark("Tram", Vector3(-250.6, 0.15, 60), Vector2(2.6, 11.6))


static func _canal(c: City) -> void:
	c.sea(Rect2(-700, 316, 1300, 18), -1.6)
	c.quay(Vector2(-492, 316), Vector2(362, 316), Vector2.DOWN, "gg_rail#4a5a50", "ashlar", -1.8)
	c.quay(Vector2(-700, 334), Vector2(600, 334), Vector2.UP, "gg_rail#4a5a50", "ashlar", -1.8)
	c._slab(Rect2(-700, 334, 1300, 28), 0.15, "ashlar", 4.0, 20.0)
	c._frontage(Rect2(-500, 340, 880, 16), "N", -500, 380, 16.0, "navigli")
	for x in [-330, -170, -20, 170]: c._landmark("Footbridge", Vector3(x, 0, 325), Vector2.ZERO)
	for x in [-390, -250, -95, 75, 240]: c._landmark("Barge", Vector3(x, -1.7, 325 + (x % 3)), Vector2.ZERO, 1.0, PI / 2)
	for x in range(-420, 360, 22): c.prop("Oak", Vector3(x, 0.15, 312.4), x, 0.35, 0.8)
