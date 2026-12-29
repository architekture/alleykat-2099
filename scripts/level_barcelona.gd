class_name LevelBarcelona
## Barcelona at golden hour: the beach, La Rambla, Gaudi on Passeig de Gracia, Diagonal, under the Arc de Triomf, and a cathedral that is nearly done.

const NAME := "BARCELONA"
const FOLK := {"TOURIST": 5, "JOGGER": 4, "DJ": 3, "SHOPPER": 3, "COWBOY": 0}
const PLACE := "BARCELONA, ES"
const FACTS := "2.8 KM, FLAT, SANDY"
const FLAVOR := ["DINNER IS AT ELEVEN. THE", "RACE IS NOW. THE CHURCH", "WILL BE FINISHED SOON,", "SAYS EVERYONE, SINCE 1882."]
const LATLON := Vector2(41.39, 2.17)
const MOOD := 6
const VIEW := 520.0
const LIT := 2000.0
const PAVE := "panot"
const ROADS := {"MALL": "ramblapave"}
const TREES := ["Oak", "Palm", "Oak"]
const BUS := {"bus_side": "bus_side_bcn", "bus_front": "bus_front_bcn", "ad_0": "ad_10"}
const ART := {
	"upper": {"eixample": ["f_eixample", "f_eixample", "f_moderna"], "gotic": ["f_gotic", "f_gotic", "f_eixample"], "born": ["f_gotic", "f_moderna", "f_eixample"], "beach": ["f_eixample", "f_condo", "f_gotic"]},
	"shop": {"eixample": ["s_bcn3", "s_bcn5", "s_bcn1", "s_bcn3"], "gotic": ["s_bcn4", "s_bcn1", "s_bcn2", "s_bcn6"], "born": ["s_bcn6", "s_bcn4", "s_bcn2", "s_bcn5"], "beach": ["s_bcn2", "s_bcn1", "s_bcn5"]},
	"floors": {"eixample": [5, 5], "gotic": [3, 4], "born": [3, 5], "beach": [3, 6]},
	"tint": {"f_eixample": ["ffffff", "ffe0c0", "f0d0c8", "fff0c8", "e0d8d0"], "f_gotic": ["ffffff", "f0d8b8", "e8c8a8"]},
	"chamfer": ["eixample"], "roof": "tileroof",
	"signs": [42, 47], "ads": [10, 11], "murals": [18, 20], "neon": ["gotic", "born"], "painted": ["gotic", "born"], "towers": 60.0, "grime": 0.09, "boards": ["eixample", "beach", "born"],
	"paint": {"gotic": [0.24, 0.36, 0.1, 0.05, 0.0], "born": [0.24, 0.36, 0.12, 0.06, 0.1], "eixample": [0.08, 0.14, 0.0, 0.05, 0.0], "beach": [0.12, 0.22, 0.1, 0.08, 0.18]}}

const NS := [["PARALLEL", -430.0, -440.0, 300.0, 8.0], ["MALL", -250.0, -440.0, 300.0, 7.0], ["PASSEIG DE GRACIA", -70.0, -440.0, 300.0, 8.0],
	["PASSEIG SANT JOAN", 120.0, -440.0, 300.0, 8.0], ["MARINA", 320.0, -440.0, 300.0, 8.0]]
const EW := [["DIAGONAL", -440.0, -430.0, 320.0, 8.0], ["MALLORCA", -290.0, -430.0, 320.0, 8.0], ["GRAN VIA", -140.0, -430.0, 320.0, 8.0],
	["PRINCESA", 10.0, -430.0, 320.0, 8.0], ["COLOM", 160.0, -430.0, 320.0, 8.0], ["PASSEIG MARITIM", 300.0, -430.0, 320.0, 8.0]]
const HILLS := []

const ROUTE := [Vector2(290, 300), Vector2(-250, 300), Vector2(-250, -140), Vector2(-70, -140), Vector2(-70, -440), Vector2(120, -440), Vector2(120, 10),
	Vector2(320, 10), Vector2(320, -290), Vector2(165, -290)]
