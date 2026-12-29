class_name LevelMontreal
## Montreal in the blue hour: along the Old Port, past the basilica, down Sainte-Catherine, up the Main through the Plateau,
## and up the mountain to the cross.

const NAME := "MONTREAL"
const CLIMATE := "cold"
const FOLK := {"LINE COOK": 3, "PUNK": 3, "COWBOY": 0}
const PLACE := "MONTREAL, QC"
const FACTS := "3.1 KM, CLIMBS 100 M"
const TERRAIN := "HILLY"
const FLAVOR := ["TWO SEASONS: WINTER, AND", "CONES. OLD PORT TO THE", "CROSS. YOUR FINGERS ARE", "NOT COMING WITH YOU."]
const LATLON := Vector2(45.5, -73.57)
const MOOD := 3
const WEATHER := "snow"
const VIEW := 480.0
const LIT := 2000.0
const LAWN := "snow"
const PAVE := "pave_snow"
const TREES := ["BareTree", "BareTree", "Cone"]
const BUS := {"bus_side": "bus_side_mtl", "bus_front": "bus_front_mtl", "ad_0": "ad_4"}
const ART := {
	"upper": {"plateau": ["f_triplex", "f_triplex", "f_triplex", "f_greystone"], "downtown": ["f_office", "f_glass", "f_greystone", "f_ribbon"], "oldport": ["f_greystone", "f_greystone", "f_brick"]},
	"shop": {"plateau": ["s_mtl1", "s_mtl1", "s_mtl1", "s_mtl3", "s_mtl5"], "downtown": ["s_lobby", "s_mtl2", "s_mtl4", "s_mtl6"], "oldport": ["s_mtl5", "s_mtl6", "s_mtl4", "s_mtl2"]},
	"floors": {"plateau": [2, 2], "downtown": [3, 9], "oldport": [2, 4]},
	"tint": {"f_triplex": ["ffffff", "e8d0c0", "ffd8b8", "c8c0c8", "f0b8a0"], "f_greystone": ["ffffff", "e8e0d8", "d8dce4"]},
	"front": {"f_triplex": ["Stairs"]}, "narrow": ["plateau"], "roof": "snow",
	"signs": [24, 29], "ads": [4, 5], "murals": [9, 11], "neon": ["downtown"], "painted": ["plateau", "downtown"], "towers": 95.0, "grime": 0.09, "boards": ["oldport"],
	"paint": {"plateau": [0.0, 0.16, 0.0, 0.0, 0.0], "downtown": [0.14, 0.26, 0.12, 0.1, 0.22], "oldport": [0.05, 0.12, 0.0, 0.05, 0.0]}, "edge": "downtown"}

const NS := [["PARC", -420.0, -450.0, 290.0, 8.0], ["UNIVERSITY", -200.0, -450.0, 290.0, 8.0], ["SAINT-LAURENT", 0.0, -450.0, 290.0, 8.0],
	["SAINT-DENIS", 200.0, -450.0, 290.0, 8.0], ["BERRI", 400.0, -450.0, 290.0, 8.0]]
const EW := [["MONT-ROYAL", -450.0, -500.0, 400.0, 8.0], ["RACHEL", -300.0, -420.0, 400.0, 8.0], ["SHERBROOKE", -150.0, -420.0, 400.0, 8.0],
	["SAINTE-CATHERINE", 0.0, -420.0, 400.0, 8.0], ["NOTRE-DAME", 150.0, -420.0, 400.0, 8.0], ["DE LA COMMUNE", 290.0, -420.0, 400.0, 8.0]]
const HILLS := [[[-420.0, 0.0], [400.0, 0.0]], [[-450.0, 24.0], [-300.0, 20.0], [-150.0, 15.0], [0.0, 8.0], [150.0, 5.0], [290.0, 0.0]]]

const ROUTE := [Vector2(370, 290), Vector2(200, 290), Vector2(200, 150), Vector2(-200, 150), Vector2(-200, 0), Vector2(0, 0), Vector2(0, -450),
	Vector2(-640, -450), Vector2(-740, -540), Vector2(-900, -570), Vector2(-980, -690), Vector2(-1140, -720), Vector2(-1230, -830), Vector2(-1400, -880)]
const LEG_NAMES := ["RUE DE LA COMMUNE", "RUE SAINT-DENIS", "RUE NOTRE-DAME", "RUE UNIVERSITY", "SAINTE-CATHERINE", "BOUL SAINT-LAURENT", "AV DU MONT-ROYAL",
	"CHEMIN OLMSTED", "CHEMIN OLMSTED", "CHEMIN OLMSTED", "CHEMIN OLMSTED", "CHEMIN OLMSTED", "CHEMIN OLMSTED"]
const LEG_SIGNS := [21, 22, 23, 24, 25, 26, 27, 28, 28, 28, 28, 28, 28]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 110.0
const RAIL_X := -500.0
const RAIL_STREET := 0
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 24.0], [240.0, 43.0], [480.0, 64.0], [720.0, 82.0], [980.0, 102.0], [1200.0, 103.0]]

