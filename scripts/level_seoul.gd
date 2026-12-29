class_name LevelSeoul
## Seoul as the neon comes on: out of Gangnam, over the bridge that sprays a rainbow, across the hump of Itaewon, up to the palace gate,
## along Jongno and up the Namsan road to the tower. The map is folded to fit it in.

const NAME := "SEOUL"
const FOLK := {"OFFICE GUY": 4, "STARTUP GUY": 3, "EXECUTIVE": 3, "GOTH": 3, "COWBOY": 0}
const PLACE := "SEOUL, KR"
const FACTS := "2.9 KM, TOWER AT THE TOP"
const TERRAIN := "ROLLING"
const FLAVOR := ["TEN MILLION PEOPLE, ALL", "LATE. OVER THE RIVER, PAST", "THE PALACE, THEN UP TO THE", "TOWER. SO NO SHORTCUTS."]
const LATLON := Vector2(37.57, 126.98)
const MOOD := 19
const VIEW := 520.0
const LIT := 2000.0
const TREES := ["Ginkgo", "Ginkgo", "Scooter"]
const BUS := {"bus_side": "bus_side_seo", "bus_front": "bus_front_seo", "ad_0": "ad_36"}
const CARS := {"Robotaxi": "OrangeTaxi"}
const ART := {
	"upper": {"gangnam": ["f_gangnam", "f_gangnam", "f_glass", "f_office"], "jongno": ["f_seoul", "f_seoul", "f_gangnam", "f_office"], "itaewon": ["f_villa", "f_villa", "f_seoul"], "hanok": ["f_hanok"]},
	"shop": {"gangnam": ["s_lobby", "s_seo5", "s_seo3", "s_lobby"], "jongno": ["s_seo1", "s_seo2", "s_seo3", "s_seo6", "s_seo5"], "itaewon": ["s_seo4", "s_seo6", "s_seo1", "s_seo2"], "hanok": ["f_hanok", "s_seo4", "f_hanok"]},
	"floors": {"gangnam": [6, 16], "jongno": [3, 8], "itaewon": [2, 4], "hanok": [1, 1]},
	"tint": {"f_seoul": ["ffffff", "e8d8c8", "d0dce4"], "f_villa": ["ffffff", "e8d0c0", "f0e0d0"]},
	"front": {"f_hanok": ["Lanterns"]}, "top": {"f_hanok": ["HanokRoof"]}, "narrow": ["jongno", "itaewon", "hanok"],
	"signs": [120, 125], "ads": [36, 37], "murals": [57, 59], "neon": ["jongno", "itaewon", "gangnam"], "painted": ["itaewon", "jongno"], "towers": 90.0, "grime": 0.07, "boards": ["gangnam", "itaewon"],
	"paint": {"itaewon": [0.16, 0.3, 0.12, 0.06, 0.18], "jongno": [0.12, 0.2, 0.0, 0.06, 0.12], "gangnam": [0.02, 0.08, 0.0, 0.1, 0.16]}}

const NS := [["HANGANG", -380.0, -500.0, 340.0, 8.0], ["NAMDAEMUN", -210.0, -500.0, 340.0, 8.0], ["SEJONG", -40.0, -500.0, 340.0, 10.0], ["BANPO", 130.0, -500.0, 340.0, 8.0], ["DONGHO", 300.0, -500.0, 340.0, 8.0]]
const EW := [["JONGNO", -500.0, -460.0, 300.0, 8.0], ["EULJIRO", -360.0, -380.0, 300.0, 8.0], ["TOEGYERO", -220.0, -380.0, 300.0, 8.0], ["ITAEWON", -80.0, -380.0, 300.0, 8.0],
	["GANGBYEON", 60.0, -380.0, 300.0, 8.0], ["OLYMPIC", 210.0, -380.0, 300.0, 8.0], ["TEHERAN", 340.0, -380.0, 300.0, 8.0]]
const HILLS := [[[-380.0, 9.0], [-210.0, 0.0], [-40.0, 9.0], [130.0, 0.0], [300.0, 8.0]],
	[[-500.0, 2.0], [-360.0, 9.0], [-220.0, 1.0], [-80.0, 8.0], [60.0, 0.0], [210.0, 0.0], [340.0, 7.0]], [[-220.0, 1.0], [-80.0, 0.8], [60.0, 0.0], [210.0, 0.0], [340.0, 0.6]]]

const ROUTE := [Vector2(-190, 340), Vector2(130, 340), Vector2(130, -80), Vector2(-210, -80), Vector2(-210, -360), Vector2(-40, -360), Vector2(-40, -500),
	Vector2(-540, -500), Vector2(-620, -430), Vector2(-740, -450), Vector2(-820, -350), Vector2(-950, -370), Vector2(-1030, -270), Vector2(-1150, -290)]
const LEG_NAMES := ["TEHERAN-RO", "BANPO BRIDGE", "ITAEWON-RO", "NAMDAEMUN-RO", "EULJIRO", "SEJONG-DAERO", "JONGNO",
	"NAMSAN PARK ROAD", "NAMSAN PARK ROAD", "NAMSAN PARK ROAD", "NAMSAN PARK ROAD", "NAMSAN PARK ROAD", "NAMSAN PARK ROAD"]
