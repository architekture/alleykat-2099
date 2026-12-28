class_name LevelTokyo
## Tokyo by night, on the left: through the Shibuya scramble, under the torii, the neon of Yasukuni-dori, Ginza, Asakusa, and home to Tokyo Tower.

const NAME := "TOKYO"
const FOLK := {"OFFICE GUY": 5, "EXECUTIVE": 3, "GOTH": 3, "PUNK": 3, "TACO DAD": 1, "COWBOY": 0}
const PLACE := "TOKYO, JP"
const FACTS := "2.9 KM, FLAT. KEEP LEFT"
const FLAVOR := ["37 MILLION PEOPLE AND ALL", "OF THEM SIGNAL. TRAFFIC", "KEEPS LEFT. THE LIZARD", "HAS RIGHT OF WAY."]
const LATLON := Vector2(35.68, 139.76)
const MOOD := 5
const LEFT := true
const VIEW := 480.0
const LIT := 2000.0
const TREES := ["Sakura", "Vending", "Lantern"]
const BUS := {"bus_side": "bus_side_tyo", "bus_front": "bus_front_tyo", "ad_0": "ad_8"}
const ART := {
	"upper": {"neon": ["f_tokyo1", "f_tokyo2", "f_tokyo3"], "ginza": ["f_panel", "f_glass", "f_tokyo1", "f_ribbon"], "downtown": ["f_glass", "f_panel", "f_glass2", "f_ribbon"], "shita": ["f_panel", "f_tokyo3", "f_craft"]},
	"shop": {"neon": ["s_tyo1", "s_tyo2", "s_tyo3", "s_tyo4", "s_tyo5"], "ginza": ["s_tyo6", "s_lobby", "s_tyo2", "s_tyo6"], "downtown": ["s_lobby", "s_tyo2", "s_tyo6"], "shita": ["s_tyo4", "s_tyo1", "s_tyo6", "s_tyo2"]},
	"floors": {"neon": [3, 8], "ginza": [4, 8], "downtown": [6, 12], "shita": [1, 3]},
	"front": {"f_tokyo1": ["Blade0", "Blade1", "Blade2", "Blade3"], "f_tokyo2": ["Blade1", "Blade2", "Blade3"], "f_tokyo3": ["Blade0", "Blade2"]}, "narrow": ["neon", "shita"],
	"signs": [36, 41], "ads": [8, 9], "murals": [15, 17], "neon": ["neon", "ginza", "shita"], "painted": ["shita"], "towers": 150.0, "grime": 0.08, "boards": ["ginza", "neon"],
	"paint": {"downtown": [0.0, 0.06, 0.0, 0.1, 0.18], "shita": [0.18, 0.22, 0.08, 0.04, 0.12], "neon": [0.1, 0.2, 0.0, 0.08, 0.22], "ginza": [0.0, 0.04, 0.0, 0.06, 0.12]}, "scramble": Vector2(-420, 10)}

const NS := [["MEIJI-DORI", -420.0, -430.0, 310.0, 8.0], ["GAIEN-DORI", -240.0, -430.0, 310.0, 8.0], ["SAKURADA-DORI", -60.0, -430.0, 310.0, 8.0],
	["CHUO-DORI", 130.0, -430.0, 310.0, 8.0], ["ASAKUSA-DORI", 320.0, -430.0, 310.0, 8.0]]
