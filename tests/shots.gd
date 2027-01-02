extends Node
## Visual check. godot --path . res://tests/shots.tscn -- <out_dir> <set>    sets: any function below, e.g. menu, city, ride1, station, hats, tops, worn, fast; tour_<city>, zoo_<city>, ride_<city>
var out := ""
var _posted := false

## Saves of its own, gone afterwards: never the ones you play with.
func _enter_tree() -> void:
	Game.save_path = "user://test_%d.cfg" % OS.get_process_id()


func _exit_tree() -> void:
	for n in Save.SLOTS + 1: Save.erase(n)
	DirAccess.remove_absolute(Game.save_path)

func _ready() -> void:
	for id in Riders.ids():
		if id in Game.args: Game.rider = id                       # any set, with somebody else on the bike
	out = Game.args[0]
	AudioServer.set_bus_mute(0, true)
	get_window().size = Vector2i(1920, 1080)
	if has_method(Game.args[1]): await call(Game.args[1])
	else: await call(Game.args[1].get_slice("_", 0), CityMap.LEVELS.find(Game.args[1].get_slice("_", 1)))      # tour_tokyo, zoo_milan, ride_bogota
	get_tree().quit()

func snap(id: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, id])

func post() -> void:
	if _posted: return                                      # one is enough: the race stages ask for it every time
	_posted = true
	var l := CanvasLayer.new()
	l.layer = 0
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/post.gdshader")
	r.material = m
	l.add_child(r)
	add_child(l)

func model() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 40
	root.add_child(cam)
	var poses := []
	for i in 4:
		var b := BikeVisual.new()
		var r := RiderRig.new()
		root.add_child(b)
		root.add_child(r)
		b.setup({"FRAME": i % 3, "BARS": i % 3, "RIMS": i % 3, "CRANKS": i % 3, "TIRES": i % 3})
		r.setup()
		b.crank_angle = i * 0.9
		b.pose(0, 0)
		b.position.x = i * 1.5
		r.position = b.position
		if i == 3:
			r.position.x += 1.0
			r.stand(1.0, 1.0, 0.0)
		else: r.ride(b, 0.0, 0.0, 0.45 if i == 2 else 0.0, 1)
		poses.append(r)
	for v in [["side", Vector3(4.2, 1.2, 0.0), Vector3(0, 0.85, 0)], ["front", Vector3(-1.6, 1.4, -3.4), Vector3(0, 0.9, 0)], ["back", Vector3(1.0, 1.7, 3.4), Vector3(0, 0.95, 0)], ["left", Vector3(-3.6, 1.0, 0.6), Vector3(0, 0.85, 0)], ["row", Vector3(2.6, 1.7, -6.5), Vector3(2.6, 0.9, 0)]]:
		cam.position = v[1]
		cam.look_at(v[2])
		for k in 4:
			var solo: bool = v[0] != "row"
			root.get_children().filter(func(n: Node) -> bool: return n is BikeVisual)[k].visible = k == 0 or not solo
			poses[k].visible = k == 0 or not solo
		await get_tree().process_frame
		await snap("model_" + v[0])

func close() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 30
	root.add_child(cam)
	var b := BikeVisual.new()
	var r := RiderRig.new()
	root.add_child(b)
	root.add_child(r)
	b.setup({"FRAME": 0, "BARS": 0, "RIMS": 0, "CRANKS": 0, "TIRES": 0})
	r.setup()
	b.crank_angle = 0.8
	b.pose(0, 0)
	for v in [["front", Vector3(1.6, 1.5, -2.8), Vector3(0, 1.15, 0)], ["back", Vector3(-1.4, 1.7, 2.9), Vector3(0, 1.1, 0)], ["bike", Vector3(3.4, 0.7, 0.0), Vector3(0, 0.5, 0)], ["bikel", Vector3(-3.4, 0.9, 0.3), Vector3(0, 0.5, 0)], ["swing", Vector3(1.4, 1.6, -3.6), Vector3(0.2, 1.1, 0)], ["stand", Vector3(-1.5, 1.3, -4.6), Vector3(0, 0.85, 0)]]:
		cam.position = v[1]
		cam.look_at(v[2])
		if v[0] == "stand": r.stand(0.6, 0.5, 0.0)
		else: r.ride(b, 0.0, 0.0, 0.48 if v[0] == "swing" else 0.0, 1)
		b.visible = v[0] != "stand"
		await get_tree().process_frame
		await snap("close_" + v[0])
	cam.position = Vector3(-1.7, 1.7, -2.3)
	cam.look_at(Vector3(0, 1.3, -0.1))
	b.visible = true
	for e in [0.15, 0.5]:
		r.ride(b, 0.0, 0.0, 0.0, 1, 0.0, 0.0, e)
		await get_tree().process_frame
		await snap("close_eat%d" % int(e * 100))

func frames(n: int) -> void:
	for i in n: await get_tree().process_frame

func _menu(section := 0) -> Menu:
	post()
	var m := Menu.new()
	add_child(m)
	m.page = "garage"
	m._pan(section)
	return m

## The workshop as it opens with each city picked, seen from the rider's corner.
func rooms() -> void:
	post()
	for i in CityMap.LEVELS.size():
		Game.level = i
		var m := Menu.new()
		add_child(m)
		m.page = "garage"
		m._pan(Menu.FITS)
		await frames(90)
		await snap("room_%d" % i)
		m.queue_free()
		await frames(2)

## The workshop from every station, without the menus.
func workshop() -> void:
	var m := _menu()
	m.ui.visible = false
	for i in 5:
		m._pan(i)
		await frames(110)
		await snap("workshop_%d" % i)

## bed: what is on it, from close by
func bed() -> void:
	var m := _menu(Menu.OPTIONS)
	await frames(20)
	await snap("bed_0")
	m.set_process(false)
	m.ui.visible = false
	for k in 6:
		var at: Vector3 = Menu.BED + [Vector3(0.62, 0.55, -0.20), Vector3(-0.38, 0.60, -0.25), Vector3(0.1, 0.5, -0.1), Vector3(-0.44, 0.52, 0.0), Vector3(-0.56, 0.52, 0.10), Vector3(0.42, 0.52, 0.12)][k]
		m.cam.look_at_from_position(at + [Vector3(-0.25, 0.42, 0.55), Vector3(0.12, 0.28, 0.36), Vector3(0.1, 0.75, 1.2), Vector3(0.05, 0.26, 0.20), Vector3(0.12, 0.28, 0.14), Vector3(0.0, 0.26, 0.20)][k], at)
		await frames(3)
		await snap("bed_%d" % (k + 1))

## The race list with each city picked.
func globe() -> void:
	var m := _menu()
	for i in CityMap.LEVELS.size():
		await frames(150)
		await snap("globe_%d" % i)
		m._move(1)

func menu() -> void:
	post()
	var m := Menu.new()
	add_child(m)
	await frames(30)
	await snap("menu_title")
	for k in ["arcade", "exit"]:
		m._pick_first(1)
		await frames(20)
		await snap("menu_title_" + k)
	m.ask_exit()
	await frames(10)
	await snap("menu_title_leaving")
	m.leave = -1
	m.page = "garage"
	await frames(90)
	await snap("menu_races")
	for i in 2:
		m._move(1)
		await frames(25)
		await snap("menu_spin%d" % i)
		await frames(130)
		await snap("menu_city%d" % i)
	m._pan(1)
	await frames(12)
	await snap("menu_pan")
	await frames(80)
	await snap("menu_bike")

## The city list, with one city of each kind picked, or the ones named.
func cities() -> void:
	post()
	var m := Menu.new()
	add_child(m)
	await frames(30)
	m.page = "garage"
	for id in (["austin", "tucson", "sf"] if Game.args.size() < 3 or Game.args[2].begins_with("--") else Game.args[2].split(",")):
		m._travel(CityMap.LEVELS.find(id))
		m.row = Game.level
		await frames(150)
		await snap("cities_" + id)

## Is everything drawn where it stands? For each city named (or all of them), the share of the picture that changes when it is put there again: should be 0.
## Run with --fixed-fps 120: at 60 nothing is ever drawn between two steps.
func drawn() -> void:
	for id in (CityMap.LEVELS if Game.args.size() < 3 or Game.args[2].begins_with("--") else Game.args[2].split(",")):
		Game.level = CityMap.LEVELS.find(id)
		var r := Race.new(false, true)
		add_child(r)
		await frames(80)
		r.process_mode = Node.PROCESS_MODE_DISABLED
		await frames(2)
		await RenderingServer.frame_post_draw
		var was := get_viewport().get_texture().get_image()
		for n in r.city.get_children():
			if n is VisualInstance3D: RenderingServer.instance_set_transform(n.get_instance(), n.global_transform)
		await RenderingServer.frame_post_draw
		var now := get_viewport().get_texture().get_image()
		var off := 0
		var all := 0
		for y in range(0, was.get_height(), 8):
			for x in range(0, was.get_width(), 8):
				all += 1
				var d := was.get_pixel(x, y) - now.get_pixel(x, y)
				if absf(d.r) + absf(d.g) + absf(d.b) > 0.15: off += 1
		print("  %-10s %.1f%% %s" % [id, 100.0 * off / all, "WRONG" if off > all / 200 else ""])
		r.free()


## The bed and the laptop: on the way there, each kind of row, and the key list.
func options() -> void:
	var m := _menu(Menu.FITS)
	await frames(60)
	m._pan(1)
	for i in 5:
		await frames([14, 14, 14, 20, 90][i])
		await snap("options_in%d" % i)
	for k in [["SOUND", "ANNOUNCER", 3], ["SOUND", "OPPONENTS", 5], ["SOUND", "SUBTITLES", 0], ["SOUND", "SOUND TEST", 11], ["GAME", "DIFFICULTY", 1], ["GAME", "BLOOD", 0], ["GAME", "BACK", 0]]:
		if m.folder != k[0]:
			if m.folder != "": m._close()
			m._open(k[0])
		m.row = m.settings().find(k[1])
		for i in k[2]: m._swap(-1)
		await frames(20)
		await snap("options_" + k[1].to_lower().replace(" ", "_"))
	m._close()
	m.page = "controls"
	m.crow = 1
	await frames(120)
	await snap("options_keys")
	m.crow = 5
	m.waiting = 4.5
	await frames(3)
	await snap("options_waiting")
	m.waiting = 0.0
	m.page = "garage"
	m._pan(1)
	for i in 6:
		await frames(9)
		await snap("options_out%d" % i)

## The desktop, and STATS all the way down: a long career, a save from before 0.5.27, somebody new and ARCADE.
func stats() -> void:
	Save.open(1)
	for i in 212: Save.mine.log.append({"at": "", "city": CityMap.LEVELS[i * i % 24], "place": [1, 1, 2, 3, 0, 5, 8][i % 7], "won": [100, 90, 60, 40, 0, 0, 0][i % 7]})
	for i in 30: Save.mine.log.append({"bought": "x", "for": 290})
	Save.mine.merge({"races": 212, "wins": 61, "stats": {"starts": 240, "metres": 402000.0, "secs": 39000.0, "skidded": 13800.0, "top": 17.4, "swing": 1410, "hit": 688, "struck": 402, "hop": 3127, "boost": 655, "eat": 840, "person": 219, "takedowns": 231, "totaled": 38,
		"down": {"CAR": 512, "BUS": 44, "REAR": 87, "TRIP": 61, "PED": 73, "WALL": 340, "U-LOCK": 129, "SLIDE": 22}, "rivals": {Rival.ROSTER[2][0]: {"hit": 98, "struck": 71, "takedowns": 33, "downed": 24}}}}, true)
	var m := _menu(Menu.OPTIONS)
	m.row = 3
	await frames(260)
	await snap("stats_desktop")
	m._open("STATS")
	for i in 5:
		await frames(60)
		await snap("stats_%d" % i)
		m._skip(1)
	Save.mine.stats.starts = 100
	m._open("STATS")
	m._move(4)
	await frames(60)
	await snap("stats_old")
	Save.mine = Save.fresh()
	m._open("STATS")
	m._move(-2)
	await frames(60)
	await snap("stats_new")
	Save.arcade = true
	m._open("STATS")
	await frames(60)
	await snap("stats_arcade")
	Save.arcade = false

## Every screen with something to press or click on it. With --pad: the controller's buttons.
func prompts() -> void:
	var m := _menu()
	await frames(100)
	PixelUI.mouse = Vector2(120, 34 + 12 * 3) * PixelUI.FINE
	m.t = 100.1                                             # when the race button is lit
	await frames(3)
	await snap("prompts_races")
	for section in [Menu.BIKE, Menu.WHO, Menu.FITS]:
		m._pan(section - m.section)
		m._move(-m.row)
		PixelUI.mouse = Vector2(100, 37 + 14 * 2) * PixelUI.FINE
		await frames(110)
		await snap("prompts_" + Menu.TABS[section].to_lower())
		if section == Menu.WHO: continue
		for k in 2:
			m._swap(1)
			m._move(1)
		m._move(5 - m.row)
		m._reset()
		PixelUI.mouse = Vector2(100, 37 + 14 * 6) * PixelUI.FINE
		await frames(60)
		await snap("prompts_%s_reset" % Menu.TABS[section].to_lower())
		m.sure = false
	m._move(1)
	m._open_rack()
	PixelUI.mouse = Vector2(100, 53 + 21 * 2 + 9) * PixelUI.FINE
	await frames(60)
	await snap("prompts_rack")
	m._close()
	m._look_round()
	await frames(60)
	await snap("prompts_spin")
	m._close()
	m._pan(1)
	await frames(200)
	PixelUI.mouse = Vector2(260, 100) * PixelUI.FINE
	await frames(3)
	await snap("prompts_options")
	m._open("SOUND")
	m.row = 6
	m._swap(-1)
	PixelUI.mouse = Vector2(330, 118) * PixelUI.FINE
	await frames(10)
	await snap("prompts_sound")
	m._close()
	m._open("GAME")
	await frames(3)
	await snap("prompts_game")
	m._close()
	m.page = "controls"
	m.crow = 1
	await frames(160)
	await snap("prompts_keys")
	m.page = "garage"
	m._pan(1)
	m._ask_leave()
	await frames(120)
	await snap("prompts_leave")
	m.free()
	var r := Race.new()
	add_child(r)
	await frames(60)
	await snap("prompts_start")
	r.countdown = 0.0
	r.player.bars = 2
	r.hud.now_playing = "THE ARCHDUKES - MEET ME AT THE VELODROME"
	r.player.balance = 50.0
	r.age = 1.0
	await frames(30)
	await snap("prompts_song")
	r.hud.paused = true
	PixelUI.mouse = Vector2(240, 158) * PixelUI.FINE
	await frames(3)
	await snap("prompts_pause")

## Everybody in front of the height chart, in a few outfits, then the walk over to the rail and back.
func riders() -> void:
	var m := _menu(Menu.WHO)
	await frames(100)
	for i in Riders.all.size():
		await snap("rider_%d" % i)
		m._move(1)
		if i == 0:
			for k in 3:
				await frames(6)
				await snap("rider_turn%d" % k)
		await frames(110)
	for d in [1, -1]:
		m._pan(d)
		for k in 8:
			await frames(7)
			await snap("rider_walk%s%d" % ["" if d > 0 else "_back", k])
		await frames(80)
		await snap("rider_there" if d > 0 else "rider_back")
	m._pan(-1)
	await frames(100)
	await snap("rider_bike")
	m.page = "title"
	await frames(120)
	await snap("rider_title")

## The title, the standings of every cup and the loud messages in a race.
func loud() -> void:
	var m := _menu()
	m.page = "title"
	await frames(120)
	await snap("title")
	m._ask_leave()
	await frames(5)
	await snap("title_leave")
	m.free()
	Save.open(1)
	for k in [["rolling", [1, 5, 2], 11], ["flat", [1, 1, 2, 5, 1, 3], 0], ["hills", [4, 9], 4], ["grime", [4, 9, 5, 7, 8, 6], 4], ["flat", [7], 2]]:
		Cup.drop(k[0])
		_cup(k[0], k[1], k[2])
		var s := Standings.new(k[0])
		add_child(s)
		for n in 2:
			await frames(50 if n == 0 else 60)
			await snap("standings_%s_%d_%d" % [k[0], k[1].size(), n])
		if k[0] == "grime":
			s.go()
			await frames(30)
			await snap("standings_nothing")
		s.queue_free()
		await frames(3)
	Save.erase(1)
	post()
	for c in ["paris", "tucson"]:
		var r := Film.demo(c)
		r.mode = Race.PLAY
		add_child(r)
		while r.age < 3.0: await get_tree().process_frame
		for words in [["SLIDE BOOST", Color("38e8ff")], ["CARBO-LOAD!", Color("ffb03a")], [CityMap.LEG_NAMES[1], Color("ffe83a")], ["DOORED!", Color("ff4a4a")]]:
			r.hud.flash(words[0], 9.0, words[1])
			r.hud.ui.hurt = 0.0                                # no red over the colors
			await frames(4)
			r.hud.ui.hurt = 0.0
			await frames(1)
			await snap("loud_%s_%s" % [c, words[0].get_slice("!", 0).replace(" ", "_").to_lower()])
		r.countdown = 2.5
		await frames(2)
		await snap("loud_%s_countdown" % c)
		r.free()

