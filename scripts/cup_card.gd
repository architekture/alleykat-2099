class_name CupCard extends PixelUI
## The title card of a cup: its name, its cities as a poster, and the medal you are here for. Same flat shapes as the loading screen.

## A landmark for every city, in a box of 100 x 100 standing on its lower edge. An outline as [x, y, ...] with y up, or first a letter:
## o a circle [x, y, radius], l a line [x, y, x, y, width], h an outline that is a hole.
const SIGNS := {
	"austin": [[4, 0, 96, 0, 96, 24, 4, 24], [34, 24, 66, 24, 66, 32, 50, 40, 34, 32], [39, 34, 61, 34, 61, 52, 39, 52], ["o", 50, 54, 13], [46, 66, 54, 66, 54, 76, 46, 76], ["l", 50, 74, 50, 92, 2.5], ["h", 45, 0, 55, 0, 55, 16, 45, 16], ["h", 12, 7, 32, 7, 32, 10, 12, 10], ["h", 68, 7, 88, 7, 88, 10, 68, 10], ["h", 12, 15, 32, 15, 32, 18, 12, 18], ["h", 68, 15, 88, 15, 88, 18, 68, 18]],
	"cdmx": [[22, 0, 78, 0, 78, 7, 22, 7], [32, 7, 68, 7, 68, 15, 32, 15], [44, 15, 56, 15, 54, 66, 46, 66], [40, 66, 60, 66, 62, 72, 38, 72], [46, 72, 54, 72, 52, 90, 48, 90], ["o", 50, 92, 3.5], [49, 80, 36, 97, 33, 88, 47, 76], [51, 80, 64, 97, 67, 88, 53, 76]],
	"la": [[24, 0, 76, 0, 76, 5, 24, 5], [28, 7, 72, 7, 72, 13, 28, 13], [28, 15, 72, 15, 72, 21, 28, 21], [28, 23, 72, 23, 72, 29, 28, 29], [28, 31, 72, 31, 72, 37, 28, 37], [28, 39, 72, 39, 72, 45, 28, 45], [28, 47, 72, 47, 72, 53, 28, 53], [28, 55, 72, 55, 72, 61, 28, 61], [36, 0, 64, 0, 64, 66, 36, 66], ["l", 50, 66, 50, 94, 3], ["l", 92, 0, 89, 40, 3], ["l", 89, 40, 76, 38, 3], ["l", 89, 40, 80, 48, 3], ["l", 89, 40, 90, 52, 3], ["l", 89, 40, 99, 46, 3], ["l", 89, 40, 100, 36, 3]],
	"nyc": [[22, 0, 78, 0, 78, 16, 22, 16], [30, 16, 70, 16, 70, 34, 30, 34], [36, 34, 64, 34, 64, 66, 36, 66], [41, 66, 59, 66, 59, 74, 41, 74], [45, 74, 55, 74, 53, 84, 47, 84], ["l", 50, 82, 50, 100, 2.5], ["h", 43, 6, 45, 6, 45, 60, 43, 60], ["h", 49, 6, 51, 6, 51, 60, 49, 60], ["h", 55, 6, 57, 6, 57, 60, 55, 60]],
	"tucson": [["l", 50, 0, 50, 84, 15], ["o", 50, 84, 7.5], ["l", 50, 30, 24, 30, 11], ["o", 24, 30, 5.5], ["l", 24, 30, 24, 60, 11], ["o", 24, 60, 5.5], ["l", 50, 42, 76, 42, 10], ["o", 76, 42, 5], ["l", 76, 42, 76, 70, 10], ["o", 76, 70, 5]],
	"seattle": [[36, 0, 42, 0, 49, 40, 48, 72, 45, 72, 45, 40], [64, 0, 58, 0, 51, 40, 52, 72, 55, 72, 55, 40], [34, 14, 66, 14, 66, 18, 34, 18], [18, 74, 50, 69, 82, 74, 72, 79, 28, 79], [32, 80, 68, 80, 56, 86, 44, 86], ["l", 50, 84, 50, 100, 2.5]],
	"barcelona": [[14, 0, 86, 0, 82, 34, 18, 34], [17, 30, 29, 30, 25, 74, 21, 74], [33, 30, 45, 30, 41, 88, 37, 88], [55, 30, 67, 30, 63, 88, 59, 88], [71, 30, 83, 30, 79, 74, 75, 74], [44, 30, 56, 30, 52, 96, 48, 96], ["l", 50, 90, 72, 97, 1.5], ["h", 44, 0, 56, 0, 56, 12, 50, 20, 44, 12], ["h", 22, 6, 32, 6, 32, 18, 27, 24, 22, 18], ["h", 68, 6, 78, 6, 78, 18, 73, 24, 68, 18]],
	"warsaw": [[8, 0, 92, 0, 92, 14, 8, 14], [18, 14, 30, 14, 30, 24, 18, 24], [70, 14, 82, 14, 82, 24, 70, 24], [32, 14, 68, 14, 68, 56, 32, 56], [37, 56, 63, 56, 63, 66, 37, 66], [42, 66, 58, 66, 55, 78, 45, 78], ["l", 50, 78, 50, 100, 2.5], ["h", 46, 57, 54, 57, 54, 64, 46, 64]],
	"rome": [[2, 0, 98, 0, 96, 34, 76, 34, 72, 48, 60, 48, 56, 62, 5, 62], ["h", 10, 6, 16, 6, 16, 16, 10, 16], ["h", 22, 6, 28, 6, 28, 16, 22, 16], ["h", 34, 6, 40, 6, 40, 16, 34, 16], ["h", 46, 6, 52, 6, 52, 16, 46, 16], ["h", 58, 6, 64, 6, 64, 16, 58, 16], ["h", 70, 6, 76, 6, 76, 16, 70, 16], ["h", 82, 6, 88, 6, 88, 16, 82, 16],
		["h", 11, 24, 17, 24, 17, 33, 11, 33], ["h", 23, 24, 29, 24, 29, 33, 23, 33], ["h", 35, 24, 41, 24, 41, 33, 35, 33], ["h", 47, 24, 53, 24, 53, 33, 47, 33], ["h", 59, 24, 65, 24, 65, 33, 59, 33], ["h", 12, 42, 17, 42, 17, 51, 12, 51], ["h", 24, 42, 29, 42, 29, 51, 24, 51], ["h", 36, 42, 41, 42, 41, 51, 36, 51]],
	"paris": [[8, 0, 24, 0, 36, 22, 64, 22, 76, 0, 92, 0, 68, 34, 57, 62, 52, 94, 48, 94, 43, 62, 32, 34], [26, 28, 74, 28, 74, 33, 26, 33], [39, 58, 61, 58, 61, 62, 39, 62], ["l", 50, 92, 50, 100, 2]],
	"kigali": [[10, 0, 90, 0, 90, 12, 10, 12], [14, 12, 86, 12, 80, 32, 66, 46, 50, 51, 34, 46, 20, 32], ["h", 17, 19, 83, 25, 83, 28, 17, 22], ["h", 22, 29, 76, 35, 75, 38, 23, 32], ["h", 31, 39, 67, 43, 65, 46, 32, 42], [80, 0, 98, 0, 98, 82, 80, 76], ["h", 84, 20, 94, 20, 94, 23, 84, 23], ["h", 84, 36, 94, 36, 94, 39, 84, 39], ["h", 84, 52, 94, 52, 94, 55, 84, 55]],
	"lisbon": [[6, 12, 94, 12, 94, 46, 90, 56, 10, 56, 6, 46], [18, 56, 82, 56, 78, 62, 22, 62], ["h", 12, 32, 27, 32, 27, 48, 12, 48], ["h", 32, 32, 47, 32, 47, 48, 32, 48], ["h", 53, 32, 68, 32, 68, 48, 53, 48], ["h", 73, 32, 88, 32, 88, 48, 73, 48], ["o", 28, 9, 9], ["o", 72, 9, 9], ["l", 44, 62, 62, 84, 2.5], ["l", 0, 85, 100, 85, 1.5]],
	"tokyo": [[14, 0, 26, 0, 38, 24, 62, 24, 74, 0, 86, 0, 66, 38, 56, 64, 52, 92, 48, 92, 44, 64, 34, 38], [33, 40, 67, 40, 67, 50, 33, 50], [43, 66, 57, 66, 57, 72, 43, 72], ["l", 50, 90, 50, 100, 2.5], ["h", 36, 44, 64, 44, 64, 46, 36, 46]],
	"seoul": [[43, 0, 57, 0, 54, 50, 46, 50], [34, 50, 66, 50, 70, 58, 66, 64, 34, 64, 30, 58], [40, 64, 60, 64, 57, 74, 43, 74], [47, 74, 53, 74, 51, 100, 49, 100], ["h", 34, 56, 66, 56, 66, 59, 34, 59]],
	"sf": [[18, 0, 26, 0, 27, 92, 19, 92], [36, 0, 44, 0, 43, 92, 35, 92], [20, 86, 42, 86, 42, 92, 20, 92], [20, 66, 42, 66, 42, 72, 20, 72], [20, 46, 42, 46, 42, 52, 20, 52], [0, 20, 100, 20, 100, 27, 0, 27], ["l", 31, 91, 56, 48, 2], ["l", 56, 48, 78, 32, 2], ["l", 78, 32, 100, 27, 2], ["l", 31, 91, 0, 44, 2], ["l", 52, 27, 52, 54, 1.2], ["l", 64, 27, 64, 42, 1.2], ["l", 76, 27, 76, 33, 1.2]],
	"jakarta": [[20, 0, 80, 0, 80, 6, 20, 6], [44, 6, 56, 6, 60, 14, 78, 22, 22, 22, 40, 14], [45, 22, 55, 22, 52.5, 80, 47.5, 80], [41, 80, 59, 80, 56, 86, 44, 86], [44, 86, 56, 86, 57, 92, 50, 100, 45, 93]],
	"hongkong": [[30, 0, 62, 0, 62, 52, 54, 62, 54, 78, 42, 92, 30, 78], ["l", 38, 86, 38, 100, 1.5], ["l", 45, 88, 45, 100, 1.5], ["h", 32, 2, 34, 2, 61, 38, 61, 41], ["h", 59, 2, 61, 2, 34, 40, 32, 40], ["h", 32, 42, 34, 42, 53, 68, 53, 71], [68, 0, 88, 0, 88, 66, 84, 72, 72, 72, 68, 66], [6, 0, 24, 0, 24, 44, 6, 44], ["h", 72, 10, 84, 10, 84, 12, 72, 12], ["h", 72, 24, 84, 24, 84, 26, 72, 26], ["h", 72, 38, 84, 38, 84, 40, 72, 40], ["h", 72, 52, 84, 52, 84, 54, 72, 54]],
	"valparaiso": [[0, 0, 100, 0, 100, 8, 0, 8], [4, 8, 32, 8, 32, 32, 18, 42, 4, 32], [36, 8, 64, 8, 64, 52, 50, 63, 36, 52], [68, 8, 96, 8, 96, 72, 82, 84, 68, 72], ["h", 10, 15, 16, 15, 16, 24, 10, 24], ["h", 20, 15, 26, 15, 26, 24, 20, 24], ["h", 42, 36, 48, 36, 48, 45, 42, 45], ["h", 52, 36, 58, 36, 58, 45, 52, 45], ["h", 42, 16, 48, 16, 48, 25, 42, 25], ["h", 52, 16, 58, 16, 58, 25, 52, 25], ["h", 74, 56, 80, 56, 80, 65, 74, 65], ["h", 84, 56, 90, 56, 90, 65, 84, 65], ["h", 74, 34, 80, 34, 80, 43, 74, 43], ["h", 84, 34, 90, 34, 90, 43, 84, 43]],
	"melbourne": [[2, 0, 98, 0, 98, 26, 2, 26], [28, 26, 72, 26, 72, 42, 28, 42], [34, 42, 66, 42, 64, 54, 57, 64, 50, 67, 43, 64, 36, 54], ["l", 50, 66, 50, 82, 2.5], [4, 26, 16, 26, 14, 36, 10, 40, 6, 36], [84, 26, 96, 26, 94, 36, 90, 40, 86, 36], ["h", 38, 0, 62, 0, 62, 16, 56, 25, 50, 28, 44, 25, 38, 16], ["h", 46, 32, 54, 32, 54, 38, 46, 38], ["h", 8, 8, 30, 8, 30, 12, 8, 12], ["h", 70, 8, 92, 8, 92, 12, 70, 12]],
	"london": [[34, 0, 66, 0, 66, 60, 34, 60], [31, 56, 69, 56, 69, 78, 31, 78], [36, 78, 64, 78, 54, 94, 46, 94], ["l", 50, 92, 50, 100, 2.5], ["h", 42, 6, 44, 6, 44, 50, 42, 50], ["h", 49, 6, 51, 6, 51, 50, 49, 50], ["h", 56, 6, 58, 6, 58, 50, 56, 50], ["o!", 50, 67, 8]],
	"montreal": [[4, 0, 66, 0, 62, 14, 50, 20, 20, 20, 8, 14], [54, 0, 90, 0, 80, 30, 62, 62, 40, 88, 32, 88, 32, 82, 50, 56, 60, 28], ["l", 34, 84, 20, 18, 1.2], ["l", 34, 84, 30, 18, 1.2], ["l", 34, 84, 42, 18, 1.2], ["h", 10, 7, 60, 7, 60, 10, 10, 10]],
	"milan": [[6, 0, 94, 0, 94, 26, 50, 58, 6, 26], [4, 0, 12, 0, 12, 40, 8, 52, 4, 40], [22, 0, 30, 0, 30, 50, 26, 62, 22, 50], [38, 0, 46, 0, 46, 60, 42, 74, 38, 60], [54, 0, 62, 0, 62, 60, 58, 74, 54, 60], [70, 0, 78, 0, 78, 50, 74, 62, 70, 50], [88, 0, 96, 0, 96, 40, 92, 52, 88, 40], [47, 50, 53, 50, 51, 98, 49, 98], ["h", 45, 0, 55, 0, 55, 14, 50, 22, 45, 14], ["h", 32, 0, 37, 0, 37, 10, 34, 15, 32, 10], ["h", 63, 0, 68, 0, 68, 10, 66, 15, 63, 10]],
	"pittsburgh": [[32, 0, 68, 0, 68, 78, 32, 78], [32, 76, 38, 76, 35, 94, 32, 88], [68, 76, 62, 76, 65, 94, 68, 88], [42, 76, 48, 76, 45, 88], [52, 76, 58, 76, 55, 88], [6, 0, 28, 0, 28, 24, 6, 24], [6, 22, 12, 22, 9, 34], [22, 22, 28, 22, 25, 34], [72, 0, 94, 0, 94, 24, 72, 24], [72, 22, 78, 22, 75, 34], [88, 22, 94, 22, 91, 34], ["h", 41, 4, 43, 4, 43, 72, 41, 72], ["h", 49, 4, 51, 4, 51, 72, 49, 72], ["h", 57, 4, 59, 4, 59, 72, 57, 72]],
	"bogota": [[0, 0, 100, 0, 84, 26, 70, 40, 58, 50, 40, 50, 26, 34, 12, 20], [40, 48, 56, 48, 56, 78, 48, 90, 40, 78], [56, 48, 74, 40, 74, 58, 66, 64, 56, 62], ["l", 48, 88, 48, 100, 2], ["l", 45, 96, 51, 96, 2], ["h", 45, 50, 51, 50, 51, 60, 45, 60], ["h", 45, 68, 51, 68, 51, 75, 45, 75], ["l", 4, 40, 40, 74, 1.2]]}
