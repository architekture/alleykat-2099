class_name LevelAustin
## Austin: UT campus, the Drag, the Capitol, Congress, 6th Street, under I-35, East 6th, Pedernales.

const NAME := "AUSTIN"
const CLIMATE := "hot"
const FOLK := {"STARTUP GUY": 4, "COWBOY": 3, "DJ": 3, "TACO DAD": 3, "COMMUTER": 1}
const PLACE := "AUSTIN, TX"
const FACTS := "3.0 KM, DEAD FLAT"
const FLAVOR := ["THE RENT IS A RUMOR. THE", "BUSES ARE REAL. START AT", "UT, BOMB CONGRESS, DON'T", "STOP UNTIL PEDERNALES."]
const LATLON := Vector2(30.27, -97.74)      # where the star goes on the menu globe
const MOOD := 0               # 0 purple dusk, 1 desert sunset, 2 fog rolling in
const VIEW := 420.0           # how far away buildings are drawn
const TREES := ["Oak"]
const WEDGE := true
const BUS := {}
const ART := {
	"upper": {"downtown": ["f_glass", "f_glass2", "f_office", "f_brick"], "drag": ["f_brick", "f_lime", "f_east"], "sixth": ["f_brick", "f_lime"], "east": ["f_east", "f_metal", "f_brick"], "campus": ["f_lime"]},
	"shop": {"downtown": ["s_lobby", "s_lobby", "s_drag2"], "drag": ["s_drag1", "s_drag2", "s_bar2"], "sixth": ["s_bar1", "s_bar2", "s_drag1"], "east": ["s_east1", "s_east2", "s_ware"], "campus": ["s_campus"]},
	"floors": {"downtown": [3, 11], "drag": [1, 3], "sixth": [1, 2], "east": [0, 1], "campus": [2, 3]},
	"signs": [0, 11], "murals": [0, 2], "neon": ["sixth", "drag"], "painted": ["east"], "towers": 120.0, "grime": 0.09, "gable": ["drag", "sixth", "east"],
	"paint": {"sixth": [0.16, 0.32, 0.18, 0.06, 0.16], "drag": [0.14, 0.3, 0.14, 0.08, 0.16], "east": [0.18, 0.34, 0.0, 0.08, 0.12], "downtown": [0.06, 0.16, 0.06, 0.08, 0.22]}}

# name, position on the cross axis, start, end, half width (, where cars turn back)
const NS := [["MALL", 0.0, -1290.0, -1180.0, 7.0], ["GUADALUPE", -130.0, -1180.0, 260.0, 8.0], ["CONGRESS", 0.0, -420.0, 500.0, 10.0, 260.0],
	["TRINITY", 220.0, -1180.0, 260.0, 8.0], ["IH-35", 440.0, -420.0, 260.0, 13.0], ["COMAL", 620.0, -210.0, 260.0, 8.0],
	["CHICON", 820.0, -210.0, 260.0, 8.0], ["PEDERNALES", 1040.0, -210.0, 260.0, 8.0]]
const EW := [["21ST", -1180.0, -130.0, 220.0, 8.0], ["MLK", -780.0, -130.0, 220.0, 8.0], ["11TH", -420.0, -130.0, 440.0, 8.0],
	["8TH", -210.0, -130.0, 1040.0, 8.0], ["6TH", 0.0, -130.0, 1040.0, 8.0], ["4TH", 130.0, -130.0, 1040.0, 8.0], ["CESAR CHAVEZ", 260.0, -130.0, 1040.0, 8.0]]

# start, then every turn, then the finish
const ROUTE := [Vector2(0, -1278), Vector2(0, -1180), Vector2(-130, -1180), Vector2(-130, -420), Vector2(0, -420), Vector2(0, 0),
	Vector2(820, 0), Vector2(820, 130), Vector2(1040, 130), Vector2(1040, -165)]
const LEG_NAMES := ["THE MALL", "21ST ST", "THE DRAG", "11TH ST", "CONGRESS AVE", "E 6TH ST", "CHICON", "E 4TH ST", "PEDERNALES"]
const LEG_SIGNS := [-1, 7, 0, 6, 1, 2, 3, 4, 5]
const LEG_HALF := [7.0, 8.0, 8.0, 8.0, 10.0, 8.0, 8.0, 8.0, 8.0]
const KEEP_CLEAR := [Vector2(-122, -202), Vector2(10, 8)]   # block corners whose centre holds a landmark tower
const PATHS := [Rect2(-7, -497, 14, 69)]                   # laid flush into the lawn
const RUNOUT := 36.0
const RAIL_X := -INF          # no off-grid road here
const HILLS := []             # flat town
const BRIDGE := -1

