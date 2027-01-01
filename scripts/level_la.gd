class_name LevelLa
## Los Angeles just before sunset: along the beach, up to Wilshire past the tar pits, under the freeway, Hollywood, and out of the top of town
## up the canyon to the observatory. Folded to fit, or it would take two hours, like everything else there.

const NAME := "LOS ANGELES"
const CLIMATE := "hot"
const FOLK := {"JOGGER": 4, "STARTUP GUY": 4, "DJ": 3, "PUNK": 3, "COWBOY": 0}
const PLACE := "LOS ANGELES, CA"
const FACTS := "3.0 KM, ROLLING, UP A CANYON"
const TERRAIN := "ROLLING"
const FLAVOR := ["NOBODY RIDES HERE. THAT'S", "WHAT THEY SAY, FROM INSIDE", "THE CAR. BEACH TO CANYON", "BEFORE THE LIGHT GOES."]
const LATLON := Vector2(34.05, -118.24)
const MOOD := 22
const VIEW := 520.0
const LIT := 2000.0
const TREES := ["SkyPalm", "SkyPalm2", "ParkingSign", "SkyPalm"]
const BUS := {"ad_0": "ad_64"}
const WEDGE := true
const CARS := {"Bus": "MetroLocal", "Robotaxi": "PinkRagtop"}
const ART := {
	"upper": {"beach": ["f_dingbat", "f_mission", "f_dingbat"], "wilshire": ["f_deco", "f_office", "f_deco", "f_glass"], "holly": ["f_deco", "f_mission", "f_mission"], "flats": ["f_dingbat", "f_mission", "f_dingbat"]},
	"shop": {"beach": ["s_lax2", "s_lax3", "s_lax4", "s_lax6"], "wilshire": ["s_lobby", "s_lax6", "s_lax1", "s_lobby"], "holly": ["s_lax1", "s_lax5", "s_lax3", "s_lax4"], "flats": ["s_lax4", "s_lax3", "s_lax2", "s_lax5"]},
	"floors": {"beach": [1, 3], "wilshire": [3, 9], "holly": [1, 4], "flats": [1, 2]},
	"tint": {"f_dingbat": ["ffffff", "f8c8b8", "b8dcd8", "f8e4a8", "f0b0c0", "c8d8b8", "d8c8e8"], "f_mission": ["ffffff", "f8dcc0", "f0c8a0", "f8f0e0", "e8b8a0"], "f_deco": ["ffffff", "c8e4dc", "f4d4bc", "f8ecc8"]},
	"front": {"f_dingbat": ["BladeStar"]},
	"signs": [138, 143], "ads": [64, 65], "murals": [78, 80], "neon": ["holly", "beach"], "painted": ["beach", "flats", "holly"], "towers": 90.0, "grime": 0.08, "boards": ["wilshire", "holly", "flats"],
	"paint": {"beach": [0.18, 0.28, 0.1, 0.05, 0.05], "flats": [0.14, 0.28, 0.1, 0.05, 0.2], "holly": [0.12, 0.24, 0.05, 0.08, 0.2], "wilshire": [0.0, 0.08, 0.0, 0.05, 0.2]}, "edge": "flats"}

const NS := [["VERMONT", -380.0, -420.0, 290.0, 8.0], ["WESTERN", -210.0, -420.0, 290.0, 8.0], ["LA BREA", -40.0, -420.0, 290.0, 8.0], ["FAIRFAX", 130.0, -420.0, 290.0, 8.0], ["LINCOLN", 300.0, -420.0, 290.0, 8.0]]
const EW := [["FRANKLIN", -420.0, -460.0, 300.0, 8.0], ["HOLLYWOOD", -280.0, -380.0, 300.0, 8.0], ["MELROSE", -140.0, -380.0, 300.0, 8.0], ["WILSHIRE", 0.0, -380.0, 300.0, 8.0],
	["VENICE", 140.0, -380.0, 300.0, 8.0], ["OCEAN", 290.0, -380.0, 300.0, 8.0]]
const HILLS := [[[-380.0, 5.0], [-210.0, 0.0], [-40.0, 8.0], [130.0, 0.0], [300.0, 5.0]],
	[[-420.0, 9.0], [-280.0, 2.0], [-140.0, 8.0], [0.0, 1.0], [140.0, 6.0], [290.0, 0.0]], [[-420.0, 1.0], [0.0, 1.0], [140.0, 0.6], [290.0, 0.0]]]

const ROUTE := [Vector2(280, 290), Vector2(-210, 290), Vector2(-210, 0), Vector2(130, 0), Vector2(130, -280), Vector2(-40, -280), Vector2(-40, -420),
	Vector2(-540, -420), Vector2(-620, -490), Vector2(-740, -470), Vector2(-820, -570), Vector2(-950, -550), Vector2(-1030, -650), Vector2(-1150, -630)]
