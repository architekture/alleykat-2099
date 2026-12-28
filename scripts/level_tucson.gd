class_name LevelTucson
## Tucson: U of A mall, University, 4th Ave, Congress through downtown, under I-10, Grande through Barrio Hollywood,
## Speedway out of town, and the climb to Gates Pass at sunset.

const NAME := "TUCSON"
const CLIMATE := "hot"
const FOLK := {"COWBOY": 5, "TACO DAD": 3, "POPS": 3, "COMMUTER": 1}
const PLACE := "TUCSON, AZ"
const FACTS := "3.1 KM, 58 M FINAL CLIMB"
const TERRAIN := "ROLLING"
const FLAVOR := ["100 DEGREES AT MIDNIGHT.", "THE WASH IS DRY. SO ARE YOU.", "ROLL BARRIO HOLLYWOOD, THEN", "SUFFER UP TO GATES PASS."]
const LATLON := Vector2(32.22, -110.97)      # where the star goes on the menu globe
const MOOD := 1
const VIEW := 750.0
const TREES := ["PaloVerde", "Palm", "PaloVerde", "Saguaro"]
const WEDGE := true
const BUS := {"bus_side": "bus_side_t", "bus_front": "bus_front_t"}
const ART := {
	"upper": {"downtown": ["f_brick", "f_office", "f_adobe", "f_glass"], "fourth": ["f_brick", "f_adobe", "f_east"], "barrio": ["f_adobe"], "ua": ["f_brick"]},
	"shop": {"downtown": ["s_tuc4", "s_tuc3", "s_lobby", "s_tuc2"], "fourth": ["s_tuc3", "s_tuc2", "s_drag2", "s_tuc4"], "barrio": ["s_adobe", "s_adobe", "s_tuc1", "s_tuc2"], "ua": ["s_uabrick"]},
	"floors": {"downtown": [1, 5], "fourth": [0, 2], "barrio": [0, 0], "ua": [2, 3]},
	"signs": [9, 17], "murals": [3, 5], "neon": ["fourth", "downtown"], "painted": ["barrio", "fourth"], "towers": 62.0, "grime": 0.1, "gable": ["fourth", "downtown"],
	"paint": {"fourth": [0.18, 0.32, 0.16, 0.06, 0.18], "barrio": [0.0, 0.14, 0.0, 0.0, 0.0], "downtown": [0.1, 0.22, 0.1, 0.08, 0.24]}}

const NS := [["GRANDE", -560.0, -440.0, 140.0, 8.0], ["I-10", -400.0, -440.0, 140.0, 13.0], ["STONE", -180.0, -440.0, 140.0, 8.0],
	["4TH AVE", 0.0, -440.0, 140.0, 8.0], ["PARK", 240.0, -440.0, 140.0, 8.0]]
const EW := [["SPEEDWAY", -440.0, -760.0, 240.0, 8.0], ["UNIVERSITY", -340.0, 0.0, 240.0, 8.0], ["MALL", -340.0, 240.0, 482.0, 7.0],
	["ST MARYS", -170.0, -560.0, 240.0, 8.0], ["CONGRESS", 0.0, -560.0, 240.0, 8.0], ["CUSHING", 140.0, -560.0, 240.0, 8.0]]
const ROUTE := [Vector2(468, -340), Vector2(0, -340), Vector2(0, 0), Vector2(-560, 0), Vector2(-560, -440),
	Vector2(-870, -440), Vector2(-980, -540), Vector2(-1110, -560), Vector2(-1190, -470), Vector2(-1300, -430), Vector2(-1390, -520), Vector2(-1500, -560), Vector2(-1590, -480), Vector2(-1700, -470)]
const LEG_NAMES := ["UNIVERSITY BLVD", "4TH AVE", "CONGRESS ST", "BARRIO HOLLYWOOD", "SPEEDWAY", "GATES PASS", "GATES PASS", "GATES PASS", "GATES PASS", "GATES PASS", "GATES PASS", "GATES PASS", "GATES PASS"]
const LEG_SIGNS := [8, 9, 10, 11, 12, 13, 13, 13, 13, 13, 13, 13, 13]
const LEG_HALF := [7.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-172, 8), Vector2(-387, -162)]
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -760.0
const HILLS := []             # flat town
const BRIDGE := -1
const RAIL_STREET := 0        # EW index of the street that becomes the mountain road

const BLOCKS := [
	[-552, -496, -432, -178, "barrio", "NEW"], [-462, -413, -432, -178, "barrio", "NEW"], [-387, -188, -432, -178, "barrio", "NESW"], [-172, -8, -432, -178, "fourth", "NESW"],
	[8, 232, -432, -348, "fourth", "NESW"], [8, 232, -332, -178, "fourth", "NESW"],
	[-552, -496, -162, -8, "barrio", "NSW"], [-462, -413, -162, -8, "barrio", "NSE"], [-387, -188, -162, -8, "downtown", "NEW"], [-172, -8, -162, -8, "downtown", "NESW"], [8, 232, -162, -8, "downtown", "NESW"],
	[-552, -496, 8, 132, "barrio", "NSW"], [-462, -413, 8, 132, "barrio", "NSE"], [-387, -188, 8, 132, "barrio", "NESW"], [-172, -8, 8, 132, "downtown", "NESW"], [8, 232, 8, 132, "downtown", "NESW"],
	[-760, -8, -510, -448, "barrio", "S"], [-8, 310, -510, -448, "fourth", "S"], [248, 482, -448, -347, "ua", "SW"], [248, 482, -333, -240, "ua", "NW"], [248, 310, -240, 210, "ua", "W"], [482, 600, -448, -240, "ua", ""],
	[-760, -568, -432, -370, "barrio", "NE"], [-630, -568, -370, 210, "barrio", "E"], [-568, 248, 148, 210, "barrio", "N"]]


