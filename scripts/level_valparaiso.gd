class_name LevelValparaiso
## Valparaiso, from the top down, the way the stair races go: Avenida Alemania with the whole bay below, back and forth across the painted hills,
## past the lookouts and the funicular, and out onto the flat by the port. The map is folded to fit it in.

const NAME := "VALPARAISO"
const FOLK := {"BARISTA": 4, "GOTH": 3, "NANA": 3, "HIPPIE": 3, "EXECUTIVE": 1, "COWBOY": 0}
const PLACE := "VALPARAISO, CL"
const FACTS := "3.0 KM, MOSTLY DOWN, 18%"
const TERRAIN := "HILLY"
const FLAVOR := ["FORTY-TWO HILLS. YOU START", "ON TOP OF ONE. IT'S ALL", "DOWNHILL TO THE PORT, AND", "SO IS EVERYBODY ELSE."]
const LATLON := Vector2(-33.05, -71.62)
const MOOD := 21
const VIEW := 520.0
const LIT := 2000.0
const ROADS := {"URRIOLA": "setts", "ALMTE MONTT": "setts", "LAUTARO ROSAS": "setts"}
const TREES := ["Buganvilla", "Palmera", "Buganvilla"]
const BUS := {"ad_0": "ad_62"}
const CARS := {"Bus": "Trole", "Robotaxi": "Colectivo"}
const ART := {
	"upper": {"plan": ["f_plan", "f_plan", "f_alegre"], "alegre": ["f_alegre", "f_alegre", "f_lata2"], "cerro": ["f_lata", "f_lata2", "f_lata", "f_alegre"]},
	"shop": {"plan": ["s_vap1", "s_vap2", "s_vap5", "s_vap6", "s_lobby"], "alegre": ["s_vap2", "s_vap4", "s_vap3", "s_vap6"], "cerro": ["s_vap3", "s_vap5", "s_vap4", "s_vap1"]},
	"floors": {"plan": [3, 6], "alegre": [1, 3], "cerro": [1, 3]},
	"tint": {"f_lata": ["f08a78", "f8cc58", "68b8c8", "e87aa0", "88c888", "a890d8", "f0a050", "f4f0e4", "5890d0"], "f_lata2": ["f8d868", "e86a58", "58a8a0", "f4a8c0", "a8d8e8", "f0ece0", "d88848"],
		"f_alegre": ["a8c8e8", "f4e0a0", "f0b8a8", "c8e0b8", "f8f4ec", "c8b0dc"], "f_plan": ["ffffff", "f0e0c0", "d0dce8", "f0d0c0"]},
	"front": {"f_lata": ["Estendal", "Balcon"], "f_lata2": ["Balcon", "Estendal"], "f_alegre": ["Balcon"]}, "top": {"f_lata": ["LataRoof"], "f_lata2": ["LataRoof"], "f_alegre": ["LataRoof"]},
	"narrow": ["cerro", "alegre"], "roof": "tinroof",
	"signs": [132, 137], "ads": [62, 63], "murals": [75, 77], "neon": ["plan"], "painted": ["cerro", "alegre", "plan"], "towers": 60.0, "grime": 0.08, "boards": ["plan"],
	"paint": {"cerro": [0.2, 0.32, 0.2, 0.03, 0.0], "alegre": [0.16, 0.22, 0.1, 0.03, 0.0], "plan": [0.1, 0.25, 0.05, 0.08, 0.12]}, "edge": "cerro"}

const NS := [["URRIOLA", -380.0, -400.0, 290.0, 8.0], ["CUMMING", -210.0, -400.0, 290.0, 8.0], ["ALMTE MONTT", -40.0, -400.0, 290.0, 8.0], ["ECUADOR", 130.0, -400.0, 290.0, 8.0], ["FERRARI", 300.0, -400.0, 290.0, 8.0], ["FRANCIA", 470.0, -400.0, 290.0, 8.0]]
const EW := [["ERRAZURIZ", -400.0, -380.0, 470.0, 8.0], ["ESMERALDA", -270.0, -380.0, 470.0, 8.0], ["LAUTARO ROSAS", -130.0, -380.0, 470.0, 8.0], ["TEMPLEMAN", 10.0, -380.0, 470.0, 8.0],
	["YUGOSLAVO", 150.0, -380.0, 470.0, 8.0], ["ALEMANIA", 290.0, -380.0, 470.0, 8.0]]
