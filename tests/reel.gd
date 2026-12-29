extends Film
## Films the teaser and the trailer: teaser | trailer. Record them with tools/record.sh, or look at stills of a part of one:
## godot --path . --fixed-fps 60 --disable-vsync res://tests/reel.tscn -- teaser --test, with STILLS=<folder>, and FROM, TO (seconds) and EVERY (frames) if you like.
## A timeline is a list of shots, one after another, measured in bars of the song under them. Riding shots are the film's own (scripts/film.gd) and a few more.

const FPS := 60.0
const FITS := {      # who wears and rides what
	"gus": {"FRAME": 0, "BARS": 0, "RIMS": 3, "CRANKS": 0, "CHAIN": 0, "TIRES": 3, "TOP": 0, "HEADWEAR": 0, "BOTTOM": 0, "SHOES": 0, "BAG": 0},
	"vik": {"FRAME": 7, "BARS": 1, "RIMS": 8, "CRANKS": 6, "CHAIN": 1, "TIRES": 5, "TOP": 36, "HEADWEAR": 16, "BOTTOM": 20, "SHOES": 1, "BAG": 5},
	"sol": {"FRAME": 8, "BARS": 0, "RIMS": 6, "CRANKS": 5, "CHAIN": 7, "TIRES": 6, "TOP": 21, "HEADWEAR": 35, "BOTTOM": 23, "SHOES": 3, "BAG": 2},
	"mina": {"FRAME": 14, "BARS": 1, "RIMS": 5, "CRANKS": 7, "CHAIN": 3, "TIRES": 10, "TOP": 2, "HEADWEAR": 13, "BOTTOM": 4, "SHOES": 18, "BAG": 4},
	"odarka": {"FRAME": 13, "BARS": 2, "RIMS": 9, "CRANKS": 2, "CHAIN": 6, "TIRES": 9, "TOP": 28, "HEADWEAR": 35, "BOTTOM": 13, "SHOES": 2, "BAG": 13},
	"walker": {"FRAME": 16, "BARS": 1, "RIMS": 4, "CRANKS": 8, "CHAIN": 4, "TIRES": 4, "TOP": 34, "HEADWEAR": 35, "BOTTOM": 21, "SHOES": 9, "BAG": 12}}
const INKS := {"gus": Color("ffe83a"), "vik": Color("38e8ff"), "sol": Color("ff3a9a"), "mina": Color("a8ff48"), "odarka": Color("b07aff"), "walker": Color("ffb03a")}
const HOME := {"gus": ["austin", 5, 0.1], "vik": ["nyc", 4, 0.15], "sol": ["tucson", 10, 0.1], "mina": ["sf", 11, 0.04], "odarka": ["warsaw", 6, 0.0], "walker": ["seattle", 8, 0.1]}
const SIX := [[0.0, 2.6], [1.6, 4.2], [2.6, 1.0], [-2.2, 3.6], [-3.0, 1.2], [-5.0, 2.6]]      # all of them together, as PACK in the film
const STAGE := ["eye", "low", "slam", "rise", "swing", "walk", "fit"]      # shots of somebody on foot
const IMPACT := "shader_type canvas_item; uniform sampler2D screen : hint_screen_texture, filter_nearest; void fragment() { float v = dot(texture(screen, SCREEN_UV).rgb, vec3(0.3, 0.6, 0.1)); COLOR = vec4(v > 0.30 ? vec3(0.03, 0.01, 0.06) : vec3(0.96, 0.93, 0.85), 1.0); }"

var what: String = Game.args[0]
var items := []                      # {at, long: seconds, shot, ...}
var now := -1
var frame := 0
var sec := 0.0
var bar := 1.0                       # seconds, in the song under the shots being added
var song := ""
var jumps := []                      # [seconds, seconds into the song]: where the song skips to another place, on the bar
var panels := Panels.new()
var track := AudioStreamPlayer.new()
var voice := AudioStreamPlayer.new()
var ink := Ink.new()
var impact := ColorRect.new()
var menu: Menu
var credits: Credits
var rigs := []                       # whoever is on foot
var spot := Vector3.ZERO             # where, and which way is ahead
var ahead := Vector3.FORWARD
var pose_from := 0.0                 # when they struck a pose
var stills := OS.get_environment("STILLS")
var every := maxi(1, int(OS.get_environment("EVERY")))
var to := INF


## Everybody's eyes at once: slanted panels, each with a camera of its own on one of the people on foot.
class Panels extends PixelUI:
	const ORDER := [4, 1, 2, 3, 0, 5]                              # which place in the grid is hit next
	var reel: Node
	var views := []

	func _process(_dt: float) -> void: queue_redraw()

	func open() -> void:
		for r in reel.rigs:
			var v := SubViewport.new()
			v.size = Vector2i(480, 270)                               # pixels as big as the world's
			v.scaling_3d_scale = 1.0
			v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			v.add_child(Camera3D.new())
			add_child(v)
			views.append(v)

	func close() -> void:
		for v in views: v.queue_free()
		views.clear()

	## Up close, creeping closer.
	func close_in(k: float) -> void:
		for i in views.size():
			var cam: Camera3D = views[i].get_child(0)
			var at: Vector3 = reel.rigs[i].rig.parts.Head.global_position + Vector3.UP * 0.115
			var z := 1.0 if i % 2 else -1.0
			cam.near = 0.05
			cam.fov = lerpf(19.0, 14.0, k)
			cam.look_at_from_position(at - reel.ahead * 1.15 + reel.ahead.cross(Vector3.UP) * 0.24 * z, at)
			cam.rotate_object_local(Vector3.BACK, 0.10 * z)

	func _draw() -> void:
		if views.is_empty(): return
		var it: Dictionary = reel.items[reel.now]
		var beat: float = (reel.sec - it.at) / it.long * 16.0
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.02, 0.09))
		if beat < 6.0:                                             # one after another, the whole width of the screen
			var i := int(beat)
			_streaks(reel.INKS[it.cast[i]], 1.0 if i % 2 else -1.0)
			var e := pow(maxf(0.0, 1.0 - (beat - i) * 3.5), 2.0)
			var x := 560.0 * e * (1.0 if i % 2 else -1.0)
			_panel(i, [Vector2(x - 20, 74), Vector2(x + 500, 52), Vector2(x + 500, 196), Vector2(x - 20, 218)])
			return
		_streaks(PixelUI.INK, 1.0)
		_panel(5, [Vector2(-20, 74), Vector2(500, 52), Vector2(500, 196), Vector2(-20, 218)])      # the last of them, until the others cover it
		var shake := Vector2.ZERO
		if beat > 12.0: shake = Vector2(sin(reel.sec * 83.0), sin(reel.sec * 71.0 + 1.0)) * (beat - 12.0) * 0.9
		for n in mini(6, int((beat - 6.0)) + 1):
			var i: int = ORDER[n]
			var side := -1.0 if i % 2 == 0 else 1.0
			var e := pow(maxf(0.0, 1.0 - (beat - 6.0 - n) * 3.5), 2.0)
			var x0 := (-20.0 if i % 2 == 0 else 246.0) + side * 330.0 * e + shake.x
			var y0 := i / 2 * 91.0 - 6.0 + shake.y
			var lean := 26.0                                          # the seam down the middle
			var c := [Vector2(x0 + (0.0 if i % 2 == 0 else lean * (1.0 - i / 2 * 0.67)), y0 + 5), Vector2(x0 + (260.0 + lean * (1.0 - i / 2 * 0.67) if i % 2 == 0 else 260.0), y0 - 7),
				Vector2(x0 + (260.0 + lean * (0.33 - i / 2 * 0.67) if i % 2 == 0 else 260.0), y0 + 80), Vector2(x0 + (0.0 if i % 2 == 0 else lean * (0.33 - i / 2 * 0.67)), y0 + 92)]
			_panel(i, c)

	func _panel(i: int, c: Array) -> void:
		var box := Rect2(c[0], Vector2.ZERO)
		for p in c: box = box.expand(p)
		var k := minf(480.0 / box.size.x, 270.0 / box.size.y)          # as much of the picture as has the same shape
		var uv: Array = c.map(func(p: Vector2) -> Vector2: return Vector2(0.5, 0.5) + (p - box.get_center()) * k / Vector2(480, 270))
		draw_polygon(PackedVector2Array(c), PackedColorArray([Color.WHITE]), PackedVector2Array(uv), views[i].get_texture())
		draw_polyline(PackedVector2Array(c + [c[0]]), reel.INKS[reel.items[reel.now].cast[i]], 3.0)

	func _streaks(col: Color, way: float) -> void:
		for i in 60:
			var h := hash(i * 6151)
			var x := fposmod(float(h / 300 % 900) + way * reel.sec * (1500.0 + h / 9000 % 900), size.x + 260.0) - 130.0
			draw_line(Vector2(x, h % int(size.y)), Vector2(x + 60 + h / 77 % 150, h % int(size.y) - 3), Color(col, 0.9), 1.0 + h % 3)


