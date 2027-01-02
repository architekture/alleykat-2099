class_name PixelUI extends Control
## Immediate-mode drawing helpers. Everything is laid out on a 480x270 grid, the size the world is drawn at, but the screen is FINE times that,
## so letters can be sharper than the world behind them, still in hard pixels. DETAIL says how much, for each kind of text.

const INK := Color("f4ecd8")
const DIM := Color("8a7fa0")
const HOT := Color("ff3a9a")
const CYAN := Color("38e8ff")
const YEL := Color("ffe83a")
const DUSK := ["f2a024", "f0704e", "e2448a"]   # the save menu and the standings, from top to bottom: everything on them is cut out of one evening sky

## The fonts, by what they are for: [file in assets/fonts, size compared with the space the text has]. Text of scale 1 and 2 is "small", 3 and up is "loud"
## (numbers alone are "number"); the logo asks for "logo", the film for "card" and "name", and "name" is also anything written by hand.
## Small text comes in two: "accent" for subtitles and what is called out in a race (SKID, DRAFTING, the longer messages), "small" for everything else.
## tools/cut_fonts.py made both.
const FACES := {"number": ["Bangers", 1.15], "loud": ["Bangers", 1.15], "card": ["RubikGlitch", 1.0], "name": ["PermanentMarker", 1.1], "logo": ["FasterOne", 1.1],
	"small": ["Nunito700", 0.94], "accent": ["Sono", 0.96]}
static var plain := false            # our own letters for all small text: the laptop has too few pixels for any others
const CHUNKY := ["loud", "number", "logo", "card"]      # these get the gradient, above scale 2, see `_dotted`: yellow on a pink bar needs all of its yellow. Signs painted on something have no shadow and stay flat
const FINE := 4
const DETAIL := {"small": 4, "accent": 4, "number": 2, "loud": 2, "card": 4, "name": 4, "logo": 4}      # pixels of text to a pixel of the world
var fine := FINE                     # 1 for a screen inside the world: the laptop
static var font: Font                # our own letters
## Controller buttons, as they stand in assets/fonts/pads*.png (tools/pads_tex.py). In a string each is one character, see `buttons`. Named like Game.name_of.
const PADS := ["A", "B", "X", "Y", "LB", "RB", "LT", "RT", "BACK", "START", "GUIDE", "L3", "R3", "D-PAD UP", "D-PAD DOWN", "D-PAD LEFT", "D-PAD RIGHT", "D-PAD", "D-PAD UP/DOWN", "D-PAD LEFT/RIGHT",
	"L-STICK", "L-STICK UP", "L-STICK DOWN", "L-STICK LEFT", "L-STICK RIGHT", "R-STICK", "R-STICK UP", "R-STICK DOWN", "R-STICK LEFT", "R-STICK RIGHT"]
const PADS_AT := 0xE000              # where their characters start: nothing else lives there
const CELL := Vector2(18, 12)
const KEY_AT := 0xE100               # and a key of the keyboard is its name between these two, drawn as a key
const KEY_END := 0xE101
const POINTER := ["X", "XX", "XoX", "XooX", "XoooX", "XooooX", "XoooooX", "XooooooX", "XoooXXXXX", "XoXooX", "XX XooX", "X  XooX", "    XX"]
static var mouse := Vector2(-1, -1)  # the pointer on the canvas. Off it: put away until the mouse moves
var aim := Vector2(-1, -1)           # the same in our own units
var spots := []                      # everything you can click, as last drawn: [where, what it does]
var live := true                     # what is drawn now can be clicked: not so behind a popup
static var _sheets := []              # both sizes, kept: what is drawn must still be there when the frame is
static var _files := {}              # path -> [font, height of a capital per point]
static var _fits := {}               # what _fit worked out before