# x0, x1, z0, z1, zone, sides that get buildings
const BLOCKS := [
	[-122, 212, -1172, -788, "campus", "NESW"], [-122, 212, -772, -428, "capitol", ""],
	[-122, -10, -412, -218, "downtown", "NESW"], [10, 212, -412, -218, "downtown", "NESW"], [228, 427, -412, -218, "downtown", "NESW"],
	[-122, -10, -202, -8, "downtown", "NESW"], [10, 212, -202, -8, "downtown", "NESW"], [228, 427, -202, -8, "downtown", "NESW"],
	[-122, -10, 8, 122, "downtown", "NESW"], [10, 212, 8, 122, "downtown", "NESW"], [228, 427, 8, 122, "downtown", "NESW"],
	[-122, -10, 138, 252, "downtown", "NESW"], [10, 212, 138, 252, "downtown", "NESW"], [228, 427, 138, 252, "downtown", "NESW"],
	[453, 612, -202, -8, "east", "NESW"], [628, 812, -202, -8, "east", "NESW"], [828, 1032, -202, -8, "east", "NESW"],
	[453, 612, 8, 122, "east", "NESW"], [628, 812, 8, 122, "east", "NESW"], [828, 1032, 8, 122, "east", "NESW"],
	[453, 612, 138, 252, "east", "NESW"], [628, 812, 138, 252, "east", "NESW"], [828, 1032, 138, 252, "east", "NESW"],
	[-138, -7, -1290, -1188, "campus", "ES"], [7, 228, -1290, -1188, "campus", "SW"], [-70, 70, -1390, -1290, "tower", ""],
	[-200, -138, -1290, -772, "drag", "E"], [-200, -138, -772, 300, "downtown", "E"],
	[228, 290, -1290, -490, "campus", "W"], [228, 520, -490, -428, "downtown", "S"], [453, 515, -428, -280, "east", "W"],
	[453, 1110, -280, -218, "east", "S"], [1048, 1110, -218, 330, "east", "W"], [427, 1048, 268, 330, "east", "N"],
	[-138, -10, 268, 284, "park", ""], [10, 427, 268, 284, "park", ""], [-138, 427, 500, 560, "downtown", "N"]]


static func dress(c: City) -> void:
	_landmarks(c)
	_river(c)
	c.highway(440.0, -440.0, 780.0)
	_street_food(c)
	_boundaries(c)
	for r in [Rect2(-210, -1400, 139.5, 109.5), Rect2(70.5, -1400, 230, 109.5), Rect2(-75, -1400, 150, 9.5), Rect2(520.5, -500, 9.5, 72.5), Rect2(515.5, -427.5, 9.5, 147), Rect2(515.5, -290, 610, 9.5), Rect2(-210, 300.5, 82, 9.5), Rect2(-137.5, 285.5, 9.5, 24), Rect2(-210, -1300, 9.5, 1610), Rect2(416.5, 285.5, 10, 54), Rect2(416.5, 330.5, 700, 9.5), Rect2(1110.5, -290, 9.5, 630)]: c.map.add_rect(r)      # behind the last buildings


static func _landmarks(c: City) -> void:
	c._landmark("Capitol", Vector3(0, 0.15, -520), Vector2(94, 46))
	c._landmark("CampusTower", Vector3(0, 0.15, -1325), Vector2(66, 44))
	c._landmark("OwlTower", Vector3(-62, 0.15, -105), Vector2(34, 34))
	c._landmark("StackTower", Vector3(110, 0.15, 65), Vector2(30, 30), 1.1)
	c._slab(PATHS[0], 0.15, "brickpath", 8.0)
	for z in range(-760, -440, 18):                                      # capitol lawn + campus oaks
		for x in [-108, -84, -58, 58, 84, 108, 150, 190]:
			if c.rng.randf() < 0.75: c.prop("Oak", Vector3(x + c.rng.randf_range(-4, 4), 0.15, z + c.rng.randf_range(-4, 4)), c.rng.randf() * TAU, 0.5, c.rng.randf_range(0.9, 1.4))
	for z in range(-1130, -820, 22):
		for x in range(-80, 190, 26):
			if c.rng.randf() < 0.6: c.prop("Oak", Vector3(x, 0.15, z), c.rng.randf() * TAU, 0.5, c.rng.randf_range(0.9, 1.5))
	for z in range(-1282, -1195, 14):
		for s in [-1, 1]: c.prop("Oak", Vector3(s * 10.5, 0.15, z), c.rng.randf() * TAU, 0.45, 0.95)
	for p in [Vector3(-14, 0.15, -224), Vector3(446 + 12, 0.15, -14), Vector3(832, 0.15, 118), Vector3(-126 + 8, 0.15, -794), Vector3(1052, 0.15, -30)]:
		c.prop("MoonTower", p, 0, 0.6)


