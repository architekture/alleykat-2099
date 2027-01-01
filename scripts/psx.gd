class_name Psx
## Turns "<texture>" / "<texture>#rrggbb" material names from Blender into PS1-shaded materials.

const CUTOUT := ["lens", "lens_clean", "leaves", "paloverde", "frond", "patch", "bat", "cypress", "euc", "gg_rail", "gg_truss", "lattice", "geodesic", "bare", "fir", "fir_wet", "sakura", "tank", "jersey", "jersey_arm", "stripes", "jacaranda", "maple", "pinheiro", "washing", "ginkgo", "bamboo", "banyan", "buganvilla", "chaparral", "romepine", "bananaleaf", "flametree", "rustleaf", "papel", "fro_fuzz", "fro_fuzz_pale", "blood_splat", "blood_drip"]
const COATS := {"satin": [0.5, 0.0, 0.0], "oil": [0.9, 0.75, 0.0], "pearl": [0.7, 0.7, 0.5], "steel": [0.6, 0.0, 0.0, 1.0], "dusk": [0.55, 0.22, 0.12], "flake": [0.55, 0.0, 0.5, 0.6], "petrol": [0.55, 0.45, 0.0], "brass": [0.55, 0.0, 0.0], "tortoise": [0.35, 0.0, 0.0], "nacre": [0.5, 0.45, 0.0]}      # lacquered paint, raw metal and what glasses are made of, by how its texture begins: polish, film, flake and brushed, see psx.gdshaderinc
const CUTOUTS := ["spokes", "ring_", "cover_", "throw_", "carwheel", "mural_", "gable_", "tuft_", "checker_road"]      # every texture that begins like this
const DIRTY := {"f_": 1.0, "b_": 1.0, "s_": 0.8, "attic": 1.0, "zinc": 1.0, "roof": 1.0, "ashlar": 1.0, "mural": 0.7, "gable": 0.7, "throw": 0.7, "hoard": 0.7, "sidewalk": 0.6, "curb": 0.6,
	"meadow": 1.0, "cliff": 1.0, "andes": 1.0, "desert": 1.0, "rock": 1.0, "redearth": 1.0, "grass": 1.0, "sand": 1.0, "snow": 0.7}      # what stands still outside, by how its texture begins: how much of the city's grime it takes
const SPOTLESS := ["water", "prideflag"]      # what stands still and takes none
const PLAIN := ["noise", "metal", "headlight", "gg"]      # no picture on it to speak of
const OLD := ["castello", "catmex", "flinders", "sansiro", "toros", "redsteps", "arctriomf", "basilica", "catedral", "colonnade", "colpatria", "comercio", "empire", "garnier", "galleria", "gatestone", "gothic", "istiqlal", "moorstone", "notredame", "pkin", "sagrada", "santajusta", "schist", "tezontle", "unam", "nativity", "oldmain", "zamek", "pedrera", "chrysler", "theatre", "flatiron", "duomo", "casaazul", "bosco", "mosaic", "batllo", "terraces", "ferry", "beton", "mcg", "wisma", "narodowy", "fedsq", "towershaft", "tinroof", "millrust", "corten", "kccdome", "pompidou", "tileroof", "kawara", "granite"]      # landmarks and roofs, the same way: all of it
static var _mats := {}
static var _scenes := {}


