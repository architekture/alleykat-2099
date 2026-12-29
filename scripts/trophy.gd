class_name Trophy
## What the first three take home: somebody else's trophy out of a thrift store, with a sticker over whatever it was for. Models: tools/trophy_models.py.

const TH := ["", "1ST", "2ND", "3RD"]
const METAL := [Color.BLACK, Color("ffc832"), Color("d4dcec"), Color("d8803c")]
const FRONT := [0.0, 0.060, 0.055, 0.0625]      # how far the front of the block is from the middle
const STICKER := Vector2(0.114, 0.076)
const FONT := preload("res://assets/fonts/PermanentMarker.ttf")


## Standing on its origin, facing +Z.
static func make(place: int, level: int) -> Node3D:
	var all := Psx.part("trophies", "Trophy%d" % place)
	var sticker := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = STICKER
	sticker.mesh = q
	sticker.material_override = Psx.mat("sticker_%d" % place)
	sticker.position = Vector3(-0.012, 0.045, FRONT[place] + 0.003)
	sticker.rotation.z = [0.0, 0.07, -0.09, 0.05][place]      # by hand, in a hurry
	all.add_child(sticker)
	_write(sticker, TH[place], 0.0018, 0.0185)
	_write(sticker, CityMap.info(level).NAME, -0.019, 0.0155)
	return all


## A line in marker, as big as fits.
static func _write(on: Node3D, words: String, y: float, tall: float) -> void:
	var l := Label3D.new()
	l.text = words
	l.font = FONT
	l.font_size = 48
	l.outline_size = 0
	l.modulate = Color("1c1226")
	l.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	l.pixel_size = minf(tall / 34.0, STICKER.x * 0.9 / FONT.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 48).x)
	l.position = Vector3(0, y, 0.0006)
	on.add_child(l)
