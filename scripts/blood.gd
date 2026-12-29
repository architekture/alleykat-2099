class_name Blood extends Node3D
## A few drops when somebody goes over the bars or takes a U-lock. They fly, land, and stay on the road where they landed.
## Slight on purpose: it says "that hurt", nothing more. Off with BLOOD in the options.

const COLOR := Color("b0141e")
const DROPS := 48              # in the air at once
const STAINS := 180            # on the ground, of each shape. After that the oldest go
const FAR := 60.0              # metres from the player. Further off nobody sees it
var race: Race
var drops := []                # [where, how fast, how big a stain it leaves]
var _air: MultiMesh
var _ground: Array[MultiMesh] = []
var _next := [0, 0]


func _init(p_race: Race) -> void:
	race = p_race


func _ready() -> void:
	var box := BoxMesh.new()
	box.size = Vector3.ONE * 0.055
	_air = _layer(box, Psx.mat("noise", COLOR), DROPS)
	for shape in ["blood_splat", "blood_drip"]:
		var q := PlaneMesh.new()
		q.size = Vector2.ONE
		_ground.append(_layer(q, Psx.mat(shape), STAINS))
	var here := Transform3D(Basis().scaled(Vector3.ONE * 0.001), race.player.position)      # draw everything once now, too small to see: the first time costs a hitch
	for m in [_air] + _ground:
		m.set_instance_transform(0, here)
		m.visible_instance_count = 1


func _layer(mesh: Mesh, material: Material, n: int) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.mesh = mesh
	m.instance_count = n
	m.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = m
	mi.material_override = material
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3.ONE * -10000.0, Vector3.ONE * 20000.0)
	add_child(mi)
	return m


## `n` drops from `at`, going `way` more or less.
func spray(at: Vector3, way: Vector3, n: int, wild := 1.0) -> void:
	if not Game.blood: return
	if race.tape: race.tape.note("spray", [at, way, n, wild])
	for i in mini(n, DROPS - drops.size()):
		var off := Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)) * 1.5 * wild
		drops.append([at + off * 0.04, way * randf_range(0.5, 1.0) + off, randf_range(0.18, 0.42)])


func on_event(kind: String, data: Dictionary, b: Bike) -> void:
	if b.pos.distance_to(race.player.pos) > FAR: return
	match kind:
		"crash", "wrecked": spray(b._rider_pos + Vector3.UP * 0.5, b._rider_vel * 0.7, 10)
		"thud":                                              # where they came down
			spray(data.at, Vector3(b._rider_vel.x, 1.2, b._rider_vel.z) * 0.5, 6, 1.2)
			if Game.blood:
				var size := randf_range(1.1, 1.4)
				stain(data.at, size, 0)
				if race.tape: race.tape.note("stain", [data.at, size, 0])
		"struck":
			var push: Vector2 = (b.pos - data.by.pos).normalized() * 2.0 + b.vel * 0.8
			spray(b.position + Vector3.UP * 1.45, Vector3(push.x, 0.8, push.y), 7, 0.8)


func clean() -> void:
	drops.clear()
	_next = [0, 0]
	for m in _ground: m.visible_instance_count = 0


func stain(at: Vector3, size: float, shape: int) -> void:
	var m := _ground[shape]
	m.set_instance_transform(_next[shape] % STAINS, lie(at, size))
	_next[shape] += 1
	m.visible_instance_count = mini(_next[shape], STAINS)


## Flat on the ground under `at`, turned any old way.
static func lie(at: Vector3, size: float) -> Transform3D:
	var p := Vector2(at.x, at.z)
	var up := Vector3(-CityMap.slope(p, Vector2.RIGHT), 1.0, -CityMap.slope(p, Vector2.DOWN)).normalized()
	var turn := Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, randf() * TAU)
	return Transform3D(turn.scaled_local(Vector3(size, 1.0, size * randf_range(0.7, 1.0))), Vector3(at.x, CityMap.height(p) + 0.025, at.z))


func _physics_process(dt: float) -> void:
	if drops.is_empty() and _air.visible_instance_count == 0: return
	for d in drops:
		d[1].y -= 11.0 * dt
		d[0] += d[1] * dt
		if d[0].y <= CityMap.height(Vector2(d[0].x, d[0].z)):
			stain(d[0], d[2], 1)
			d[2] = 0.0
	drops = drops.filter(func(d: Array) -> bool: return d[2] > 0.0)
	for i in drops.size(): _air.set_instance_transform(i, Transform3D(Basis(), drops[i][0]))
	_air.visible_instance_count = drops.size()
