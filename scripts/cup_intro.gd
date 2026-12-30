class_name CupIntro extends Film
## The way into a cup, once each time you start one: a landmark in each of its six cities, and then the title card.
## Everything is built before the first shot, so nothing holds up a cut. It runs on the last bars of the opening film's song: the card lands on its last hit.

const SHOT := 0.75                   # bars a city, which is three beats: about a second
const CARD := Film.LOGO
const FROM := CARD - SHOT * Cup.RACES      # bars into intro.wav
const FEW := 2                       # riders in each, somewhere in the streets

## The landmark, and the first and the last picture of it. No two are filmed alike, and none the way its city's own flyover does it. Boldly, but not fast:
## the picture turns no quicker than 26 degrees a second, which is about what the flyovers do. Above that people get dizzy. Every picture is
## [from where (eighths of a turn round it, 0 = from the south, 2 = from the east), how far off (shares of its height, or of its width if that is more),
## how high (shares of its height), how high it looks, how far to the right of it (shares of its width), lens, tilt in degrees].
const SETS := {
	"austin": ["Capitol", [-0.45, 0.84, 0.955, 0.84, 0.00, 45, 0], [-0.45, 1.16, 0.195, 0.54, 0.00, 57, 0]],            # down from the dome
	"cdmx": ["Angel", [0.72, 0.42, 0.05, 0.68, 0.00, 76, 1.6], [1.22, 0.42, 0.05, 0.70, 0.00, 76, -1.3]],               # round its feet
	"la": ["RecordStack", [7.24, 1.23, 0.624, 0.60, 1.04, 58, 0], [7.07, 1.17, 0.694, 0.60, -0.58, 58, 0]],             # sideways, past the letters on the hill
	"nyc": ["Chrysler", [1.00, 0.39, 0.892, 0.82, 0.00, 68, 0], [1.00, 0.37, 0.748, 0.84, 0.00, 68, 0]],                # a dive down its side
	"tucson": ["Courthouse", [2.10, 0.80, 1.41, 0.58, 0.00, 62, 0], [2.10, 0.97, 0.706, 0.56, 0.00, 62, 0]],            # out of the sky and onto the lawn
	"seattle": ["SpaceNeedle", [0.30, 0.23, 0.02, 0.85, 0.00, 78, -8], [0.30, 0.18, 0.02, 0.89, 0.00, 78, 8]],          # from the foot, turning
	"barcelona": ["Sagrada", [5.20, 0.80, 0.06, 0.71, 0.00, 36, 0], [5.20, 0.80, 0.06, 0.61, 0.00, 52, 0]],             # the crane, and then the rest of it
	"warsaw": ["Palac", [0.40, 1.00, 0.12, 0.40, 0.00, 60, 0], [0.40, 1.00, 0.784, 0.64, 0.00, 60, 0]],                 # the elevator
	"rome": ["Colosseo", [0.53, 0.92, 2.11, 0.20, 0.00, 60, -2.9], [1.01, 0.88, 1.978, 0.20, 0.00, 60, 0.6]],           # from above, into the arena
	"paris": ["Eiffel", [5.20, 0.76, 0.045, 0.44, 0.00, 74, 0], [5.20, 0.47, 0.045, 0.55, 0.00, 85, 0]],                # in between the legs
	"kigali": ["Convention", [2.00, 1.26, 0.22, 0.52, 0.00, 55, 0], [2.00, 0.88, 0.128, 0.50, 0.00, 65, 0]],           # low over the red earth
	"lisbon": ["ArcoAugusta", [0.00, 0.83, 0.08, 0.43, 0.00, 69, 0], [0.00, 0.51, 0.08, 0.39, 0.00, 79, 0]],            # through the arch
	"tokyo": ["Pagoda", [3.30, 0.78, 0.917, 0.73, 0.00, 50, 0], [3.30, 1.30, 0.827, 0.57, 0.00, 56, 0]],                # back from the top roof
	"seoul": ["Gwanghwamun", [0.90, 1.46, 0.32, 0.44, 0.00, 58, 0], [0.90, 1.30, 1.011, 0.42, 0.00, 59, 0]],            # up over the roofs
	"sf": ["GGTower", [4.70, 0.95, 0.38, 0.52, 0.40, 62, 7], [4.93, 0.82, 0.40, 0.54, 0.12, 62, -3]],                   # past it on one wing
	"jakarta": ["Monas", [5.11, 0.42, 1.02, 0.92, 0.00, 52, 0], [4.54, 0.42, 1.02, 0.92, 0.00, 52, 0]],                 # round the flame
	"hongkong": ["PrismTower", [4.80, 0.95, 0.10, 0.14, 0.00, 60, 0], [4.80, 0.95, 0.10, 0.57, 0.00, 60, 0]],           # nose up
	"valparaiso": ["AscensorTop", [3.73, 1.62, 0.375, 0.35, -0.90, 60, -8], [4.05, 1.43, 1.101, 0.48, -0.11, 60, -1]],  # up the slope, as the cabin goes
	"melbourne": ["Flinders", [1.09, 0.91, 0.35, 0.45, -0.30, 56, 0], [1.01, 0.89, 0.35, 0.45, -0.02, 56, 0]],          # along the platforms
	"london": ["BigBen", [5.20, 1.11, 0.548, 0.62, 0.00, 46, 0], [5.20, 1.07, 0.598, 0.69, 0.00, 30, 0]],               # what time is it
	"montreal": ["Olympic", [2.76, 0.62, 0.05, 0.36, -0.18, 70, 0], [2.85, 0.62, 0.05, 0.66, 0.04, 70, 0]],             # up along the arm
	"milan": ["Duomo", [5.20, 1.10, 0.794, 0.60, 0.00, 61, 0], [5.20, 0.67, 0.906, 0.62, 0.00, 65, 0]],                 # over the spires
	"pittsburgh": ["GlassCastle", [6.80, 0.67, 0.048, 0.67, 0.00, 80, 0], [6.80, 1.02, 0.091, 0.53, 0.00, 65, 0]],      # stepping back to see it all
	"bogota": ["Monserrate", [1.22, 1.18, 0.74, 0.45, 0.00, 58, -1.1], [1.78, 1.22, 0.66, 0.45, 0.00, 58, 1.1]]}        # round the hilltop

