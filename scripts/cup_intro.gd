class_name CupIntro extends Film
## The way into a cup, once each time you start one: its six cities, one landmark and one of your rivals in each, and then the title card.
## Everything is built before the first shot, so nothing holds up a cut. It runs on the last bars of the opening film's song: the card lands on its last hit.

const SHOT := 0.5                    # bars a shot, which is two beats
const MEET := [0, 1, 0, 1, 0, 1]     # in which cities the riders get a shot too, after the landmark's
const CARD := Film.LOGO
const FROM := CARD - SHOT * (Cup.RACES + 3)      # bars into intro.wav
const SEVERAL := 6                   # riders in those, and in the others
const FEW := 2

## The landmark, and the first and the last picture of it. No two are filmed alike, and none the way its city's own flyover does it. Every picture is
## [from where (eighths of a turn round it, 0 = from the south, 2 = from the east), how far off (shares of its height, or of its width if that is more),
## how high (shares of its height), how high it looks, how far to the right of it (shares of its width), lens, tilt in degrees].
const SETS := {
	"austin": ["Capitol", [-0.45, 0.80, 1.05, 0.88, 0.0, 44, 0], [-0.45, 1.20, 0.10, 0.50, 0.0, 58, 0]],                # down from the dome
	"cdmx": ["Angel", [0.3, 0.42, 0.05, 0.66, 0.0, 76, 6], [1.7, 0.42, 0.05, 0.72, 0.0, 76, -6]],                      # round its feet
	"la": ["RecordStack", [7.3, 1.25, 0.60, 0.60, 1.6, 58, 0], [7.0, 1.15, 0.72, 0.60, -1.2, 58, 0]],                  # sideways, past the letters on the hill
	"nyc": ["Chrysler", [1.0, 0.42, 1.12, 0.80, 0.0, 66, 0], [1.0, 0.34, 0.52, 0.86, 0.0, 70, 0]],                    # a dive down its side
	"tucson": ["Courthouse", [2.1, 0.55, 2.40, 0.60, 0.0, 62, 0], [2.1, 1.10, 0.20, 0.55, 0.0, 62, 0]],                # out of the sky and onto the lawn
	"seattle": ["SpaceNeedle", [0.3, 0.24, 0.02, 0.84, 0.0, 78, -15], [0.3, 0.17, 0.02, 0.90, 0.0, 78, 15]],           # from the foot, turning
	"barcelona": ["Sagrada", [5.2, 0.80, 0.06, 0.82, 0.0, 17, 0], [5.2, 0.80, 0.06, 0.50, 0.0, 70, 0]],                # the crane, and then the rest of it
	"warsaw": ["Palac", [0.4, 1.00, 0.12, 0.40, 0.0, 60, 0], [0.4, 1.00, 0.95, 0.70, 0.0, 60, 0]],                     # the elevator
	"rome": ["Colosseo", [0.2, 0.95, 2.20, 0.20, 0.0, 60, -8], [1.3, 0.85, 1.90, 0.20, 0.0, 60, 4]],                   # from above, into the arena
	"paris": ["Eiffel", [5.2, 0.85, 0.045, 0.40, 0.0, 70, 0], [5.2, 0.40, 0.045, 0.58, 0.0, 88, 0]],                     # in between the legs
	"kigali": ["Convention", [2.0, 1.90, 0.40, 0.55, 0.0, 40, 0], [2.0, 0.85, 0.12, 0.50, 0.0, 66, 0]],                # low over the red earth
	"lisbon": ["ArcoAugusta", [0.0, 1.06, 0.08, 0.46, 0.0, 62, 0], [0.0, 0.30, 0.08, 0.36, 0.0, 86, 0]],               # through the arch
	"tokyo": ["Pagoda", [3.3, 0.42, 0.98, 0.84, 0.0, 46, 0], [3.3, 1.45, 0.80, 0.52, 0.0, 58, 0]],                     # back from the top roof
	"seoul": ["Gwanghwamun", [0.9, 1.50, 0.12, 0.45, 0.0, 58, 0], [0.9, 1.20, 1.45, 0.40, 0.0, 60, 0]],                # up over the roofs
	"sf": ["GGTower", [4.4, 1.00, 0.40, 0.50, 0.9, 62, 12], [5.3, 0.42, 0.46, 0.66, -0.5, 74, -12]],                   # past it on one wing
	"jakarta": ["Monas", [5.5, 0.42, 1.02, 0.92, 0.0, 52, 0], [4.2, 0.42, 1.02, 0.92, 0.0, 52, 0]],                    # round the flame
	"hongkong": ["PrismTower", [4.8, 0.95, 0.10, 0.02, 0.0, 60, 0], [4.8, 0.95, 0.10, 0.62, 0.0, 60, 0]],              # nose up
	"valparaiso": ["AscensorTop", [3.6, 1.70, 0.10, 0.30, -1.2, 60, -16], [4.1, 1.40, 1.20, 0.50, 0.0, 60, 0]],        # up the slope, as the cabin goes
	"melbourne": ["Flinders", [1.2, 0.95, 0.35, 0.45, -0.62, 56, 0], [0.9, 0.85, 0.35, 0.45, 0.30, 56, 0]],            # along the platforms
	"london": ["BigBen", [5.2, 1.15, 0.50, 0.55, 0.0, 62, 0], [5.2, 1.05, 0.62, 0.72, 0.0, 23, 0]],                    # what time is it
	"montreal": ["Olympic", [2.7, 0.62, 0.05, 0.16, -0.32, 70, 0], [2.9, 0.62, 0.05, 0.84, 0.16, 70, 0]],              # up along the arm
	"milan": ["Duomo", [5.2, 1.15, 0.78, 0.60, 0.0, 60, 0], [5.2, 0.62, 0.92, 0.62, 0.0, 66, 0]],                      # over the spires
	"pittsburgh": ["GlassCastle", [6.8, 0.52, 0.03, 0.72, 0.0, 86, 0], [6.8, 1.10, 0.10, 0.50, 0.0, 62, 0]],           # stepping back to see it all
	"bogota": ["Monserrate", [0.8, 1.15, 0.80, 0.45, 0.0, 58, -4], [2.2, 1.25, 0.60, 0.45, 0.0, 58, 4]]}               # round the hilltop