func _init(p_fine := FINE) -> void:
	fine = p_fine
	anchor_right = 1.0 / fine            # a quarter of the screen, drawn four times the size
	anchor_bottom = 1.0 / fine
	scale = Vector2.ONE * fine
	mouse_filter = MOUSE_FILTER_IGNORE
	material = ShaderMaterial.new()
	material.shader = preload("res://shaders/chunky.gdshader")


## "PRESS {A}" or "PRESS [ENTER]" with the button or the key in it instead of its name.
static func buttons(s: String) -> String:
	if s.contains("["): s = s.replace("[", char(KEY_AT)).replace("]", char(KEY_END))
	if not s.contains("{"): return s
	for i in PADS.size(): s = s.replace("{%s}" % PADS[i], char(PADS_AT + i))
	return s


static func _is_pad(c: int) -> bool:
	return c >= PADS_AT and c < PADS_AT + PADS.size()


## How many letters wide a button is.
static func _span(c: int) -> int:
	var id: String = PADS[c - PADS_AT]
	return 3 if id in ["LB", "RB", "LT", "RT", "L3", "R3"] or id.contains("STICK ") else 2


## Our own letters are 6 wide, and so is what a key needs around its name.
static func _letters(s: String) -> int:
	var n := s.length()
	for c in s:
		if _is_pad(c.unicode_at(0)): n += _span(c.unicode_at(0)) - 1
		elif c.unicode_at(0) == KEY_END: n -= 1
	return n


## Text cut up where the buttons and keys are: words and signs in turn, starting with words. A key still has KEY_AT in front.
static func _pieces(s: String) -> Array:
	var all := [""]
	for c in s:
		var k := c.unicode_at(0)
		if _is_pad(k): all.append_array([c, ""])
		elif k == KEY_AT: all.append(c)
		elif k == KEY_END: all.append("")
		else: all[-1] += c
	return all


static func _is_key(piece: String) -> bool:
	return piece.unicode_at(0) == KEY_AT


static func _role(s: String, scale_: int) -> String:
	return "small" if scale_ < 3 else ("number" if s.is_valid_int() else "loud")


