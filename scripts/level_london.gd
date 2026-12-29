class_name LevelLondon
## London under a low sky, on the left: over Westminster Bridge past Big Ben, Trafalgar Square, Oxford Street, St Paul's, the City,
## back over Tower Bridge and home below the Shard.

const NAME := "LONDON"
const FOLK := {"OFFICE GUY": 4, "PUNK": 4, "COMMUTER": 3, "TACO DAD": 1, "COWBOY": 0}
const PLACE := "LONDON, UK"
const FACTS := "2.8 KM, BRIDGES. KEEP LEFT"
const FLAVOR := ["SORRY. EXCUSE ME. SORRY.", "MIND THE GAP BETWEEN THE", "BUS AND THE OTHER BUS.", "TRAFFIC KEEPS LEFT."]
const LATLON := Vector2(51.51, -0.12)
const MOOD := 7
const LEFT := true
const VIEW := 480.0
const LIT := 2000.0
const TREES := ["Oak", "PhoneBox", "Oak"]
const BUS := {"ad_0": "ad_12"}
const CARS := {"Bus": "DoubleDecker", "Robotaxi": "BlackCab"}
const ART := {
	"upper": {"westend": ["f_portland", "f_portland", "f_georgian", "f_redbrick"], "city": ["f_portland", "f_glass", "f_office", "f_redbrick"], "downtown": ["f_portland", "f_glass", "f_glass2", "f_office"], "south": ["f_georgian", "f_redbrick", "f_council", "f_georgian"]},
	"shop": {"westend": ["s_ldn3", "s_ldn5", "s_ldn4", "s_ldn1"], "city": ["s_lobby", "s_ldn1", "s_ldn5"], "downtown": ["s_lobby", "s_ldn3", "s_ldn5"], "south": ["s_ldn2", "s_ldn4", "s_ldn6", "s_ldn1", "s_ldn3"]},
	"floors": {"westend": [3, 5], "city": [3, 7], "downtown": [4, 9], "south": [2, 4]},
	"tint": {"f_georgian": ["ffffff", "e8d0b8", "d8c0b0", "f0e0c8"], "f_council": ["ffffff", "e0d0c0"]},
	"signs": [48, 53], "ads": [12, 13], "murals": [21, 23], "neon": ["south"], "painted": ["south"], "towers": 120.0, "grime": 0.1, "boards": ["city", "westend"],
	"paint": {"south": [0.22, 0.38, 0.18, 0.08, 0.2], "westend": [0.02, 0.06, 0.0, 0.06, 0.0], "city": [0.05, 0.12, 0.0, 0.1, 0.1], "downtown": [0.05, 0.12, 0.0, 0.1, 0.12]}, "edge": "city"}

const NS := [["WHITEHALL", -420.0, -400.0, 210.0, 8.0], ["KINGSWAY", -230.0, -400.0, 210.0, 8.0], ["BLACKFRIARS", -50.0, -400.0, 210.0, 8.0],
	["BISHOPSGATE", 140.0, -400.0, 210.0, 8.0], ["TOWER BRIDGE", 330.0, -400.0, 210.0, 8.0]]
const EW := [["OXFORD ST", -400.0, -420.0, 330.0, 8.0], ["FLEET ST", -250.0, -420.0, 330.0, 8.0], ["EMBANKMENT", -100.0, -420.0, 330.0, 8.0],
	["SOUTH BANK", 60.0, -420.0, 330.0, 8.0], ["SOUTHWARK ST", 210.0, -420.0, 330.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(-420, 180), Vector2(-420, -400), Vector2(-230, -400), Vector2(-230, -250), Vector2(140, -250), Vector2(140, -400), Vector2(330, -400),
	Vector2(330, 210), Vector2(-180, 210)]
const LEG_NAMES := ["WHITEHALL", "OXFORD STREET", "KINGSWAY", "FLEET STREET", "BISHOPSGATE", "ALDGATE", "TOWER BRIDGE", "SOUTHWARK STREET"]
const LEG_SIGNS := [53, 54, 55, 56, 57, 58, 59, 60]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(148, -392), Vector2(-42, -392)]
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "westend", "0,0": ["plaza", ""], "2,0": "downtown", "3,0": "downtown", "2,1": ["park", "E"], "3,1": ["park", ""], "1,1": "city", "0,1": "westend",
	"0,2": ["river", ""], "1,2": ["river", ""], "2,2": ["river", ""], "3,2": ["river", ""], "0,3": "south", "1,3": ["park", ""], "2,3": "south", "3,3": ["south", "ES"],
	"W": [[-408.0, -196.0, "westend", "E"], [-196.0, -85.0, "park", ""], [45.0, 218.0, "south", "E"]], "E": [[-408.0, -85.0, "city", "W"], [45.0, 218.0, "south", "W"]], "S": "south", "N": "westend"}, {"W": 180.0})


