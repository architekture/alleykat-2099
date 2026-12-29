class_name LevelRome
## Rome in the long light of the afternoon: along the Tiber to the round castle, over the bridge of statues, past everything on the postcard rack,
## all the way round the Colosseum, and out through the gate onto the Appian Way. The map is folded to fit it in.

const NAME := "ROME"
const CLIMATE := "hot"
const FOLK := {"TOURIST": 6, "NANA": 4, "EXECUTIVE": 2, "COWBOY": 0}
const PLACE := "ROME, IT"
const FACTS := "3.1 KM, ROLLING, COBBLED"
const TERRAIN := "ROLLING"
const FLAVOR := ["ALL ROADS LEAD HERE. MOST", "HAVEN'T BEEN RESURFACED", "SINCE. ROUND THE RUIN,", "THROUGH THE GATE, AND OUT."]
const LATLON := Vector2(41.90, 12.50)
const MOOD := 23
const VIEW := 520.0
const LIT := 2000.0
const ROADS := {"ANGELI": "setts", "CORSO": "setts", "FORI": "setts", "RAIL": "setts_worn"}
const TREES := ["RomePine2", "Nasone", "Tavolini", "RomePine2", "Motorino"]
const BUS := {"ad_0": "ad_66"}
const CARS := {"Bus": "TramOtto", "Robotaxi": "Cinquino"}
const ART := {
	"upper": {"centro": ["f_ocra", "f_ocra2", "f_ocra", "f_travert"], "monti": ["f_ocra2", "f_ocra", "f_ocra2"], "grand": ["f_travert", "f_ocra", "f_travert"]},
	"shop": {"centro": ["s_rom1", "s_rom2", "s_rom5", "s_rom6", "s_rom4"], "monti": ["s_rom3", "s_rom4", "s_rom1", "s_rom5"], "grand": ["s_rom6", "s_rom2", "s_lobby", "s_rom4"]},
	"floors": {"centro": [3, 5], "monti": [2, 4], "grand": [4, 5]},
	"tint": {"f_ocra": ["ffffff", "ffd8a8", "f8c0a0", "fff0c8", "f0c890"], "f_ocra2": ["ffffff", "f8d0b0", "f0b898", "ffe0b8"], "f_travert": ["ffffff", "f8e8d0", "f4dcc0"]},
	"front": {"f_ocra2": ["EstendalRoma", "EstendalIvy"], "f_ocra": ["EstendalIvy"]}, "roof": "tileroof", "narrow": ["monti"],
	"signs": [144, 149], "ads": [66, 67], "murals": [81, 83], "neon": ["grand"], "painted": ["monti", "centro"], "towers": 60.0, "grime": 0.09, "boards": ["monti"],
	"paint": {"monti": [0.16, 0.3, 0.08, 0.04, 0.05], "centro": [0.08, 0.2, 0.0, 0.05, 0.0], "grand": [0.0, 0.08, 0.0, 0.05, 0.1]}, "edge": "monti"}

const NS := [["OSTIENSE", -380.0, -430.0, 280.0, 8.0], ["CAVOUR", -210.0, -430.0, 280.0, 8.0], ["ANGELI", -40.0, -430.0, 280.0, 8.0], ["SISTINA", 130.0, -430.0, 280.0, 8.0], ["VENETO", 300.0, -430.0, 280.0, 8.0]]
const EW := [["LUNGOTEVERE", -430.0, -380.0, 300.0, 8.0], ["TIBERINA", -300.0, -380.0, 300.0, 8.0], ["CORSO", -160.0, -380.0, 300.0, 8.0], ["NAZIONALE", -20.0, -380.0, 300.0, 8.0],
	["FORI", 120.0, -380.0, 300.0, 8.0], ["PORTA", 280.0, -460.0, 300.0, 8.0]]
const HILLS := [[[-380.0, 3.0], [-210.0, 8.0], [-40.0, 2.0], [130.0, 9.0], [300.0, 4.0]],
	[[-430.0, 0.0], [-300.0, 0.0], [-160.0, 5.0], [-20.0, 12.0], [120.0, 5.0], [280.0, 8.0]], [[-430.0, 0.0], [-300.0, 0.0], [-160.0, 1.0], [280.0, 1.0]]]