const LEG_SIGNS := [171, 172, 173, 174, 175, 176, 177, 178, 178, 178, 178, 178, 178]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 10.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 60.0
const RAIL_X := -460.0
const RAIL_STREET := 0
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 11.0], [80.0, 12.0], [320.0, 28.0], [440.0, 29.0], [700.0, 46.0], [820.0, 47.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "jongno", "0,0": "jongno", "1,0": ["plaza", ""], "0,1": ["plaza", ""], "1,1": ["plaza", ""], "3,1": "jongno", "0,2": "itaewon", "1,2": "itaewon", "2,2": "itaewon", "3,2": "itaewon",
	"0,3": "itaewon", "1,3": "itaewon", "2,3": "itaewon", "3,3": "itaewon", "0,4": "river", "1,4": "river", "2,4": "river", "3,4": "river", "0,5": "gangnam", "1,5": ["gangnam", "NEW"], "2,5": "gangnam", "3,5": "gangnam",
	"WR": ["jongno", "N"], "N": [[-400.0, -100.0, "hanok", "S"], [-100.0, 20.0, "plaza", ""], [20.0, 320.0, "hanok", "S"]], "S": "gangnam", "W": [[-500.0, 74.0, "itaewon", "E"], [196.0, 400.0, "gangnam", "E"]], "E": [[-500.0, 74.0, "jongno", "W"], [196.0, 400.0, "gangnam", "W"]]}, {}, RAIL_X)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges()
	c.river(4, -900.0, 1100.0, "ashlar")
	_south(c)
	_palace(c)
	_namsan(c)
	c.backdrop(Rect2(-460, 400, 860, 230), ["f_gangnam", "f_glass", "f_gangnam"], 30, 110)
	c.backdrop(Rect2(360, 200, 230, 200), ["f_gangnam", "f_glass"], 30, 90)
	c.backdrop(Rect2(360, -560, 230, 620), ["f_seoul", "f_gangnam", "f_office"], 14, 60)
	c.backdrop(Rect2(60, -790, 330, 190), ["f_seoul", "f_office"], 12, 34, 30.0)


static func _south(c: City) -> void:
	c.front_gap(c.block_at(1, 5), "S", -176.0, -132.0, "gangnam")
	c._landmark("Hands", Vector3(-154, 0.15, 312), Vector2(16, 9), 1.8)
	c._landmark("RainbowBridge", Vector3(130, 0.15, 135), Vector2.ZERO)
	c._landmark("FloatingIslands", Vector3(28, -4, 168), Vector2.ZERO, 0.8)
	c._landmark("GoldTower", Vector3(-560, 0, 300), Vector2.ZERO, 1.1)
	c._landmark("LotteTower", Vector3(560, 0, 470), Vector2.ZERO)
	for x in range(-360, 290, 46):
		if absf(x - 130) > 14 and absf(x + 40) > 14 and absf(x + 210) > 14: c.prop("Ginkgo", Vector3(x, 0.15, 48.5), x, 0.4)


static func _palace(c: City) -> void:
	c._landmark("Gwanghwamun", Vector3(-40, 0.15, -532), Vector2(42, 14))
	c.box(Rect2(-150, -760, 220, 198), -4.0, 15.0, "gatestone", Vector2(8, 6), "grass")
	c._landmark("ThroneHall", Vector3(-40, 0.15, -610), Vector2.ZERO, 1.2)
	c._landmark("Bugaksan", Vector3(-40, -4, -960), Vector2.ZERO)
	for s in [-1.0, 1.0]:
		c.prop("Haetae", Vector3(-40 + s * 25.0, 0.15, -518), 0.0, 1.6, 1.2)
		for k in 4:                                                      # the palace wall, stepping down the hill
			var x: float = -40.0 + s * (26.0 + k * 10.0)
			c.box(Rect2(x - 5.0, -536, 10, 3), -4.0, CityMap.hill(Vector2(x, -536)) + 10.0, "gatestone", Vector2(8, 6), "kawara")
	c._landmark("KingSejong", Vector3(-78, 0.15, -430), Vector2(6, 6), 1.3, PI)
	for z in range(-480, -374, 15): c.prop("Ginkgo", Vector3(-57, 0.15, z), z, 0.4, 1.1)
	for k in 26:
		var p := Vector2(c.rng.randf_range(-192, -92), c.rng.randf_range(-482, -378))
		c.prop("Ginkgo" if k % 5 else "SojuTent", Vector3(p.x, 0.15, p.y), k if k % 5 else 0, 0.6, c.rng.randf_range(0.9, 1.2) if k % 5 else 1.0)
	c._landmark("Namdaemun", Vector3(-295, 0.0, -290), Vector2(30, 14), 1.4, 0.0)
	c._landmark("DesignPlaza", Vector3(-126, -0.5, -292), Vector2(108, 42), 1.0, PI)
	for k in 34:                                                         # round the old gate and the new museum
		var p := Vector2(c.rng.randf_range(-362, -62), -232.0 if k % 2 else -347.0)
		if not NS.any(func(s: Array) -> bool: return absf(s[1] - p.x) < 14.0): c.prop("SojuTent" if k % 7 == 0 else "Ginkgo", Vector3(p.x, 0.0, p.y), 0.0 if k % 7 == 0 else float(k), 0.6)


static func _namsan(c: City) -> void:
	c.mountain_road([Rect2(-1470, -900, 1000, 900)], 36.0, "andes", "andesrock", [["Ginkgo", 0.6], ["Boulder", 0.1], ["Oak", 0.3]], 1500, 9.0)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 26.0
	c._landmark("NamsanTower", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]), p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	c.map.add_circle(p, 10.0)
	for k in 12: c.roadside("LoveLocks", 560.0 + k * 13.0, 10.8 * (1 if k % 2 else -1))
	for k in 5: c.roadside("LockTree", 700.0 + k * 9.0, 12.6 * (1 if k % 2 else -1), 1.6)
