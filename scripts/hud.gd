class_name Hud extends CanvasLayer

signal picked(i: int)           # a click on the pause menu, -1 to go on

var race: Race
const PAUSE := ["RESTART", "SKIP SONG", "GARAGE"]      # restarting is one press away: pause, choose
var paused := false
var row := 0                    # the one picked while paused
var now_playing := ""
var ui: Panel_


class Panel_ extends PixelUI:
	const HITS := [0.08, 0.24]      # the two chords in paid.wav,
	const COUNT := 0.6              # and how long count.wav rattles before it locks: both from tools/make_money.py
	const LOST := 0.25              # seconds the wrong way before it says so
	var hud: Hud
	var msg := ""
	var msg_t := 0.0
	var msg_col := PixelUI.INK
	var hurt := 0.0
	var prize: GearView             # what you won, turning
	var _right_at := 0.0            # last time you were heading the right way

	func _process(dt: float) -> void:
		msg_t = maxf(0.0, msg_t - dt)
		hurt = maxf(0.0, hurt - dt * 2.0)
		queue_redraw()

	func _draw() -> void:
		fresh()
		_page()
		if hud.paused or hud.race.watching() or hud.race.over and hud.race.mode == Race.PLAY: pointer()

	func _page() -> void:
		var r := hud.race
		var p := r.player
		var W := size.x
		var H := size.y
		if r.fly:
			_way_in(r.fly, W, H)
			return
		if r.watching():
			_replay(r.tape, W, H)
			return
		if r.rush > 0.02 and not r.over: _speed_lines(r.rush, Color("ffd890") if p.fuel > 0.0 else Color("d8f4ff"), W, H)
		if hurt > 0.0: draw_rect(Rect2(0, 0, W, H), Color(0.9, 0.1, 0.1, hurt * 0.25))
		if r.over:
			if r.over_time > r.results_at(): _results(r, W, H)
			elif r.over_time > r.prize_at(): _trophy(r, r.over_time - r.prize_at(), W, H)
			_captions(W if r.over_time <= r.prize_at() else (W * 1.5 if p.stop_turn > 0.0 else W * 0.5), H - 24)      # with a trophy or the results up: in the other half
			if r.over_time <= r.prize_at(): txt("BIKE TOTALED" if p.place == 0 else "FINISH!", W / 2, H * (0.36 if p.place == 0 else 0.10), PixelUI.HOT if p.place == 0 else PixelUI.YEL, 4, 1)
			return
		# standing and clock
		var order := r.standings()
		var rank := order.find(p) + 1
		txt(str(rank), 8, 6, PixelUI.YEL, 4)
		txt("/%d" % order.size(), 6 + 24 * str(rank).length(), 20, PixelUI.INK, 2)
		txt(PixelUI.clock(r.time), W - 8, 6, PixelUI.INK, 2, 2)
		var from := clampi(rank - 3, 1, maxi(1, order.size() - 5))      # the leader, and the five of us
		for k in mini(6, order.size()):
			var i := 0 if k == 0 else from + k - 1
			var y := 42 + k * 10 + (3 if k > 0 and from > 1 else 0)
			var b: Bike = order[i]
			var c := PixelUI.YEL if b == p else (PixelUI.DIM if b.state == Bike.S.WRECKED else PixelUI.INK)
			txt("%2d %s" % [i + 1, b.racer], 8, y, c)
			if b.balance < 99.0 and b != p: meter(Rect2(120, y + 3, 24, 3), b.balance / 100.0, PixelUI.HOT)
		# next turn
		if p.gate <= CityMap.FINISH:
			var turn := CityMap.next_turn(p.gate)
			var d := p.pos.distance_to(CityMap.ROUTE[p.gate]) + CityMap.gate_s[turn] - CityMap.gate_s[p.gate]
			var s := "FINISH"
			if turn < CityMap.FINISH:
				var bend := CityMap.leg_dir(turn).angle_to(CityMap.leg_dir(turn + 1))
				var left := bend < 0.0
				s = ("STRAIGHT ONTO " if CityMap.turn(turn) == 0 else ("BEAR " if absf(bend) < 1.0 else "") + ("LEFT ON " if left else "RIGHT ON ")) + CityMap.LEG_NAMES[turn]
				if CityMap.turn(turn) != 0 and d < 110.0 and int(r.time * 5.0) % 2 == 0:
					var cx := W / 2 + (-74 if left else 74)
					for k in 3:
						var x := cx + (-12 if left else 12) * k
						var q := -7 if left else 7
						draw_polyline([Vector2(x, 32), Vector2(x + q, 40), Vector2(x, 48)], PixelUI.YEL, 4.0)
			txt(s, W / 2, 8, PixelUI.INK, 1, 1)
			txt("%d M" % int(d), W / 2, 19, PixelUI.CYAN, 1, 1)
			if not (p.state == Bike.S.RIDE and p.speed() > 3.0 and CityMap.wrong_way(p.pos, p.vel, p.gate)): _right_at = r.time
			if r.time - _right_at > LOST and int((r.time - _right_at - LOST) * 3.0) % 2 == 0:
				txt("WRONG WAY", W / 2, 60, PixelUI.HOT, 3, 1)
		_map(r, p, W, H)
		# bike condition + speed
		var hp := p.hp / 100.0
		var hc := Color("a8ff48") if hp > 0.6 else (Color("ffb03a") if hp > 0.3 else Color("ff3a3a"))
		if hp < 0.3 and int(r.time * 6.0) % 2 == 0: hc = PixelUI.INK
		txt("BIKE", 8, H - 26)
		meter(Rect2(8, H - 15, 96, 7), hp, hc, 24)
		txt("FUEL", 8, H - 42)
		if p.fuel > 0.0: meter(Rect2(36, H - 41, 68, 5), p.fuel / p.fuel_max, Color("ffb03a"))
		else:
			for i in Bike.MAX_BARS:
				var have := i < p.bars
				draw_rect(Rect2(35 + i * 13, H - 42, 11, 7), Color(0.03, 0.01, 0.06, 0.9))
				draw_rect(Rect2(36 + i * 13, H - 41, 9, 5), Color("8a3ae0") if have else Color(0.2, 0.14, 0.28))
				if have: draw_rect(Rect2(39 + i * 13, H - 41, 3, 5), PixelUI.YEL)
			if p.bars > 0 and p.state == Bike.S.RIDE and r.off_lead(p) > 60.0 and fmod(r.time, 0.8) < 0.5: txt("%s TO EAT" % Game.label("eat"), 38 + Bike.MAX_BARS * 13, H - 42, PixelUI.YEL, 1, 0, "accent")
		if p.steady() < 99.0:
			txt("BALANCE", 112, H - 26, PixelUI.DIM)
			meter(Rect2(112, H - 13, 42, 4), p.steady() / 100.0, PixelUI.HOT)
		var mph := str(int(p.speed() * 2.237))
		txt(mph, W - 42, H - 42, PixelUI.CYAN if p.boost > 0.0 or p.draft > 0.3 else (Color("ffb03a") if p.fuel > 0.0 else PixelUI.INK), 4, 2)
		txt("MPH", W - 18, H - 23, PixelUI.DIM, 1, 2)
		if p.skidding: txt("SKID", W - 18, H - 35, PixelUI.HOT, 1, 2, "accent")
		if p.drafting: txt("DRAFTING", W - 18, H - 54, PixelUI.CYAN, 1, 2, "accent")
		if p.tuck > 0.5: txt("AERO", W - 18 - (54 if p.drafting else 0), H - 54, PixelUI.YEL, 1, 2, "accent")
		if r.countdown > 1.0:
			txt(str(int(r.countdown)), W / 2, H * 0.30, PixelUI.YEL, 8, 1)
			txt("%s PEDAL   %s SKID   %s STEER   %s HOP   %s SWING U-LOCK" % [Game.label("throttle"), Game.label("skid"), Game.steer_label(), Game.label("hop"), Game.label("attack")], W / 2, H * 0.62, PixelUI.INK, 1, 1)
			txt("%s %s AERO TUCK   %s NUTRITION BAR   %s LOOK BACK" % ["PRESS" if Game.aero_toggle else "HOLD", Game.label("aero"), Game.label("eat"), Game.label("look_back")], W / 2, H * 0.62 + 13, PixelUI.CYAN, 1, 1)
			txt("DRAFT BEHIND RACERS.  KNOCK ONE DOWN TO EARN A NUTRITION BAR", W / 2, H * 0.62 + 26, Color("a8ff48"), 1, 1)
		elif msg_t > 0.0:
			_message(W, H)
		if p.state in [Bike.S.DOWN, Bike.S.GETUP, Bike.S.RUN, Bike.S.LIFT] and int(r.time * 8.0) % 2 == 0:
			txt(buttons("MASH {A}!") if Game.has_pad() else "MASH %s!" % Game.label("attack"), W / 2, H * 0.68, PixelUI.YEL, 2, 1, "accent")
		_captions(W, H - 57)
		if r.age > 0.5 and r.age < 6.5 and r.countdown <= 0.0 and not hud.paused:
			var w := hud.now_playing.length() * 6 + 14
			var x := W / 2 - w / 2
			panel(Rect2(x, H - 44, w, 24), Color(0.05, 0.02, 0.10, 0.8), PixelUI.CYAN)
			txt("NOW PLAYING", W / 2, H - 42, PixelUI.CYAN, 1, 1)
			txt(hud.now_playing, W / 2, H - 32, PixelUI.INK, 1, 1)
		if r.mode == Race.DEMO:
			var lead := int(r.age * 1.1) % 2 == 0
			txt("DEMO" if lead else "PRESS ANY BUTTON", W / 2, 50, PixelUI.HOT if lead else PixelUI.YEL, 2, 1)
			var tips := ["%s: PEDAL    %s: SKID" % [Game.label("throttle"), Game.label("skid")], "%s: SWING YOUR U-LOCK" % Game.label("attack"), "WRECK A RIDER, EARN A NUTRITION BAR", "%s: EAT A NUTRITION BAR AND FLY" % Game.label("eat"),
				"DRAFT A RIDER FOR FREE SPEED", "%s: AERO TUCK. FAST, CAN'T TURN" % Game.label("aero"), "%s: LOOK BACK. CARS ARE FASTER" % Game.label("look_back")]
			txt(tips[int(r.age / 5.0) % tips.size()], 278, H - 14, PixelUI.CYAN, 1, 1)
		if hud.paused:
			ask("PAUSED", hud.choices(), hud.row, hud.picked.emit, "{B} RESUME" if Game.has_pad() else "[ESC] RESUME")
			txt(hud.now_playing, W / 2, 108, PixelUI.CYAN, 1, 1)
			if r.at_stake():
				var left := Cup.continues(r.cup)
				txt("RESTART OR GARAGE: USES A CONTINUE. YOU HAVE %d." % left if left > 0 else "NO CONTINUES LEFT. LEAVE NOW AND YOU ARE LAST.", W / 2, 244, PixelUI.HOT, 1, 1)

	func _message(W: float, H: float) -> void:
		var sc := 3 if msg.length() < 18 else 2
		txt(msg, W / 2, H * 0.27, msg_col, sc, 1, "loud" if sc == 3 else "accent")

	## Your race again: what it said, who is filming whom, and what you can do about it.
	func _replay(t: Replay, W: float, H: float) -> void:
		var r := hud.race
		var pad := Game.has_pad()
		if t.chasing() and r.rush > 0.02: _speed_lines(r.rush, Color("ffd890") if r.player.fuel > 0.0 else Color("d8f4ff"), W, H)
		if t.bare:
			if t.told > 0.0: txt(buttons(("{LB}" if pad else "[Q]") + " BRINGS THE TEXT BACK"), W / 2, H - 14, Color(PixelUI.INK, minf(t.told * 2.0, 1.0)), 1, 1)
			return
		if fmod(t.clock, 1.2) < 0.8: draw_circle(Vector2(13, 14), 4.0, PixelUI.HOT)
		txt("REPLAY", 22, 6, PixelUI.INK, 2)
		txt(t.camera(), 22, 26, PixelUI.CYAN)
		txt(PixelUI.clock(r.time), W - 8, 6, PixelUI.INK, 2, 2)
		if t._with_you():
			if r.countdown > 1.0: txt(str(int(r.countdown)), W / 2, H * 0.30, PixelUI.YEL, 8, 1)
			elif msg_t > 0.0: _message(W, H)
		var star := t.star()
		txt(str(star[0]), 8, H - 79, PixelUI.YEL, 3)
		txt(star[1], 16 + width(str(star[0]), 3), H - 71, PixelUI.INK, 2, 0, "accent")
		_captions(W, H - 40)
		if t.told > 0.0: txt(hud.now_playing, W - 8, 26, Color(PixelUI.YEL, minf(t.told * 2.0, 1.0)), 1, 2)
		draw_rect(Rect2(8, H - 24, W - 16, 2), Color(0.2, 0.14, 0.28))
		draw_rect(Rect2(8, H - 24, (W - 16) * t.at / t.last(), 2), PixelUI.HOT)
		prompts(_replay_keys(t, pad), H - 14, PixelUI.CYAN)

	func _replay_keys(t: Replay, pad: bool) -> Array:
		return [["{D-PAD UP/DOWN} CAMERA" if pad else "[W][S] CAMERA", t.watch.bind(t.view + 1)], ["{D-PAD LEFT} BACK" if pad else "[A] BACK", t.leap.bind(-Replay.LEAP)], ["{D-PAD RIGHT} SKIP" if pad else "[D] SKIP", t.leap.bind(Replay.LEAP)],
			["{START} RESTART" if pad else "[R] RESTART", t.seek.bind(0.0)], ["{RB} SONG" if pad else "[E] SONG", t.skip_song], ["{LB} HIDE TEXT" if pad else "[Q] HIDE TEXT", t.strip], ["{B} RESULTS" if pad else "[ESC] RESULTS", t.leave]]

	## Crushed speech needs subtitles. The street has the line at y, the announcer always the one above it.
	func _captions(W: float, y: float) -> void:
		for who in (hud.race.voices.captions if Game.subtitles else {}):
			var c: Array = hud.race.voices.captions[who]
			txt(c[0], W / 2, y - (11 if who == "ann" else 0), c[1], 1, 1, "accent")

	## Over the flyover: where we are, on a banner that comes in fast and leaves faster.
	func _way_in(f: Flyover, W: float, H: float) -> void:
		for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)
		var gone := maxf(0.0, f.t - Flyover.EACH * 2.0) * 5.0
		var x := -W * pow(maxf(0.0, 1.0 - f.t * 5.0), 2.0) + W * gone * gone
		if x < W:
			draw_colored_polygon(PackedVector2Array([Vector2(x - 40, 196), Vector2(x + W, 182), Vector2(x + W, 230), Vector2(x - 40, 244)]), PixelUI.HOT)
			txt(CityMap.level.NAME, W / 2 - x * 0.35, 187, PixelUI.YEL, 6, 1)
			txt(CityMap.level.FACTS if hud.race.cup == "" else "%s   RACE %d OF %d" % [Cup.ALL[hud.race.cup].NAME, Cup.done(hud.race.cup) + 1, Cup.RACES], W / 2 + x * 0.5, 7, PixelUI.INK, 1, 1)
		if fmod(f.t, 1.0) < 0.6: txt("ANY BUTTON: STRAIGHT TO THE START", W / 2, H - 14, PixelUI.DIM, 1, 1)

	## Streaks flying out from the vanishing point, leaving the middle of the screen clear.
	func _speed_lines(k: float, col: Color, W: float, H: float) -> void:
		var t := Time.get_ticks_msec() * 0.001
		var c := Vector2(W / 2, H * 0.40)
		for i in 64:
			var u := t * (1.9 + (i % 7) * 0.22) + i * 0.377
			var h := hash(i * 977 + int(u) * 131)
			var p := fmod(u, 1.0)
			var a := (h % 6283) * 0.001
			var d := Vector2(cos(a), sin(a) * 0.75)
			var near := lerpf(105.0 + (h / 7) % 50, 340.0, p * p)
			draw_line((c + d * near).round(), (c + d * (near + 12.0 + 75.0 * p)).round(), Color(col, k * minf(1.0, p * 2.5) * 0.8), 1.0 + float(i % 2))

	func _map(r: Race, p: Bike, W: float, H: float) -> void:
		var box := Rect2(W - 72, 26, 64, 64)
		draw_rect(box, Color(0.05, 0.02, 0.10, 0.6))
		var c := box.get_center()
		var k := 0.115
		var pt := func(q: Vector2) -> Vector2: return c + (q - p.pos) * k
		var clip := func(a: Vector2, b: Vector2, col: Color, w: float) -> void:   # axis-aligned streets, so clamping is a clip
			if (a.x < box.position.x and b.x < box.position.x) or (a.x > box.end.x and b.x > box.end.x) or (a.y < box.position.y and b.y < box.position.y) or (a.y > box.end.y and b.y > box.end.y): return
			draw_line(a.clamp(box.position, box.end), b.clamp(box.position, box.end), col, w)
		for s in CityMap.NS: clip.call(pt.call(Vector2(s[1], s[2])), pt.call(Vector2(s[1], s[3])), Color(0.45, 0.38, 0.55), 1.0)
		for s in CityMap.EW: clip.call(pt.call(Vector2(s[2], s[1])), pt.call(Vector2(s[3], s[1])), Color(0.45, 0.38, 0.55), 1.0)
		var from := maxi(0, CityMap.line_s.bsearch(p.progress()) - 4)       # racing line ahead of us
		for i in range(from, mini(from + 90, CityMap.line.size() - 1)):
			var q0: Vector2 = pt.call(CityMap.line[i])
			var q1: Vector2 = pt.call(CityMap.line[i + 1])
			if box.has_point(q0) and box.has_point(q1): draw_line(q0, q1, PixelUI.YEL, 2.0)
		for b in r.bikes:
			var q: Vector2 = pt.call(b.pos)
			if box.grow(-1).has_point(q): draw_rect(Rect2((q - Vector2.ONE).floor(), Vector2(3, 3)), PixelUI.CYAN if b == p else PixelUI.HOT)

	## Your trophy, spun into view where the results will be: fast at first, then slow enough to read the sticker.
	func _trophy(r: Race, t: float, W: float, H: float) -> void:
		if prize == null:
			prize = GearView.new(Vector2i(400, 460))
			prize.spin = false
			prize.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			add_child(prize)
			prize.show_trophy(r.trophy(), r.level)
		prize.turn = PI - 15.0 * exp(-2.3 * t) + 0.5 * (t - 2.3)
		spot(Rect2(0, 0, W, H), r.seen_it, false)
		var X := 124.0 if r.player.stop_turn > 0.0 else W - 124.0
		var in_ := smoothstep(0.0, 0.18, t)
		var hit := maxf(t - 0.40, 0.0)                         # the third chord in trophy.wav
		var jolt := exp(-hit * 7.0) if t > 0.40 else 0.0
		draw_rect(Rect2(X - 124.0 * in_, 0, 248 * in_, H), Color(0.03, 0.01, 0.06, 0.62))
		var mid := Vector2(X, 141)
		var ray: Color = Trophy.METAL[r.trophy()]
		var long := 118.0 * smoothstep(0.0, 0.15, hit) + 14.0 * jolt
		rays(mid, long, t * 0.35, Color(ray, 0.20 + 0.45 * jolt))
		var s := (1.0 - pow(1.0 - in_, 3.0)) * (1.0 + 0.16 * jolt)
		draw_texture_rect(prize.get_texture(), Rect2(mid - Vector2(100, 115) * s, Vector2(200, 230) * s), false)
		glints(mid, t, in_)
		if t > 0.40:
			big(["1ST PLACE", "2ND PLACE", "3RD PLACE"][r.trophy() - 1], Vector2(X, 22), 4.0 + 1.6 * jolt, PixelUI.YEL.lerp(Color.WHITE, jolt), 1, "loud", -0.04)
			txt(Trophy.says(r.level), X, 239, PixelUI.INK, 1, 1, "accent")
		if t > 0.9: prompts([["{A} TAKE IT" if Game.has_pad() else "[ENTER] TAKE IT", r.seen_it]], 255, PixelUI.CYAN if fmod(t, 1.1) < 0.8 else PixelUI.DIM, X)

	## Down one side, so you and the finish line stay in view on the other (Race._camera).
	func _results(r: Race, W: float, H: float) -> void:
		var X := 124.0 if r.player.stop_turn > 0.0 else W - 124.0
		var p := r.player
		var o := r.standings()
		draw_rect(Rect2(X - 124.0, 0, 248, H), Color(0.03, 0.01, 0.06, 0.62))
		if p.place == 0:
			txt("BIKE TOTALED", X, 36, PixelUI.HOT, 3, 1)
			txt("YOU ARE NOW A PEDESTRIAN", X, 72, PixelUI.INK, 1, 1)
		else:
			txt("WINNER!" if p.place == 1 else ("DEAD LAST" if p.place == r.bikes.size() else "%d%s PLACE" % [p.place, {2: "ND", 3: "RD"}.get(p.place, "TH")]), X, 34, PixelUI.YEL, 4, 1)
			txt("TIME " + PixelUI.clock(p.finish_time) + "   CRASHES %d   BIKE %d%%" % [p.crashes, int(p.hp)], X, 72, PixelUI.INK, 1, 1)
		panel(Rect2(X - 110, 88, 220, 10 + o.size() * 10))
		for i in o.size():
			var b: Bike = o[i]
			var t := PixelUI.clock(b.finish_time) if b.place > 0 else ("TOTALED" if b.state == Bike.S.WRECKED else "%d M BACK" % int(CityMap.gate_s[CityMap.FINISH] - b.progress()))
			var c := PixelUI.YEL if b == p else PixelUI.INK
			txt("%2d  %s" % [i + 1, b.racer], X - 100, 94 + i * 10, c)
			txt(t, X + 100, 94 + i * 10, c, 1, 2)
		if r.mode == Race.DEMO:
			txt("PRESS ANY BUTTON", X, 204, PixelUI.YEL if fmod(r.over_time, 0.8) < 0.5 else PixelUI.DIM, 1, 1)
			return
		if Save.slot > 0:                                      # what it paid, and your money counting up to it
			if r.purse > 0: _payday(r.purse, r.over_time - r.results_at() - Race.PAID, X)
			else:
				txt("ONLY THE TOP THREE GET PAID.", X, 224, PixelUI.DIM, 1, 1)
				txt("YOU HAVE " + Shop.cash(Save.mine.money), X, 238, PixelUI.CYAN, 1, 1)
		var pad := Game.has_pad()
		if r.cup:
			var does := [[("{A} " if pad else "[ENTER] ") + "STANDINGS", r.done.emit.bind("standings")]]
			if r.can_continue(): does.append([("{X} " if pad else "[X] ") + "CONTINUE (%d LEFT)" % Cup.continues(r.cup), r.done.emit.bind("retry")])
			prompts(does, 204, PixelUI.CYAN, X)
		else: prompts([["{A} RACE AGAIN" if pad else "[ENTER] RACE AGAIN", r.done.emit.bind("retry")], ["{B} GARAGE" if pad else "[ESC] GARAGE", r.done.emit.bind("garage")]], 204, PixelUI.CYAN, X)
		if r.tape.watchable(): prompts([["{Y} WATCH REPLAY" if pad else "[V] WATCH REPLAY", r.tape.start]], 215, PixelUI.YEL, X)

	## The purse lands on two chords and swells once. Then it steps aside, and your total counts up to it. t: since the sound started.
	func _payday(won: int, t: float, X: float) -> void:
		var roll := Race.COUNTS - Race.PAID
		var aside := smoothstep(roll - 0.22, roll - 0.02, t)
		if aside > 0.0:
			var over := clampf((t - roll) / COUNT, 0.0, 1.0)
			var lock := exp(-(t - roll - COUNT) * 9.0) if over == 1.0 else 0.0
			big(Shop.cash(Save.mine.money - won + int(won * over)), Vector2(X + 100, 240), 3.0 + 0.7 * lock, Color(PixelUI.CYAN.lerp(PixelUI.INK, lock), aside), 2)
		if t < HITS[0]: return
		var hit: float = HITS[int(t >= HITS[1])]
		var jolt := exp(-(t - hit) * 18.0)
		var size_ := 4.2 + 2.0 * jolt
		if hit == HITS[1]:
			size_ = 4.9 + 2.0 * jolt + 0.5 * maxf(sin(clampf((t - hit - 0.18) / 0.36, 0.0, 1.0) * PI), 0.0)
			var burst := PackedVector2Array()
			var wide := (1.0 - exp(-(t - hit) * 20.0)) * (1.0 - aside)
			var beat := int(t * 9.0)                               # redrawn by a nervous hand nine times a second
			for k in 28: burst.append(Vector2(X, 243) + Vector2(98, 25).lerp(Vector2(76, 19), float(k % 2)) * wide * (1.0 + 0.07 * sin(k * 7.3 + beat * 2.1)) * Vector2.from_angle(TAU * (k + 0.3 * sin(beat * 1.7)) / 28))
			if wide > 0.3: draw_colored_polygon(burst, PixelUI.HOT)
		var at := Vector2(X, 243).lerp(Vector2(X - 100 + big_width("+" + Shop.cash(won), 3.0) / 2, 240), aside)
		at += Vector2(sin(t * 91.0), cos(t * 77.0)) * 3.0 * jolt
		big("+" + Shop.cash(won), at, lerpf(size_, 3.0, aside), PixelUI.YEL.lerp(Color.WHITE, jolt), 1, "loud", -0.06 * (1.0 - aside))


## What the pause menu offers. In a cup a restart takes a continue.
func choices() -> Array:
	return PAUSE.slice(1) if race.at_stake() and Cup.continues(race.cup) == 0 else PAUSE


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	ui = Panel_.new()
	ui.hud = self


func _ready() -> void:
	add_child(ui)
	race.player.event.connect(func(kind: String, _d: Dictionary) -> void:
		if kind in ["crash", "struck", "wrecked"]: ui.hurt = 1.0)


func flash(s: String, t: float, col := PixelUI.YEL) -> void:
	if race.tape: race.tape.note("flash", [s, t, col])
	ui.msg = s
	ui.msg_t = t
	ui.msg_col = col