func slots() -> void:                                       # who is riding: two riders with something to show for it, and room for a third
	for k in [["odarka", 28445, 31, 9, "jakarta", "HARD", {"FRAME": 14, "RIMS": 8, "TOP": 24, "HEADWEAR": 27, "BOTTOM": 14, "BAG": 6}], ["mina", 35, 2, 1, "tokyo", "NORMAL", {}]]:
		Save.open(2 if k[0] == "mina" else 1)
		Game.rider = k[0]
		Game.level = CityMap.LEVELS.find(k[4])
		Game.difficulty = 2 if k[5] == "HARD" else 1
		Game.loadout.merge(k[6], true)
		Save.mine.merge({"money": k[1], "wins": k[2]}, true)
		for cat in Game.PARTS:
			if k[3] > 1: Save.mine.owned[cat] = Game.PARTS[cat].slice(0, k[3]).map(func(o: Array) -> String: return o[1])
			for i in [Game.loadout[cat]]: if not Save.owns(i, cat): Save.mine.owned[cat].append(Game.PARTS[cat][i][1])
		Save.write()
	var m := _menu(Menu.RACES)
	m.enter()
	for k in ["odarka", "mina", "new"]:
		await frames(60)
		await snap("slots_" + k)
		m._deal((m.card + 1) % Save.SLOTS)
	m._ask_wipe()
	await frames(10)
	await snap("slots_erase")
	m.wipe = 1
	await frames(20)
	await snap("slots_erase_yes")
	m._wiped(0)
	var f := FileAccess.open(Save.path(3), FileAccess.WRITE)
	f.store_string("{")
	f.close()
	m._look_in()
	m._deal(2)
	await frames(10)
	await snap("slots_damaged")
	for n in Save.SLOTS: Save.erase(n + 1)

func shop() -> void:                                        # somebody a few races in, with $85
	Save.open(1)
	load(Menu.CHEATS).few()
	var m := _menu(Menu.BIKE)
	m.cheats = null
	m._swap(1)
	await frames(70)
	await snap("shop_try_frame")
	m._open_rack()
	await frames(70)
	await snap("shop_too_dear")
	m._look_round()
	await frames(50)
	await snap("shop_whole_bike")
	m._close()
	m._close()
	for k in [["BARS", 1], ["CHAIN", 0], ["CHAIN", 3], ["CHAIN", 7], ["CRANKS", 0]]:
		m._move(Menu.CATS[Menu.BIKE].find(k[0]) - m.row)
		if k[0] == "CRANKS":
			Save.mine.money = 1240
			m._swap(-1)
		m._open_rack()
		m._browse(k[1])
		await frames(70)
		await snap("shop_%s_%d" % [k[0].to_lower(), k[1]])
		for turn in 2 if k[0] == "CHAIN" and k[1] == 3 else 0:
			m.window.turn += 0.8
			await frames(4)
			await snap("shop_chain_turn%d" % turn)
		if k[0] != "CRANKS": m._close()
	m._take()
	await frames(10)
	await snap("shop_buy")
	m._bought(-1)
	m._close()
	m._pan(2)
	m._move(1)
	m._swap(1)
	await frames(130)
	await snap("shop_try_top")
	m._open_rack()
	await frames(70)
	await snap("shop_top")
	m._look_round()
	await frames(50)
	await snap("shop_whole_fit")
	Save.erase(1)

## Every frame, straight from the side.
func bikes() -> void:
	var w := Node3D.new()
	add_child(w)
	w.add_child(Psx.environment())
	w.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 5.6
	w.add_child(cam)
	cam.position = Vector3(20, 0.45, 0)
	cam.look_at(Vector3(0, 0.45, 0))
	for i in Game.PARTS.FRAME.size():
		var b := BikeVisual.new()
		w.add_child(b)
		b.setup({"FRAME": i, "BARS": 0, "RIMS": 0, "CRANKS": 0, "TIRES": 0})
		b.pose(0, 0)
		b.position = Vector3(0, 2.0 - (i / 5) * 1.33, (i % 5 - 2) * -1.85)
	await frames(8)
	await snap("bikes")

func station() -> void:                                     # the repair stand, row by row
	var m := _menu(1)
	for i in 5:
		m.row = i
		m._swap(1)
		await frames(80)
		await snap("station_%d" % i)

func _gear(cat: String) -> void:
	var m := _menu(Menu.FITS)
	m.row = Menu.CATS[Menu.FITS].find(cat)
	for k in Game.PARTS[cat].size():
		m._inspect()
		await frames(95)
		await snap("fit_%s_%d" % [cat, k])
		m._swap(1)

func hats() -> void: await _gear("HEADWEAR")
func tops() -> void: await _gear("TOP")
func bottoms() -> void: await _gear("BOTTOM")
func shoes() -> void: await _gear("SHOES")
func bags() -> void: await _gear("BAG")

func idle() -> void:                                        # nobody touching anything
	var m := _menu(Menu.FITS)
	Game.loadout.merge({"TOP": 4, "HEADWEAR": 5, "BOTTOM": 3, "SHOES": 1, "BAG": 3}, true)
	m.rig.setup(Game.outfit())
	m.row = 2
	m.look_t = 0.0
	for i in 8:
		await frames(68)
		await snap("idle_%d" % i)

func fit_check() -> void:                                  # close-ups of the places where clothes and hands meet
	var m := _menu(Menu.FITS)
	m.set_process(false)
	m.ui.visible = false
	var n := 0
	for k in [["BOTTOM", {"BOTTOM": 1}, 0.75, 0.0], ["BOTTOM", {"BOTTOM": 0}, 0.75, 0.9], ["BOTTOM", {"BOTTOM": 2}, 0.75, -0.9], ["BOTTOM", {"BOTTOM": 3, "TOP": 4}, 0.85, 0.5], ["TOP", {"TOP": 3}, 1.2, 0.0], ["TOP", {"TOP": 4, "BAG": 2}, 1.2, 0.8], ["", {"TOP": 0, "BAG": 3}, 1.2, 0.3], ["", {"TOP": 3, "BAG": 3}, 1.2, -0.8],
			["", {"TOP": 4, "BAG": 1}, 1.25, 0.0], ["", {"TOP": 0}, 1.25, 1.2], ["", {"TOP": 3}, 1.25, -1.2], ["HEADWEAR", {"HEADWEAR": 3}, 1.5, 0.3], ["HEADWEAR", {"HEADWEAR": 4}, 1.5, 0.3], ["itch", {"TOP": 4}, 1.35, 2.6], ["BAG", {"TOP": 0}, 1.2, 0.0], ["back", {"TOP": 3, "BAG": 2}, 1.0, 2.8]]:
		m.rig.setup(k[1])
		m.rig.idle(4.3 if k[0] == "itch" else 0.6, {} if k[0] in ["", "itch", "back"] else {k[0]: 1.0})
		var at := Menu.RIDER + Vector3(0, k[2], 0)
		m.cam.look_at_from_position(at + Vector3(sin(k[3]), 0.15, cos(k[3])) * 1.15, at)
		await frames(2)
		await snap("fc_%02d" % n)
		n += 1

func tuck() -> void:                                       # upright and tucked on each bar
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 32
	root.add_child(cam)
	for i in 6:
		var b := BikeVisual.new()
		var r := RiderRig.new()
		root.add_child(b)
		root.add_child(r)
		var fit := {"BARS": i / 2, "TOP": i / 2, "BAG": [0, 3, 2][i / 2], "HEADWEAR": 0}
		b.setup(fit)
		r.setup(fit)
		b.crank_angle = 0.9
		b.pose(0, 0)
		b.position.z = i * 2.0
		r.position = b.position
		r.ride(b, 0.0, 0.0, 0.0, 1, 0.0, 0.0, 0.0, float(i % 2))
	for v in 3:
		cam.position = Vector3(6.4, 1.1, v * 4.0 + 1.0)
		cam.look_at(Vector3(0, 0.85, v * 4.0 + 1.0))
		await frames(2)
		await snap("tuck_%d" % v)
	cam.position = Vector3(-1.6, 1.6, -2.6)
	cam.look_at(Vector3(0, 0.95, 1.0))
	await frames(2)
	await snap("tuck_3")

func worn() -> void:                                        # every outfit on a bike, in race poses
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 34
	root.add_child(cam)
	for i in 6:
		var b := BikeVisual.new()
		var r := RiderRig.new()
		root.add_child(b)
		root.add_child(r)
		var fit := {"BARS": i % 3, "TOP": i % 5, "BOTTOM": [5, 28, 9, 19, 23, 27][i], "SHOES": i % 3, "BAG": i % 4, "HEADWEAR": 5 - i}
		b.setup(fit)
		r.setup(fit)
		b.crank_angle = i * 1.1
		b.pose(0, 0)
		b.position.x = i * 1.25
		r.position = b.position
		r.ride(b, 0.0, 0.0, 0.45 if i == 2 else 0.0, 1)
	for v in [["back", Vector3(3.1, 1.8, 6.4)], ["front", Vector3(3.1, 1.6, -6.6)], ["side", Vector3(9.2, 1.7, -3.2)], ["under", Vector3(-2.6, 1.0, 2.6)]]:
		cam.position = v[1]
		cam.look_at(Vector3(3.1, 0.85, 0) if v[0] in ["back", "front"] else (Vector3(5.6, 0.9, 0) if v[0] == "side" else Vector3(0.6, 0.9, 0)))
		await frames(2)
		await snap("worn_" + v[0])

func jackets() -> void:                                     # everything with a new cut, on the bike: riding, looking round, tucked, swinging, with every kind of bag
	var root := Node3D.new()
	add_child(root)
	get_viewport().scaling_3d_scale = 1.0
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 30
	root.add_child(cam)
	var look := ["wind/wind_chute", "hoodie/hoodie_brick", "surplus/surplus_sand", "hoodie/hoodie_hook", "wind/wind_floor", "surplus/surplus_shrub"]
	for i in 6:
		var b := BikeVisual.new()
		var r := RiderRig.new()
		root.add_child(b)
		root.add_child(r)
		var fit := {"BARS": i % 3, "TOP": Game.PARTS.TOP.find_custom(func(o: Array) -> bool: return o[1] == look[i]), "BOTTOM": i % 4, "SHOES": i % 3, "BAG": [0, 3, 2, 3, 5, 0][i], "HEADWEAR": [5, 2, 0, 5, 3, 1][i]}
		b.setup(fit)
		r.setup(fit)
		b.crank_angle = i * 1.1
		b.pose(0, 0)
		b.position.x = i * 1.25
		r.position = b.position
		r.ride(b, 0.0, 0.0, 0.45 if i == 2 else 0.0, 1, 0.0, 0.7 if i == 1 else 0.0, 0.0, 1.0 if i in [3, 4] else 0.0)
	for v in [["back", Vector3(3.1, 2.0, 7.0)], ["front", Vector3(3.1, 1.6, -7.2)], ["hood", Vector3(0.4, 2.2, 2.4)], ["roll", Vector3(3.6, 1.7, -2.6)]]:
		cam.position = v[1]
		cam.look_at({"hood": Vector3(1.25, 1.35, 0), "roll": Vector3(2.5, 1.2, 0)}.get(v[0], Vector3(3.1, 0.85, 0)))
		await frames(2)
		await snap("jackets_" + v[0])

func rivals() -> void:                                      # all of them on their own bikes, five to a picture
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 30
	root.add_child(cam)
	var dyes := Rival.DYES + Rival.DYES
	for i in Rival.ROSTER.size():
		var o: Array = Rival.ROSTER[i]
		var b := BikeVisual.new()
		var r := RiderRig.new()
		root.add_child(b)
		root.add_child(r)
		b.setup(o[1])
		r.setup(Rival.outfit(i, dyes[i] if "dyed" in Game.args else ""), o[2])
		b.pose(0, 0)
		b.position = Vector3(i % 5 * 1.25, 0, i / 5 * 40.0)
		r.position = b.position
		r.ride(b, 0.0, 0.0, 0.0, 1)
	for k in ceili(Rival.ROSTER.size() / 5.0):
		cam.position = Vector3(3.9, 1.6, k * 40.0 - 6.6)
		cam.look_at(Vector3(2.5, 0.85, k * 40.0))
		await frames(3)
		await snap("rivals_%d" % k)

func fast() -> void:
	Game.level = 0
	CityMap.load_level(0)
	var r := await _stage(3, Vector2(-130, -1000), 12.0)
	var p := r.player
	p.ai = null
	Input.action_press("throttle", 1.0)
	await _wait(20)
	await snap("fast_0plain")
	var o := r.bikes[1]
	o.ai = null
	for i in 50:
		o.pos = p.pos + Vector2(0, 3.0)
		o.heading = p.heading
		o.vel = p.vel
		await _wait(1)
	await snap("fast_1draft")
	p.eat()
	await _wait(26)
	await snap("fast_2bite")
	await _wait(40)
	await snap("fast_3fuel")
	Input.action_press("look_back")
	await _wait(6)
	await snap("fast_4back")
	await _wait(60)
	await snap("fast_5back")

func talk() -> void:
	Game.level = 1
	CityMap.load_level(1)
	var r := await _stage(3, Vector2(-150, 0), 12.0)
	r.time = 20.0
	r.player.bars = 1
	r.voices._quiet = 0.0
	await _wait(10)
	r.bikes[2].place_at(r.player.pos + Vector2(-1.5, 1.5), r.player.heading)
	r.bikes[2].struck(r.player, Vector2.DOWN)
	r.bikes[2].struck(r.player, Vector2.DOWN)
	await _wait(50)
	await snap("talk_0")

## The start line in every city, and a field of ten on the results screen.
func field() -> void:
	post()
	for i in CityMap.LEVELS.size():
		seed(3)
		Game.level = i
		var r := Race.new()
		add_child(r)
		await _wait(100)
		await snap("field_%s" % CityMap.LEVELS[i])
		if i == 0:
			r.countdown = 0.0
			r.player.ai = Rival.new(1.0, 0.8, 0.0)
			for b in r.bikes: b.state = Bike.S.RIDE
			await _wait(420)
			await snap("field_racing")
			r.player.place = 7
			r.player.state = Bike.S.DONE
			r._finish_race()
			await _wait(120)
			await snap("field_results")
		r.queue_free()
		await _wait(3)

## The field skidding in over the line: yours first, then what you see behind you. Add city names for other cities.
func finish() -> void:
	post()
	for i in CityMap.LEVELS.size():
		if not _wanted(i): continue
		Game.level = i
		CityMap.load_level(i)
		var e := CityMap.leg_dir(CityMap.FINISH)
		var r := await _stage(CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - e * 45.0, 13.5)
		for c in r.traffic.cars.duplicate():
			if c.pos.distance_to(r.player.pos) < 60.0:
				r.traffic.cars.erase(c)
				c.queue_free()
		while r.player.state == Bike.S.RIDE: await _wait(1)
		if "paid" in Game.args and Save.slot == 0:
			Save.open(1)
			r.player.place = 1
			r.purse = Save.raced(1, 200.0)
		if "win" in Game.args: r.player.stop_style = RiderRig.POSES.LOCK
		for k in 9:
			await snap("finish_%s_%d" % [CityMap.LEVELS[i], k])
			await _wait([18, 18, 24, 24, 36, 40, 50, 90, 1][k])
		if Save.slot > 0: Save.erase(Save.slot)
		r.queue_free()
		await _wait(3)

## Being paid, moment by moment, and what a purchase does to the money box.
func payday() -> void:
	post()
	Save.open(1)
	Game.level = CityMap.LEVELS.find("paris")
	CityMap.load_level(Game.level)
	var r := await _stage(CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH) * 30.0, 13.5)
	while r.player.state == Bike.S.RIDE: await _wait(1)
	r.player.place = 1
	r.purse = Save.raced(1, 200.0)
	while r.over_time < r.prize_at(): await _wait(1)
	r.seen_it()
	while r.over_time < r.results_at() + Race.PAID: await _wait(1)
	for k in 14:
		await snap("payday_%02d" % k)
		await _wait([7, 4, 4, 2, 4, 6, 8, 8, 10, 8, 10, 14, 14, 1][k])
	r.queue_free()
	await _wait(3)
	Save.mine.money = 1240
	var m := _menu(Menu.FITS)
	m.cheats = null
	m._move(1)
	m._swap(1)
	m._open_rack()
	await frames(70)
	m._take()
	m._bought(0)
	for k in 5:
		await frames([3, 9, 14, 20, 40][k])
		await snap("spent_%d" % k)
	Save.erase(1)


