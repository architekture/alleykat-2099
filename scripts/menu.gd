class_name Menu extends Node3D
## One long room with five stations: the globe (races), the repair stand (bike), the height chart (rider), the clothes rail (fits) and the laptop on the bed (options).
## menu_left/right (Q/E) pans the camera between them, up/down picks a row, opt_prev/opt_next (A/D) changes it. Or click on it.
## The bike on the stand and the rider by the rail are the same BikeVisual and RiderRig you race.

signal start
signal exit
signal finale                   # the ending once more

enum {RACES, BIKE, WHO, FITS, OPTIONS}
const TABS := ["RACES", "BIKE", "RIDER", "FITS", "OPTIONS"]
# rows on the laptop: its desktop, and the window behind each entry (CONTROLS has a page to itself). Volumes are named after their audio bus
const SETTINGS := {"": ["SOUND", "GAME", "CONTROLS", "STATS"], "SOUND": ["ANNOUNCER", "OPPONENTS", "DRIVERS", "AMBIENT", "MUSIC", "SUBTITLES", "SOUND TEST", "BACK"], "GAME": ["DIFFICULTY", "AERO", "BLOOD", "BACK"]}
## The title screen: [what it says, on the tape under it, how crooked that is].
const TITLE := [["CAREER", "WIN CUPS. EARN YOUR BIKE.", -0.020], ["ARCADE", "ALL UNLOCKED. JUST RIDE.", 0.014], ["EXIT GAME", "OUTSIDE. IT HAS BIKES TOO.", -0.012]]
const LEAVE := {"garage": ["STAY", "TITLE SCREEN", "EXIT GAME"], "title": ["STAY", "EXIT GAME"]}      # what Esc asks, by page
const QUIET := 0.3                            # seconds without a press, and whoever skipped the film has stopped hammering the button
const MASH := 1.5                             # after this many it counts whether they have or not
const DUSK := ["f2a024", "f0704e", "e2448a"]   # the save menu, from top to bottom: the cards are cut out of one evening sky
const WIPE := ["NO, KEEP IT", "YES, ERASE IT"]
const BUY := ["BUY IT", "NOT NOW"]
const USUAL := 1                              # the difficulty somebody new is offered first, as a place in Game.DIFFICULTY
const AFRESH := ["KEEP GOING", "START OVER"]
const CHEATS := "res://tests/stock.gd"        # not there in a shared build
const CATS := {BIKE: ["FRAME", "BARS", "GRIPS", "RIMS", "CRANKS", "CHAIN", "TIRES"], FITS: ["HEADWEAR", "TOP", "GLOVES", "BOTTOM", "SOCKS", "SHOES", "BAG"]}
const DESK := Vector3(-4.6, 0, -2.55)
const GLOBE := Vector3(-4.22, 1.225, -2.50)
const STAND := Vector3(0, 0, -1.3)
const RIDER := Vector3(4.6, 0, -1.3)
const CHART := Vector3(3.08, 0, -2.35)       # where they stand to be picked
const ROSTER := 8                            # names that fit in the list, the rest scroll
const SHELF := Vector3(-2.2, 0, -3.02)       # its planks are at 0.218, 0.818 and 1.418
const NAILS := Vector3(-2.2, 2.70, -3.155)    # above everything on it: the medals
const SHOWN := Vector3(-4.93, 1.80, -3.155)   # by the desk: the one of the cup you are looking at
const WON := Vector3(-4.66, 0.782, -2.36)    # on the desk: the trophy of the city you are looking at
const BED := Vector3(9.7, 0, -2.08)
const LAPTOP := BED + Vector3(0, 0.497, -0.10)
const LID := 0.349              # how far past upright it leans, 20 degrees. Same as in tools/build_models.py
const SCREEN := Vector2(0.40, 0.225)
const DESKTOP := Vector2i(320, 180)      # laptop resolution, shown one to one. The key list is too wide for it, so there we lean in
const CLOSE_UP := Vector2i(416, 234)
const GLOBE_R := 0.28
# camera per row: look-at point relative to the station, yaw around it, height above it, distance
const SIDE_ON := [Vector3(0.0, 0.92, 0), 0.0, 0.0, 2.2]       # the bike gets one fixed camera, square to the frame
const SHOTS := {"WHO": [Vector3(0, 0.90, 0), 0.0, 0.12, 2.35], "RESET": [Vector3(0, 0.90, 0), 0.0, 0.12, 2.35], "HEADWEAR": [Vector3(0, 1.62, 0), 0.15, 0.0, 1.25], "TOP": [Vector3(0, 1.24, 0), -0.1, 0.10, 1.75], "BOTTOM": [Vector3(0, 0.88, 0), 0.1, 0.20, 2.1],
	"SHOES": [Vector3(0, 0.80, 0), -0.15, 0.35, 2.25], "BAG": [Vector3(0, 1.22, 0), 0.1, 0.15, 1.95],
	"GLOVES": [Vector3(0, 1.27, 0), -0.05, 0.16, 1.20], "SOCKS": [Vector3(0, 0.55, 0), 0.25, 0.20, 1.75]}
const INSPECT := 2.8        # seconds the rider spends checking out a piece of gear

var page := "title"         # title, slots (who is riding), garage (the five stations) or controls (on the laptop)
var section := RACES
var row := 0
var folder := ""            # which window is open on the laptop
var facts := []             # what is in STATS, see Stats.rows
var track := 0              # the song on the sound test, as a place in Game.SONGS
var testing := false        # it is playing
var t := 0.0
var crow := 0               # selected row on the controls page
var leave := -1            # selected row of LEAVE[page], or -1: nobody is asking
var waiting := 0.0         # seconds left to press a new binding
var hold := 0.2            # ignore input briefly: after a capture, and when arriving from another screen
var mash := 0.0             # seconds the title goes on waiting for somebody who skipped their way here to let go of the button
var _quiet := QUIET         # and how much longer without a press until it believes they have
var note := ""
var sure := false          # RESET was pressed once
var _held := ""            # the volume being dragged
var _scroll := 0.0         # seconds until the wheel counts again: a trackpad sends dozens
var bike := BikeVisual.new()
var rig := RiderRig.new()
var cam := Camera3D.new()
var globe: MeshInstance3D
var stars := []
var trophies := {}         # level -> the best one from there
var medals := []
var spin := 0.0
var spin_goal := 0.0
var looking := ""           # gear the rider is checking out, and for how much longer
var look_t := 0.0
var fuss := {}              # how far into each inspection pose the rider is, 0..1
var ui: Panel_
var laptop := Laptop_.new(1)
var kat: MeshInstance3D
var _glass := SubViewport.new()
var _voice := AudioStreamPlayer.new()      # lets you hear the volume you just set
var _shout := AudioStreamPlayer.new()      # the announcer, when the title comes up
var _entered := -1
var _sample := 0.0          # seconds until it plays
var _heard := ""            # what it said, as a subtitle
var _heard_t := 0.0
var _repeat := 0.0          # seconds until a held key moves the volume again
var _arrive := 0.0          # seconds left of looking at the whole bed before zooming in
var _rows := [0, 0, 0, 0, 0]
var _walk := 0.0            # how much the rider is walking, 0..1, and how far through a step
var _step := 0.0
var _heading := PI
var shade: Node3D
var _picked := INF          # seconds since somebody else was picked: first they strike a pose
var _idle := 0.0            # when whoever is there started standing around
var rack := []              # what is on the rack: places in Game.PARTS, all of one type
var rack_row := 0           # the row it folded out of
var pick := -1             # which of them you are looking at, or -1: the rack is closed
var open_t := 0.0          # how far open it is
var window := GearView.new()
var showing := false            # the bike, the rider or the outfit turns in the middle of the screen
var show_t := 0.0               # how far open that is
var turntable := GearView.new(GearView.WIDE)
var saves := []             # what is in each slot, see Save.read
var first := 0              # the row of TITLE you are on
var card := 0               # the slot you are looking at
var wipe := -1             # selected row of WIPE, or -1: nobody is asking
var hard := -1             # selected row of the difficulties, or -1: only somebody new is asked
var trial := {}             # what you are trying on but do not own: {category: place}. Off again when you leave its row
var afresh := -1           # selected row of AFRESH, or -1
var buying := -1           # selected row of BUY, or -1
var short := 0.0           # seconds left of telling you that you cannot pay, or cannot ride there yet
var wallet := 0.0          # your money as shown: runs after what you really have
var spent := [0, -9.0]     # the last thing you paid, and when
var fresh_t := 0.0         # seconds since another section, city or rider came up
var cheats: GDScript = load(CHEATS) if ResourceLoader.exists(CHEATS) else null
var _worn := {}             # the variant you last had on of each type, to come back to
var _eye := Vector3.ZERO
var _look := Vector3.ZERO
var _placed := false