const EW := [["YASUKUNI-DORI", -430.0, -420.0, 320.0, 8.0], ["SHINJUKU-DORI", -290.0, -420.0, 320.0, 8.0], ["OMOTESANDO", -140.0, -420.0, 320.0, 8.0],
	["AOYAMA-DORI", 10.0, -420.0, 320.0, 8.0], ["ROPPONGI-DORI", 160.0, -420.0, 320.0, 8.0], ["SHIBA", 310.0, -420.0, 320.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(-420, 280), Vector2(-420, -140), Vector2(-240, -140), Vector2(-240, -430), Vector2(130, -430), Vector2(130, -140), Vector2(320, -140),
	Vector2(320, 160), Vector2(-60, 160), Vector2(-60, 310), Vector2(270, 310)]
const LEG_NAMES := ["MEIJI-DORI", "OMOTESANDO", "GAIEN-DORI", "YASUKUNI-DORI", "CHUO-DORI", "EITAI-DORI", "ASAKUSA-DORI", "ROPPONGI-DORI", "SAKURADA-DORI", "SHIBA PARK"]
const LEG_SIGNS := [37, 38, 39, 40, 41, 42, 43, 44, 78, 79]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 40.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "ginza", "0,0": "downtown", "0,1": ["park", ""], "0,2": ["neon", "NE"], "0,3": "neon", "0,4": "neon", "1,0": "neon", "1,1": "neon", "2,0": "neon", "2,1": ["neon", "NSW"], "1,2": "downtown", "2,2": "ginza",
	"3,0": "neon", "3,1": "neon", "3,2": "shita", "3,3": "shita", "1,3": "downtown", "2,4": ["park", ""], "3,4": "ginza", "1,4": "ginza",
	"W": [[-438.0, -36.0, "neon", "E"], [-36.0, 7.0, "plaza", ""], [7.0, 318.0, "neon", "E"]], "N": [[-900.0, 18.0, "neon", "S"], [18.0, 62.0, "plaza", ""], [62.0, 900.0, "neon", "S"]],
	"E": [[-438.0, -62.0, "shita", "W"], [-62.0, 44.0, "park", ""], [44.0, 318.0, "shita", "W"]], "S": "ginza"}, {"E": 90.0})


static func dress(c: City) -> void:
	c.edges({"E": 24.0, "N": 22.0})
	_shibuya(c)
	_shinjuku(c)
	_east(c)
	c._landmark("TokyoTower", Vector3(35, 0.15, 236), Vector2(54, 54))
	for k in 46:
		var p := Vector2(c.rng.randf_range(-44, 114), c.rng.randf_range(176, 294))
		if (p - Vector2(35, 236)).abs().x > 32.0 or absf(p.y - 236.0) > 32.0: c.prop("Sakura", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.4))
	c.viaduct(-60.0, 8.0, -452.0, 336.0, [[0.0, 8.4, 1.2]], 7.4, "ashlar#a8a8b0", 24.0)       # the loop line crosses the whole town
	for x in [-64.3, -55.7]: c.box(Rect2(x - 0.15, -452, 0.3, 788), 8.6, 0.9, "curb", Vector2(8, 1), "curb")
	c.glide("Train", Vector3(-62.1, 8.6, -700), Vector3(-62.1, 8.6, 640), 62.0, 2.0)
	c.glide("Train", Vector3(-57.9, 8.6, 700), Vector3(-57.9, 8.6, -640), 58.0, 4.0)
	c.sea(Rect2(-1300, 420, 2600, 900))
	c.quay(Vector2(-700, 420), Vector2(700, 420), Vector2.DOWN)
	c._landmark("RainbowBridge", Vector3(120, -4, 660), Vector2.ZERO)
	c.backdrop(Rect2(-900, 880, 1800, 140), ["f_glass", "f_panel", "f_glass2"], 20, 110)
	c.backdrop(Rect2(-760, -640, 270, 980), ["f_glass", "f_panel", "f_tokyo1", "f_glass2"], 16, 130)
	c.backdrop(Rect2(-480, -760, 900, 260), ["f_glass", "f_tokyo2", "f_ribbon"], 16, 150)
	c.backdrop(Rect2(424, -640, 230, 960), ["f_panel", "f_tokyo3", "f_office"], 8, 40)