const ROUTE := [Vector2(280, -430), Vector2(-40, -430), Vector2(-40, -160), Vector2(130, -160), Vector2(130, -20), Vector2(-210, -20), Vector2(-210, 120), Vector2(130, 120), Vector2(130, 280),
	Vector2(-540, 280), Vector2(-650, 330), Vector2(-770, 315), Vector2(-870, 395), Vector2(-990, 385), Vector2(-1080, 440)]
const LEG_NAMES := ["LUNGOTEVERE", "PONTE DEGLI ANGELI", "VIA DEL CORSO", "VIA SISTINA", "VIA NAZIONALE", "VIA CAVOUR", "VIA DEI FORI", "VIA SISTINA", "PORTA APPIA",
	"APPIA ANTICA", "APPIA ANTICA", "APPIA ANTICA", "APPIA ANTICA", "APPIA ANTICA"]
const LEG_SIGNS := [209, 210, 211, 212, 213, 214, 215, 212, 216, 217, 217, 217, 217, 217]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 60.0
const RISE := 0.02                          # open fields either side of the road out of town
const RAIL_X := -460.0
const RAIL_STREET := 5
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 11.0], [80.0, 12.0], [240.0, 20.0], [360.0, 15.0], [520.0, 24.0], [660.0, 25.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "centro", "0,0": "river", "1,0": "river", "2,0": "river", "3,0": "river", "0,1": "monti", "2,1": ["centro", "NEW"], "1,2": ["grand", "NEW"], "2,2": "grand", "3,2": ["grand", "NES"], "0,3": ["grand", "NSW"],
	"1,3": ["plaza", ""], "2,3": ["park", ""], "3,3": "monti", "0,4": ["monti", "NEW"], "1,4": "monti", "2,4": "monti", "3,4": "monti",
	"N": [[-900.0, -95.0, "monti", "S"], [-95.0, 15.0, "plaza", ""], [15.0, 900.0, "monti", "S"]], "WR": ["monti", "S"], "S": "monti",
	"W": [[-500.0, -413.0, "monti", "E"], [-317.0, 400.0, "monti", "E"]], "E": [[-500.0, -413.0, "monti", "W"], [-317.0, 400.0, "monti", "W"]]}, {}, RAIL_X, 5)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges()
	_tiber(c)
	_centro(c)
	_ruins(c)
	_appia(c)
	c.backdrop(Rect2(-460, -720, 900, 170), ["f_ocra", "f_ocra2", "f_travert"], 14, 24, 40.0)
	c.backdrop(Rect2(372, -300, 260, 640), ["f_ocra", "f_ocra2", "f_travert"], 14, 24, 40.0)
	c.backdrop(Rect2(-700, -300, 240, 500), ["f_ocra", "f_ocra2"], 12, 22, 40.0)
	c._landmark("Cupolone", Vector3(-640, 0, -780), Vector2.ZERO, 1.0, 0.7)


static func _tiber(c: City) -> void:
	c.river(0, -900.0, 900.0, "ashlar#e8dcc4", "gg_rail#8a8070")
	c._landmark("Castel", Vector3(-40, 0.15, -505), Vector2.ZERO)
	for s in [-1.0, 1.0]:                                                # five a side, all of them slightly surprised to see you
		for k in 5: c.prop("Angelo", Vector3(-40 + s * 10.4, 1.15, -406 + k * 20.5), -s * PI / 2, 0.0, 1.15)
	for x in range(-370, 296, 23):
		for z in [-418.5, -311.5]: if absf(x + 40) > 20 and absf(x - 130) > 12 and absf(x + 210) > 12: c.prop("RomePine", Vector3(x, 0.15, z), x, 0.4)