## The font for a role, how big to set it so its capitals are as tall as ours at this scale, and how wide the text comes out.
static func _fit(s: String, scale_: int, role: String) -> Array:
	if role == "": role = _role(s, scale_)
	var f: Array = FACES[role]
	if plain and role in ["small", "accent"]:
		if font == null: font = load("res://assets/fonts/alley.fnt")
		return [null, 8, _letters(s) * 6 * scale_ - scale_]
	var key := [s, scale_, role]
	if _fits.has(key): return _fits[key]
	if _fits.size() > 300: _fits.clear()
	var k := face(f[0])
	var words := _pieces(s)
	var keys := words.filter(func(w: String) -> bool: return w != "" and _is_key(w)).size()
	var room := (_letters(s) + keys) * 6.0 * scale_               # never wider than our own letters would be
	if role == "logo": room = minf(room * 1.25, 452.0)             # nothing beside it to bump into but the edge of the screen
	var d: int = DETAIL[role]
	var pads := (_letters(s) - "".join(words.filter(func(w: String) -> bool: return w == "" or not _is_pad(w.unicode_at(0)))).length() + keys) * 6.0 * scale_
	var wide := func(size_: int) -> float:
		var sum := 0.0
		for w in words: if w != "" and not _is_pad(w.unicode_at(0)): sum += k[0].get_string_size(w.trim_prefix(char(KEY_AT)), HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x
		return pads * d + sum
	var size_ := maxi(6, roundi(7.0 * scale_ * f[1] / k[1] * d))      # in pixels of text
	while size_ > 6 and wide.call(size_) > room * d: size_ -= 1
	_fits[key] = [k[0], size_, wide.call(size_) / d]
	return _fits[key]


## One of assets/fonts, and the height of its capitals per point.
static func face(id: String) -> Array:
	if not _files.has(id):
		var file: FontFile = load("res://assets/fonts/%s.ttf" % id)
		file.antialiasing = TextServer.FONT_ANTIALIASING_NONE       # hard pixels, like everything else on this screen
		file.hinting = TextServer.HINTING_NONE
		file.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		file.generate_mipmaps = false
		file.oversampling = 1.0
		_files[id] = [file, _capital(file)]
	return _files[id]


## Height of a capital H as a share of the font size.
static func _capital(file: FontFile) -> float:
	var ts := TextServerManager.get_primary_interface()
	var rid: RID = file.get_rids()[0]
	var at := Vector2i(100, 0)
	var g := ts.font_get_glyph_index(rid, 100, "H".unicode_at(0), 0)
	ts.font_render_glyph(rid, at, g)
	return maxf(ts.font_get_glyph_size(rid, at, g).y - 2.0, 30.0) / 100.0


static func width(s: String, scale_ := 1, role := "") -> float:
	return _fit(s, scale_, role)[2]


## How far the shadow falls: a pixel or two under small text, and hardly further under the big stuff.
static func _drop(scale_: int, d: int) -> float:
	return float(scale_) if scale_ < 3 else roundf((1.5 + scale_ * 0.15) * d) / d


## align: 0 left, 1 centre, 2 right. Capitals stand 7 * scale_ tall with their feet 8 * scale_ below y, whatever the font.
func txt(s: String, x: float, y: float, col := INK, scale_ := 1, align := 0, role := "") -> void:
	var f := _fit(s, scale_, role)
	var kind := role if role != "" else _role(s, scale_)
	var d := mini(fine, DETAIL[kind])
	var ox := floorf((x - f[2] * align * 0.5) * d) / d
	var oy := floorf(y * d) / d
	for pass_ in 2:
		var ink := Color(0.03, 0.01, 0.06, col.a * 0.9) if pass_ == 0 else col
		var at := Vector2(ox, oy) + (Vector2.ONE * _drop(scale_, d) if pass_ == 0 else Vector2.ZERO)
		if f[0] == null:
			draw_set_transform(at, 0, Vector2.ONE * scale_)
			_letter(s, ink, pass_ == 0)
		elif kind in ["small", "accent"]: _typeset(s, at, f, scale_, d, ink, pass_ == 0)
		else:
			draw_set_transform(at + Vector2(0, 8 * scale_), 0, Vector2.ONE / d)
			draw_string(f[0], Vector2.ZERO, s, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1], ink if pass_ == 0 else _dotted(ink, kind, scale_, f[1]))
	draw_set_transform(Vector2.ZERO)


## The same round a point, for what moves or was put there by hand: any size in between, any angle. align as in `txt`, both ways round the middle of the letters.
func big(s: String, at: Vector2, scale_: float, col := INK, align := 1, role := "loud", tilt := 0.0, shadow := true) -> void:
	var f: Array = FACES[role]
	var d: int = mini(fine, DETAIL[role])
	var tall := _points(scale_, f, d)
	var foot := Vector2(big_width(s, scale_, role) * -0.5 * align, 3.5 * scale_)
	for pass_ in 2 if shadow else 1:
		var under := shadow and pass_ == 0
		draw_set_transform(at + foot.rotated(tilt) + (Vector2.ONE * _drop(maxi(roundi(scale_), 1), d) if under else Vector2.ZERO), tilt, Vector2.ONE / d)
		draw_string(face(f[0])[0], Vector2.ZERO, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Color(0.03, 0.01, 0.06, col.a * 0.9) if under else (_dotted(col, role, scale_, tall) if shadow else col))
	draw_set_transform(Vector2.ZERO)


## The ink for something big: darker towards its feet, in printed dots. The shader does that to whatever says how tall it is, and it says so in its alpha, which is never above 1 otherwise.
func _dotted(c: Color, role: String, scale_: float, size_: int) -> Color:
	if fine == 1 or scale_ < 2.2 or not role in CHUNKY: return c
	return Color(c.r, c.g, c.b, 10.0 + roundf(size_ * face(FACES[role][0])[1]) + clampf(c.a, 0.0, 1.0) * 0.5)


