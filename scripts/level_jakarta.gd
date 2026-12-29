class_name LevelJakarta
## Jakarta in the wet season, on the left: up Sudirman past the welcome couple, round Monas, through Glodok and the old town, to the
## schooners at Sunda Kelapa.

const NAME := "JAKARTA"
const CLIMATE := "hot"
const FOLK := {"TEACHER": 5, "LINE COOK": 4, "OFFICE GUY": 3, "GOTH": 1, "COWBOY": 0}
const PLACE := "JAKARTA, ID"
const FACTS := "2.9 KM, FLAT. KEEP LEFT"
const FLAVOR := ["THE TRAFFIC JAM STARTED IN", "1998. YOU ARE THE ONLY", "THING MOVING. IT IS ABOUT", "TO RAIN. IT IS RAINING."]
const LATLON := Vector2(-6.2, 106.83)
const MOOD := 11
const WEATHER := "rain"
const LEFT := true
const VIEW := 480.0
const LIT := 2000.0
const TREES := ["Banana", "Warung", "Palm", "Ojek"]
const BUS := {"bus_side": "bus_side_jkt", "bus_front": "bus_front_jkt", "ad_0": "ad_20"}
const CARS := {"Robotaxi": "Bajaj", "Van": "Angkot"}
const ART := {
	"upper": {"downtown": ["f_menara", "f_glass", "f_glass2", "f_menara"], "ruko": ["f_ruko", "f_ruko", "f_menara"], "glodok": ["f_ruko", "f_kampung", "f_ruko"], "kampung": ["f_kampung"], "kota": ["f_batavia", "f_batavia", "f_ruko"]},
	"shop": {"downtown": ["s_lobby", "s_jkt4", "s_jkt3"], "ruko": ["s_jkt3", "s_jkt1", "s_jkt4", "s_jkt6"], "glodok": ["s_jkt5", "s_jkt6", "s_jkt2", "s_jkt1"], "kampung": ["s_jkt2", "s_jkt1", "s_jkt5", "s_jkt3"], "kota": ["s_jkt4", "s_jkt1", "s_jkt4"]},
	"floors": {"downtown": [6, 13], "ruko": [2, 4], "glodok": [2, 3], "kampung": [1, 2], "kota": [1, 2]},
	"tint": {"f_kampung": ["ffffff", "a8e0c8", "ffc8a0", "a8c8f0", "f8e0a0"], "f_ruko": ["ffffff", "f8e0c0", "e0f0e8", "f8d0c8"]},
	"top": {"f_ruko": ["Toren"], "f_kampung": ["Toren"]}, "narrow": ["kampung", "glodok"], "roof": "tinroof",
	"signs": [72, 77], "ads": [20, 21], "murals": [33, 35], "neon": ["glodok", "ruko"], "painted": ["kampung", "kota"], "towers": 170.0, "grime": 0.1, "gable": ["kampung", "kota", "glodok"],
	"paint": {"kampung": [0.12, 0.3, 0.1, 0.05, 0.18], "kota": [0.12, 0.24, 0.0, 0.05, 0.0], "glodok": [0.2, 0.28, 0.12, 0.06, 0.26], "ruko": [0.16, 0.24, 0.12, 0.08, 0.3], "downtown": [0.0, 0.1, 0.0, 0.12, 0.2]}}

const NS := [["TOMANG", -460.0, -560.0, 370.0, 8.0], ["HAYAM WURUK", -250.0, -560.0, 370.0, 8.0], ["SUDIRMAN", -40.0, -560.0, 370.0, 8.0],
	["GAMBIR", 170.0, -560.0, 370.0, 8.0], ["SENEN", 370.0, -560.0, 370.0, 8.0]]
const EW := [["PELABUHAN", -560.0, -460.0, 370.0, 8.0], ["KOTA TUA", -400.0, -460.0, 370.0, 8.0], ["MERDEKA UTARA", -200.0, -460.0, 370.0, 8.0],
	["MERDEKA SELATAN", 0.0, -460.0, 370.0, 8.0], ["BUNDARAN", 200.0, -460.0, 370.0, 8.0], ["SENAYAN", 370.0, -460.0, 370.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(335, 370), Vector2(-40, 370), Vector2(-40, 0), Vector2(170, 0), Vector2(170, -200), Vector2(-250, -200), Vector2(-250, -400),
	Vector2(170, -400), Vector2(170, -560), Vector2(-380, -560)]
const LEG_NAMES := ["JALAN SENAYAN", "JALAN SUDIRMAN", "MERDEKA SELATAN", "JALAN GAMBIR", "MERDEKA UTARA", "JALAN HAYAM WURUK", "KOTA TUA", "PINTU AIR", "SUNDA KELAPA"]
const LEG_SIGNS := [91, 92, 93, 94, 95, 96, 97, 98, 99]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-242, 208), Vector2(-32, 8)]
const PATHS := []
const RUNOUT := 70.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "ruko", "1,4": "downtown", "2,4": "downtown", "1,3": "downtown", "2,3": ["downtown", "NE"], "0,4": "kampung", "3,4": "kampung", "0,3": "kampung", "0,2": "kampung", "2,2": ["park", ""],
	"2,1": ["plaza", ""], "3,1": ["ruko", "NE"], "1,1": "glodok", "0,1": "glodok", "0,0": "kota", "1,0": ["kota", "N"], "2,0": "kota", "3,0": "kota",
	"N": [[-900.0, 900.0, "plaza", ""]], "S": [[-900.0, -20.0, "kampung", "N"], [-20.0, 900.0, "park", ""]], "W": "kampung", "E": "ruko"}, {"N": 10.0, "S": 26.0})