const NIGHT := Color("150a26")
const FLOOR := 248.0                 # below it: the black strip with the names of the cities

var cup: String
var t := 0.0                         # seconds since it landed
var dark := 0.0                      # 1: lights out
var medal: GearView


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), NIGHT)
	call("_" + cup)
	var c: Array = Cup.ALL[cup].COLORS
	var jolt := exp(-t * 9.0)
	if medal: draw_texture_rect(medal.get_texture(), Rect2(332, -8, 144, 216), false)
	var words: PackedStringArray = {"flat": ["FLAT", "BROKE"], "rolling": ["ROLLING", "BLACKOUT"], "hills": ["HILLS", "TO PAY"], "grime": ["GRIME", "TRIALS"]}[cup]
	var tall := minf(6.6, 6.6 * 250.0 / maxf(big_width(words[0], 6.6), big_width(words[1], 6.6))) * (1.0 + 0.55 * jolt)
	var shake := Vector2(sin(t * 95.0), cos(t * 71.0)) * 4.0 * jolt
	for k in 2:
		var at := Vector2(168, 34 + k * 47) + shake
		for w in 8: big(words[k], at + Vector2.from_angle(w * TAU / 8) * 2.2, tall, NIGHT, 1, "loud", -0.05, false)      # an edge, so it stands out in front of anything
		big(words[k], at, tall, Color.WHITE.lerp(INK if k == 0 else Color(c[0]), minf(t * 5.0, 1.0)), 1, "loud", -0.05)
	var kind: String = {"flat": "CUP", "rolling": "INVITATIONAL", "hills": "CHALLENGE", "grime": ""}[cup]
	if kind and t > 0.22: tape(kind, Vector2(168, 116) + shake, 2.6 * (1.0 + 0.5 * exp(-(t - 0.22) * 16.0)), -0.05, 1.0, 999.0, Color(c[1]))
	draw_rect(Rect2(0, FLOOR, size.x, size.y - FLOOR), Color.BLACK)
	draw_rect(Rect2(0, FLOOR, size.x, 1), Color(c[0]))
	var names: Array = Cup.ALL[cup].CITIES.map(func(id: String) -> String: return CityMap.info(CityMap.LEVELS.find(id)).NAME)
	var wide := 0.0
	for s in names: wide += big_width(s, 1.1, "small")
	var x := size.x / 2 - (wide + 18.0 * (names.size() - 1)) / 2
	for s in names:
		big(s, Vector2(x, FLOOR + 11.5), 1.1, Color(c[1]).lerp(INK, 0.4), 0, "small")
		x += big_width(s, 1.1, "small") + 18.0
	if t < 0.12: draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.5 * (1.0 - t / 0.12)))
	if dark > 0.0: draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, dark))


