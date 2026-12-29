class_name LevelSeattle
## Seattle in the drizzle: Pioneer Square, the waterfront, straight up Pike past the market, Capitol Hill, under the monorail to the Space Needle.

const NAME := "SEATTLE"
const FOLK := {"STARTUP GUY": 4, "PUNK": 3, "GOTH": 3, "COWBOY": 0, "NURSE": 3}
const PLACE := "SEATTLE, WA"
const FACTS := "2.8 KM, HILLS UP TO 21%"
const TERRAIN := "HILLY"
const FLAVOR := ["NOBODY OWNS AN UMBRELLA.", "NOBODY SAYS HELLO. PIKE", "STREET SAYS IT FOR THEM.", "FINISH AT THE NEEDLE."]
const LATLON := Vector2(47.61, -122.33)
const MOOD := 4
const WEATHER := "rain"
const VIEW := 520.0
const LIT := 2000.0
const TREES := ["Fir", "Oak", "Fir"]
const BUS := {"bus_side": "bus_side_sea", "bus_front": "bus_front_sea", "ad_0": "ad_6"}
const ART := {
	"upper": {"pioneer": ["f_seabrick", "f_seabrick", "f_brick"], "downtown": ["f_glass", "f_condo", "f_office", "f_glass2"], "hill": ["f_craft", "f_craft", "f_condo", "f_seabrick"], "belltown": ["f_condo", "f_condo", "f_seabrick", "f_glass"]},
	"shop": {"pioneer": ["s_sea3", "s_sea6", "s_sea5", "s_sea1"], "downtown": ["s_lobby", "s_sea1", "s_lobby", "s_sea4"], "hill": ["s_sea1", "s_sea6", "s_sea4", "s_sea3"], "belltown": ["s_sea1", "s_sea2", "s_sea4", "s_lobby"]},
	"floors": {"pioneer": [2, 5], "downtown": [4, 11], "hill": [1, 3], "belltown": [3, 7]},
	"tint": {"f_craft": ["ffffff", "e8a890", "f0dca0", "a8b8d8", "d8d8d0", "c8a0a8"]},
	"signs": [30, 35], "ads": [6, 7], "murals": [12, 14], "neon": ["pioneer", "hill"], "painted": ["hill", "pioneer", "belltown"], "towers": 130.0, "grime": 0.09, "boards": ["belltown", "pioneer"],
	"paint": {"pioneer": [0.16, 0.3, 0.14, 0.06, 0.16], "hill": [0.12, 0.3, 0.1, 0.05, 0.14], "belltown": [0.1, 0.24, 0.1, 0.1, 0.2], "downtown": [0.04, 0.12, 0.0, 0.1, 0.18]}}

const NS := [["ALASKAN WAY", -400.0, -560.0, 350.0, 8.0], ["1ST AVE", -270.0, -560.0, 350.0, 8.0], ["3RD AVE", -130.0, -560.0, 350.0, 8.0],
	["5TH AVE", 20.0, -560.0, 350.0, 8.0], ["BROADWAY", 200.0, -560.0, 350.0, 8.0]]
const EW := [["MERCER", -560.0, -400.0, 200.0, 8.0], ["DENNY", -400.0, -400.0, 200.0, 8.0], ["PINE", -250.0, -400.0, 200.0, 8.0], ["PIKE", -100.0, -400.0, 200.0, 8.0],
	["MADISON", 50.0, -400.0, 200.0, 8.0], ["YESLER", 200.0, -400.0, 200.0, 8.0], ["KING", 350.0, -400.0, 200.0, 8.0]]
const HILLS := [[[-400.0, 0.0], [-270.0, 15.0], [-130.0, 23.0], [20.0, 29.0], [200.0, 42.0]],
	[[-560.0, 6.0], [-400.0, 3.0], [-250.0, 2.0], [-100.0, 0.0], [350.0, 0.0]]]

const ROUTE := [Vector2(170, 350), Vector2(-270, 350), Vector2(-270, 50), Vector2(-400, 50), Vector2(-400, -100), Vector2(200, -100), Vector2(200, -250),
	Vector2(20, -250), Vector2(20, -560), Vector2(-270, -560), Vector2(-270, -290)]
const LEG_NAMES := ["KING ST", "1ST AVE", "MADISON ST", "ALASKAN WAY", "PIKE ST", "BROADWAY", "PINE ST", "5TH AVE", "MERCER ST", "1ST AVE N"]
const LEG_SIGNS := [29, 30, 31, 32, 33, 34, 35, 36, 77, 30]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-122, 58)]
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "downtown", "0,5": "pioneer", "1,5": "pioneer", "2,5": "pioneer", "0,4": "pioneer", "3,5": "hill", "3,4": "hill", "3,3": "hill", "3,2": "hill", "3,1": "hill", "3,0": "hill",
	"0,3": "belltown", "0,2": ["belltown", "NW"], "0,1": "belltown", "0,0": "belltown", "1,1": "belltown", "1,0": ["park", ""], "2,0": ["park", ""], "2,1": ["park", ""],
	"W": [[-900.0, 900.0, "plaza", ""]], "E": "hill", "N": "belltown", "S": [[-900.0, -136.0, "pioneer", "N"], [-136.0, 26.0, "plaza", ""], [26.0, 900.0, "hill", "N"]]}, {"W": 26.0})


