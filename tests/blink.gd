extends Node
## Switches the game on like a player would and looks at every frame it draws: one that jumps away from the frame before it and straight back is a blink.
## blink.tscn -- <folder> skip | film | tour [fake] [spots] [full] [short] --test
## skip: every intro skipped, then the title and the garage. film: nothing pressed. tour: the same as skip, but quicker off the title.
## fake: one black frame on purpose after 15 seconds, to see that this sees it. spots: small places too, but then every fast pan counts. full: fullscreen. short: 25 seconds.
## It sees what the game draws, not what Windows or the screen make of it. The credits fade to black: those are not blinks.
var out: String = Game.args[0]
var what: String = Game.args[1]
var main: Node
var was: Array[Image] = []
var small: Array[PackedByteArray] = []
var names: Array[String] = []
var frame := 0
var clock := 0.0
var step := 0
var blinks := 0
var worst := 0.0
var last := Time.get_ticks_usec()
var spotted := 0.0
var darkest := 255.0
var fake: ColorRect


func _ready() -> void:
	process_priority = 1000
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(out)
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	main.set_process_input(false)
	if "full" in Game.args: Game._fill(true)
	get_window().size_changed.connect(func() -> void: print("SIZE  %6.2f s  frame %d  %s" % [clock, frame, get_window().size]))
	RenderingServer.frame_post_draw.connect(_look)
	if "fake" in Game.args:
		var l := CanvasLayer.new()
		l.layer = 100
		add_child(l)
		fake = ColorRect.new()
		fake.color = Color.BLACK
		fake.set_anchors_preset(Control.PRESET_FULL_RECT)
		l.add_child(fake)


func _process(dt: float) -> void:
	frame += 1
	clock += dt
	var gap := (Time.get_ticks_usec() - last) / 1000.0
	last = Time.get_ticks_usec()
	if gap > 60.0: print("SLOW  %6.2f s  frame %d took %.0f ms  %s" % [clock, frame, gap, _where()])
	if not DisplayServer.window_can_draw(): (func() -> void: RenderingServer.force_draw(false, dt)).call_deferred()
	if fake: fake.visible = int(clock * 2.0) != int((clock - dt) * 2.0) and int(clock * 2.0) == 30
	var s: Node = main.screen
	if what == "film":
		if clock > 75.0: _done()
		return
	if s is Credits and clock > 0.4 + step * 0.5:
		step += 1
		s.skip()
	elif s is Film and clock > 0.4 + step * 0.5: main._curtain(1000.0)
	elif s is Menu:
		s.set_meta("age", s.get_meta("age", 0.0) + dt)
		var age: float = s.get_meta("age")
		if s.page == "title" and age > (4.0 if what == "skip" else 1.0) and s.leave < 0: s.enter()
		elif s.page == "slots" and age > 7.0 and not s.has_meta("in"):
			s.set_meta("in", true)
			Save.open(4)
			main.menu("garage")
		elif s.page == "garage" and age > 1.0 + 1.0 * s.get_meta("pans", 0):
			s.set_meta("pans", s.get_meta("pans", 0) + 1)
			s._pan(1)
			if s.get_meta("pans") > 12: main.menu("title")
	if clock > (25.0 if "short" in Game.args else 60.0): _done()


func _where() -> String:
	var s: Node = main.screen
	return "%s %s" % [s.get_script().get_global_name() if s and s.get_script() else "-", s.page if s is Menu else s.card if s is Film or s is Credits else ""]


func _look() -> void:
	var img := get_viewport().get_texture().get_image()
	var tiny: Image = img.duplicate()
	tiny.resize(64, 36, Image.INTERPOLATE_BILINEAR)
	tiny.convert(Image.FORMAT_L8)
	was.append(img)
	small.append(tiny.get_data())
	names.append("%6.2f s  frame %d  %s" % [clock, frame, _where()])
	if was.size() < 3: return
	var there := _apart(small[0], small[1])
	var back := _apart(small[1], small[2])
	var kept := _apart(small[0], small[2])
	var blink := minf(there, back) - kept
	worst = maxf(worst, blink)
	var m: Array = small.map(_mean)
	var spot := _spot(small[0], small[1], small[2])
	spotted = maxf(spotted, spot)
	darkest = minf(darkest, m[1])
	if blink > 6.0 or m[1] < 0.6 * minf(m[0], m[2]) or spot > 45.0 and "spots" in Game.args:
		blinks += 1
		print("BLINK %s  by %.1f, in one place %.0f, brightness %.0f > %.0f > %.0f" % [names[1], blink, spot, m[0], m[1], m[2]])
		if blinks <= 12: for i in 3: was[i].save_png("%s/blink_%s_%d_%d.png" % [out, what, blinks, i])
	was.pop_front()
	small.pop_front()
	names.pop_front()


func _apart(a: PackedByteArray, b: PackedByteArray) -> float:
	var sum := 0
	for i in a.size(): sum += absi(a[i] - b[i])
	return float(sum) / a.size()


## The same, but for the sixteenth of a sixteenth of the picture where it is worst.
func _spot(a: PackedByteArray, b: PackedByteArray, c: PackedByteArray) -> float:
	var most := 0.0
	for y in range(0, 36, 4):
		for x in range(0, 64, 4):
			var s := [0, 0, 0]
			for j in 4:
				for i in 4:
					var k := (y + j) * 64 + x + i
					s[0] += a[k]
					s[1] += b[k]
					s[2] += c[k]
			most = maxf(most, (minf(absf(s[1] - s[0]), absf(s[1] - s[2])) - absf(s[2] - s[0])) / 16.0)
	return most


func _mean(a: PackedByteArray) -> float:
	var sum := 0
	for v in a: sum += v
	return float(sum) / a.size()


func _done() -> void:
	print("DONE %s: %d frames in %.0f s, %d blinks, worst %.1f, in one place %.0f, darkest %.0f" % [what, frame, clock, blinks, worst, spotted, darkest])
	get_tree().quit()