static func _points(scale_: float, f: Array, d: int) -> int:
	return maxi(6, roundi(7.0 * scale_ * f[1] / face(f[0])[1] * d))


static func big_width(s: String, scale_: float, role := "loud") -> float:
	var f: Array = FACES[role]
	return face(f[0])[0].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, _points(scale_, f, FINE)).x / FINE


## A strip of tape with something written on it in marker. No wider than `room`. `out`: how much of it is off the roll yet, 0..1.
func tape(s: String, at: Vector2, scale_: float, tilt := 0.0, out := 1.0, room := 999.0, paper := Color("efe3bd")) -> void:
	scale_ = minf(scale_, scale_ * (room - 14.0) / big_width(s, scale_, "name"))
	var half := Vector2(big_width(s, scale_, "name") / 2 + 7, 3.5 * scale_ + 4)
	var end := lerpf(-half.x, half.x, clampf(out, 0.2, 1.0))
	var strip := PackedVector2Array([Vector2(-half.x, -half.y), Vector2(end, -half.y)])
	for k in 5: strip.append(Vector2(end + (2.0 if k % 2 else -1.0), lerpf(-half.y, half.y, (k + 0.5) / 5)))      # torn off by hand
	strip.append_array([Vector2(end, half.y), Vector2(-half.x, half.y)])
	for k in 5: strip.append(Vector2(-half.x + (2.0 if k % 2 else -1.0), lerpf(half.y, -half.y, (k + 0.5) / 5)))
	draw_set_transform(at + Vector2(1.5, 1.5), tilt)
	draw_colored_polygon(strip, Color(0.03, 0.01, 0.06, 0.6))
	draw_set_transform(at, tilt)
	draw_colored_polygon(strip, paper)
	draw_set_transform(Vector2.ZERO)
	var some := s.left(floori(s.length() * out))
	if some != "": big(some, at + Vector2(-half.x + 7, 0).rotated(tilt), scale_, Color("1c1226"), 0, "name", tilt, false)


## A key of the keyboard, `wide` without what is around its name: light on top, with an edge below, so it stands out in a line of any color.
func _key(at: Vector2, wide: float, k: float, ink: Color, shadow: bool) -> void:
	var r := Rect2(at + Vector2(0, -1.0) * k, Vector2(wide + 5.0 * k, 11.0 * k))
	for q in [r.grow_individual(0, -0.5 * k, 0, -0.5 * k), r.grow_individual(-0.5 * k, 0, -0.5 * k, 0)]: draw_rect(q, ink if shadow else Color(0.62, 0.54, 0.46, ink.a))
	if not shadow: draw_rect(r.grow_individual(-0.5 * k, -0.5 * k, -0.5 * k, -2.0 * k), Color(INK, ink.a))


## Our own letters, and buttons between them.
func _letter(s: String, ink: Color, shadow: bool) -> void:
	var x := 0
	for words in _pieces(s):
		if words == "": continue
		var c: int = words.unicode_at(0)
		if _is_key(words):
			var n: int = words.length() - 1
			_key(Vector2(x, 0), n * 6 - 1, 1.0, ink, shadow)
			if not shadow: draw_string(font, Vector2(x + 2.5, 8), words.substr(1), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.11, 0.07, 0.15, ink.a))
			x += n * 6 + 6
			continue
		if not _is_pad(c):
			draw_string(font, Vector2(x, 8), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, ink)
			x += words.length() * 6
			continue
		draw_texture_rect_region(_sheet(1), Rect2(Vector2(x, -1), CELL), Rect2(Vector2((c - PADS_AT) * CELL.x, 0), CELL), ink if shadow else Color(1, 1, 1, ink.a))
		x += _span(c) * 6


