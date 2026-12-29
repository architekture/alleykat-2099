class_name LevelLisbon
## Lisbon on a bright afternoon: along the river towards the red bridge, up the Alecrim, down the Gloria, through the Baixa,
## over the hump of Alfama to the water, and up to the lookout above it all.

const NAME := "LISBON"
const FOLK := {"TOURIST": 4, "POPS": 3, "JOGGER": 4, "COWBOY": 0}
const PLACE := "LISBON, PT"
const FACTS := "2.9 KM, HILLS UP TO 24%"
const TERRAIN := "HILLY"
const FLAVOR := ["SEVEN HILLS. YOU GET THREE,", "AND THE TRAM WAS HERE", "FIRST. THE LOOKOUT IS THE", "FINISH. SO ARE YOUR LEGS."]
const LATLON := Vector2(38.72, -9.14)
const MOOD := 16
const VIEW := 520.0
const LIT := 2000.0
const PAVE := "calcada"
const ROADS := {"MALL": "calcada", "ALECRIM": "road_tram", "CONCEICAO": "setts_tram", "GRACA": "setts_tram", "SAO JOAO": "setts", "GLORIA": "setts"}
const TREES := ["Jacaranda", "Pinheiro", "Quiosque"]
const BUS := {"ad_0": "ad_30"}
const CARS := {"Bus": "Eletrico", "Robotaxi": "TukTuk"}
const ART := {
	"upper": {"baixa": ["f_pombal", "f_pombal", "f_azulejo"], "bairro": ["f_azulejo", "f_azulejo2", "f_azulejo3", "f_pombal"], "alfama": ["f_alfama", "f_alfama", "f_azulejo", "f_azulejo3"]},
	"shop": {"baixa": ["s_lis1", "s_lis3", "s_lis5", "s_lobby"], "bairro": ["s_lis5", "s_lis4", "s_lis6", "s_lis1"], "alfama": ["s_lis2", "s_lis4", "s_lis6", "s_lis3"]},
	"floors": {"baixa": [4, 4], "bairro": [2, 4], "alfama": [1, 3]},
	"tint": {"f_pombal": ["f8dc98", "ffffff", "f4c8b0", "f0e4c8", "d8e4e8"], "f_alfama": ["ffffff", "f8d878", "f4b8a8", "a8c8e0", "f0a878", "ffffff"], "f_azulejo": ["ffffff", "e0ecff"]},
	"front": {"f_alfama": ["Estendal"], "f_azulejo3": ["Estendal"]}, "top": {"f_alfama": ["Telhado"], "f_azulejo": ["Telhado"], "f_azulejo2": ["Telhado"], "f_azulejo3": ["Telhado"]},
	"narrow": ["alfama", "bairro"], "roof": "tileroof",
	"signs": [102, 107], "ads": [30, 31], "murals": [48, 50], "neon": ["bairro"], "painted": ["alfama", "bairro"], "towers": 60.0, "grime": 0.09, "boards": ["baixa"],
	"paint": {"alfama": [0.1, 0.3, 0.0, 0.03, 0.0], "bairro": [0.2, 0.4, 0.12, 0.05, 0.0], "baixa": [0.04, 0.12, 0.0, 0.06, 0.0]}, "edge": "baixa"}

const COLS := [["", -440.0, 0, 0, 8.0], ["", -290.0, 0, 0, 8.0], ["", -140.0, 0, 0, 8.0], ["", -65.0, 0, 0, 6.0], ["", 10.0, 0, 0, 8.0], ["", 170.0, 0, 0, 8.0], ["", 330.0, 0, 0, 8.0]]
const NS := [["SAO BENTO", -440.0, -450.0, 290.0, 8.0], ["ALECRIM", -290.0, -450.0, 290.0, 8.0], ["RUA DO OURO", -140.0, -450.0, 290.0, 8.0], ["MALL", -65.0, -300.0, 150.0, 6.0],
	["RUA DA PRATA", 10.0, -450.0, 290.0, 8.0], ["SAO JOAO", 170.0, -450.0, 290.0, 8.0], ["GRACA", 330.0, -450.0, 290.0, 8.0]]