## still: it stands outside and never moves, so whatever it is made of is dirty.
static func mat(id: String, tint := Color.WHITE, still := false) -> ShaderMaterial:
	var key := "%s %s %s" % [id, tint, still]            # not to_html: it cuts off above 1, and tints go higher
	if _mats.has(key):
		return _mats[key]
	var parts := id.split("#")
	var m := ShaderMaterial.new()
	var coat: Array = COATS.get(parts[0].get_slice("_", 0), [])
	m.shader = load("res://shaders/%s.gdshader" % ("shine" if coat or parts[0].begins_with("shine") else "psx"))
	if coat:
		m.set_shader_parameter("polish", coat[0])
		m.set_shader_parameter("film", coat[1])
		m.set_shader_parameter("flake", coat[2])
		if coat.size() > 3: m.set_shader_parameter("brushed", coat[3])
	var tex: Texture2D = load("res://assets/textures/%s.png" % parts[0])
	m.set_shader_parameter("tex", tex)
	m.set_shader_parameter("tex_far", tex)
	if ["mural", "gable", "blood", "checker", "hoard", "throw_"].any(func(k: String) -> bool: return parts[0].begins_with(k)): m.set_shader_parameter("pull", 0.003)      # painted on something
	var dirt := 1.0 if OLD.any(func(k: String) -> bool: return parts[0].begins_with(k)) else 0.0
	for k in DIRTY:
		if parts[0].begins_with(k): dirt = DIRTY[k]
	if still and dirt == 0.0 and parts[0] not in SPOTLESS: dirt = 1.0
	if dirt > 0.0:
		m.shader = load("res://shaders/dirty.gdshader")
		m.set_shader_parameter("plain", parts[0] in PLAIN)
		m.set_shader_parameter("grimemap", load("res://assets/textures/grimemap.png"))
		m.set_shader_parameter("dirty", dirt)
	m.set_shader_parameter("tint", tint * (Color(parts[1]) if parts.size() > 1 else Color.WHITE))
	if parts[0].begins_with("carpaint"): m.set_shader_parameter("painted", true)
	m.set_shader_parameter("cutout", parts[0] in CUTOUT or CUTOUTS.any(func(k: String) -> bool: return parts[0].begins_with(k)) or parts[0].get_slice("_", 0) in ["tank", "cut", "cargo", "run"] and "_" in parts[0])
	_mats[key] = m
	return m


## A rider's face with skin tinted and hair dyed. mask: what is what on it.
static func face(id: String, mask: String, tint: Color, dye: Color) -> ShaderMaterial:
	var key := "%s %s %s" % [id, tint, dye]
	if not _mats.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/face.gdshader")
		for k in ["tex", "tex_far"]: m.set_shader_parameter(k, load("res://assets/textures/%s.png" % id))
		m.set_shader_parameter("mask", load("res://assets/textures/%s.png" % mask))
		m.set_shader_parameter("tint", tint)
		m.set_shader_parameter("dye", dye)
		_mats[key] = m
	return _mats[key]


## The lights of a vehicle, see neon.gdshader.
static func neon(mi: MeshInstance3D) -> MeshInstance3D:
	for i in mi.mesh.get_surface_count():
		var id: String = mi.mesh.surface_get_material(i).resource_name
		if not id.begins_with("headlight#"): continue
		var key := "neon " + id
		if not _mats.has(key):
			_mats[key] = mat(id).duplicate()
			_mats[key].shader = load("res://shaders/neon.gdshader")
		mi.set_surface_override_material(i, _mats[key])
	mi.set_instance_shader_parameter("beat", randf())
	return mi


static func gate() -> ShaderMaterial:
	if not _mats.has("gate"):
		_mats.gate = ShaderMaterial.new()
		_mats.gate.shader = load("res://shaders/gate.gdshader")
	return _mats.gate


static func soft(shader: String, tint: Color) -> ShaderMaterial:
	var key := "%s %s" % [shader, tint]
	if not _mats.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % shader)
		m.set_shader_parameter("tex", load("res://assets/textures/soft.png"))
		m.set_shader_parameter("tint", tint)
		_mats[key] = m
	return _mats[key]


static func _load(model: String) -> void:
	var table := {}
	var root: Node = load("res://assets/models/%s.glb" % model).instantiate()
	for n in root.find_children("*", "MeshInstance3D", true, false):
		table[String(n.name)] = n.mesh
	root.free()
	_scenes[model] = table


