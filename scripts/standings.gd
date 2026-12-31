class_name Standings extends Node
## Between two races of a cup: who is where, and who has it in for you. After the last one: the medal, and what it pays.

signal onward
signal leave

const CODES := {"austin": "AUS", "cdmx": "MEX", "la": "LA", "nyc": "NYC", "tucson": "TUC", "seattle": "SEA", "barcelona": "BCN", "warsaw": "WAW", "rome": "ROM", "paris": "PAR", "kigali": "KGL", "lisbon": "LIS",
	"tokyo": "TYO", "seoul": "SEL", "sf": "SF", "jakarta": "JKT", "hongkong": "HKG", "valparaiso": "VAL", "melbourne": "MEL", "london": "LDN", "montreal": "MTL", "milan": "MIL", "pittsburgh": "PIT", "bogota": "BOG"}
const SHUFFLE := 0.7               # seconds in: from how it was to how it is now
const TABLE := Vector2i(960, 540)  # pixels of the table the medal lands on: all of the screen
const PAID := 2.2                  # seconds into the medal: the money

var cup: String
var done: int                      # races behind you
var rows: Array                    # see Cup.table
var before := []                   # who was where a race ago
var foe: Array                     # see Cup.nemesis
var prize := {}                    # see Cup.finish. Empty until you have seen the final standings
var t := 0.0
var view := GearView.new(Vector2i(440, 560))
var ui := Board.new()


class Board extends PixelUI:
	const LEFT := 8.0
	const TOP := 61.0
	const ROW := 16.5
	const RIGHT := 400.0            # the middle of the right side
	var on: Standings

	func _draw() -> void:
		fresh()
		var c: Array = Cup.ALL[on.cup].COLORS
		draw_rect(Rect2(Vector2.ZERO, size), Color("150a26"))
		for j in 9:                                                      # printed dots, smaller the further up
			for i in 62: draw_circle(Vector2((i + 0.5 * (j % 2)) * 8.0, size.y - j * 6.4), 4.6 * (1.0 - j / 9.0), Color(c[1], 0.20))
		if on.prize.is_empty(): _table(c)
		elif on.prize.won > 0: _medal()
		else: _nothing()
		pointer()

	func _table(c: Array) -> void:
		var n := on.done
		big(Cup.ALL[on.cup].FULL, Vector2(LEFT + 4, 21), minf(3.4, 3.4 * 300.0 / big_width(Cup.ALL[on.cup].FULL, 3.4, "loud")), Color(c[0]), 0, "loud")
		txt("FINAL STANDINGS" if n == Cup.RACES else "AFTER RACE %d OF %d" % [n, Cup.RACES], LEFT + 4, 38, PixelUI.INK)
		txt("%d, %d AND %d FOR THE PODIUM. WINS BREAK A TIE." % Cup.POINTS, LEFT + 324, 38, PixelUI.DIM, 1, 2)
		for k in Cup.RACES: txt(CODES[Cup.ALL[on.cup].CITIES[k]], _col(k), 50, PixelUI.YEL if k == n - 1 else PixelUI.DIM, 1, 1)
		txt("POINTS", LEFT + 306, 50, PixelUI.CYAN, 1, 1)
		var moved := smoothstep(0.0, 0.45, on.t - Standings.SHUFFLE)
		for i in on.rows.size():
			var row: Array = on.rows[i]
			var y := TOP + ROW * lerpf(on.before.find(row[0]) if on.before else i, i, moved)
			var you: bool = row[0] == Cup.YOU
			var ink := PixelUI.YEL if you else PixelUI.INK
			draw_rect(Rect2(LEFT, y, 324, ROW - 1.5), Color(1.0, 0.23, 0.6, 0.40) if you else Color(0.05, 0.02, 0.10, 0.72))
			txt(str(i + 1), LEFT + 14, y + 4, ink, 1, 1)
			txt(Cup.title(row[0]), LEFT + 28, y + 4, PixelUI.HOT if row[0] == on.foe[0] else ink)
			for k in n:
				var at: int = row[2][k]
				if at in [1, 2, 3]: draw_circle(Vector2(_col(k), y + 7.5), 6.2, Trophy.METAL[at])
				big(str(at), Vector2(_col(k), y + 7.5), 1.0, Color("1c1226") if at in [1, 2, 3] else Color(PixelUI.INK, 0.65), 1, "small", 0.0, at > 3)
			big(str(row[3]), Vector2(LEFT + 306, y + 8), 1.7, PixelUI.CYAN if row[3] > 0 else PixelUI.DIM, 1, "loud")
		var glass := Rect2(340, 8, 132, 218)
		panel(glass, Color(0.13, 0.08, 0.22, 0.92), PixelUI.HOT if on.foe[0] else PixelUI.DIM)
		var wide := 132.0
		draw_texture_rect(on.view.get_texture(), Rect2(glass.position + Vector2(0, 16), Vector2(wide, wide * on.view.size.y / on.view.size.x)), false)
		if on.foe[0]:
			txt("YOUR NEMESIS", RIGHT + 6, 14, PixelUI.HOT, 2, 1, "loud")
			var who := Cup.title(on.foe[0])
			big(who, Vector2(RIGHT + 6, 200), minf(1.8, 120.0 / big_width(who, 1.0, "name")), PixelUI.INK, 1, "name", -0.03)
			txt("%d U-LOCK HITS" % on.foe[1], RIGHT + 6, 212, PixelUI.YEL, 1, 1)
		else:
			txt("NO NEMESIS YET", RIGHT + 6, 14, PixelUI.DIM, 2, 1, "loud")
			txt("USE THE U-LOCK MORE.", RIGHT + 6, 212, PixelUI.DIM, 1, 1)
		var pad := Game.has_pad()
		if n == Cup.RACES: prompts([["{A} THE MEDALS" if pad else "[ENTER] THE MEDALS", on.go]], 240, PixelUI.CYAN)
		else: prompts([[("{A} " if pad else "[ENTER] ") + "NEXT RACE: " + CityMap.info(CityMap.LEVELS.find(Cup.city(on.cup, n))).NAME, on.go], ["{B} GARAGE" if pad else "[ESC] GARAGE", on.leave.emit]], 240, PixelUI.CYAN)
		if n < Cup.RACES: txt("%d CONTINUE%s LEFT" % [Cup.continues(on.cup), "" if Cup.continues(on.cup) == 1 else "S"], size.x / 2, 254, PixelUI.DIM, 1, 1)

	func _col(k: int) -> float:
		return LEFT + 142 + k * 25

	func _medal() -> void:
		var at: int = on.prize.place
		var jolt := exp(-(on.t - GearView.HIT) * 7.0) if on.t > GearView.HIT else 0.0
		var shake := Vector2(sin(on.t * 90.0), cos(on.t * 70.0)) * 3.0 * jolt
		draw_texture_rect(on.view.get_texture(), Rect2(shake - Vector2(4, 4), size + Vector2(8, 8)), false)
		if on.t < GearView.HIT: return
		glints(Vector2(136, 168), on.t, smoothstep(0.0, 0.4, on.t - GearView.HIT))
		big(["", "GOLD", "SILVER", "BRONZE"][at], Vector2(350, 62), 7.0 + 2.0 * jolt, Trophy.METAL[at].lerp(Color.WHITE, jolt), 1, "loud", -0.05)
		big(Cup.ALL[on.cup].FULL, Vector2(350, 104), minf(2.2, 2.2 * 220.0 / big_width(Cup.ALL[on.cup].FULL, 2.2, "loud")), Color(Cup.ALL[on.cup].COLORS[0]), 1, "loud")
		var pay := on.t - Standings.PAID
		if pay > 0.0:
			var knock := exp(-pay * 14.0)
			big("+" + Shop.cash(on.prize.won), Vector2(350, 142), 4.0 + 2.0 * knock, PixelUI.YEL.lerp(Color.WHITE, knock), 1, "loud", -0.03)
			txt("YOU HAVE " + Shop.cash(Save.mine.money), 350, 166, PixelUI.CYAN, 1, 1)
		if on.prize.opened:
			var news := "%s IS OPEN." % Cup.ALL[on.prize.opened].FULL
			big(news, Vector2(350, 195), minf(2.0, 2.0 * 236.0 / big_width(news, 2.0, "loud")), PixelUI.INK, 1, "loud")
		_out()

	func _nothing() -> void:
		big("%s PLACE" % Cup.TH[on.prize.place], Vector2(size.x / 2, 96), 6.0, PixelUI.INK, 1, "loud", -0.04)
		txt("THREE MEDALS. NONE OF THEM ARE YOURS.", size.x / 2, 142, PixelUI.HOT, 1, 1)
		txt("THE CUP STARTS OVER WHENEVER YOU DO. YOUR MONEY IS STILL YOURS.", size.x / 2, 156, PixelUI.DIM, 1, 1)
		_out()

	func _out() -> void:
		var to := "THE PARTY" if on.finale() else "GARAGE"
		prompts([["{A} " + to if Game.has_pad() else "[ENTER] " + to, on.go]], 240, PixelUI.CYAN, 350.0 if on.prize.won > 0 else size.x / 2)