const HILLS := [[[-380.0, 2.0], [-210.0, 12.0], [-40.0, 0.0], [130.0, 12.0], [300.0, 3.0], [470.0, 8.0]],
	[[-400.0, 0.0], [-270.0, 1.5], [-130.0, 14.0], [10.0, 28.0], [150.0, 40.0], [290.0, 52.0]], [[-400.0, 0.0], [-270.0, 0.2], [-130.0, 1.0], [290.0, 1.0]]]

const ROUTE := [Vector2(450, 290), Vector2(130, 290), Vector2(130, 150), Vector2(-210, 150), Vector2(-210, 10), Vector2(130, 10), Vector2(130, -130), Vector2(-380, -130), Vector2(-380, -270), Vector2(-40, -270), Vector2(-40, -400), Vector2(430, -400)]
const LEG_NAMES := ["AVENIDA ALEMANIA", "AVENIDA ECUADOR", "PASEO YUGOSLAVO", "CUMMING", "TEMPLEMAN", "AVENIDA ECUADOR", "LAUTARO ROSAS", "URRIOLA", "ESMERALDA", "ALMIRANTE MONTT", "ERRAZURIZ"]
const LEG_SIGNS := [188, 193, 190, 191, 192, 193, 194, 195, 196, 197, 198]
const LEG_HALF := [8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 45.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "cerro", "0,0": "plan", "1,0": "plan", "2,0": ["plaza", ""], "3,0": "plan", "4,0": "plan", "0,1": "plan", "1,1": ["alegre", "ESW"], "2,1": "plan", "3,1": "plan", "4,1": "plan",
	"0,2": "alegre", "1,2": ["alegre", "ESW"], "2,2": ["alegre", "ESW"], "1,3": ["cerro", "ESW"], "2,3": ["cerro", "ESW"], "1,4": ["cerro", "ESW"], "0,3": ["park", ""], "N": [[-900.0, 900.0, "plaza", ""]], "E": [[-500.0, -100.0, "plan", "W"], [-100.0, 400.0, "cerro", "W"]],
	"W": [[-500.0, -200.0, "plan", "E"], [-200.0, 400.0, "cerro", "E"]]}, {"N": 14.0})


static func dress(c: City) -> void:
	c.edges({"N": 14.0})
	_port(c)
	_funicular(c)
	_hills(c)
	c._landmark("Cerros", Vector3(45, 34, 740), Vector2.ZERO, 1.0, PI)
	c.backdrop(Rect2(-440, 362, 970, 40), ["f_lata", "f_lata2", "f_alegre"], 8, 15, 30.0)
	c.backdrop(Rect2(-690, -390, 240, 760), ["f_lata", "f_plan", "f_lata2"], 8, 22, 40.0)
	c.backdrop(Rect2(540, -390, 240, 760), ["f_lata", "f_plan", "f_lata2"], 8, 22, 40.0)