const LEG_NAMES := ["OCEAN AVENUE", "WESTERN AVENUE", "WILSHIRE BOULEVARD", "FAIRFAX AVENUE", "HOLLYWOOD BOULEVARD", "LA BREA AVENUE", "FRANKLIN AVENUE",
	"CANYON DRIVE", "CANYON DRIVE", "CANYON DRIVE", "CANYON DRIVE", "CANYON DRIVE", "CANYON DRIVE"]
const LEG_SIGNS := [199, 200, 201, 202, 203, 204, 205, 206, 206, 206, 206, 206, 206]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 60.0
const RAIL_X := -460.0
const RAIL_STREET := 0
const BRIDGE := -1
const RAIL_PROFILE := [[0.0, 14.0], [80.0, 15.0], [320.0, 30.0], [440.0, 31.0], [700.0, 47.0], [820.0, 48.0]]
const FREEWAY := 45.0                        # where it crosses, and how high up
const DECK := 19.0

static var BLOCKS := CityMap.grid(NS, EW, {"*": "flats", "0,0": "holly", "1,0": ["holly", "NESW"], "2,0": ["holly", "EW"], "3,0": "holly", "0,1": "holly", "1,1": "holly", "2,1": ["holly", "EW"], "3,1": ["plaza", ""], "1,2": ["park", ""], "2,2": ["wilshire", "EW"], "3,2": "wilshire",
	"0,2": "wilshire", "0,3": "wilshire", "1,3": ["wilshire", "NES"], "2,3": ["wilshire", "EW"], "3,3": "wilshire", "0,4": "beach", "1,4": "beach", "2,4": ["plaza", ""], "3,4": "beach", "S": [[-900.0, 900.0, "plaza", ""]], "WR": ["flats", "N"]}, {"S": 14.0}, RAIL_X)


static func rail_profile(s: float, _finish: float) -> float:
	return CityMap.ramps(RAIL_PROFILE, s, 0.0)


static func dress(c: City) -> void:
	c.edges({"S": 14.0})
	_beach(c)
	_freeway(c)
	_town(c)
	_canyon(c)
	c._landmark("HillySign", Vector3(-40, 0, -980), Vector2.ZERO)
	c._landmark("Downtown", Vector3(980, 0, -120), Vector2.ZERO, 1.0, -PI / 2)
	c.backdrop(Rect2(-440, -560, 900, 68), ["f_dingbat", "f_mission", "f_deco"], 6, 14, 34.0)
	c.backdrop(Rect2(372, -480, 260, 780), ["f_dingbat", "f_mission", "f_office"], 6, 34, 40.0)
	c.backdrop(Rect2(-700, -300, 240, 590), ["f_dingbat", "f_mission", "f_deco"], 6, 18, 38.0)


static func _beach(c: City) -> void:
	c.sea(Rect2(-800, 312, 1600, 62), -0.6, "beach", 8.0)
	c.sea(Rect2(-1500, 374, 3000, 1100), -0.9)
	c.quay(Vector2(-452, 312), Vector2(372, 312), Vector2.DOWN, "gg_rail#d8d4cc", "curb", -1.0)
	c._landmark("LAPier", Vector3(130, 0.3, 311), Vector2.ZERO)
	c._landmark("PierCoaster", Vector3(86, -1.0, 408), Vector2.ZERO, 1.0, PI / 2)
	c.box(Rect2(72, 372, 28, 72), -6.0, 5.2, "pierdeck", Vector2(8, 4), "pierdeck")
	for x in range(-440, 370, 18):
		if absf(x - 130) > 16: c.prop("SkyPalm" if x % 4 else "SkyPalm2", Vector3(x, 0.15, 308.5), x, 0.3)
	for x in [-390, -270, -140, -20, 230, 340]: c.prop("LifeguardHut", Vector3(x, -0.6, 346), 0.0, 0.0, 1.1)
	for k in 90:
		var p := Vector2(c.rng.randf_range(-440, 380), c.rng.randf_range(322, 368))
		if absf(p.x - 118) > 52.0: c.prop("BeachBrolly", Vector3(p.x, -0.6, p.y), c.rng.randf() * TAU, 0.0)