## Everything drawn over the picture.
class Ink extends PixelUI:
	var reel: Node

	func _process(_dt: float) -> void: queue_redraw()

	func _draw() -> void:
		if reel.now < 0: return
		var it: Dictionary = reel.items[reel.now]
		var W := size.x
		var H := size.y
		var up: float = reel.sec - it.at                       # seconds into the shot, and what is left of it
		var left: float = it.at + it.long - reel.sec
		var col: Color = it.get("ink", PixelUI.YEL)
		if it.shot == "credits": return
		if it.shot == "card":
			var slam := maxf(0.0, 1.0 - up * 9.0)
			draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09))
			draw_colored_polygon(PackedVector2Array([Vector2(0, 100 - slam * 60), Vector2(W, 84 - slam * 60), Vector2(W, 170 + slam * 60), Vector2(0, 186 + slam * 60)]), col)
			var says: PackedStringArray = it.text.split("\n")
			for i in says.size():
				var big := mini(7 if says.size() == 1 else 5, int((W - 24) / (says[i].length() * 6)))
				txt(says[i], W / 2 + slam * (90 - i * 180), 135 - big * 3.5 + (i * 2 - says.size() + 1) * 22, PixelUI.INK, big, 1, "card" if says.size() == 1 else "loud")
			return
		if it.shot == "logo":
			var slam := maxf(0.0, 1.0 - up * 7.0)
			draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.02, 0.09, 0.78))
			txt("ALLEYKAT", W / 2, 84 - slam * 40, PixelUI.HOT, 9, 1, "logo")
			txt("2099", W / 2 + 212, 156 + slam * 60, PixelUI.CYAN, 5, 2, "logo")
			txt(it.get("text", "NO BRAKES. NO MASTERS. ONE U-LOCK."), W / 2, 214, PixelUI.INK, 1 if not "text" in it else 2, 1)
			if slam > 0.0: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, slam * 0.8))
			if left < 0.6: draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, 1.0 - left / 0.6))
			return
		if "focus" in it: _focus(col if it.focus is bool else it.focus, W, H)
		if it.shot == "eye": _strip(col, up, W, H)
		elif not it.shot in ["menu", "play", "swipe"]:
			for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)
		if it.shot in Film.GOPRO + ["cog"]:
			if fmod(reel.sec, 0.68) < 0.4: draw_circle(Vector2(20, 34), 3.5, Color("ff3030"))
			txt("REC", 28, 31, PixelUI.INK)
			txt("%s CAM" % {"bars": "BAR", "face": "FACE", "drop": "DROPOUT", "tail": "TAIL", "fork": "FORK", "cog": "COG"}[it.shot], W - 14, 31, PixelUI.INK, 1, 2)
		if "quip" in it: _quip(it, col, up)
		if "name" in it: _name(it, col, up, left)
		if "tag" in it:
			var x := 16.0 - 260.0 * pow(maxf(0.0, 1.0 - up * 6.0), 2.0)
			draw_rect(Rect2(x - 6, H - 66, PixelUI.width(it.tag, 3, "name") + 12, 27), PixelUI.HOT)
			txt(it.tag, x, H - 63, PixelUI.INK, 3, 0, "name")
			txt(CityMap.level.PLACE, x, H - 35, PixelUI.YEL)
		if "city" in it:
			var off := 1.5 * W * pow(clampf((up - 1.35) * 6.0, 0.0, 1.0), 2.0)      # off again before the riders come into it
			var x := -W * pow(maxf(0.0, 1.0 - up * 7.0), 2.0) - off
			draw_colored_polygon(PackedVector2Array([Vector2(x - 40, 196), Vector2(x + W, 182), Vector2(x + W, 230), Vector2(x - 40, 244)]), col)
			txt(CityMap.level.NAME, W / 2 - (x + off) * 0.35 - off, 187, PixelUI.YEL if col == PixelUI.HOT else PixelUI.INK, 6, 1)
			txt(CityMap.level.FACTS, W / 2, 7, PixelUI.INK, 1, 1)
		if "load" in it and up < 0.14: draw_rect(Rect2(0, 0, W, H), Color(it.get("flash", PixelUI.INK), 1.0 if up < 0.05 else 1.0 - (up - 0.05) / 0.09))

	## Something about them, in a corner.
	func _quip(it: Dictionary, col: Color, up: float) -> void:
		var says: PackedStringArray = it.quip.split("\n")
		var wide := 0.0
		for l in says: wide = maxf(wide, PixelUI.width(l, 2))
		var x := 0.0 if it.get("still", false) else -(wide + 60.0) * pow(maxf(0.0, 1.0 - up * 7.0), 2.0)
		var top := size.y - 30.0 - says.size() * 18.0
		draw_colored_polygon(PackedVector2Array([Vector2(x - 20, top - 6), Vector2(x + wide + 34, top - 10), Vector2(x + wide + 24, size.y - 26), Vector2(x - 20, size.y - 22)]), Color(0.05, 0.02, 0.09, 0.92))
		draw_colored_polygon(PackedVector2Array([Vector2(x - 20, top - 9), Vector2(x + wide + 36, top - 13), Vector2(x + wide + 34, top - 10), Vector2(x - 20, top - 6)]), col)
		for i in says.size(): txt(says[i], x + 14, top + i * 18, col if i == says.size() - 1 else PixelUI.INK, 2)

	## Who this is: the name across the picture, with the rest of it underneath.
	func _name(it: Dictionary, col: Color, up: float, left: float) -> void:
		var who: Dictionary = Riders.of(it.name)
		var x := -420.0 * pow(maxf(0.0, 1.0 - up * 6.0), 2.0) - 500.0 * pow(maxf(0.0, 1.0 - left * 9.0), 2.0)
		draw_colored_polygon(PackedVector2Array([Vector2(x - 60, 150), Vector2(x + 292, 138), Vector2(x + 276, 192), Vector2(x - 60, 204)]), col)
		draw_colored_polygon(PackedVector2Array([Vector2(x - 60, 207), Vector2(x + 262, 196), Vector2(x + 256, 227), Vector2(x - 60, 238)]), Color(0.05, 0.02, 0.09, 0.92))
		var first: String = who.name.get_slice(" ", 0)
		txt(first, x + 16, 141, PixelUI.INK, mini(7, int(244.0 / (first.length() * 6.0))), 0, "name")
		txt(who.job, x + 16, 204, col)
		txt("FROM " + who.from, x + 16, 217, PixelUI.INK)

	## Focus lines: spikes from the edges, leaving the middle clear. Redrawn eight times a second, by hand as it were.
	func _focus(col: Color, W: float, H: float) -> void:
		var c := Vector2(W / 2, H / 2)
		var beat := int(reel.sec * 8.0)
		for i in 70:
			var h := hash(i * 7919 + beat * 104729)
			var a := (i + (h % 100) * 0.01) * TAU / 70.0
			var d := Vector2(cos(a) * 1.55, sin(a))
			var n := Vector2(-sin(a), cos(a)) * (1.5 + (h / 100) % 5)
			var near := 118.0 + (h / 700) % 46
			draw_colored_polygon(PackedVector2Array([c + d * near, c + d * 330.0 + n * 2.0, c + d * 330.0 - n * 2.0]), Color(col, 0.85))

	## Nothing but the eyes: a strip across the middle, streaks above and below it.
	func _strip(col: Color, up: float, W: float, H: float) -> void:
		var open := minf(1.0, up * 8.0)
		var top := lerpf(H / 2, 78, open)
		var bottom := lerpf(H / 2, 192, open)
		var night := Color(0.05, 0.02, 0.09)
		draw_colored_polygon(PackedVector2Array([Vector2.ZERO, Vector2(W, 0), Vector2(W, top - 14), Vector2(0, top + 8)]), night)
		draw_colored_polygon(PackedVector2Array([Vector2(0, bottom - 8), Vector2(W, bottom + 14), Vector2(W, H), Vector2(0, H)]), night)
		for i in 46:
			var h := hash(i * 6151)
			var y := float(h % int(H))
			if y > top - 18 and y < bottom + 18: continue
			var x := fposmod(float(h / 300 % 900) - reel.sec * (900.0 + h / 9000 % 900), W + 260.0) - 130.0
			draw_line(Vector2(x, y), Vector2(x + 60 + h / 77 % 150, y - 3), Color(col, 0.9), 1.0 + h % 3)
		draw_line(Vector2(0, top + 8), Vector2(W, top - 14), col, 3.0)
		draw_line(Vector2(0, bottom - 8), Vector2(W, bottom + 14), col, 3.0)


