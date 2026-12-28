class_name LevelParis
## Paris at the pink end of the day: from the red windmill, through the Arc, down the Champs-Elysees, past the pyramid, over the Seine and
## back along the quai to finish between the feet of the Eiffel Tower.

const NAME := "PARIS"
const FOLK := {"EXECUTIVE": 4, "TOURIST": 4, "LINE COOK": 3, "JOGGER": 3, "COWBOY": 0}
const PLACE := "PARIS, FR"
const FACTS := "2.7 KM, FLAT, SOME COBBLES"
const FLAVOR := ["THEY RACE HERE EVERY JULY.", "NOT LIKE THIS. FINISH UNDER", "THE BIG IRON ONE. EVERYONE", "IS ON STRIKE EXCEPT YOU."]
const LATLON := Vector2(48.86, 2.35)
const MOOD := 13
const VIEW := 480.0
const LIT := 2000.0
const ROADS := {"CHAMPS ELYSEES": "cobble", "RIVOLI": "cobble"}
const TREES := ["Oak", "Terrasse", "Morris", "Oak"]
const BUS := {"bus_side": "bus_side_par", "bus_front": "bus_front_par", "ad_0": "ad_24"}
const CARS := {"Robotaxi": "Deuche"}
const ART := {
	"upper": {"luxe": ["f_haussmann"], "faubourg": ["f_haussmann", "f_faubourg", "f_brique", "f_faubourg"]},
	"shop": {"luxe": ["s_par5", "s_par1", "s_par4", "s_par6"], "faubourg": ["s_par1", "s_par2", "s_par3", "s_par4", "s_par6"]},
	"floors": {"luxe": [4, 5], "faubourg": [3, 5]},
	"tint": {"f_haussmann": ["ffffff", "f8f0e0", "f0ecec"], "f_faubourg": ["ffffff", "f8e8d0", "e8e8f0"]},
	"attic": {"f_haussmann": "attic", "f_faubourg": "attic", "f_brique": "attic"}, "top": {"f_haussmann": ["Chimneys"], "f_faubourg": ["Chimneys"], "f_brique": ["Chimneys"]},
	"signs": [84, 89], "ads": [24, 25], "murals": [39, 41], "neon": [], "painted": ["faubourg"], "towers": 60.0, "grime": 0.07, "boards": ["faubourg"],
	"paint": {"faubourg": [0.18, 0.3, 0.1, 0.06, 0.0], "luxe": [0.0, 0.06, 0.0, 0.05, 0.0]}}

const NS := [["GRENELLE", -680.0, -470.0, 320.0, 8.0], ["ETOILE", -380.0, -470.0, 320.0, 8.0], ["CONCORDE", -200.0, -470.0, 320.0, 8.0],
	["OPERA", -20.0, -470.0, 320.0, 8.0], ["SEBASTOPOL", 150.0, -470.0, 320.0, 8.0], ["BASTILLE", 330.0, -470.0, 320.0, 8.0]]