## Over everything, on stilts, and it still does not get anywhere: the last of it hangs over a car park by the beach.
static func _freeway(c: City) -> void:
	c.viaduct(FREEWAY, 8.0, -640.0, 205.0, [[0.0, 22.0, 1.3], [-10.8, 0.4, 2.3], [10.8, 0.4, 2.3]], DECK, "curb", 28.0)
	for j in 4:
		for side in ["N", "S"]: c.front_gap(c.block_at(2, j), side, FREEWAY - 17.0, FREEWAY + 17.0, "wilshire" if j > 1 else "holly")
	for k in 17:
		var z := -610.0 + k * 47.0
		c.prop("FreewayJam", Vector3(FREEWAY, DECK + 1.3 - CityMap.hill(Vector2(FREEWAY, z)), z), 0.0 if k % 2 else PI)
	var end := Vector3(FREEWAY, DECK + 1.3, 204.0)
	c.quad(end + Vector3(-8, 0.4, 0), end + Vector3(8, 0.4, 0), end + Vector3(8, 4.4, 0), end + Vector3(-8, 4.4, 0), "fwyends")
	c.quad(end + Vector3(8, 0.4, 0), end + Vector3(-8, 0.4, 0), end + Vector3(-8, 4.4, 0), end + Vector3(8, 4.4, 0), "curb")
	for x in [-12.0, 102.0]:                                             # the car park
		for k in 5: c.prop("SkyPalm2" if k % 2 else "SkyPalm", Vector3(x, 0.15, 164 + k * 27), k, 0.4)
	for z in [226.0, 258.0]:
		for x in [18.0, 70.0]: c.prop("FreewayJam", Vector3(x, 0.05, z), PI / 2)
		c.map.add_rect(Rect2(-6, z - 9.0, 100, 18))


static func _town(c: City) -> void:
	c._landmark("TarPit", Vector3(-125, 0.15, -30), Vector2.ZERO)
	c.map.add_circle(Vector2(-125, -30), 19.0)
	for k in 40:
		var p := Vector2(c.rng.randf_range(-196, -54), c.rng.randf_range(-126, -14))
		if p.distance_to(Vector2(-125, -30)) > 25.0 and (p.y < -30.0 or absf(p.x + 125.0) > 40.0): c.prop(["Oak", "SkyPalm2", "Chaparral"][k % 3], Vector3(p.x, 0.0, p.y), k, 0.4 if k % 3 < 2 else 0.0, c.rng.randf_range(0.8, 1.2))
	c.front_gap(c.block_at(1, 3), "W", 78.0, 108.0, "wilshire")
	c._landmark("DonutShop", Vector3(-193, 0.15, 93), Vector2(10, 14), 1.0, -PI / 2)
	for z in [80.0, 106.0]: c.prop("SkyPalm2", Vector3(-198, 0.15, z), z, 0.4)
	c._landmark("RecordStack", Vector3(-125, 0.15, -350), Vector2(30, 30))
	var s := c.block_at(2, 0)
	c._landmark("MoviePalace", Vector3(FREEWAY, 0.15, s.end.y - 7.0), Vector2.ZERO)
	c.map.add_rect(Rect2(FREEWAY - 17.0, s.end.y - 30.0, 34.0, 23.0))
	var lot := c.block_at(3, 1)                                          # the back lot, behind its wall
	for k in 3: c._landmark("SoundStage", Vector3(lot.position.x + 40.0 + k * 40.0, 0.15, -232), Vector2(34, 44))
	for k in 2: c._landmark("SoundStage", Vector3(lot.position.x + 40.0 + k * 40.0, 0.15, -180), Vector2(34, 44), 1.0, PI)
	c._landmark("LotTank", Vector3(lot.position.x + 122.0, 0.15, -182), Vector2(11, 11))
	c._landmark("StudioGate", Vector3(lot.position.x + 6.0, 0.15, -206), Vector2.ZERO, 1.0, -PI / 2)
	for z in [[lot.position.y, 47.0], [-193.0, 45.0]]:
		c.box(Rect2(lot.position.x + 3.0, z[0], 1.2, z[1]), 0.0, 12.0, "ashlar#f0e4cc", Vector2(8, 4), "ashlar#f0e4cc")
		c.map.add_rect(Rect2(lot.position.x + 3.0, z[0], 1.2, z[1]))
	c.map.add_rect(Rect2(lot.position.x + 4.0, -216, 3, 20))


static func _canyon(c: City) -> void:
	c.mountain_road([Rect2(-1470, -1100, 1000, 960)], 38.0, "meadow", "cliff", [["Chaparral", 0.62], ["Oak", 0.22], ["Boulder", 0.1], ["SkyPalm2", 0.06]], 1700, 9.0)
	var f := CityMap.leg_dir(CityMap.FINISH)
	var p: Vector2 = CityMap.line[-1] + f * 32.0
	c._landmark("Observatory", Vector3(p.x, CityMap.rail_height(CityMap.line_s[-1]) + 5.0, p.y), Vector2.ZERO, 1.0, atan2(-f.x, -f.y))
	for k in [-24.0, -8.0, 8.0, 24.0]: c.map.add_circle(p + Vector2(-f.y, f.x) * k - f * 6.0, 19.0)
	for k in 6: c.roadside("StiltHouse", 150.0 + k * 92.0, 27.0 * (1 if k % 2 else -1), 1.0, 5.0)
	for k in 7: c.roadside("ParkingSign", 60.0 + k * 100.0, 10.5 * (-1 if k % 2 else 1))