## Saves of its own, gone afterwards: never the ones you play with.
func _enter_tree() -> void:
	Game.save_path = "user://test_%d.cfg" % OS.get_process_id()


func _exit_tree() -> void:
	for n in Save.SLOTS + 1: Save.erase(n)
	DirAccess.remove_absolute(Game.save_path)


func _ready() -> void:
	process_priority = 1000                                # after everything else has moved
	seed(int(OS.get_environment("SEED")) + 2099)
	Game.blood = false
	Game.subtitles = false
	for b in ["OPPONENTS", "DRIVERS", "MUSIC"]: Game.volumes[b] = 0      # the reel plays its own music, and nobody swears
	Game.apply_volumes()
	PixelUI.mouse = Vector2(-1, -1)
	if stills != "": get_window().size = Vector2i(1920, 1080)
	for l in [[0, ColorRect.new(), load("res://shaders/post.gdshader")], [4, impact, Shader.new()]]:
		if l[0] == 4: l[2].code = IMPACT
		var m := ShaderMaterial.new()
		m.shader = l[2]
		l[1].material = m
		l[1].set_anchors_preset(Control.PRESET_FULL_RECT)
		_layer(l[0], l[1])
	impact.visible = false
	ink.reel = self
	_layer(5, ink)
	panels.reel = self
	_layer(-1, panels)                                     # under the dither, like the world
	track.volume_db = -6.0                                 # the music carries these: louder than in the game, over a quieter announcer
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	for p in [track, voice]: add_child(p)
	items.append({"at": 0.0, "long": Credits.LENGTH[0] + Credits.LENGTH[1], "shot": "credits"})
	call("_" + what)
	if OS.get_environment("TO") != "": to = float(OS.get_environment("TO"))
	var from := float(OS.get_environment("FROM"))
	if from > 0.0:                                         # from the last place before it that starts afresh
		var i := items.size() - 1
		while i > 0 and (items[i].at > from or not "load" in items[i]): i -= 1
		frame = int(items[i].at * FPS + 0.5) - 1
	print("REEL %s: %d shots, %.1f seconds" % [what, items.size(), items[-1].at + items[-1].long])


func _layer(n: int, what_: Control) -> void:
	var l := CanvasLayer.new()
	l.layer = n
	l.add_child(what_)
	add_child(l)


## The next song: everything after this is measured in its bars.
func _music(id: String, bpm: float) -> void:
	song = id
	bar = 240.0 / bpm


func _add(bars: float, shot_: String, o := {}) -> void:
	o.at = items[-1].at + items[-1].long
	o.long = bars * bar
	o.shot = shot_
	if song != "":
		o.song = song
		song = ""
	items.append(o)


