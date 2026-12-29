class_name LevelCdmx
## Mexico City under the jacarandas: Reforma past the Angel, Bellas Artes, Madero on foot-traffic rules, once round the Zocalo, west through
## Roma, Coyoacan, and down to the painted boats of Xochimilco.

const NAME := "MEXICO CITY"
const FOLK := {"DJ": 4, "LINE COOK": 4, "PUNK": 3, "TACO DAD": 1, "COWBOY": 1}
const PLACE := "MEXICO CITY, MX"
const FACTS := "2.8 KM, FLAT, 2240 M UP"
const FLAVOR := ["22 MILLION PEOPLE ON TOP OF", "A LAKE. THE CITY IS SINKING", "AND YOU ARE NOT HELPING.", "THE GREEN SALSA LIES."]
const LATLON := Vector2(19.43, -99.13)
const MOOD := 12
const VIEW := 480.0
const LIT := 2000.0
const ROADS := {"MALL": "cobble"}
const TREES := ["Jacaranda", "Puesto", "Jacaranda", "PricklyPear"]
const BUS := {"bus_side": "bus_side_mex", "bus_front": "bus_front_mex", "ad_0": "ad_22"}
const CARS := {"Sedan": "Vocho", "Robotaxi": "Taxi", "Van": "Microbus"}
const ART := {
	"upper": {"downtown": ["f_espejo", "f_glass", "f_office", "f_porfir"], "centro": ["f_porfir", "f_porfir", "f_vecindad"], "roma": ["f_roma", "f_porfir", "f_roma"], "coyo": ["f_vecindad"]},
	"shop": {"downtown": ["s_lobby", "s_mex4", "s_mex1"], "centro": ["s_mex6", "s_mex5", "s_mex1", "s_mex4"], "roma": ["s_mex6", "s_mex2", "s_mex1", "s_mex3"], "coyo": ["s_mex3", "s_mex2", "s_mex4", "s_mex1"]},
	"floors": {"downtown": [5, 12], "centro": [2, 4], "roma": [2, 5], "coyo": [1, 2]},
	"tint": {"f_vecindad": ["ffb84a", "f07858", "58a8d8", "f0a0b8", "78c890", "e85a6a", "f8e090", "b088d8"], "f_roma": ["ffffff", "f0d0c0", "d8e0d0", "f8e0a8"], "f_porfir": ["ffffff", "f0d8c8"]},
	"top": {"f_vecindad": ["Tinaco"], "f_roma": ["Tinaco"]}, "narrow": ["coyo"],
	"signs": [78, 83], "ads": [22, 23], "murals": [36, 38], "neon": ["roma"], "painted": ["roma", "coyo", "centro"], "towers": 130.0, "grime": 0.1,
	"paint": {"roma": [0.16, 0.3, 0.12, 0.06, 0.14], "coyo": [0.06, 0.18, 0.0, 0.0, 0.0], "centro": [0.18, 0.28, 0.1, 0.06, 0.12], "downtown": [0.08, 0.18, 0.0, 0.1, 0.22]}}

const NS := [["CHAPULTEPEC", -440.0, -400.0, 280.0, 8.0], ["INSURGENTES", -250.0, -400.0, 280.0, 8.0], ["BUCARELI", -60.0, -400.0, 280.0, 8.0],
	["EJE CENTRAL", 120.0, -400.0, 280.0, 8.0], ["PINO SUAREZ", 310.0, -400.0, 280.0, 8.0]]
const ROWS := [["REFORMA", -400.0, -440.0, 310.0, 8.0], ["AV JUAREZ", -240.0, -440.0, 120.0, 8.0], ["ALVARO OBREGON", -80.0, -440.0, 310.0, 8.0],
	["COYOACAN", 100.0, -440.0, 310.0, 8.0], ["XOCHIMILCO", 280.0, -440.0, 310.0, 8.0]]
const EW := [ROWS[0], ROWS[1], ["MALL", -240.0, 120.0, 310.0, 8.0], ROWS[2], ROWS[3], ROWS[4]]          # Juarez turns into Madero, which is for feet
const HILLS := []