static func _centro(c: City) -> void:
	c.front_gap(c.block_at(2, 1), "S", 24.0, 66.0, "centro")
	c._landmark("Pantheon", Vector3(45, 0.15, -192), Vector2(36, 10))
	c.map.add_circle(Vector2(45, -208), 21.0)
	c.map.add_rect(Rect2(28, -211, 34, 17))
	for x in [27.0, 63.0]: c.prop("Tavolini", Vector3(x, 0.15, -176), PI / 2, 1.6)
	c.front_gap(c.block_at(3, 2), "W", -120.0, -72.0, "grand")
	c._landmark("Scalinata", Vector3(147, 0.15, -96), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(147, -111, 34, 30))
	c.map.add_rect(Rect2(179, -119, 30, 46))
	c.front_gap(c.block_at(1, 2), "S", -147.0, -103.0, "grand")
	c._landmark("Fontana", Vector3(-125, 0.15, -52), Vector2.ZERO)
	c.map.add_circle(Vector2(-125, -45), 14.6)
	c.map.add_rect(Rect2(-145, -68, 40, 17))
	c.front_gap(c.block_at(0, 3), "E", 10.0, 90.0, "grand")
	c._landmark("Vittoriano", Vector3(-248, 0.15, 50), Vector2.ZERO, 0.95, PI / 2)
	c.map.add_rect(Rect2(-266, 14, 38, 72))


static func _ruins(c: City) -> void:
	c._landmark("Colosseo", Vector3(-125, 0.15, 50), Vector2.ZERO, 1.0, PI)
	for k in 5: c.map.add_rect(Rect2(-125.0 - 26.0 - 6.5 * k, 50.0 - [40.0, 36.0, 31.0, 24.0, 14.0][k], 52.0 + 13.0 * k, [80.0, 72.0, 62.0, 48.0, 28.0][k]))
	c._landmark("ArcoTrionfo", Vector3(-62, 0.15, 98), Vector2(27, 9), 0.9, PI / 5)
	c._landmark("ForoRuins", Vector3(44, 0.0, 62), Vector2(66, 40), 1.1, PI)
	for k in 34:
		var p := Vector2(c.rng.randf_range(-24, 116), c.rng.randf_range(-4, 106))
		if not Rect2(2, 34, 84, 56).has_point(p): c.prop(["RomePine", "Cipresso", "RomePine2", "Gatto"][k % 4], Vector3(p.x, 0.0, p.y), k, 0.4 if k % 4 < 3 else 0.0, c.rng.randf_range(0.9, 1.2))
	for p in [Vector2(-194, 4), Vector2(-194, 100), Vector2(-56, 4), Vector2(-178, 104), Vector2(-60, 20)]: c.prop("RomePine", Vector3(p.x, 0.15, p.y), p.x, 0.4, 1.15)
	for k in 14: c.prop("Motorino", Vector3(-118 + k * 1.5, 0.15, 106.5), 0.25, 0.5)
	c.front_gap(c.block_at(0, 4), "S", -330.0, -298.0, "monti")
	c._landmark("Piramide", Vector3(-314, 0.15, 254), Vector2(20, 20))


static func _appia(c: City) -> void:
	c.mountain_road([Rect2(-1470, 60, 1000, 700)], 7.0, "meadow", "cliff", [["RomePine", 0.4], ["RomePine2", 0.2], ["Cipresso", 0.3], ["Boulder", 0.1]], 620, 9.0)
	c._landmark("PortaAppia", Vector3(-486, CityMap.rail_height(CityMap.line_s[CityMap.rail_i] + 26.0), 280), Vector2.ZERO, 1.0, PI / 2)
	for s in [-1.0, 1.0]: c.map.add_circle(Vector2(-486, 280.0 + s * 16.4), 6.4)
	for k in 17:                                                         # straight across the fields, whatever the road does
		if k in [4, 5, 11]: continue
		var p := Vector2(-560, 212).lerp(Vector2(-1290, 318), k / 16.0)
		c._landmark("Acquedotto", Vector3(p.x, 17.0, p.y), Vector2.ZERO, 1.0, -atan2(106.0, -730.0))
	for k in 26: c.roadside("RomePine" if k % 3 else "Cipresso", 70.0 + k * 24.0, 11.6 * (1 if k % 2 else -1), 1.1)
	for k in 5: c.roadside("Sepolcro", 100.0 + k * 118.0, 13.6 * (-1 if k % 2 else 1), 1.1)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 28.0
	c._landmark("Mausoleo", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]), p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	c.map.add_circle(p, 17.0)
	c.map.add_circle(p + Vector2(-f.y, f.x) * 22.0, 13.0)
	c.map.add_circle(p - Vector2(-f.y, f.x) * 22.0, 13.0)
