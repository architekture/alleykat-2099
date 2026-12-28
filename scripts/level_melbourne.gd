class_name LevelMelbourne
## Melbourne, all four seasons at once, on the left: past the market, the Paris end of Collins, down Hosier Lane, over the Yarra at
## Flinders Street, round the Shrine and along the beach at St Kilda.

const NAME := "MELBOURNE"
const FOLK := {"LINE COOK": 4, "JOGGER": 3, "PUNK": 3, "COWBOY": 1}
const PLACE := "MELBOURNE, VIC"
const FACTS := "2.9 KM, FLAT. KEEP LEFT"
const FLAVOR := ["IT WAS 41 DEGREES WHEN YOU", "GOT ON THE BIKE. BRING A", "COAT. TRAMS HAVE RIGHT OF", "WAY AND THEY KNOW IT."]
const LATLON := Vector2(-37.81, 144.96)
const MOOD := 10
const LEFT := true
const VIEW := 480.0
const LIT := 2000.0
const ROADS := {"ELIZABETH ST": "road_tram", "SWANSTON ST": "road_tram", "COLLINS ST": "road_tram", "FLINDERS ST": "road_tram", "ESPLANADE": "road_tram", "MALL": "cobble"}
const TREES := ["Oak", "CoffeeCart", "Oak"]
const BUS := {"ad_0": "ad_18"}
const CARS := {"Bus": "Tram"}
const ART := {
	"upper": {"cbd": ["f_boom", "f_wool", "f_boom", "f_office"], "downtown": ["f_boom", "f_glass", "f_glass2", "f_office"], "fitz": ["f_terrace", "f_terrace", "f_wool"], "lane": ["f_lane"], "stkilda": ["f_terrace", "f_boom", "f_stucco"]},
	"shop": {"cbd": ["s_mel1", "s_mel2", "s_mel4", "s_mel6"], "downtown": ["s_lobby", "s_mel1", "s_mel3"], "fitz": ["s_mel3", "s_mel4", "s_mel1", "s_mel6"], "lane": ["s_lane1", "s_lane2", "s_lane3", "s_lane2"], "stkilda": ["s_mel5", "s_mel3", "s_mel4", "s_mel1"]},
	"floors": {"cbd": [2, 6], "downtown": [4, 11], "fitz": [1, 2], "lane": [2, 4], "stkilda": [1, 3]},
	"tint": {"f_terrace": ["ffffff", "e8c8b0", "d8e0e8", "f4e0b8", "e0b8a8"], "f_boom": ["ffffff", "f0e0d0", "e0d0c0"]},
	"narrow": ["fitz"], "signs": [66, 71], "ads": [18, 19], "murals": [30, 32], "neon": ["lane", "stkilda"], "painted": ["fitz", "stkilda"], "towers": 140.0, "grime": 0.09, "gable": ["fitz", "stkilda", "cbd"], "boards": ["cbd"],
	"paint": {"fitz": [0.14, 0.3, 0.1, 0.05, 0.0], "stkilda": [0.12, 0.26, 0.1, 0.06, 0.16], "cbd": [0.08, 0.2, 0.06, 0.08, 0.14], "downtown": [0.05, 0.14, 0.0, 0.1, 0.16]}, "edge": "cbd"}

const NS := [["SPENCER ST", -420.0, -430.0, 430.0, 8.0], ["ELIZABETH ST", -240.0, -430.0, 430.0, 8.0], ["SWANSTON ST", -60.0, -430.0, 430.0, 8.0],
	["MALL", 110.0, -430.0, 430.0, 7.0], ["EXHIBITION ST", 290.0, -430.0, 430.0, 8.0]]