class Panel_ extends PixelUI:
	const VEIL := Color(0.46, 0.12, 0.40, 0.60)            # over the save menu while it asks something
	var menu: Menu
	var _scraps := {}                                      # texture name -> texture, for the variants
	var _slid := {}                                        # what slides from place to place: name -> [where it is, when it was last drawn]

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		fresh()
		_page()
		pointer()

	## Something on its way to `to`, a Rect2 or a number. It starts there if it was not on the screen just now.
	func _slide(id: String, to: Variant) -> Variant:
		var was: Array = _slid.get(id, [to, -9.0])
		var dt: float = menu.t - was[1]
		var k := 1.0 if dt > 0.1 else 1.0 - exp(-26.0 * dt)
		var now: Variant = Rect2(was[0].position.lerp(to.position, k), was[0].size.lerp(to.size, k)) if to is Rect2 else lerpf(was[0], to, k)
		_slid[id] = [now, menu.t]
		return now

	## The bar behind the picked row.
	func _bar(id: String, r: Rect2) -> void:
		var now: Rect2 = _slide(id, r)
		draw_rect(Rect2(now.position.round(), now.size.round()), Color(1.0, 0.23, 0.6, 0.40))

	## Something slapped on: 0..1 within a fifth of a second.
	func _slap() -> float:
		return smoothstep(0.0, 0.2, menu.fresh_t)

	func _leaving(pad: bool) -> void:
		ask("LEAVING?", Menu.LEAVE[menu.page], menu.leave, menu._answer, "{B} STAY" if pad else "[ESC] STAY")

	func _page() -> void:
		var W := size.x
		var H := size.y
		var pad := Game.has_pad()
		if menu.page == "title":
			txt("ALLEYKAT", W / 2, 8, PixelUI.HOT, 7, 1, "logo")
			txt("2099", W / 2 + 204, 68, PixelUI.CYAN, 3, 2, "logo")
			if menu.leave >= 0:
				_leaving(pad)
				return
			for i in Menu.TITLE.size():
				var it: Array = Menu.TITLE[i]
				var on := i == menu.first
				var box := Rect2(14, 84 + i * 45, 182, 43)
				if on: _bar("title", box)
				spot(box, menu._go.bind(i))
				txt(it[0], 24, box.position.y + 2, PixelUI.YEL if on else PixelUI.INK, 3, 0, "loud")
				var long := big_width(it[1], 1.05, "name") / 2 + 7
				tape(it[1], Vector2(24 + long, box.position.y + 34), 1.05, it[2], 1.0, 999.0, Color("efe3bd") if on else Color("b9ab8c"))
			var motto := ["NO BRAKES. NO MASTERS. ", "ONE U-LOCK."]
			var from := big_width(motto[0] + motto[1], 1.6, "name") / -2
			for k in 2:
				big(motto[k], Vector2(W / 2, H - 33) + Vector2(from, 0).rotated(-0.015), 1.6, [PixelUI.INK, PixelUI.HOT][k], 0, "name", -0.015)
				from += big_width(motto[k], 1.6, "name")
			prompts([["{D-PAD UP/DOWN} PICK" if pad else "[W][S] PICK", null], ["{A} CHOOSE" if pad else "[ENTER] CHOOSE", menu._go.bind(menu.first)]], H - 15, PixelUI.CYAN)
			txt("24 CITIES  *  ONE GEAR", W - 10, H - 15, PixelUI.DIM, 1, 2)
			return
		if menu.page == "slots":
			_slots(W, H, pad)
			return
		if menu.page == "controls": return                     # that is on the laptop
		if menu.leave >= 0:
			_leaving(pad)
			return
		if menu.buying >= 0:
			var it: int = menu.rack[menu.pick]
			var cost := Shop.price(menu.cat(), it)
			ask("BUY IT?", Menu.BUY, menu.buying, menu._bought, "{B} NOT NOW" if pad else "[ESC] NOT NOW")
			txt("%s FOR %s. THAT LEAVES YOU %s." % [Game.PARTS[menu.cat()][it][0], Shop.cash(cost), Shop.cash(Save.mine.money - cost)], W / 2, 107, PixelUI.INK, 1, 1)
			return
		if menu.afresh >= 0:
			ask("START OVER?", Menu.AFRESH, menu.afresh, menu._begin_again, "{B} KEEP GOING" if pad else "[ESC] KEEP GOING")
			txt("%s FROM THE FIRST RACE, WITH %d CONTINUES. YOU KEEP YOUR MONEY." % [Cup.ALL[Cup.now()].NAME, Cup.allowed()], W / 2, 107, PixelUI.INK, 1, 1)
			return
		live = menu.pick < 0 and not menu.showing
		_tabs(W, pad)
		if menu.section == Menu.OPTIONS:
			draw_rect(Rect2(0, H - 16, W, 16), Color(0.05, 0.02, 0.10, 0.85))
			var does: Array = [["{A}" if pad else "[ENTER]", "OPEN", menu._accept], ["{B}" if pad else "[ESC]", "EXIT", menu._ask_leave]] if menu.folder == "" else [["{D-PAD LEFT/RIGHT}" if pad else "[A][D]", "SKIP" if menu.folder == "STATS" else "CHANGE", null], ["{B}" if pad else "[ESC]", "BACK", menu._close]]
			does.insert(1, ["{START}" if pad else "[R]", "RACE", menu._race])
			prompts([["{LB}{RB} SECTION" if pad else "[Q][E] SECTION", null], ["{D-PAD UP/DOWN} PICK" if pad else "[W][S] PICK", null]] + does.map(func(d: Array) -> Array: return [d[0] + " " + d[1], d[2]]), H - 11)
			return
		if menu.section == Menu.RACES: _races(pad)
		elif menu.section == Menu.WHO: _riders()
		else: _parts(W)
		if Save.slot > 0 and menu.section != Menu.WHO:
			var money := Shop.cash(roundi(menu.wallet))
			var wide := big_width(money, 2.4) + 16
			var since: float = menu.t - menu.spent[1]
			var jolt := exp(-since * 7.0)
			draw_rect(Rect2(W - 8 - wide, 28, wide, 26), Color(0.05, 0.02, 0.10, 0.78))
			big(money, Vector2(W - 16 + sin(since * 80.0) * 3.0 * jolt, 41), 2.4, PixelUI.CYAN.lerp(PixelUI.HOT, jolt), 2)
			if since < 1.6: big("-" + Shop.cash(menu.spent[0]), Vector2(W - 16, 64 + 5.0 * smoothstep(0.0, 1.6, since)), 2.0 + jolt, Color(PixelUI.HOT, 1.0 - smoothstep(1.1, 1.6, since)), 2, "name", -0.05)
			if menu.cheats: txt(menu.cheats.hint(menu), W - 10, 57, PixelUI.DIM, 1, 2)
		if menu.open_t > 0.0: _rack(W, H)
		if menu.show_t > 0.0: _show(W, H)
		live = true
		panel(Rect2(0, H - 38, W, 38), Color(0.05, 0.02, 0.10, 0.85), PixelUI.DIM)
		prompts(_hints(pad), H - 32)
		var use := "%s PEDAL  %s SKID  %s STEER  %s LOCK  %s EAT  %s AERO  %s LOOK" if pad else "%s PEDAL  %s SKID  %s STEER  %s SWING LOCK  %s EAT  %s AERO  %s LOOK BACK"
		txt(use % [Game.label("throttle"), Game.label("skid"), Game.steer_label(), Game.label("attack"), Game.label("eat"), Game.label("aero"), Game.label("look_back")], W / 2, H - 18, PixelUI.DIM, 1, 1)

	## What you can press here, and click.
	func _hints(pad: bool) -> Array:
		var k := func(button: String, key: String, says: String, does: Variant = null) -> Array: return [(button if pad else key) + " " + says, does]
		if menu.showing: return [k.call("{L-STICK}", "[A][D]", "TURN IT"), k.call("{Y} OR {B}", "[V] OR [ESC]", "CLOSE", menu._close)]
		if menu.pick >= 0:
			var it: int = menu.rack[menu.pick]
			var racked := [k.call("{D-PAD}", "[W][A][S][D]", "BROWSE"), k.call("{Y}", "[V]", "THE WHOLE BIKE" if menu.section == Menu.BIKE else "THE WHOLE FIT", menu._look_round), k.call("{B}", "[ESC]", "BACK", menu._close)]
			if Save.owns(it, menu.cat()): racked.insert(1, k.call("{A}", "[ENTER]", "FIT IT" if menu.section == Menu.BIKE else "WEAR IT", menu._take))
			elif Shop.price(menu.cat(), it) <= Save.mine.money: racked.insert(1, k.call("{A}", "[ENTER]", "BUY IT", menu._take))
			return racked
		var all := [k.call("{LB}{RB}", "[Q][E]", "SECTION")]
		if menu.section == Menu.RACES:
			all.append(k.call("{D-PAD}", "[W][A][S][D]", "PICK"))
			if Menu.can_ride(Menu.courses()[menu.row]): all.append(k.call("{A}", "[ENTER]", "RACE", menu._race))
			if Cup.started(menu.cup()): all.append(k.call("{X}", "[X]", "START OVER", menu._ask_afresh))
			return all + [k.call("{B}", "[ESC]", "EXIT", menu._ask_leave)]
		all.append(k.call("{D-PAD UP/DOWN}", "[W][S]", "PICK"))
		if menu.section == Menu.WHO: all.append(k.call("{A}", "[ENTER]", "GET DRESSED", menu._accept))
		elif menu.cat() == "RESET": all.append(k.call("{A}", "[ENTER]", "RESET", menu._accept))
		else:
			var many := menu.same().size() > 1
			all.append(k.call("{D-PAD LEFT/RIGHT}", "[A][D]", "TYPE" if many or menu.section == Menu.FITS else "CHANGE"))
			if many: all.append(k.call("{A}", "[ENTER]", "VARIANTS", menu._accept))
		return all + [k.call("{Y}", "[V]", "SPIN", menu._look_round), k.call("{START}", "[R]", "RACE", menu._race), k.call("{B}", "[ESC]", "EXIT", menu._ask_leave)]

	## Who is riding: a card for each slot, and whoever is in it on their bike.
	func _slots(W: float, H: float, pad: bool) -> void:
		_fade(Rect2(0, 0, W, H * 0.45), Color("4cc8e4", 0.62), Color("ffc08c", 0.60))
		_fade(Rect2(0, H * 0.45, W, H * 0.55), Color("ffc08c", 0.60), Color("f25c9e", 0.60))
		var it: Dictionary = menu.on_card()
		if menu.wipe >= 0:
			_erase(it, pad)
			return
		if menu.hard >= 0:
			ask("HOW HARD?", Game.DIFFICULTY.map(func(o: Array) -> String: return o[0]), menu.hard, menu._begin, "{B} BACK" if pad else "[ESC] BACK", VEIL)
			txt("%s %d CONTINUES A CUP." % [Game.DIFFICULTY[menu.hard][2], Cup.CONTINUES[Game.DIFFICULTY[menu.hard][0]]], W / 2, 107, PixelUI.INK, 1, 1)
			txt("NOT A PROMISE. CHANGE IT ANY TIME IN THE GARAGE: OPTIONS, THEN GAME.", W / 2, 246, PixelUI.YEL, 1, 1)
			return
		_checks(Rect2(0, H - 16, W, 16), Color(PixelUI.INK, 0.16), menu.t * 5.0)
		txt("WHO'S RIDING?", W / 2, 6, PixelUI.YEL, 4, 1)
		txt("CAREER", 10, 38, PixelUI.INK, 1, 0)
		for i in menu.saves.size():
			var d: Dictionary = menu.saves[i]
			var on: bool = i == menu.card
			var box := Rect2(8, 50 + i * 60, 214, 54)
			var faint := 0.0 if on else 0.30
			draw_rect(Rect2(box.position + Vector2(3, 3), box.size), Color(0.25, 0.05, 0.25, 0.45))
			_fade(box, _dusk(i / 3.0).lerp(Color("8c4a78"), faint), _dusk((i + 1) / 3.0).lerp(Color("8c4a78"), faint))
			_checks(box, Color(PixelUI.INK, 0.15 if on else 0.07), menu.t * 5.0 if on else 0.0)
			if on: draw_rect(box, PixelUI.INK, false, 2.0)
			spot(box, menu._deal.bind(i))
			txt(str(i + 1), 22, box.position.y + 12, PixelUI.INK, 4, 1)
			var y := box.position.y + 9
			if d.is_empty() or d.has("broken"):
				txt(_rider(d), 46, y + 10, PixelUI.INK, 2, 0, "name")
				continue
			txt(_rider(d), 46, y, PixelUI.INK, 2, 0, "name")
			txt(Shop.cash(d.money), 216, y, PixelUI.CYAN, 2, 2, "loud")
			txt("%d/%d ITEMS" % [Save.count(d), Save.total()], 46, y + 17)
			txt(_some(int(d.wins), "WIN"), 216, y + 17, PixelUI.INK, 1, 2)
			txt(Cup.brief(d.career), 46, y + 27)
			txt(d.difficulty, 216, y + 27, PixelUI.INK, 1, 2)
		var glass := Rect2(230, 50, 242, 174)
		var mid := glass.get_center()
		draw_rect(Rect2(glass.position + Vector2(3, 3), glass.size), Color(0.25, 0.05, 0.25, 0.45))
		_seaside(glass)
		if it.is_empty():
			txt("?", mid.x, mid.y - 52, PixelUI.INK, 7, 1)
			txt("ONE BIKE. %s. NO EXCUSES." % Shop.cash(Save.CASH), mid.x, mid.y + 50, PixelUI.INK, 1, 1)
		elif it.has("broken"):
			txt("THIS FILE IS DAMAGED, AND SO IS", mid.x, mid.y + 43, PixelUI.INK, 1, 1)
			txt("ITS BACKUP. ERASE IT TO START OVER.", mid.x, mid.y + 55, PixelUI.INK, 1, 1)
		else: _on_bike(glass)
		draw_rect(glass, PixelUI.INK, false, 2.0)
		var does := [["{D-PAD UP/DOWN} PICK" if pad else "[W][S] PICK", null]]
		if not it.has("broken"): does.append([("{A} " if pad else "[ENTER] ") + ("START" if it.is_empty() else "RIDE"), menu._ride])
		if not it.is_empty(): does.append(["{X} ERASE" if pad else "[X] ERASE", menu._ask_wipe])
		does.append(["{B} TITLE" if pad else "[ESC] TITLE", menu._to_title])
		prompts(does, 236, PixelUI.CYAN)
		if menu.cheats: txt(menu.cheats.hint(menu), W / 2, 255, PixelUI.DIM, 1, 1)

	## Everything that goes with a save, one thing to a card. With YES picked it is all crossed out already.
	func _erase(it: Dictionary, pad: bool) -> void:
		var back := "{B} KEEP IT" if pad else "[ESC] KEEP IT"
		if it.has("broken"):
			ask("ERASE %s?" % _rider(it), Menu.WIPE, menu.wipe, menu._wiped, back, VEIL)
			txt("NOBODY CAN READ IT ANY MORE.", size.x / 2, 107, PixelUI.INK, 1, 1)
			return
		draw_rect(Rect2(Vector2.ZERO, size), VEIL)
		txt("ERASE %s?" % _rider(it), size.x / 2, 6, PixelUI.YEL, 4, 1)
		var yes := menu.wipe == 1
		var cross: float = _slide("cross", 1.0 if yes else 0.0)
		var glass := Rect2(24, 48, 150, 116)
		_seaside(glass)
		_on_bike(glass)
		draw_rect(glass, Color(0.10, 0.03, 0.14, 0.6 * cross))
		draw_rect(glass, PixelUI.HOT if yes else PixelUI.INK, false, 2.0)
		txt("YOU LOSE ALL OF THIS, FOR GOOD:", 184, 47, PixelUI.INK, 1, 0)
		var medals: int = it.career.medals.size()
		var all := [[Shop.cash(it.money), "CASH"], [str(Save.count(it)), "ITEM" if Save.count(it) == 1 else "ITEMS"], [str(int(it.wins)), "WIN" if int(it.wins) == 1 else "WINS"],
			[str(it.trophies.size()), "TROPHY" if it.trophies.size() == 1 else "TROPHIES"], [str(medals), "CUP MEDAL" if medals == 1 else "CUP MEDALS"], [Cup.brief(it.career).get_slice("  ", 1) if it.career.cup != "" else "-", "THIS CUP"]]
		for i in all.size():
			var box := Rect2(184 + i % 3 * 92, 60 + i / 3 * 54, 88, 50)
			_fade(box, _dusk(i / 3 * 0.5), _dusk(i / 3 * 0.5 + 0.5))
			_checks(box, Color(PixelUI.INK, 0.10), 0.0)
			var at := box.get_center()
			big(all[i][0], at - Vector2(0, 7), minf(3.0, 3.0 * 78.0 / big_width(all[i][0], 3.0)), PixelUI.INK)
			txt(all[i][1], at.x, box.end.y - 14, PixelUI.INK, 1, 1)
			if cross > 0.02:
				draw_rect(box, Color(0.10, 0.03, 0.14, 0.45 * cross))
				var from := box.position + Vector2(7, box.size.y - 9 - i % 2 * 4)
				var to := from.lerp(Vector2(box.end.x - 7, box.position.y + 9 + i % 3 * 3), cross)
				draw_line(from + Vector2(1.5, 1.5), to + Vector2(1.5, 1.5), Color(0.03, 0.01, 0.06, 0.8), 4.0)
				draw_line(from, to, PixelUI.HOT, 4.0)
		choices(Menu.WIPE, menu.wipe, menu._wiped, back, 176)

	## The rider on the turntable, as big as `r` is tall, and only the sides of the picture, where nobody is, cut off.
	func _on_bike(r: Rect2) -> void:
		var all := Vector2(GearView.WIDE)
		var wide := minf(all.x, all.y * r.size.x / (r.size.y - 4.0))
		draw_texture_rect_region(menu.turntable.get_texture(), Rect2(r.position + Vector2(0, 2), Vector2(r.size.x, r.size.x * all.y / wide)), Rect2((all.x - wide) / 2, 0, wide, all.y))

	## What is behind them: a sun going down over warm asphalt.
	func _seaside(r: Rect2) -> void:
		var floor_ := r.position.y + r.size.y * 0.72
		_fade(Rect2(r.position, Vector2(r.size.x, floor_ - r.position.y)), Color("3cb4d2"), Color("ffcf96"))
		var wide := r.size.y * 0.40
		var mid := Vector2(r.get_center().x, floor_ - wide * 0.55)
		for y in range(-int(wide), int(wide * 0.55), 2):
			if y > 0 and (y / 2) % 5 == 0: continue
			var half := sqrt(maxf(0.0, wide * wide - y * y))
			draw_rect(Rect2(mid.x - half, mid.y + y, half * 2, 2), Color("fff07a").lerp(Color("ff7a72"), (y + wide) / (wide * 1.55)))
		_fade(Rect2(r.position.x, floor_, r.size.x, r.end.y - floor_), Color("f4807c"), Color("c8488c"))
		_checks(Rect2(r.position.x, r.end.y - 16, r.size.x, 16), Color(PixelUI.INK, 0.16), 0.0)

	static func _dusk(k: float) -> Color:
		return Color(Menu.DUSK[0]).lerp(Color(Menu.DUSK[1]), k * 2.0) if k < 0.5 else Color(Menu.DUSK[1]).lerp(Color(Menu.DUSK[2]), k * 2.0 - 1.0)

	func _fade(r: Rect2, top: Color, low: Color) -> void:
		draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([top, top, low, low]))

	## Checkers all over `r`, `along` pixels further to the right, cut off at its edges.
	func _checks(r: Rect2, c: Color, along: float) -> void:
		for row in ceili(r.size.y / 8.0):
			var x := fposmod(along, 16.0) - 16.0 + row % 2 * 8.0
			while x < r.size.x:
				draw_rect(Rect2(r.position + Vector2(x, row * 8.0), Vector2(8, 8)).intersection(r), c)
				x += 16.0

	static func _rider(d: Dictionary) -> String:
		return "NEW RIDER" if d.is_empty() else "DAMAGED" if d.has("broken") else String(Riders.of(d.rider).name).get_slice(" ", 0)

	static func _some(n: int, what: String) -> String:
		return "%d %s%s" % [n, what, "" if n == 1 else "S"]

	## The rack: every variant of one type, the one you are looking at turning in the middle, what there is to say about it on the right.
	func _rack(W: float, H: float) -> void:
		var cat: String = Menu.CATS[menu.section][menu.rack_row]
		var grow := smoothstep(0.0, 0.65, menu.open_t)
		var slide := smoothstep(0.55, 1.0, menu.open_t)
		draw_rect(Rect2(0, 24, W, H - 62), Color(0.03, 0.01, 0.06, 0.72 * grow))
		var from := Rect2(8, 33 + menu.rack_row * 14, 176, 14)                 # it unfolds out of the row it belongs to
		var box := Rect2(from.position.lerp(Vector2(10, 32), grow).round(), from.size.lerp(Vector2(312, 192), grow).round())
		panel(box, Color(0.07, 0.03, 0.14, 0.97))
		if grow < 1.0: return
		live = menu.pick >= 0 and not menu.showing
		spot(Rect2(0, 0, W, H), menu._close, false)                       # beside it: away with it
		spot(Rect2(10, 32, 460, 192), func() -> void: pass, false)
		var part: bool = menu.section == Menu.BIKE
		var same: Array = menu.rack
		var i: int = same[maxi(menu.pick, 0)]
		var item: Array = Game.PARTS[cat][i]
		draw_rect(Rect2(box.position.x, 33, box.size.x, 13), Color(1.0, 0.23, 0.6, 0.35))
		txt(Game.KINDS.get(Game.kind(cat, i), cat), 18, 35, PixelUI.INK, 1, 0)
		txt("%d/%d" % [menu.pick + 1, same.size()], 314, 35, PixelUI.INK, 1, 2)
		var top := clampi(menu.pick - 3, 0, maxi(same.size() - 8, 0))      # eight fit, the rest scroll
		if same.size() > 8:
			draw_rect(Rect2(144, 51, 2, 166), Color(0.35, 0.28, 0.45, 0.5))
			draw_rect(Rect2(144, 51 + 166.0 * top / same.size(), 2, 166.0 * 8 / same.size()), PixelUI.HOT)
		for k in range(top, mini(top + 8, same.size())):
			var y := 53 + (k - top) * 21
			var on: bool = k == menu.pick
			if on: _bar("rack", Rect2(14, y - 2, 128, 20))
			spot(Rect2(14, y - 2, 128, 20), menu._see.bind(k))
			var r := Rect2(17, y, 24, 16)
			draw_rect(r.grow(1), PixelUI.YEL if on else Color(0.35, 0.28, 0.45))
			_scrap(cat, same[k], r)
			txt(Game.PARTS[cat][same[k]][0], 46, y + 4, PixelUI.YEL if on else PixelUI.INK if Save.owns(same[k], cat) else PixelUI.DIM)
			if same[k] == Game.loadout[cat]: draw_rect(Rect2(142, y - 2, 2, 20), PixelUI.CYAN)      # the one you have on
		draw_rect(Rect2(147, 50, 171, 170), Color(0.13, 0.08, 0.22))
		for k in 5: draw_rect(Rect2(147, 180 + k * 8, 171, 8), Color(1.0, 0.23, 0.6, 0.03 + k * 0.03))
		draw_texture_rect(menu.window.get_texture(), Rect2(147 - 2.5, 50, 176, 170), false)
		if slide <= 0.0: return
		var w := 146.0 * slide                                         # slides out from behind the big one
		panel(Rect2(324, 32, w, 192), Color(0.07, 0.03, 0.14, 0.97), PixelUI.CYAN)
		if slide < 1.0: return
		txt(item[0], 332, 40, PixelUI.YEL, 1, 0)
		draw_rect(Rect2(332, 53, 130, 1), PixelUI.DIM)
		var lines: Array = fold(item[3], 21)
		for k in lines.size(): txt(lines[k], 332, 61 + k * 12, PixelUI.INK, 1, 0)
		if part: _change(cat, i)
		var button := buttons("{A} " if Game.has_pad() else "[ENTER] ")
		spot(Rect2(326, 203, 142, 17), menu._take)
		if Save.slot > 0:
			txt("YOU OWN", 332, 164, PixelUI.DIM, 1, 0)
			txt("%d/%d" % [Save.count(Save.mine, [cat]), Save.total([cat])], 462, 164, PixelUI.DIM, 1, 2)
			txt("YOU HAVE", 332, 175, PixelUI.DIM, 1, 0)
			txt(Shop.cash(Save.mine.money), 462, 175, PixelUI.CYAN, 1, 2)
		if i == Game.loadout[cat]: txt("RIDING IT" if part else "WEARING IT", 332, 208, PixelUI.CYAN, 1, 0)
		elif Save.owns(i, cat): txt(button + ("FIT IT" if part else "WEAR IT"), 332, 208)
		else:
			var cost := Shop.price(cat, i)
			var lack: int = cost - Save.mine.money
			txt("PRICE", 332, 191, PixelUI.DIM, 1, 0)
			tape(Shop.cash(cost), Vector2(433, 194), 1.6, -0.05, 1.0, 64, Color("ffe83a") if lack <= 0 else Color("ff8ac4"))
			if lack <= 0: txt(button + "BUY IT", 332, 208)
			else: txt("YOU NEED %s MORE" % Shop.cash(lack), 332, 208, PixelUI.INK if menu.short > 0.0 and fmod(menu.t, 0.2) < 0.1 else PixelUI.HOT, 1, 0)

	## What this part would do to the bike you have: from what to what. Green is better.
	func _change(cat: String, i: int) -> void:
		var now: Array = Game.stats(Game.loadout)
		var then: Array = Game.stats(Game.loadout.merged({cat: i}, true))
		var y := 108
		for k in 2 if cat == "CRANKS" else 4:                 # cranks do nothing for the other two
			_step(Game.STATS[k], str(now[k]), str(then[k]), then[k] - now[k], y + k * 11)
		if cat == "CRANKS":
			for k in 2:
				var a := roundi(Game.GEAR[Game.kind(cat, Game.loadout[cat])][k] * 100.0)
				var b := roundi(Game.GEAR[Game.kind(cat, i)][k] * 100.0)
				_step(["ROLLING HILLS", "STEEP HILLS"][k], "%+d%%" % a, "%+d%%" % b, b - a, y + 22 + k * 11)

	func _step(what: String, from: String, to: String, better: int, y: float) -> void:
		txt(what, 332, y, PixelUI.INK if better else PixelUI.DIM, 1, 0)
		txt(to, 462, y, PixelUI.DIM if better == 0 else Color("a8ff48") if better > 0 else Color("ff6a5a"), 1, 2)
		if better: txt(from + " >", 462 - width(to, 1) - 6, y, PixelUI.DIM, 1, 2)

	## All of it, turning in the middle of the screen.
	func _show(W: float, H: float) -> void:
		var grow := smoothstep(0.0, 1.0, menu.show_t)
		draw_rect(Rect2(0, 24, W, H - 62), Color(0.03, 0.01, 0.06, 0.72 * grow))
		var half := (Vector2(150, 95) * grow).round()
		var box := Rect2(Vector2(W, H) / 2 - half, half * 2)
		panel(box, Color(0.07, 0.03, 0.14, 0.97))
		if grow < 1.0: return
		live = menu.showing
		spot(Rect2(0, 0, W, H), menu._close, false)
		draw_rect(Rect2(box.position + Vector2(0, 1), Vector2(box.size.x, 13)), Color(1.0, 0.23, 0.6, 0.35))
		txt({Menu.BIKE: "THE BIKE", Menu.WHO: Riders.of(Game.rider).name, Menu.FITS: "THE FIT"}.get(menu.section, ""), W / 2, box.position.y + 4, PixelUI.INK, 1, 1)
		var glass := Rect2(box.position + Vector2(4, 16), Vector2(GearView.WIDE) / 2)
		draw_rect(glass, Color(0.13, 0.08, 0.22))
		for k in 5: draw_rect(Rect2(glass.position.x, glass.end.y - 40 + k * 8, glass.size.x, 8), Color(1.0, 0.23, 0.6, 0.03 + k * 0.03))
		draw_texture_rect(menu.turntable.get_texture(), glass, false)

	## A piece of the cloth it is made of, or a small drawing of the bike part.
	func _scrap(cat: String, i: int, r: Rect2) -> void:
		var part: bool = cat in Menu.CATS[Menu.BIKE]
		var key: String = Game.PARTS[cat][i][1]
		var id: String = key.get_slice("#", 0) if cat == "CHAIN" or cat == "GRIPS" and key != "stock" else ("ring_" if cat == "CRANKS" else "icon_") + key if part else Game.cloth(cat, i)
		if not _scraps.has(id): _scraps[id] = load("res://assets/textures/%s.png" % id)      # keep them, or they are gone again before the frame is drawn
		var tex: Texture2D = _scraps[id]
		if part:
			draw_rect(r, Color(0.05, 0.02, 0.10))
			if cat == "CHAIN":                                    # two lengths of it
				for k in 2: draw_texture_rect_region(tex, Rect2(r.position + Vector2(0, 1 + k * 8), Vector2(24, 6)), Rect2(k * 4, 0, 32, 8), Color(key.get_slice("#", 1)))
				return
			if cat == "GRIPS" and key != "stock":                         # a hand's width of it
				var some := tex.get_size() * (1.0 if key.begins_with("swirl") else 0.75)
				draw_texture_rect_region(tex, r, Rect2(0, 0, some.x, some.x * 2.0 / 3.0), Color(key.get_slice("#", 1)) if "#" in key else Color.WHITE)
				return
			draw_texture_rect(tex, Rect2(r.position + Vector2(4, 0), Vector2(16, 16)) if cat == "CRANKS" else r, false)
			return
		if cat == "BOTTOM":
			draw_texture_rect_region(tex, r, Rect2(16, 50, 63, 42))         # the right leg, with the seam on the outside
			return
		if tex.get_size() == Vector2(64, 128):                               # a low shoe: its side, toe up
			draw_texture_rect_region(tex, r, Rect2(9, 8, 40, 54))
			return
		if cat in ["GLOVES", "SOCKS"]:                                       # the back of the hand and the fingers, or from the cuff down
			draw_texture_rect_region(tex, r, Rect2(1, 14, 38, 27) if cat == "GLOVES" else Rect2(0, 0, 64, 43))
			return
		var show := Vector2(tex.get_size()) * (Vector2(0.72, 0.72) if cat == "BAG" else Vector2(0.45, 0.9))      # the middle: not the lid and hem of a bag, nor the back of a shirt
		draw_rect(r, Color(0.05, 0.02, 0.10))
		draw_texture_rect_region(tex, r, Rect2((Vector2(tex.get_size()) - show) / 2, show))

	func _tabs(W: float, pad: bool) -> void:
		draw_rect(Rect2(0, 0, W, 24), Color(0.05, 0.02, 0.10, 0.85))
		var x := (W - 12.0 * "".join(Menu.TABS).length() - 24.0 * (Menu.TABS.size() - 1)) / 2      # words of any length, the same gap between them
		for i in Menu.TABS.size():
			var on: bool = i == menu.section
			var wide: float = 12.0 * Menu.TABS[i].length()
			if not on: spot(Rect2(x - 8, 0, wide + 16, 24), menu._pan.bind(i - menu.section))
			if on:
				var line: Rect2 = _slide("tab", Rect2(x - 5, 21, wide + 10, 3))
				draw_rect(Rect2(line.position.round(), line.size.round()), PixelUI.HOT)
			txt(Menu.TABS[i], x + wide / 2, 4, PixelUI.YEL if on else PixelUI.DIM, 2, 1, "loud")
			x += wide + 24
		var nudge := 1.0 if fmod(menu.t, 0.8) < 0.4 else 0.0
		spot(Rect2(2, 0, 36, 24), menu._pan.bind(-1))
		spot(Rect2(W - 38, 0, 36, 24), menu._pan.bind(1))
		txt(buttons("{LB}" if pad else "[Q]"), 20 - nudge, 5, PixelUI.CYAN, 2, 1)
		txt(buttons("{RB}" if pad else "[E]"), W - 20 + nudge, 5, PixelUI.CYAN, 2, 1)

	func _row(i: int, y: float, name_: String, value: String, turns := true) -> void:
		var on: bool = i == menu.row
		if on: _bar("row", Rect2(8, y - 4, 176, 14))
		spot(Rect2(8, y - 4, 176, 14), menu._touch.bind(i))
		txt(name_, 14, y, PixelUI.YEL if on else PixelUI.DIM, 1, 0)
		txt(value, 178, y, PixelUI.YEL if on else PixelUI.INK, 1, 2)
		if on and turns:
			var nudge := 1.0 if fmod(menu.t, 0.8) < 0.4 else 0.0
			spot(Rect2(158 - width(value), y - 4, 16, 14), menu._swap.bind(-1))
			spot(Rect2(179, y - 4, 13, 14), menu._swap.bind(1))
			txt("<", 170 - width(value) - nudge, y, PixelUI.CYAN, 1, 2)
			txt(">", 183 + nudge, y, PixelUI.CYAN)

	func _star(c: Vector2, r: float) -> void:
		var p := PackedVector2Array()
		for i in 10: p.append(c + Vector2(0, -r * (1.0 if i % 2 == 0 else 0.45)).rotated(TAU * i / 10 + 0.35 * sin(menu.t * 2.6)))
		draw_colored_polygon(p, PixelUI.YEL)

	func _races(pad: bool) -> void:
		var info: Variant = CityMap.info(Game.level)
		var all := Menu.courses()
		var career: bool = Save.slot > 0
		var tall := all.size() / 2                                       # two columns, read down
		var step := minf(12.0, (126.0 if career else 120.0) / tall)
		panel(Rect2(8, 28, 176, step * tall + 6))
		for i in all.size():
			var x := 8 + (i / tall) * 91
			var y := 34 + (i % tall) * step
			var bar := Rect2(x, y - 3, 91 if i < tall else 85, step)
			if i == menu.row: _bar("city", bar)
			else: spot(bar, menu._touch.bind(i))
			if all[i] is String: _heading(all[i], bar)
			else: _city(all[i], bar, not career or Menu.can_ride(all[i]))
		var top := 35 + step * tall if career else 38 + step * tall
		panel(Rect2(8, top, 176, 71), Color(0.05, 0.02, 0.10, 0.78), PixelUI.CYAN)
		if menu.cup() != "": _cup(menu.cup(), top)
		else:
			var land := CityMap.terrain(Game.level)
			txt(info.PLACE, 14, top + 3, PixelUI.CYAN, 1, 0)
			txt(land, 178, top + 3, GROUND[land], 1, 2)
			_ground(land, Vector2(169 - width(land, 1), top + 7))
			for i in info.FLAVOR.size(): txt(info.FLAVOR[i], 14, top + 12 + i * 9, PixelUI.INK, 1, 0)
			var shut: bool = career and not Menu.can_ride(all[menu.row])
			if shut: _locked(Cup.of(CityMap.LEVELS[Game.level]), top + 49)
			else: txt(info.FACTS, 14, top + 49, PixelUI.YEL)
		spot(Rect2(8, top + 58, 176, 13), menu._to_difficulty)
		txt("DIFFICULTY", 14, top + 60, PixelUI.DIM, 1, 0)
		txt(Game.DIFFICULTY[Game.difficulty][0], 178, top + 60, PixelUI.YEL, 1, 2)
		tape(info.NAME if menu.cup() == "" else Cup.ALL[menu.cup()].FULL, Vector2(294, 48), 3.0, -0.045, _slap(), 196)
		if not Menu.can_ride(all[menu.row]): return
		var banner := Rect2(296, 203, 176, 28)
		draw_rect(banner, PixelUI.HOT)
		for k in 9:                                                      # hazard stripes, on the move
			var from := banner.position.x - 28 + fmod(menu.t * 14.0, 24.0) + k * 24
			var stripe := PackedVector2Array()
			for q in [Vector2(from + 28, 203), Vector2(from + 40, 203), Vector2(from + 12, 231), Vector2(from, 231)]: stripe.append(q)
			for part in Geometry2D.intersect_polygons(stripe, PackedVector2Array([banner.position, Vector2(banner.end.x, 203), banner.end, Vector2(296, 231)])):
				if not Geometry2D.triangulate_polygon(part).is_empty(): draw_colored_polygon(part, Color("d81f80"))
		spot(banner, menu._race)
		if fmod(menu.t, 1.0) < 0.7:
			var key := buttons("{A}" if pad else "[ENTER]")
			var words := " TO RACE"
			var wide := width(key, 2) + width(words, 2, "loud")
			var x := banner.get_center().x - wide / 2                # 9: from the top of the line to the middle of the letters
			txt(key, x, banner.get_center().y - 9, PixelUI.YEL, 2)
			txt(words, x + wide, banner.get_center().y - 9, PixelUI.YEL, 2, 2, "loud")

	## A city in the list. The star is where you are going, a diamond the best you have done there.
	func _city(level: int, bar: Rect2, can: bool) -> void:
		var name_: String = CityMap.info(level).NAME
		var mid := bar.get_center().y
		var narrow := bar.size.x < 91
		var ink := PixelUI.YEL if level == Game.level else PixelUI.INK if can else Color(PixelUI.DIM, 0.6)
		big(name_, Vector2(bar.position.x + 13, mid + 1), minf(bar.size.y / 12.0, (57.0 if narrow else 60.0) / big_width(name_, 1.0, "name")), ink, 0, "name")
		var at := Vector2(bar.position.x + 7, mid)
		if level == Game.level: _star(at, 4.5)
		elif Save.trophy(level) > 0: _gem(at, 3.0, Trophy.METAL[Save.trophy(level)])
		if can: _ground(CityMap.terrain(level), Vector2(bar.end.x - (7 if narrow else 10), mid))

	func _gem(at: Vector2, r: float, c: Color) -> void:
		draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)]), c)

	## A cup in the list, above its cities: how far you are in it, the medal you have, or a padlock.
	func _heading(id: String, bar: Rect2) -> void:
		var can := Cup.is_open(id)
		var c := Color(Cup.ALL[id].COLORS[0])
		if id != menu.cup(): draw_rect(Rect2(bar.position + Vector2(1, 0), bar.size - Vector2(2, 1)), Color(c, 0.30 if can else 0.10))
		big(Cup.ALL[id].NAME, Vector2(bar.position.x + 3, bar.get_center().y), minf(0.9, 75.0 / big_width(Cup.ALL[id].NAME, 1.0, "small")), PixelUI.INK.lerp(c, 0.25) if can else PixelUI.DIM, 0, "small")
		var at := Vector2(bar.end.x - 9, bar.get_center().y)
		if not can: _padlock(at)
		elif Cup.started(id): big("%d/%d" % [Cup.done(id), Cup.RACES], at + Vector2(6, 0), 0.75, PixelUI.INK, 2, "small")
		elif Cup.medal(id) > 0:
			draw_circle(at, 3.4, Trophy.METAL[Cup.medal(id)])
			draw_circle(at, 1.6, Trophy.METAL[Cup.medal(id)].darkened(0.35))

	func _padlock(at: Vector2) -> void:
		draw_arc(at + Vector2(0, -0.6), 1.9, PI, TAU, 8, PixelUI.DIM, 1.0)
		draw_rect(Rect2(at + Vector2(-2.6, -0.6), Vector2(5.2, 3.8)), PixelUI.DIM)

	func _locked(id: String, y: float) -> void:
		var jolt := maxf(menu.short, 0.0)
		txt(Cup.key_to(id), 14 + sin(jolt * 60.0) * 4.0 * jolt, y, PixelUI.HOT)

	## The cup on the picked row: your place in every race so far, where the next one is and how many tries you have left.
	func _cup(id: String, top: float) -> void:
		var can := Cup.is_open(id)
		txt(Cup.ALL[id].REGION, 14, top + 3, PixelUI.CYAN)
		if Cup.medal(id) > 0: txt(["", "GOLD", "SILVER", "BRONZE"][Cup.medal(id)], 178, top + 3, Trophy.METAL[Cup.medal(id)], 1, 2)
		if not Cup.started(id):
			txt("SIX RACES, THE SAME NINE RIVALS.", 14, top + 15)
			txt("THE TOP THREE SCORE %d, %d AND %d." % Cup.POINTS, 14, top + 25)
			if can: txt("PAYS %s / %s / %s ON TOP." % Cup.PURSE.map(Shop.cash), 14, top + 35, PixelUI.YEL)
		else:
			var n := Cup.done(id)
			for k in Cup.RACES:
				var box := Rect2(14 + k * 27.6, top + 15, 25, 13)
				var at := Cup.place(id, k)
				draw_rect(box, Color(Trophy.METAL[at] if at in [1, 2, 3] else PixelUI.DIM, 0.85 if at in [1, 2, 3] else 0.30 if at > 0 else 0.12))
				if k == n: draw_rect(box, PixelUI.YEL, false, 1.0)
				if at > 0: big(Cup.TH[at], box.get_center(), 1.0, Color("1c1226") if at in [1, 2, 3] else PixelUI.INK, 1, "small", 0.0, at > 3)
			txt("NEXT: %s" % CityMap.info(CityMap.LEVELS.find(Cup.city(id))).NAME if n < Cup.RACES else "ALL SIX RACED. TIME FOR THE MEDALS.", 14, top + 33)
			txt("%d CONTINUE%s LEFT" % [Cup.continues(id), "" if Cup.continues(id) == 1 else "S"], 14, top + 45, PixelUI.YEL if Cup.continues(id) > 0 else PixelUI.HOT)
			if n > 0: txt("%d POINT%s" % [Cup.points(id), "" if Cup.points(id) == 1 else "S"], 178, top + 45, PixelUI.CYAN, 1, 2)
		if not can: _locked(id, top + 45)

	const GROUND := {"FLAT": PixelUI.CYAN, "ROLLING": PixelUI.YEL, "HILLY": PixelUI.HOT}

	## What the riding is like, as a little profile 9 wide, centred on c.
	func _ground(land: String, c: Vector2) -> void:
		var line := PackedVector2Array()
		match land:
			"FLAT": line = [Vector2(-4.5, 1), Vector2(4.5, 1)]
			"ROLLING": for k in 19: line.append(Vector2(k * 0.5 - 4.5, 0.5 + 1.8 * sin(k * TAU / 12.0)))
			"HILLY": line = [Vector2(-4.5, 3), Vector2(-1.5, -3), Vector2(0.5, 1), Vector2(2.0, -1), Vector2(4.5, 3)]
		for k in line.size(): line[k] += c
		draw_polyline(line, GROUND[land], 1.2)

	## Everybody there is, and who the one in front of the chart is. Grows with assets/characters.json by itself.
	func _riders() -> void:
		var n := Riders.all.size()
		var show := mini(n, Menu.ROSTER)
		var top := clampi(menu.row - 3, 0, n - show)
		panel(Rect2(8, 30, 176, show * 14 + 6))
		for k in range(top, top + show):
			var y := 37 + (k - top) * 14
			var on: bool = k == menu.row
			if on: _bar("who", Rect2(8, y - 4, 176, 14))
			spot(Rect2(8, y - 4, 176, 14), menu._touch.bind(k))
			txt(Riders.all[k].name, 14, y, PixelUI.YEL if on else PixelUI.INK)
		if n > show:
			draw_rect(Rect2(180, 33, 2, show * 14), Color(0.35, 0.28, 0.45, 0.5))
			draw_rect(Rect2(180, 33 + show * 14.0 * top / n, 2, show * 14.0 * show / n), PixelUI.HOT)
		var it: Dictionary = Riders.all[menu.row]
		var y := 30 + show * 14 + 10
		var lines: Array = fold(it.words, 27)
		panel(Rect2(8, y, 176, 42 + lines.size() * 9), Color(0.05, 0.02, 0.10, 0.78), PixelUI.CYAN)
		txt(it.from, 14, y + 6, PixelUI.CYAN, 1, 0)
		txt("%d  %s" % [it.age, Riders.feet(it.body)], 178, y + 6, PixelUI.CYAN, 1, 2)
		txt(it.job, 14, y + 18, PixelUI.YEL, 1, 0)
		draw_rect(Rect2(14, y + 29, 164, 1), PixelUI.DIM)
		for i in lines.size(): txt(lines[i], 14, y + 35 + i * 9, PixelUI.INK, 1, 0)
		var at := Vector2(246, 56)                                         # the sticker everybody knows
		var tilt := -0.07 + 0.25 * (1.0 - _slap())
		draw_set_transform(at, tilt, Vector2.ONE * lerpf(1.35, 1.0, _slap()))
		draw_rect(Rect2(-46.5, -22.5, 96, 48), Color(0.03, 0.01, 0.06, 0.6))
		draw_rect(Rect2(-48, -24, 96, 48), PixelUI.HOT)
		draw_rect(Rect2(-45, -7, 90, 27), Color("f8f2e4"))
		draw_set_transform(Vector2.ZERO)
		big("HELLO MY NAME IS", at + Vector2(0, -15.5).rotated(tilt), 1.1, Color("f8f2e4"), 1, "loud", tilt, false)
		var first := String(it.name).get_slice(" ", 0)
		big(first, at + Vector2(0, 6.5).rotated(tilt), minf(2.7, 2.7 * 82.0 / big_width(first, 2.7, "name")), Color("1c1226"), 1, "name", tilt, false)

	## As many words as fit, then the next line.
	static func fold(words: String, room: int) -> Array:
		var lines := [""]
		for word in words.split(" "):
			if lines[-1].length() + word.length() + 1 > room and lines[-1] != "": lines.append("")
			lines[-1] += word if lines[-1] == "" else " " + word
		return lines

	func _parts(W: float) -> void:
		var cats: Array = Menu.CATS[menu.section]
		var fit := menu.fit()
		var end := 37 + cats.size() * 14                                # of the parts: under them the types there are, then RESET
		panel(Rect2(8, 30, 176, cats.size() * 14 + 32))
		for i in cats.size(): _row(i, 37 + i * 14, cats[i], Game.on_row(cats[i], fit))
		draw_rect(Rect2(14, end + 9, 164, 1), Color(0.35, 0.28, 0.45))
		_row(cats.size(), end + 14, "RESET", "ALL ORIGINAL" if menu.stock() else ("SURE?" if menu.sure else "TO DEFAULT"), false)
		var cat: String = menu.cat()
		if cat != "RESET":
			var kinds := Game.kinds(cat)
			var at := kinds.find(Game.kind(cat, fit[cat]))
			for i in kinds.size():
				spot(Rect2(13 + i * 12, end - 3, 11, 10), menu._swap.bind(i - at))
				draw_rect(Rect2(14 + i * 12, end, 9, 4), PixelUI.YEL if i == at else Color(0.35, 0.28, 0.45))
			txt("%d/%d" % [at + 1, kinds.size()], 178, end - 2, PixelUI.DIM, 1, 2)
		if menu.section == Menu.BIKE:
			var s: Array = Game.stats(fit)
			panel(Rect2(8, 149, 176, 58), Color(0.05, 0.02, 0.10, 0.78), PixelUI.CYAN)
			for i in 4:
				txt(Game.STATS[i], 14, 155 + i * 13, PixelUI.INK, 1, 0)
				meter(Rect2(84, 157 + i * 13, 94, 5), _slide("stat%d" % i, s[i] / 12.0), PixelUI.CYAN, 12)
		draw_rect(Rect2(0, 209, W, 14), Color(0.05, 0.02, 0.10, 0.6))
		if menu.trial.has(cat):
			var cost := Shop.price(cat, fit[cat])
			var tag := "%s  %s" % [Game.PARTS[cat][fit[cat]][0], Shop.cash(cost)]
			if width(tag, 1) + width(Game.option(cat, fit)[3], 1) > W - 36: tag = Shop.cash(cost)      # no room for the name
			txt(tag, W - 12, 213, PixelUI.YEL if cost <= Save.mine.money else PixelUI.HOT, 1, 2)
		txt(Game.option(cat, fit)[3] if cat != "RESET" else ("THE BIKE YOU STARTED WITH, PART FOR PART." if menu.section == Menu.BIKE else "THE CLOTHES YOU CAME IN. WHO YOU ARE STAYS."), 12, 213, PixelUI.INK, 1, 0)


