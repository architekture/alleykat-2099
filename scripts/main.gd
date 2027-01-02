extends Node
## Swaps between the film, the title, the garage and the races, and owns the full-screen PS1 post pass.
## First the credits. Left alone it goes round like an arcade cabinet: film, title, demo race, title, demo race, title, film ...

const SHOW := ["film", "demo", "demo"]     # what the title screen gives way to, in turn
const PATIENCE := 30.0                     # seconds on the title before it does
const LOOPING := 15.0                      # the same, once a demo has come and gone and nobody is there
const DEMO := 45.0                         # seconds of demo race
const DARK := 1.0                          # seconds of black before the credits in fullscreen: Windows may blink while it hands over the screen, and on black nobody sees it

var screen: Node
var show := 0
var idle := 0.0                            # seconds on the title with nothing pressed
var patience := PATIENCE
var _deck := []                            # cities left to demo before any comes up twice
var _calm := 0.0                           # a stick pushed over counts once, not all the way there and back
var _busy := false                         # loading


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var layer := CanvasLayer.new()
	layer.layer = 0                       # under the HUD so text stays crisp
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/post.gdshader")
	r.material = m
	layer.add_child(r)
	add_child(layer)
	Game.open_window()
	if not "--test" in Game.args: Game.fetch()
	if "--race" in Game.args: race.call_deferred("--autopilot" in Game.args)
	elif show == 0:                                               # switched on: whose game it is, then the film
		var c := Credits.new()
		c.finished.connect(attract)
		if Game.filled(): c.t = -DARK
		_swap(c)
	else: attract()


func _swap(n: Node) -> void:
	get_tree().paused = false
	Game.duck(0.0)
	if screen:
		screen.process_mode = Node.PROCESS_MODE_DISABLED      # not one more step: the map under it is about to change
		screen.queue_free()
	get_tree().physics_interpolation = false                   # the film may still have it on, and what is built under it can freeze half moved
	screen = n
	screen.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(n)


func menu(page: String) -> void:
	var m := Menu.new()
	m.page = page
	m.start.connect(race.bind(false, true))
	m.exit.connect(Game.leave)
	m.finale.connect(ending)
	idle = 0.0
	_swap(m)
	Game.music("menu")


func race(autopilot := false, flyover := false) -> void:
	if screen is Race and not screen.over: screen.walk_out()
	var cup := "" if autopilot else Cup.now()
	if cup:
		if Cup.done(cup) == Cup.RACES:                          # you left before the medals
			standings()
			return
		var fresh := flyover and not Cup.started(cup)
		Cup.enter(cup)
		Game.level = CityMap.LEVELS.find(Cup.city(cup))
		if fresh:
			_open_cup(cup)
			return
	var r := Race.new(autopilot, flyover)
	r.cup = cup
	r.done.connect(_on_race)
	if not (screen is Race and screen.level == r.level):
		_open(r)
		return
	_busy = true
	await get_tree().process_frame
	r.city = screen.city                    # once more: the same city, everybody back to the start
	screen.remove_child(r.city)
	_swap(r)
	_busy = false


## You just signed up: a look at all six cities, the title card, and on into the first race. Its streets are standing already.
func _open_cup(cup: String) -> void:
	_busy = true
	var card := Loading.new(Game.level, false, cup)
	add_child(card)
	for k in 2: await get_tree().process_frame
	var i := CupIntro.new(cup)
	_swap(i)
	await i.build(card.breathe)
	while card.showing() or Game.fetching(): await get_tree().process_frame
	card.queue_free()
	i.finished.connect(_first_race.bind(cup))
	i.roll()
	_busy = false


## The last gold is yours: the party, and the credits. And home.
func ending() -> void:
	_busy = true
	var card := Loading.new(Game.level, false, "", true)
	add_child(card)
	for k in 2: await get_tree().process_frame
	var e := Ending.new()
	_swap(e)
	await e.build(card.breathe)
	while card.showing() or Game.fetching(): await get_tree().process_frame
	card.queue_free()
	e.finished.connect(menu.bind("garage"))
	e.roll()
	_busy = false


func _first_race(cup: String) -> void:
	var r := Race.new(false, true)
	r.cup = cup
	r.done.connect(_on_race)
	r.city = screen.home
	screen.home = null
	CityMap.load_level(r.level)
	Weld.forget()
	_swap(r)