## Each closing pose, in the slide and at rest, close up.
func stops() -> void:
	post()
	Game.level = 0
	CityMap.load_level(0)
	var r := await _stage(CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH) * 8.0, 13.5)
	r.traffic.target = 0
	for c in r.traffic.cars: c.queue_free()
	r.traffic.cars.clear()
	r.hud.visible = false
	r.crowd.resize(0)
	for b in r.bikes: b.place_at(b.pos - CityMap.leg_dir(CityMap.FINISH) * 90.0, r.player.heading)
	for b in r.bikes: b.state = Bike.S.WRECKED
	var cam := Camera3D.new()
	cam.fov = 34
	add_child(cam)
	for pose in RiderRig.POSES.size():
		var b := r.bikes[pose + 1]
		b.state = Bike.S.RIDE
		b.place_at(CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH), r.player.heading)
		b.gate = CityMap.FINISH
		b.vel = CityMap.leg_dir(CityMap.FINISH) * 13.0
		b.stop_t = 0.0
		while b.state == Bike.S.RIDE: await _wait(1)
		b.stop_style = pose
		for k in 5:
			await _wait([14, 26, 40, 50, 30][k])
			b.stop_style = pose
			var e := CityMap.leg_dir(CityMap.FINISH)
			cam.position = b.position + Vector3(e.x, 0, e.y) * 3.6 + Vector3(-e.y, 0, e.x) * (1.8 if k % 2 else -1.8) + Vector3.UP * 1.25
			cam.look_at(b.position + Vector3.UP * 0.85)
			cam.make_current()
			await get_tree().process_frame
			await snap("stops_%d_%d" % [pose, k])
		b.place_at(b.pos + CityMap.leg_dir(CityMap.FINISH) * 60.0, 0.0)
		b.stop_to = b.pos
		b._stop_from = b.pos
		b._stop_mid = b.pos

func start() -> void:
	post()
	Game.level = 1
	CityMap.load_level(1)
	add_child(Race.new(true))
	await _wait(60)
	await snap("start_0")

func city() -> void:
	post()
	CityMap.load_level(0)
	add_child(Psx.environment())
	add_child(Psx.sun(CityMap.level.MOOD))
	var c := City.new()
	add_child(c)
	var t0 := Time.get_ticks_msec()
	c.build()
	print("city build ms ", Time.get_ticks_msec() - t0)
	var cam := Camera3D.new()
	cam.fov = 70
	cam.far = 900
	add_child(cam)
	for v in [["mall", Vector3(0, 2.2, -1215), Vector3(0, 14, -1300)], ["start", Vector3(0, 2.5, -1284), Vector3(0, 2, -1200)], ["drag", Vector3(-128, 2.5, -1080), Vector3(-131, 4, -900)], ["capitol", Vector3(0, 2.5, -330), Vector3(0, 14, -500)],
			["congress", Vector3(3, 3, -260), Vector3(0, 8, 0)], ["sixth", Vector3(60, 2.5, 2), Vector3(300, 6, 0)], ["i35", Vector3(385, 2.5, 3), Vector3(470, 4, 0)], ["east", Vector3(640, 2.5, 2), Vector3(820, 4, 0)], ["pedernales", Vector3(1042, 2.5, 60), Vector3(1040, 5, -160)],
			["bridge", Vector3(30, 9, 262), Vector3(0, 0, 340)], ["aerial", Vector3(-300, 260, 420), Vector3(250, 0, -100)], ["turn", Vector3(-128, 2.5, -480), Vector3(-130, 4, -420)]]:
		cam.position = v[1]
		cam.look_at(v[2])
		for i in 2: await get_tree().process_frame
		await snap("city_" + v[0])

func _stage(gate: int, at: Vector2, speed := 14.0) -> Race:
	seed(5)
	post()
	var r := Race.new(true)
	add_child(r)
	await _wait(20)                                              # a moment on the grid, as in a real race
	r.countdown = 0.0
	var d := CityMap.leg_dir(gate)
	var rt := Vector2(-d.y, d.x)
	for i in r.bikes.size():
		var b := r.bikes[i]
		b.state = Bike.S.RIDE
		b.place_at(at + d * [0, 7, 12, -9, 18, 26, 10, 15, 22, 5][i] + rt * [2, 4, 0, 3, 5, 2, 6, 2, 0, 0][i], atan2(-d.x, -d.y))
		b.gate = gate
		b.vel = d * speed
	r.traffic.target = r.rules.traffic
	r.traffic._cells.clear()
	r.traffic.focus = at
	for c in r.traffic.cars: c.queue_free()
	r.traffic.cars.clear()
	r.traffic.setup(r.city, at)
	r.crowd.resize(r.rules.crowd)
	r._camera(1.0, true)
	return r

## gates <city> <gates>: up to a checkpoint and through it, as you see it in a race
func gates() -> void:
	Game.level = CityMap.LEVELS.find(Game.args[2])
	CityMap.load_level(Game.level)
	for g in Array(Game.args).slice(3).map(func(x: String) -> int: return int(x)):
		var r := await _stage(g, CityMap.ROUTE[g] - CityMap.leg_dir(g) * 95.0)
		for i in 4:
			await _wait(80 if i == 0 else 70)
			await snap("gates_%s_%d_%d" % [Game.args[2], g, i])
		r.free()

## lights <cities>: the countdown as you see it from the grid
func lights() -> void:
	for i in CityMap.LEVELS.size():
		if not _wanted(i): continue
		Game.level = i
		CityMap.load_level(i)
		var r := Race.new(true)
		add_child(r)
		for k in 5:
			while r.countdown > [3.6, 2.6, 1.6, 0.0, 0.0][k] or r.time < [0.0, 0.0, 0.0, 0.25, 1.0][k]: await _wait(1)
			await snap("lights_%s_%d" % [CityMap.LEVELS[i], k])
		r.free()

## trophies [city ...]: every city's in its place from 1st to 3rd, or these ones in all three, from the front and from the side
func trophies() -> void:
	var cities: Array = Game.args.slice(2) if Game.args.size() > 2 else Array(CityMap.LEVELS)
	var some := Game.args.size() > 2
	for sheet in ceili(cities.size() / (1.0 if some else 8.0)):
		var views := []
		for i in (6 if some else 8):
			var n: int = sheet if some else sheet * 8 + i
			if n >= cities.size(): break
			var v := GearView.new(Vector2i(630, 530) if some else Vector2i(470, 530))
			v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			v.spin = false
			add_child(v)
			v.show_trophy((i if some else n) % 3 + 1, CityMap.LEVELS.find(cities[n]))
			v.turn = PI - (float(i / 3) * 1.9 if some else 0.25)
			var p := TextureRect.new()
			p.texture = v.get_texture()
			p.position = Vector2(10 + (i % 3) * 635, 5 + (i / 3) * 535) if some else Vector2(10 + (i % 4) * 475, 5 + (i / 4) * 535)
			p.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			add_child(p)
			views.append_array([v, p])
		await frames(6)
		await snap("trophies_%s" % (cities[sheet] if some else str(sheet + 1)))
		for v in views: v.free()

## den: the garage, station by station and on the way between them, with a trophy from everywhere
func den() -> void:
	Save.open(1)
	for i in CityMap.LEVELS.size(): Save.mine.trophies[CityMap.LEVELS[i]] = [1, 1, 2, 3, 2, 1, 3][i % 7]
	post()
	var m := Menu.new()
	add_child(m)
	m.cheats = null
	await frames(60)
	await snap("den_0_title")
	m.page = "garage"
	await frames(110)
	await snap("den_1_races")
	m._move(4)
	await frames(110)
	await snap("den_1_races2")
	for k in 4:
		m._pan(1)
		await frames(9)
		await snap("den_%d_way" % (k + 2))
		await frames(5)
		await snap("den_%d_way2" % (k + 2))
		await frames(110)
		await snap("den_%d_there" % (k + 2))
	m.set_process(false)
	m.ui.visible = false
	for k in 5:
		m.cam.look_at_from_position([Vector3(-2.2, 1.3, -0.6), Vector3(7.0, 1.5, 0.9), Vector3(1.4, 1.4, -0.2), Vector3(-4.4, 1.8, -0.2), Vector3(0.6, 1.9, 4.6)][k], [Vector3(-2.2, 1.35, -3.0), Vector3(7.2, 1.3, -2.4), Vector3(1.8, 1.2, -3.1), Vector3(-4.5, 1.7, -3.1), Vector3(1.0, 1.3, -3.1)][k])
		await frames(3)
		await snap("den_x%d" % k)
	Save.erase(1)

## prize <1, 2 or 3>: the trophy after the skid, moment by moment
func prize() -> void:
	post()
	Save.open(1)
	Game.level = CityMap.LEVELS.find("paris")
	CityMap.load_level(Game.level)
	var r := await _stage(CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH) * 30.0, 13.5)
	while r.player.state == Bike.S.RIDE: await _wait(1)
	r.player.place = int(Game.args[2])
	r.purse = Save.raced(r.player.place, 200.0)
	while r.over_time < r.prize_at(): await _wait(1)
	for k in 12:
		await _wait([6, 8, 8, 4, 5, 8, 12, 24, 40, 60, 60, 50][k])
		await snap("prize_%s_%02d" % [Game.args[2], k])
	Save.erase(1)

## replay <city> <seconds> <pictures> [camera]: a race with the computer riding for you, with a fall seven seconds before the end, then its replay
func replay() -> void:
	post()
	Game.level = CityMap.LEVELS.find(Game.args[2])
	CityMap.load_level(Game.level)
	seed(7)
	var r := Race.new(true)
	add_child(r)
	r.countdown = 2.0
	var stop := int(Game.args[3]) * 60
	Engine.time_scale = 3.0
	Engine.physics_ticks_per_second = 180
	while r.time * 60.0 < stop - 420: await _wait(1)
	r.player.crash("CAR", r.player.forward(), 7.0)
	while r.time * 60.0 < stop: await _wait(1)
	r.player.place_at(CityMap.ROUTE[-1] - CityMap.leg_dir(CityMap.FINISH) * 60.0, atan2(-CityMap.leg_dir(CityMap.FINISH).x, -CityMap.leg_dir(CityMap.FINISH).y))
	r.player.vel = CityMap.leg_dir(CityMap.FINISH) * 13.0
	r.player.gate = CityMap.FINISH
	while not r.tape.full: await _wait(1)
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = 60
	await _wait(60)
	await snap("replay_%s_results" % Game.args[2])
	print("  %d pictures" % r.tape.last())
	r.tape.start()
	for c in r.tape._cuts: print("  %5.1f %s %s" % [c[0] / Replay.RATE, c[1], r.tape._name(c[3])])
	if Game.args.size() > 5:                    # a view, or one shot of the crew all the way
		if not Game.args[5].is_valid_int(): r.tape._plans[1] = r.tape._plan(0, [Game.args[5]])
		r.tape.watch(int(Game.args[5]) if Game.args[5].is_valid_int() else 1)
	if "bare" in Game.args: r.tape.strip()
	var n := int(Game.args[4])
	for k in n:
		while r.tape.at < r.tape.last() * (k + 0.5) / n: await frames(1)
		await snap("replay_%s_%02d_%s" % [Game.args[2], k, r.tape.shot])
	r.tape.leave()
	await _wait(5)
	await snap("replay_%s_after" % Game.args[2])

## Full lock at top speed on the fastest bike, until it goes.
func slideout() -> void:
	post()
	for k in {"FRAME": 2, "RIMS": 2, "BARS": 2, "CRANKS": 2}: Game.loadout[k] = 2
	Game.level = CityMap.LEVELS.find("austin")
	CityMap.load_level(Game.level)
	var r := await _stage(3, Vector2(-134, -1000))
	r.player.ai = null
	r.player.pos.x = -126.0
	r.crowd.resize(0)
	r.traffic.target = 0
	for c in r.traffic.cars: c.queue_free()
	r.traffic.cars.clear()
	r.city.map._hash.clear()
	r.player.invuln = 0.0
	r.player.vel = r.player.forward() * r.player.top
	Input.action_press("throttle")
	Input.action_press("left")
	for i in 14:
		await get_tree().create_timer(0.17).timeout
		await snap("slideout_%02d" % i)
		print("  %d: %.0f mph, balance %.0f, state %d" % [i, r.player.speed() * 2.237, r.player.steady(), r.player.state])

## The title screen, and what Esc asks on it.
func leaving() -> void:
	post()
	var m := Menu.new()
	add_child(m)
	await frames(30)
	await snap("leaving_title")
	m.ask_exit()
	await frames(5)
	await snap("leaving_ask")

func _wait(n: int) -> void:
	for i in n: await get_tree().physics_frame

func tucson() -> void:
	post()
	CityMap.load_level(1)
	add_child(Psx.environment(1))
	add_child(Psx.sun(CityMap.level.MOOD))
	var c := City.new()
	add_child(c)
	var t0 := Time.get_ticks_msec()
	c.build()
	print("tucson build ms ", Time.get_ticks_msec() - t0)
	var cam := Camera3D.new()
	cam.fov = 70
	cam.far = 1400
	add_child(cam)
	var h := func(x: float, z: float, up: float) -> Vector3: return Vector3(x, CityMap.height(Vector2(x, z)) + up, z)
	for v in [["start", Vector3(476, 2.5, -340), Vector3(400, 2, -340)], ["oldmain", Vector3(450, 3, -340), Vector3(520, 9, -340)], ["fourth", Vector3(3, 2.5, -300), Vector3(0, 4, -100)], ["underpass", Vector3(-2, 2.5, -130), Vector3(0, 4, -60)], ["congress", Vector3(-20, 2.5, 3), Vector3(-200, 7, 0)],
			["courthouse", Vector3(-225, 2.5, 5), Vector3(-290, 9, -20)], ["i10", Vector3(-350, 2.5, 2), Vector3(-500, 5, 0)], ["amtn", Vector3(-440, 3, 3), Vector3(-700, 40, 60)], ["grande", Vector3(-558, 2.5, -60), Vector3(-560, 4, -300)], ["speedway", Vector3(-640, 2.5, -442), Vector3(-800, 10, -440)],
			["pass1", h.call(-930, -492, 3), h.call(-1010, -545, 6)], ["pass2", h.call(-1150, -515, 3), h.call(-1240, -455, 6)], ["pass3", h.call(-1420, -532, 3), h.call(-1510, -556, 6)], ["pass4", h.call(-1640, -476, 3), h.call(-1720, -469, 7)], ["aerial", Vector3(-1500, 190, -180), Vector3(-1350, 20, -520)]]:
		cam.position = v[1]
		cam.look_at(v[2])
		for i in 2: await get_tree().process_frame
		await snap("tuc_" + v[0])

func tride() -> void:
	Game.level = 1
	CityMap.load_level(1)
	await _stage(3, Vector2(-150, 0))
	for i in 3:
		await _wait(220)
		await snap("tride_%d" % i)

func sf() -> void:
	post()
	CityMap.load_level(2)
	add_child(Psx.environment(2))
	add_child(Psx.sun(CityMap.level.MOOD))
	var c := City.new()
	add_child(c)
	var t0 := Time.get_ticks_msec()
	c.build()
	print("sf build ms ", Time.get_ticks_msec() - t0)
	var cam := Camera3D.new()
	cam.fov = 70
	cam.near = 0.25
	cam.far = 1500
	add_child(cam)
	var h := func(x: float, z: float, up: float) -> Vector3: return Vector3(x, CityMap.height(Vector2(x, z)) + up, z)
	for v in [["ferry", h.call(440, 3, 3), h.call(550, 0, 22)], ["market1", h.call(474, 3, 2.6), h.call(300, 0, 6)], ["market2", h.call(60, 3, 2.6), h.call(-200, 0, 8)], ["pyramid", h.call(120, -90, 2.6), h.call(210, -225, 50)], ["castro", h.call(-299, 4, 2.6), h.call(-303, 90, 6)],
			["rainbow", h.call(-300, 118, 3), h.call(-303, 160, 0)], ["divis1", h.call(-478, 60, 2.6), h.call(-480, -200, 5)], ["divis2", h.call(-478, -210, 2.6), h.call(-480, -300, 6)], ["crest", h.call(-478, -292, 3), h.call(-480, -450, 1)], ["ladies", h.call(-486, -205, 2.6), h.call(-466, -250, 5)],
			["lombard", h.call(-500, -447, 2.6), h.call(-640, -455, 8)], ["finearts", h.call(-560, -447, 3), h.call(-600, -500, 10)], ["presidio1", h.call(-690, -449, 3), h.call(-760, -456, 6)], ["presidio2", h.call(-880, -546, 3), h.call(-960, -558, 5)], ["presidio3", h.call(-1070, -662, 3), h.call(-1180, -672, 6)],
			["gate1", h.call(-1215, -712, 3), h.call(-1394, -848, 34)], ["gate2", h.call(-1330, -800, 3), h.call(-1500, -927, 20)], ["gate3", h.call(-1600, -1002, 3), h.call(-1760, -1122, 25)], ["finish", h.call(-1770, -1130, 3), h.call(-1880, -1212, 8)], ["aerial", Vector3(-900, 230, -1250), Vector3(-1450, 30, -850)], ["citymap", Vector3(560, 260, 420), Vector3(-100, 0, -150)]]:
		cam.position = v[1]
		cam.look_at(v[2])
		for i in 2: await get_tree().process_frame
		await snap("sf_" + v[0])