static func dress(c: City) -> void:
	c.edges({"W": 26.0, "S": 24.0})
	_water(c)
	c._landmark("PikeMarket", Vector3(-287.5, 0.15, -175), Vector2(18, 104), 1.0, PI / 2)
	c._landmark("SmithTower", Vector3(-200, 0, 275), Vector2(34, 34))
	c._landmark("Ballpark", Vector3(-55, 0.15, 432), Vector2(154, 100))
	c._landmark("DarkTower", Vector3(-55, 0, 125), Vector2(40, 42))
	c._landmark("SpaceNeedle", Vector3(-206, 0.15, -474), Vector2(20, 20))
	for i in 3: c.map.add_circle(Vector2(-206, -474) + Vector2.from_angle(-TAU * i / 3 - PI / 6) * 15.0, 3.6)
	c._landmark("Spheres", Vector3(-55, 0.15, -322), Vector2(66, 30))
	c._landmark("Troll", Vector3(-7, 0.15, -470), Vector2(11, 12), 1.25, PI / 2)
	for r in [Rect2(-258, -548, 110, 130), Rect2(-118, -548, 96, 130), Rect2(-118, -388, 120, 36), Rect2(-118, -292, 120, 26)]:
		for k in int(r.get_area() / 420.0):
			var p: Vector2 = r.position + Vector2(c.rng.randf(), c.rng.randf()) * r.size
			if p.distance_to(Vector2(-206, -474)) > 24.0: c.prop("Fir" if k % 3 else "Oak", Vector3(p.x, 0.0, p.y), k, 0.5, c.rng.randf_range(0.6, 1.1))
	c.viaduct(20.0, 8.0, -545.0, -118.0, [[-2.4, 1.1, 1.5], [2.4, 1.1, 1.5]], 43.4, "ashlar", 30.0)      # the monorail runs above the last avenue
	c.glide("Monorail", Vector3(17.6, 44.9, -150), Vector3(17.6, 44.9, -515), 17.0, 4.0)
	c.glide("Monorail", Vector3(22.4, 44.9, -515), Vector3(22.4, 44.9, -150), 19.0, 5.0)
	c.backdrop(Rect2(270, -640, 180, 1080), ["f_craft", "f_condo", "f_seabrick"], 8, 26)
	c.backdrop(Rect2(-420, -860, 680, 230), ["f_condo", "f_glass", "f_craft"], 10, 60)
	c.backdrop(Rect2(-420, 500, 680, 180), ["f_metal", "f_seabrick", "f_office"], 10, 30)


static func _water(c: City) -> void:
	c.sea(Rect2(-1600, -1100, 1166, 2300))
	c.quay(Vector2(-434, -622), Vector2(-434, 412), Vector2.LEFT)
	for z in [-520, -430, -330, -240, -150, 70, 160, 250]:               # pier sheds
		c.box(Rect2(-520, z - 21, 86, 42), -4.6, 4.7, "bark", Vector2(8, 4), "sidewalk")
		c.box(Rect2(-512, z - 16, 66, 32), 0.1, 8.0, "f_craft" if z % 20 else "f_seabrick", Vector2(8, 8), "f_metal", Color(["f4d8c0", "a8c8c0", "e8a090", "f0e8d8"][absi(z / 10) % 4]))
		var board := "sign_%d" % (30 + absi(z / 10) % 6)
		c.quad(Vector3(-445.9, 3, z + 7), Vector3(-445.9, 3, z - 7), Vector3(-445.9, 7, z - 7), Vector3(-445.9, 7, z + 7), board)
	c.box(Rect2(-520, -62, 86, 76), -4.6, 4.7, "bark", Vector2(8, 4), "sidewalk")
	c._landmark("GreatWheel", Vector3(-478, 0.1, -24), Vector2.ZERO, 1.0, PI / 2)
	c.box(Rect2(-640, 330, 206, 300), -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")          # the port
	for k in 4: c._landmark("PortCrane", Vector3(-600, 0.1, 360 + k * 62), Vector2.ZERO, 1.0, -PI / 2)
	for k in 5: c._landmark("Containers", Vector3(-505, 0.1, 350 + k * 22), Vector2.ZERO)
	for k in 26: c.prop("Fir", Vector3(-431, 0.15, -540 + k * 34), k, 0.4, 0.55)
	c.glide("Ferry", Vector3(-600, -4, -190), Vector3(-1245, -4, -388), 79.0, 8.0)
	c.glide("Ferry", Vector3(-1200, -4, 260), Vector3(-640, -4, 110), 80.0, 8.0)
	for k in 9:                                                          # islands across the sound
		c._slab(Rect2(-1560 + (k % 3) * 40, -1000 + k * 220, 190, 190), -3.6, "grass", 16, 95)
		for j in 12: c.prop("Fir", Vector3(-1380 + (k % 3) * 40 + c.rng.randf_range(-20, 0), -4, -1000 + k * 220 + j * 15), j, 0.0, 2.2)