func _process(_dt: float) -> void:
	frame += 1
	sec = frame / FPS
	t = sec / BAR
	clock = sec
	if not DisplayServer.window_can_draw():                # covered or minimised: macOS stops the drawing, and the video would freeze
		(func() -> void: RenderingServer.force_draw(false, 1.0 / FPS)).call_deferred()
	var i := maxi(now, 0)
	while i < items.size() and sec >= items[i].at + items[i].long - 0.001: i += 1
	if i == items.size() or sec > to:
		if Save.slot > 0: Save.erase(Save.slot)
		print("REC DONE %d" % frame)
		get_tree().quit()
		set_process(false)
		return
	if i != now: _enter(i)
	while not jumps.is_empty() and sec >= jumps[0][0] - 0.001:
		var to_: Array = jumps.pop_front()
		if track.playing: track.seek(to_[1] + sec - to_[0])
	var it: Dictionary = items[now]
	var up: float = sec - it.at
	if sec > items[-1].at + items[-1].long - 1.2: track.volume_db -= 0.5
	impact.visible = "impact" in it and up > 0.05 and up < 0.13
	if "each" in it: it.each.call()
	if "beat" in it:                                        # something on every beat, or half of one
		var n := int(up / (it.long / it.beats) + 0.001)
		if n != it.get("done", -1):
			it.done = n
			it.beat.call(n)
	for r in rigs:
		var w := {}
		if "step" in r: w = {"WALK": 1.0, "STEP": up * 6.4 + r.step}
		else:
			var p: float = sec - pose_from
			if p >= 0.0 and p < Poses.LENGTH[r.rig.who]: w.POSE = p
		r.rig.idle(up * (0.05 if it.shot == "swipe" else 0.3), w)      # early on in it, while they still look straight ahead
	if it.shot in STAGE:
		_keep_clear()
		_stage(it.shot, up / it.long, it)
	elif it.shot == "swipe":
		_keep_clear()
		panels.close_in(up / it.long)
	elif it.shot == "sight": Flyover.new(race)._sight(Flyover.SIGHTS[CityMap.city][it.n], up / it.long)
	elif race and race.mode == Race.FILM and not it.shot in ["card", "logo", "swipe"]:
		_follow(Engine.time_scale / FPS)
		_shoot(up / it.long)
	if stills != "" and frame % every == 0: _still(frame)


func _still(n: int) -> void:
	var id: String = "%s/%05d_%s.jpg" % [stills, n, items[now].shot]
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(640, 360, Image.INTERPOLATE_BILINEAR)
	im.save_jpg(id, 0.9)


func _enter(i: int) -> void:
	now = i
	var it: Dictionary = items[i]
	if it.shot == "credits":
		credits = Credits.new()
		add_child(credits)
		credits.set_process_input(false)
		return
	if credits:
		credits.queue_free()
		credits = null
	if "song" in it:
		track.stream = Game.stream(it.song, true)
		track.play()
	Engine.time_scale = 1.0
	panels.close()
	if "load" in it: it.load.call()
	if "pose" in it: pose_from = sec - it.pose
	if "say" in it:
		Voices.shout(voice, it.say)
		voice.volume_db = -4.0
	if "sfx" in it: Game.sfx(it.sfx, it.get("db", -8.0), it.get("pitch", 1.0))
	shot = it.shot
	if race and race.mode == Race.FILM and not shot in STAGE + ["card", "sight", "logo", "swipe"]:
		_cut([shot, it.at / BAR, it.long / BAR])
		if "who" in it: who = race.bikes[it.who]
		_side = it.get("side", _side)
		_near = -1
		_follow(0.0)
	if shot == "logo" and race: race.hud.visible = false
	if "do" in it: it.do.call()
	if shot == "swipe": panels.open()
	Engine.time_scale = it.get("slow", 1.0)


# ---------------------------------------------------------------- places
func _strike() -> void:
	rigs.clear()
	for n in [race, menu]: if n: n.free()
	race = null
	menu = null
	get_tree().physics_interpolation = false


static func dress(b: Bike, id: String, fit := {}) -> void:
	b.build = FITS[id].merged(fit, true).merged({"WHO": id})
	b.racer = Riders.of(id).name.get_slice(" ", 0)
	b.visual.setup(b.build)
	b.rig.setup(b.build)


## Riders already rolling, for the film's cameras. The first of `cast` is the star.
func _ride(place_: Array, cast: Array, rows: Array, fast := 14.5, fit := {}) -> void:
	_strike()
	race = Race.new(true)
	race.mode = Race.FILM
	race.level = CityMap.LEVELS.find(place_[0])
	race.star = local(place_[0])
	race.rules = Game.DIFFICULTY[1][1].duplicate()
	race.rules.traffic = int(race.rules.traffic * 0.5)
	race.rules.bars = 3
	race.riders = rows.size()
	race.spot = {"at": place(place_[0], place_[1], place_[2]) + 12.0, "speed": fast, "rows": rows}
	add_child(race)
	move_child(race, 0)
	who = race.player
	who.invuln = INF
	who.ai.upright = true
	for i in race.bikes.size():
		race.bikes[i].top = fast + [0.0, 0.3, 0.1, 0.4, 0.2][i % 5]
		if i < cast.size(): dress(race.bikes[i], cast[i], fit)


## People on foot in the middle of the street, where the riders have just been: [who, metres to the side, metres behind the first, step if they are walking]
func _stand(cast: Array, back := 26.0, fit := {}) -> void:
	for r in rigs: r.rig.queue_free()
	rigs.clear()
	var s: float = race.spot.at - back
	var d: Vector2 = _rail(s)[1]
	spot = _over(s, 0.0, 0.0)
	ahead = Vector3(d.x, 0, d.y)
	for k in cast:
		var rig := RiderRig.new()
		race.add_child(rig)
		rig.setup(FITS[k[0]].merged(fit, true).merged({"WHO": k[0]}))
		var at := spot + ahead.cross(Vector3.UP) * float(k[1]) + ahead * float(k[2])
		rig.position = Vector3(at.x, CityMap.height(Vector2(at.x, at.z)), at.z)
		rig.rotation.y = atan2(ahead.x, ahead.z)               # facing back down the road, at us
		var shade := Psx.blob(Vector2(0.9, 0.8))
		rig.add_child(shade)
		var r := {"rig": rig}
		if k.size() > 3: r.step = k[3]
		rigs.append(r)


func _keep_clear() -> void:
	var here := Vector2(spot.x, spot.z)
	for c in race.traffic.cars.duplicate():
		if here.distance_to(c.pos) < 42.0:
			race.traffic.cars.erase(c)
			c.queue_free()
	for q in race.crowd.near(here, 5.0): q.pos += (q.pos - here).normalized() * 5.0