## What is on the laptop: the settings, or the key list. Drawn at its own resolution and shown on the lid.
class Laptop_ extends PixelUI:
	const LABELS := {"ANNOUNCER": "ANNOUNCER VOICE", "OPPONENTS": "OPPONENT VOICES", "DRIVERS": "DRIVER VOICES", "AMBIENT": "AMBIENT SOUNDS", "SUBTITLES": "SUBTITLES", "BLOOD": "BLOOD", "AERO": "AERO TUCK", "MUSIC": "MUSIC", "DIFFICULTY": "DIFFICULTY", "SOUND TEST": "SOUND TEST", "BACK": "BACK TO OPTIONS"}
	const NOTES := {"ANNOUNCER": "THE GUY WHO THINKS THIS IS AN ARCADE.", "OPPONENTS": "NINE PEOPLE WITH OPINIONS ABOUT YOU.", "DRIVERS": "DRIVERS, AND ANYONE ON THE SIDEWALK.",
		"AMBIENT": "TRAFFIC, TIRES, WIND, U-LOCKS, BEEPS.", "MUSIC": "38 SONGS. NO REFUNDS.", "SUBTITLES": "WHAT EVERYBODY JUST YELLED, IN WRITING.", "BLOOD": "A FEW DROPS WHEN SOMEBODY EATS IT.", "AERO": "HOLD THE BUTTON, OR PRESS IT ON AND OFF.", "BACK": "THAT WILL DO.",
		"SOUND": "TURN IT UP. TURN THEM DOWN.", "GAME": "HOW MUCH DO YOU WANT THIS TO HURT?", "CONTROLS": "YOUR HANDS, YOUR RULES.", "STATS": "SOMEBODY HAS BEEN KEEPING COUNT.", "ENDING": "THE NEIGHBORS REMEMBER IT DIFFERENTLY."}
	const INSIDE := {"SOUND": "VOLUMES, SUBTITLES, SOUND TEST", "GAME": "DIFFICULTY, AERO TUCK, BLOOD", "CONTROLS": "KEYBOARD AND CONTROLLER", "STATS": "EVERY MILE AND EVERY BUS", "ENDING": "THE PARTY, AND WHO MADE THIS"}      # what each window has in it
	const ICONS := {"SOUND": ["     X      ", "    XX   X  ", "   XXX    X ", "XXXXXX  X X ", "XXXXXX  X  X", "XXXXXX  X  X", "XXXXXX  X  X", "XXXXXX  X X ", "   XXX    X ", "    XX   X  ", "     X      "],
		"GAME": ["            ", "  XX    XX  ", " XXXXXXXXXX ", " XX XXXX XX ", "XX   XX XX X", "XXX XXXX XXX", "XXXXXXXXXXXX", "XXXX    XXXX", "XXX      XXX", "XX        XX", "            "],
		"CONTROLS": ["XXXXXXXXXXXX", "X          X", "X XX XX XX X", "X XX XX XX X", "X          X", "X XX XX XX X", "X XX XX XX X", "X          X", "X  XXXXXX  X", "X          X", "XXXXXXXXXXXX"],
		"STATS": ["         XX ", "         XX ", "         XX ", "     XX  XX ", "     XX  XX ", "     XX  XX ", " XX  XX  XX ", " XX  XX  XX ", " XX  XX  XX ", "            ", "XXXXXXXXXXXX"],
		"ENDING": ["XXXXXXXXXXXX", "X          X", "X  XX  XX  X", "X  XX  XX  X", "X          X", "X XX    XX X", "X  XXXXXX  X", "X          X", "XXXXXXXXXXXX", "X          X", "XXXXXXXXXXXX"]}
	const SLIDER := 142                                       # where the bars begin
	var menu: Menu
	var _down := 0.0                                          # how far STATS is scrolled

	func _process(_dt: float) -> void:
		if menu.section == Menu.OPTIONS or menu.t < 0.5: queue_redraw()      # nobody is looking

	func _aimed() -> Vector2:
		return menu.on_glass(size)

	func _draw() -> void:
		fresh()
		live = menu.leave < 0
		var W := size.x
		var H := size.y
		var pad := Game.has_pad()
		draw_rect(Rect2(0, 0, W, H), Color("1c1030"))
		for i in 7: draw_rect(Rect2(0, H - 8 * (7 - i) - 14, W, 8), Color(1.0, 0.23, 0.6, 0.02 + i * 0.022))       # wallpaper: a sunset, naturally
		var remap := menu.page == "controls"
		if remap: _controls(W, H, pad)
		elif menu.folder == "": _desktop(W, H, pad)
		elif menu.folder == "STATS": _stats(W, H, pad)
		else: _options(W, H, pad)
		draw_rect(Rect2(0, 0, W, 13), PixelUI.HOT)
		txt("%s.EXE" % ("CONTROLS" if remap else (menu.folder if menu.folder != "" else "OPTIONS")) + (" - ARCADE" if menu.folder == "STATS" and Save.arcade else ""), 5, 3, PixelUI.INK)
		for i in 3: draw_rect(Rect2(W - 12 - i * 10, 3, 7, 7), Color("1c1030"))
		txt("X", W - 11, 3, PixelUI.INK)
		if remap or menu.folder != "": spot(Rect2(W - 14, 1, 11, 11), menu._close)
		var crack := Color(0.75, 0.80, 0.95, 0.55)                                                                    # dropped once, in the corner
		var c := Vector2(W - 3, 27)
		for p in [[Vector2(-13, -9), Vector2(-20, -27)], [Vector2(-9, 7), Vector2(-14, 24), Vector2(-9, 44)], [Vector2(-4, 14), Vector2(3, 30)], [Vector2(-10, -1), Vector2(-26, 2)]]:
			var from := c
			for q in p:
				draw_line(from, c + q, crack, 1.0)
				from = c + q
		draw_rect(Rect2(W - 32, 13, 1, H), Color(0.2, 1.0, 0.9, 0.28))                                          # and one column that never came back
		plain = false

	func _slider(x: float, y: float, v: int, on: bool) -> void:
		for i in Game.LOUDEST:
			var h := 2 + i * 0.7
			draw_rect(Rect2(x + i * 8, y + 8 - roundf(h), 6, roundf(h)), (PixelUI.YEL if on else PixelUI.CYAN) if i < v else Color(0.35, 0.28, 0.45))

	## The strip along the bottom: what it is about, and what to press.
	func _foot(W: float, H: float, words: String, col: Color, press: String) -> void:
		draw_rect(Rect2(0, H - 26, W, 26), Color(0.03, 0.01, 0.06, 0.85))
		txt(words, W / 2, H - 21, col, 1, 1)
		txt(buttons(press), W / 2, H - 10, PixelUI.DIM, 1, 1)

	## What the laptop opens on: an icon for every window.
	func _desktop(W: float, H: float, pad: bool) -> void:
		var row: int = menu.row if menu.section == Menu.OPTIONS else menu._rows[Menu.OPTIONS]
		var all: Array = menu.settings() if menu.section == Menu.OPTIONS else Menu.desktop()
		var high := 34 if all.size() < 5 else 27                  # a fifth one, and they move up
		for i in all.size():
			var on: bool = i == row
			var y := 16 + i * high
			if on: draw_rect(Rect2(6, y, W - 44, high - 1), Color(1.0, 0.23, 0.6, 0.45))
			spot(Rect2(6, y, W - 44, high - 1), menu._touch.bind(i))
			var c := PixelUI.YEL if on else PixelUI.CYAN
			for pass_ in 2:
				for r in 11:
					for x in 12:
						if ICONS[all[i]][r][x] == "X": draw_rect(Rect2(16 + x * 2 + (1 - pass_), y + (5 if high > 30 else 2) + r * 2 + (1 - pass_), 2, 2), Color("0a0412") if pass_ == 0 else c)
			txt(all[i], 54, y + (3 if high > 30 else 1), PixelUI.YEL if on else PixelUI.INK, 2)
			txt(INSIDE[all[i]], 54, y + (21 if high > 30 else 17), PixelUI.INK if on else PixelUI.DIM)
		_foot(W, H, NOTES[all[row]], PixelUI.INK, "{A} OPENS IT" if pad else "[ENTER] OPENS IT")

	## One window of settings.
	func _options(W: float, H: float, pad: bool) -> void:
		var row: int = menu.row
		var all: Array = menu.settings()
		var y := 6
		for i in all.size():
			var id: String = all[i]
			var on: bool = i == row
			y += 14 if i > 0 and id in Game.BUSES else 18             # what is not a volume stands a little apart
			if on: draw_rect(Rect2(6, y - 4, W - 44, 14), Color(1.0, 0.23, 0.6, 0.45))
			spot(Rect2(6, y - 4, W - 44, 14), menu._touch.bind(i))
			var c := PixelUI.YEL if on else PixelUI.INK
			txt(LABELS[id], 12, y, c)
			var value := ""
			if id in Game.BUSES:
				spot(Rect2(SLIDER - 8, y - 4, Game.LOUDEST * 8 + 14, 14), menu._grab.bind(i), false)
				_slider(SLIDER, y, Game.volumes[id], on)
				value = "OFF" if Game.volumes[id] == 0 else "%d%%" % (Game.volumes[id] * 100 / Game.LOUDEST)
				txt(value, 262, y, c, 1, 2)
				continue
			match id:
				"DIFFICULTY": value = Game.DIFFICULTY[Game.difficulty][0]
				"SUBTITLES": value = "ON" if Game.subtitles else "OFF"
				"BLOOD": value = "ON" if Game.blood else "OFF"
				"AERO": value = "TOGGLE" if Game.aero_toggle else "HOLD"
				"SOUND TEST":
					value = "%02d/%d" % [menu.track + 1, Game.SONGS.size()]
					spot(Rect2(176, y - 4, 50, 14), menu._play)
					if menu.testing:                                   # it dances
						for k in 5:
							var h := 2 + roundi(absf(sin(menu.t * (5.0 + k * 1.7) + k)) * 6)
							draw_rect(Rect2(262 - 25 + k * 5 + 4, y + 8 - h, 3, h), PixelUI.CYAN)
			txt(value, 202, y, c, 1, 1)
			if id == "SOUND TEST":
				spot(Rect2(146, y - 4, 30, 14), menu._turn.bind(i, -1))
				spot(Rect2(226, y - 4, 13 if menu.testing else 30, 14), menu._turn.bind(i, 1))
			elif id != "BACK":
				spot(Rect2(146, y - 4, 55, 14), menu._turn.bind(i, -1))
				spot(Rect2(201, y - 4, 55, 14), menu._turn.bind(i, 1))
			if on and id != "BACK":
				var nudge := 1.0 if fmod(menu.t, 0.8) < 0.4 else 0.0
				var wide := 20 if id == "SOUND TEST" else 0           # a short word, and room for the bars beside it
				txt("<", 152 + wide - nudge, y, PixelUI.CYAN)
				txt(">", 247 - wide + nudge, y, PixelUI.CYAN)
		var id: String = all[row]
		var change := "{D-PAD LEFT/RIGHT} CHANGES IT" if pad else "[A][D] CHANGES IT"
		if menu._heard_t > 0.0 and Game.subtitles: _foot(W, H, menu._heard, PixelUI.YEL, change)
		elif id == "SOUND TEST": _foot(W, H, "%s - %s" % [Game.SONGS[menu.track][2], Game.SONGS[menu.track][1]] if Game.volumes.MUSIC > 0 else "THE MUSIC IS TURNED OFF.", PixelUI.YEL if menu.testing else PixelUI.INK,
			("{D-PAD LEFT/RIGHT} NEXT SONG   {A} " if pad else "[A][D] NEXT SONG   [ENTER] ") + ("STOP" if menu.testing else "PLAY"))
		else: _foot(W, H, Game.DIFFICULTY[Game.difficulty][2] if id == "DIFFICULTY" else NOTES[id], PixelUI.INK, change if id != "BACK" else ("{A} GOES BACK" if pad else "[ENTER] GOES BACK"))

	## Everything that ever happened to you. More than fits: it scrolls with the row you are on.
	func _stats(W: float, H: float, pad: bool) -> void:
		var room := H - 13 - 26
		var at := []                                              # where every row is, all the way down
		var y := 0
		for f in menu.facts:
			if f[3] != "": y += 24 if y > 0 else 20
			at.append(y)
			y += 13
		at.append(y + 6)                                          # BACK
		var long: float = at[-1] + 16
		var want := 0.0 if menu.row == 0 else clampf(at[menu.row] - room / 2 + 6, 0.0, long - room)
		_down = want if absf(want - _down) < 1.0 else lerpf(_down, want, 0.3)
		for i in at.size():
			var on: bool = i == menu.row
			y = 13 + at[i] - roundi(_down)
			if y < -20 or y > H: continue
			var last: bool = i == menu.facts.size()
			if not last and menu.facts[i][3] != "":
				txt(menu.facts[i][3], 12, y - 13, PixelUI.CYAN)
				if Stats.old(Save.mine): txt(Stats.SINCE, 270, y - 13, PixelUI.DIM, 1, 2)
				draw_rect(Rect2(12, y - 3, 258, 1), Color(PixelUI.CYAN, 0.4))
			var bar := Rect2(6, y, W - 50, 13)
			if on: draw_rect(bar, Color(1.0, 0.23, 0.6, 0.45))
			var seen := bar.intersection(Rect2(0, 13, W, room))
			if seen.size.y > 4.0: spot(seen, menu._touch.bind(i))
			txt(LABELS.BACK if last else menu.facts[i][0], 12, y + 3, PixelUI.YEL if on else PixelUI.INK)
			if not last: txt(menu.facts[i][1], 270, y + 3, PixelUI.YEL if on else PixelUI.CYAN, 1, 2)
		var part := room * room / long
		draw_rect(Rect2(W - 40, 15, 3, room - 4), Color(0.35, 0.28, 0.45, 0.6))
		draw_rect(Rect2(W - 40, 15 + roundf((room - 4 - part) * _down / (long - room)), 3, roundf(part)), PixelUI.HOT)
		draw_rect(Rect2(0, H - 26, W, 26), Color("0a0412"))
		if menu.row == menu.facts.size(): _foot(W, H, NOTES.BACK, PixelUI.INK, "{A} GOES BACK" if pad else "[ENTER] GOES BACK")
		else: _foot(W, H, menu.facts[menu.row][2], PixelUI.INK, "{D-PAD UP/DOWN} SCROLL   {D-PAD LEFT/RIGHT} SKIP" if pad else "[W][S] SCROLL   [A][D] SKIP")

	func _controls(W: float, H: float, pad: bool) -> void:
		txt("KEYBOARD", 119, 18, PixelUI.CYAN)
		txt("CONTROLLER", 222, 18, PixelUI.CYAN)
		var names: Array = Game.ACTIONS.keys()
		for i in names.size() + 2:
			var on: bool = i == menu.crow
			var y := 31 + i * 14
			if on: draw_rect(Rect2(4, y - 4, W - 40, 14), Color(1.0, 0.23, 0.6, 0.45))
			spot(Rect2(4, y - 4, W - 40, 14), menu._key_row.bind(i))
			var c := PixelUI.YEL if on else PixelUI.INK
			if i >= names.size():
				txt("RESET TO DEFAULTS" if i == names.size() else "BACK TO OPTIONS", 8, y, c)
				continue
			txt(Game.ACTIONS[names[i]][0], 8, y, c)
			if menu.waiting > 0.0 and on:
				txt("PRESS A KEY OR BUTTON... %d" % ceili(menu.waiting), 119, y, PixelUI.YEL if fmod(menu.t, 0.4) < 0.25 else PixelUI.INK)
				continue
			for dev in ["key", "pad"]:
				var x := 119 if dev == "key" else 222
				var room := 17 if dev == "key" else 27                     # letters
				var ids: Array = Game.binds[names[i]][dev]
				var first: String = Game.sign_of(ids[0]).left(room)
				txt(first, x, y, c)
				var spare := ""
				for id in ids.slice(1):
					var more := " / " + Game.sign_of(id)
					if width(first + spare + more) <= room * 6: spare += more
				if spare != "": txt(spare.substr(1), x + width(first) + 7, y, PixelUI.DIM)
		if menu.note != "": txt(menu.note, W / 2, H - 27, PixelUI.CYAN, 1, 1)
		var esc := "" if menu.waiting <= 0.0 or names[menu.crow] == "pause" else buttons("[ESC] CANCELS")
		if menu.waiting > 0.0: txt(esc, W / 2, H - 12, PixelUI.DIM, 1, 1)
		else: prompts([["{A} CHANGE" if pad else "[ENTER] CHANGE", menu._accept_key], ["{B} BACK" if pad else "[ESC] BACK", menu._close]], H - 12, PixelUI.DIM)