const ROUTE := [Vector2(-410, -400), Vector2(-60, -400), Vector2(-60, -240), Vector2(120, -240), Vector2(310, -240), Vector2(310, -80), Vector2(-250, -80),
	Vector2(-250, 100), Vector2(120, 100), Vector2(120, 280), Vector2(-370, 280)]
const LEG_NAMES := ["PASEO DE LA REFORMA", "BUCARELI", "AVENIDA JUAREZ", "MADERO", "PINO SUAREZ", "ALVARO OBREGON", "INSURGENTES", "COYOACAN", "EJE CENTRAL", "XOCHIMILCO"]
const LEG_SIGNS := [101, 102, 103, 104, 105, 106, 107, 108, 109, 110]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 60.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, ROWS, {"*": "roma", "0,0": "downtown", "1,0": ["park", ""], "2,0": ["park", ""], "3,0": "centro", "0,1": "downtown", "1,1": "downtown", "2,1": "centro", "3,1": ["centro", "ES"],
	"0,2": ["plaza", ""], "3,2": ["plaza", ""], "0,3": "coyo", "1,3": ["coyo", "ESW"], "2,3": ["park", ""], "3,3": "coyo",
	"N": [[-900.0, -272.0, "downtown", "S"], [-272.0, -212.0, "plaza", ""], [-212.0, 112.0, "downtown", "S"], [112.0, 900.0, "centro", "S"]],
	"E": [[-408.0, -86.0, "plaza", ""], [-86.0, 288.0, "coyo", "W"]], "W": [[-408.0, -140.0, "downtown", "E"], [-140.0, -20.0, "park", ""], [-20.0, 288.0, "coyo", "E"]], "S": [[-900.0, 900.0, "plaza", ""]]}, {"S": 10.0, "E": 122.0})


static func dress(c: City) -> void:
	c.edges({"S": 10.0, "E": 110.0})
	_reforma(c)
	_zocalo(c)
	_south(c)
	c.backdrop(Rect2(-620, -760, 900, 280), ["f_espejo", "f_glass", "f_office"], 14, 130)
	c.backdrop(Rect2(-760, -480, 250, 260), ["f_glass", "f_espejo"], 20, 120)
	c.backdrop(Rect2(-900, 60, 380, 140), ["f_vecindad", "f_roma"], 6, 22)
	c.backdrop(Rect2(470, -480, 200, 780), ["f_porfir", "f_vecindad", "f_roma"], 8, 26)


static func _reforma(c: City) -> void:
	c._landmark("Angel", Vector3(-242, 0.15, -430), Vector2.ZERO, 1.0)
	c.map.add_circle(Vector2(-242, -430), 10.2)
	for s in [-1.0, 1.0]: c.avenue("Jacaranda", Vector2(-425, -400 + s * 10.0), Vector2(100, -400 + s * 10.0), 17.0, 0.4, 1.1)
	c._landmark("Revolucion", Vector3(-155, 0.15, -320), Vector2.ZERO)
	for a in [-1.0, 1.0]: for b in [-1.0, 1.0]: c.map.add_rect(Rect2(-155 + a * 13.5 - 4.5, -320 + b * 13.5 - 4.5, 9, 9))
	for k in 26: c.prop("Jacaranda" if k % 3 else "Palm", Vector3(-234 + (k % 13) * 13, 0.15, -384.0 if k < 13 else -256.0), k, 0.4, 1.1)
	c._landmark("BellasArtes", Vector3(65, 0.15, -276), Vector2.ZERO)
	c.map.add_rect(Rect2(22, -310, 86, 39))
	for k in 44:
		var p := Vector2(c.rng.randf_range(-44, 104), c.rng.randf_range(-384, -256))
		if p.x < 14.0 or p.y < -322.0: c.prop("Jacaranda", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.4))
	c._landmark("Latino", Vector3(151, 0, -211), Vector2(36, 32))
	var lot := c.block_at(3, 1).grow(-City.WALK)
	c._frontage(lot, "N", 171.0, lot.end.x - 16.0, 16.0, "centro")
	c._frontage(lot, "W", -193.0, lot.end.y - 16.0, 16.0, "centro")
	for x in range(136, 300, 13): c.prop("Papel", Vector3(x, 0, -240), PI / 2, 0.0, 1.0)
	c._landmark("Chapultepec", Vector3(-690, 0, -120), Vector2.ZERO, 1.0, PI / 2)