## foot: the middle of where it stands.
func _sign(id: String, foot: Vector2, tall: float, ink: Color, hole: Color, tilt := 0.0) -> void:
	draw_set_transform(foot, tilt, Vector2.ONE * tall / 100.0)
	for piece: Array in SIGNS[id]:
		var kind: String = piece[0] if piece[0] is String else ""
		var n: Array = piece.slice(1) if kind else piece
		if kind.begins_with("o"): draw_circle(Vector2(n[0] - 50.0, -n[1]), n[2], hole if kind == "o!" else ink)
		elif kind == "l": draw_line(Vector2(n[0] - 50.0, -n[1]), Vector2(n[2] - 50.0, -n[3]), ink, n[4])
		else:
			var p := PackedVector2Array()
			for i in range(0, n.size(), 2): p.append(Vector2(n[i] - 50.0, -n[i + 1]))
			draw_colored_polygon(p, hole if kind == "h" else ink)
	draw_set_transform(Vector2.ZERO)


func _shape(n: Array, c: Color) -> void:
	var p := PackedVector2Array()
	for i in range(0, n.size(), 2): p.append(Vector2(n[i], n[i + 1]))
	draw_colored_polygon(p, c)


## Printed dots along an edge, smaller the further away from it.
func _dots(y: float, rows: int, up: float, c: Color, step := 7.0) -> void:
	for j in rows: for i in ceili(size.x / step) + 1: draw_circle(Vector2((i + 0.5 * (j % 2)) * step, y - up * j * step * 0.8), step * 0.6 * (1.0 - float(j) / rows), c)


