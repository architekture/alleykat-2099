class_name LevelPittsburgh
## Pittsburgh on the last grey Saturday of November: along the north shore, over a yellow bridge, through downtown and the Strip,
## over another bridge, and up the south side slopes to Canton Avenue, the steepest street in the country. The map is folded to fit it in.

const NAME := "PITTSBURGH"
const FOLK := {"FOREMAN": 5, "NURSE": 4, "GOTH": 1}
const PLACE := "PITTSBURGH, PA"
const FACTS := "2.7 KM, ONE WALL AT 29%"
const TERRAIN := "HILLY"
const FLAVOR := ["446 BRIDGES. NONE GO WHERE", "YOU'RE GOING. CANTON AVE", "IS A WALL WITH HOUSES ON.", "FRIES GO IN THE SANDWICH."]
const LATLON := Vector2(40.44, -80.0)
const MOOD := 17
const VIEW := 520.0
const LIT := 2000.0
const ROADS := {"CANTON": "setts_worn", "SYCAMORE": "setts_red", "SMITHFIELD": "road_tram"}
const TREES := ["RustTree", "RustTree", "ParkingChair"]
const BUS := {"bus_side": "bus_side_pit", "bus_front": "bus_front_pit", "ad_0": "ad_32"}
const ART := {
	"upper": {"downtown": ["f_terra", "f_office", "f_glass", "f_terra"], "strip": ["f_ware", "f_ware", "f_pghbrick"], "north": ["f_pghbrick", "f_pghbrick", "f_siding"], "slopes": ["f_siding", "f_siding", "f_pghbrick"], "carson": ["f_pghbrick", "f_ware", "f_terra"]},
	"shop": {"downtown": ["s_lobby", "s_pit6", "s_pit2", "s_lobby"], "strip": ["s_pit1", "s_pit2", "s_pit5", "s_pit4"], "north": ["s_pit3", "s_pit4", "s_pit6"], "slopes": ["s_pit3", "s_pit1", "s_pit4", "s_pit5"], "carson": ["s_pit3", "s_pit2", "s_pit6", "s_pit1"]},
	"floors": {"downtown": [4, 12], "strip": [2, 4], "north": [1, 3], "slopes": [1, 2], "carson": [2, 3]},
	"tint": {"f_siding": ["ffffff", "c8dcd0", "f4e4b8", "d8b8a8", "b8c8dc", "e8e8e0"], "f_pghbrick": ["ffffff", "e8d0c0", "f8e0c8"], "f_terra": ["ffffff", "f0e0c8", "e0d8d0"]},
	"front": {"f_siding": ["Awning"], "f_pghbrick": ["Awning"]}, "top": {"f_siding": ["Attic"]}, "narrow": ["slopes", "north"],
	"signs": [108, 113], "ads": [32, 33], "murals": [51, 53], "neon": ["carson", "strip"], "painted": ["strip", "carson", "north"], "towers": 135.0, "grime": 0.11, "boards": ["strip"],
	"paint": {"strip": [0.18, 0.32, 0.18, 0.08, 0.26], "carson": [0.16, 0.32, 0.16, 0.06, 0.22], "north": [0.12, 0.24, 0.1, 0.06, 0.16], "slopes": [0.04, 0.14, 0.0, 0.03, 0.0], "downtown": [0.06, 0.14, 0.0, 0.1, 0.18]}, "edge": "slopes"}

const COLS := [["", -380.0, 0, 0, 8.0], ["", -230.0, 0, 0, 8.0], ["", -90.0, 0, 0, 8.0], ["", 50.0, 0, 0, 8.0], ["", 200.0, 0, 0, 8.0], ["", 360.0, 0, 0, 8.0]]
const NS := [["ALLEGHENY", -380.0, -460.0, -330.0, 8.0], ["COMMONWEALTH", -380.0, -180.0, 80.0, 8.0], ["WOODRUFF", -380.0, 250.0, 470.0, 8.0], ["FEDERAL", -230.0, -460.0, -330.0, 8.0], ["STANWIX", -230.0, -180.0, 80.0, 8.0],
	["SYCAMORE", -230.0, 250.0, 470.0, 8.0], ["SIXTH", -90.0, -460.0, 80.0, 8.0], ["SHILOH", -90.0, 250.0, 470.0, 8.0], ["CEDAR", 50.0, -460.0, -330.0, 8.0], ["SMITHFIELD", 50.0, -180.0, 380.0, 8.0], ["CANTON", 50.0, 380.0, 470.0, 8.0],
	["GRANT", 200.0, -460.0, 80.0, 8.0], ["TENTH", 200.0, 250.0, 470.0, 8.0], ["SIXTEENTH", 360.0, -460.0, 470.0, 8.0]]