func _init(p_cup: String) -> void:
	cup = p_cup
	done = Cup.done(cup)
	rows = Cup.table(cup)
	if done > 1: before = Cup.table(cup, done - 1).map(func(r: Array) -> String: return r[0])
	foe = Cup.nemesis(cup)


func _ready() -> void:
	ui.on = self
	add_child(view)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.show_all("FITS", Rival.outfit(Rival.from(foe[0])) if foe[0] else Game.outfit())
	var layer := CanvasLayer.new()
	layer.add_child(ui)
	add_child(layer)


func _input(e: InputEvent) -> void:
	if not e is InputEventMouse: return
	PixelUI.watch(e)
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and t > 0.3: ui.click()


## Gold in the last cup: there is a party.
func finale() -> bool:
	return prize and prize.place == 1 and cup == Cup.IDS[-1]


func go() -> void:
	if prize:
		leave.emit()
		return
	Game.sfx("select", -6.0)
	if done < Cup.RACES:
		onward.emit()
		return
	prize = Cup.finish(cup)
	t = 0.0
	if prize.won > 0:
		view.size = TABLE
		view.show_medal(cup, prize.place, 0.72)
		view.land(0.0)
		Game.sfx("trophy")


func _process(dt: float) -> void:
	var was := t
	t += dt
	ui.queue_redraw()
	if prize and prize.won > 0: view.land(t)
	if prize and prize.won > 0 and was < PAID and t >= PAID: Game.sfx("paid", -2.0)
	if t < 0.3: return                                      # the press that got us here does nothing else
	if Input.is_action_just_pressed("accept"): go()
	elif Input.is_action_just_pressed("back"): leave.emit()