## Where the six stand, side by side to the left of the medal.
func _spot(k: int) -> float:
	return 32.0 + k * 57.0


# ---------------------------------------------------------------- one for each cup
## Six skylines over a pawnshop that has seen all of them come in.
func _flat() -> void:
	draw_rect(Rect2(0, 0, 480, 110), Color("3c1450"))
	draw_rect(Rect2(0, 110, 480, 90), Color("8c2458"))
	_dots(110, 7, 1.0, Color("8c2458"))
	draw_circle(Vector2(404, 128), 66, Color("ff7a4a"))
	for k in 5: draw_rect(Rect2(336, 134 + k * 12, 140, 2 + k), Color("8c2458"))
	for k in 34:                                                           # everything else in town
		var h := 14.0 + fmod(k * 37.0, 29.0)
		draw_rect(Rect2(k * 15.0 - 6, 196 - h, 13.0, h), Color("5c1a50"))
	for k in 6: _sign(Cup.ALL.flat.CITIES[k], Vector2(_spot(k), 196), [60, 62, 58, 68, 58, 74][k], Color("24103c"), Color("ffb84a"))
	draw_rect(Rect2(0, 190, 480, 58), Color("7a2030"))                      # the shop
	for j in 6: for i in 26: draw_rect(Rect2(i * 20.0 - 10.0 * (j % 2), 190 + j * 10.0, 19, 9), Color("8a2a38") if (i * 7 + j * 3) % 5 else Color("6c1a2c"))
	draw_rect(Rect2(8, 188, 322, 15), Color("1c1030"))
	draw_rect(Rect2(8, 202, 322, 1.5), Color("ff4a58"))
	txt("LOANS    WATCHES    BIKES    REGRETS", 169, 191, Color("ffd890"), 1, 1)
	var pane := Color("ffcf6a")
	for w in [[14, 96], [116, 100], [222, 102]]:                            # three windows, and what people left in them
		draw_rect(Rect2(w[0], 207, w[1], 36), Color("1c1030"))
		draw_rect(Rect2(w[0] + 2, 209, w[1] - 4, 32), pane)
		draw_rect(Rect2(w[0] + 2, 234, w[1] - 4, 7), Color("c8702c"))
	var S := Color("2c1640")
	for x in [34, 66]:                                                     # a bicycle, less one owner
		draw_arc(Vector2(x, 226), 8.5, 0, TAU, 20, S, 2.0)
	for l in [[34, 226, 42, 215], [42, 215, 58, 215], [58, 215, 48, 226], [48, 226, 34, 226], [48, 226, 41, 212], [66, 226, 57, 211], [38, 212, 45, 212], [57, 211, 62, 211]]: draw_line(Vector2(l[0], l[1]), Vector2(l[2], l[3]), S, 1.8)
	_tag(Vector2(92, 218), "$45")
	draw_circle(Vector2(133, 229), 7, S)                                   # a guitar
	draw_circle(Vector2(139, 223), 5, S)
	draw_line(Vector2(139, 223), Vector2(152, 211), S, 2.4)
	draw_rect(Rect2(164, 219, 26, 15), S)                                  # a boombox
	for x in [170, 184]: draw_circle(Vector2(x, 227), 4.2, pane)
	draw_arc(Vector2(177, 219), 8, PI, TAU, 10, S, 1.6)
	_tag(Vector2(203, 218), "$20")
	_shape([236, 214, 254, 214, 251, 225, 247, 228, 247, 231, 252, 234, 238, 234, 243, 231, 243, 228, 239, 225], S)      # somebody's trophy
	draw_arc(Vector2(276, 224), 6.5, PI, TAU, 12, S, 3.0)                   # a U-lock
	for x in [269.5, 282.5]: draw_line(Vector2(x, 223), Vector2(x, 231), S, 3.0)
	draw_line(Vector2(266, 231), Vector2(286, 231), S, 4.0)
	_tag(Vector2(308, 218), "$2")
	var on := 1.0 if fmod(t * 1.7, 1.0) > 0.12 or t > 2.6 else 0.35
	for p in [[352, 214], [368, 214], [360, 228]]:                          # the three balls
		draw_line(Vector2(360, 200), Vector2(p[0], p[1]), Color("c8902c"), 1.5)
		draw_circle(Vector2(p[0], p[1]), 6.5, Color("ffc83a"))
		draw_circle(Vector2(p[0] - 2, p[1] - 2), 1.8, Color("fff0b0"))
	draw_rect(Rect2(384, 206, 84, 34), Color("1c1030"))
	draw_rect(Rect2(386, 208, 80, 30), Color(1.0, 0.29, 0.35, on), false, 1.5)
	big("PAWN", Vector2(426, 223.5), 2.9, Color(Color("ff8ac4"), on), 1, "loud", 0.0, false)


