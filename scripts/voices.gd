class_name Voices extends Node
## Everybody with something to say: the announcer, the other riders, and the drivers.
## Lines live in assets/voice/lines.json; each has a recording next to it called <group>_<number>.wav.

static var lines := {}
var race: Race
var hush := false                  # nobody says a word
var captions := {}                 # "ann" / "street" -> [text, colour, seconds left]
var _out := {"ann": AudioStreamPlayer.new(), "street": AudioStreamPlayer.new()}
var _weight := {"ann": 0, "street": 0}      # importance of the line being spoken now
var _last := {}                    # group -> line used last time
var _quiet := 3.0                  # seconds before anyone on the street may speak again
var _leech := 0.0                  # seconds until someone complains about being drafted again
var _taunt := 6.0                  # seconds until somebody nearby feels like talking
var _later := []                   # [seconds, callable]
var _place := 99
var _seen := 99                    # current place, and how long it has been that
var _held := 0.0
var _place_cd := 0.0
var _side := {}                    # rival -> ahead of us?


func _init(p_race: Race) -> void:
	race = p_race
	if lines.is_empty(): lines = (load("res://assets/voice/lines.json") as JSON).data
	for id in _out:
		add_child(_out[id])
		_out[id].volume_db = 1.0


func _exit_tree() -> void:
	Game.duck(0.0)


## One line, outside a race.
static func shout(p: AudioStreamPlayer, group: String) -> void:
	if lines.is_empty(): lines = (load("res://assets/voice/lines.json") as JSON).data
	if not ResourceLoader.exists(path(group, 0)): return
	p.stream = load(path(group, 0))
	p.bus = bus_of(group)
	p.volume_db = 2.0
	p.play()


static func path(group: String, i: int) -> String:
	return "res://assets/voice/%s_%d.wav" % [group, i]


## Which volume slider a line belongs to.
static func bus_of(group: String) -> String:
	return "ANNOUNCER" if group.begins_with("ann") else ("OPPONENTS" if group.begins_with("r") else "DRIVERS")


func _say(who: String, group: String, prefix: String, col: Color, volume := 0.0, pitch := 1.0) -> void:
	var list: Array = lines[group].lines
	var i := randi() % list.size()
	if i == _last.get(group, -1): i = (i + 1) % list.size()
	_last[group] = i
	if race.tape: race.tape.note("speak", [who, group, i, prefix, col, volume, pitch])
	speak(who, group, i, prefix, col, volume, pitch)


func speak(who: String, group: String, i: int, prefix: String, col: Color, volume: float, pitch: float) -> void:
	var p: AudioStreamPlayer = _out[who]
	var text := String(lines[group].lines[i]).get_slice("|", 0)
	var length := 0.6 + text.length() * 0.06
	p.stop()
	if ResourceLoader.exists(path(group, i)):                # a line you just typed in shows as a caption until it is recorded
		p.stream = load(path(group, i))
		p.bus = bus_of(group)
		p.volume_db = volume
		p.pitch_scale = pitch
		p.play()
		length = p.stream.get_length() / pitch
	captions[who] = [prefix + text, col, length + 0.5, Game.volumes[bus_of(group)] > 0]


func silence() -> void:
	captions.clear()
	for id in _out: _out[id].stop()


## A more important line cuts off a less important one.
func announce(group: String, importance: int) -> void:
	if hush or captions.has("ann") and importance < _weight.ann: return
	_weight.ann = importance
	_say("ann", group, "", PixelUI.YEL, 2.0)


## importance 1 = small talk, which waits its turn; 2 = you hit each other; 3 = somebody went down
func street(group: String, prefix: String, col: Color, dist: float, pitch: float, importance: int) -> void:
	if hush or race.over or (_quiet > 0.0 if importance == 1 else captions.has("street") and importance <= _weight.street): return
	_weight.street = importance
	_quiet = randf_range(4.0, 6.0)
	_say("street", group, prefix, col, 1.0 - dist * 0.5, pitch)


func rider(b: Bike, mood: String, importance := 1) -> void:
	if b.voice != "": street(b.voice + "_" + mood, b.racer + ": ", PixelUI.CYAN, b.pos.distance_to(race.player.pos), 1.0, importance)


## Somebody at the wheel. Whoever drives the steel truck is always the same kind of person.
func driver(car: Variant, mood := "", importance := 1) -> void:
	if not is_instance_valid(car): return
	var who := hash(car.get_instance_id())
	street("driver_" + mood + ("steel" if car.steel else "abc"[who % 3]), "DRIVER: ", Color("ffb03a"), minf(12.0, car.pos.distance_to(race.player.pos)), 1.0 if car.steel else 0.92 + (who / 7 % 17) * 0.01, importance)


## Somebody on the sidewalk. Women and men, old and young: Crowd.KINDS says who has which voice.
func person(who: Crowd.Ped, mood := "", importance := 1) -> void:
	var kind: Array = Crowd.KINDS[who.kind]
	street("ped_" + mood + kind[1], kind[0] + ": ", Color("ff9ad8"), minf(10.0, who.pos.distance_to(race.player.pos)), 0.94 + who.kind % 5 * 0.03, importance)


func later(t: float, f: Callable) -> void:
	_later.append([t, f])


func _physics_process(dt: float) -> void:
	for k in captions.keys():
		captions[k][2] -= dt
		if captions[k][2] <= 0.0: captions.erase(k)
	var heard := func(k: String) -> bool: return captions.has(k) and captions[k][3]      # no dip in the music for a voice you turned off
	if hush: return
	Game.duck(9.0 if race.paying() else 6.0 if heard.call("ann") else (3.0 if heard.call("street") else 0.0))
	if race.watching(): return
	_quiet = maxf(0.0, _quiet - dt)
	_place_cd = maxf(0.0, _place_cd - dt)
	for l in _later.duplicate():
		l[0] -= dt
		if l[0] <= 0.0:
			_later.erase(l)
			l[1].call()
	var p := race.player
	if race.over or race.time < 4.0 or not p.racing(): return
	var at := race.standings().find(p) + 1
	_held = _held + dt if at == _seen else 0.0
	_seen = at
	if _held > 0.8 and at != _place:                       # wait a moment, so trading places wheel to wheel is not a stutter
		if at < _place and at <= 3 and _place_cd <= 0.0:
			announce("ann_%d" % at, 1)
			_place_cd = 6.0
		_place = at
	_taunt -= dt
	_leech -= dt
	for b in race.bikes:
		if b == p or b.state != Bike.S.RIDE: continue
		var ahead := b.progress() > p.progress()
		var near := b.pos.distance_to(p.pos)
		if ahead and not _side.get(b, true) and near < 10.0 and randf() < 0.8: rider(b, "taunt")      # came past us
		elif _leech <= 0.0 and p.drafting and near < 4.5 and (b.pos - p.pos).dot(p.forward()) > 1.0:
			_leech = randf_range(10.0, 18.0)
			rider(b, "draft")
		elif _taunt <= 0.0 and near < 8.0:
			_taunt = randf_range(7.0, 13.0)
			rider(b, "taunt")
		_side[b] = ahead