func _ready() -> void:
	wallet = Save.mine.get("money", 0) if Save.slot > 0 else 0
	_next_up()
	CityMap.load_level(Game.level)
	CityMap.hilly = false                                   # the workshop is built like a street, but its floor is level in every city
	add_child(Psx.environment(CityMap.level.MOOD))
	var key := Psx.sun()
	key.rotation = Vector3(-0.6, 0.45, 0)
	add_child(key)
	_build_room()
	_build_globe()
	_show_trophies()
	bike.position = STAND + Vector3(0, 0.42, 0)
	bike.rotation.y = -PI / 2                               # drivetrain side to the camera
	add_child(bike)
	bike.setup(Game.loadout)
	rig.position = CHART
	rig.rotation.y = PI
	add_child(rig)
	_dress()
	row = here()
	_rows[RACES] = row
	_show_medals()
	_rows[WHO] = maxi(Riders.ids().find(Game.rider), 0)
	_build_laptop()
	add_child(window)
	add_child(turntable)
	_voice.finished.connect(func() -> void: _heard_t = minf(_heard_t, 0.6))
	add_child(_voice)
	add_child(_shout)
	add_child(cam)
	cam.near = 0.08
	cam.fov = 60.0
	cam.make_current()
	ui = Panel_.new()
	ui.menu = self
	var layer := CanvasLayer.new()
	layer.add_child(ui)
	add_child(layer)
	if page == "title": _welcome()