static func _river(c: City) -> void:
	c._slab(Rect2(-420, 284, 1000, 216), -5.0, "water", 40.0, 40.0)
	c._wall(Vector3(-420, -5, 284), Vector3(500, -5, 284), 5.0, "curb", Vector2(8, 5), 20.0)
	for x in [-10.0, 10.0]:                                              # Congress bridge: rails, fascia, arches
		var s := signf(x)
		var o: float = x + s * 1.5
		c.map.add_rect(Rect2(minf(o, o + s), 268, 1.0, 232))
		c.box(Rect2(minf(x, o), 284, 1.5, 216), -1.2, 1.35, "curb", Vector2(8, 1.35), "sidewalk")
		c.box(Rect2(minf(o, o + s * 0.3), 284, 0.3, 216), 0.1, 1.1, "column", Vector2(4, 1.1), "curb")
		for i in 6:
			var z0 := 284.0 + i * 36.0
			c.box(Rect2(minf(x, x - s * 3), z0 + 16.5, 3, 3), -5, 4, "curb", Vector2(4, 4), "")
	for r in [Rect2(-138, 283, 128, 2), Rect2(11.5, 283, 416, 2), Rect2(-12, 496, 24, 2)]:
		c.map.add_rect(r)
	for i in 9: c.prop("Barrier", Vector3(-10 + i * 2.5, 0, 495))
	for x in range(-130, 425, 13):
		if absf(x) > 16: c.prop("Oak", Vector3(x, 0.15, 278), c.rng.randf() * TAU, 0.5, c.rng.randf_range(0.8, 1.2))
	var bats := CPUParticles3D.new()                                     # the bridge's evening residents
	bats.amount = 160
	bats.lifetime = 9.0
	bats.preprocess = 9.0
	bats.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	bats.emission_box_extents = Vector3(10, 1, 14)
	bats.direction = Vector3(0.7, 0.5, -0.45)
	bats.spread = 16.0
	bats.gravity = Vector3.ZERO
	bats.initial_velocity_min = 9.0
	bats.initial_velocity_max = 16.0
	bats.position = Vector3(-10, -2, 300)
	var q := QuadMesh.new()
	q.size = Vector2(1.5, 0.75)
	var bm := StandardMaterial3D.new()
	bm.albedo_texture = load("res://assets/textures/bat.png")
	bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	bm.disable_fog = true
	q.material = bm
	bats.mesh = q
	c.add_child(bats)


static func _street_food(c: City) -> void:
	for p in [[Vector3(480, 0.15, 11), PI / 2], [Vector3(700, 0.15, -11), -PI / 2], [Vector3(905, 0.15, 119), -PI / 2], [Vector3(1029.4, 0.15, 60), PI], [Vector3(-119.5, 0.15, -900), 0.0]]:
		c.prop("FoodTruck", p[0], p[1])
		var ew := absf(absf(p[1]) - PI / 2) < 0.1
		c.map.add_rect(Rect2(p[0].x - (2.6 if ew else 1.2), p[0].z - (1.2 if ew else 2.6), 5.2 if ew else 2.4, 2.4 if ew else 5.2))
	for p in [Vector3(640, 0.15, 10.4), Vector3(770, 0.15, -10.4), Vector3(960, 0.15, 140.4), Vector3(300, 0.15, 10.4)]:
		c.prop("Dumpster", p, 0, 1.0)


static func _boundaries(c: City) -> void:
	for r in [Rect2(-260, -1400, 60, 1980), Rect2(1066, -300, 60, 640), Rect2(-200, -1400, 500, 60), Rect2(250, -1400, 60, 915), Rect2(-60, -1300, 27, 10), Rect2(33, -1300, 27, 10),
			Rect2(255, -520, 270, 62), Rect2(480, -430, 40, 180), Rect2(480, -300, 640, 50), Rect2(420, 300, 700, 40), Rect2(-7, -1302, 14, 6)]:
		c.map.add_rect(r)