func climb() -> void:
	Game.level = 1
	CityMap.load_level(1)
	await _stage(8, Vector2(-1210, -462))
	for i in 3:
		await _wait(260)
		await snap("climb_%d" % i)

func ride1() -> void:
	Game.level = 0
	CityMap.load_level(0)
	await _stage(3, Vector2(-130, -1000))
	for i in 3:
		await _wait(130)
		await snap("ride1_%d" % i)

## One thing out on the street: `ridden frame keirin_bend_black`.
func ridden() -> void:
	var cat: String = Game.args[2].to_upper()
	Game.loadout[cat] = Save.place(cat, Game.args[3])
	Game.level = 0
	CityMap.load_level(0)
	await _stage(3, Vector2(-130, -1000))
	for i in 3:
		await _wait(60)
		await snap("ridden_%s_%d" % [Game.args[3].get_file(), i])

func ride2() -> void:
	Game.level = 0
	CityMap.load_level(0)
	await _stage(6, Vector2(150, 0))
	for i in 3:
		await _wait(200)
		await snap("ride2_%d" % i)

func ride3() -> void:
	CityMap.load_level(0)
	var r := await _stage(9, Vector2(1040, 90))
	await _wait(120)
	await snap("ride3_0")
	r.player.pos = Vector2(1042, -140)
	await _wait(170)
	await snap("ride3_1")
	await _wait(120)
	await snap("ride3_2")

func action() -> void:
	CityMap.load_level(0)
	var r := await _stage(5, Vector2(0, -330))
	var p := r.player
	p.ai = null
	r.bikes[1].ai = null
	r.bikes[1].place_at(Vector2(-4.2, -330), PI)
	r.bikes[1].vel = Vector2(0, 14)
	p.attack()
	await _wait(14)
	await snap("act_swing")
	Input.action_press("skid", 0.8)
	Input.action_press("right", 1.0)
	await _wait(26)
	await snap("act_slide")
	Input.action_release("skid")
	Input.action_release("right")
	p.heading = PI
	p.crash("CAR", Vector2(0, -1), 14.0)
	await _wait(24)
	await snap("act_crash")
	await _wait(62)
	await snap("act_up")
	await _wait(62)
	await snap("act_lift")
	p.hp = 0.1
	p.crash("BUS", Vector2(0, -1), 14.0)
	await _wait(130)
	await snap("act_totaled")

func perf_austin() -> void:
	await _perf(0, 5, Vector2(0, -330))

func sfride() -> void:
	Game.level = 2
	CityMap.load_level(2)
	for v in [[1, Vector2(200, 0)], [4, Vector2(-480, -170)], [4, Vector2(-480, -318)], [8, Vector2(-1000, -612)], [11, Vector2(-1360, -822)]]:
		var r := await _stage(v[0], v[1])
		await _wait(110)
		await snap("sfride_%d" % int(-v[1].x + 200 - v[1].y))
		r.queue_free()
		await _wait(2)

func perf_sf() -> void:
	await _perf(2, 4, Vector2(-480, -120))

func perf_market() -> void:
	await _perf(2, 1, Vector2(380, 0))

func perf_bridge() -> void:
	await _perf(2, 11, Vector2(-1300, -777))

## Ten riders skidding in over the line.
func perf_finish() -> void:
	for i in CityMap.LEVELS.size():
		if not _wanted(i): continue
		CityMap.load_level(i)
		await _perf(i, CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH) * 40.0, 600)

func perf_tucson() -> void:
	await _perf(1, 8, Vector2(-1000, -545))

## perf_all <cities>: the start of every leg, one after another.
func perf_all() -> void:
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		CityMap.load_level(level)
		for g in range(1, CityMap.FINISH + 1, 3):
			printraw(CityMap.LEVELS[level], " leg ", g, " ")
			await _perf(level, g, CityMap.ROUTE[g - 1].lerp(CityMap.ROUTE[g], 0.3), 200)

## drive <cities>: 55 seconds of a real race from the grid, the computer riding for you. How long frames take, and where the slow ones are.
func drive() -> void:
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		seed(4)
		Game.difficulty = 1
		Game.level = level
		CityMap.load_level(level)
		var r := Race.new(true)
		add_child(r)
		post()
		await _wait(30)
		var took := []
		var slow := []
		var t := Time.get_ticks_usec()
		var from := t
		while t - from < 55000000:
			await get_tree().process_frame
			var ms := (Time.get_ticks_usec() - t) / 1000.0
			t = Time.get_ticks_usec()
			took.append(ms)
			if ms > 16.7: slow.append("%.0f ms at %.0f s %s" % [ms, (t - from) / 1e6, r.player.pos.round()])
		took.sort()
		var n := took.size()
		print("DRIVE %s: avg %.2f p95 %.2f p99 %.2f worst %.1f | over 8.3 ms: %.1f%%, over 16.7 ms: %d %s" % [CityMap.LEVELS[level], 55000.0 / n, took[int(n * 0.95)], took[int(n * 0.99)], took[-1], 100.0 * took.filter(func(x: float) -> bool: return x > 8.33).size() / n, slow.size(), slow.slice(0, 6)])
		r.queue_free()
		await _wait(3)

## What a city is made of: things to draw, by kind.
func _census(c: City) -> void:
	var n := {"blocks": 0, "chunks": 0, "landmarks": 0}
	var props := {}
	for o in c.get_children():
		if o is MultiMeshInstance3D:
			var h: float = o.multimesh.mesh.get_aabb().size.y
			var id := "%s %.1f m" % [",".join(range(o.multimesh.mesh.get_surface_count()).map(func(i: int) -> String: return o.multimesh.mesh.surface_get_material(i).resource_name).slice(0, 2)), h]
			props[id] = props.get(id, 0) + o.multimesh.mesh.get_surface_count()
		elif o is MeshInstance3D:
			if o.visibility_range_end > 0.0: n.chunks += 1
			n["blocks" if o.visibility_range_end > 0.0 else "landmarks"] += o.mesh.get_surface_count()
	var ids := props.keys()
	ids.sort_custom(func(a: String, b: String) -> bool: return props[a] > props[b])
	print("avg ", n, " props ", props.values().reduce(func(a: int, b: int) -> int: return a + b, 0), " ", ids.slice(0, 14).map(func(i: String) -> String: return "%s: %d" % [i, props[i]]))

## The same count for every city, without a window: godot --headless ... census
func census() -> void:
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		Game.level = level
		CityMap.load_level(level)
		var c := City.new()
		add_child(c)
		c.build()
		printraw(CityMap.LEVELS[level], " ")
		_census(c)
		c.free()

## film <name> [index of a place in RACES, RACES, CRUISES, RACES, FINISHES]: the opening film, two pictures a bar
func film() -> void:
	post()
	get_window().size = Vector2i(1920, 1080)
	var f := Film.new()
	f.sync = false
	if Game.args.size() > 7:
		for i in 5:
			var n := int(Game.args[3 + i])
			f.picks.append([Film.RACES, Film.RACES, Film.CRUISES, Film.RACES][i][n] if i < 4 else [Film.FINISHES[n], 0, 0.0])
	add_child(f)
	print("FILM ", f.picks)
	var next := 0.1
	if Game.args[2].begins_with("strip"):                    # the moving shots, eight pictures a bar, to watch the movement
		while f.t < 31.0:
			await get_tree().process_frame
			if f.card == "" and f.shot in ["swoop", "lead", "curb", "crane", "dolly", "skid", "orbit"] and f.t >= next:
				next = f.t + 0.12
				await snap("%s_%05.2f_%s" % [Game.args[2], f.t, f.shot])
		return
	if Game.args[2].begins_with("end"):                      # frame by frame into the logo: run it with --fixed-fps 30
		while f.t < 31.4:
			await get_tree().process_frame
			if f.t > 29.9: await snap("%s_%06.3f_%s" % [Game.args[2], f.t, f.card if f.card else f.shot])
		return
	while f.t < 33.0:
		await get_tree().process_frame
		if f.t >= next:
			await snap("film_%s_%05.2f" % [Game.args[2], next])
			next += 0.5 if next < 30.0 else 0.1875

## attract: the real thing in real time, to see that it keeps up with the music. No --fixed-fps.
func attract() -> void:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	main.screen.finished.emit()                              # past the credits
	var f: Film = main.screen
	print("FILM ", f.picks)
	var slow := []
	var off := 0.0
	var n := 0
	var last := Time.get_ticks_usec()
	while main.screen == f:
		await get_tree().process_frame
		if main.screen != f: break
		var now := Time.get_ticks_usec()
		var ms := (now - last) / 1000.0
		last = now
		if f.card == "" and f.race:
			n += 1
			if ms > 20.0: slow.append("%.1f ms at bar %.2f (%s)" % [ms, f.t, f.shot])
			off = maxf(off, absf(Game.music_at() / Film.BAR - f.t))
		elif ms > 100.0: print("  load %.0f ms behind '%s', done at bar %.2f" % [ms, f.card, f.t])
	print("  %d frames on screen, %d over 20 ms, furthest off the music %.0f ms" % [n, slow.size(), off * Film.BAR * 1000.0], slow)
	print("  then: ", main.screen.get("page"), ", music ", Game._music.stream.resource_path)

## demos <cities>: the demo race of each city, a picture every 7 seconds until it is over
func demos() -> void:
	post()
	get_window().size = Vector2i(1920, 1080)
	for i in CityMap.LEVELS.size():
		if not _wanted(i): continue
		var c: String = CityMap.LEVELS[i]
		var r := Film.demo(c)
		add_child(r)
		var n := 0
		while r.age < 45.0 and r.over_time < 8.0:
			await get_tree().process_frame
			if r.age >= 1.0 + n * 7.0:
				await snap("demo_%s_%d" % [c, n])
				n += 1
		print("DEMO %s %s: %.0f s, place %d of %d, %d crashes, finished %d, %s" % [c, r.player.racer, r.age, r.standings().find(r.player) + 1, r.bikes.size(), r.player.crashes, r.player.place, Bike.S.keys()[r.player.state]])
		r.free()

## fonts: the small text, in the places with the most to read
func fonts() -> void:
	post()
	process_mode = Node.PROCESS_MODE_ALWAYS
	var each := func(what: String) -> void:
		for n in 3: await get_tree().process_frame
		await snap("fonts_" + what)
	Save.open(1)
	load(Menu.CHEATS).few()
	var m := _menu()
	m.cheats = null
	await frames(60)
	m.t = 100.1
	await each.call("races")
	m._pan(1)
	m._swap(1)
	m._open_rack()
	await frames(80)
	await each.call("shop")
	m._close()
	m._pan(3)
	await frames(120)
	await each.call("laptop")
	m.free()
	Save.erase(1)
	var r := Film.demo("paris")
	r.mode = Race.PLAY
	r.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(r)
	while r.age < 3.0: await get_tree().process_frame
	get_tree().paused = true
	await each.call("race")
	get_tree().paused = false
	r.voices.captions = {"ann": ["RIDER DOWN! RIDER DOWN!", PixelUI.YEL, 99.0, true], "street": ["DRIVER: GET ON THE SIDEWALK!", Color("ffb03a"), 99.0, true]}
	r.player.balance = 40.0
	for words in [["DOORED!", Color("ff3a3a")], ["CARBO-LOAD!", Color("ffb03a")], ["WRONG WAY", PixelUI.HOT], ["SEINE LANGUAGE TAKEN DOWN!", Color("a8ff48")], ["SEINE LANGUAGE DOWN! +1 BAR", Color("a8ff48")]]:
		r.hud.flash(words[0], 9.0, words[1])
		await each.call("popup_" + words[0].get_slice("!", 0).replace(" ", "_").to_lower())

## scenic <cities>: a small picture of every leg from the saddle, to pick good stretches from (scripts/film.gd)
func scenic() -> void:
	post()
	get_window().size = Vector2i(1920, 1080)
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		CityMap.load_level(level)
		var r := Race.new()
		r.mode = Race.FILM
		r.level = level
		r.star = 0
		r.riders = 1
		add_child(r)
		for g in range(1, CityMap.FINISH + 1):
			var a := CityMap.near_s(CityMap.ROUTE[g - 1])
			var b := CityMap.near_s(CityMap.ROUTE[g])
			for f in [0.15, 0.55]:
				var p := CityMap.line_point(lerpf(a, b, f))
				var d := Vector3(p[1].x, 0, p[1].y)
				r.cam.position = Vector3(p[0].x, CityMap.height(p[0]) + 3.0, p[0].y)
				r.cam.look_at(r.cam.position + d + Vector3.UP * 0.06)
				for k in 3: await get_tree().process_frame
				await snap("scenic_%s_%02d_%d" % [CityMap.LEVELS[level], g, f * 100])
		r.free()