const CREW := ["curb", "fork", "dolly", "lead", "tail", "face"]

var cup: String
var stops: Array[Race] = []          # a city each, off the stage until its turn
var home: City                       # the first one again: that is where the first race is
var at := -1                         # where we are. Cup.RACES: on the card
var card_: CupCard
var medal := GearView.new(Vector2i(576, 864))
var _voice := AudioStreamPlayer.new()
var _said := false
var came := FROM                     # when this city came on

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
		var x := 16.0 - 200.0 * pow(maxf(0.0, 1.0 - (on.t - on.came) * 9.0), 2.0)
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
		r.riders = SEVERAL if MEET[k] else FEW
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
	var now := 0
	var since := t - FROM                                      # bars into this city
	while now < Cup.RACES and since >= SHOT * (1 + MEET[now]):
		since -= SHOT * (1 + MEET[now])
		now += 1
	if now != at:
		at = now
		came = t - since
		if at < Cup.RACES: _enter(at)
		else: _show_card()
	if at == Cup.RACES:
		_card((t - CARD) * BAR)
		return
	var next: String = "sight" if since < SHOT else CREW[(at / 2 + Cup.IDS.find(cup) * 7 / 2) % CREW.size()]
	if next != shot:
		if next == "sight":
			shot = next
			who = race.player
		else: _cut([next, came + SHOT, SHOT])
	clock = t * BAR
	if shot == "sight": _sight(SETS[CityMap.city], clampf(since / SHOT, 0.0, 1.0))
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
	var wide := maxf(box.size.x, box.size.z)
	var e := lerpf(k, smoothstep(0.0, 1.0, k), 0.4)
	var p: Array = range(7).map(func(i: int) -> float: return lerpf(s[1][i], s[2][i], e))
	var out := Vector3(sin(p[0] * TAU / 8.0), 0.0, cos(p[0] * TAU / 8.0))
	var from: Vector3 = box.get_center() + out * maxf(tall, wide * 0.85) * p[1]
	from.y = maxf(foot + tall * p[2], CityMap.height(Vector2(from.x, from.z)) + 2.2)
	var to: Vector3 = box.get_center() + Vector3(out.z, 0.0, -out.x) * wide * p[4]
	to.y = foot + tall * p[3]
	race.cam.near = 0.25
	race.cam.fov = p[5]
	race.cam.look_at_from_position(from, to)
	race.cam.rotate_object_local(Vector3.BACK, deg_to_rad(p[6]))