const EW := [["SENHORA DO MONTE", -450.0, -440.0, 330.0, 8.0], ["GLORIA", -300.0, -440.0, 330.0, 8.0], ["CARMO", -150.0, -440.0, 330.0, 8.0],
	["CONCEICAO", 0.0, -440.0, 330.0, 8.0], ["ARSENAL", 150.0, -440.0, 330.0, 8.0], ["RIBEIRA", 290.0, -440.0, 330.0, 8.0]]
const HILLS := [[[-440.0, 6.0], [-290.0, 20.0], [-140.0, 0.0], [10.0, 0.0], [170.0, 22.0], [330.0, 34.0]],
	[[-450.0, 16.0], [-300.0, 6.0], [-150.0, 3.0], [0.0, 0.0], [290.0, 0.0]], [[0.0, 1.0], [150.0, 0.5], [290.0, 0.0]]]

const ROUTE := [Vector2(120, 290), Vector2(-290, 290), Vector2(-290, -300), Vector2(10, -300), Vector2(10, 0), Vector2(170, 0), Vector2(170, 290), Vector2(330, 290), Vector2(330, -405)]
const LEG_NAMES := ["RIBEIRA DAS NAUS", "RUA DO ALECRIM", "CALCADA DA GLORIA", "RUA DA PRATA", "RUA DA CONCEICAO", "ALFAMA", "SANTA APOLONIA", "RUA DA GRACA"]
const LEG_SIGNS := [141, 142, 143, 144, 145, 146, 147, 148]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 45.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(COLS, EW, {"*": "bairro", "2,0": ["plaza", ""], "3,0": ["plaza", ""], "2,1": "baixa", "3,1": "baixa", "2,2": "baixa", "3,2": "baixa", "2,3": "baixa", "3,3": "baixa", "2,4": ["plaza", ""], "3,4": ["plaza", ""],
	"1,1": ["bairro", "NSW"], "4,1": "alfama", "4,2": ["park", "W"], "4,3": ["alfama", "ESW"], "4,4": "alfama", "5,0": ["plaza", ""], "5,1": "alfama", "5,2": "alfama", "5,3": ["alfama", "NW"], "5,4": "alfama",
	"S": [[-900.0, 900.0, "plaza", ""]], "E": "alfama"}, {"S": 14.0}) + [[-71.0, -59.0, 158.0, 282.0, "plaza", ""], [-71.0, -59.0, -442.0, -308.0, "plaza", ""]]


static func dress(c: City) -> void:
	c.edges({"S": 14.0})
	_river(c)
	_baixa(c)
	_hills(c)
	c.backdrop(Rect2(-760, -520, 240, 760), ["f_pombal", "f_azulejo", "f_alfama"], 10, 26, 40.0)
	c.backdrop(Rect2(410, -520, 240, 700), ["f_alfama", "f_pombal"], 8, 20, 40.0)
	c.backdrop(Rect2(-440, -760, 850, 230), ["f_pombal", "f_azulejo3", "f_alfama"], 10, 24, 40.0)


