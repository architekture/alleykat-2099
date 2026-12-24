class_name PixelUI extends Control
## Immediate-mode drawing helpers on the 480x270 canvas, using the generated 5x7 font.

const INK := Color("f4ecd8")
const DIM := Color("8a7fa0")
const HOT := Color("ff3a9a")
const CYAN := Color("38e8ff")
const YEL := Color("ffe83a")
static var font: Font


func _init() -> void:
	if font == null:
		font = load("res://assets/fonts/alley.fnt")
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


## align: 0 left, 1 centre, 2 right
func txt(s: String, x: float, y: float, col := INK, scale_ := 1, align := 0) -> void:
	var w := s.length() * 6 * scale_ - scale_
	var ox := floorf(x - w * align * 0.5)
	for pass_ in 2:
		draw_set_transform(Vector2(ox, floorf(y)) + (Vector2.ONE * scale_ if pass_ == 0 else Vector2.ZERO), 0, Vector2.ONE * scale_)
		draw_string(font, Vector2(0, 8), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.03, 0.01, 0.06, col.a * 0.9) if pass_ == 0 else col)
	draw_set_transform(Vector2.ZERO)


func panel(r: Rect2, fill := Color(0.05, 0.02, 0.10, 0.78), edge := HOT) -> void:
	draw_rect(r, fill)
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), edge)
	draw_rect(Rect2(r.position + Vector2(0, r.size.y - 1), Vector2(r.size.x, 1)), edge)


func meter(r: Rect2, v: float, col: Color, cells := 0) -> void:
	draw_rect(r.grow(1), Color(0.03, 0.01, 0.06, 0.9))
	draw_rect(r, Color(0.2, 0.14, 0.28))
	if cells > 0:
		var w := r.size.x / cells
		for i in cells:
			if i < roundi(v * cells): draw_rect(Rect2(r.position.x + i * w, r.position.y, w - 1, r.size.y), col)
	else:
		draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * clampf(v, 0, 1)), r.size.y)), col)


static func clock(t: float) -> String:
	return "%d:%02d.%02d" % [int(t) / 60, int(t) % 60, int(fmod(t, 1.0) * 100)]
