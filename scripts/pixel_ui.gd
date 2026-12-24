class_name PixelUI extends Control
## Immediate-mode drawing helpers. Everything is laid out on a 480x270 grid, the size the world is drawn at, but the screen is FINE times that,
## so letters can be sharper than the world behind them, still in hard pixels. DETAIL says how much, for each kind of text.

const INK := Color("f4ecd8")
const DIM := Color("8a7fa0")
const HOT := Color("ff3a9a")
const CYAN := Color("38e8ff")
const YEL := Color("ffe83a")

## Every font in the game, as a few looks to choose from: [file in assets/fonts, size compared with the space the text has]. "" is our own 5x7 one,
## the only one that reads at the smallest sizes. Text of scale 1 and 2 is "small", 3 and up is "loud" (numbers alone are "number"); the logo asks for "logo", and the film for "card" and "name".
const LOOKS := [
	["HOUSE MIX", {"small": ["", 1.0], "number": ["Bangers", 1.15], "loud": ["Bangers", 1.15], "card": ["RubikGlitch", 1.0], "name": ["PermanentMarker", 1.1], "logo": ["FasterOne", 1.1]}],
	["PAINT MARKER", {"small": ["", 1.0], "number": ["PermanentMarker", 1.1], "loud": ["PermanentMarker", 1.1], "card": ["PermanentMarker", 1.1], "name": ["PermanentMarker", 1.1], "logo": ["PermanentMarker", 1.1]}],
	["GRAFFITI", {"small": ["", 1.0], "number": ["Bangers", 1.15], "loud": ["Bangers", 1.15], "card": ["Bangers", 1.15], "name": ["Bangers", 1.15], "logo": ["SedgwickAveDisplay", 1.1]}],
	["WET PAINT", {"small": ["", 1.0], "number": ["BowlbyOne", 1.0], "loud": ["BowlbyOne", 1.0], "card": ["BowlbyOne", 1.0], "name": ["BowlbyOne", 1.0], "logo": ["RubikWetPaint", 1.1]}],
	["ARCADE RACER", {"small": ["", 1.0], "number": ["RacingSansOne", 1.1], "loud": ["RacingSansOne", 1.1], "card": ["RacingSansOne", 1.1], "name": ["RacingSansOne", 1.1], "logo": ["RacingSansOne", 1.15]}],
	["ORIGINAL", {"small": ["", 1.0], "number": ["", 1.0], "loud": ["", 1.0], "card": ["", 1.0], "name": ["", 1.0], "logo": ["", 1.0]}]]
static var look := 0
const FINE := 4
const DETAIL := {"small": 2, "number": 2, "loud": 2, "card": 4, "name": 4, "logo": 4}      # pixels of text to a pixel of the world: 1, 2 or 4. Our own letters stop at 2
var fine := FINE                     # 1 for a screen inside the world: the laptop
static var font: Font                # our own letters
static var font_fine: Font           # the same, twice as fine
static var _files := {}              # path -> [font, height of a capital per point]
static var _fits := {}               # what _fit worked out before


func _init(p_fine := FINE) -> void:
	fine = p_fine
	anchor_right = 1.0 / fine            # a quarter of the screen, drawn four times the size
	anchor_bottom = 1.0 / fine
	scale = Vector2.ONE * fine
	mouse_filter = MOUSE_FILTER_IGNORE


static func _role(s: String, scale_: int) -> String:
	return "small" if scale_ < 3 else ("number" if s.is_valid_int() else "loud")