const EW := [["SPRING GARDEN", -460.0, -380.0, 360.0, 8.0], ["NORTH SHORE", -330.0, -380.0, 360.0, 8.0], ["DUQUESNE", -180.0, -380.0, 360.0, 8.0], ["PENN", -50.0, -380.0, 360.0, 8.0],
	["ALLIES", 80.0, -380.0, 360.0, 8.0], ["CARSON", 250.0, -380.0, 360.0, 8.0], ["BEECHVIEW", 380.0, -380.0, 360.0, 8.0], ["GRANDVIEW", 470.0, -380.0, 360.0, 8.0]]
const HILLS := [[[-380.0, 5.0], [-230.0, 0.0], [-90.0, 8.0], [50.0, 0.0], [200.0, 8.0], [360.0, 2.0]],
	[[-460.0, 14.0], [-330.0, 0.0], [-180.0, 0.0], [-50.0, 4.0], [80.0, 0.0], [250.0, 0.0], [380.0, 16.0], [470.0, 29.0]], [[-460.0, 1.0], [-330.0, 0.0], [250.0, 0.0], [380.0, 1.0]]]

const ROUTE := [Vector2(-340, -330), Vector2(-90, -330), Vector2(-90, -50), Vector2(360, -50), Vector2(360, 80), Vector2(50, 80), Vector2(50, 250), Vector2(-230, 250),
	Vector2(-230, 380), Vector2(50, 380), Vector2(50, 470), Vector2(-325, 470)]
const LEG_NAMES := ["NORTH SHORE DRIVE", "SIXTH STREET BRIDGE", "PENN AVENUE", "16TH STREET", "BLVD OF THE ALLIES", "SMITHFIELD BRIDGE", "EAST CARSON", "SYCAMORE STREET", "BEECHVIEW AVENUE", "CANTON AVENUE", "GRANDVIEW AVENUE"]
const LEG_SIGNS := [151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(58, -42), Vector2(-82, -172)]
const PATHS := []
const RUNOUT := 45.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(COLS, EW, {"*": "slopes", "0,0": ["park", ""], "1,0": ["park", ""], "2,0": "north", "3,0": "north", "4,0": "north",
	"0,1": "river", "1,1": "river", "2,1": "river", "3,1": "river", "4,1": "river", "0,2": ["park", ""], "1,2": "downtown", "2,2": "downtown", "3,2": "downtown", "4,2": "strip",
	"0,3": ["park", ""], "1,3": ["plaza", ""], "2,3": "downtown", "3,3": ["downtown", "ESW"], "4,3": "strip", "0,4": "river", "1,4": "river", "2,4": "river", "3,4": "river", "4,4": "river",
	"0,5": ["park", "N"], "1,5": ["park", "NS"], "2,5": ["slopes", "NES"], "3,5": ["slopes", "NESW"], "4,5": "slopes", "0,6": ["park", ""], "1,6": ["park", ""], "2,6": ["slopes", "E"], "3,6": "slopes", "4,6": "slopes",
	"N": [[-900.0, 112.0, "north", "S"], [112.0, 148.0, "plaza", ""], [148.0, 900.0, "north", "S"]], "S": [[-900.0, -180.0, "slopes", "N"], [-180.0, -140.0, "plaza", ""], [-140.0, 900.0, "slopes", "N"]], "W": [[-468.0, -315.0, "plaza", ""], [-195.0, 95.0, "park", ""], [235.0, 480.0, "slopes", "E"]], "E": [[-468.0, -315.0, "north", "W"], [-195.0, 95.0, "strip", "W"], [235.0, 480.0, "carson", "W"]]})


static func dress(c: City) -> void:
	c.edges()
	c.river(1, -900.0, 1100.0, "ashlar")
	c.river(4, -900.0, 1100.0, "ashlar")
	_point(c)
	_north(c)
	_downtown(c)
	_south(c)
	c.backdrop(Rect2(-380, -780, 800, 250), ["f_pghbrick", "f_siding", "f_ware"], 8, 22, 40.0)
	c.backdrop(Rect2(424, -190, 230, 280), ["f_ware", "f_office", "f_terra"], 12, 40)
	c.backdrop(Rect2(424, -640, 230, 320), ["f_pghbrick", "f_ware"], 8, 24)
	c.backdrop(Rect2(424, 240, 230, 400), ["f_siding", "f_pghbrick"], 8, 18, 40.0)
	c.backdrop(Rect2(-380, 534, 790, 190), ["f_siding", "f_pghbrick", "f_siding"], 8, 16, 36.0)


