class_name Weld extends MeshInstance3D
## Something that moves, drawn in one go: a rider, a bike or a car. All of its pieces become one mesh whose corners know their bone, their picture and what they are made of.
## The nodes it was made from stay, without a mesh, and are posed as ever: move() reads them. See rider.gdshader and car.gdshader.

const MOST := 20                   # bones, see BONES in rider.gdshader
const CUTOUT := 1.0                # what a corner is, see IS in psx.gdshaderinc
const PAINTED := 2.0
const DYED := 4.0
const SHINY := 8.0
const NEON := 16.0
const ADVERT := 32.0
const ANY := 64.0                  # any color: not a taxi, say
const KNOWN := {"psx.gdshader": 0.0, "face.gdshader": DYED, "shine.gdshader": SHINY, "neon.gdshader": NEON}
const FORMAT := Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT | Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT

static var _stack := Texture2DArray.new()       # every picture on anything that moves
static var _layers := {}                        # texture -> its layer
static var _pictures: Array[Image] = []
static var _stacked := 0
static var _fleet := {}                         # what a car looks like -> its mesh
static var _paintwork: ShaderMaterial

var _look: ShaderMaterial
var _bones: Array[Node3D] = []     # without the first, which is whatever does not move
var _above := PackedInt32Array()   # the bone each hangs on, or -1
var _via: Array[Transform3D] = []  # and where on it, if there is something in between that never moves
var _seen := []                    # which of them can be seen
var _was := PackedVector4Array()
var _is := PackedVector4Array()
var _step := -1


## Another city: other cars, other riders.
static func forget() -> void:
	_stack = Texture2DArray.new()
	_layers.clear()
	_pictures.clear()
	_stacked = 0
	_fleet.clear()
	_paintwork = null


## Everybody is dressed: now the pictures.
static func finish() -> void:
	if _stacked == _pictures.size(): return
	_stack.create_from_images(_pictures)
	_stacked = _pictures.size()


static func layer(tex: Texture2D) -> int:
	if not _layers.has(tex):
		_layers[tex] = _pictures.size()
		_pictures.append(Pack.filled(tex))
	return _layers[tex]


static func _material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % shader)
	m.set_shader_parameter("tex", _stack)
	m.set_shader_parameter("tex_far", _stack)
	return m


static func _fits(mi: MeshInstance3D) -> bool:
	for i in mi.mesh.get_surface_count():
		var m := mi.get_surface_override_material(i) as ShaderMaterial
		if m == null or not KNOWN.has(m.shader.resource_path.get_file()): return false
		var tex: Texture2D = m.get_shader_parameter("tex")
		if not Pack.fits(tex) or Pack.spills(tex, mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV]): return false
	return true


## Adds a piece to a mesh in the making. at: where it is on its bone.
static func _add(all: Dictionary, mi: MeshInstance3D, bone: int, at := Transform3D.IDENTITY) -> void:
	for i in mi.mesh.get_surface_count():
		var m: ShaderMaterial = mi.get_surface_override_material(i)
		var of := func(id: String, otherwise: Variant) -> Variant:
			var x: Variant = m.get_shader_parameter(id)
			return otherwise if x == null else x
		var tex: Texture2D = m.get_shader_parameter("tex")
		var fit := tex.get_size() / Pack.SIDE
		var what: float = KNOWN[m.shader.resource_path.get_file()] + CUTOUT * int(of.call("cutout", false)) + PAINTED * int(of.call("painted", false))
		var extra := Color(1.0 / fit.x, 1.0 / fit.y, 0, 0)
		if what >= NEON: pass
		elif what >= SHINY: extra = Color(of.call("polish", 1.0), of.call("film", 0.0), of.call("brushed", 0.0), of.call("flake", 0.0))
		elif what >= DYED: extra = of.call("dye", Color.WHITE)
		var id: String = mi.mesh.surface_get_material(i).resource_name
		var tint: Color = of.call("tint", Color.WHITE)
		if id == "ad_0": what += ADVERT
		if id == "carpaint":                                   # every car brings its own
			what += ANY
			tint = Color.WHITE
		var a := mi.mesh.surface_get_arrays(i)
		var from: int = all.v.size()
		var count: int = a[Mesh.ARRAY_VERTEX].size()
		all.v.append_array(at * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array))
		all.n.append_array(Transform3D(at.basis.orthonormalized()) * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array))
		all.u.append_array(Transform2D(0.0, fit, 0.0, Vector2.ZERO) * (a[Mesh.ARRAY_TEX_UV] as PackedVector2Array))
		var c := PackedColorArray()
		if a[Mesh.ARRAY_COLOR] == null:
			c.resize(count)
			c.fill(Color.WHITE)
		else: c = a[Mesh.ARRAY_COLOR]
		all.c.append_array(c)
		for k in [["0", Color(bone, layer(tex), what, of.call("pull", 0.0))], ["1", Color(tint.r, tint.g, tint.b, layer(m.get_shader_parameter("mask")) if what >= DYED and what < SHINY else 0)], ["2", extra]]:
			var same := PackedColorArray()
			same.resize(count)
			same.fill(k[1])
			all[k[0]].append_array(same.to_byte_array().to_float32_array())
		var order := PackedInt32Array(range(count)) if a[Mesh.ARRAY_INDEX] == null else a[Mesh.ARRAY_INDEX] as PackedInt32Array
		if from: for j in order.size(): order[j] += from
		all.i.append_array(order)