## A real race, with the race's own camera and everything on the screen. The computer rides.
func _play(place_: Array, id: String, rows: Array, o := {}) -> void:
	_strike()
	Game.rider = id
	for k in FITS[id]: Game.loadout[k] = FITS[id][k]
	race = Race.new(true)
	race.level = CityMap.LEVELS.find(place_[0])
	race.rules = Game.DIFFICULTY[1][1].duplicate()
	race.rules.bars = 2
	if place_.size() > 1: race.spot = {"at": place(place_[0], place_[1], place_[2]) + 12.0, "speed": o.get("speed", 13.0), "rows": rows}
	add_child(race)
	move_child(race, 0)
	who = race.player
	who.racer = Riders.of(id).name.get_slice(" ", 0)
	who.ai.upright = true
	who.invuln = INF
	race.time = o.get("clock", race.time)
	race.age = 7.0                                          # the name of the song has been and gone
	if "countdown" in o: race.countdown = o.countdown


func _show_city(city: String) -> void:
	_strike()
	race = Race.new(true)
	race.mode = Race.FILM
	race.level = CityMap.LEVELS.find(city)
	race.star = local(city)
	race.riders = 2
	add_child(race)
	move_child(race, 0)


func _garage(page := "garage") -> void:
	_strike()
	menu = Menu.new()
	menu.page = page
	add_child(menu)
	move_child(menu, 0)


## Put a rider right beside the star, or `lead` metres ahead. On a cut nobody sees it.
func _beside(n: int, lat: float, lead := 0.0) -> Bike:
	var b: Bike = race.bikes[n]
	var a: Bike = race.player
	var f := a.forward()
	b.place_at(a.pos + Vector2(-f.y, f.x) * lat + f * lead, a.heading)
	b.vel = a.vel
	b.gate = a.gate
	b.state = Bike.S.RIDE
	b.ai.hold(b.ai.offset_of(b.pos), 3.0)
	return b


## The same, already wobbling, so your next hit puts them down.
func _hit(n: int, lat: float) -> void:
	var b := _beside(n, lat, 0.3)
	b.balance = 5.0
	b.ai.temper = 0.0
	race.player.swing_cd = 0.0
	race.player.attack(1 if lat > 0.0 else -1)


## Somebody down in the road ahead, and over they go.
func _hurdle(n: int, far: float) -> void:
	var b := _beside(n, 0.0, far)
	b.vel = Vector2.ZERO
	b.crash("TRIP", Vector2(-b.forward().y, b.forward().x), 1.0)
	b.vel = Vector2.ZERO
	who.ai.hold(who.ai.offset_of(b.pos), 2.0)


func _hop_it() -> void:
	for b in race.bikes:
		var d: Vector2 = b.pos - who.pos
		if b.state != Bike.S.RIDE and d.length() < 5.0 and d.dot(who.forward()) > 0.0: who.jump(0.5)


## Nobody right in front of the camera.
func _clear_view() -> void:
	for b in race.bikes: b.visible = b == who or b.global_position.distance_to(race.cam.global_position) > 2.6


# ---------------------------------------------------------------- cameras
const ALONE := ["wheel", "glare", "under", "long", "fist", "round", "lead", "dolly"]      # nobody else between us and them


func _cut(cut: Array) -> void:
	super(cut)
	if shot in ALONE:
		who = race.player
		var f := who.forward()
		var back := 7.0
		for b in race.bikes:
			var d: Vector2 = b.pos - who.pos
			if b == who or b.state != Bike.S.RIDE or absf(d.dot(f)) > 7.0 or absf(d.cross(f)) > 7.0: continue
			b.place_at(b.pos - f * (d.dot(f) + back), who.heading)
			b.vel = who.vel
			back += 1.8
	if shot == "under": _spot = _over(_s + who.speed() * _long * BAR * 0.66 * items[now].get("slow", 1.0) * items[now].get("pass", 1.0), _lat + 0.42, 0.10)
	if shot == "fist": who.attack(1 if _side > 0.0 else -1)


func _shoot(k: float) -> void:
	var x := _at(who.visual)
	var z := _side
	var e := smoothstep(0.0, 1.0, k)
	var me := _at(who).origin + Vector3.UP * 0.95
	var head: Vector3 = who.rig.parts.Head.global_position + Vector3.UP * 0.06
	match shot:
		"wheel":                                                 # the front wheel fills the picture, and there they are above it
			_aim(x * Vector3(0.34 * z, 0.16, lerpf(-1.55, -1.25, k)), x * Vector3(-0.05 * z, 0.92, 0.0), 96.0, 0.24 * z, 0.05)
		"glare":                                                 # their face, from far off with a long lens
			_aim(head - x.basis.z * lerpf(3.4, 2.6, e) + x.basis.x * 0.9 * z - Vector3.UP * 0.25, head - Vector3.UP * 0.04, 17.0, -0.14 * z)
		"under": _aim(_spot, me - Vector3.UP * 0.3, 92.0, 0.2 * z, 0.04)
		"long":                                                  # alongside, from across the road
			_aim(_over(_s + lerpf(2.5, -1.0, k), _lat - CityMap.side * 5.5, 0.9), me - Vector3.UP * 0.25, 34.0, 0.05 * z)
		"fist": _aim(x * Vector3(1.55 * z, 0.75, lerpf(-1.9, -1.4, e)), x * Vector3(0.15 * z, 1.10, -0.1), 74.0, 0.26 * z, 0.05)
		"cog":                                                   # strapped to the chain stay, looking back past the cog
			_aim(x * Vector3(0.46, 0.27, 0.02), x * Vector3(0.80, 0.98, 3.4), 80.0, 0.05 * sin(sec * 2.1), 0.05)
		"drone":                                                 # past a landmark and down to the riders, in one go
			var it: Dictionary = items[now]
			var p: Array = it.path + [_over(_s - it.get("back", 5.0), _lat + 0.7 * z, it.get("up", 1.3))]
			var g := lerpf(k, e, 0.6) * (p.size() - 1)
			var at := _along(p, g)
			var way := (_along(p, g + 0.05) - at).normalized()
			var turn := (_along(p, g + 0.35) - at).normalized().cross(way).y
			var to_: Vector3 = (it.look if "look" in it else at + way * 20.0).lerp(me, smoothstep(it.get("find", 0.35), 0.85, k))
			_aim(at, to_, lerpf(88.0, 74.0, e), clampf(turn * 1.6, -0.6, 0.6) * (1.0 - e))
		"round":                                                 # half way round them while time stands nearly still
			var a := lerpf(-0.5, 2.2, e) * z
			_aim(x * (Vector3(sin(a) * 2.5, 0.35, -cos(a) * 2.5)), x * Vector3(0, 0.85, 0), 66.0, 0.18 * z)
		_: super(k)