func _tag(at: Vector2, s: String) -> void:
	draw_set_transform(at, -0.10)
	draw_rect(Rect2(-10, -6, 20, 12), Color("f4ecd8"))
	draw_set_transform(Vector2.ZERO)
	big(s, at + Vector2(0, 0.3), 1.0, Color("c2271f"), 1, "loud", -0.10, false)


## Rooftops at dusk, and the power going out from one side to the other.
func _rolling() -> void:
	var out := (t - 0.45) / 1.7 * 520.0 - 20.0                             # how far it has got
	draw_rect(Rect2(0, 0, 480, 250), Color("2c1a4c"))
	draw_rect(Rect2(0, 140, 480, 110), Color("6a3458"))
	_dots(140, 8, 1.0, Color("6a3458"))
	draw_circle(Vector2(404, 96), 58, Color("f0c878"))
	draw_circle(Vector2(384, 84), 9, Color("d8a85c"))
	draw_circle(Vector2(424, 118), 13, Color("d8a85c"))
	var at := clampf(out, 0.0, 480.0)
	draw_rect(Rect2(0, 0, at, 250), Color(0.03, 0.01, 0.08, 0.46))
	var wall := func(x: float, lit: Color, dark: Color) -> Color: return dark if x < out else lit
	for k in 20:                                                           # the far side of the river
		var h := 20.0 + fmod(k * 53.0, 31.0)
		var x := k * 25.0 - 8.0
		var c: Color = wall.call(x + 12, Color("4a2850"), Color("120a22"))
		draw_rect(Rect2(x, 210 - h, 24, h), c)
		_shape([x - 1, 210 - h, x + 12, 201 - h, x + 25, 210 - h], c)
		if x + 12 >= out: for w in 4: draw_rect(Rect2(x + 4 + (w % 2) * 10, 214 - h + (w / 2) * 11, 5, 6), Color("ffb84a"))
	for k in 6:
		var x := _spot(k)
		_sign(Cup.ALL.rolling.CITIES[k], Vector2(x, 218), [84, 82, 64, 92, 74, 60][k], wall.call(x, Color("a84c3c"), Color("08040f")), wall.call(x, Color("ffe28a"), Color("1a1030")))
	for k in 13:                                                           # and this one: chimneys, cats
		var x := k * 40.0 - 20.0
		var h := 26.0 + fmod(k * 29.0, 15.0)
		var dark := x + 20 < out
		_shape([x, 250, x, 250 - h, x + 20, 238 - h, x + 40, 250 - h, x + 40, 250], Color("050209") if dark else Color("341a40"))
		draw_rect(Rect2(x + 27, 236 - h, 5, 11), Color("050209") if dark else Color("341a40"))
		for w in 3: draw_rect(Rect2(x + 6 + w * 11, 256 - h, 6, 9), Color("140c22") if dark else [Color("ffd21e"), Color("ff9a1e"), Color("ffe28a")][(k + w) % 3])
	if out > -10.0 and out < 480.0:                                         # where it is right now
		draw_rect(Rect2(out - 2, 120, 3, 128), Color(1.0, 0.95, 0.7, 0.35 + 0.3 * sin(t * 80.0)))
	if out > 330.0:                                                        # somebody is still up
		for e in [-2.6, 2.6]: draw_circle(Vector2(300 + e, 209), 1.5, Color("ffe83a") if fmod(t, 1.9) > 0.14 else Color("050209"))
		_shape([293, 224, 294, 206, 296, 201, 298.5, 205, 301.5, 205, 304, 201, 306, 206, 307, 224], Color("050209"))
		for e in [-2.4, 2.4]: draw_circle(Vector2(300 + e, 209), 1.4, Color("ffe83a") if fmod(t, 1.9) > 0.14 else Color("050209"))