static func _none() -> Dictionary:
	return {"v": PackedVector3Array(), "n": PackedVector3Array(), "u": PackedVector2Array(), "c": PackedColorArray(), "0": PackedFloat32Array(), "1": PackedFloat32Array(), "2": PackedFloat32Array(), "i": PackedInt32Array()}


static func _mesh(all: Dictionary, material: Material) -> ArrayMesh:
	var out := ArrayMesh.new()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	for k in [[Mesh.ARRAY_VERTEX, "v"], [Mesh.ARRAY_NORMAL, "n"], [Mesh.ARRAY_TEX_UV, "u"], [Mesh.ARRAY_COLOR, "c"], [Mesh.ARRAY_CUSTOM0, "0"], [Mesh.ARRAY_CUSTOM1, "1"], [Mesh.ARRAY_CUSTOM2, "2"], [Mesh.ARRAY_INDEX, "i"]]: arr[k[0]] = all[k[1]]
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, FORMAT)
	out.surface_set_material(0, material)
	return out


# ---------------------------------------------------------------- riders and bikes
## Welds what hangs under root. bones: the nodes that will still move, from the root outwards; everything else stays where it is on the one it hangs on.
## A piece with a picture too big for a layer stays a piece.
static func of(root: Node3D, bones: Array[Node3D]) -> Weld:
	var w := Weld.new()
	w._bones = bones
	var all := _none()
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if not _fits(mi): continue
		var at := Transform3D.IDENTITY
		var on: Node = mi
		while on != root and not on in bones:
			at = on.transform * at
			on = on.get_parent()
		_add(all, mi, bones.find(on) + 1, at)
		mi.mesh = null
	for b in bones:
		var via := Transform3D.IDENTITY
		var on: Node = b.get_parent()
		while on != root and not on in bones:
			via = on.transform * via
			on = on.get_parent()
		w._above.append(bones.find(on))
		w._via.append(via)
		w._seen.append(b.visible)
	w._look = _material("rider")
	w.mesh = _mesh(all, w._look)
	w.custom_aabb = AABB(Vector3(-1.5, -1.5, -1.5), Vector3(3, 4, 3))
	w.process_mode = Node.PROCESS_MODE_ALWAYS             # so that nothing is left halfway between two steps when the game stops
	root.add_child(w)
	w.move(true)
	return w


## The nodes have been posed. jump: they did not come from where they were.
func move(jump := false) -> void:
	var now := PackedVector4Array()
	now.resize(MOST * 3)
	now[0] = Vector4(1, 0, 0, 0)
	now[1] = Vector4(0, 1, 0, 0)
	now[2] = Vector4(0, 0, 1, 0)
	var at: Array[Transform3D] = []
	var fresh := Engine.get_physics_frames() != _step      # not the second pose in one step
	if fresh:
		_step = Engine.get_physics_frames()
		_was = _is
	var k := 3
	for i in _bones.size():
		var b := _bones[i]
		var t := _via[i] * b.transform
		if _above[i] >= 0: t = at[_above[i]] * t
		at.append(t)
		if b.visible:
			now[k] = Vector4(t.basis.x.x, t.basis.x.y, t.basis.x.z, t.origin.x)
			now[k + 1] = Vector4(t.basis.y.x, t.basis.y.y, t.basis.y.z, t.origin.y)
			now[k + 2] = Vector4(t.basis.z.x, t.basis.z.y, t.basis.z.z, t.origin.z)
		if b.visible != _seen[i]:                               # there or not there, never growing
			_seen[i] = b.visible
			for j in 3: _was[k + j] = now[k + j]
		k += 3
	_is = now
	if jump: _was = now
	_send()
	set_physics_process(true)


func _send() -> void:
	_look.set_shader_parameter("bones", _was + _is)


## How it stands now, without the bones it does not have.
func pose() -> PackedVector4Array:
	return _is.slice(0, _bones.size() * 3 + 3)


## From a replay, instead of from the nodes: two poses, and `between` says how far it is from one to the other.
func play(was: PackedVector4Array, is_: PackedVector4Array) -> void:
	_was = was.duplicate()
	_is = is_.duplicate()
	_was.resize(MOST * 3)
	_is.resize(MOST * 3)
	for k in range(3, _bones.size() * 3 + 3, 3):               # there or not there, never growing
		if (was[k] == Vector4.ZERO) != (is_[k] == Vector4.ZERO):
			for j in 3: _was[k + j] = is_[k + j]
	_send()
	set_physics_process(false)


## Nobody has moved it since the last step: then it has arrived.
func _physics_process(_dt: float) -> void:
	if Engine.get_physics_frames() == _step: return
	_was = _is
	_send()
	set_physics_process(false)


# ---------------------------------------------------------------- cars
## The same car in one piece. look: which of its kind this is, apart from its paint and its advert, which every car has of its own.
static func car(from: MeshInstance3D, look: String, paint: Color, advert: String) -> void:
	if not _fits(from): return
	var sign_: Texture2D = load("res://assets/textures/%s.png" % advert)
	look += " %s" % sign_.get_size()                         # a mesh is cut to the size of its pictures
	if not _fleet.has(look):
		var all := _none()
		_add(all, from, 0)
		if _paintwork == null: _paintwork = _material("car")
		_fleet[look] = _mesh(all, _paintwork)
	for i in from.mesh.get_surface_count(): from.set_surface_override_material(i, null)
	from.mesh = _fleet[look]
	from.set_instance_shader_parameter("paint", Vector4(paint.r, paint.g, paint.b, layer(sign_)))