## A smooth line through all of these points. `g` is 0 at the first, 1 at the second, and so on.
func _along(p: Array, g: float) -> Vector3:
	var i := clampi(int(g), 0, p.size() - 2)
	return p[i].cubic_interpolate(p[i + 1], p[i - 1] if i > 0 else p[0] * 2.0 - p[1], p[i + 2] if i + 2 < p.size() else p[i + 1], clampf(g - i, 0.0, 1.0))


func _stage(name_: String, k: float, it: Dictionary) -> void:
	var rig: RiderRig = rigs[0].rig
	var foot := rig.global_position
	var head: Vector3 = rig.parts.Head.global_position + Vector3.UP * 0.07
	var right := ahead.cross(Vector3.UP)
	var z: float = it.get("side", 1.0)
	var e := 1.0 - pow(1.0 - k, 3.0)                       # in fast, then drifting
	var from := foot
	var at := head
	var fov := 50.0
	var cant := 0.0
	match name_:
		"eye":
			at = head + Vector3.UP * 0.055
			from = at - ahead * lerpf(1.25, 1.02, e) + right * 0.22 * z
			fov = 17.0
			cant = 0.10 * z
		"low":
			from = foot - ahead * lerpf(1.55, 1.15, e) + right * 0.55 * z + Vector3.UP * 0.10
			at = foot + Vector3.UP * 1.02
			fov = 86.0
			cant = 0.26 * z
		"slam":
			from = foot - ahead * lerpf(2.9, 2.05, e) + Vector3.UP * 1.12 - right * 0.45
			at = foot + Vector3.UP * 1.10 - right * 0.50
			fov = 54.0
			cant = -0.10
		"rise":                                                  # from the shoes up
			var h := lerpf(0.12, head.y - foot.y, smoothstep(0.1, 0.85, k))
			from = foot - ahead * 1.15 + right * 0.35 * z + Vector3.UP * (h * 0.85 + 0.05)
			at = foot + Vector3.UP * (h + 0.10 * k)
			fov = 52.0
			cant = lerpf(0.35, 0.05, k) * z
		"swing":
			var a := lerpf(-1.3, 0.35, e) * z
			from = foot - ahead.rotated(Vector3.UP, a) * lerpf(1.7, 1.9, e) + Vector3.UP * lerpf(1.7, 0.8, e)
			at = foot + Vector3.UP * 1.15
			fov = 62.0
			cant = lerpf(0.4, -0.12, e) * z
		"walk":                                                  # all of them, coming at us
			for r in rigs: r.rig.position -= ahead * 1.25 / FPS * Engine.time_scale
			from = spot - ahead * (lerpf(4.9, 6.0, k) - it.get("close", 0.0)) + Vector3.UP * lerpf(0.22, 0.5, k) + right * lerpf(-0.8, 0.9, k)
			at = foot + Vector3.UP * 1.15
			fov = 62.0
			cant = lerpf(0.12, -0.10, k)
		"fit":
			from = foot - ahead * 2.55 + Vector3.UP * 0.75 + right * 0.5 * sin(sec * 1.3)
			at = foot + Vector3.UP * 0.90
			fov = 48.0
	race.cam.position = from
	race.cam.look_at(at)
	race.cam.rotate_object_local(Vector3.BACK, cant)
	race.cam.fov = fov
	race.cam.near = 0.05
	race.cam.h_offset = 0.0


# ---------------------------------------------------------------- the teaser: six riders, twelve bars each
func _teaser() -> void:
	_music("race_10", 206.0)
	_add(1, "card", {"text": "SIX RIDERS", "sfx": "clang"})
	_add(2, "swoop", {"load": _ride.bind(["paris", 5, 0.05], ["gus", "vik", "sol", "mina", "odarka", "walker"], SIX)})
	_add(0.5, "wheel", {"who": 2, "focus": PixelUI.INK})
	_add(0.5, "tail", {"who": 4})
	var turns := {                                          # how each of them rides: two shots before you know who it is, four after
		"gus": [["lead", "bars"], ["wheel", "drop", "fist", "under"]],
		"vik": [["dolly", "fork"], ["glare", "top", "round", "face"]],
		"sol": [["under", "tail"], ["fist", "wheel", "long", "fork"]],
		"mina": [["top", "face"], ["round", "drop", "wheel", "glare"]],
		"odarka": [["long", "wheel"], ["bars", "glare", "fork", "top"]],
		"walker": [["curb", "drop"], ["face", "under", "round", "tail"]]}
	var side := 1.0
	for id in ["gus", "sol", "vik", "mina", "walker", "odarka"]:
		var a: Array = turns[id][0]
		var b: Array = turns[id][1]
		var look := {"ink": INKS[id], "side": side}
		_add(1, a[0], {"load": _ride.bind(HOME[id], [id], PACK), "flash": INKS[id], "focus": PixelUI.INK, "slow": 0.5 if a[0] == "under" else 1.0}.merged(look))
		_add(1, a[1], look.duplicate())
		_add(1, "eye", {"do": _stand.bind([[id, 0, 0]]), "pose": -9.0, "sfx": "whoosh"}.merged(look))
		_add(1, "rise", {"sfx": "whoosh", "pitch": 0.7}.merged(look))
		_add(2, "slam", {"name": id, "pose": 0.0, "impact": true, "sfx": "clang", "db": -5.0, "pitch": 0.7}.merged(look))
		_add(0.5, "low", {"pose": 0.9, "focus": true, "sfx": "whoosh"}.merged(look))
		_add(1.5, "swing", look.duplicate())
		for i in 4:
			var o := look.duplicate()
			if b[i] == "round": o.merge({"slow": 0.25, "do": func() -> void: who.jump(0.5)}, true)
			if b[i] == "under": o.slow = 0.5
			if b[i] == "fist": o.merge({"slow": 0.5, "focus": true}, true)
			if b[i] == "wheel": o.focus = PixelUI.INK
			_add(1, b[i], o)
		side = -side
	_add(1, "card", {"text": "ONE GEAR", "ink": PixelUI.HOT, "sfx": "clang"})
	_add(1, "top", {"load": _ride.bind(["cdmx", 4, 0.0], ["mina", "sol", "vik", "gus", "odarka", "walker"], SIX)})
	_add(1, "lead", {"focus": PixelUI.INK})
	_add(1, "under", {"slow": 0.5})
	_add(4, "walk", {"do": _stand.bind([["sol", 0.0, 0.0, 0.0], ["vik", 0.95, 0.5, 1.7], ["mina", -0.95, 0.5, 0.6], ["gus", 1.9, 1.0, 2.9], ["odarka", -1.9, 1.0, 2.2], ["walker", 2.85, 1.5, 1.1]], 30.0), "slow": 0.6})
	_add(4, "logo", {"say": "ann_title", "sfx": "clang", "db": -3.0, "pitch": 0.5})