static func _zocalo(c: City) -> void:
	c._landmark("CatedralMet", Vector3(398, 0.15, -302), Vector2.ZERO)
	c.map.add_rect(Rect2(337, -380, 90, 78))
	c._landmark("Nacional", Vector3(430, 0.15, -192), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(429, -257, 30, 130))
	c._landmark("GranBandera", Vector3(376, 0.15, -192), Vector2.ZERO)
	c.map.add_circle(Vector2(376, -192), 3.1)
	for k in 8: c.prop("Puesto", Vector3(328, 0.15, -150 + k * 6.5), -PI / 2, 1.0)
	for k in 6: c.prop("Puesto", Vector3(334 + k * 7, 0.15, -100), PI, 1.0)


static func _south(c: City) -> void:
	c._landmark("Soumaya", Vector3(-300, 0.15, -28), Vector2(48, 40))
	for k in 18: c.prop("PricklyPear" if k % 3 else "Jacaranda", Vector3(-424 + (k % 9) * 11, 0.15, -56 + (k / 9) * 130), k, 0.4, 1.2)
	c._landmark("Piramide", Vector3(218, 0.15, 10), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(173, -27, 82, 74))
	for k in 30: c.prop(["PricklyPear", "PricklyPear", "Jacaranda"][k % 3], Vector3(138 + (k % 5) * 6, 0.15, -62 + (k / 5) * 27), k, 0.4, 1.3)
	c.front_gap(c.block_at(1, 3), "N", -179.0, -131.0, "coyo")
	c._landmark("CasaAzul", Vector3(-155, 0.15, 113), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-178, 113, 46, 20))
	c._landmark("Biblioteca", Vector3(62, 0.15, 146), Vector2(70, 34), 1.0, PI)
	for k in 34: c.prop("Jacaranda" if k % 2 else "Oak", Vector3(c.rng.randf_range(-44, 104), 0.15, c.rng.randf_range(184, 264)), k, 0.4, c.rng.randf_range(0.9, 1.4))
	c._landmark("Alebrije", Vector3(102, 0.15, 120), Vector2(4.4, 7.4), 1.0, PI)
	c._landmark("Alebrije", Vector3(-232, 0.15, -90.5), Vector2.ZERO, 0.9, -PI / 2)
	c.map.add_rect(Rect2(-236, -93, 7, 4.4))
	for s in [-1.0, 1.0]: c.avenue("Jacaranda", Vector2(-240, -80 + s * 10.2), Vector2(290, -80 + s * 10.2), 23.0, 0.4, 1.0)
	c.sea(Rect2(-900, 298, 1700, 66), -1.0)                              # the last of the lake
	c.quay(Vector2(-494, 298), Vector2(432, 298), Vector2.DOWN, "gg_rail#e8842a", "ashlar", -1.2)
	c._slab(Rect2(-900, 364, 1700, 220), -0.6, "grass", 16.0, 40.0)
	var k := 0
	for x in range(-440, 330, 13):                                       # book early for Sundays
		c.prop("Trajinera%d" % (k % 3), Vector3(x, -1.0, 306.4 if k % 5 else 326.0), [0.04, -0.06, 0.02, 0.1][k % 4] if k % 5 else PI / 2, 0.0, 1.0)
		k += 1
	for x in range(-480, 420, 11): c.prop("Cypress", Vector3(x, -0.6, 368 + (x % 3) * 5), x, 0.0, 1.0)
	c._landmark("Estadio", Vector3(-660, 0, 330), Vector2.ZERO)