static func dress(c: City) -> void:
	c.edges({"N": 10.0})
	_south(c)
	_merdeka(c)
	_kota(c)
	c.backdrop(Rect2(-900, 60, 380, 400), ["f_menara", "f_glass", "f_glass2"], 30, 190)
	c.backdrop(Rect2(-900, -560, 380, 560), ["f_kampung", "f_ruko"], 8, 40)
	c.backdrop(Rect2(440, -540, 260, 860), ["f_ruko", "f_menara", "f_kampung"], 8, 90)
	c.backdrop(Rect2(-480, 420, 420, 260), ["f_menara", "f_glass", "f_ruko"], 20, 170)


static func _south(c: City) -> void:
	c._landmark("Gelora", Vector3(172, 0, 502), Vector2.ZERO)
	for x in range(-10, 400, 15): c.prop("Palm" if x % 2 else "Banana", Vector3(x, 0.15, 391 + x % 7), x, 0.35, 1.1)
	c._landmark("PenTower", Vector3(-145, 0, 285), Vector2(40, 40))
	for z in [292.0, 108.0]:
		c._landmark("Overpass", Vector3(-40, 0, z), Vector2.ZERO)
		for s in [-1.0, 1.0]: c.map.add_rect(Rect2(-40 + s * 10.6 - 0.45, z - 2.1, 0.9, 4.2))
	c._landmark("Selamat", Vector3(-7, 0.15, 166), Vector2.ZERO, 1.0, -PI / 4)
	c.map.add_circle(Vector2(-7, 166), 15.2)
	var lot := c.block_at(2, 3).grow(-City.WALK)
	c._frontage(lot, "S", 34.0, lot.end.x - 16.0, 16.0, "downtown")
	c._frontage(lot, "W", lot.position.y + 16.0, 134.0, 16.0, "downtown")
	c.tower(Rect2(52, 62, 36, 36), 0.0, 176.0, "f_menara", Color(1.1, 1.1, 1.2))
	for z in range(20, 360, 34): for x in [-50.6, -29.4]: c.avenue("Palm", Vector2(x, z), Vector2(x, z), 9.0, 0.35)


static func _merdeka(c: City) -> void:
	c._landmark("Monas", Vector3(65, 0.15, -100), Vector2(47, 47))
	for k in 70:
		var p := Vector2(c.rng.randf_range(-24, 154), c.rng.randf_range(-184, -16))
		if maxf(absf(p.x - 65), absf(p.y + 100)) > 34.0: c.prop(["Oak", "Palm", "Banana"][k % 3], Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.3))
	for x in range(-20, 150, 12): c.prop("Warung", Vector3(x, 0.15, -12.4), 0.0, 1.3)
	c._landmark("Istiqlal", Vector3(58, 0.15, -290), Vector2.ZERO)
	c.map.add_rect(Rect2(11, -339, 102, 114))
	for z in range(-385, -210, 14): for x in [-20, 4, 122, 150]: c.prop("Palm", Vector3(x, 0.15, z), z, 0.35)
	c._landmark("Katedral", Vector3(200, 0.15, -258), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(199, -278, 52, 40))
	for x in range(-200, 160, 24): for z in [-210.6, -189.4]: c.avenue("Oak", Vector2(x, z), Vector2(x, z), 9.0, 0.35, 1.1)


static func _kota(c: City) -> void:
	c._landmark("Paifang", Vector3(-250, 0, -226), Vector2.ZERO)
	for s in [-1.0, 1.0]: for x in [9.4, 12.6]: c.map.add_circle(Vector2(-250 + s * x, -226), 0.55)
	for z in range(-380, -240, 19): c.prop("Lanterns", Vector3(-250, 0, z), 0.0, 0.0, 1.0)
	c._landmark("Fatahillah", Vector3(-145, 0.15, -468), Vector2.ZERO)
	c.map.add_rect(Rect2(-183, -485, 76, 20))
	for k in 16: c.prop("Ojek", Vector3(-230 + k * 1.6, 0.15, -421), PI / 2 + 0.2, 0.5)
	for x in range(-232, -60, 19): c.prop("StreetLight" if x % 2 else "Palm", Vector3(x, 0.15, -426), 0.0, 0.3)
	for x in [-86, -78, -70]: c.prop("Warung", Vector3(x, 0.15, -422), 0.0, 1.5)
	for k in 9: for s in [-1.0, 1.0]:
		var p := Vector2(-400 + k * 90.0, -560 + s * 9.7)
		if not CityMap.on_road(p): c.prop("Ondel%d" % (k % 2), Vector3(p.x, 0.15, p.y), PI if s > 0 else 0.0, 0.7, 1.35)
	c.sea(Rect2(-1300, -1500, 2700, 922))
	c.quay(Vector2(-514, -578), Vector2(424, -578), Vector2.UP, "gg_rail#8a8474", "curb")
	var k := 0
	for x in range(-450, 400, 27):                                       # schooners, bow to the quay, loading cement by hand
		c.prop("Phinisi%d" % (k % 3), Vector3(x + (k % 4) * 1.5, -4.0, -603), PI + 0.06 * (k % 5 - 2), 0.0, 1.15)
		k += 1
	for x in [-300, -40, 220]: c.prop("Phinisi1", Vector3(x, -4.0, -720), PI / 2, 0.0, 1.6)
