class_name CupIntro extends Film
## The way into a cup, once each time you start one: its six cities, one landmark and one of your rivals in each, and then the title card.
## Everything is built before the first shot, so nothing holds up a cut. It runs on the last bars of the opening film's song: the card lands on its last hit.

const FROM := 25.0                   # bars into intro.wav
const CARD := Film.LOGO
const EACH := (CARD - FROM) / Cup.RACES      # bars a city: the first half is the landmark's
const SEVERAL := 6                   # riders in each

## The landmark, how to film it, and from where to where. Eighths of a turn round it as in Flyover.SIGHTS, but never the same picture. Then which way to film the riders.
const SETS := {
	"austin": ["Capitol", "rise", -0.6, -0.3], "cdmx": ["Angel", "low", 0.4, 0.9], "la": ["RecordStack", "rise", 7.3, 6.9], "nyc": ["Chrysler", "rise", 0.9, 1.2], "tucson": ["Courthouse", "rise", 1.9, 2.3], "seattle": ["SpaceNeedle", "rise", 0.1, 0.5],
	"barcelona": ["Sagrada", "low", 5.0, 5.4], "warsaw": ["Palac", "rise", 0.2, 0.6], "rome": ["Colosseo", "low", 0.4, 0.8], "paris": ["Eiffel", "low", 5.0, 5.4], "kigali": ["Convention", "low", 1.8, 2.2], "lisbon": ["ArcoAugusta", "low", -0.3, 0.2],
	"tokyo": ["Pagoda", "rise", 3.1, 3.5], "seoul": ["Gwanghwamun", "rise", 0.9, 1.3], "sf": ["GGTower", "low", 4.6, 5.0], "jakarta": ["Monas", "low", 4.4, 4.8], "hongkong": ["PrismTower", "rise", 4.6, 5.0], "valparaiso": ["AscensorTop", "rise", 3.7, 4.1],
	"melbourne": ["Flinders", "low", 1.0, 1.4], "london": ["BigBen", "rise", 5.0, 5.4], "montreal": ["Olympic", "low", 2.5, 3.0], "milan": ["Duomo", "low", 5.0, 5.4], "pittsburgh": ["GlassCastle", "low", 7.0, 7.5], "bogota": ["Monserrate", "rise", 1.6, 1.9]}
## [how high, how high it looks (shares of the landmark's height), how far off, lens], at the first frame and at the last.
const MOVES := {"rise": [[0.10, 0.30, 1.05, 60.0], [0.62, 0.62, 0.95, 60.0]], "low": [[0.03, 0.42, 0.80, 76.0], [0.05, 0.56, 0.68, 76.0]]}
const CREW := ["curb", "fork", "dolly", "lead", "tail", "face"]

var cup: String
var stops: Array[Race] = []          # a city each, off the stage until its turn
var home: City                       # the first one again: that is where the first race is
var at := -1                         # where we are. Cup.RACES: on the card
var card_: CupCard
var medal := GearView.new(Vector2i(576, 864))
var _voice := AudioStreamPlayer.new()
var _said := false

const OUT := 0.2                      # seconds, lights out


## Over the pictures: where this is, and who.
class Signs extends PixelUI:
	var on: CupIntro

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var W := size.x
		var H := size.y
		if on.at < 0 or on.at >= Cup.RACES: return
		for y in [0.0, H - 22]: draw_rect(Rect2(0, y, W, 22), Color.BLACK)
		var c := Color(Cup.ALL[on.cup].COLORS[on.at % 2])
		var x := 16.0 - 200.0 * pow(maxf(0.0, 1.0 - fmod(on.t - CupIntro.FROM, CupIntro.EACH) * 9.0), 2.0)
		var place: String = CityMap.level.NAME
		var wide := big_width(place, 2.0, "name")
		draw_rect(Rect2(x - 6, H - 46, wide + 12, 19), c)
		big(place, Vector2(x, H - 36.5), 2.0, Color("1c1226"), 0, "name", 0.0, false)
		if on.shot != "sight": txt(on.who.racer, x + wide + 14, H - 40, PixelUI.INK)
		if fmod(on.t, 0.75) < 0.45: txt("ANY BUTTON: SKIP", W / 2, H - 14, PixelUI.DIM, 1, 1)


func _init(p_cup: String) -> void:
	cup = p_cup


func _ready() -> void:
	set_process(false)
	add_child(medal)
	add_child(_voice)
	medal.hang_medal(cup, 1)                                  # gold: nobody signs up for bronze
	medal.render_target_update_mode = SubViewport.UPDATE_ONCE
	var l := CanvasLayer.new()
	l.layer = 5
	ui = Signs.new()
	ui.on = self
	l.add_child(ui)
	card_ = CupCard.new()
	card_.cup = cup
	card_.medal = medal
	card_.visible = false
	l.add_child(card_)
	add_child(l)


func _exit_tree() -> void:
	for r in stops: if is_instance_valid(r) and not r.is_inside_tree(): r.free()
	if home and is_instance_valid(home) and home.get_parent() == null: home.free()      # nobody wanted it