static var BLOCKS := CityMap.grid(NS, EW, {"*": "plateau", "0,2": "downtown", "1,2": "downtown", "2,2": "downtown", "3,2": "downtown",
	"0,3": ["park", ""], "1,3": ["park", "E"], "2,3": "downtown", "3,3": "downtown", "0,4": "oldport", "1,4": ["oldport", "ESW"], "2,4": "oldport", "3,4": ["oldport", "NEW"],
	"WR": ["plateau", "N"], "S": [[-900.0, 900.0, "plaza", ""]], "W": [[-450.0, -150.0, "plateau", "E"], [-150.0, 400.0, "downtown", "E"]], "E": [[-458.0, -150.0, "plateau", "W"], [-150.0, 400.0, "downtown", "W"]]}, {"S": 14.0}, RAIL_X)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges({"S": 14.0})
	_port(c)
	_town(c)
	_mountain(c)


static func _port(c: City) -> void:
	c.sea(Rect2(-1200, 312, 2400, 800))
	c.quay(Vector2(-482, 312), Vector2(462, 312), Vector2.DOWN)
	for r in [Rect2(170, 312, 120, 56), Rect2(-60, 330, 160, 60), Rect2(-330, 312, 90, 70)]: c.box(r, -4.6, 4.75, "ashlar", Vector2(8, 8), "pave_snow")      # piers
	c._landmark("GrandeRoue", Vector3(232, 0.15, 342), Vector2.ZERO)
	c._landmark("Farine", Vector3(20, 0.15, 360), Vector2.ZERO, 1.0, PI / 2 + 0.3)
	for i in [[Rect2(-140, 560, 460, 260), "Habitat", Vector3(60, 0, 610), PI], [Rect2(330, 600, 280, 260), "Biosphere", Vector3(440, 0, 690), PI]]:       # the islands
		c.box(i[0], -5, 5, "snowrock", Vector2(16, 8), "snow")
		c._landmark(i[1], i[2], Vector2.ZERO, 1.0, i[3])
	c._landmark("JCBridge", Vector3(620, -4, 560), Vector2.ZERO, 1.0, PI / 2 - 0.35)
	c._landmark("Bonsecours", Vector3(300, 0.15, 270), Vector2.ZERO)                          # the market with the silver dome
	c.map.add_rect(Rect2(251, 258, 98, 22))
	for x in range(-460, 460, 26):
		c.prop("BareTree", Vector3(x, 0.15, 308), x, 0.3, 0.9)
	for x in [-60, -35, 20, 120, 236, 330]: c.prop("Snowman", Vector3(x, 0.15, 306.5), PI + x, 0.5)
	for x in range(150, 225, 9): c.prop("Cone", Vector3(x, 0.15, 299.0), x)


static func _town(c: City) -> void:
	c._landmark("Basilica", Vector3(-100, 0.15, 170), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-122, 163, 44, 66))
	c.front_gap(c.block_at(1, 4), "N", -123, -77, "oldport")
	for p in [Vector2(-160, 120), Vector2(-130, 128), Vector2(-70, 128), Vector2(-40, 120), Vector2(-100, 60), Vector2(-150, 40), Vector2(-60, 44)]: c.prop("BareTree", Vector3(p.x, 0.15, p.y), p.x, 0.3, 1.1)
	c.prop("Snowman", Vector3(-100, 0.15, 118), PI, 0.6, 1.8)
	c._landmark("Julep", Vector3(-226, 0.15, 84), Vector2(18, 16), 1.0, PI / 2)                # a restaurant shaped like an orange
	c._landmark("MilkBottle", Vector3(-222, 0.15, 40), Vector2(6, 6))
	for k in 60:
		var p := Vector2(c.rng.randf_range(-404, -250), c.rng.randf_range(16, 134))
		c.prop("SnowFir" if k % 3 else "BareTree", Vector3(p.x, 0.0, p.y), k, 0.4, c.rng.randf_range(0.5, 1.0))
	for z in range(-430, 280, 37):                                       # nobody knows what they are for
		for i in 4: c.prop("Cone", Vector3(9.0, 0.15, z + i * 2.2), i)
		if absf(z + 150) > 20 and absf(z) > 20 and absf(z - 150) > 20 and absf(z + 300) > 20: c.prop("Barrier", Vector3(10.6, 0.15, z + 3), PI / 2, 0.8)
	for x in range(-190, -10, 24): c.prop("Cone", Vector3(x, 0.15, -8.9), x)
	c._landmark("Olympic", Vector3(566, 3, 10), Vector2.ZERO, 0.9, 0.5)
	c.backdrop(Rect2(470, -520, 130, 430), ["f_greystone", "f_office", "f_triplex"], 10, 26)
	c.backdrop(Rect2(470, 110, 130, 180), ["f_greystone", "f_office"], 10, 26)
	c.backdrop(Rect2(-760, -190, 230, 460), ["f_office", "f_glass", "f_greystone"], 14, 80)
	c.backdrop(Rect2(-440, -760, 900, 230), ["f_triplex", "f_greystone"], 8, 20)


static func _mountain(c: City) -> void:
	c.mountain_road([Rect2(-1700, -1100, 1200, 900)], 26.0, "snow", "snowrock", [["SnowFir", 0.55], ["BareTree", 0.38], ["Boulder", 0.07]], 1700, 7.0)
	c.roadside("MountCross", 1010.0, 34.0, 1.3, -1.0)
	c.roadside("Chalet", 930.0, -30.0, 1.0, 1.0)
	for k in 8: c.roadside("Snowman", 60.0 + k * 118.0, 12.5 * (1 if k % 2 else -1), 1.0 + (k % 3) * 0.3)