## Every hill is a bill, and they are all steep.
func _hills() -> void:
	draw_rect(Rect2(0, 0, 480, 250), Color("0e4a5c"))
	draw_rect(Rect2(0, 92, 480, 160), Color("2a8a8c"))
	_dots(92, 7, 1.0, Color("2a8a8c"))
	draw_circle(Vector2(404, 100), 60, Color("ff9a72"))
	var rise := func(k: int) -> float: return 60.0 * exp(-maxf(t - 0.05 - k * 0.07, 0.0) * 9.0) if t > 0.05 + k * 0.07 else 60.0      # they shove each other up
	var ink := Color("123040")
	# [outline of the top edge from left to right, paper, what it says and where, the ones standing on it: city, x, size]
	var bills := [[[0, 170, 96, 190, 212, 160, 352, 200, 480, 150], "f0d8c0", [], [[2, 178, 48], [3, 242, 50]]],
		[[0, 192, 78, 176, 168, 212, 300, 172, 480, 218], "f4b8b0", [], [[1, 92, 60], [4, 304, 80]]],
		[[0, 218, 40, 200, 150, 214, 262, 226, 372, 200, 480, 178], "bfe4dc", [["PAST DUE", 432, 204, 2.4, -0.20]], [[0, 36, 76], [5, 344, 54]]],
		[[0, 222, 130, 236, 262, 204, 400, 238, 480, 214], "f8f0d8", [], []]]
	for k in bills.size():
		var up: float = rise.call(k)
		var top: Array = bills[k][0]
		var paper := Color(bills[k][1])
		for s in bills[k][3]:
			var y := _along(top, s[1]) + up
			_sign(Cup.ALL.hills.CITIES[s[0]], Vector2(s[1], y + 7), s[2], ink if k > 0 else Color("1c4a58"), Color("ffd27a"))
		var p := []
		for i in top.size(): p.append(top[i] + (up if i % 2 else 0.0))
		_shape(p + [480, 330, 0, 330], paper.darkened(0.35))
		for i in range(1, p.size(), 2): p[i] += 2.0
		_shape(p + [480, 330, 0, 330], paper)
		for row in 5:                                                      # ruled, and filled in
			for i in range(0, top.size() - 2, 2):
				var a := Vector2(p[i], p[i + 1] + 10 + row * 9)
				var b := Vector2(p[i + 2], p[i + 3] + 10 + row * 9)
				draw_line(a, b, Color(paper.darkened(0.30), 0.8), 1.0)
				if row < 4: for q in 3: draw_line(a.lerp(b, 0.08 + q * 0.30) + Vector2(0, -3.5), a.lerp(b, 0.08 + q * 0.30 + 0.05 + 0.04 * ((q + row + i) % 4)) + Vector2(0, -3.5), Color(ink, 0.42), 2.0)
		for w in bills[k][2]: _stamp(w[0], Vector2(w[1], w[2] + up), w[3], w[4], t - 0.70)
	_stamp("AMOUNT DUE: YOUR LEGS", Vector2(66, 237), 1.1, 0.10, t - 0.45)
	_stamp("FINAL NOTICE", Vector2(238, 228), 2.2, -0.20, t - 0.95)