## All six, one after the other. breathe: as in City.build.
func build(breathe := Callable()) -> void:
	for k in Cup.RACES:
		var city_: String = Cup.city(cup, k)
		CityMap.load_level(CityMap.LEVELS.find(city_))
		Weld.forget()
		var c := City.new()
		add_child(c)
		await c.build(breathe)
		remove_child(c)
		if k == 0: home = c
		var r := Race.new(true)
		r.process_mode = Node.PROCESS_MODE_DISABLED
		r.mode = Race.FILM
		r.level = CityMap.LEVELS.find(city_)
		r.star = local(city_)
		r.cup = cup
		r.riders = SEVERAL
		r.rules = Game.DIFFICULTY[1][1].duplicate()
		r.rules.traffic = int(r.rules.traffic * 0.4)
		r.rules.bars = 1
		r.spot = {"at": place(city_, DEMOS[city_][0], DEMOS[city_][1]) + 12.0, "speed": 13.0, "rows": CHASE}      # whoever lives here is in front
		r.city = c
		add_child(r)
		r.player.invuln = INF
		r.player.ai.upright = true
		for b in r.bikes: b._smoke.visible = false            # the puff that is for the start line
		if breathe: await breathe.call()
		await c.rehearse()
		remove_child(r)
		stops.append(r)


## Lights down.
func roll() -> void:
	t = FROM
	if sync:
		Game.music("intro", false)
		Game._music.seek(FROM * BAR)
	set_process(true)
	_process(0.0)


func _process(dt: float) -> void:
	t += minf(dt, 0.1) / BAR
	var heard := Game.music_at() if sync and not OS.has_feature("movie") else -1.0
	if heard >= 0.0: t += clampf(heard / BAR - t, -0.03, 0.03) * minf(dt * 8.0, 1.0)      # ease back to the beat
	var now := mini(int((t - FROM) / EACH), Cup.RACES)
	if now != at:
		at = now
		if at < Cup.RACES: _enter(at)
		else: _show_card()
	if at == Cup.RACES:
		_card((t - CARD) * BAR)
		return
	var since := t - FROM - at * EACH
	var half := EACH * 0.5
	var next: String = "sight" if since < half else CREW[(at + Cup.IDS.find(cup)) % CREW.size()]
	if next != shot:
		if next == "sight":
			shot = next
			who = race.player
		else: _cut([next, FROM + at * EACH + half, half])
	clock = t * BAR
	if shot == "sight": _sight(SETS[CityMap.city], clampf(since / half, 0.0, 1.0))
	else:
		_follow(dt)
		_shoot(clampf((t - _from) / _long, 0.0, 1.0))


## On to the next city. The one before is done with, except for the streets of the first.
func _enter(k: int) -> void:
	_clear_stage()
	get_tree().physics_interpolation = false
	race = stops[k]
	CityMap.load_level(race.level)
	add_child(race)
	move_child(race, 0)
	race.process_mode = Node.PROCESS_MODE_INHERIT
	race.city.air()
	race.cam.make_current()
	who = race.player
	shot = ""


func _show_card() -> void:
	_clear_stage()
	ui.visible = false
	card_.visible = true
	medal.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _card(since: float) -> void:
	card_.t = since
	card_.queue_redraw()
	medal.sway(since)
	if since > 0.18 and not _said:                            # after the bang
		_said = true
		Voices.shout(_voice, "ann_cup_" + cup)
	Game.duck(6.0 if _voice.playing else 0.0)
	if card_.dark >= 1.0:                                      # that picture has been up: now the race may take its time
		set_process(false)
		finished.emit()
	card_.dark = clampf(1.0 - (END - t) * BAR / OUT, 0.0, 1.0)


## Somebody has seen enough: from the cities to the card, and from there to the race.
func land() -> void:
	if not is_processing(): return
	if at < Cup.RACES:
		t = CARD
		if sync: Game._music.seek(CARD * BAR)
		_process(0.0)
	elif (t - CARD) * BAR > 0.25:
		t = maxf(t, END - OUT / BAR)


func _clear_stage() -> void:
	if race == null: return
	if race.city == home: race.remove_child(home)
	race.process_mode = Node.PROCESS_MODE_DISABLED            # not one more step: the map under it is about to change
	race.queue_free()
	race = null


func _sight(s: Array, k: float) -> void:
	var it: MeshInstance3D = race.city.get_node(s[0])
	var box := it.global_transform * it.get_aabb()
	var foot := maxf(box.position.y, -5.0)
	var tall := box.end.y - foot
	var a: Array = MOVES[s[1]][0]
	var b: Array = MOVES[s[1]][1]
	var e := lerpf(k, smoothstep(0.0, 1.0, k), 0.4)
	var way := lerpf(s[2], s[3], e) * TAU / 8.0
	var off := maxf(tall, maxf(box.size.x, box.size.z) * 0.85) * lerpf(a[2], b[2], e) + 10.0
	var mid := box.get_center()
	var from := Vector3(mid.x + sin(way) * off, 0.0, mid.z + cos(way) * off)
	from.y = maxf(foot + tall * lerpf(a[0], b[0], e), CityMap.height(Vector2(from.x, from.z)) + 2.2)
	race.cam.near = 0.25
	race.cam.fov = lerpf(a[3], b[3], e)
	race.cam.look_at_from_position(from, Vector3(mid.x, foot + tall * lerpf(a[1], b[1], e), mid.z))
	race.cam.rotate_object_local(Vector3.BACK, 0.07 * signf(s[3] - s[2]))
