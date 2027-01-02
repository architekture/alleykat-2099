extends Node
## How evenly the pictures come in a real race, started the way the game does it: loading screen, flyover, grid. By the clock, with nothing holding the game back, so each
## number is what that picture cost. At 120 a second there are 8.3 ms. One run at a time, or they slow each other down: pace.tscn -- <city> <seconds> --test. No --fixed-fps.
## It sees what the game does. What Windows does with the picture afterwards it can not see.
var pre := 0
var post := 0


func _ready() -> void:
	process_priority = -1000
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Save.open(1)
	Game.difficulty = 1
	Game.level = CityMap.LEVELS.find(Game.args[0])
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	if Game.has_method("fetch"): Game.fetch()                # with --test the game leaves that to us
	seed(7)
	main.race(true, true)
	while not main.screen is Race or main._busy: await get_tree().process_frame
	var r: Race = main.screen
	for k in 60: await get_tree().process_frame
	r.land()
	r.countdown = 2.0
	RenderingServer.frame_pre_draw.connect(func() -> void: pre = Time.get_ticks_usec())
	RenderingServer.frame_post_draw.connect(func() -> void: post = Time.get_ticks_usec())
	for k in 30: await get_tree().process_frame
	var until := Time.get_ticks_msec() + int(Game.args[1]) * 1000
	var last := Time.get_ticks_usec()
	var all := []
	var spoke := []                                         # pictures in which somebody said something or something was heard
	var notes := r.tape._notes.size()
	while Time.get_ticks_msec() < until and not r.over:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		all.append(ms)
		var what := r.tape._notes.slice(notes).map(func(n: Array) -> String: return "%s %s" % [n[1], n[2].slice(0, 2)])
		notes = r.tape._notes.size()
		if what.any(func(w: String) -> bool: return w.begins_with("s") and not w.begins_with("st") and not w.begins_with("spr")): spoke.append(ms)
		if ms > 16.7: print("LATE %.1f ms at %.1f s, %s, %.1f of it drawing: %s" % [ms, r.time, r.player.pos.round(), (post - pre) / 1000.0, what])
	all.sort()
	spoke.sort()
	var n := all.size()
	print("PACE %s: %d pictures, half under %.1f ms, 99%% under %.1f, 99.9%% under %.1f, worst %.1f. Over 8.3 ms: %.2f%%, over 16.7: %d. With a sound in it: half under %.1f, 9 in 10 under %.1f" % [CityMap.city, n, all[n / 2], all[int(n * 0.99)], all[int(n * 0.999)], all[-1], all.filter(func(x: float) -> bool: return x > 8.33).size() * 100.0 / n, all.filter(func(x: float) -> bool: return x > 16.7).size(), spoke[spoke.size() / 2], spoke[int(spoke.size() * 0.9)]])
	get_tree().quit()