## Building a city takes a moment: the loading screen stays up until it has been drawn once.
func _open(r: Race) -> void:
	_busy = true
	var card := Loading.new(r.level, r.mode == Race.DEMO)
	add_child(card)
	for k in 2: await get_tree().process_frame
	var site := Node3D.new()
	_swap(site)
	CityMap.load_level(r.level)
	Weld.forget()
	var city := City.new()
	site.add_child(city)
	await city.build(card.breathe)
	site.remove_child(city)
	r.city = city
	_swap(r)
	get_tree().paused = true
	await city.rehearse()
	while card.showing() or Game.fetching(): await get_tree().process_frame
	get_tree().paused = false
	card.queue_free()
	_busy = false


## Nobody is playing: put something on.
func attract() -> void:
	var what: String = SHOW[show % SHOW.size()]
	show += 1
	if what == "film":
		var f := Film.new()
		f.finished.connect(_curtain.bind(PATIENCE if show == 1 else LOOPING))
		_swap(f)
		return
	if _deck.is_empty():
		_deck = CityMap.LEVELS.duplicate()
		_deck.shuffle()
	var city: String = _deck.pop_back()
	_open(Film.demo(city))


func _curtain(wait: float) -> void:
	patience = wait
	menu("title")


func _attracting() -> bool:
	return screen is Film and not screen is CupIntro and not screen is Ending or screen is Race and screen.mode == Race.DEMO


func _input(e: InputEvent) -> void:
	PixelUI.watch(e)
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and screen is Race and screen.mode == Race.PLAY and (screen.hud.paused or screen.over or screen.watching()):
		get_viewport().set_input_as_handled()
		screen.hud.ui.click()
		return
	if e is InputEventKey and e.physical_keycode == KEY_F11:
		if e.pressed and not e.echo: Game.toggle_fullscreen()
		get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadMotion and _calm > 0.0 or not Game.any_press(e): return
	var title: bool = screen is Menu and screen.page == "title" and screen.leave < 0
	var showing: bool = screen is Credits or screen is CupIntro or screen is Ending or screen is Race and screen.fly != null      # skipped a piece at a time
	if title: idle = 0.0                                    # what it does there is up to the menu
	if _busy or not (showing or _attracting()): return
	if e is InputEventJoypadMotion: _calm = 0.6
	get_viewport().set_input_as_handled()
	if screen is Credits: screen.skip()
	elif showing: screen.land()
	else:
		_curtain(PATIENCE)
		screen.mash = Menu.MASH


func _on_race(action: String) -> void:
	match action:
		"retry":
			if screen.cup:
				Cup.again(screen.cup)
				Save.write()
			race()
		"standings":
			Cup.amend(screen.cup, screen.order())
			Save.write()
			standings()
		"garage": menu("garage")


## How the cup stands, between two races and after the last one.
func standings() -> void:
	var s := Standings.new(Cup.now())
	s.onward.connect(race.bind(false, true))
	s.leave.connect(func() -> void:
		if s.finale(): ending()
		else: menu("garage"))
	_swap(s)
	Game.music("slots")


func _on_pause_menu(i: int) -> void:
	if i < 0:
		_pause(false)
		return
	Game.sfx("select", -6.0)
	match screen.hud.choices()[i]:
		"RESTART": race()
		"SKIP SONG":                                          # and stay: the next one may be no better
			screen.next_song()
			screen.hud.row = i
		"GARAGE":
			screen.walk_out()
			menu("garage")


func _pause(on: bool) -> void:
	get_tree().paused = on
	screen.hud.paused = on
	screen.hud.row = 0
	if not screen.hud.picked.is_connected(_on_pause_menu): screen.hud.picked.connect(_on_pause_menu)


func _process(dt: float) -> void:
	_calm = maxf(0.0, _calm - dt)
	if _busy: return
	if screen is Menu and screen.page == "title":
		idle = 0.0 if screen.leave >= 0 else idle + dt
		if idle > patience: attract()
	if not (screen is Race): return
	if screen.mode == Race.DEMO:
		if screen.age > DEMO or screen.over_time > 8.0: _curtain(LOOPING)
		return
	if screen.over or screen.watching() or screen.fly or screen.landed == Engine.get_process_frames(): return      # what skipped the flyover does not pause the race too
	var on := func(a: String) -> bool: return Input.is_action_just_pressed(a)
	if not get_tree().paused:
		if on.call("pause"): _pause(true)
	elif on.call("menu_up") or on.call("menu_down"):
		screen.hud.row = posmod(screen.hud.row + (-1 if on.call("menu_up") else 1), screen.hud.choices().size())
		Game.sfx("blip", -8.0)
	elif on.call("accept"): _on_pause_menu(screen.hud.row)
	elif on.call("quit_race"): _on_pause_menu(screen.hud.choices().find("GARAGE"))
	elif on.call("pause") or on.call("back"): _pause(false)