func _along(line: Array, x: float) -> float:
	for i in range(0, line.size() - 2, 2): if x <= line[i + 2]: return lerpf(line[i + 1], line[i + 3], (x - line[i]) / float(line[i + 2] - line[i]))
	return line[-1]


## since: seconds since it came down.
func _stamp(s: String, at: Vector2, scale_: float, tilt: float, since: float) -> void:
	if since < 0.0: return
	scale_ *= 1.0 + 0.9 * exp(-since * 22.0)
	var red := Color("d8283c")
	var half := Vector2(big_width(s, scale_) / 2 + 5, 3.5 * scale_ + 3.5)
	draw_set_transform(at, tilt)
	draw_rect(Rect2(-half, half * 2), red, false, 1.4)
	draw_set_transform(Vector2.ZERO)
	big(s, at, scale_, red, 1, "loud", tilt, false)


## One poster a city, pasted over years of others.
func _grime() -> void:
	for j in 25:
		for i in 26:
			var dice := (i * 31 + j * 17 + i * j * 7) % 9
			draw_rect(Rect2(i * 20.0 - 10.0 * (j % 2), j * 10.0, 19, 9), Color("3a2a48").lightened(0.02 * dice) if dice else Color("4c3a34"))
	_dots(0, 11, -1.0, Color(NIGHT, 0.55), 9.0)
	for s in [[60, 150, 90, 60, 0.12, "5a4a6a"], [200, 140, 120, 70, -0.08, "4a5a5a"], [330, 160, 100, 80, 0.1, "6a5a4a"], [440, 170, 90, 110, -0.06, "4c4666"]]: _paste(Vector2(s[0], s[1]), Vector2(s[2], s[3]), s[4], Color(s[5]), int(s[0]))      # last year's
	var paper := ["f0b43c", "d8485c", "8ad0e0", "e8dcc0", "a8ee3a", "b87aff"]
	for k in 6:
		var down := 0.0 if t > 0.10 + k * 0.06 else 1.0                       # slapped on one after the other
		if down > 0.0: continue
		var since := t - 0.10 - k * 0.06
		var at := Vector2(_spot(k) + 2, 190 + [4, -5, 3, -3, 6, -2][k])
		var tilt: float = [-0.07, 0.05, -0.03, 0.08, -0.05, 0.06][k] + 0.15 * exp(-since * 16.0)
		var c := Color(paper[k])
		_paste(at, Vector2(58, 88), tilt, c, k * 5 + 1)
		_sign(Cup.ALL.grime.CITIES[k], at + Vector2(0, 26).rotated(tilt), 52, Color("1c1226"), c.lightened(0.35), tilt)
		var name_: String = CityMap.info(CityMap.LEVELS.find(Cup.ALL.grime.CITIES[k])).NAME
		big(name_, at + Vector2(0, 34).rotated(tilt), minf(1.5, 1.5 * 48.0 / big_width(name_, 1.5)), Color("1c1226"), 1, "loud", tilt, false)
		for d in 3:                                                        # and what has run down it since
			var x := -20.0 + (d * 17 + k * 11) % 41
			var long := 14.0 + (d * 13 + k * 7) % 22
			draw_line(at + Vector2(x, -43).rotated(tilt), at + Vector2(x, -43 + long).rotated(tilt), Color(0.10, 0.05, 0.10, 0.30), 1.6)
	_paste(Vector2(420, 222), Vector2(96, 34), 0.04, Color("f4ecd8"), 9)
	big("POST NO BILLS", Vector2(420, 222), 1.7, Color("1c1226"), 1, "loud", 0.04, false)
	for l in [[372, 236, 466, 206], [374, 212, 468, 236]]: draw_line(Vector2(l[0], l[1]), Vector2(l[2], l[3]), Color("a8ee3a"), 3.0)      # not everybody agrees