static func _shibuya(c: City) -> void:
	var b := c.block_at(0, 2)
	c._landmark("ScreenBlock", Vector3(-392.3, 0.15, -17.7), Vector2(31, 31))
	c._frontage(b.grow(-City.WALK), "W", b.position.y + 20.5, -33.6, 16.0, "neon")
	c._frontage(b.grow(-City.WALK), "S", -376.4, b.end.x - 20.5, 16.0, "neon")
	c._landmark("Cylinder", Vector3(-442.6, 0.15, -14), Vector2(19, 30), 1.0, PI / 2)
	c._landmark("GoodDog", Vector3(-409.4, 0.15, 21), Vector2(1.6, 1.6), 1.2, PI)
	c._landmark("GreatTorii", Vector3(-338, 0.0, -140), Vector2.ZERO, 1.0, PI / 2)
	for s in [-1.0, 1.0]: c.map.add_circle(Vector2(-338, -140 + s * 10.6), 1.05)
	for s in [-1.0, 1.0]: c.avenue("Sakura", Vector2(-400, -140 + s * 9.2), Vector2(-250, -140 + s * 9.2), 13.0, 0.35, 1.15)
	for k in 90:                                                         # the shrine's forest
		var p := Vector2(c.rng.randf_range(-404, -256), c.rng.randf_range(-276, -156))
		if absf(p.x + 338) > 8.0: c.prop("Sakura" if k % 4 == 0 else "Oak", Vector3(p.x, 0.15, p.y), k, 0.5, c.rng.randf_range(1.2, 1.9))
	for z in [-190, -215, -240]: c._landmark("GreatTorii", Vector3(-338, 0.1, z), Vector2.ZERO, 0.5)
	for z in range(-160, -270, -12): for s in [-1, 1]: c.prop("Lantern", Vector3(-338 + s * 4.4, 0.15, z), 0, 0.15)


static func _shinjuku(c: City) -> void:
	c._landmark("Kaiju", Vector3(40, 0.15, -449.8), Vector2(34, 23))
	c.map.add_rect(Rect2(18, -470, 44, 14))
	c._landmark("Capsules", Vector3(107, 0.15, -215), Vector2(21.6, 21.6))
	c.front_gap(c.block_at(2, 1), "E", -226.5, -203.5, "neon")
	for s in CityMap.LEG_NAMES.size():                                   # drinks machines, everywhere
		var a: Vector2 = ROUTE[s]
		var d := CityMap.leg_dir(s + 1)
		var r := Vector2(-d.y, d.x)
		for k in int(a.distance_to(ROUTE[s + 1]) / 31.0):
			for side in [-1.0, 1.0]:
				var p: Vector2 = a + d * (18.0 + k * 31.0 + side * 4.0) + r * side * 12.0
				if c.rng.randf() < 0.6 and not CityMap.on_road(p + d * 2.0) and not CityMap.on_road(p - d * 2.0): c.prop("Vending", Vector3(p.x, 0.15, p.y), atan2(-r.x * side, -r.y * side), 0.55)


static func _east(c: City) -> void:
	c._landmark("ThunderGate", Vector3(338, 0.15, -10), Vector2.ZERO, 1.0, -PI / 2)
	for s in [-1.0, 1.0]: c.map.add_rect(Rect2(335, -10 + s * 7.6 - 2.6, 6, 5.2))
	c._landmark("Pagoda", Vector3(384, 0.15, 14), Vector2(20, 20))
	c.map.add_rect(Rect2(352, -62, 6, 106))
	for z in range(-54, 42, 9): c.prop("Lantern", Vector3(334.6, 0.15, z), PI / 2, 0.15)
	for k in 16: c.prop("Sakura", Vector3(c.rng.randf_range(358, 372), 0.15, -56 + k * 6), k, 0.0, 1.4)
	c._landmark("Skytree", Vector3(700, 0, -330), Vector2.ZERO)
	c.avenue("Sakura", Vector2(300, 149.0), Vector2(-50, 149.0), 17.0, 0.35, 1.1)