func _build_room() -> void:
	var room := City.new()                                  # reuse the batcher for a little workshop
	add_child(room)
	room.rng.seed = 4
	room._slab(Rect2(-8, -3.2, 20, 8.2), 0.0, "sidewalk", 2.0, 2.0)
	room._wall(Vector3(-8, 0, -3.2), Vector3(12, 0, -3.2), 4.2, "workshop", Vector2(4.2, 4.2), 1.0)
	room._wall(Vector3(-8, 0, 5), Vector3(-8, 0, -3.2), 4.2, "f_metal", Vector2(4, 4), 1.0)
	room._wall(Vector3(12.02, 0, -3.2), Vector3(12.02, 0, 5), 4.2, "workshop", Vector2(4.2, 4.2), 1.0)
	room._wall(Vector3(12, 0, -3.2), Vector3(12, 0, 5), 4.2, "mural_1", Vector2(8.2, 4.2), 1.0)
	room._wall(Vector3(12, 0, 5), Vector3(-8, 0, 5), 4.2, "workshop", Vector2(4.2, 4.2), 1.0)
	room.prop("Dumpster", Vector3(-7.0, 0, -2.2))
	room.prop("Trash", Vector3(6.25, 0, -2.9))
	room._flush()
	_hang("pegboard", Vector3(0.2, 2.0, -3.17), Vector2(3.0, 1.5))
	_hang("routemap", Vector3(-5.35, 1.95, -3.17), Vector2(0.95, 0.95), 0.06)
	_hang("routemap", Vector3(-3.35, 1.75, -3.17), Vector2(0.6, 0.6), -0.1)
	_hang("shirt_polo", Vector3(4.40, 2.2, -3.17), Vector2(1.3, 0.8), 0.04)
	_hang("heights", Vector3(CHART.x, 1.275, -3.165), Vector2(1.15, 2.55))
	_hang("poster_a", BED + Vector3(-0.62, 1.85, -1.09), Vector2(0.60, 0.90), 0.05)
	_hang("poster_b", BED + Vector3(0.12, 1.98, -1.09), Vector2(0.60, 0.90), -0.03)
	_hang("shirt_c", BED + Vector3(0.95, 1.80, -1.09), Vector2(0.62, 0.46), 0.08)
	_hang("bedsheet", Vector3(7.62, 2.5, -3.17), Vector2(2.1, 0.7), 0.02)
	_hang("cut_tag", Vector3(-2.2, 3.12, -3.17), Vector2(1.75, 0.66), 0.05)
	_hang("manifest", Vector3(-3.92, 1.92, -3.17), Vector2(0.33, 0.44), -0.05)
	_hang("rug", RIDER + Vector3(0, 0.02, 0.1), Vector2(2.2, 2.2), 0.1, true)
	for k in [["Desk", DESK, 0.0], ["DeskClutter", DESK + Vector3(0, 0.782, 0), 0.0], ["DeskLamp", DESK + Vector3(0.72, 0.78, -0.25), PI], ["BikeStand", STAND, -PI / 2], ["Bench", Vector3(0.2, 0, -2.85), 0.0], ["Rail", RIDER + Vector3(1.0, 0, -1.2), -0.12],
			["Bed", BED, 0.0], ["Duvet", BED, 0.0], ["Pillows", BED, 0.0], ["BedMess", BED, 0.0], ["Laptop", LAPTOP, 0.0], ["Nightstand", BED + Vector3(1.22, 0, -0.80), -0.1], ["Lights", BED + Vector3(0, 2.62, -1.08), 0.0],
			["Shelf", SHELF, 0.0], ["Pedicab", Vector3(7.35, 0, -1.95), 0.22], ["Tires", Vector3(2.12, 0, -2.72), 0.0], ["Pump", Vector3(1.40, 0, -2.75), 0.3], ["Crate", Vector3(-1.02, 0, -2.86), 0.25], ["Wheels", Vector3(5.73, 2.32, -3.10), 0.0],
			["SpokeCards", Vector3(2.10, 1.75, -3.16), 0.0], ["Flyers", Vector3(-4.75, 2.55, -3.16), 0.0], ["Radio", DESK + Vector3(0.24, 0.782, 0.24), 0.5]]:
		var p := Psx.part("garage", k[0])
		p.position = k[1]
		p.rotation.y = k[2]
		add_child(p)
	for k in [[STAND, Vector2(2.2, 1.0)], [DESK, Vector2(2.2, 1.3)], [BED, Vector2(2.5, 2.7)], [Vector3(7.35, 0, -1.95), Vector2(1.7, 2.7)], [SHELF, Vector2(2.2, 0.6)]]:
		var b := Psx.blob(k[1])
		b.position += k[0]
		add_child(b)
	shade = Psx.blob(Vector2(0.9, 0.8))                     # goes wherever the rider does
	add_child(shade)