const LEG_NAMES := ["PASSEIG MARITIM", "LA RAMBLA", "GRAN VIA", "PASSEIG DE GRACIA", "AV DIAGONAL", "PASSEIG SANT JOAN", "CARRER PRINCESA", "CARRER MARINA", "CARRER MALLORCA"]
const LEG_SIGNS := [45, 46, 47, 48, 49, 50, 51, 52, 80]
const LEG_HALF := [8.0, 7.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := []
const PATHS := []
const RUNOUT := 130.0
const RAIL_X := -INF
const BRIDGE := -1

static var BLOCKS := CityMap.grid(NS, EW, {"*": "gotic", "0,0": "eixample", "1,0": "eixample", "2,0": ["eixample", "NE"], "3,0": ["park", ""], "0,1": "eixample", "1,1": ["eixample", "NSW"], "2,1": "eixample", "3,1": "eixample",
	"0,2": ["gotic", "NSW"], "2,2": ["park", ""], "3,2": ["park", ""], "2,3": "born", "3,3": "born", "2,4": "born", "3,4": "born", "1,4": ["plaza", ""],
	"S": [[-900.0, 900.0, "plaza", ""]], "N": "eixample", "W": "born", "E": [[-448.0, -148.0, "eixample", "W"], [-148.0, 400.0, "born", "W"]]}, {"S": 10.0})


static func dress(c: City) -> void:
	c.edges({"S": 10.0})
	_beach(c)
	_rambla(c)
	_gaudi(c)
	c._landmark("ArcTriomf", Vector3(120, 0, -66), Vector2.ZERO)
	for s in [-1.0, 1.0]: c.map.add_rect(Rect2(120 + s * 15.8 - 3.2, -70, 6.4, 8))
	for x in [96.0, 144.0]: c.avenue("Palm", Vector2(x, -126), Vector2(x, -4), 13.0, 0.35, 1.1)
	for k in 44:
		var p := Vector2(c.rng.randf_range(-54, 304), c.rng.randf_range(-126, -4))
		if absf(p.x - 120) > 34: c.prop("Oak" if k % 3 else "Palm", Vector3(p.x, 0.15, p.y), k, 0.5, c.rng.randf_range(1.0, 1.6))
	c._landmark("Glories", Vector3(480, 0, -70), Vector2.ZERO)
	c._landmark("Tibidabo", Vector3(-60, 0, -960), Vector2.ZERO)
	c.backdrop(Rect2(-800, -640, 300, 940), ["f_eixample", "f_gotic", "f_moderna"], 16, 30)
	c.backdrop(Rect2(-490, -740, 900, 230), ["f_eixample", "f_moderna"], 18, 30)
	c.backdrop(Rect2(520, -640, 200, 920), ["f_eixample", "f_condo", "f_glass"], 14, 60)


static func _beach(c: City) -> void:
	c.sea(Rect2(-560, 318, 1300, 62), -0.6, "beach", 8.0)
	c.sea(Rect2(-1400, 380, 2800, 1100), -0.9)
	c.quay(Vector2(-492, 318), Vector2(392, 318), Vector2.DOWN, "gg_rail#d8d4cc", "ashlar", -1.0)
	for x in range(-420, 390, 19): c.prop("Palm", Vector3(x, 0.15, 314.6), x, 0.3, 1.1)
	for k in 90: c.prop("Parasol", Vector3(c.rng.randf_range(-400, 400), -0.6, c.rng.randf_range(324, 368)), c.rng.randf() * TAU, 0.0)
	for x in [-330, -120, 200, 330]: c._landmark("Chiringuito", Vector3(x, -0.6, 326), Vector2.ZERO, 1.2, PI)
	c._landmark("GoldFish", Vector3(60, 0, 348), Vector2.ZERO)
	c.box(Rect2(-660, 330, 150, 150), -3, 3.4, "ashlar", Vector2(8, 4), "panot")
	c._landmark("SailHotel", Vector3(-580, 0.4, 400), Vector2.ZERO, 1.2, 0.35)
	for k in 9: c.glide("Sailboat", Vector3(-380 + k * 90, -1.2, 450 + (k * 53) % 160), Vector3(-300 + k * 90, -1.2, 520 + (k * 71) % 200), 60.0 + k * 5, 1.0, true)


static func _rambla(c: City) -> void:
	c._landmark("Columbus", Vector3(-214, 0.15, 230), Vector2.ZERO)
	c.map.add_circle(Vector2(-214, 230), 9.4)
	for p in [Vector2(-180, 190), Vector2(-150, 210), Vector2(-120, 190), Vector2(-180, 270), Vector2(-150, 250), Vector2(-120, 270), Vector2(-95, 230)]: c.prop("Palm", Vector3(p.x, 0.15, p.y), p.x, 0.4, 1.3)
	for s in [-1.0, 1.0]: c.avenue("Oak", Vector2(-250 + s * 8.4, 280), Vector2(-250 + s * 8.4, -126), 14.0, 0.35, 1.1)
	c.front_gap(c.block_at(0, 2), "E", -76, -56, "gotic")
	c._landmark("Boqueria", Vector3(-262.6, 0.15, -66), Vector2.ZERO, 1.0, PI / 2)
	c.map.add_rect(Rect2(-280, -76, 17.6, 20))
	for z in [120, 90, 55, 34, -30, -100]: for s in [-1, 1]: c.prop("Parasol", Vector3(-250 + s * 10.2, 0.15, z), z, 0.3)


static func _gaudi(c: City) -> void:
	c.front_gap(c.block_at(1, 1), "E", -224, -206, "eixample")
	c._landmark("Batllo", Vector3(-82.2, 0.15, -215), Vector2.ZERO, 1.0, PI / 2)
	c.map.add_rect(Rect2(-99, -223.5, 16.4, 17))
	var b := c.block_at(2, 0)
	c._landmark("Pedrera", Vector3(-39, 0.15, -321), Vector2(37, 37))
	c._frontage(b.grow(-City.WALK), "W", b.position.y + 20.5, -341, 16.0, "born")
	c._frontage(b.grow(-City.WALK), "S", -19, b.end.x - 20.5, 16.0, "born")
	c._landmark("Sagrada", Vector3(220, 0.15, -326), Vector2.ZERO)
	c.map.add_rect(Rect2(196, -386, 48, 80))
	for x in range(136, 310, 17):
		for z in [-305, -426]:
			if absf(x - 220) > 26: c.prop("Oak", Vector3(x, 0.15, z), x, 0.45, 1.2)