## A sheet of paper with torn edges and a corner that has had enough.
func _paste(mid: Vector2, wide: Vector2, tilt: float, c: Color, seed_: int) -> void:
	var h := wide / 2
	var p := PackedVector2Array()
	var rough := func(i: int) -> float: return ((i * 37 + seed_ * 53) % 7) / 7.0 * 2.6
	for i in 8: p.append(Vector2(lerpf(-h.x, h.x - 9, i / 7.0), -h.y + rough.call(i)))
	p.append(Vector2(h.x - rough.call(3), -h.y + 10))
	for i in 7: p.append(Vector2(h.x - rough.call(i + 11), lerpf(-h.y + 18, h.y, i / 6.0)))
	for i in 8: p.append(Vector2(lerpf(h.x - 3, -h.x + 3, i / 7.0), h.y - rough.call(i + 23)))
	for i in 6: p.append(Vector2(-h.x + rough.call(i + 41), lerpf(h.y - 6, -h.y + 6, i / 5.0)))
	draw_set_transform(mid + Vector2(2, 2), tilt)
	draw_colored_polygon(p, Color(0.03, 0.01, 0.06, 0.55))
	draw_set_transform(mid, tilt)
	draw_colored_polygon(p, c)
	draw_colored_polygon(PackedVector2Array([Vector2(h.x - 9, -h.y + 2), Vector2(h.x - 3, -h.y + 10), Vector2(h.x - 12, -h.y + 11)]), c.darkened(0.35))
	draw_set_transform(Vector2.ZERO)