## The font for a role, how big to set it so its capitals are as tall as ours at this scale, and how wide the text comes out.
static func _fit(s: String, scale_: int, role: String) -> Array:
	if role == "": role = _role(s, scale_)
	var f: Array = LOOKS[look][1][role]
	if f[0] == "":
		if font == null:
			font = load("res://assets/fonts/alley.fnt")
			font_fine = load("res://assets/fonts/alley2.fnt")
		return [null, 8, s.length() * 6 * scale_ - scale_]
	if not _files.has(f[0]):
		var file: FontFile = load("res://assets/fonts/%s.ttf" % f[0])
		file.antialiasing = TextServer.FONT_ANTIALIASING_NONE       # hard pixels, like everything else on this screen
		file.hinting = TextServer.HINTING_NONE
		file.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		file.generate_mipmaps = false
		file.oversampling = 1.0
		_files[f[0]] = [file, _capital(file)]
	var key := [s, scale_, role]
	if _fits.has(key): return _fits[key]
	if _fits.size() > 300: _fits.clear()
	var k: Array = _files[f[0]]
	var room := s.length() * 6.0 * scale_                         # never wider than our own letters would be
	if role == "logo": room = minf(room * 1.25, 452.0)             # nothing beside it to bump into but the edge of the screen
	var d: int = DETAIL[role]
	var size_ := maxi(6, roundi(7.0 * scale_ * f[1] / k[1] * d))      # in pixels of text
	while size_ > 6 and k[0].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x > room * d: size_ -= 1
	_fits[key] = [k[0], size_, k[0].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x / d]
	return _fits[key]


## Height of a capital H as a share of the font size.
static func _capital(file: FontFile) -> float:
	var ts := TextServerManager.get_primary_interface()
	var rid: RID = file.get_rids()[0]
	var at := Vector2i(100, 0)
	var g := ts.font_get_glyph_index(rid, 100, "H".unicode_at(0), 0)
	ts.font_render_glyph(rid, at, g)
	return maxf(ts.font_get_glyph_size(rid, at, g).y - 2.0, 30.0) / 100.0


## Try another look on. Everything drawn after this uses it.
static func wear(i: int) -> void:
	look = posmod(i, LOOKS.size())
	_fits.clear()


static func width(s: String, scale_ := 1, role := "") -> float:
	return _fit(s, scale_, role)[2]


## How far the shadow falls: a pixel or two under small text, and hardly further under the big stuff.
static func _drop(scale_: int, d: int) -> float:
	return float(scale_) if scale_ < 3 else roundf((1.5 + scale_ * 0.15) * d) / d


## align: 0 left, 1 centre, 2 right. Capitals stand 7 * scale_ tall with their feet 8 * scale_ below y, whatever the font.
func txt(s: String, x: float, y: float, col := INK, scale_ := 1, align := 0, role := "") -> void:
	var f := _fit(s, scale_, role)
	var d: int = mini(fine, DETAIL[role if role != "" else _role(s, scale_)])
	var ox := floorf((x - f[2] * align * 0.5) * d) / d
	var oy := floorf(y * d) / d
	for pass_ in 2:
		var ink := Color(0.03, 0.01, 0.06, col.a * 0.9) if pass_ == 0 else col
		var at := Vector2(ox, oy) + (Vector2.ONE * _drop(scale_, d) if pass_ == 0 else Vector2.ZERO)
		if f[0] == null:
			draw_set_transform(at, 0, Vector2.ONE * scale_ / d)
			draw_string(font if d == 1 else font_fine, Vector2(0, 8 * d), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8 * d, ink)
		else:
			draw_set_transform(at + Vector2(0, 8 * scale_), 0, Vector2.ONE / d)
			draw_string(f[0], Vector2.ZERO, s, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1], ink)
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


## A question over everything else: a title and a short list, up and down to pick.
func ask(title: String, items: Array, row: int, back := "") -> void:
	var mid := size.x / 2
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.01, 0.06, 0.7))
	txt(title, mid, 70, YEL, 4, 1)
	for i in items.size():
		if i == row: draw_rect(Rect2(mid - 88, 122 + i * 24, 176, 22), HOT)
		txt(items[i], mid, 125 + i * 24, YEL if i == row else INK, 2, 1)
	txt(("UP/DOWN PICK    A CHOOSE" if Game.has_pad() else "W/S PICK    ENTER CHOOSE") + ("    " + back if back != "" else ""), mid, 136 + items.size() * 24, CYAN, 1, 1)


static func clock(t: float) -> String:
	return "%d:%02d.%02d" % [int(t) / 60, int(t) % 60, int(fmod(t, 1.0) * 100)]