## The same in one of the fonts for small text.
func _typeset(s: String, at: Vector2, f: Array, scale_: int, d: int, ink: Color, shadow: bool) -> void:
	for words in _pieces(s):
		if words == "": continue
		var c: int = words.unicode_at(0)
		if _is_key(words):
			var id: String = words.substr(1)
			var w: float = f[0].get_string_size(id, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1]).x / d
			draw_set_transform(at)
			_key(Vector2.ZERO, w, scale_, ink, shadow)
			draw_set_transform(at + Vector2(2.5, 8) * scale_, 0, Vector2.ONE / d)
			if not shadow: draw_string(f[0], Vector2.ZERO, id, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1], Color(0.11, 0.07, 0.15, ink.a))
			at.x += w + 6 * scale_
			continue
		if _is_pad(c):
			draw_set_transform(at)
			draw_texture_rect_region(_sheet(2), Rect2(Vector2(0, -scale_), CELL * scale_), Rect2(Vector2((c - PADS_AT) * CELL.x * 2, 0), CELL * 2), ink if shadow else Color(1, 1, 1, ink.a))
			at.x += _span(c) * 6 * scale_
			continue
		draw_set_transform(at + Vector2(0, 8 * scale_), 0, Vector2.ONE / d)
		draw_string(f[0], Vector2.ZERO, words, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1], ink)
		at.x += f[0].get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, f[1]).x / d


static func _sheet(d: int) -> Texture2D:
	if _sheets.is_empty(): _sheets = [load("res://assets/fonts/pads.png"), load("res://assets/fonts/pads2.png")]
	return _sheets[d - 1]


## Something to click. Lights up under the pointer: call it before drawing what is on it.
func spot(r: Rect2, what: Callable, glow := true) -> void:
	if not live: return
	spots.append([r, what])
	if glow and r.has_point(aim): draw_rect(r, Color(1, 1, 1, 0.13))


## Do what is under the pointer, if there is anything. The last thing drawn is on top.
func click() -> bool:
	aim = _aimed()
	for i in range(spots.size() - 1, -1, -1):
		if spots[i][0].has_point(aim):
			spots[i][1].call()
			return true
	return false


func _aimed() -> Vector2:
	return mouse / scale


## The mouse moves the pointer, anything else puts it away.
static func watch(e: InputEvent) -> void:
	if e is InputEventMouse: mouse = e.position
	elif Game.from_event(e) != "": mouse = Vector2(-1, -1)


## At the start of every _draw that has spots.
func fresh() -> void:
	spots.clear()
	live = true
	aim = _aimed()
	plain = fine == 1


## At the end of it: the arrow.
func pointer() -> void:
	if mouse.x < 0.0: return
	for y in POINTER.size():
		for x in POINTER[y].length():
			if POINTER[y][x] != " ": draw_rect(Rect2(aim.floor() + Vector2(x, y), Vector2.ONE), Color("120a1c") if POINTER[y][x] == "X" else INK)


## A row of prompts in the middle, each of them [text, what it does or null].
func prompts(items: Array, y: float, col := INK, mid := size.x / 2) -> void:
	var said := items.map(func(it: Array) -> String: return buttons(it[0]))
	var wide := 0.0
	for s in said: wide += width(s)
	var gap := clampf((size.x - 16.0 - wide) / maxi(items.size() - 1, 1), 6.0, 16.0)
	var x := mid - (wide + gap * (items.size() - 1)) / 2
	for i in items.size():
		var w := width(said[i])
		if items[i][1] != null: spot(Rect2(x - 4, y - 3, w + 8, 14), items[i][1])
		txt(said[i], x, y, col)
		x += w + gap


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


## A question over everything else: a title and a short list, up and down to pick. `choose` gets the number of the one that is clicked, or -1 for back.
func ask(title: String, items: Array, row: int, choose: Callable, back := "", veil := Color(0.03, 0.01, 0.06, 0.7)) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), veil)
	txt(title, size.x / 2, 70, YEL, 4, 1)
	choices(items, row, choose, back, 122)