const EW := [["CLICHY", -470.0, -680.0, 330.0, 8.0], ["HAUSSMANN", -320.0, -680.0, 330.0, 8.0], ["CHAMPS ELYSEES", -170.0, -680.0, 330.0, 8.0],
	["RIVOLI", -30.0, -680.0, 330.0, 8.0], ["QUAI", 180.0, -680.0, 330.0, 8.0], ["CHAMP DE MARS", 320.0, -680.0, 330.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(300, -470), Vector2(-20, -470), Vector2(-20, -320), Vector2(-380, -320), Vector2(-380, -170), Vector2(-20, -170), Vector2(-20, -30),
	Vector2(150, -30), Vector2(150, 180), Vector2(-380, 180), Vector2(-380, 320), Vector2(-600, 320)]
const LEG_NAMES := ["BOULEVARD DE CLICHY", "AVENUE DE L'OPERA", "BOULEVARD HAUSSMANN", "ETOILE", "CHAMPS-ELYSEES", "CONCORDE", "RUE DE RIVOLI", "PONT NEUF", "QUAI D'ORSAY", "GRENELLE", "CHAMP DE MARS"]
const LEG_SIGNS := [111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 120]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 70.0
const RAIL_X := -INF
const BRIDGE := -1
const NORTH_BANK := 56.0
const SOUTH_BANK := 12.0

static var BLOCKS := CityMap.grid(NS, EW, {"*": "faubourg", "0,1": ["luxe", "NSW"], "1,1": ["luxe", "NES"], "2,1": "luxe", "3,1": "luxe", "2,0": "luxe", "1,2": "luxe", "0,2": "luxe", "3,0": ["luxe", "E"], "2,2": ["plaza", ""], "3,2": "luxe", "4,2": ["plaza", ""],
	"0,3": "none", "1,3": "none", "2,3": "none", "3,3": "none", "4,3": "none", "0,4": ["park", ""], "1,4": ["park", ""],
	"N": [[-900.0, 66.0, "faubourg", "S"], [66.0, 114.0, "plaza", ""], [114.0, 900.0, "faubourg", "S"]], "S": [[-900.0, -372.0, "park", ""], [-372.0, 900.0, "faubourg", "N"]],
	"E": [[-478.0, 26.0, "faubourg", "W"], [160.0, 328.0, "faubourg", "W"]], "W": [[-478.0, 26.0, "faubourg", "E"], [160.0, 328.0, "park", ""]]}, {"S": 96.0}) + [
	[-672, -388, -22, 34, "plaza", ""], [-372, -208, -22, 34, "plaza", ""], [-192, -28, -22, 34, "plaza", ""], [-12, 142, -22, 34, "plaza", ""], [158, 322, -22, 34, "plaza", ""],
	[-672, -388, 160, 172, "plaza", ""], [-372, -208, 160, 172, "plaza", ""], [-192, -28, 160, 172, "plaza", ""], [-12, 142, 160, 172, "plaza", ""], [158, 322, 160, 172, "plaza", ""]]


static func dress(c: City) -> void:
	c.edges({"S": 80.0})
	c.river(3, -1200.0, 900.0, "ashlar", "gg_rail#4a5a50", NORTH_BANK, SOUTH_BANK)
	_north(c)
	_champs(c)
	_seine(c)
	_tower(c)
	c.backdrop(Rect2(-900, -760, 520, 220), ["f_haussmann", "f_faubourg"], 16, 26)
	c.backdrop(Rect2(200, -760, 420, 220), ["f_haussmann", "f_faubourg"], 16, 26)
	c.backdrop(Rect2(400, -520, 230, 540), ["f_haussmann", "f_brique", "f_faubourg"], 16, 28)
	c.backdrop(Rect2(400, 170, 230, 260), ["f_haussmann", "f_faubourg"], 16, 28)
	c.backdrop(Rect2(-340, 440, 900, 200), ["f_haussmann", "f_faubourg"], 16, 30)
	c.backdrop(Rect2(-1080, -520, 330, 500), ["f_haussmann", "f_faubourg"], 16, 28)
	c.backdrop(Rect2(-1300, -900, 200, 1000), ["f_glass", "f_office"], 40, 160)          # La Defense


static func _north(c: City) -> void:
	c._landmark("Moulin", Vector3(90, 0.15, -484), Vector2.ZERO)
	c.map.add_rect(Rect2(73, -500, 34, 17))
	c._landmark("SacreCoeur", Vector3(-10, 0, -745), Vector2.ZERO)
	c._landmark("Garnier", Vector3(4, 0.15, -395), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(0, -427, 72, 64))
	for x in range(-660, 320, 22): for z in [-460.0, -480.0]: c.avenue("Oak", Vector2(x, z), Vector2(x, z), 9.0, 0.4, 1.0)


static func _champs(c: City) -> void:
	c._landmark("Arc", Vector3(-380, 0.0, -245), Vector2.ZERO)
	for s in [-1.0, 1.0]: c.map.add_rect(Rect2(-380 + s * 20.6 - 9.4, -256.2, 18.8, 22.4))
	c.front_gap(c.block_at(0, 1), "E", -270.0, -220.0, "luxe")
	c.front_gap(c.block_at(1, 1), "W", -270.0, -220.0, "luxe")
	for s in [-1.0, 1.0]: c.avenue("Oak", Vector2(-660, -170 + s * 10.2), Vector2(-30, -170 + s * 10.2), 14.0, 0.4, 1.1)
	for x in range(-355, -210, 11): for z in [-157.6, -182.4]: c.avenue("Terrasse", Vector2(x, z), Vector2(x, z), 9.0, 0.7, 1.0, 0.0)
	c._landmark("GrandPalais", Vector3(-132, 0.15, -104), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-187, -122, 110, 36))
	c._landmark("Obelisque", Vector3(-50, 0.15, -100), Vector2(8, 8))
	for z in [-139.0, -62.0]:
		c._landmark("Fontaine", Vector3(-52, 0.15, z), Vector2.ZERO)
		c.map.add_circle(Vector2(-52, z), 8.2)
	for k in 9: c.prop("Oak", Vector3(-182 + k * 13, 0.15, -52), k, 0.4, 1.1)
	c._landmark("Pompidou", Vector3(214, 0.15, -73), Vector2.ZERO)
	c.map.add_rect(Rect2(172, -104, 84, 36))
	for k in 6: c.prop("Morris", Vector3(170 + k * 26, 0.15, -44), k, 0.8)
	for i in CityMap.LEG_NAMES.size() - 2:                               # a way down to the trains before every corner
		var d := CityMap.leg_dir(i + 1)
		var p: Vector2 = ROUTE[i + 1] - d * 34.0
		var r := d.orthogonal() * (1.0 if i % 2 else -1.0)
		var q := p + r * 11.2
		if i == 7 or c.map.blocked(q): continue
		c.prop("Metro", Vector3(q.x, 0.15, q.y), atan2(d.x, d.y), 1.4)