# ---------------------------------------------------------------- the trailer: the cities, the riders, the money, the races
## Drone shots, one take each: [city, leg, how far along it the riders are, the way there, what to look at on the way]
const DRONE := {
	"angel": [["cdmx", 1, 0.40], [Vector3(-330, 74, -486), Vector3(-272, 48, -436), Vector3(-236, 20, -408)], Vector3(-242, 40, -430)],
	"latino": [["cdmx", 3, 0.40], [Vector3(96, 214, -262), Vector3(118, 120, -246), Vector3(122, 30, -242)], Vector3(140, 60, -225)],
	"monas": [["jakarta", 5, 0.12], [Vector3(150, 150, -30), Vector3(92, 118, -84), Vector3(82, 50, -150)], Vector3(65, 108, -100)],
	"selamat": [["jakarta", 2, 0.42], [Vector3(30, 80, 226), Vector3(12, 40, 190), Vector3(-28, 13, 178)], Vector3(-7, 24, 166)],
	"tower": [["tokyo", 8, 0.62], [Vector3(128, 206, 262), Vector3(74, 158, 214), Vector3(76, 50, 172)], Vector3(35, 130, 236)],
	"kaiju": [["tokyo", 4, 0.64], [Vector3(84, 62, -404), Vector3(52, 46, -420), Vector3(14, 18, -429)], Vector3(40, 46, -449)],
	"bridge": [["nyc", 4, 0.49], [Vector3(352, 116, 318), Vector3(318, 82, 240), Vector3(302, 34, 188)], Vector3(300, 44, 139)],
	"empire": [["nyc", 6, 0.15], [Vector3(52, 304, -34), Vector3(80, 210, -92), Vector3(116, 60, -112)], Vector3(12, 240, -98)]}
const TWELVE := ["SEATTLE", "SAN FRANCISCO", "WARSAW", "PARIS", "BARCELONA", "LONDON", "MONTREAL", "BOGOTA", "MILAN", "MELBOURNE", "TUCSON", "AUSTIN"]
const QUIPS := {"gus": "HAS NEVER BEEN ON TIME.\nHAS NEVER BEEN CAUGHT.", "vik": "PLAYS FOUR STRINGS.\nPULLS NONE.", "sol": "HOLDS TOOLS.\nHOLDS GRUDGES.",
	"mina": "WILL FIND A WAY\nTO WRITE YOU OFF.", "odarka": "ALREADY IN YOUR PHONE.\nNOW IN YOUR LANE.", "walker": "LAST CALL IS WHEN\nHE SAYS IT IS."}


func _trailer() -> void:
	_music("race_11", 156.0)
	var start: float = items[-1].at + items[-1].long
	for j in [[34, 8], [50, 4], [80, 0]]: jumps.append([start + j[0] * bar, j[1] * bar])      # all of it, the verse and chorus again, and once more from where the guitars come in
	var inks := [PixelUI.HOT, PixelUI.CYAN, Color("b07aff"), Color("ffb03a")]
	_add(1, "card", {"text": "BANNED IN\nTWENTY CITIES", "sfx": "clang"})
	var stops := [["cdmx", "angel", "sol", "wheel", "latino"], ["jakarta", "monas", "vik", "lead", "selamat"], ["tokyo", "tower", "odarka", "fork", "kaiju"], ["nyc", "bridge", "walker", "dolly", "empire"]]
	for i in 4:
		var c: Array = stops[i]
		var look := {"ink": inks[i], "flash": inks[i], "sfx": "whoosh"}
		_drone(1.5, c[1], c[2], {"city": true, "say": "ann_" + c[0]}.merged(look))
		_add(0.5, c[3], {"focus": PixelUI.INK})
		_drone(1, c[4], c[2], look)
	_add(7, "cog", {"load": _parade, "beats": 12, "beat": func(_n: int) -> void: Game.sfx("whoosh", -12.0, 1.3)})

	var moves := {"gus": ["bars", "under"], "vik": ["dolly", "round"], "sol": ["curb", "fist"], "mina": ["fork", "wheel"], "odarka": ["long", "glare"], "walker": ["tail", "face"]}
	var side := 1.0
	for id in ["gus", "sol", "vik", "mina", "walker", "odarka"]:
		var look := {"ink": INKS[id], "side": side}
		_add(0.5, moves[id][0], {"load": _ride.bind(HOME[id], [id], PACK), "flash": INKS[id], "focus": PixelUI.INK}.merged(look))
		_add(0.5, "eye", {"do": _stand.bind([[id, 0, 0]]), "pose": -9.0, "sfx": "whoosh"}.merged(look))
		_add(0.75, "slam", {"name": id, "pose": 0.0, "impact": true, "sfx": "clang", "db": -5.0, "pitch": 0.7}.merged(look))
		_add(0.25, "low", {"pose": 0.9, "focus": true, "quip": QUIPS[id], "sfx": "whoosh"}.merged(look))
		var last := {"quip": QUIPS[id], "still": true, "slow": {"under": 0.5, "round": 0.25, "fist": 0.45, "glare": 0.5}.get(moves[id][1], 1.0)}.merged(look)
		if moves[id][1] == "under": last.pass = 1.35
		if moves[id][1] in ["under", "round"]: last.do = func() -> void: who.jump(0.5)
		_add(1, moves[id][1], last)
		side = -side
	_add(2, "walk", {"load": _ride.bind(["cdmx", 4, 0.0], ["mina", "sol", "vik", "gus", "odarka", "walker"], SIX), "do": _stand.bind([["sol", 0.0, 0.0, 0.0], ["vik", 0.95, 0.5, 1.7], ["mina", -0.95, 0.5, 0.6], ["gus", 1.9, 1.0, 2.9], ["odarka", -1.9, 1.0, 2.2], ["walker", 2.85, 1.5, 1.1]], 30.0), "slow": 0.7, "close": 1.4})

	_add(1, "card", {"text": "FIRST PAYS $100.\nFOURTH PAYS IN EXPOSURE.", "ink": PixelUI.HOT, "sfx": "clang"})
	_add(2.25, "play", {"load": _payday, "each": _hurry})
	_add(1.75, "menu", {"load": _shop, "beats": 7, "beat": func(n: int) -> void: if n in [1, 3]: menu._swap(1) elif n == 5: menu._open_rack()})
	_add(2, "menu", {"beats": 8, "beat": func(n: int) -> void: if n == 0: menu._take() elif n == 5: menu._bought(0) elif n == 6: menu._look_round()})
	_add(1, "card", {"text": "HEALTH PLAN:\nONE HELMET, $60", "ink": PixelUI.CYAN, "sfx": "clang"})
	_add(1.5, "menu", {"load": _helmet, "beats": 6, "beat": func(n: int) -> void: if n in [3, 4]: menu._take()})
	_add(3, "fit", {"load": _ride.bind(["tokyo", 1, 0.25], ["mina"], FRIENDS), "beats": 24, "beat": _change, "pose": -9.0, "quip": "WIN RACE. BUY HAT. REPEAT."})
	_add(1.5, "orbit", {"load": _ride.bind(["melbourne", 4, 0.0], ["walker"], FRIENDS, 9.0, {"HEADWEAR": 27, "TOP": 16, "BOTTOM": 28, "FRAME": 18, "RIMS": 11, "SHOES": 20})})

	_add(1, "card", {"text": "SIGNATURE\nREQUIRED", "sfx": "clang"})
	_add(2.5, "play", {"load": _play.bind(["nyc", 6, 0.1], "mina", PACK, {"clock": 88.0}), "beats": 5, "beat": func(n: int) -> void: if n in [1, 3]: _hit(1 + n / 3, 1.3 if n == 1 else -1.3)})
	_add(0.5, "fist", {"load": _ride.bind(["nyc", 4, 0.2], ["mina"], PACK), "slow": 0.45, "focus": PixelUI.INK})
	_add(1, "card", {"text": "RETURN\nTO SENDER", "ink": PixelUI.HOT, "sfx": "clang"})
	_add(3, "play", {"load": _play.bind(["seattle", 8, 0.1], "walker", PACK, {"clock": 120.0}), "beats": 6, "beat": func(n: int) -> void: if n in [1, 3]: _hurdle(1 + n / 3, 15.0), "each": _hop_it})
	_add(1, "round", {"load": _ride.bind(["bogota", 7, 0.1], ["gus"], PACK), "slow": 0.25, "do": func() -> void: who.jump(0.6)})
	_add(2.5, "play", {"load": _play.bind(["montreal", 10, 0.0], "odarka", PACK, {"clock": 145.0}), "do": func() -> void: _beside(1, 0.1, 3.4)})
	_add(2, "play", {"load": _play.bind(["jakarta", 5, 0.7], "gus", PACK, {"clock": 97.0})})
	_add(2.5, "play", {"load": _play.bind(["london", 7, 0.0], "sol", PACK, {"clock": 111.0}), "beats": 5, "beat": func(n: int) -> void: if n in [1, 3]: _hit(1 + n / 3, 1.3)})
	var six := ["gus", "sol", "vik", "mina", "walker", "odarka"]
	_add(4, "swipe", {"load": _ride.bind(["paris", 5, 0.05], six, SIX), "cast": six, "beats": 16, "do": _stand.bind(range(6).map(func(i: int) -> Array: return [six[i], i * 2.4 - 6.0, 0.0])),
		"beat": func(n: int) -> void: Game.sfx("whoosh" if n < 6 else "clang", -8.0, 0.9 + 0.05 * (n % 6)) if n < 12 else null})
	_add(3, "play", {"load": _home_straight, "each": _clear_view, "flash": PixelUI.INK})
	_add(4, "logo", {"text": "WINNING PAYS. GRAVITY COLLECTS.", "say": "ann_title", "sfx": "clang", "db": -3.0, "pitch": 0.5})