## The list on its own, from y down.
func choices(items: Array, row: int, choose: Callable, back: String, y: float) -> void:
	var mid := size.x / 2
	for i in items.size():
		if i == row: draw_rect(Rect2(mid - 88, y + i * 24, 176, 22), HOT)
		spot(Rect2(mid - 88, y + i * 24, 176, 22), choose.bind(i))
		txt(items[i], mid, y + 3 + i * 24, YEL if i == row else INK, 2, 1, "loud")
	prompts([["{D-PAD UP/DOWN} PICK", null], ["{A} CHOOSE", choose.bind(row)]] if Game.has_pad() else [["[W][S] PICK", null], ["[ENTER] CHOOSE", choose.bind(row)]], y + 14 + items.size() * 24, CYAN)
	if back != "": prompts([[back, choose.bind(-1)]], y + 30 + items.size() * 24, CYAN)


## What is behind them: a sun going down over warm asphalt.
func seaside(r: Rect2) -> void:
	var floor_ := r.position.y + r.size.y * 0.72
	fade(Rect2(r.position, Vector2(r.size.x, floor_ - r.position.y)), Color("3cb4d2"), Color("ffcf96"))
	var wide := minf(r.size.y * 0.40, r.size.x * 0.36)          # never wider than what it is in
	var mid := Vector2(r.get_center().x, floor_ - wide * 0.55)
	for y in range(-int(wide), int(wide * 0.55), 2):
		if y > 0 and (y / 2) % 5 == 0: continue
		var half := sqrt(maxf(0.0, wide * wide - y * y))
		draw_rect(Rect2(mid.x - half, mid.y + y, half * 2, 2), Color("fff07a").lerp(Color("ff7a72"), (y + wide) / (wide * 1.55)))
	fade(Rect2(r.position.x, floor_, r.size.x, r.end.y - floor_), Color("f4807c"), Color("c8488c"))
	checks(Rect2(r.position.x, r.end.y - 16, r.size.x, 16), Color(INK, 0.16), 0.0)


static func dusk(k: float) -> Color:
	return Color(DUSK[0]).lerp(Color(DUSK[1]), k * 2.0) if k < 0.5 else Color(DUSK[1]).lerp(Color(DUSK[2]), k * 2.0 - 1.0)


func fade(r: Rect2, top: Color, low: Color) -> void:
	draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([top, top, low, low]))


## Checkers all over `r`, `along` pixels further to the right, cut off at its edges.
func checks(r: Rect2, c: Color, along: float) -> void:
	for row in ceili(r.size.y / 8.0):
		var x := fposmod(along, 16.0) - 16.0 + row % 2 * 8.0
		while x < r.size.x:
			draw_rect(Rect2(r.position + Vector2(x, row * 8.0), Vector2(8, 8)).intersection(r), c)
			x += 16.0


## A sunburst behind something you won.
func rays(mid: Vector2, long: float, turn: float, c: Color) -> void:
	if long <= 1.0: return
	for k in 12:
		var a := TAU * k / 12.0 + turn
		draw_colored_polygon(PackedVector2Array([mid, mid + Vector2.from_angle(a) * long, mid + Vector2.from_angle(a + TAU / 24.0) * long]), c)


## And the light on it, one sparkle after the other.
func glints(mid: Vector2, t: float, k_ := 1.0) -> void:
	for k in 5:
		var g := fmod(t * 1.3 + k * 0.37, 1.0)
		var long := 7.0 * sin(g * PI) * k_ if g < 0.5 else 0.0
		var at := mid + Vector2([-34, 26, 6, -20, 38][k], [-62, -84, -24, 46, 20][k])
		for d in [Vector2(long, 0), Vector2(0, long)]:
			var w: Vector2 = Vector2(d.y, d.x) * 0.16
			if long > 1.0: draw_colored_polygon(PackedVector2Array([at - d, at - w, at + d, at + w]), Color.WHITE)


static func clock(t: float) -> String:
	return "%d:%02d.%02d" % [int(t) / 60, int(t) % 60, int(fmod(t, 1.0) * 100)]