static func has(model: String, object: String) -> bool:
	if not _scenes.has(model): _load(model)
	return _scenes[model].has(object)


static func mesh(model: String, object: String) -> Mesh:
	if not _scenes.has(model): _load(model)
	return _scenes[model][object]


## Fresh MeshInstance3D for one named object of a .glb. `swap` maps material name -> replacement, `tints` name -> Color.
static func part(model: String, object: String, swap := {}, tints := {}, still := false) -> MeshInstance3D:
	var shape := mesh(model, object)
	var mi := MeshInstance3D.new()
	mi.name = object
	mi.mesh = shape
	for i in shape.get_surface_count():
		var id: String = shape.surface_get_material(i).resource_name
		mi.set_surface_override_material(i, mat(swap.get(id, id), tints.get(id, Color.WHITE), still))
	return mi


## Which .glb holds a landmark or prop.
static func model_of(object: String) -> String:
	var here: String = CityMap.LEVELS[CityMap.LEVELS.find(CityMap.level.resource_path.get_file().trim_prefix("level_").trim_suffix(".gd"))]
	for m in ["landmarks"] + ([] if here == "austin" else [here]) + ["tucson", "sf"]:
		if not _scenes.has(m): _load(m)
		if _scenes[m].has(object): return m
	return ""


static func blob(size: Vector2, alpha := 0.7) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = size
	mi.mesh = q
	mi.material_override = soft("blob", Color(0, 0, 0.02, alpha))
	mi.position.y = 0.04
	return mi