const EW := [["VICTORIA ST", -430.0, -420.0, 290.0, 8.0], ["LONSDALE ST", -290.0, -420.0, 290.0, 8.0], ["COLLINS ST", -150.0, -420.0, 290.0, 8.0],
	["FLINDERS ST", 0.0, -420.0, 290.0, 8.0], ["SOUTHBANK", 170.0, -420.0, 290.0, 8.0], ["DOMAIN RD", 300.0, -420.0, 290.0, 8.0], ["ESPLANADE", 430.0, -420.0, 290.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(255, -430), Vector2(-240, -430), Vector2(-240, -150), Vector2(110, -150), Vector2(110, 0), Vector2(-60, 0), Vector2(-60, 300),
	Vector2(290, 300), Vector2(290, 430), Vector2(-330, 430)]
const LEG_NAMES := ["VICTORIA STREET", "ELIZABETH STREET", "COLLINS STREET", "HOSIER LANE", "FLINDERS STREET", "ST KILDA ROAD", "DOMAIN ROAD", "FITZROY STREET", "THE ESPLANADE"]
const LEG_SIGNS := [81, 82, 83, 84, 85, 86, 87, 89, 88]
const LEG_HALF := [8.0, 8.0, 8.0, 7.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 80.0
const RAIL_X := -INF
const BRIDGE := -1
const NORTH_BANK := 44.0
const SOUTH_BANK := 12.0

static var BLOCKS := CityMap.grid(NS, EW, {"*": "cbd", "0,0": ["plaza", ""], "1,0": "fitz", "2,0": "fitz", "3,0": ["park", ""], "1,1": "downtown", "1,2": "downtown", "2,1": "cbd", "3,1": "cbd", "2,2": ["cbd", "N"], "3,2": ["cbd", "NES"],
	"0,3": "none", "1,3": "none", "2,3": "none", "3,3": "none", "0,4": "cbd", "1,4": ["park", "W"], "2,4": ["park", ""], "3,4": "fitz", "0,5": "stkilda", "1,5": ["plaza", ""], "2,5": ["park", ""], "3,5": "stkilda",
	"N": "fitz", "E": [[-438.0, -158.0, "fitz", "W"], [-158.0, 52.0, "park", ""], [150.0, 438.0, "fitz", "W"]], "W": [[-438.0, 52.0, "cbd", "E"], [150.0, 438.0, "cbd", "E"]], "S": [[-900.0, 900.0, "plaza", ""]]}, {"S": 12.0}) + [
	[-412, -248, 8, 52, "plaza", ""], [-232, -68, 8, 52, "plaza", ""], [-52, 103, 8, 52, "plaza", ""], [117, 282, 8, 52, "park", ""],
	[-412, -248, 150, 162, "plaza", ""], [-232, -68, 150, 162, "plaza", ""], [-52, 103, 150, 162, "plaza", ""], [117, 282, 150, 162, "plaza", ""]]


static func dress(c: City) -> void:
	c.edges({"S": 12.0})
	c.river(3, -1100.0, 1100.0, "granite", "gg_rail#707480", NORTH_BANK, SOUTH_BANK)
	_town(c)
	_yarra(c)
	_st_kilda(c)
	c.backdrop(Rect2(-900, -480, 390, 500), ["f_glass", "f_boom", "f_office", "f_glass2"], 20, 150)
	c.backdrop(Rect2(-500, -760, 900, 240), ["f_terrace", "f_wool", "f_office"], 8, 40)
	c.backdrop(Rect2(370, 160, 260, 300), ["f_terrace", "f_wool", "f_office"], 8, 30)
	c.backdrop(Rect2(-760, 160, 250, 300), ["f_glass", "f_office", "f_glass2"], 20, 90)


static func _town(c: City) -> void:
	c._landmark("Exhibition", Vector3(200, 0.15, -362), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(138, -371, 124, 30))
	c.map.add_circle(Vector2(200, -386), 7.2)
	for x in range(128, 280, 14): for z in [-414, -318]: c.prop("Oak", Vector3(x, 0.15, z), x, 0.45, 1.3)
	c._landmark("VicMarket", Vector3(-263, 0.15, -360), Vector2.ZERO, 1.0, PI / 2)
	c.map.add_rect(Rect2(-318, -392, 60, 64))
	for k in 5: c.prop("CoffeeCart", Vector3(-253, 0.15, -322 + k * 4), PI / 2, 0.8)
	var a := c.block_at(2, 2).grow(-City.WALK)                           # Hosier Lane: paint on top of paint
	var b := c.block_at(3, 2).grow(-City.WALK)
	c._frontage(a, "E", a.position.y + 16.0, a.end.y, 16.0, "lane")
	c._frontage(b, "W", b.position.y + 16.0, b.end.y - 16.0, 16.0, "lane")
	c._frontage(a, "S", 10.0, a.end.x - 16.0, 16.0, "lane")
	for z in range(-128, -10, 17): c.prop("Trash" if z % 3 else "Scooter", Vector3(118.4 if z % 2 else 101.6, 0.15, z), z, 0.4)
	for z in [-120, -86, -52, -18]:                                      # and light bulbs strung across it
		c.beam(Vector3(98.6, 7.0, z), Vector3(121.4, 7.0, z), 0.05, "metal")
		for x in range(100, 121, 3): c.box(Rect2(x - 0.12, z - 0.12, 0.24, 0.24), 6.65, 0.3, "headlight#ffd070")
	c._landmark("StPaulsMel", Vector3(-24, 0.15, -20), Vector2.ZERO)
	c.map.add_rect(Rect2(-39, -67, 30, 50))
	for x in range(-400, 110, 21):
		if x < -260 or x > -225: c.avenue("Oak", Vector2(x, -160.4), Vector2(x, -160.4), 9.0, 0.35, 1.0)      # plane trees at the Paris end
	c._landmark("TheG", Vector3(478, 0, -60), Vector2.ZERO)


static func _yarra(c: City) -> void:
	c._landmark("Flinders", Vector3(-143, 0.15, 14), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-216, 13.6, 143, 27))
	c._landmark("FedSquare", Vector3(25, 0.15, 25), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(-18, 24, 84, 24))
	c._landmark("GoldTower", Vector3(-330, 0, 235), Vector2(34, 32))
	c._landmark("ArtsSpire", Vector3(-106, 0.15, 226), Vector2.ZERO)
	c.map.add_circle(Vector2(-106, 226), 24.2)
	for r in [Rect2(-44, 186, 140, 98), Rect2(124, 14, 150, 32), Rect2(-134, 186, 14, 98)]:
		for k in int(r.get_area() / 330.0): c.prop(["Oak", "Eucalyptus", "Oak"][k % 3], Vector3(c.rng.randf_range(r.position.x, r.end.x), 0.15, c.rng.randf_range(r.position.y, r.end.y)), k, 0.45, c.rng.randf_range(0.9, 1.5))
	c.avenue("Oak", Vector2(-70.2, 185), Vector2(-70.2, 288), 13.0, 0.4, 1.2)
	c.avenue("Oak", Vector2(-49.8, 185), Vector2(-49.8, 288), 13.0, 0.4, 1.2)
	c._landmark("SiloClock", Vector3(384, 0, 185), Vector2.ZERO, 1.0, -PI / 2)
	for x in range(-400, 280, 28): c.avenue("Oak", Vector2(x, 156), Vector2(x, 156), 9.0, 0.4, 0.95)


static func _st_kilda(c: City) -> void:
	c._landmark("Shrine", Vector3(25, 0.15, 372), Vector2(40, 48), 1.0, PI)
	for s in [-1.0, 1.0]: for k in 6: c.prop("Cypress", Vector3(25 + s * 40.0, 0.15, 322 + k * 17), k, 0.45, 1.1)
	c._landmark("LunaPark", Vector3(-150, 0.15, 412), Vector2.ZERO)
	c.map.add_rect(Rect2(-168, 408, 36, 5))
	c._landmark("ScenicRailway", Vector3(-150, 0.15, 372), Vector2.ZERO)
	c.map.add_rect(Rect2(-207, 366, 114, 9))
	for k in 12: c.prop("Palm", Vector3(-226 + k * 14, 0.15, 316 + (k % 2) * 5), k, 0.35)
	for s in [-1.0, 1.0]: c.avenue("Palm", Vector2(-410, 430 + s * 9.6), Vector2(286, 430 + s * 9.6), 24.0, 0.35, 1.0)
	c.quay(Vector2(-480, 450), Vector2(352, 450), Vector2.DOWN, "gg_rail#e8f0f4", "curb", -2.0)
	c.sea(Rect2(-900, 450, 1700, 38), -0.9, "beach", 8.0)
	c.sea(Rect2(-1300, 488, 2600, 900), -1.2)
	for x in range(-290, 200, 4): c.prop("BathBox%d" % (absi(x / 4) % 4), Vector3(x, -0.95, 463), PI)
	c._landmark("Pier", Vector3(-352, -0.6, 520), Vector2.ZERO, 1.0, PI)