## legs <cities>: every leg, with the time split up. Add no_rain, no_cars, no_crowd, no_city or no_shadow to leave something out.
func legs() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		Game.difficulty = 1
		Game.level = level
		CityMap.load_level(level)
		var all := []
		for g in range(1, CityMap.FINISH + 1):
			var r := await _stage(g, CityMap.ROUTE[g - 1].lerp(CityMap.ROUTE[g], 0.3))
			for n in r.find_children("*", "CPUParticles3D", true, false): if "no_rain" in Game.args and n.amount > 200: n.queue_free()
			if "no_cars" in Game.args: r.traffic.visible = false
			if "no_crowd" in Game.args: r.crowd.visible = false
			if "no_city" in Game.args: r.city.visible = false
			for n in r.city.get_children():
				var kind := "no_props" if n is MultiMeshInstance3D else ("no_blocks" if n is MeshInstance3D and n.visibility_range_end > 0.0 else "no_landmarks")
				if kind in Game.args: n.visible = false
			if g == 1 and "census" in Game.args: _census(r.city)
			for k in 60: await get_tree().process_frame
			var took := []
			var cpu := 0.0
			var gpu := 0.0
			var t := Time.get_ticks_usec()
			for k in 300:
				await get_tree().process_frame
				took.append((Time.get_ticks_usec() - t) / 1000.0)
				t = Time.get_ticks_usec()
				cpu += RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()) / 300.0
				gpu += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()) / 300.0
			all.append_array(took)
			took.sort()
			print("%s %d: avg %.2f p95 %.2f p99 %.2f | render cpu %.2f gpu %.2f | cars %d draws %d ktris %d" % [CityMap.LEVELS[level], g, took.reduce(func(a: float, b: float) -> float: return a + b) / 300.0, took[285], took[297], cpu, gpu, r.traffic.cars.size(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
			r.queue_free()
			await _wait(2)
		all.sort()
		print("ALL %s: avg %.2f p95 %.2f p99 %.2f" % [CityMap.LEVELS[level], all.reduce(func(a: float, b: float) -> float: return a + b) / all.size(), all[int(all.size() * 0.95)], all[int(all.size() * 0.99)]])

func _perf(level: int, gate: int, at: Vector2, frames := 900) -> void:
	Game.difficulty = 2
	Game.level = level
	CityMap.load_level(level)
	var r := await _stage(gate, at)
	for k in 60: await get_tree().process_frame
	var t0 := Time.get_ticks_usec()
	var worst := 0
	for k in frames:
		var t := Time.get_ticks_usec()
		await get_tree().process_frame
		var took := Time.get_ticks_usec() - t
		worst = maxi(worst, took)
		if took > 25000: print("hitch: %d ms at frame %d, player %s doing %s, bikes %s" % [took / 1000, k, r.player.pos.round(), Bike.S.keys()[r.player.state], r.bikes.map(func(b: Bike) -> String: return Bike.S.keys()[b.state])])
	print("cars %d" % r.traffic.cars.size())
	print("perf: avg %.2f ms, worst %.2f ms, draw calls %d, tris %d" % [(Time.get_ticks_usec() - t0) / 1000.0 / frames, worst / 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	r.queue_free()
	await _wait(2)

## Flicker check: creep the camera (step=0.015 m a frame) and dump raw frames. A pixel that changes and changes straight back is a flicker; tests/flicker.py counts them.
const CREEP := {0: [[Vector3(-128, 2.2, -1080), Vector3(-131, 2.0, -900)], [Vector3(0, 2.2, -330), Vector3(0, 3, -520)], [Vector3(3, 2.2, -260), Vector3(0, 4, 0)], [Vector3(60, 2.2, 2), Vector3(300, 3, 0)], [Vector3(640, 2.2, 2), Vector3(820, 3, 0)], [Vector3(0, 2.2, -1270), Vector3(0, 3, -1180)]],
	1: [[Vector3(476, 2.2, -340), Vector3(400, 2, -340)], [Vector3(3, 2.2, -300), Vector3(0, 3, -100)], [Vector3(-20, 2.2, 3), Vector3(-200, 4, 0)], [Vector3(-350, 2.2, 2), Vector3(-500, 3, 0)], [Vector3(-558, 2.2, -60), Vector3(-560, 3, -300)], [Vector3(-640, 2.2, -442), Vector3(-800, 5, -440)], [Vector3(-1420, 0, -532), Vector3(-1510, 0, -556)]],
	2: [[Vector3(474, 0, 3), Vector3(300, 0, 0)], [Vector3(-299, 0, 4), Vector3(-303, 0, 90)], [Vector3(-478, 0, 60), Vector3(-480, 0, -200)], [Vector3(-478, 0, -292), Vector3(-480, 0, -450)], [Vector3(-880, 0, -546), Vector3(-960, 0, -558)], [Vector3(-1330, 0, -800), Vector3(-1500, 0, -927)], [Vector3(-1600, 0, -1002), Vector3(-1760, 0, -1122)]]}

var _held: Shader

## The slow checks do every city, or only the ones named after them.
func _wanted(level: int) -> bool:
	return CityMap.LEVELS[level] in Game.args or not Array(Game.args).any(func(a: String) -> bool: return a in CityMap.LEVELS)

func creep() -> void:
	for a in Game.args.slice(2):                                 # try a shader change without editing it: "from=>to"
		if "=>" in a:
			_held = load("res://shaders/psx.gdshader")                # keep a reference, or it is reloaded unchanged
			assert(a.get_slice("=>", 0) in _held.code)
			_held.code = _held.code.replace(a.get_slice("=>", 0), a.get_slice("=>", 1))
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		CityMap.load_level(level)
		var views: Array = CREEP.get(level, [])
		if views.is_empty():
			for g in range(1, CityMap.FINISH + 1):
				var a := CityMap.ROUTE[g - 1].lerp(CityMap.ROUTE[g], 0.35)
				var b := a + CityMap.leg_dir(g) * 120.0
				views.append([Vector3(a.x, 0, a.y), Vector3(b.x, 0, b.y)])
		var root := Node3D.new()
		add_child(root)
		root.add_child(Psx.environment(CityMap.level.MOOD))
		root.add_child(Psx.sun(CityMap.level.MOOD))
		var c := City.new()
		root.add_child(c)
		c.build()
		var cam := Camera3D.new()
		cam.fov = 70
		cam.near = 0.25
		var step := 0.015
		for a in Game.args.slice(2):
			if a.begins_with("near="): cam.near = float(a.trim_prefix("near="))
			if a.begins_with("step="): step = float(a.trim_prefix("step="))
		cam.far = 900
		root.add_child(cam)
		for k in views.size():
			var v: Array = views[k].duplicate()
			if v[0].y == 0.0: for i in 2: v[i].y = CityMap.height(Vector2(v[i].x, v[i].z)) + 2.2
			var f := FileAccess.open("%s/creep_%d_%d.raw" % [out, level, k], FileAccess.WRITE)
			for i in 14:
				cam.position = v[0] + (v[1] - v[0]).normalized() * i * step
				cam.look_at(v[1])
				await RenderingServer.frame_post_draw
				if i > 1:
					var img := get_viewport().get_texture().get_image()
					img.convert(Image.FORMAT_RGB8)
					if i == 2: f.store_32(img.get_width()); f.store_32(img.get_height())
					f.store_buffer(img.get_data())
		root.free()

## Every triangle in every city and every model, for tests/flicker.py to search for overlapping surfaces.
func tris() -> void:
	var dump := func(f: FileAccess, name_: String, mesh: Mesh, xf: Transform3D, override: Callable) -> void:
		for s in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(s)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: Variant = arr[Mesh.ARRAY_INDEX]
			var order: Array = Array(idx) if idx != null else range(v.size())
			var id: String = override.call(s)
			for i in range(0, order.size(), 3):
				var p: Array = [0, 1, 2].map(func(k: int) -> String: var q: Vector3 = xf * v[order[i + k]]; return "%.4f %.4f %.4f" % [q.x, q.y, q.z])
				f.store_line("%s|%s|%s" % [name_, id, " ".join(p)])
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		CityMap.load_level(level)
		var c := City.new()
		c._flush_ids = true
		add_child(c)
		c.build()
		var f := FileAccess.open("%s/tris_%d.txt" % [out, level], FileAccess.WRITE)
		for m in c.get_children():
			if m is MeshInstance3D and m.mesh is ArrayMesh and m.has_meta("ids"): dump.call(f, "city", m.mesh, m.transform, func(s: int) -> String: return m.get_meta("ids")[s])
		c.free()
	var f := FileAccess.open(out + "/tris_models.txt", FileAccess.WRITE)
	for m in ["bike", "rider", "vehicles", "landmarks"] + CityMap.LEVELS.slice(1):
		Psx._load(m)
		for o in Psx._scenes[m]:
			var mesh: Mesh = Psx._scenes[m][o]
			dump.call(f, m + "/" + o, mesh, Transform3D.IDENTITY, func(s: int) -> String: return mesh.surface_get_material(s).resource_name)

## Everything that drives, from in front and from behind.
func cars() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 34
	root.add_child(cam)
	var all := []
	for l in ["austin", "cdmx", "jakarta", "kigali", "lisbon", "london", "melbourne", "nyc", "paris", "seoul", "seattle", "bogota"]:
		CityMap.load_level(CityMap.LEVELS.find(l))
		var local: Dictionary = CityMap.opt("CARS", {})
		for kind in Traffic.KINDS:
			if local.has(kind) or l == "austin" or kind == "Bus": all.append(Traffic.dressed(kind, all.size() % 5))
	CityMap.load_level(0)
	for kind in ["Sedan", "Pickup", "Van"]: for how in Traffic.STATE.size(): all.append(Traffic.dressed(kind, how))
	for i in all.size():
		all[i].position.x = i * 40.0
		root.add_child(all[i])
		var long: float = all[i].mesh.get_aabb().size.z
		for back in 2:
			cam.position = Vector3(i * 40.0 + long * 0.9 + 1.4, 2.0 + long * 0.08, (long * 0.95 + 1.6) * (1 if back else -1))
			cam.look_at(Vector3(i * 40.0, 0.8 + long * 0.05, 0))
			for w in 2: await get_tree().process_frame
			await snap("cars_%02d_%d" % [i, back])

## The steel truck, new, used and old, from all round; then a row of cars every four seconds, for the lights underneath.
func wedge() -> void:
	CityMap.load_level(0)
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 34
	root.add_child(cam)
	for how in [0, 1, 3]:
		var car := Traffic.dressed("Pickup", how)
		while not range(car.mesh.get_surface_count()).any(func(i: int) -> bool: return car.mesh.surface_get_material(i).resource_name == "steel"):
			car.free()
			car = Traffic.dressed("Pickup", how)
		root.add_child(car)
		for k in 6:
			var a := k * TAU / 6.0 + 0.5
			cam.position = Vector3(sin(a) * 9.0, 2.2, -cos(a) * 9.0)
			cam.look_at(Vector3(0, 0.9, 0))
			for w in 2: await get_tree().process_frame
			await snap("wedge_%d_%d" % [how, k])
		car.free()
	var kinds := ["Sedan", "Pickup", "Robotaxi", "Van", "Bus"]
	for k in 5:
		var car := Traffic.dressed(kinds[k], 1)
		car.position = Vector3(k * 4.4 - 8.8, 0, 0)
		car.rotation.y = 0.5
		root.add_child(car)
	cam.position = Vector3(0, 3.4, -21)
	cam.look_at(Vector3(0, 0.4, 0))
	for k in 5:
		await snap("glow_%d" % k)
		await get_tree().create_timer(4.0).timeout

## Everybody in the crowd, front and back, standing and mid-stride; then on the street.
func peds() -> void:                                        # everybody in every look; `peds 0 1 2 10` for some of them, `phones` to have them read
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 24
	root.add_child(cam)
	Crowd._build_meshes()
	var some: Array = range(Crowd.KINDS.size()).filter(func(k: int) -> bool: return str(k) in Game.args)
	for k: int in some if some else range(Crowd.KINDS.size()):
		for back in 2:
			var row := Node3D.new()
			root.add_child(row)
			for l in Crowd._meshes[k][0].size():
				var m := MultiMesh.new()
				m.transform_format = MultiMesh.TRANSFORM_3D
				m.use_custom_data = true
				m.use_colors = true
				m.mesh = Crowd._meshes[k][0][l]
				m.instance_count = 1
				m.set_instance_transform(0, Transform3D(Basis(Vector3.UP, PI * back + [0.45, 0.0, -0.45][l]), Vector3(1.05 * l, 0, 0)))
				m.set_instance_color(0, Color((1.0 if k in Crowd.RIGHT else -1.0) if "phones" in Game.args else 0.0, 0.0, 0.0))
				m.set_instance_custom_data(0, Color(k * 0.7, 0.9 if back else 0.0, 0.0, (k * 5 + 2 + l * 3) % 16 * 16 + (k * 7 + 1 + l * 2) % 16))
				var n := MultiMeshInstance3D.new()
				n.multimesh = m
				n.material_override = Crowd._look
				row.add_child(n)
			cam.position = Vector3(1.05, 1.45, -5.2)
			cam.look_at(Vector3(1.05, 0.96, 0))
			await _wait(3)
			await snap("peds_%02d_%d" % [k, back])
			row.queue_free()

func walkers() -> void:
	for v in [[0, 4, Vector2(9.6, -300)], [0, 6, Vector2(300, 10.2)], [1, 2, Vector2(-10, -260)], [2, 1, Vector2(250, 12)], [2, 4, Vector2(-489.5, -120)]]:
		Game.level = v[0]
		CityMap.load_level(v[0])
		var r := await _stage(v[1], v[2], 9.0)
		r.player.invuln = INF
		for k in 3:
			await _wait(35)
			await snap("walkers_%d_%d_%d" % [v[0], v[1], k])
		r.queue_free()
		await _wait(2)

## People on a city's sidewalk, from close by. Numbers after it: only these kinds.
func folk(level: int) -> void:
	Game.level = level
	CityMap.load_level(level)
	var gate := 2
	while CityMap.ROUTE[gate].distance_to(CityMap.ROUTE[gate - 1]) < 150.0: gate += 1
	var d := CityMap.leg_dir(gate)
	var r := await _stage(gate, CityMap.ROUTE[gate - 1] + d * 90.0, 0.0)
	r.player.invuln = INF
	r.hud.visible = false
	var some: Array = range(Crowd.KINDS.size()).filter(func(k: int) -> bool: return str(k) in Game.args)
	for q in r.crowd.peds:
		if some.is_empty(): break
		q.kind = some[randi() % some.size()]
		q.look = r.crowd._dress()
		q.phone = 0
		q.read = 0.0
	var cam := Camera3D.new()
	cam.fov = 45
	cam.far = 3000
	add_child(cam)
	cam.make_current()
	await _wait(40)
	var near := r.crowd.peds.filter(func(q: Crowd.Ped) -> bool: return not CityMap.on_road(q.pos))
	near.sort_custom(func(a: Crowd.Ped, b: Crowd.Ped) -> bool: return a.pos.distance_to(r.player.pos) < b.pos.distance_to(r.player.pos))
	for k in 4:
		var q: Crowd.Ped = near[k * 2]
		var at := q.pos + q.facing.rotated(0.5) * 5.0
		cam.position = Vector3(at.x, CityMap.hill(at) + 1.6, at.y)
		cam.look_at(Vector3(q.pos.x, CityMap.hill(q.pos) + 1.05, q.pos.y))
		await _wait(2)
		await snap("folk_%s_%d" % [CityMap.LEVELS[level], k])

## What comes out of cars, from right behind them: clunkers under way, clunkers standing still, then cars that are merely not new.
func fumes(level: int) -> void:
	Game.level = level
	CityMap.load_level(level)
	var r := await _stage(2, CityMap.ROUTE[1] + CityMap.leg_dir(2) * 60.0, 0.0)
	r.player.invuln = INF
	r.hud.visible = false
	var cam := Camera3D.new()
	cam.fov = 45
	cam.far = 3000
	add_child(cam)
	cam.make_current()
	await _wait(90)
	for want: Array in [["move", 14, true], ["stop", 14, false], ["faint", 9, true]]:
		var got := r.traffic.cars.filter(func(c: Traffic.Car) -> bool: return (c.spd > 8.0) == want[2] and c.curve.is_empty() and c.find_children("*", "CPUParticles3D", true, false).any(func(p: CPUParticles3D) -> bool: return p.amount == want[1]))
		for k in mini(2, got.size()):
			for t in 50:
				if not is_instance_valid(got[k]): break
				var at: Vector2 = got[k].pos - got[k].facing.rotated(0.35) * (got[k].hl + 5.5)
				cam.position = Vector3(at.x, CityMap.hill(at) + 1.7, at.y)
				cam.look_at(got[k].position + Vector3.UP * 0.7)
				await _wait(1)
			await snap("fumes_%s_%s_%d" % [CityMap.LEVELS[level], want[0], k])

## Riding into somebody, frame by frame.
func pedhit() -> void:
	for v in [[0, 0.0], [1, 0.48]]:
		Game.level = 0
		CityMap.load_level(0)
		var r := await _stage(5, Vector2(12.5, -290))
		r.crowd.target = 0
		r.crowd.peds.clear()
		for k in 3:
			var q := Crowd.Ped.new()
			q.kind = [3, 12, 6][k]
			q.block = 3
			q.side = 3
			q.t = [106.0, 92.0, 84.0][k]
			q.off = 2.5
			q.want = 2.5
			q.wear = [50, 87, 133][k]
			q.state = Crowd.P.STAND
			q.stay = 99.0
			q.wary = 99.0
			q.facing = Vector2(0, -1)
			q.tall = Crowd._meshes[q.kind][1]
			r.crowd._place(q)
			r.crowd.peds.append(q)
		r.player.place_at(r.crowd._at(3, 3, 118.0, 2.5) + Vector2(v[1], 0), PI)
		r.player.ai = null
		r.player.vel = Vector2(0, 12)
		r._camera(1.0, true)
		for k in 9:
			await _wait(16)
			await snap("pedhit_%d_%d" % [v[0], k])
		r.queue_free()
		await _wait(2)


## Every leg of a route: from its start, and from the middle. Then the finish and two views from the air.
func tour(level: int) -> void:
	post()
	Game.level = level
	CityMap.load_level(level)
	add_child(Psx.environment(CityMap.level.MOOD))
	add_child(Psx.sun(CityMap.level.MOOD))
	var c := City.new()
	add_child(c)
	var t0 := Time.get_ticks_msec()
	c.build()
	print("build ms ", Time.get_ticks_msec() - t0)
	var cam := Camera3D.new()
	cam.fov = 70
	cam.near = 0.25
	cam.far = Psx.MOODS[CityMap.level.MOOD].far
	add_child(cam)
	var k := 0
	for g in range(1, CityMap.FINISH + 1):
		var a := CityMap.ROUTE[g - 1]
		var b := CityMap.ROUTE[g]
		var d := CityMap.leg_dir(g)
		for f in ([0.0, 0.5] if a.distance_to(b) > 170.0 else [0.2]):
			var p := a.lerp(b, f) + d * (12.0 if f == 0.0 else 0.0) + d.orthogonal() * -1.5
			var q := p + d * 40.0
			cam.position = Vector3(p.x, CityMap.height(p) + 2.6, p.y)
			cam.look_at(Vector3(q.x, CityMap.height(q) + 6.0, q.y))
			for i in 2: await get_tree().process_frame
			await snap("tour_%s_%02d" % [CityMap.LEVELS[level], k])
			k += 1
	var mid := Vector2.ZERO
	for p in CityMap.ROUTE: mid += p / CityMap.ROUTE.size()
	for v in 2:
		cam.far = 3000
		cam.position = Vector3(mid.x + [330, -520][v], [260, 330][v], mid.y + [520, 420][v])
		cam.look_at(Vector3(mid.x, 0, mid.y))
		for i in 2: await get_tree().process_frame
		await snap("tour_%s_air%d" % [CityMap.LEVELS[level], v])


## From wherever you like: look_nyc 0,0,50,-60 1.8,-300,-90,-300,0 ... stands at x,z (or height,x,z) and looks at x,z.
func look(level: int) -> void:
	Game.level = level
	CityMap.load_level(level)
	add_child(Psx.environment(CityMap.level.MOOD))
	add_child(Psx.sun(CityMap.level.MOOD))
	var c := City.new()
	add_child(c)
	c.build()
	var cam := Camera3D.new()
	cam.fov = 70
	cam.far = 3000
	add_child(cam)
	post()
	for k in range(2, Game.args.size()):
		var v := Array(Game.args[k].split_floats(","))
		if v.size() < 4: continue
		if v.size() < 5: v.push_front(2.2)
		var high: bool = v[0] > 20.0
		cam.position = Vector3(v[1], CityMap.height(Vector2(v[1], v[2])) + v[0], v[2])
		cam.look_at(Vector3(v[3], 0.0 if high else cam.position.y + 4.0, v[4]))
		for i in 3: await get_tree().process_frame
		await snap("look_%s_%d" % [CityMap.LEVELS[level], k - 2])


## Every model made for a city, on its own, from the front corner.
func zoo(level: int) -> void:
	Game.level = level
	CityMap.load_level(level)
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment(2))
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 35
	cam.far = 5000
	root.add_child(cam)
	RenderingServer.global_shader_parameter_set("grime", CityMap.opt("grime", 0.08))
	Psx._load(CityMap.LEVELS[level])
	for o in Psx._scenes[CityMap.LEVELS[level]]:
		var m := Psx.part(CityMap.LEVELS[level], o, {}, {}, true)
		root.add_child(m)
		var b := m.mesh.get_aabb()
		var r := b.size.length() * 0.5
		cam.position = b.get_center() + Vector3(0.55, 0.28, 1.0).normalized() * r * 3.4
		cam.look_at(b.get_center())
		for i in 2: await get_tree().process_frame
		await snap("zoo_%s_%s" % [CityMap.LEVELS[level], o])
		m.free()


## Mid-race on three streets of a city, with everybody about.
func ride(level: int) -> void:
	for g in [1, 3, CityMap.info(level).ROUTE.size() - 2]:
		Game.level = level
		CityMap.load_level(level)
		var r := await _stage(g, CityMap.ROUTE[g - 1] + CityMap.leg_dir(g) * 40.0)
		await _wait(100)
		await snap("ride_%s_%d" % [CityMap.LEVELS[level], g])
		r.queue_free()
		await _wait(2)

## asks: the two lists that come up over everything, in a race and in the garage.
func asks() -> void:
	post()
	get_window().size = Vector2i(1920, 1080)
	var m := _menu(0)
	await frames(90)
	await snap("asks_garage")
	m.leave = 2
	await frames(3)
	await snap("asks_leave")
	m.free()
	var r := Film.demo("paris")
	r.mode = Race.PLAY
	add_child(r)
	await frames(120)
	r.hud.paused = true
	await frames(3)
	await snap("asks_pause")


## Everything there is to wear or to put on the bike, one picture a slot: each piece from the front and the back (a bike from the right and the left), sharper than the game shows it, with its name and where it comes from in Game.PARTS.
func wardrobe() -> void:                                    # or `wardrobe bag` for one slot, `wardrobe headwear racer` for one type
	var wanted: String = "" if Game.args.size() < 3 or Game.args[2].begins_with("--") else Game.args[2]
	var only: String = "" if Game.args.size() < 4 or Game.args[3].begins_with("--") else Game.args[3]
	var turn := 0.0                                        # `wardrobe bag sling turn=90` looks at it from the side
	for g in Game.args: if g.begins_with("turn="): turn = deg_to_rad(float(g.substr(5)))
	const VIEWS := {"HEADWEAR": [1.73, 0.92, 0.5], "TOP": [1.20, 1.15, 0.0], "BOTTOM": [0.62, 1.45, 0.4], "SHOES": [0.10, 0.62, 0.9], "BAG": [1.22, 1.15, 0.0], "GLOVES": [0.86, 0.95, 0.35], "SOCKS": [0.22, 0.72, 0.6],
		"FRAME": [0.47, 1.30, 1.5 * PI + 0.12], "RIMS": [0.47, 1.30, 1.5 * PI + 0.12], "CRANKS": [0.30, 0.50, 1.5 * PI + 0.25], "TIRES": [0.47, 1.30, 1.5 * PI + 0.12], "CHAIN": [0.42, 0.80, 1.5 * PI + 0.12], "BARS": [0.86, 0.66, 0.6], "GRIPS": [0.86, 0.66, 0.6]}      # height, how much fits in, turn
	get_viewport().scaling_3d_scale = 1.0
	var root := Node3D.new()
	add_child(root)
	var env := Psx.environment()
	env.environment = env.environment.duplicate()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("6c6480")
	env.environment.fog_enabled = false
	env.environment.ambient_light_color = Color(0.6, 0.6, 0.6)       # plain daylight: the colours as painted
	root.add_child(env)
	var cam := Camera3D.new()
	cam.fov = 20
	root.add_child(cam)
	var sun := Psx.sun()
	sun.light_color = Color.WHITE
	sun.light_energy = 0.66
	root.add_child(sun)
	var l := CanvasLayer.new()
	var tag := PixelUI.new()
	add_child(l)
	l.add_child(tag)
	var words := ["", ""]
	tag.draw.connect(func() -> void:
		tag.draw_rect(Rect2(0, tag.size.y - 34, tag.size.x, 34), Color(0.05, 0.02, 0.09))
		tag.txt(words[0], tag.size.x / 2, tag.size.y - 29, PixelUI.YEL, 1, 1)
		tag.txt(words[1], tag.size.x / 2, tag.size.y - 14, PixelUI.CYAN, 1, 1))
	var sheets := []                                      # [name, slot, which pieces]
	for cat in VIEWS:
		if not wanted in ["", cat.to_lower()]: continue
		if Game.PARTS[cat].size() < 7 or cat in ["CHAIN", "GRIPS"]: sheets.append([cat.to_lower(), cat, range(Game.PARTS[cat].size())])
		else: for k in Game.kinds(cat).filter(func(t: String) -> bool: return only in ["", t]): sheets.append(["%s-%s" % [cat.to_lower(), k], cat, Game.variants(cat, k)])
	for s in sheets:
		var cat: String = s[1]
		var part: bool = cat in Menu.CATS[Menu.BIKE]
		var CELL := Vector2i(720, 500) if part else Vector2i(480, 560)
		var sheet := Image.create(CELL.x * s[2].size(), CELL.y * 2, false, Image.FORMAT_RGB8)
		for col in s[2].size():
			var i: int = s[2][col]
			var r: Node3D = BikeVisual.new() if part else RiderRig.new()
			root.add_child(r)
			r.setup({"TOP": 0, cat: i})
			if part: r.roll(PI / 2 * BikeVisual.GEAR * 0.34 * 0.6, false)
			if part: r.pose(0.0, 0.0)
			else: r.stand(0.0, 0.0, 0.0)
			if not cat in Menu.CATS[Menu.BIKE] + ["BAG"]:
				r.parts.Bag.visible = false
				r.lock_bag.visible = false
			for back in 2:
				var a: float = VIEWS[cat][2] + turn + PI * back
				var at := Vector3(0, VIEWS[cat][0], -0.45 if cat in ["BARS", "GRIPS"] else 0.0)
				cam.position = at + Vector3(sin(a), 0.12, -cos(a)) * VIEWS[cat][1] / 2.0 / tan(deg_to_rad(10.0))
				cam.look_at(at)
				sun.rotation = cam.rotation + Vector3(-0.5, 0.5, 0)
				words[0] = Game.PARTS[cat][i][0]
				words[1] = Game.PARTS[cat][i][1].to_upper()
				tag.queue_redraw()
				await frames(3)
				await RenderingServer.frame_post_draw
				var pic := get_viewport().get_texture().get_image()
				var wide := pic.get_height() * CELL.x / CELL.y
				pic = pic.get_region(Rect2i((pic.get_width() - wide) / 2, 0, wide, pic.get_height()))
				pic.convert(Image.FORMAT_RGB8)
				pic.resize(CELL.x, CELL.y, Image.INTERPOLATE_LANCZOS)
				sheet.blit_rect(pic, Rect2i(Vector2i.ZERO, CELL), Vector2i(CELL.x * col, CELL.y * back))
			r.free()
		sheet.save_png("%s/%s.png" % [out, s[0]])


## The FITS menu on each type of one slot: `types top`.
func types() -> void:
	var cat: String = Game.args[2].to_upper()
	var m := _menu(Menu.FITS)
	m.row = Menu.CATS[Menu.FITS].find(cat)
	for i in Game.kinds(cat).size():
		m._wear(cat, Game.variants(cat, Game.kinds(cat)[i])[0])
		await frames(70)
		await snap("%s-%d" % [Game.args[2], i])

## Everybody you can play, `people [outfit]...`: from the front, side and back, on the bike, tucked, close up.
func people() -> void:
	var root := Node3D.new()
	add_child(root)
	var env := Psx.environment()
	env.environment = env.environment.duplicate()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("6c6480")
	env.environment.fog_enabled = false
	env.environment.ambient_light_color = Color(0.6, 0.6, 0.6)
	root.add_child(env)
	var sun := Psx.sun()
	sun.light_color = Color.WHITE
	sun.light_energy = 0.66
	root.add_child(sun)
	get_viewport().scaling_3d_scale = 1.0
	var cam := Camera3D.new()
	cam.fov = 24
	root.add_child(cam)
	var bike := BikeVisual.new()
	root.add_child(bike)
	var place := func(cat: String, key: String) -> int: return Game.PARTS[cat].find_custom(func(o: Array) -> bool: return o[1] == key)
	const OUTFITS := [["none", "tee/shirt", "cutoffs/cut_blue", "none", 0], ["cap/cap_molto", "jersey/jersey_molto", "lycra/lycra_molto", "messenger/bag", 2], ["beanie_pom/knit_gran", "hoodie/hoodie_hook", "work/work_tan", "sling/bag_c", 1],
		["none", "tank/tank_black", "runner/run_pink", "rolltop/bag_roll", 0], ["helmet/helmet_stickers", "surplus/surplus_olive", "cargo/cargo_tiger", "none", 1], ["bucket/bucket_denim", "wind/wind_chute", "lycra/lycra_black", "none", 2],
		["racer_bowl/racer_bowl", "jersey/jersey_turbo", "lycra/lycra_black", "none", 1], ["racer_drop/racer_gum", "tee/shirt", "cutoffs/cut_blue", "messenger/bag", 2], ["racer_aero/racer_smooth", "wind/wind_chute", "lycra/lycra_black", "rolltop/bag_roll", 0],
		["racer_orb/racer_white", "wind/wind_floor", "lycra/lycra_black", "pack/bag_pack", 2, {"GLOVES": 8, "SOCKS": 3, "SHOES": 26}], ["none", "league/shirt_dinos", "cutoffs/cut_blue", "pack/bag_pack", 1, {"GLOVES": 5, "SOCKS": 12, "SHOES": 28}],
		["cap/cap", "league/shirt_guppies", "work/work_tan", "messenger/bag", 1, {"GLOVES": 1, "SOCKS": 7, "SHOES": 27}]]
	var some := Riders.ids().filter(func(id: String) -> bool: return id in Game.args)
	var wanted := range(OUTFITS.size()).filter(func(i: int) -> bool: return str(i) in Game.args)
	for f in wanted if wanted else range(OUTFITS.size()):
		var k: Array = OUTFITS[f]
		for id in some if some else Riders.ids():
			var fit := {"WHO": id, "HEADWEAR": place.call("HEADWEAR", k[0]), "TOP": place.call("TOP", k[1]), "BOTTOM": place.call("BOTTOM", k[2]), "BAG": place.call("BAG", k[3]), "SHOES": f % 3 if f < 6 else [14, 18, 7][f % 3], "BARS": k[4]}
			if k.size() > 5: fit.merge(k[5], true)
			var r := RiderRig.new()
			root.add_child(r)
			r.setup(fit)
			bike.setup(fit)
			bike.crank_angle = 0.0
			bike.pose(0, 0)
			for v in ["front", "side", "back", "ride", "tuck", "face", "nape", "left"]:
				bike.visible = v in ["ride", "tuck"]
				if bike.visible: r.ride(bike, 0.0, 0.0, 0.0, 1, 0.0, 0.0, 0.0, 1.0 if v == "tuck" else 0.0)
				else: r.idle(0.3, {})
				var near: bool = v in ["face", "nape", "left"]
				var at := Vector3(0, (r.parts.Torso.transform * r.parts.Head.position).y + 0.13 if near else (1.0 if bike.visible else 0.93), 0)
				var a: float = {"front": 0.35, "side": 1.45, "back": PI + 0.3, "ride": 1.25, "tuck": 0.9, "face": 0.45, "nape": PI - 0.6, "left": -0.9}[v]
				cam.look_at_from_position(at + Vector3(sin(a), 0.12, -cos(a)) * (1.25 if near else 4.9), at)
				await frames(2)
				await snap("p%d-%s-%s" % [f, v, id])
			r.free()

## Portraits: from the front, half turned, from the side, from behind and from above, bare-headed. Any rider ids: only them.
func faces() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	var sun := Psx.sun()
	sun.light_color = Color.WHITE
	sun.light_energy = 0.66
	root.add_child(sun)
	get_viewport().scaling_3d_scale = 1.0
	var cam := Camera3D.new()
	cam.fov = 24
	root.add_child(cam)
	var some := Riders.ids().filter(func(id: String) -> bool: return id in Game.args)
	for id in some if some else Riders.ids():
		var r := RiderRig.new()
		root.add_child(r)
		r.setup({"WHO": id, "HEADWEAR": Game.variants("HEADWEAR", "none")[0], "TOP": Game.variants("TOP", "tank")[0], "BAG": Game.variants("BAG", "none")[0]})
		r.stand(0.0, 0.0, 0.0)
		var at: Vector3 = r.parts.Torso.transform * r.parts.Head.position + Vector3(0, 0.12, -0.01)
		var n := 0
		for v in [Vector2(0.0, 0.06), Vector2(0.7, 0.06), Vector2(PI / 2, 0.06), Vector2(-0.7, 0.06), Vector2(PI - 0.3, 0.3), Vector2(PI, 1.6)]:
			cam.look_at_from_position(at + Vector3(sin(v.x), v.y, -cos(v.x)).normalized() * 1.15, at)
			await frames(2)
			await snap("face-%s-%d" % [id, n])
			n += 1
		r.free()

## A strip of frames of somebody standing around, from two sides: fidget <id> <from second> <to second> <frames a second> <bag> [what they are seeing to, from the start until half a second before the end]
func fidget() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	var sun := Psx.sun()
	sun.light_color = Color.WHITE
	sun.light_energy = 0.66
	root.add_child(sun)
	get_viewport().scaling_3d_scale = 1.0
	var cam := Camera3D.new()
	cam.fov = 24
	root.add_child(cam)
	var r := RiderRig.new()
	root.add_child(r)
	var a := Game.args.slice(Game.args.find("fidget") + 1)
	r.setup({"WHO": a[0], "HEADWEAR": Game.variants("HEADWEAR", "none")[0], "TOP": 0, "BAG": Game.variants("BAG", a[4])[0]})
	for v in [["front", -0.5], ["back", PI - 0.9]]:
		var t := float(a[1])
		var n := 0
		while t < float(a[2]):
			var k := smoothstep(0.0, 1.0, minf(1.0, minf(t - float(a[1]), float(a[2]) - 0.1 - t) * 2.4))      # as fast as in the menu
			r.idle(t, {} if a[5] == "idle" else {a[5]: t if a[5] == "POSE" else maxf(k, 0.0)})
			cam.look_at_from_position(Vector3(sin(v[1]), 0.1, -cos(v[1])) * (3.0 if a[5] in ["idle", "HEADWEAR"] else 4.6) + Vector3(0, 1.45 if a[5] in ["idle", "HEADWEAR"] else 1.05, 0), Vector3(0, 1.42 if a[5] in ["idle", "HEADWEAR"] else 1.02, 0))
			await frames(2)
			await snap("%s-%s-%02d" % [a[0], v[0], n])
			t += 1.0 / float(a[3])
			n += 1

## Bare-headed and in a few hats, riding, from behind and from the front.
func heads() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 28
	root.add_child(cam)
	var bike := BikeVisual.new()
	root.add_child(bike)
	var n := 0
	for k in [["none", "hoodie", 0.0], ["none", "tee", 1.0], ["cap/cap_molto", "jersey/jersey_molto", 0.0], ["cap/cap_never", "jersey/jersey_never", 1.0], ["helmet_hairnet/leather", "wind", 0.0], ["beanie_pom/knit_gran", "surplus", 1.0]]:
		var fit := {"HEADWEAR": Game.PARTS.HEADWEAR.find_custom(func(o: Array) -> bool: return o[1] == k[0]), "TOP": Game.PARTS.TOP.find_custom(func(o: Array) -> bool: return o[1].begins_with(k[1])), "BAG": n % 4}
		var r := RiderRig.new()
		root.add_child(r)
		r.setup(fit)
		bike.setup(fit)
		bike.pose(0, 0)
		r.ride(bike, 0.3, 0.0, 0.0, 1, 0.0, 0.0, 0.0, k[2])
		for a in [0.3, 2.5]:
			var at := Vector3(0, 1.35, 0.0)
			cam.look_at_from_position(at + Vector3(sin(a), 0.2, cos(a)) * 2.4, at)
			await frames(3)
			await snap("heads-%d-%d" % [n, 0 if a < 1.0 else 1])
		r.free()
		n += 1

## No bag: the U-lock in the back pocket of every kind of pants, under every kind of top, standing and riding.
func pocket() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	root.add_child(Psx.sun())
	var cam := Camera3D.new()
	cam.fov = 28
	root.add_child(cam)
	get_viewport().scaling_3d_scale = 0.6
	var bike := BikeVisual.new()
	root.add_child(bike)
	var n := 0
	for k in [["cutoffs", "tee"], ["cargo", "tank"], ["work", "surplus"], ["runner", "hoodie"], ["lycra", "jersey"], ["work", "wind"]]:
		var fit := {"BAG": Game.variants("BAG", "none")[0], "BOTTOM": Game.variants("BOTTOM", k[0])[0], "TOP": Game.variants("TOP", k[1])[0]}
		var r := RiderRig.new()
		root.add_child(r)
		r.setup(fit)
		bike.setup(fit)
		for how in 4:
			bike.visible = how > 1
			if how < 2: r.stand(0.0, 0.0, 0.0)
			else:
				bike.crank_angle = n * 1.1
				bike.pose(0, 0)
				r.ride(bike, 0.3, 0.0, 0.0, 1, 0.0, 0.0, 0.0, how - 2.0)
			var at := Vector3(0, 1.05, 0.1)
			var a: float = [0.35, 1.25, 0.25, 0.9][how]
			cam.look_at_from_position(at + Vector3(sin(a), 0.25, cos(a)) * [1.7, 1.7, 2.6, 2.6][how], at)
			await frames(3)
			await snap("pocket-%d-%d" % [n, how])
		r.free()
		n += 1

## The garage on BIKE, with everything on it changed once, and the rack open on every type that has variants.
func parts() -> void:
	var m := _menu(Menu.BIKE)
	await frames(60)
	await snap("parts-menu")
	for cat in ["FRAME", "BARS", "RIMS", "CRANKS", "TIRES"]:
		m.row = Menu.CATS[Menu.BIKE].find(cat)
		for k in Game.kinds(cat):
			var some := Game.variants(cat, k)
			m._wear(cat, some[-1])
			await frames(20)
			if k == Game.kinds(cat)[0]: await snap("parts-%s-row" % cat.to_lower())
			m._open_rack()
			m._browse(-1)
			await frames(70)
			await snap("parts-%s-%s" % [cat.to_lower(), k])
			m.pick = -1
			await frames(20)
	m.row = Menu.CATS[Menu.BIKE].find("CHAIN")
	m._wear("CHAIN", Game.PARTS.CHAIN.size() - 1)
	await frames(20)
	await snap("parts-chain")

## The clothes rack, unfolding and open on each kind of thing.
func variants() -> void:
	var m := _menu(Menu.FITS)
	await frames(60)
	for k in [["BAG", 5], ["BAG", 8], ["BAG", 10], ["TOP", 1], ["TOP", 11], ["TOP", 19], ["TOP", 39], ["TOP", 30], ["HEADWEAR", 7], ["HEADWEAR", 34], ["BOTTOM", 1], ["BOTTOM", 28], ["BOTTOM", 18], ["BOTTOM", 24], ["SHOES", 1], ["HEADWEAR", 46], ["SHOES", 20]]:
		m.row = Menu.CATS[Menu.FITS].find(k[0])
		m.look_t = 0.0
		Game.loadout[k[0]] = k[1]
		m._open_rack()
		if k[1] == 5: m._browse(1)
		for i in 3:
			await frames([8, 8, 60][i])
			if i == 2 or k[1] == 5: await snap("rack-%s-%d-%d" % [k[0].to_lower(), k[1], i])
		if k[1] == 5:
			await frames(150)
			await snap("rack-bag-5-3")
		m.pick = -1
		await frames(20)

## What a crash and a U-lock leave on the road, through the camera you play with: `blood seattle`.
func blood() -> void:
	post()
	Game.level = maxi(0, CityMap.LEVELS.find(Game.args[2]))
	var r := Race.new()
	add_child(r)
	var p := r.player
	r.countdown = 0.0
	for b in r.bikes: b.state = Bike.S.RIDE
	r.traffic.target = 0
	for c in r.traffic.cars.duplicate(): c.queue_free()
	r.traffic.cars.clear()
	await frames(50)
	var o: Bike = r.bikes[1]
	p.vel = p.forward() * 9.0
	o.ai = null
	o.place_at(p.pos + p.forward() * 1.5 + Vector2(-p.forward().y, p.forward().x) * 1.5, p.heading)
	o.vel = p.vel
	o.struck(p, Vector2(-p.forward().y, p.forward().x))
	for i in 3:
		await frames(5)
		await snap("blood-lock-%d" % i)
	await frames(30)
	p.vel = p.forward() * 11.0
	p.crash("CAR", -p.forward(), 10.0)
	for i in 6:
		await frames([5, 8, 20, 25, 40, 60][i])
		await snap("blood-crash-%d" % i)

## The whole bike, everybody on it, and the outfit, turning in the middle of the screen.
func spins() -> void:
	var m := _menu(Menu.BIKE)
	for k in [[Menu.BIKE, "gus"], [Menu.WHO, "gus"], [Menu.WHO, "vik"], [Menu.WHO, "sol"], [Menu.WHO, "mina"], [Menu.FITS, "sol"], [Menu.FITS, "vik"]]:
		if m.section != k[0]: m._pan(k[0] - m.section)
		Game.rider = k[1]
		if k[0] == Menu.WHO: m.row = Riders.ids().find(k[1])
		m._dress()
		await frames(100)
		if k[1] == "gus": await snap("spin-%d-%s-hint" % [k[0], k[1]])
		await _tap("spin")
		for i in 4:
			await frames([8, 60, 200, 200][i])
			await snap("spin-%d-%s-%d" % [k[0], k[1], i])
		await _tap("back")
		await frames(20)

## One thing in the spin view, from ten sides, and ten pictures in a row of it turning, to see paint shimmer: `turning frame keirin_bend_black`.
func turning() -> void:
	var cat: String = Game.args[2].to_upper()
	var m := _menu(Menu.BIKE if cat in Menu.CATS[Menu.BIKE] else Menu.FITS)
	for what in Game.args.slice(3):
		if what.begins_with("--"): continue
		m._wear(cat, Save.place(cat, what))
		await frames(60)
		await _tap("spin")
		await frames(40)
		for i in 20:
			m.turntable.turn = 1.5 * PI + (i * TAU / 10.0 if i < 10 else 0.2 + i * 0.01)
			await frames(2)
			await snap("turning_%s_%02d" % [what.get_file(), i])
		await _tap("back")
		await frames(30)

## Everybody pedaling on the track drops, the longest reach: a few moments of one turn of the cranks.
func pedal() -> void:
	Game.loadout.BARS = 2
	var m := _menu(Menu.WHO)
	await frames(30)
	for id in Riders.ids():
		Game.rider = id
		m.row = Riders.ids().find(id)
		m._dress()
		await _tap("spin")
		await frames(30)
		m.turntable.turn = 1.5 * PI + 0.2
		for i in 4:
			await frames(13)
			await snap("pedal-%s-%d" % [id, i])
		await _tap("back")
		await frames(20)

## The two views that show a face: the pop-up from the front, and the camera on HEADWEAR.
func closest() -> void:
	var m := _menu(Menu.WHO)
	await frames(30)
	var some := Riders.ids().filter(func(id: String) -> bool: return id in Game.args)
	for id in some if some else Riders.ids():
		Game.rider = id
		m._dress()
		await _tap("spin")
		m.turntable.turn = 0.0
		await frames(40)
		await snap("closest-%s-0" % id)
		await _tap("back")
		m._pan(1)
		m.row = 0
		await frames(150)
		await snap("closest-%s-1" % id)
		m._pan(-1)
		await frames(20)

func _tap(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		await frames(2)

func bagrace(k: int) -> void:                                # bagrace_<city>: three bags at racing distance
	Game.level = maxi(k, 0)
	CityMap.load_level(Game.level)
	for bag in [5, 6, 11]:
		Game.loadout.BAG = bag
		var r: Race = await _stage(3, Vector2(-130, -1000))
		await _wait(60)
		await snap("race-%d" % bag)
		r.queue_free()
		await frames(3)


## The two cards before the film, eight pictures a second, all through.
func credits() -> void:
	var c := Credits.new()
	add_child(c)
	var was := 0
	for k in int((Credits.LENGTH[0] + Credits.LENGTH[1]) * 8) + 1:
		await snap("credits_%d_%03d" % [c.card, int(c.t * 100)])
		var next := c.t + 0.125
		was = c.card
		while c.card == was and c.t < next and c.is_processing(): await get_tree().process_frame


## The way into each city, or only the ones named: eight pictures.
func flyover() -> void:
	post()
	for level in CityMap.LEVELS.size():
		if not _wanted(level): continue
		Game.level = level
		var r := Race.new(false, true)
		add_child(r)
		var k := 0
		for at in [0.45, 1.25, 1.8, 2.6, 3.0, 3.5, 3.9, 4.45]:
			while r.fly and r.fly.t < at: await get_tree().process_frame
			await snap("fly_%s_%d" % [CityMap.LEVELS[level], k])
			k += 1
		r.free()

## Everybody talking at once: riding, just over the line, and over the results.
func subtitles() -> void:
	Game.level = 1
	CityMap.load_level(1)
	var r := await _stage(3, Vector2(-150, 0), 12.0)
	for k in 3:
		if k == 1:
			r.over = true
			r.player.place = 2
			r.player.finish_time = 200.0
		if k == 2:
			r.over_time = r.prize_at()
			r.seen_it()
			r.over_time += 0.2
		r.voices.hush = true
		r.voices.captions = {"ann": ["RIDER DOWN! RIDER DOWN!", PixelUI.YEL, 9.0, true], "street": ["DRIVER: GET ON THE SIDEWALK!", Color("ffb03a"), 9.0, true]}
		await _wait(4)
		await snap("subtitles_%d" % k)


## Somebody gets run over, from the side: a frame every so often until they walk on. Args: kind, 0 from the front or 1 from behind.
func getup() -> void:
	Game.level = 0
	CityMap.load_level(0)
	var kind := int(Game.args[2])
	var r := await _stage(5, Vector2(12.5, -290))
	r.crowd.resize(0)
	r.traffic.visible = false
	for b in r.bikes: b.visible = false
	var q := Crowd.Ped.new()
	q.kind = kind
	q.block = 3
	q.side = 3
	q.t = 106.0
	q.off = 2.5
	q.want = 2.5
	q.wear = 50
	q.phone = 1 if kind in Crowd.RIGHT else -1
	q.read = q.phone
	q.pace = 1.4
	q.wary = 99.0
	q.facing = Vector2(0, -1)
	q.tall = Crowd._meshes[kind][1]
	r.crowd.target = 1
	r.crowd.set_physics_process(false)
	r.crowd.peds.append(q)
	for b in r.bikes: b.set_physics_process(false)
	r.set_process(false)
	r.set_physics_process(false)
	r.cam.fov = 40
	for k in 48:
		if k == 4:
			q.fly = Vector3(0, 3, 4.0 if Game.args[3] == "0" else -4.0)
			q.spin = 1.0 if Game.args[3] == "0" else -1.0
			q.stay = 2.0
			r.crowd._enter(q, Crowd.P.DOWN)
		for i in 8 if k < 12 else (12 if k > 20 else 8): r.crowd._step(q, 1.0 / 60.0, false)
		r.crowd._show()
		r.cam.global_position = Vector3(q.pos.x - 5.2, 1.5, q.pos.y - 0.6)
		r.cam.look_at(Vector3(q.pos.x, 0.95, q.pos.y))
		await get_tree().process_frame
		await snap("getup_%s_%s_%02d" % [Game.args[2], Game.args[3], k])


## A car-free street mid-race, as you ride into it and along it: mall_barcelona. Add a start for the grid of a race that begins on one.
func mall(level: int) -> void:
	Game.level = level
	CityMap.load_level(level)
	var start := "start" in Game.args
	for g in ([1] if start else range(1, CityMap.FINISH + 1)):
		var a := CityMap.ROUTE[g - 1]
		var b := CityMap.ROUTE[g]
		var here := func(s: Array, ns: bool) -> bool: return s[0] == "MALL" and absf((a.x if ns else a.y) - s[1]) < 1.0 and absf((b.x if ns else b.y) - s[1]) < 1.0 and (a.y + b.y if ns else a.x + b.x) / 2.0 > s[2] and (a.y + b.y if ns else a.x + b.x) / 2.0 < s[3]
		if not start and not CityMap.NS.any(here.bind(true)) and not CityMap.EW.any(here.bind(false)): continue
		var r: Race
		if start:
			post()
			r = Race.new(true)
			add_child(r)
		else: r = await _stage(g, a + CityMap.leg_dir(g) * 12.0, 12.0)
		r.player.invuln = INF
		for k in 8:
			if k: await _wait(75)
			await snap("mall_%s_%d_%d" % [CityMap.LEVELS[level], g, k])
		r.queue_free()
		await _wait(2)


## Heads and shoulders in daylight: the six you can pick, each with the opponents who share that body behind them. Add dyed for hair in other colors.
func lookalikes() -> void:
	get_window().size = Vector2i(1920, 1080)
	var root := Node3D.new()
	add_child(root)
	var env := Psx.environment(2)
	root.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.5, PI - 0.5, 0)
	sun.light_energy = 0.9
	root.add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 26
	root.add_child(cam)
	for k in Rival.ROSTER.size():                                  # opponents first: whoever comes second must still look right
		var o := Rival.outfit(k, Rival.DYES[k % Rival.DYES.size()] if "dyed" in Game.args else "")
		_bust(root, o, Riders.ids().find(o.WHO), 1 + range(k).filter(func(j: int) -> bool: return Rival.ROSTER[j][1].WHO == o.WHO).size(), Rival.ROSTER[k][0])
	for id in Riders.ids(): _bust(root, {"WHO": id, "HEADWEAR": Game.variants("HEADWEAR", "none")[0]}, Riders.ids().find(id), 0, "YOU: " + id.to_upper())
	for row in Riders.ids().size():
		cam.position = Vector3(2.0, 1.45 - row * 10.0, -6.2)
		cam.look_at(cam.position + Vector3(0, 0, 6))
		await frames(3)
		await snap("lookalikes_%d_%s" % [row, Riders.ids()[row]])


func _bust(root: Node3D, fit: Dictionary, row: int, col: int, called: String) -> void:
	var r := RiderRig.new()
	root.add_child(r)
	r.setup(fit)
	r.idle(0.0, {})
	r.position = Vector3(3.9 - col * 0.95, -row * 10.0, 0)
	var l := Label3D.new()
	l.text = called
	l.pixel_size = 0.0029
	l.position = r.position + Vector3(0, 2.15, 0)
	l.rotation.y = PI
	l.no_depth_test = true
	root.add_child(l)


## The loading screen of every city, or of those named.
## The first gold in each cup, when there is news under the money.
func news() -> void:
	post()
	Save.open(1)
	Save.mine.career.medals = {}
	for id in Cup.IDS:
		_cup(id, [1, 1, 1, 1, 1, 1])
		var s := Standings.new(id)
		add_child(s)
		s.go()
		s.t = 4.0
		await frames(6)
		await snap("news_" + id)
		s.free()

func loading() -> void:
	for level in CityMap.LEVELS.size():
		if Game.args.size() > 2 and not Game.args[2].begins_with("--") and not CityMap.LEVELS[level] in Game.args[2].split(","): continue
		var card := Loading.new(level)
		add_child(card)
		await get_tree().create_timer(0.4 + 0.13 * level).timeout
		await snap("loading_" + CityMap.LEVELS[level])
		card.free()

## A cup with `n` races behind it, in slot 1: you in these places, and one rival you do not get along with.
func _cup(id: String, places: Array, hits := 11) -> void:
	seed(5)
	Cup.pick(id)
	Cup.enter(id)
	for p in places:
		var all: Array = Save.mine.career.runs[id].field.duplicate()
		all.shuffle()
		all.insert(p - 1, Cup.YOU)
		Cup.record(id, all)
	if hits > 0: Save.mine.career.runs[id].beef = {Save.mine.career.runs[id].field[3]: hits}

## Every medal on its table, and the way it hangs on a wall. With a number, all of them for that place.
func medals() -> void:
	post()
	var sheet := GridContainer.new()
	sheet.columns = 4
	add_child(sheet)
	var places := Cup.IDS.map(func(id: String) -> int: return 1 + Cup.IDS.find(id) % 3 if not Game.args[-1].is_valid_int() else int(Game.args[-1]))
	for hung in [false, true]:
		for id in Cup.IDS:
			var g := GearView.new(Vector2i(476, 536))
			add_child(g)
			g.show_medal(id, places[Cup.IDS.find(id)])
			if hung:
				g._clear()
				var it := Medal.make(id, places[Cup.IDS.find(id)])
				g._table.add_child(it)
				it.position.y = Medal.DROP * 0.60
				g._table.rotation.y = 0.0
				g.turn = PI
				g._paper.set_shader_parameter("reach", 0.0)
				g.get_child(-1).visible = false
				g._cam.look_at_from_position(Vector3(0, 0, 0.17 / tan(deg_to_rad(g._cam.fov / 2))), Vector3.ZERO)
			g.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			var pic := TextureRect.new()
			pic.texture = g.get_texture()
			sheet.add_child(pic)
	RenderingServer.set_default_clear_color(Color("4a3a6a"))
	await frames(8)
	await snap("medals")

## career: the screens around the cups
func career() -> void:
	post()
	Save.open(1)
	Save.mine.merge({"money": 385, "races": 14, "wins": 5, "rider": "mina"}, true)
	Game.rider = "mina"
	Save.mine.career.medals = {"flat": 1, "hills": 2, "rolling": 3, "grime": 1} if "all" in Game.args else {"flat": 1}
	Save.mine.trophies = {"austin": 1, "cdmx": 2, "la": 1, "nyc": 1, "tucson": 3, "seattle": 1, "barcelona": 1, "warsaw": 4 - 1}
	_cup("rolling", [1, 5, 2])
	Save.write()
	var m := Menu.new()
	add_child(m)
	m.enter()
	await frames(30)
	await snap("slots")
	m._deal(1)
	m._deal(1)
	await frames(30)
	await snap("how_hard")
	m._begin(-1)
	m._deal(0)
	m._deal(0)
	await frames(120)
	await snap("races_running")
	m.ui.visible = false
	m.set_process(false)
	m.cam.position = Vector3(-2.2, 1.9, -0.7)
	m.cam.look_at(Vector3(-2.2, 2.15, -3.1))
	await frames(3)
	await snap("wall")
	m.ui.visible = true
	m.set_process(true)
	if "all" in Game.args:
		m._pan(1)
		for k in 6:
			await frames(12)
			await snap("pan_%d" % k)
		m._pan(-1)
	for k in [["done", 0], ["locked", 14], ["city", 3], ["locked_city", 16]]:
		m._touch(k[1])
		await frames(60)
		await snap("races_" + k[0])
	m._touch(7)
	m._ask_afresh()
	await frames(4)
	await snap("start_over")
	m.queue_free()
	Save.open_arcade()
	m = Menu.new()
	m.page = "garage"
	add_child(m)
	await frames(60)
	await snap("races_arcade")
	m.queue_free()
	Save.open(1)
	for k in [["rolling", [1, 5, 2], 11], ["flat", [1, 1, 2, 5, 1, 3], 0], ["hills", [4, 9, 5, 7, 8, 6], 4]]:
		Cup.drop(k[0])
		_cup(k[0], k[1], k[2])
		var s := Standings.new(k[0])
		add_child(s)
		await frames(20)
		await snap("standings_%s_early" % k[0])
		await frames(90)
		await snap("standings_" + k[0])
		if k[1].size() == 6:
			s.go()
			await frames(30)
			await snap("medal_%s_early" % k[0])
			await get_tree().create_timer(3.0).timeout
			await snap("medal_" + k[0])
		s.queue_free()
		await frames(3)
	Save.erase(1)
	Save.erase(0)

## A race that is part of a cup: the way in, the pause menu and the results
func cuprace() -> void:
	post()
	Save.open(1)
	_cup("flat", [1, 2])
	Game.level = CityMap.LEVELS.find("la")
	CityMap.load_level(Game.level)
	var r := Race.new(false, true)
	r.cup = "flat"
	add_child(r)
	await _wait(60)
	await snap("cup_way_in")
	r.queue_free()
	r = await _stage(CityMap.FINISH, CityMap.ROUTE[CityMap.FINISH] - CityMap.leg_dir(CityMap.FINISH) * 30.0, 13.5)
	r.cup = "flat"
	r.hud.paused = true
	await _wait(3)
	await snap("cup_pause")
	Save.mine.career.runs.flat.used = 9
	await _wait(3)
	await snap("cup_pause_none")
	Save.mine.career.runs.flat.used = 2
	r.hud.paused = false
	while r.player.state == Bike.S.RIDE: await _wait(1)
	for i in 5: r.bikes[i + 1].place = i + 1
	r.player.place = 6
	r.over = false
	r._finish_race()
	while r.over_time < r.results_at() + 1.0: await _wait(1)
	await snap("cup_results")


## The dog, out for a ride: `pup [who] [bag]`. From behind as you see it in a race, close up, tucked, and barking at somebody.
func pup() -> void:
	Game.level = 0
	Game.rider = Game.args[2] if Game.args.size() > 2 and Game.args[2] in Riders.ids() else "mina"
	Game.loadout.merge({"BAG": int(Game.args[3]) if Game.args.size() > 3 else 14, "TOP": 48, "HEADWEAR": 36, "BOTTOM": 13, "SOCKS": 3, "GLOVES": 5, "SHOES": 26, "FRAME": 8}, true)
	CityMap.load_level(0)
	var r := await _stage(3, CityMap.ROUTE[2] + CityMap.leg_dir(3) * 90.0)
	for b in r.bikes: if b != r.player: b.place_at(b.pos + CityMap.leg_dir(3) * 60.0, b.rotation.y)
	await _wait(60)
	await snap("pup_race")
	r.hud.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 40
	cam.make_current()
	for k in 5:
		if k == 4:
			r.player.rig.pup.bark(Vector3(1, 0, 0.3))
			await _wait(6)
		else: await _wait(75)
		if k == 3: r.player.tuck = 1.0
		var b := r.player.global_transform
		cam.global_transform = Transform3D(Basis(), b * [Vector3(-0.3, 1.8, 1.4), Vector3(-1.3, 1.7, 0.9), Vector3(0.9, 1.9, 1.3), Vector3(-0.9, 1.6, 1.0), Vector3(0.6, 1.8, 1.2)][k]).looking_at(b * Vector3(-0.05, 1.42, 0.1))
		get_tree().paused = true
		await frames(3)
		await snap("pup_%d" % k)
		get_tree().paused = false


## One rack, open: `rack gloves 1` is the second type of gloves, with the third of them picked. By name it is that very thing, as many as you like: `rack bars drop_aero chop_rise`.
func rack() -> void:
	var cat: String = Game.args[2].to_upper()
	var tab := Menu.BIKE if cat in Menu.CATS[Menu.BIKE] else Menu.FITS
	var m := _menu(tab)
	m.row = Menu.CATS[tab].find(cat)
	for what in Game.args.slice(3):
		if what.begins_with("--"): continue
		var one := Save.place(cat, what)
		m._wear(cat, one if one >= 0 else Game.variants(cat, Game.kinds(cat)[int(what)])[0])
		await frames(30)
		m._open_rack()
		if one < 0:
			for i in 2: m._browse(1)
		await frames(90)
		await snap("rack_%s_%s" % [Game.args[2], what.get_file()])
		m.pick = -1
		await frames(20)


## Every dog and its bag from close up, all round: `dogs`. Where the fur meets the bag is what to look at.
func dogs() -> void:
	var root := Node3D.new()
	add_child(root)
	root.add_child(Psx.environment())
	var sun := Psx.sun()
	sun.light_color = Color.WHITE
	sun.light_energy = 0.66
	root.add_child(sun)
	get_viewport().scaling_3d_scale = 1.0
	var cam := Camera3D.new()
	cam.fov = 24
	root.add_child(cam)
	for i in Game.variants("BAG", "pack"):
		var r := RiderRig.new()
		root.add_child(r)
		r.setup({"WHO": "vik", "HEADWEAR": Game.variants("HEADWEAR", "none")[0], "TOP": Game.variants("TOP", "tank")[0], "BAG": i})
		r.stand(0.0, 0.0, 0.0)
		await frames(2)
		var at := r.pup.global_position + Vector3(0.04, -0.03, 0)
		var n := 0
		for v in [Vector2(0.0, 0.25), Vector2(0.8, 0.35), Vector2(-0.9, 0.35), Vector2(-1.5, 0.5), Vector2(0.2, 1.3), Vector2(2.4, 1.1)]:
			r.pup.sit([0.5, 3.5, 8.0, 0.5, 0.5, 0.5][n])
			cam.look_at_from_position(at + Vector3(sin(v.x), v.y, cos(v.x)).normalized() * 1.05, at)
			await frames(2)
			await snap("dogs_%s_%d" % [Game.PARTS.BAG[i][1].get_slice("/", 1), n])
			n += 1
		var bike := BikeVisual.new()                          # on the bike, bent over: the way a replay sees it
		root.add_child(bike)
		bike.setup({})
		bike.pose(0, 0)
		for v in [Vector2(0.5, 0.7), Vector2(-1.2, 0.5), Vector2(1.4, 0.3)]:
			r.ride(bike, 0.0, 0.0, 0.0, 1, 0.0, 0.0, 0.0, 1.0 if n > 6 else 0.0)
			for i_ in 90: r.pup.sit(1.0 + i_ / 60.0, 0.8)
			at = r.pup.global_position + Vector3(0, 0, 0.05)
			cam.look_at_from_position(at + Vector3(sin(v.x), v.y, cos(v.x)).normalized() * 1.2, at)
			await frames(2)
			await snap("dogs_%s_%d" % [Game.PARTS.BAG[i][1].get_slice("/", 1), n])
			n += 1
		bike.free()
		r.free()


## A cup's way in: `cupintro flat` takes three pictures of every shot and one of the card, `cupintro flat sights` only the landmarks.
func cupintro() -> void:
	var id: String = Game.args[2]
	Save.slot = 0
	Save.mine = Save.fresh()
	Save.slot = 1
	post()
	Cup.enter(id)
	var i := CupIntro.new(id)
	i.sync = false
	add_child(i)
	var from := Time.get_ticks_msec()
	await i.build()
	print("built in %d ms, %d MB of video memory" % [Time.get_ticks_msec() - from, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
	if "sights" in Game.args:
		i.t = CupIntro.FROM
		for k in Cup.RACES:
			i._enter(k)
			for part in 3:
				i._sight(CupIntro.SETS[CityMap.city], part / 2.0)
				await frames(2)
				await snap("sight-%s-%d-%d" % [id, k, part])
		i.free()
		return
	i.roll()
	i.set_process(false)
	var shots := int((CupIntro.CARD - CupIntro.FROM) / CupIntro.SHOT)
	for k in shots:
		for part in [0.04, 0.50, 0.96]:
			var slow := 0
			while i.t < CupIntro.FROM + (k + part) * CupIntro.SHOT:
				await get_tree().process_frame
				var a := Time.get_ticks_usec()
				i._process(1.0 / 60.0)
				slow = maxi(slow, Time.get_ticks_usec() - a)
			await snap("cup-%s-%d-%02d" % [id, k, part * 100])
			if slow > 4000: print("%s %s: %.1f ms" % [id, CityMap.city, slow / 1000.0])
	while i.t < CupIntro.CARD + 1.5: i._process(1.0 / 60.0)
	await frames(3)
	await snap("cup-%s-card" % id)


## Signing up for a cup, the way it goes with somebody watching: how long each part takes, its longest picture, and how far it is off the beat.
func cupstart() -> void:
	Engine.max_fps = 120
	var main: Node = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	main.screen.finished.emit()
	Save.open(1)
	for o in Cup.IDS: Save.mine.career.medals[o] = 1
	Cup.pick(Game.args[2])
	var part := "loading"
	var from := Time.get_ticks_msec()
	var last := Time.get_ticks_usec()
	var slow := 0
	var off := 0.0
	main.race(false, true)
	while true:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var s: Node = main.screen
		var next := "loading"
		if s is CupIntro and not main._busy:
			next = "cities" if s.at < Cup.RACES else "card"
			if s.at >= 0 and Game.music_at() >= 0.0 and s.t > CupIntro.FROM + 0.3: off = maxf(off, absf(Game.music_at() - s.t * Film.BAR))
		elif s is Race: next = "race"
		slow = maxi(slow, now - last)
		last = now
		if next != part or part == "race" and s.age > 0.5:
			print("%s: %.1f s, longest picture %d ms, %d ms off the beat" % [part, (Time.get_ticks_msec() - from) / 1000.0, slow / 1000, off * 1000.0])
			if part == "race": break
			part = next
			from = Time.get_ticks_msec()
			slow = 0
			off = 0.0
		if part == "race" and s.fly == null and s.age > 0.5: break
		if part == "race" and s.fly and Time.get_ticks_msec() - from > 1500: s.land()
	main.free()
	Save.erase(1)
	Save.slot = 0


## Only a cup's title card, at a few moments: `cupcard flat`.
func cupcard() -> void:
	var l := CanvasLayer.new()
	add_child(l)
	var c := CupCard.new()
	c.cup = Game.args[2]
	c.medal = GearView.new(Vector2i(576, 864))
	c.medal.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(c.medal)
	c.medal.hang_medal(c.cup, 1)
	l.add_child(c)
	for at in [0.06, 0.30, 1.10, 3.00]:
		c.t = at
		c.medal.sway(at)
		c.queue_redraw()
		await frames(3)
		await snap("card-%s-%03d" % [c.cup, at * 100])


## The house in the ending, one picture of every scene, and close ones of what people do. house_<scene> <seconds> ... for one of them.
func house() -> void:
	post()
	var p := Party.new()
	add_child(p)
	var looks := {}
	seed(7)
	for id in Riders.ids(): looks[id] = Party.look(id)
	await p.build(looks, Party.crowd())
	var cam := Camera3D.new()
	cam.near = 0.1
	add_child(cam)
	cam.make_current()
	for v in [["hall", 0.5, Vector3(-8.3, 1.5, 1.25), Vector3(-4, 1.2, 0.9), 70], ["hall", 0.6, Vector3(-3.4, 1.7, 2.7), Vector3(0.5, 1.0, -2.0), 65], ["hall", 0.7, Vector3(0.0, 1.9, 2.9), Vector3(0.2, 0.9, -2.0), 70], ["steer", 0.6, Vector3(-0.5, 1.45, -2.2), Vector3(-1.2, 1.0, 0.2), 60],
			["steer", 2.4, Vector3(-0.5, 1.45, -2.2), Vector3(-1.2, 1.2, 0.2), 60], ["bus", 2.0, Vector3(-0.3, 1.45, -2.0), Vector3(-1.15, 1.2, 0.05), 60], ["toss", 0.4, Vector3(2.4, 1.3, -1.9), Vector3(1.0, 1.3, 0.0), 55], ["toss", 1.0, Vector3(2.4, 1.3, -1.9), Vector3(1.0, 1.5, 0.0), 55], ["toss", 2.4, Vector3(1.3, 1.5, -1.1), Vector3(0.28, 1.45, -2.7), 50],
			["toss", 2.9, Vector3(2.4, 1.3, -1.9), Vector3(1.0, 1.4, 0.0), 55], ["band", 1.5, Vector3(0.9, 1.3, -0.6), Vector3(3.1, 0.9, -0.3), 60], ["wrestle", 0.5, Vector3(2.7, 1.25, 2.95), Vector3(2.7, 0.9, 1.0), 60], ["wrestle", 1.6, Vector3(2.7, 1.25, 2.95), Vector3(2.7, 0.9, 1.0), 60],
			["howl", 0.5, Vector3(-1.2, 1.1, 0.0), Vector3(-1.4, 0.8, -2.4), 50], ["dance", 1.0, Vector3(1.5, 1.5, 2.9), Vector3(1.5, 1.0, -1.0), 60], ["group", 1.0, Vector3(1.2, 1.35, 2.9), Vector3(1.2, 1.05, -1.0), 55], ["hall", 1.0, Vector3(1.6, 1.6, -3.0), Vector3(2.4, 1.0, -5.5), 75]]:
		p.set_scene(v[0])
		p.play(v[1])
		cam.fov = v[4]
		cam.look_at_from_position(v[2], v[3])
		await frames(2)
		await snap("house_%s_%d_%d" % [v[0], int(v[1] * 10), int(absf(v[2].x) * 10)])


## The ending as it plays. ending [seed]: a picture of every cut, and of everybody in the credits. All the photographs first.
func ending() -> void:
	post()
	seed(int(Game.args[2]) if Game.args.size() > 2 and Game.args[2].is_valid_int() else 3)
	var e := Ending.new()
	e.sync = false
	add_child(e)
	var from := Time.get_ticks_msec()
	await e.build()
	print("BUILT in %d ms" % (Time.get_ticks_msec() - from))
	for k in e.prints: e.prints[k].get_texture().get_image().save_png("%s/print_%s.png" % [out, str(k).replace(" ", "_")])
	var want := []
	for i in Ending.CUTS.size():
		var next: float = Ending.CUTS[i + 1].at if i + 1 < Ending.CUTS.size() else Ending.CREDITS
		for k in ([0.5] if "snap" in Ending.CUTS[i] else ([0.05, 0.35, 0.65, 0.95] if i == 0 else [0.15, 0.85])): want.append([lerpf(Ending.CUTS[i].at, next, k), "%02d_%s" % [i, Ending.CUTS[i].get("do", "snap")]])
	for i in e.order.size(): want.append([Ending.CREDITS + i * Ending.EACH + 1.7, "credits_%d" % i])
	want.append([Ending.LAST + 2.2, "last"])
	e.roll()
	var n := 0
	for w in want:
		while e.t < w[0]: await get_tree().process_frame
		await snap("e_%02d_%s" % [n, w[1]])
		n += 1


## The laptop with the ending on it, the medal that leads there, and the card before it.
func finale() -> void:
	Save.open(1)
	for o in Cup.IDS: Save.mine.career.medals[o] = 1
	var m := _menu(Menu.OPTIONS)
	await frames(110)
	m._touch(4)
	await frames(10)
	m._glass.get_texture().get_image().save_png(out + "/finale_glass.png")
	m.queue_free()
	var l := Loading.new(0, false, "", true)
	add_child(l)
	await frames(30)
	await snap("finale_loading")