## Skies and light for each city's MOOD. 0 to 2 are written out below and in sky.gdshader; the rest are data.
## low, mid, high = sky colours; land = far and near hills; peak = compass turn (0.25 = west), height, width, snow; sun = compass turn, height, size.
const MOODS := {
	0: {"far": 900.0}, 1: {"far": 900.0}, 2: {"far": 1500.0},
	3: {"far": 1200.0, "low": "f0a088", "mid": "6a5a94", "high": "141a3e", "land": ["5a5684", "2c2c54"], "hills": 0.030, "city": 0.55, "stars": 0.5, "clouds": 0.25, "fog": "7d7098", "begin": 60.0, "end": 800.0, "ambient": "a8a4d8", "light": "ffc8b0", "power": 0.75},      # snowy blue hour
	4: {"far": 1500.0, "low": "c4a49c", "mid": "5f7488", "high": "26364c", "land": ["6c7f8c", "2f4650"], "hills": 0.055, "peak": Vector4(0.36, 0.17, 0.16, 1.0), "city": 0.0, "stars": 0.0, "clouds": 0.8, "fog": "748490", "begin": 60.0, "end": 950.0, "ambient": "a0b0c0", "light": "ffe0cc", "power": 0.6},      # drizzle
	5: {"far": 1500.0, "low": "e0508c", "mid": "482070", "high": "080620", "land": ["3c1a58", "1c0c34"], "hills": 0.022, "peak": Vector4(0.30, 0.13, 0.15, 0.8), "city": 1.0, "stars": 0.6, "clouds": 0.1, "fog": "4c2058", "begin": 60.0, "end": 950.0, "ambient": "9c84d0", "light": "ff9cd0", "power": 0.55},      # neon night
	6: {"far": 1200.0, "low": "ffb060", "mid": "ec7068", "high": "54408c", "land": ["b06078", "643a5c"], "hills": 0.060, "city": 0.25, "stars": 0.1, "clouds": 0.15, "sun": Vector3(0.25, 0.14, 0.14), "fog": "d88068", "begin": 80.0, "end": 1100.0, "ambient": "c89ca4", "light": "ffc880", "power": 1.15},      # golden hour
	7: {"far": 1500.0, "low": "d8a88c", "mid": "77708a", "high": "30324c", "land": ["8c7c8c", "50485e"], "hills": 0.012, "city": 0.7, "stars": 0.0, "clouds": 0.9, "fog": "90828c", "begin": 45.0, "end": 750.0, "ambient": "aca4b8", "light": "ffd8b8", "power": 0.6},      # grey, wet, lit from below
	8: {"far": 1000.0, "low": "ffc090", "mid": "d8789a", "high": "4c3878", "land": ["b888a8", "7a5480"], "hills": 0.040, "alps": 1.0, "city": 0.45, "stars": 0.15, "clouds": 0.2, "sun": Vector3(0.25, 0.10, 0.12), "fog": "cc8c94", "begin": 55.0, "end": 720.0, "ambient": "c4a0b8", "light": "ffc8a0", "power": 0.95},      # haze, Alps behind it
	9: {"far": 1300.0, "low": "f8c880", "mid": "7a7ca0", "high": "2c4068", "land": ["4c6a6c", "24443c"], "hills": 0.115, "city": 0.35, "stars": 0.1, "clouds": 0.7, "fog": "7c8890", "begin": 70.0, "end": 950.0, "ambient": "a8b4c0", "light": "ffe0a8", "power": 0.9},      # green Andes, low cloud
	10: {"far": 1300.0, "low": "ffcf8c", "mid": "8c9cc0", "high": "2a4a84", "land": ["6a7a8a", "38485a"], "hills": 0.020, "city": 0.3, "stars": 0.0, "clouds": 0.75, "sun": Vector3(0.25, 0.10, 0.09), "fog": "a09ca0", "begin": 80.0, "end": 1100.0, "ambient": "b4b8d0", "light": "ffdcb0", "power": 0.95},      # all four seasons at once
	11: {"far": 1300.0, "low": "f08a4a", "mid": "6a4a6a", "high": "1c1c3c", "land": ["5a4454", "2c2434"], "hills": 0.010, "city": 0.9, "stars": 0.0, "clouds": 0.95, "fog": "6e525c", "begin": 45.0, "end": 800.0, "ambient": "a898b8", "light": "ffb888", "power": 0.6},      # monsoon, lit by brake lights
	12: {"far": 1200.0, "low": "ffb48c", "mid": "c86aa0", "high": "3a2a70", "land": ["8a5a80", "4a3458"], "hills": 0.065, "peak": Vector4(0.87, 0.17, 0.20, 1.0), "city": 0.5, "stars": 0.3, "clouds": 0.2, "fog": "b07a94", "begin": 65.0, "end": 950.0, "ambient": "c4a4c0", "light": "ffd0a0", "power": 1.0},      # jacaranda dusk, Popocatepetl
	13: {"far": 1300.0, "low": "ffd0a8", "mid": "b08ac0", "high": "3c4484", "land": ["9084a8", "5a5478"], "hills": 0.012, "city": 0.35, "stars": 0.1, "clouds": 0.45, "sun": Vector3(0.25, 0.08, 0.09), "fog": "a88ca8", "begin": 65.0, "end": 1000.0, "ambient": "b8a8d0", "light": "ffd8b0", "power": 0.9},      # l'heure bleue, a bit pink
	14: {"far": 1400.0, "low": "ff8a5a", "mid": "7a4a8a", "high": "10143c", "land": ["5a3c66", "281e3c"], "hills": 0.006, "city": 1.0, "stars": 0.3, "clouds": 0.15, "sun": Vector3(0.25, 0.09, 0.12), "fog": "7e5c78", "begin": 60.0, "end": 950.0, "ambient": "a89cc8", "light": "ffb890", "power": 0.85},      # the evening the sun lines up with the streets
	15: {"far": 1300.0, "low": "f4e0a8", "mid": "7aa0a8", "high": "1c3450", "land": ["6a7c80", "38484e"], "hills": 0.010, "city": 0.45, "stars": 0.1, "clouds": 0.3, "fog": "8a9a9c", "begin": 65.0, "end": 950.0, "ambient": "a8b8c4", "light": "ffe8b8", "power": 0.85},      # cold clear autumn
	16: {"far": 1500.0, "low": "ffe4b0", "mid": "8ab8dc", "high": "2a62b0", "land": ["98a8b4", "7c8a70"], "hills": 0.030, "city": 0.2, "stars": 0.0, "clouds": 0.12, "sun": Vector3(0.25, 0.16, 0.09), "fog": "c8c0b8", "begin": 160.0, "end": 2300.0, "ambient": "b8b8d4", "light": "fff0c8", "power": 1.2},      # white city, blue river
	17: {"far": 1300.0, "low": "e8c8a0", "mid": "9098a4", "high": "4c5666", "land": ["7c7470", "5a4a40"], "hills": 0.045, "city": 0.3, "stars": 0.0, "clouds": 0.55, "fog": "a8a4a4", "begin": 110.0, "end": 1700.0, "ambient": "b4b4c0", "light": "ffe8c8", "power": 0.95},      # steel sky, last leaves
	18: {"far": 1300.0, "low": "ffe4a0", "mid": "a4ccb8", "high": "3c84b0", "land": ["6a9474", "3e6a44"], "hills": 0.075, "city": 0.12, "stars": 0.0, "clouds": 0.45, "sun": Vector3(0.62, 0.2, 0.08), "fog": "b8ccb0", "begin": 90.0, "end": 1500.0, "ambient": "b0c0b8", "light": "fff0c0", "power": 1.15},      # mist burning off the hills after rain
	19: {"far": 1400.0, "low": "ff9a7a", "mid": "2c7a8a", "high": "0c1c3c", "land": ["2c5260", "182a3a"], "hills": 0.050, "city": 0.9, "stars": 0.5, "clouds": 0.2, "fog": "3c6a78", "begin": 80.0, "end": 1300.0, "ambient": "90a8c8", "light": "ffd0b0", "power": 0.85},      # the last light going, the neon coming on
	20: {"far": 1700.0, "low": "ff9c8c", "mid": "5a5a9c", "high": "141c48", "land": ["3a4a68", "1c2c3c"], "hills": 0.060, "city": 0.9, "stars": 0.25, "clouds": 0.45, "fog": "6a6484", "begin": 90.0, "end": 1500.0, "ambient": "a4a4cc", "light": "ffc8b0", "power": 0.85},      # humid dusk, the harbor lighting up
	21: {"far": 1700.0, "low": "fff0d0", "mid": "7cbcdc", "high": "2468b4", "land": ["8a9c98", "7a7460"], "hills": 0.055, "city": 0.15, "stars": 0.0, "clouds": 0.4, "sun": Vector3(0.25, 0.2, 0.08), "fog": "c0ccd0", "begin": 140.0, "end": 2100.0, "ambient": "b4b8cc", "light": "fff0cc", "power": 1.2},      # sea air, late morning
	22: {"far": 1700.0, "low": "ffb868", "mid": "e88a80", "high": "4a5aa0", "land": ["a87868", "6c4a58"], "hills": 0.050, "city": 0.4, "stars": 0.0, "clouds": 0.12, "sun": Vector3(0.24, 0.12, 0.13), "fog": "dc9c80", "begin": 110.0, "end": 1700.0, "ambient": "c4a0a4", "light": "ffd090", "power": 1.15},      # an hour before sunset, through the haze
	23: {"far": 1700.0, "low": "ffe2a0", "mid": "a8c0d8", "high": "3c74c0", "land": ["a8a488", "7c7c58"], "hills": 0.030, "city": 0.15, "stars": 0.0, "clouds": 0.3, "sun": Vector3(0.25, 0.2, 0.1), "fog": "d8c4a0", "begin": 130.0, "end": 2000.0, "ambient": "c0b4b0", "light": "ffe0a8", "power": 1.25}}      # late afternoon, all of it the colour of the walls