static func _river(c: City) -> void:
	c.sea(Rect2(-1500, 312, 3000, 1100))
	c.quay(Vector2(-502, 312), Vector2(392, 312), Vector2.DOWN)
	c._landmark("Ponte25", Vector3(-600, -4, 700), Vector2.ZERO, 1.0, PI / 2)
	c._landmark("CristoRei", Vector3(-520, -4, 1130), Vector2.ZERO, 1.0, PI)
	c.box(Rect2(-900, 250, 420, 62), -4.6, 4.7, "ashlar", Vector2(8, 4), "calcada")
	c.box(Rect2(392, 190, 420, 122), -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")
	c._landmark("Cruise", Vector3(270, -4, 336), Vector2.ZERO)
	c.glide("Cacilheiro", Vector3(-60, -4, 350), Vector3(-330, -4, 960), 80.0, 7.0, true)
	c.glide("Cacilheiro", Vector3(-420, -4, 940), Vector3(-140, -4, 380), 86.0, 5.0, true)
	c._landmark("Sardinha", Vector3(-180, 0.15, 305), Vector2(14, 3), 1.0, PI / 2)
	for x in range(-430, 330, 22):
		if absf(x + 180) > 14 and absf(x - 120) > 14: c.prop("Pinheiro" if x % 4 else "Jacaranda", Vector3(x, 0.15, 304.5), x, 0.3, 0.9)
	for x in [-380, -250, -110, 60, 200]: c.prop("Esplanada", Vector3(x, 0.15, 306.5), x, 0.9)


## The square by the river with its arch, and Rossio at the other end of Rua Augusta.
static func _baixa(c: City) -> void:
	c._landmark("ArcoAugusta", Vector3(-65, 0.15, 166), Vector2.ZERO)
	for s in [-1.0, 1.0]: c.map.add_rect(Rect2(-65 + s * 12.2 - 5.0, 160, 10, 12))
	c._landmark("DomJose", Vector3(-65, 0.15, 220), Vector2(11, 13))
	c._landmark("Comercio", Vector3(-120, 0.15, 220), Vector2(15, 104), 1.0, PI / 2)
	c._landmark("Comercio", Vector3(-10, 0.15, 220), Vector2(15, 104), 1.0, -PI / 2)
	for k in 6: c.prop("Esplanada", Vector3(-104 if k % 2 else -26, 0.15, 180 + k * 16), k, 0.9)
	for x in [-98, -32]: for z in range(-425, -315, 18): c.prop("Jacaranda", Vector3(x, 0.15, z), z, 0.4, 1.1)
	c._landmark("Teatro", Vector3(-65, 0.15, -405), Vector2(46, 26))
	c._landmark("Coluna", Vector3(-65, 0.15, -350), Vector2(7, 7))
	for x in [-108, -22]: c.prop("Quiosque", Vector3(x, 0.15, -330), 0.0, 1.4)


static func _hills(c: City) -> void:
	c.front_gap(c.block_at(1, 1), "E", -245.0, -205.0, "bairro")
	c._landmark("SantaJusta", Vector3(-160, 0.15, -225), Vector2(10, 10))
	c._landmark("Castelo", Vector3(108, 0.15, -78), Vector2(90, 72), 1.0, PI)
	for p in [Vector2(48, -30), Vector2(50, -60), Vector2(52, -90), Vector2(50, -120), Vector2(80, -128), Vector2(110, -130), Vector2(140, -128), Vector2(80, -24), Vector2(140, -24)]: c.prop("Pinheiro", Vector3(p.x, 0.0, p.y), p.x, 0.4, 1.2)
	c.front_gap(c.block_at(4, 3), "N", 88.0, 132.0, "alfama")
	c._landmark("Se", Vector3(110, 0.15, 14), Vector2.ZERO, 1.0, PI)
	c.map.add_rect(Rect2(94, 13, 32, 42))
	c._landmark("Panteao", Vector3(286, 0.15, 98), Vector2(40, 40), 1.0, PI / 2)
	c._landmark("IgrejaGraca", Vector3(292, 0.15, -384), Vector2.ZERO, 1.0, PI / 2)      # the lookout
	c.map.add_rect(Rect2(263, -402, 32, 28))
	for k in 6: c.prop("Pinheiro", Vector3(306 - (k % 2) * 9, 0.15, -436 + k * 19 + (26 if k > 1 else 0)), k, 0.4, 1.4)
	for z in [-430, -355, -330]: c.prop("Quiosque", Vector3(314, 0.15, z), PI / 2, 1.3, 1.1)
	for z in range(-436, -312, 12): c.prop("Esplanada", Vector3(190 + z % 5, 0.15, z), z, 0.9)