var cup: String
var stops: Array[Race] = []          # a city each, off the stage until its turn
var home: City                       # the first one again: that is where the first race is
var at := -1                         # where we are. Cup.RACES: on the card
var card_: CupCard
var medal := GearView.new(Vector2i(576, 864))
var _voice := AudioStreamPlayer.new()
var _said := false

const OUT := 0.2                      # seconds, lights out


## Over the pictures: where this is.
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
		var x := 16.0 - 200.0 * pow(maxf(0.0, 1.0 - fmod(on.t - CupIntro.FROM, CupIntro.SHOT) * 9.0), 2.0)
		var place: String = CityMap.level.NAME
		var wide := big_width(place, 2.0, "name")
		draw_rect(Rect2(x - 6, H - 46, wide + 12, 19), c)
		big(place, Vector2(x, H - 36.5), 2.0, Color("1c1226"), 0, "name", 0.0, false)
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
		r.riders = FEW
		r.rules = Game.DIFFICULTY[1][1].duplicate()
		r.rules.traffic = int(r.rules.traffic * 0.4)
		r.rules.bars = 1
		r.spot = {"at": place(city_, DEMOS[city_][0], DEMOS[city_][1]) + 12.0, "speed": 13.0, "rows": CHASE}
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
	var now := mini(int((t - FROM) / SHOT), Cup.RACES)
	if now != at:
		at = now
		if at < Cup.RACES: _enter(at)
		else: _show_card()
	if at == Cup.RACES:
		_card((t - CARD) * BAR)
		return
	clock = t * BAR
	_sight(SETS[CityMap.city], clampf((t - FROM) / SHOT - at, 0.0, 1.0))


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
	var p: Array = range(7).map(func(i: int) -> float: return lerpf(s[1][i], s[2][i], k))      # already under way at the cut, and still at the next: no jerks
	var out := Vector3(sin(p[0] * TAU / 8.0), 0.0, cos(p[0] * TAU / 8.0))
	var from: Vector3 = box.get_center() + out * maxf(tall, wide * 0.85) * p[1]
	from.y = maxf(foot + tall * p[2], CityMap.height(Vector2(from.x, from.z)) + 2.2)
	var to: Vector3 = box.get_center() + Vector3(out.z, 0.0, -out.x) * wide * p[4]
	to.y = foot + tall * p[3]
	race.cam.near = 0.25
	race.cam.fov = p[5]
	race.cam.look_at_from_position(from, to)
	race.cam.rotate_object_local(Vector3.BACK, deg_to_rad(p[6]))