static func _seine(c: City) -> void:
	c._landmark("Louvre", Vector3(65, 0.15, -4), Vector2(28, 28), 1.0, PI)
	c.map.add_rect(Rect2(-7, 11.5, 144, 15))
	c.box(Rect2(-6, 64, 142, 66), -4.6, 4.75, "ashlar", Vector2(8, 8), "ashlar")          # the island
	c._landmark("NotreDame", Vector3(116, 0.15, 97), Vector2.ZERO, 1.0, PI / 2)
	for k in 10: c.prop("Oak", Vector3(2 + k * 4, 0.15, 74 if k % 2 else 120), k, 0.0, 1.2)
	for x in range(-660, 325, 9):
		c.avenue("Oak" if x % 2 else "Bouquiniste", Vector2(x, 162.4), Vector2(x, 162.4), 9.0, 0.6, 1.0, PI)
		if x < -20 or x > 155: c.avenue("Oak", Vector2(x, 14 + (x % 3) * 6), Vector2(x, 14 + (x % 3) * 6), 9.0, 0.4, 1.2)
	c.glide("BateauMouche", Vector3(-900, -5.3, 49), Vector3(700, -5.3, 49), 150.0)
	c.glide("BateauMouche", Vector3(700, -5.3, 145), Vector3(-900, -5.3, 145), 170.0)
	c._landmark("Invalides", Vector3(-290, 0.15, 214), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-339, 207, 98, 38))
	for k in 20: c.prop("Oak", Vector3(-362 + (k % 10) * 16, 0.15, 262 if k < 10 else 300), k, 0.4, 1.2)
	c._landmark("Montparnasse", Vector3(90, 0, 455), Vector2.ZERO)


static func _tower(c: City) -> void:
	c._landmark("Eiffel", Vector3(-600, 0.0, 320), Vector2.ZERO)
	for a in [-1.0, 1.0]: for b in [-1.0, 1.0]: c.map.add_rect(Rect2(-600 + a * 50.0 - 13.6, 320 + b * 50.0 - 13.6, 27.2, 27.2))
	for s in [-1.0, 1.0]: c.avenue("Oak", Vector2(-520, 320 + s * 13.0), Vector2(-396, 320 + s * 13.0), 12.0, 0.4, 1.2)
	for k in 60:
		var p := Vector2(c.rng.randf_range(-664, -396), c.rng.randf_range(196, 410))
		if absf(p.y - 320) > 18.0 and p.distance_to(Vector2(-600, 320)) > 92.0: c.prop("Oak", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(1.0, 1.5))