func _drone(bars: float, id: String, rider: String, o: Dictionary) -> void:
	var d: Array = DRONE[id]
	_add(bars, "drone", {"load": _ride.bind(d[0], [rider], PACK), "path": d[1], "look": d[2]}.merged(o))


## Every other city, on a banner across one long street in Warsaw.
func _parade() -> void:
	_ride(["warsaw", 1, 0.06], ["mina", "gus", "sol", "vik", "odarka", "walker"], CHASE, 14.0)
	var inks := [PixelUI.HOT, Color("1a9ac0"), Color("7a48d8"), Color("e07a1a")]
	for i in TWELVE.size():
		var s: float = race.spot.at - 3.5 + i * 7.0 * bar * 14.0 / 12.0
		var d: Vector2 = _rail(s)[1]
		var board := Node3D.new()
		race.add_child(board)
		board.look_at_from_position(_over(s, 2.8, 4.3), _over(s, 2.8, 4.3) + Vector3(d.x, 0, d.y))      # its face to whoever has passed it
		var sheet := MeshInstance3D.new()
		sheet.mesh = BoxMesh.new()
		sheet.mesh.size = Vector3(13.0, 2.6, 0.06)
		sheet.material_override = StandardMaterial3D.new()
		sheet.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sheet.material_override.albedo_color = inks[i % 4]
		board.add_child(sheet)
		var name_ := Label3D.new()
		name_.text = TWELVE[i]
		name_.font = PixelUI.face("Bangers")[0]
		name_.font_size = 128
		name_.outline_size = 0
		name_.modulate = PixelUI.INK
		name_.pixel_size = minf(2.2 / 128.0, 12.0 / name_.font.get_string_size(TWELVE[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 128).x)
		name_.position.z = -0.06
		name_.rotation.y = PI
		board.add_child(name_)


## First over the line, with $1,165 to their name.
func _payday() -> void:
	Save.open(1)
	Save.mine.money = 1165
	_finish_in("barcelona", "gus", 12.0, 60.0 * 3 + 21.0)


## Straight on to the results.
func _hurry() -> void:
	if race.over and is_inf(race.seen_at):
		race.over_time = maxf(race.over_time, race.prize_at())
		race.seen_it()


func _shop() -> void:
	_garage()
	menu.section = Menu.BIKE
	menu.cheats = null


func _helmet() -> void:
	_garage()
	menu.section = Menu.FITS
	menu.cheats = null
	menu._try("HEADWEAR", Game.variants("HEADWEAR", "helmet")[0])
	menu._open_rack()


## Into the last street, in front, with everybody else behind.
func _home_straight() -> void: _finish_in("paris", "vik", 34.0, 183.0)


func _finish_in(city: String, id: String, metres: float, clock: float) -> void:
	CityMap.load_level(CityMap.LEVELS.find(city))
	var last := CityMap.FINISH
	var long_ := CityMap.near_s(CityMap.ROUTE[last]) - CityMap.near_s(CityMap.ROUTE[last - 1])
	_play([city, last, 1.0 - (metres + 12.0) / long_], id, CHASE.map(func(r: Array) -> Array: return [r[0] * 1.6 - (1.5 if r != CHASE[0] else 0.0), r[1]]), {"clock": clock, "speed": 14.5})


## Another outfit altogether, hat to shoes.
func _change(n: int) -> void:
	var fit := {}
	for k in ["HEADWEAR", "TOP", "BOTTOM", "SHOES", "BAG"]: fit[k] = randi() % Game.PARTS[k].size()
	_stand([[["mina", "vik", "sol", "gus", "odarka", "walker"][n / 3 % 6], 0, 0]], 26.0, fit)
	Game.sfx("blip", -14.0, 0.8 + 0.05 * (n % 8))