## The laptop shows a real little screen: a viewport drawn at DESKTOP size, on a quad in the lid.
func _build_laptop() -> void:
	kat = Psx.part("garage", "Kat")
	kat.position = BED + Vector3(-0.60, 0.585, -0.66)
	kat.rotation.y = 0.5
	add_child(kat)
	_glass.disable_3d = true
	_glass.size = DESKTOP
	_glass.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(_glass)
	laptop.menu = self
	_glass.add_child(laptop)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = _glass.get_texture()
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	m.disable_fog = true
	var q := QuadMesh.new()
	q.size = SCREEN
	var mi := MeshInstance3D.new()
	mi.name = "Screen"
	mi.mesh = q
	mi.material_override = m
	mi.transform = screen()
	add_child(mi)


## Middle of the laptop's screen; +Z comes out of it.
func screen() -> Transform3D:
	var b := Basis(Vector3.RIGHT, -LID)
	return Transform3D(b, LAPTOP + Vector3(0, 0.022, -0.145) + b * Vector3(0, 0.137, 0.003))


func _hang(tex: String, at: Vector3, size: Vector2, roll := 0.0, flat := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size
	mi.mesh = q
	mi.material_override = Psx.mat(tex)
	mi.position = at
	mi.rotation = Vector3(-PI / 2 if flat else 0.0, 0, roll)
	add_child(mi)
	return mi


## The best of every city on the shelf, in the order of the list. The one of the city you are looking at is on the desk.
func _show_trophies() -> void:
	for i in CityMap.LEVELS.size():
		var place := Save.trophy(i)
		var was: Node3D = trophies.get(i)
		if was and was.get_meta("place") != place:
			was.free()
			trophies.erase(i)
		if place > 0 and not trophies.has(i):
			trophies[i] = Trophy.make(place, i)
			trophies[i].set_meta("place", place)
			add_child(trophies[i])
		if not trophies.has(i): continue
		var here := i == Game.level
		trophies[i].position = WON if here else SHELF + Vector3((i % 8 - 3.5) * 0.212, 1.418 - i / 8 * 0.60, 0.035 * (1 - i % 2 * 2))
		trophies[i].rotation.y = 0.35 if here else sin(i * 2.7) * 0.25
		trophies[i].scale = Vector3.ONE * (1.0 if here else 0.86)


## Every cup has a nail of its own above the shelf, and the one you are looking at hangs by the desk.
func _show_medals() -> void:
	for m in medals: m.queue_free()
	medals.clear()
	for i in Cup.IDS.size():
		if Cup.medal(Cup.IDS[i]) == 0: continue
		var m := Medal.make(Cup.IDS[i], Cup.medal(Cup.IDS[i]))
		var here_: bool = Cup.IDS[i] == cup()
		m.position = SHOWN if here_ else NAILS + Vector3((i - 1.5) * 0.36, 0, 0)
		m.rotation.z = sin(i * 2.1) * 0.04
		m.scale = Vector3.ONE * (1.9 if here_ else 1.5)
		add_child(m)
		medals.append(m)


func _build_globe() -> void:
	var stand := Psx.part("garage", "GlobeStand")
	stand.position = GLOBE
	stand.scale = Vector3.ONE * GLOBE_R
	add_child(stand)
	var axle := Node3D.new()                                # tilted like the real thing
	axle.position = GLOBE
	axle.rotation.z = -deg_to_rad(23.4)
	add_child(axle)
	globe = Psx.part("garage", "Globe")
	globe.scale = Vector3.ONE * GLOBE_R
	axle.add_child(globe)
	for i in CityMap.LEVELS.size():
		var at: Vector2 = CityMap.info(i).LATLON * PI / 180.0
		var n := Vector3(cos(at.x) * sin(at.y), sin(at.x), cos(at.x) * cos(at.y))
		var star := Psx.part("garage", "Star")
		star.basis = Basis.looking_at(-n)
		star.set_meta("n", n)
		star.set_meta("size", 0.0)
		globe.add_child(star)
		stars.append(star)
	spin_goal = _facing(Game.level)
	spin = spin_goal


## Globe rotation that brings a city round to the front.
func _facing(level: int) -> float:
	return -deg_to_rad(CityMap.info(level).LATLON.y)


func _process(dt: float) -> void:
	t += dt
	hold = maxf(0.0, hold - dt)
	short = maxf(0.0, short - dt)
	fresh_t += dt
	if Save.slot > 0: wallet = move_toward(wallet, Save.mine.money, dt * maxf(60.0, absf(Save.mine.money - wallet) * 6.0))
	_scroll = maxf(0.0, _scroll - dt)
	if waiting > 0.0: waiting = maxf(0.0, waiting - dt)
	elif hold <= 0.0:
		if mash > 0.0: _calm_down(minf(dt, 1.0 / 30.0))        # a picture that took long to load was not a rest
		_navigate()
	open_t = move_toward(open_t, 1.0 if pick >= 0 else 0.0, dt * (3.2 if pick >= 0 else 6.0))
	window.render_target_update_mode = SubViewport.UPDATE_ALWAYS if open_t > 0.0 else SubViewport.UPDATE_DISABLED
	turntable.hand = Input.get_axis("opt_prev", "opt_next") if showing else 0.0
	show_t = move_toward(show_t, 1.0 if showing else 0.0, dt * (4.0 if showing else 7.0))
	turntable.render_target_update_mode = SubViewport.UPDATE_ALWAYS if show_t > 0.0 or page == "slots" else SubViewport.UPDATE_DISABLED
	_aim(dt)
	spin = lerpf(spin, spin_goal, 1.0 - exp(-3.2 * dt))
	globe.basis = Basis(Vector3.UP, spin + sin(t * 0.6) * 0.05) * Basis.from_scale(Vector3.ONE * GLOBE_R)
	for i in stars.size():
		var s: Node3D = stars[i]
		var on := i == Game.level
		var size: float = lerpf(s.get_meta("size"), 0.155 + 0.02 * sin(t * 5.0) if on else 0.04, 1.0 - exp(-8.0 * dt))
		var n: Vector3 = s.get_meta("n")
		s.set_meta("size", size)
		s.basis = Basis.looking_at(-n).scaled_local(Vector3.ONE * size)
		s.position = n * (1.0 + size * 0.45)
	_arrive = maxf(0.0, _arrive - dt)
	var use := CLOSE_UP if page == "controls" else DESKTOP
	if _glass.size != use: _glass.size = use
	_glass.render_target_update_mode = SubViewport.UPDATE_ALWAYS if section == OPTIONS or t < 0.5 else SubViewport.UPDATE_DISABLED
	kat.scale = Vector3(1.0, 1.0 + 0.035 * sin(t * 1.9), 1.0 + 0.012 * sin(t * 1.9))
	_listen(dt)
	bike.roll(dt * 0.5, false)
	bike.pose(sin(t * 0.7) * 0.10, 0.0)
	look_t = maxf(0.0, look_t - dt)
	for cat in CATS[FITS]:
		fuss[cat] = move_toward(fuss.get(cat, 0.0), 1.0 if cat == looking and look_t > 0.0 else 0.0, dt * 2.4)
	var w := {}
	for cat in fuss: w[cat] = smoothstep(0.0, 1.0, fuss[cat])
	_stroll(dt, w)
	for cat in fuss: w[cat] *= 1.0 - _walk                  # get there first, then see to the hat
	rig.rotation.y += 2.3 * w.BAG
	_picked = INF if _walk == 1.0 else _picked + dt           # no time to pose on the way to the clothes
	if _picked < Poses.LENGTH[Game.rider]: w.POSE = _picked
	rig.idle(t - _idle, w)


## Between the chart and the rail they walk, so there is only ever one of them in the room.
func _stroll(dt: float, w: Dictionary) -> void:
	var way := (RIDER if section in [FITS, OPTIONS] else CHART) - rig.position
	var far := way.length()
	_walk = move_toward(_walk, 1.0 if far > 0.25 else 0.0, dt * 5.0)
	var go := minf(minf(3.4, 0.5 + far * 6.0) * dt, far)
	if far > 0.0: rig.position += way / far * go
	_step += go * 4.2
	if far > 0.25: _heading = lerp_angle(_heading, atan2(-way.x, -way.z), 1.0 - exp(-14.0 * dt))
	else: _heading = lerp_angle(_heading, PI, 1.0 - exp(-8.0 * dt))
	rig.rotation.y = _heading
	w.WALK = _walk
	w.STEP = _step
	shade.position = rig.position + Vector3(0, shade.position.y, 0)


## Glide the camera to whatever is selected. Position and target ease together, which reads as a pan along the room.
func _aim(dt: float) -> void:
	var look := Vector3(0, 1.15, -1.6)
	var eye := look + Vector3(sin(t * 0.25) * 1.6, 0.55, 5.4)
	if inside() and section == OPTIONS:
		if _arrive > 0.0:                                     # the whole mess first
			look = BED + Vector3(0, 0.62, -0.25)
			eye = BED + Vector3(-0.35, 1.55, 1.55)
		else:
			var at := screen()
			var view := ui.size                               # square to the glass, so near that one of its pixels is one of ours
			var tall := float(CLOSE_UP.y if page == "controls" else DESKTOP.y)
			var px := SCREEN.y / tall
			var off := Vector2(0.5 if int(view.x) % 2 else 0.0, 0.0 if page == "controls" else -15.0) * px
			eye = at * Vector3(off.x, off.y, px * view.y / (2.0 * tan(deg_to_rad(cam.fov) / 2.0)))
			look = eye - at.basis.z * 0.3
	elif inside():
		var shot: Array = [Vector3.ZERO, 0.12, 0.22, 1.25]
		var base := GLOBE
		if section != RACES:
			shot = SIDE_ON if section == BIKE else SHOTS["WHO" if section == WHO else cat()]
			base = {BIKE: STAND, WHO: CHART, FITS: RIDER}[section]
		var a: float = shot[1] + (0.0 if section == BIKE else sin(t * 0.5) * 0.07)
		look = base + shot[0]
		eye = look + Vector3(sin(a) * shot[3], shot[2], cos(a) * shot[3])
		var side: Vector3 = Vector3(cos(a), 0, -sin(a)) * 0.38 * shot[3]          # keep the subject clear of the panel on the left
		look -= side
		eye -= side
	var far := absf(eye.x - _eye.x)
	if _placed and far > 2.0: eye.z = maxf(eye.z, lerpf(eye.z, 1.2, smoothstep(2.0, 5.0, far)))      # the long way: back off first, not through the bike and the rider
	var k := 1.0 if not _placed else 1.0 - exp(-(4.0 if section == OPTIONS and inside() else 5.0) * dt)
	var most := 17.0 * dt                                    # metres
	for i in 2:
		var from: Vector3 = _look if i else _eye
		var step: Vector3 = ((look if i else eye) - from) * k
		if _placed: step.x = clampf(step.x, -most, most)
		var to := from + step
		if section == OPTIONS and far < 2.0: to = to.move_toward(look if i else eye, 0.15 * dt)      # the last bit must arrive: the text is only sharp dead on
		if i: _look = to
		else: _eye = to
	_placed = true
	cam.look_at_from_position(_eye, _look)


## A line or a noise at the volume just set, once the slider stops moving.
func _listen(dt: float) -> void:
	_heard_t = maxf(0.0, _heard_t - dt)
	Game.duck(6.0 if _shout.playing and Game.volumes.ANNOUNCER > 0 else 0.0)
	if _sample <= 0.0: return
	_sample -= dt
	if _sample > 0.0: return
	var bus: String = settings()[row] if section == OPTIONS else ""
	if bus == "AMBIENT": Game.sfx(["horn", "clang", "skid", "whoosh", "crash"].pick_random(), -5.0)
	if bus not in ["ANNOUNCER", "OPPONENTS", "DRIVERS"]: return
	if Voices.lines.is_empty(): Voices.lines = (load("res://assets/voice/lines.json") as JSON).data
	var group: String = {"ANNOUNCER": ["ann_takedown", "ann_win", "ann_go"], "OPPONENTS": range(Rival.ROSTER.size()).map(func(i: int) -> String: return "r%d_taunt" % i), "DRIVERS": ["driver_a", "driver_b", "driver_c", "ped_a", "ped_b"]}[bus].pick_random()
	var i: int = randi() % Voices.lines[group].lines.size()
	_voice.stream = load(Voices.path(group, i))
	_voice.bus = bus
	_voice.play()
	_heard = String(Voices.lines[group].lines[i]).get_slice("|", 0)
	_heard_t = _voice.stream.get_length() + 0.5


func _input(e: InputEvent) -> void:
	if e is InputEventMouse:
		PixelUI.watch(e)
		if e is InputEventMouseMotion:
			if _held != "" and e.button_mask & MOUSE_BUTTON_MASK_LEFT: _slide()
		elif e.pressed: _click(e.button_index)
		else: _held = ""
		return
	if waiting <= 0.0:
		if cheats and e is InputEventKey and e.pressed and not e.echo: cheats.key(self, e.physical_keycode)
		return
	var id := Game.from_event(e)
	if id == "":
		return
	get_viewport().set_input_as_handled()
	var action: String = Game.ACTIONS.keys()[crow]
	waiting = 0.0
	hold = 0.25                                             # the press that was just captured must not also move the menu
	if id == "k:%d" % KEY_ESCAPE and action != "pause":
		note = ""
		return
	note = Game.rebind(action, id)
	Game.sfx("select", -6.0)


## Every press starts the wait over, but not for ever.
func _calm_down(dt: float) -> void:
	mash -= dt
	_quiet -= dt
	if ["accept", "go", "back"].any(func(a: String) -> bool: return Input.is_action_just_pressed(a)): _quiet = QUIET
	if _quiet <= 0.0: mash = 0.0


## Polled rather than event-driven: a held analog stick sends many events but counts as one press here.
func _navigate() -> void:
	var on := func(a: String) -> bool: return Input.is_action_just_pressed(a)
	if Engine.get_process_frames() <= _entered: return      # the press that got us in does nothing else
	if page == "title" and leave < 0:
		var d := int(on.call("menu_down")) - int(on.call("menu_up"))
		if d != 0: _pick_first(d)
		elif mash > 0.0: pass
		elif on.call("accept") or on.call("go"): _go(first)
		elif on.call("back"): ask_exit()
		return
	if page == "slots":
		var d := int(on.call("menu_down")) - int(on.call("menu_up"))
		if wipe >= 0:
			if d != 0:
				wipe = posmod(wipe + d, WIPE.size())
				Game.sfx("blip", -8.0)
			elif on.call("back"): _wiped(-1)
			elif on.call("accept"): _wiped(wipe)
		elif hard >= 0:
			if d != 0:
				hard = posmod(hard + d, Game.DIFFICULTY.size())
				Game.sfx("blip", -8.0)
			elif on.call("back"): _begin(-1)
			elif on.call("accept"): _begin(hard)
		elif d != 0: _deal(posmod(card + d, Save.SLOTS))
		elif on.call("accept"): _ride()
		elif on.call("erase"): _ask_wipe()
		elif on.call("back"): _to_title()
		return
	if leave >= 0:
		if on.call("menu_up") or on.call("menu_down"):
			leave = posmod(leave + (-1 if on.call("menu_up") else 1), LEAVE[page].size())
			Game.sfx("blip", -8.0)
		elif on.call("back"): _answer(-1)
		elif on.call("accept"): _answer(leave)
		return
	if buying >= 0:
		if on.call("menu_up") or on.call("menu_down"):
			buying = 1 - buying
			Game.sfx("blip", -8.0)
		elif on.call("back"): _bought(-1)
		elif on.call("accept"): _bought(buying)
		return
	if afresh >= 0:
		if on.call("menu_up") or on.call("menu_down"):
			afresh = 1 - afresh
			Game.sfx("blip", -8.0)
		elif on.call("back"): _begin_again(-1)
		elif on.call("accept"): _begin_again(afresh)
		return
	if showing:
		if on.call("spin") or on.call("back"): _close()
		return
	if pick >= 0:
		if on.call("spin"): _look_round()
		elif on.call("menu_up") or on.call("opt_prev"): _browse(-1)
		elif on.call("menu_down") or on.call("opt_next"): _browse(1)
		elif on.call("back"): _close()
		elif on.call("accept"): _take()
		return
	if page == "controls":
		var n := Game.ACTIONS.size()
		if on.call("menu_up") or on.call("menu_down"):
			crow = posmod(crow + (-1 if on.call("menu_up") else 1), n + 2)
			note = ""
			Game.sfx("blip", -8.0)
		elif on.call("back"): _close()
		elif on.call("accept"): _accept_key()
	elif on.call("menu_left"): _pan(-1)
	elif on.call("menu_right"): _pan(1)
	elif on.call("menu_up"): _move(-1)
	elif on.call("menu_down"): _move(1)
	elif on.call("opt_prev"): _swap(-1)
	elif on.call("opt_next"): _swap(1)
	elif section == OPTIONS and settings()[row] in Game.BUSES and (Input.is_action_pressed("opt_prev") or Input.is_action_pressed("opt_next")):
		_repeat -= get_process_delta_time()                  # held down: keep going, but stop at the ends
		if _repeat <= 0.0: _swap(-1 if Input.is_action_pressed("opt_prev") else 1, 0.08)
	elif folder == "STATS" and (Input.is_action_pressed("menu_up") or Input.is_action_pressed("menu_down")):
		_repeat -= get_process_delta_time()
		if _repeat <= 0.0: _move(-1 if Input.is_action_pressed("menu_up") else 1, 0.07)
	elif on.call("spin") and section in [BIKE, WHO, FITS]: _look_round()
	elif on.call("go"): _race()
	elif on.call("erase") and section == RACES: _ask_afresh()
	elif on.call("accept"): _accept()
	elif on.call("back"):
		if folder != "": _close()
		else: _ask_leave()


## Enter, A, or a click on what is picked already.
func _accept() -> void:
	if section == RACES: _race()
	elif section == OPTIONS:
		match settings()[row]:
			"CONTROLS":
				page = "controls"
				crow = 0
				note = ""
				Game.sfx("select", -6.0)
			"SOUND", "GAME", "STATS": _open(settings()[row])
			"SOUND TEST": _play()
			"ENDING":
				Game.sfx("select", -6.0)
				finale.emit()
			"BACK": _close()
			_: _swap(1)
	elif section in [BIKE, FITS] and cat() == "RESET": _reset()
	elif section == WHO: _pan(1)
	else: _open_rack()


func _accept_key() -> void:
	if crow == Game.ACTIONS.size() + 1:
		_close()
		return
	Game.sfx("select", -6.0)
	if crow == Game.ACTIONS.size():
		Game.reset_binds()
		Game.save_settings()
		note = "DEFAULTS RESTORED"
	else:
		waiting = 5.0
		note = ""


## The rows on the laptop right now.
func settings() -> Array:
	if folder == "STATS": return facts.map(func(f: Array) -> String: return f[0]) + ["BACK"]
	return desktop() if folder == "" else SETTINGS[folder]


## What is on the laptop's desktop. The last one is for whoever has been to the party.
static func desktop() -> Array:
	return SETTINGS[""] + (["ENDING"] if not Save.arcade and Cup.medal(Cup.IDS[-1]) == 1 else [])


## A window on the laptop.
func _open(which: String) -> void:
	folder = which
	row = 0
	if which == "STATS": facts = Stats.rows(Save.mine, not Save.arcade)
	Game.sfx("select", -6.0)


## And back to its desktop, with your own music on again.
func _shut() -> void:
	row = SETTINGS[""].find(folder)
	folder = ""
	_hush()
	if testing: _play()


## The sound test: the song it is on, or the garage's own when that was playing already.
func _play() -> void:
	testing = not testing
	Game.music(Game.SONGS[track][0] if testing else "menu")


func _hush() -> void:
	_sample = 0.0
	_heard_t = 0.0
	_voice.stop()


## Out of whatever is open: the rack, the turntable, the key list or a window on the laptop.
func _close() -> void:
	if showing: showing = false
	elif pick >= 0: pick = -1
	elif page == "controls":
		page = "garage"
		row = SETTINGS[""].find("CONTROLS")
	elif folder != "": _shut()
	Game.sfx("blip", -8.0)


func _look_round() -> void:
	showing = true
	var on := _outfit()
	if pick >= 0: on[cat()] = rack[pick]                      # with what you are looking at on the rack
	turntable.show_all({BIKE: "BIKE", WHO: "WHO", FITS: "FITS"}[section], on)
	Game.sfx("select", -10.0, 1.3)


func _ask_leave() -> void:
	_put_back()
	Game.save_settings()
	leave = 0
	_hush()
	Game.sfx("blip", -8.0)


func _answer(i: int) -> void:
	Game.sfx("blip" if i < 0 else "select", -8.0 if i < 0 else -6.0)
	leave = -1
	if i < 0: return
	var to: String = LEAVE[page][i]
	if to == "TITLE SCREEN":
		page = "title"
		_welcome()
	elif to == "EXIT GAME": exit.emit()


# ---------------------------------------------------------------- mouse
func _click(button: int) -> void:
	if hold > 0.0 or Engine.get_process_frames() <= _entered: return
	if button == MOUSE_BUTTON_LEFT and mash > 0.0: _quiet = QUIET
	elif button == MOUSE_BUTTON_LEFT:
		if waiting > 0.0:                                     # not a key: never mind
			waiting = 0.0
			hold = 0.25
		elif not ui.click() and section == OPTIONS and inside(): laptop.click()
	elif button in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and _scroll <= 0.0 and leave < 0 and buying < 0 and afresh < 0 and not showing and waiting <= 0.0:
		_scroll = 0.08
		var d := -1 if button == MOUSE_BUTTON_WHEEL_UP else 1
		if page == "title": _pick_first(d)
		elif page == "slots":
			if wipe < 0 and hard < 0: _deal(posmod(card + d, Save.SLOTS))
		elif pick >= 0: _browse(d)
		elif page == "controls": crow = posmod(crow + d, Game.ACTIONS.size() + 2)
		else: _move(d)


## Where the pointer is on the laptop, in pixels of its screen.
func on_glass(px: Vector2) -> Vector2:
	if PixelUI.mouse.x < 0.0 or section != OPTIONS: return Vector2(-1, -1)
	var at := screen()
	var hit: Variant = Plane(at.basis.z.normalized(), at.origin).intersects_ray(cam.project_ray_origin(PixelUI.mouse), cam.project_ray_normal(PixelUI.mouse))
	if hit == null: return Vector2(-1, -1)
	var p: Vector3 = at.affine_inverse() * hit
	return Vector2(p.x / SCREEN.x + 0.5, 0.5 - p.y / SCREEN.y) * px


## A row: the first click picks it, the next one is Enter. On the laptop, whatever leads somewhere goes there at once, and settings wait for a click on their value.
func _touch(i: int) -> void:
	var again := i == row
	if not again: _move(i - row)
	if settings()[i] in desktop() + ["BACK"] if section == OPTIONS else again: _accept()


func _key_row(i: int) -> void:
	if i == crow or i >= Game.ACTIONS.size():
		crow = i
		_accept_key()
		return
	crow = i
	note = ""
	Game.sfx("blip", -8.0)


func _turn(i: int, d: int) -> void:
	if i != row: _move(i - row)
	_set_option(settings()[i], d)


func _grab(i: int) -> void:
	if i != row: _move(i - row)
	_held = settings()[i]
	_slide()


func _slide() -> void:
	_set_option(_held, clampi(ceili((laptop._aimed().x - Laptop_.SLIDER) / 8.0), 0, Game.LOUDEST) - Game.volumes[_held])


## On the rack: look at it, and the second time put it on.
func _see(k: int) -> void:
	if k == pick: _take()
	else: _browse(k - pick)


## Put it on, if it is yours. If not, that is a question of money.
func _take() -> void:
	if not Save.owns(rack[pick], cat()):
		if Shop.price(cat(), rack[pick]) > Save.mine.money:
			short = 0.8
			Game.sfx("broke", -5.0)
			return
		buying = 0
		hold = 0.25                                           # pressing twice by accident must not spend anything
		Game.sfx("blip", -8.0)
		return
	Game.sfx("select", -6.0)
	_wear(cat(), rack[pick])
	pick = -1


func _bought(i: int) -> void:
	buying = -1
	var had: int = Save.mine.get("money", 0)
	if i != 0 or not Save.buy(cat(), rack[pick]):
		Game.sfx("blip", -8.0)
		return
	Game.sfx("spend", -3.0)
	spent = [had - Save.mine.money, t]
	_wear(cat(), rack[pick], false)
	pick = -1


## What you have on, and whatever you are trying.
func fit() -> Dictionary:
	return Game.loadout.merged(trial, true)


func _put_back() -> void:
	if trial.is_empty(): return
	trial = {}
	if section == BIKE: bike.setup(Game.loadout)
	else: _dress()


func _to_difficulty() -> void:
	_pan(OPTIONS - section)
	_open("GAME")


## What the picked row is about, on BIKE and FITS. The one under the parts is RESET.
func cat() -> String:
	return CATS[section][row] if row < CATS[section].size() else "RESET"


## Is everything in this section as the game gave it to you?
func stock() -> bool:
	var free := Save.starters()
	return CATS[section].all(func(c: String) -> bool: return Game.loadout[c] == free[c])


## Back to that. Asks once.
func _reset() -> void:
	if stock() or not sure:
		sure = not stock()
		Game.sfx("blip", -8.0)
		return
	sure = false
	Game.reset_parts(CATS[section])
	_worn.clear()
	if section == BIKE:
		Game.sfx("clang", -16.0, 1.4)
		bike.setup(Game.loadout)
	else:
		Game.sfx("select", -6.0)
		_dress()


func _race() -> void:
	_put_back()
	if section != RACES: _rows[section] = row
	var to: Variant = courses()[row if section == RACES else _rows[RACES]]
	if not can_ride(to):
		if section != RACES: _pan(RACES - section)
		short = 0.8
		Game.sfx("broke", -5.0)
		return
	Game.sfx("select", -6.0)
	Game.save_settings()
	start.emit()


func _pan(d: int) -> void:
	open_t = 0.0                                             # a rack still folding up belongs to the row it came from
	_put_back()
	if folder != "": _shut()
	_rows[section] = row
	sure = false
	var was := section
	section = posmod(section + d, TABS.size())              # goes round: right from OPTIONS is RACES
	fresh_t = 0.0
	row = _rows[section]
	if WHO in [was, section]: _dress()
	_arrive = 0.75 if section == OPTIONS else 0.0
	_hush()
	Game.sfx("select", -10.0, 1.3)
	_inspect()


func _move(d: int, again := 0.35) -> void:
	_repeat = again
	_put_back()
	row = posmod(row + d, {RACES: courses().size(), WHO: Riders.all.size(), OPTIONS: settings().size()}.get(section, CATS.get(section, []).size() + 1))
	sure = false
	Game.sfx("blip", -8.0)
	_hush()
	if section == RACES: _point(courses()[row])
	if section == WHO: _be(Riders.all[row].id)
	_inspect()


## The rows of RACES: cities by number, and in CAREER every cup by name above its own six.
static func courses() -> Array:
	if Save.slot == 0: return range(CityMap.LEVELS.size())
	var all := []
	for id in Cup.IDS: all += [id] + Cup.ALL[id].CITIES.map(func(city: String) -> int: return CityMap.LEVELS.find(city))
	return all


static func can_ride(to: Variant) -> bool:
	return Cup.is_open(to) if to is String else Cup.city_open(CityMap.LEVELS[to])


## In a cup you do not choose where to go.
func _next_up() -> void:
	if Cup.now() != "": Game.level = CityMap.LEVELS.find(Cup.city(Cup.now()))


## The row for what you would ride now.
static func here() -> int:
	return courses().find(Cup.now() if Cup.now() != "" else Game.level)


## The cup on the picked row, or "".
func cup() -> String:
	var it: Variant = courses()[row] if section == RACES else ""
	return it if it is String else ""


## Another row of RACES. What is still locked you can only look at.
func _point(to: Variant) -> void:
	if can_ride(to) and Save.slot > 0: Cup.pick(to if to is String else "")
	fresh_t = 0.0
	var level: int = CityMap.LEVELS.find(Cup.city(to)) if to is String else to
	if level != Game.level: _travel(level)
	_show_medals()


func _ask_afresh() -> void:
	if not Cup.started(cup()): return
	afresh = 0
	Game.sfx("blip", -8.0)


func _begin_again(i: int) -> void:
	afresh = -1
	Game.sfx("clang" if i == 1 else "blip", -8.0)
	if i != 1: return
	Cup.drop(cup())
	_point(cup())
	Save.write()


## In the garage, and not at one of the screens before it.
func inside() -> bool:
	return page in ["garage", "controls"]


func _pick_first(d: int) -> void:
	first = posmod(first + d, TITLE.size())
	Game.sfx("blip", -8.0)


## A row of the title screen, by Enter or a click.
func _go(i: int) -> void:
	first = i
	match TITLE[i][0]:
		"CAREER": enter()
		"ARCADE": _just_ride()
		"EXIT GAME": ask_exit()


## CAREER: who is riding?
func enter() -> void:
	page = "slots"
	_entered = Engine.get_process_frames() + 1
	Game.sfx("select", -6.0)
	Game.music("slots")
	_look_in()
	_show_card()


## ARCADE: straight to the races, with everything there is.
func _just_ride() -> void:
	_entered = Engine.get_process_frames() + 1
	Game.sfx("select", -6.0)
	Save.open_arcade()
	settle()


func ask_exit() -> void:
	_entered = Engine.get_process_frames() + 1
	leave = 0
	Game.sfx("blip", -8.0)


func _to_title() -> void:
	page = "title"
	Game.sfx("blip", -8.0)
	Game.music("menu")


func _look_in() -> void:
	saves = range(1, Save.SLOTS + 1).map(Save.read)


## What is in the picked slot.
func on_card() -> Dictionary:
	return saves[card]


## The rider on the picked card gets on the turntable.
func _show_card() -> void:
	var it := on_card()
	if not it.is_empty() and not it.has("broken"): turntable.show_all("WHO", Save.outfit(it))


## Another card. The one you are on already: ride.
func _deal(i: int) -> void:
	if i == card:
		_ride()
		return
	card = i
	Game.sfx("blip", -8.0)
	_show_card()


func _ride() -> void:
	if saves[card].is_empty():      # somebody new says how hard they want it first
		hard = USUAL
		hold = 0.25
		Game.sfx("blip", -8.0)
		return
	if not Save.open(card + 1):
		_ask_wipe()
		return
	Game.sfx("select", -6.0)
	Game.music("menu")
	settle()


## Somebody new, on this difficulty. Nothing is saved before they say so.
func _begin(i: int) -> void:
	hard = -1
	Game.sfx("blip" if i < 0 else "select", -8.0 if i < 0 else -6.0)
	if i < 0 or not Save.open(card + 1): return
	Game.difficulty = i
	Save.write()
	Game.music("menu")
	settle(WHO)                                              # then who they are


## Into the garage, with everything in it as it is in the slot.
func settle(where := RACES) -> void:
	page = "garage"
	_next_up()
	folder = ""
	section = where
	trial = {}
	fresh_t = 0.0
	wallet = Save.mine.get("money", 0)
	_worn.clear()
	_rows = [here(), 0, maxi(Riders.ids().find(Game.rider), 0), 0, 0]
	row = _rows[section]
	spin_goal += wrapf(_facing(Game.level) - spin_goal, -PI, PI)
	_show_trophies()
	_show_medals()
	bike.setup(Game.loadout)
	_dress()


func _ask_wipe() -> void:
	if saves[card].is_empty(): return
	wipe = 0
	Game.sfx("blip", -8.0)


func _wiped(i: int) -> void:
	wipe = -1
	Game.sfx("clang" if i == 1 else "blip", -8.0)
	if i != 1: return
	Save.erase(card + 1)
	_look_in()


## "ALLEYKAT! TWENTY! NINETY-NINE!"
func _welcome() -> void:
	Voices.shout(_shout, "ann_title")


## Pick a city: the globe turns the short way round, just far enough to face it.
func _travel(level: int) -> void:
	Game.level = level
	_show_trophies()
	fresh_t = 0.0
	spin_goal += wrapf(_facing(level) - spin_goal, -PI, PI)


## The outfit you picked, on whoever you picked. Hats off for the photo: you are there to see the haircut.
func _dress() -> void:
	rig.setup(_outfit())


func _outfit() -> Dictionary:
	var on := fit().merged({"WHO": Game.rider})
	if section == WHO: on.HEADWEAR = Game.variants("HEADWEAR", "none")[0]
	return on


## Somebody else, in the same clothes.
func _be(id: String) -> void:
	if id == Game.rider: return
	Game.rider = id
	fresh_t = 0.0
	_dress()
	_picked = 0.0
	_idle = t + Poses.LENGTH[id]


func _inspect() -> void:
	if section != FITS:
		return
	looking = cat()
	look_t = INSPECT


func _swap(d: int, again := 0.35) -> void:
	_repeat = again
	if section == RACES:                                    # over to the other column
		var tall := courses().size() / 2
		_move(tall if row < tall else -tall)
		return
	if section == WHO:
		_move(d)
		return
	if section == OPTIONS:
		if folder == "STATS": _skip(d)
		else: _set_option(settings()[row], d)
		return
	var what := cat()
	if what == "RESET": return
	var kinds := Game.kinds(what)
	var now := Game.kind(what, fit()[what])
	if trial.is_empty(): _worn[what + now] = Game.loadout[what]      # hats and bags both have a "none"
	now = kinds[posmod(kinds.find(now) + d, kinds.size())]
	var some := Game.variants(what, now)
	var yours := some.filter(Save.owns.bind(what))
	if yours.is_empty(): _try(what, some[0])
	else: _wear(what, _worn.get(what + now, yours[0]))


## Everything of the type you have on or are trying.
func same() -> Array:
	return Game.rack(cat(), fit()[cat()])


## All of that, to look at from all sides. Nothing changes until you say so.
func _open_rack() -> void:
	var what := cat()
	if Game.kind(what, fit()[what]) == "none": return            # nothing comes in one version
	rack = same()
	pick = rack.find(fit()[what])
	rack_row = row
	window.show_gear(what, rack[pick])
	Game.sfx("select", -10.0, 1.3)


func _browse(d: int) -> void:
	if rack.size() < 2: return
	pick = posmod(pick + d, rack.size())
	window.show_gear(cat(), rack[pick])
	Game.sfx("blip", -8.0)


func _wear(what: String, i: int, heard := true) -> void:
	Game.loadout[what] = i
	trial = {}
	_change(heard)


## Only to look at: you do not own it.
func _try(what: String, i: int) -> void:
	trial = {what: i}
	_change()


func _change(heard := true) -> void:
	if section == BIKE:
		if heard: Game.sfx("clang", -16.0, 1.4)
		bike.setup(fit())
	else:
		if heard: Game.sfx("blip", -8.0)
		_dress()
		_inspect()


## To where the next part of STATS begins, or this one, or the one before. BACK counts as one.
func _skip(d: int) -> void:
	var parts := range(facts.size()).filter(func(i: int) -> bool: return facts[i][3] != "") + [facts.size()]
	var to := parts.filter(func(i: int) -> bool: return i > row if d > 0 else i < row)
	_move((parts[0 if d > 0 else -1] if to.is_empty() else to[0 if d > 0 else -1]) - row, 0.35)


func _set_option(id: String, d: int) -> void:
	if id in Game.BUSES:
		var v: int = clampi(Game.volumes[id] + d, 0, Game.LOUDEST)
		if v == Game.volumes[id]: return
		Game.volumes[id] = v
		Game.apply_volumes()
		_sample = 0.18
		if v == 0: _voice.stop()
		return
	match id:
		"DIFFICULTY": Game.difficulty = posmod(Game.difficulty + d, Game.DIFFICULTY.size())
		"SUBTITLES": Game.subtitles = not Game.subtitles
		"BLOOD": Game.blood = not Game.blood
		"AERO": Game.aero_toggle = not Game.aero_toggle
		"SOUND TEST":
			track = posmod(track + d, Game.SONGS.size())
			testing = true
			Game.music(Game.SONGS[track][0])
			return
		_: return
	Game.sfx("blip", -8.0)