static func environment(mood := 0) -> WorldEnvironment:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/sky.gdshader")
	sm.set_shader_parameter("mood", mood)
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.62, 0.50, 0.78)
	e.ambient_light_energy = 0.95
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color(0.52, 0.22, 0.38)
	e.fog_depth_begin = 50.0
	e.fog_depth_end = 300.0
	e.fog_depth_curve = 1.0
	e.fog_density = 0.95
	e.fog_sky_affect = 0.0
	if mood == 1:                                   # clear dry air, warmer dusk
		e.fog_light_color = Color(0.66, 0.32, 0.30)
		e.fog_depth_begin = 90.0
		e.fog_depth_end = 1300.0
		e.fog_density = 0.85
		e.ambient_light_color = Color(0.72, 0.52, 0.66)
	elif mood == 2:                                 # sunset through the marine layer: soft and bright, and big things loom out of it
		e.fog_light_color = Color(0.80, 0.50, 0.50)
		e.fog_depth_begin = 60.0
		e.fog_depth_end = 1150.0
		e.fog_depth_curve = 0.8
		e.fog_density = 0.92
		e.ambient_light_color = Color(0.70, 0.58, 0.74)
	elif mood > 2:
		var m: Dictionary = MOODS[mood]
		for k in ["low", "mid", "high"]: sm.set_shader_parameter(k, Color(m[k]))
		sm.set_shader_parameter("land_far", Color(m.land[0]))
		sm.set_shader_parameter("land_near", Color(m.land[1]))
		for k in ["hills", "alps", "city", "stars", "clouds"]: sm.set_shader_parameter(k, m.get(k, 0.0))
		sm.set_shader_parameter("peak", m.get("peak", Vector4.ZERO))
		sm.set_shader_parameter("sun", m.get("sun", Vector3.ZERO))
		e.fog_light_color = Color(m.fog)
		e.fog_depth_begin = m.begin
		e.fog_depth_end = m.end
		e.fog_depth_curve = 0.85
		e.fog_density = 0.92
		e.ambient_light_color = Color(m.ambient)
	we.environment = e
	return we