static func dress(c: City) -> void:
	c.edges()
	c.river(2)
	_westminster(c)
	_city(c)
	_south(c)
	c.backdrop(Rect2(-620, -720, 1100, 260), ["f_portland", "f_georgian", "f_office"], 12, 50)
	c.backdrop(Rect2(390, -460, 230, 370), ["f_glass", "f_office", "f_glass2"], 30, 130)       # Docklands, more or less
	c.backdrop(Rect2(390, 60, 230, 220), ["f_council", "f_georgian"], 10, 40)
	c.backdrop(Rect2(-620, 280, 1100, 200), ["f_council", "f_georgian", "f_redbrick"], 9, 34)


static func _westminster(c: City) -> void:
	c._landmark("BigBen", Vector3(-443, 0.15, -148), Vector2(15, 15))
	c._landmark("Parliament", Vector3(-525, 0.15, -108), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-596, -121, 160, 28))
	c._landmark("LondonEye", Vector3(-322, -2, 26), Vector2.ZERO)
	c._landmark("Nelson", Vector3(-352, 0.15, -322), Vector2(15, 15))
	c.box(Rect2(-292, -386, 46, 122), 0.15, 15, "colonnade", Vector2(9, 15))
	c.map.add_rect(Rect2(-292, -386, 46, 122))
	for z in [-355, -290]:                                               # fountains
		c.box(Rect2(-330, z - 7, 14, 14), 0.15, 0.7, "ashlar", Vector2(4, 4), "water")
		c.map.add_rect(Rect2(-330, z - 7, 14, 14))
	for x in range(-406, -244, 18): for z in [-387, -263]: c.prop("Oak", Vector3(x, 0.15, z), x, 0.45, 1.2)
	for z in range(-190, -170, 8): c.prop("Oak", Vector3(-441, 0.15, z), z, 0.45, 1.2)
	c._landmark("PostTower", Vector3(-130, 0, -520), Vector2.ZERO)
	c._landmark("PowerStation", Vector3(-690, 0, 96), Vector2.ZERO)


static func _city(c: City) -> void:
	c._landmark("StPauls", Vector3(-8, 0.15, -175), Vector2.ZERO, 1.0, -PI / 2)
	c.map.add_rect(Rect2(-32, -196, 94, 42))
	c.map.add_rect(Rect2(1, -216, 30, 82))
	c._landmark("Gherkin", Vector3(235, 0, -325), Vector2(40, 40))
	c._landmark("WalkieTalkie", Vector3(60, 0, -325), Vector2(40, 30))
	c._landmark("TheTower", Vector3(262, 0.15, -174), Vector2(84, 84))
	for k in 26:
		var p := Vector2(c.rng.randf_range(156, 212), c.rng.randf_range(-234, -116))
		c.prop("Oak", Vector3(p.x, 0.15, p.y), k, 0.45, c.rng.randf_range(1.0, 1.5))
	for z in range(-234, -110, 15): c.prop("Oak", Vector3(-34, 0.15, z), z, 0.4, 1.0)
	c._landmark("TowerBridge", Vector3(330, 0, -20), Vector2.ZERO)


static func _south(c: City) -> void:
	c._landmark("Shard", Vector3(220, 0, 122), Vector2(54, 54))
	c._landmark("Playhouse", Vector3(-140, 0.15, 92), Vector2(33, 33), 1.0, PI)
	for k in 30:
		var p := Vector2(c.rng.randf_range(-214, -66), c.rng.randf_range(116, 192))
		c.prop("Oak", Vector3(p.x, 0.15, p.y), k, 0.45, c.rng.randf_range(0.9, 1.5))
	for x in range(-400, 320, 24): for z in [-88.5, 48.5]:
		if CityMap.NS.all(func(s: Array) -> bool: return absf(x - s[1]) > 16.0): c.prop("Oak", Vector3(x, 0.15, z), x, 0.4, 0.95)
	for i in CityMap.LEG_NAMES.size():                                   # one on every corner, none of them working
		var p: Vector2 = ROUTE[i + 1] - CityMap.leg_dir(i + 1) * 26.0
		var r := CityMap.leg_dir(i + 1).orthogonal()
		for s in [-1.0, 1.0]: for k in 2: c.prop("PhoneBox", Vector3(p.x + r.x * s * 9.2, 0.15, p.y + r.y * s * 9.2) + Vector3(CityMap.leg_dir(i + 1).x, 0, CityMap.leg_dir(i + 1).y) * k * 1.3, atan2(-r.x * s, -r.y * s), 0.5)