static func _port(c: City) -> void:
	c.sea(Rect2(-1500, -1522, 3000, 1100))
	c.quay(Vector2(-442, -422), Vector2(70, -422), Vector2.UP, "gg_rail#e8d8a0")
	c.box(Rect2(-900, -422, 458, 62), -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")
	c.box(Rect2(532, -422, 420, 62), -4.6, 4.7, "ashlar", Vector2(8, 4), "asphalt")
	c.box(Rect2(70, -468, 580, 46), -4.6, 4.7, "curb", Vector2(8, 4), "asphalt")                         # the working end of it
	for k in 4: c._landmark("PortCrane" if k % 2 else "PortCrane2", Vector3(140 + k * 128, 0.1, -455), Vector2.ZERO)
	for k in 13:
		if k % 3 != 1: c.prop("Containers", Vector3(92 + k * 42, 0.1, -431), 0.0, 0.0, 1.0)
	c._landmark("CargoShip", Vector3(250, -4, -486), Vector2.ZERO, 1.0, PI / 2)
	c._landmark("CargoShip", Vector3(-420, -4, -900), Vector2.ZERO, 1.4, 0.4)
	c.glide("Lancha", Vector3(-380, -4, -440), Vector3(-90, -4, -470), 40.0, 2.0, true)
	c.glide("Lancha", Vector3(-40, -4, -500), Vector3(-330, -4, -580), 52.0, 2.0, true)
	c.glide("Lancha", Vector3(30, -4, -446), Vector3(-60, -4, -640), 38.0, 4.0, true)
	c.prop("SeaLions", Vector3(-20, -4.1, -434), 0.4, 0.0, 1.2)
	for x in range(-430, 60, 23): c.prop("Palmera", Vector3(x, 0.15, -416), x, 0.4, 1.1)
	c._landmark("RelojTurri", Vector3(42, 0.15, -334), Vector2(42, 32), 1.0, -PI / 2)
	for k in 27: c.prop("Buganvilla" if k % 3 else "Palmera", Vector3(-24 + k % 9 * 17, 0.15, [-384, -372, -285][k / 9]), k, 0.4, 1.2)
	for k in 6: c.prop("Lancha", Vector3(8 + k * 19, 0.55, -297), 0.4 + k * 0.3, 1.9, 0.8)              # up on blocks for a coat of paint


## The funicular, from the flat up to the painted hill: two cars on a trestle, one up when the other is down.
static func _funicular(c: City) -> void:
	var r := c.block_at(1, 1)
	c.front_gap(r, "N", -142.0, -108.0, "plan")
	var a := Vector3(-125, CityMap.hill(Vector2(-125, -246)) + 2.2, -244)
	var b := Vector3(-125, a.y + 17.0, -198)
	c._landmark("AscensorBase", Vector3(-125, 0.15, -252), Vector2(12, 8), 1.0, PI)
	c._landmark("AscensorTop", Vector3(-125, b.y - CityMap.hill(Vector2(-125, -193)) + 0.2, -193), Vector2(17, 9), 1.0, PI)
	for x in [-3.0, -1.2, 1.2, 3.0]: c.beam(a + Vector3(x, 0, 0), b + Vector3(x, 0, 0), 0.22, "metal")
	for k in 9:
		var p := a.lerp(b, k / 8.0)
		var g := CityMap.hill(Vector2(p.x, p.z))
		for x in [-3.4, 3.4]: c.beam(Vector3(p.x + x, g - 0.5, p.z), Vector3(p.x + x, p.y - 0.1, p.z), 0.3, "bark#c8a078")
		c.beam(Vector3(p.x - 3.6, p.y - 0.25, p.z), Vector3(p.x + 3.6, p.y - 0.25, p.z), 0.3, "bark#c8a078")
	var car := Vector3(0, 0.1, 5.0)
	c.glide("AscensorCar", a + car + Vector3(-2.1, 2.3, 0), b - car + Vector3(-2.1, -0.8, 0), 17.0, 5.0)
	c.glide("AscensorCar", b - car + Vector3(2.1, -0.8, 0), a + car + Vector3(2.1, 2.3, 0), 17.0, 5.0)


static func _hills(c: City) -> void:
	for s in [[1, 2, -150.0], [1, 3, -90.0], [2, 3, 60.0], [1, 4, -120.0]]:                      # painted stairs, up to a lookout with nowhere to go but back
		c.front_gap(c.block_at(s[0], s[1]), "N", s[2] - 8.0, s[2] + 8.0, "alegre" if s[1] == 2 else "cerro")
		var z: float = EW[s[1]][1] + 13.0
		c._landmark("PaintedStairs", Vector3(s[2], 0.15, z), Vector2.ZERO, 1.0, PI)
		c.map.add_rect(Rect2(s[2] - 6.0, z, 12.0, 21.0))
	c.front_gap(c.block_at(2, 2), "N", 20.0, 62.0, "alegre")
	c._landmark("Palacio", Vector3(41, 0.15, -102), Vector2(28, 18), 1.0, PI)
	c._landmark("Iglesia", Vector3(-296, 0.15, 62), Vector2.ZERO, 1.0, PI / 2)                   # among the trees at the bend
	c.map.add_rect(Rect2(-304, 55, 34, 14))
	for k in 60:
		var p := Vector2(c.rng.randf_range(-366, -226), c.rng.randf_range(26, 134))
		if absf(p.y - 62.0) > 13.0 or p.x < -315.0: c.prop("Palmera" if k % 3 else "Buganvilla", Vector3(p.x, 0.15, p.y), k, 0.4, c.rng.randf_range(0.9, 1.3))
	for s: Array in EW.slice(2):
		c.avenue("Poste", Vector2(-360, s[1] - 10.4), Vector2(450, s[1] - 10.4), 30.0, 0.2, 1.0, PI / 2)
	for s: Array in NS: c.avenue("Poste", Vector2(s[1] + 10.4, -106), Vector2(s[1] + 10.4, 266), 30.0, 0.2, 1.0, 0.0)
	for k in 26:                                                         # asleep against a wall, wherever the sun is
		var s: Array = EW[1 + k % 5]
		var p := Vector2(c.rng.randf_range(-350, 450), s[1] + (11.7 if k % 2 else -11.7))
		if not CityMap.on_road(p): c.prop("DogNap", Vector3(p.x, 0.15, p.y), c.rng.randf() * TAU, 0.0, c.rng.randf_range(0.9, 1.2))