## One puff of exhaust. The same kind of material as a skid's (bike.gd), because the first smoke ever drawn costs a hitch and the start line takes it for both.
static func puff(size: float, color: Color) -> QuadMesh:
	var key := "puff %s" % color
	if not _mats.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_texture = load("res://assets/textures/soft.png")
		m.albedo_color = color
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		m.render_priority = 1                                # over the shadow of whoever makes it
		_mats[key] = m
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	q.material = _mats[key]
	return q


## Rain or snow falling round the camera. For show: it does not change the grip.
static func weather(kind: String) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var snow := kind == "snow"
	p.amount = 260 if snow else 340
	p.lifetime = 3.2 if snow else 0.75
	p.preprocess = 3.0
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(17, 3, 17) if snow else Vector3(13, 2, 13)
	p.direction = Vector3(0.25, -1, 0.1)
	p.spread = 14.0 if snow else 1.5
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 2.2 if snow else 13.0
	p.initial_velocity_max = 3.6 if snow else 16.0
	p.particle_flag_align_y = not snow
	var q := QuadMesh.new()
	q.size = Vector2(0.05, 0.05) if snow else Vector2(0.014, 0.55)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(1, 1, 1, 0.9) if snow else Color(0.8, 0.86, 1.0, 0.30)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if snow: m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	q.material = m
	p.mesh = q
	p.custom_aabb = AABB(Vector3(-60, -60, -60), Vector3(120, 120, 120))
	return p


static func sun(mood := 0) -> DirectionalLight3D:
	var l := DirectionalLight3D.new()
	l.rotation = Vector3(deg_to_rad(-38), deg_to_rad(-62), 0)
	l.light_color = Color(1.0, 0.72, 0.52)
	l.light_energy = 1.0
	if mood > 2:
		l.light_color = Color(MOODS[mood].light)
		l.light_energy = MOODS[mood].power
	return l