## Climbs 58 m to the finish at the pass, then drops away behind it. s = metres up the road, finish = where the race ends.
static func rail_profile(s: float, finish: float) -> float:
	var t := maxf(s / finish, 0.0)
	if t > 1.0: return 58.0 - (s - finish) * 0.09
	return 58.0 * lerpf(t, t * t * (3.0 - 2.0 * t), 0.55)


static func dress(c: City) -> void:
	c._slab_around(Rect2(-768, -640, 1498, 1000), c._paved + [Rect2(-496, -448, 34, 600), Rect2(-770, -455, 10, 30)], 0.0, "desert", 14.0, 60.0)      # open ground, not under the streets, the wash or the start of the mountain road
	c._landmark("OldMain", Vector3(520, 0.15, -340), Vector2(32, 54), 1.0, -PI / 2)
	c._landmark("Courthouse", Vector3(-287, 0.15, -24), Vector2(62, 27))
	c._landmark("Hotel", Vector3(-90, 0.15, 70), Vector2(37, 26), 1.6)
	c._landmark("AMountain", Vector3(-850, -1, 190), Vector2.ZERO)
	for x in range(262, 480, 17):                                        # palm-lined mall
		for z in [-350.5, -329.5]: c.prop("Palm", Vector3(x, 0.15, z), c.rng.randf() * TAU, 0.3, c.rng.randf_range(0.9, 1.15))
	c.highway(-400.0, -460.0, 640.0)
	for r in [Rect2(-768, -520, 1080, 9.5), Rect2(310.5, -520, 10, 71.5), Rect2(310.5, -458, 300, 9.5)]: c.map.add_rect(r)      # behind the last buildings
	_wash(c)
	_underpass(c)
	for p in [[Vector3(-568 - 2.0, 0.15, -250), 0.0], [Vector3(-550.2, 0.15, -120), PI], [Vector3(9.8, 0.15, -260), PI], [Vector3(-240, 0.15, 9.8), PI / 2], [Vector3(-650, 0.15, -449.8), PI / 2]]:
		c.prop("DogCart", p[0], p[1], 1.2)
	for p in [Vector3(-552.0 + 1.6, 0.15, -300), Vector3(-9.8, 0.15, -120), Vector3(100, 0.15, 9.8)]: c.prop("Dumpster", p, 0, 1.0)
	c.mountain_road([Rect2(-1980, -820, 1212, 660)], 46.0, "desert", "rock", [["Saguaro", 0.34], ["SaguaroYoung", 0.16], ["PricklyPear", 0.18], ["Ocotillo", 0.12], ["Boulder", 0.12], ["PaloVerde", 0.09]], 900)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var end: Vector2 = CityMap.ROUTE[CityMap.FINISH] + f * 14.0 + Vector2(-f.y, f.x) * 17.0
	c._landmark("Ramada", Vector3(end.x, CityMap.rail_height(CityMap.gate_line_s) - 0.6, end.y), Vector2.ZERO, 1.0, 0.1)
	for r in [Rect2(-780, -520, 1100, 6), Rect2(488, -460, 10, 260), Rect2(300, -520, 10, 75), Rect2(300, -245, 200, 10), Rect2(306, -245, 10, 470), Rect2(-640, 205, 960, 10), Rect2(-640, -372, 10, 590), Rect2(-762, -374, 194, 6)]:
		c.map.add_rect(r)


## The Santa Cruz: a river in name, a sandy wash in practice. Streets cross it on low bridges.
static func _wash(c: City) -> void:
	c._slab(Rect2(-496, -448, 34, 600), -3.2, "sand", 17.0, 17.0)
	c._wall(Vector3(-496, -3.2, 148), Vector3(-496, -3.2, -448), 3.2, "rock", Vector2(8, 4), 12.0)
	c._wall(Vector3(-462, -3.2, -448), Vector3(-462, -3.2, 148), 3.2, "rock", Vector2(8, 4), 12.0)
	var edges := [[-432.0, -178.0], [-162.0, -8.0], [8.0, 132.0]]
	for e in edges:
		c.map.add_rect(Rect2(-496, e[0], 34, e[1] - e[0]))
		for z in e:                                                      # bridge parapets
			c.box(Rect2(-496, z - (0.4 if z == e[1] else 0.0), 34, 0.4), -1.0, 2.0, "f_adobe#e0785a", Vector2(8, 8), "curb")
		for k in 5: c.prop(["Boulder", "Ocotillo", "PaloVerde"][k % 3], Vector3(c.rng.randf_range(-490, -468), -3.3, c.rng.randf_range(e[0] + 12, e[1] - 12)), k * 1.3)


## Freight line over 4th Ave.
static func _underpass(c: City) -> void:
	c.box(Rect2(-170, -92, 400, 7), 5.6, 1.4, "f_metal#8a5a48", Vector2(8, 4), "asphalt")
	for x in range(-150, 210, 15): c.box(Rect2(x + 0.4, -90.3, 13.5, 3.6), 7.3, 3.4, "f_metal#" + ["b8482a", "3a6a8a", "c89a3a", "6a6a72"][posmod(x / 15, 4)], Vector2(6, 4), "roof")
	for x in [-9.4, 8.4]: c.box(Rect2(x, -92, 1.0, 7), 0.0, 5.6, "column", Vector2(4, 4), "")
