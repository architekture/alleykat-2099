class_name Pack
## Many textures drawn in one go. What a mesh would have drawn as one surface per texture becomes a single surface: every corner knows the number of its texture,
## and a table in the material says what that number looks like. The textures lie on top of each other in one array, repeated until they fill a layer; one whose sides
## do not go into it lies there once, for a mesh that shows it from edge to edge.
## See packed.gdshader.

const SIDE := 256                  # texels: every texture that is no bigger fits
const ROOM := 256                  # looks in one pack, see TABLE in packed.gdshader
const CUTOUT := 1
const PAINTED := 2
const PLAIN := 4

var mat := ShaderMaterial.new()
var _slots := {}                   # material -> its number
var _layers := {}                  # texture -> its layer
var _pictures: Array[Image] = []
var _table := PackedVector4Array()


func _init() -> void:
	mat.shader = load("res://shaders/packed.gdshader")
	mat.set_shader_parameter("grimemap", load("res://assets/textures/grimemap.png"))
	_table.resize(ROOM * 3)


## The number of a material's look, or -1 if it cannot be packed.
func slot(m: Material) -> int:
	if _slots.has(m): return _slots[m]
	_slots[m] = -1
	if not m is ShaderMaterial or not m.shader.resource_path.get_file() in ["psx.gdshader", "dirty.gdshader"]: return -1
	var tex: Texture2D = m.get_shader_parameter("tex")
	if not fits(tex): return -1
	var n := _slots.values().max() as int + 1
	if n == ROOM: return -1
	if not _layers.has(tex):
		_layers[tex] = _pictures.size()
		_pictures.append(filled(tex))
	var of := func(id: String, otherwise: Variant) -> Variant:
		var x: Variant = m.get_shader_parameter(id)
		return otherwise if x == null else x
	var tint: Color = of.call("tint", Color.WHITE)
	_table[n * 3] = Vector4(_layers[tex], tex.get_width() / float(SIDE), tex.get_height() / float(SIDE), of.call("pull", 0.0))
	_table[n * 3 + 1] = Vector4(tint.r, tint.g, tint.b, 0)
	_table[n * 3 + 2] = Vector4(CUTOUT * int(of.call("cutout", false)) + PAINTED * int(of.call("painted", false)) + PLAIN * int(of.call("plain", false)), of.call("dirty", 0.0), 0, 0)
	_slots[m] = n
	return n


## This one changes as it goes: leave it alone.
func loose(m: Material) -> void:
	_slots[m] = -1


static func fits(tex: Texture2D) -> bool:
	return tex.get_width() <= SIDE and tex.get_height() <= SIDE


## Would these corners run off the edge of a texture that is only there once?
static func spills(tex: Texture2D, uv: PackedVector2Array) -> bool:
	var once := Vector2i(int(SIDE % tex.get_width() > 0), int(SIDE % tex.get_height() > 0))
	return once != Vector2i.ZERO and Array(uv).any(func(at: Vector2) -> bool: return absf(at.x - 0.5) * once.x > 0.501 or absf(at.y - 0.5) * once.y > 0.501)


static func filled(tex: Texture2D) -> Image:
	var one := tex.get_image()
	one.clear_mipmaps()
	one.convert(Image.FORMAT_RGBA8)
	var all := Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RGBA8)
	var size := one.get_size()
	for y in range(0, SIDE, size.y):
		for x in range(0, SIDE, size.x): all.blit_rect(one, Rect2i(Vector2i.ZERO, size), Vector2i(x, y))
	if SIDE % size.x:                                    # there once: its last column again beside it, and the first one at the far end, which is next to it too
		all.blit_rect(one, Rect2i(size.x - 1, 0, 1, size.y), Vector2i(size.x, 0))
		all.blit_rect(one, Rect2i(0, 0, 1, size.y), Vector2i(SIDE - 1, 0))
	if SIDE % size.y:
		all.blit_rect(one, Rect2i(0, size.y - 1, size.x, 1), Vector2i(0, size.y))
		all.blit_rect(one, Rect2i(0, 0, size.x, 1), Vector2i(0, SIDE - 1))
	all.generate_mipmaps()
	return all


## Everything has its number: now the pictures.
func finish() -> void:
	if _pictures.is_empty(): return
	var stack := Texture2DArray.new()
	stack.create_from_images(_pictures)
	mat.set_shader_parameter("tex", stack)
	mat.set_shader_parameter("tex_far", stack)
	mat.set_shader_parameter("looks", _table)
	_pictures.clear()


## Puts surfaces together: [arrays, material] each. What cannot be packed stays a surface of its own.
func mesh(parts: Array) -> ArrayMesh:
	var out := ArrayMesh.new()
	var all := {"v": PackedVector3Array(), "n": PackedVector3Array(), "u": PackedVector2Array(), "c": PackedColorArray(), "k": PackedFloat32Array(), "i": PackedInt32Array()}
	for p: Array in parts:
		var a: Array = p[0]
		var n := slot(p[1])
		if n >= 0 and spills(p[1].get_shader_parameter("tex"), a[Mesh.ARRAY_TEX_UV]): n = -1
		if n < 0:
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			out.surface_set_material(out.get_surface_count() - 1, p[1])
			continue
		var from: int = all.v.size()
		var count: int = a[Mesh.ARRAY_VERTEX].size()
		all.v.append_array(a[Mesh.ARRAY_VERTEX])
		all.n.append_array(a[Mesh.ARRAY_NORMAL])
		all.u.append_array(a[Mesh.ARRAY_TEX_UV])
		var c := PackedColorArray()
		if a[Mesh.ARRAY_COLOR] == null:
			c.resize(count)
			c.fill(Color.WHITE)
		else: c = a[Mesh.ARRAY_COLOR]
		all.c.append_array(c)
		var k := PackedFloat32Array()
		k.resize(count)
		k.fill(n)
		all.k.append_array(k)
		var order := PackedInt32Array(range(count)) if a[Mesh.ARRAY_INDEX] == null else a[Mesh.ARRAY_INDEX] as PackedInt32Array
		if from: for j in order.size(): order[j] += from
		all.i.append_array(order)
	if all.v.is_empty(): return out
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	for k in [[Mesh.ARRAY_VERTEX, "v"], [Mesh.ARRAY_NORMAL, "n"], [Mesh.ARRAY_TEX_UV, "u"], [Mesh.ARRAY_COLOR, "c"], [Mesh.ARRAY_CUSTOM0, "k"], [Mesh.ARRAY_INDEX, "i"]]: arr[k[0]] = all[k[1]]
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	out.surface_set_material(out.get_surface_count() - 1, mat)
	return out