## Where the two rivers make a third.
static func _point(c: City) -> void:
	c.sea(Rect2(-1700, -900, 800, 1900))
	c.sea(Rect2(-900, -195, 458, 290))
	c.quay(Vector2(-442, -195), Vector2(-442, 95), Vector2.LEFT)
	c._landmark("PointFountain", Vector3(-416, 0.15, -50), Vector2.ZERO)
	for k in 26:
		var p := Vector2(c.rng.randf_range(-366, -262), c.rng.randf_range(-160, 66))
		if absf(p.y + 50) > 16.0: c.prop("RustTree", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.4))
	c._landmark("Dippy", Vector3(-352, 0.15, -20), Vector2(5, 18), 1.0, 0.0)
	c._landmark("FortBridge", Vector3(-560, -4, 165), Vector2.ZERO)
	c._landmark("FortBridge", Vector3(-560, -4, -255), Vector2.ZERO)
	c.box(Rect2(-900, -640, 446, 325), -4.6, 4.7, "ashlar", Vector2(8, 4), "grass")
	c.box(Rect2(-900, 235, 446, 400), -4.6, 4.7, "ashlar", Vector2(8, 4), "grass")


static func _north(c: City) -> void:
	c._landmark("Ballpark", Vector3(-160, 0.15, -388), Vector2.ZERO, 0.9, 0.0)
	c.map.add_rect(Rect2(-208, -424, 96, 60))
	c._landmark("KetchupWorks", Vector3(-315, 0.15, -398), Vector2(58, 22), 1.0, 0.0)
	for x in range(-370, -100, 15):
		if absf(x + 230) > 14: c.prop("RustTree", Vector3(x, 0.15, -342), x, 0.4, 0.9)
	c._landmark("HillChurch0", Vector3(130, 0.15, -478), Vector2.ZERO)
	c.map.add_rect(Rect2(118, -515, 24, 35))
	for x in [-90.0, 200.0, 360.0]: c._landmark("SisterBridge", Vector3(x, 0.15, -255), Vector2.ZERO, 1.0)
	c.glide("Barge", Vector3(-180, -4, -235), Vector3(-515, -4, -235), 70.0, 12.0)      # between two bridges: they are lower than its funnels
	c._landmark("Cathedral", Vector3(640, 0, -20), Vector2.ZERO, 1.1, -PI / 2)


static func _downtown(c: City) -> void:
	c._landmark("GlassCastle", Vector3(-160, 0.15, 15), Vector2.ZERO)
	for r in [Rect2(-177, -14, 34, 34), Rect2(-204, 31, 16, 16), Rect2(-132, 31, 16, 16), Rect2(-204, -9, 16, 16), Rect2(-132, -9, 16, 16)]: c.map.add_rect(r)
	c._landmark("SteelTower", Vector3(125, 0, 15), Vector2(56, 56), 0.9)
	c._landmark("WeatherTower", Vector3(-20, 0, -115), Vector2(34, 34))
	for k in 6: c.prop("PierogiCart", Vector3(226 + k * 22, 0.15, -40.4), PI, 1.1)
	c.prop("PierogiCart", Vector3(-212, 0.15, 66), 0.0, 1.1)


static func _south(c: City) -> void:
	c._landmark("SmithfieldBridge", Vector3(50, 0.15, 165), Vector2.ZERO)
	c._landmark("SisterBridge", Vector3(360, 0.15, 165), Vector2.ZERO, 1.16)
	c.glide("Barge", Vector3(-465, -4, 140), Vector3(5, -4, 140), 95.0, 12.0)
	c._landmark("Furnace", Vector3(-160, 0.15, 222), Vector2.ZERO)
	c.box(Rect2(-218, 190, 116, 45), -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")
	c._landmark("MountWash", Vector3(-705, -4, 470), Vector2.ZERO)
	c._landmark("Incline", Vector3(-665, 0, 440), Vector2.ZERO, 1.0, PI)
	c.glide("InclineCar", Vector3(-668.4, 2.6, 590), Vector3(-668.4, 92.6, 440), 22.0, 4.0)
	c._landmark("HillChurch1", Vector3(-160, 0.15, 488), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-172, 490, 24, 35))
	for k in 70:                                                         # and the one beside Sycamore Street
		var p := Vector2(c.rng.randf_range(-366, -110), c.rng.randf_range(290, 336))
		if absf(p.x + 230) > 13.0: c.prop("RustTree", Vector3(p.x, 0.0, p.y), k, 0.4, c.rng.randf_range(0.7, 1.2))
	for k in 46:                                                         # the hillside under Grandview Avenue
		var p := Vector2(c.rng.randf_range(-366, 20), c.rng.randf_range(394, 446))
		if not CityMap.on_road(p) and absf(p.x + 230) > 13.0 and absf(p.x + 90) > 13.0: c.prop("RustTree", Vector3(p.x, 0.0, p.y), k, 0.4, c.rng.randf_range(0.6, 0.95))
	for k in 12: c.prop("ParkingChair", Vector3(60.4 - (k % 2) * 20.8, 0.15, 390 + k * 6), k, 0.0, 1.1)
