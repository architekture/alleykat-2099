extends Node
## Swaps between the film, the title, the garage and the races, and owns the full-screen PS1 post pass.
## First the credits. Left alone it goes round like an arcade cabinet: film, title, demo race, title, demo race, title, film ...

const SHOW := ["film", "demo", "demo"]     # what the title screen gives way to, in turn
const PATIENCE := 30.0                     # seconds on the title before it does
const LOOPING := 15.0                      # the same, once a demo has come and gone and nobody is there
const DEMO := 45.0                         # seconds of demo race

var screen: Node
var show := 0
var idle := 0.0                            # seconds on the title with nothing pressed
var patience := PATIENCE
var _deck := []                            # cities left to demo before any comes up twice
var _calm := 0.0                           # a stick pushed over counts once, not all the way there and back
var _tag: PixelUI                          # which font is on
var _tag_t := 0.0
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
	if "--race" in Game.args: race.call_deferred("--autopilot" in Game.args)
	elif show == 0:                                               # switched on: whose game it is, then the film
		var c := Credits.new()
		c.finished.connect(attract)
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
	m.exit.connect(get_tree().quit)
	idle = 0.0
	_swap(m)
	Game.music("menu")


func race(autopilot := false, flyover := false) -> void:
	var r := Race.new(autopilot, flyover)
	r.done.connect(_on_race)
	_open(func() -> Race: return r, "NOW LOADING", "")


## Loading a city takes a moment: say so first.
func _open(make: Callable, big: String, small: String) -> void:
	_busy = true
	var wait := PixelUI.new()
	var l := CanvasLayer.new()
	l.layer = 5
	l.add_child(wait)
	add_child(l)
	wait.draw.connect(func() -> void:
		wait.draw_rect(Rect2(Vector2.ZERO, wait.size), Color(0.05, 0.02, 0.09))
		wait.txt(big, wait.size.x / 2, wait.size.y / 2 - 10, PixelUI.YEL, 3, 1)
		wait.txt(small, wait.size.x / 2, wait.size.y / 2 + 20, PixelUI.CYAN, 1, 1))
	await get_tree().process_frame
	await get_tree().process_frame
	_swap(make.call())
	l.queue_free()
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
	_open(Film.demo.bind(city), "DEMO RACE", CityMap.info(CityMap.LEVELS.find(city)).PLACE)


func _curtain(wait: float) -> void:
	patience = wait
	menu("title")


func _attracting() -> bool:
	return screen is Film or screen is Race and screen.mode == Race.DEMO


## Tab: try the next small font on (while we are choosing).
func _looks() -> void:
	PixelUI.wear(PixelUI.look + 1)
	if _tag == null:
		var l := CanvasLayer.new()
		l.layer = 20
		_tag = PixelUI.new()
		_tag.draw.connect(func() -> void:
			_tag.draw_rect(Rect2(0, 0, _tag.size.x, 13), Color.BLACK)
			_tag.txt("TAB  FONT %d/%d: %s" % [PixelUI.look + 1, PixelUI.SMALL.size(), PixelUI.SMALL[PixelUI.look][0]], _tag.size.x / 2, 2, PixelUI.YEL, 1, 1))
		l.add_child(_tag)
		add_child(l)
	_tag.visible = true
	_tag.queue_redraw()
	_tag_t = 2.5


func _input(e: InputEvent) -> void:
	PixelUI.watch(e)
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and screen is Race and screen.mode == Race.PLAY and (screen.hud.paused or screen.over):
		get_viewport().set_input_as_handled()
		screen.hud.ui.click()
		return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_TAB:
		_looks()
		get_viewport().set_input_as_handled()
		return
	if e is InputEventKey and e.physical_keycode == KEY_F11:
		if e.pressed and not e.echo: Game.toggle_fullscreen()
		get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadMotion and _calm > 0.0 or not Game.any_press(e): return
	var title: bool = screen is Menu and screen.page == "title"
	var showing: bool = screen is Credits or screen is Race and screen.fly != null      # skipped a piece at a time
	if _busy or not (title or showing or _attracting()): return
	if e is InputEventJoypadMotion: _calm = 0.6
	get_viewport().set_input_as_handled()
	if title:
		idle = 0.0
		screen.enter()
	elif screen is Credits: screen.skip()
	elif showing: screen.land()
	else: _curtain(PATIENCE)


func _on_race(action: String) -> void:
	match action:
		"retry": race()
		"garage": menu("garage")


func _on_pause_menu(i: int) -> void:
	if i < 0:
		_pause(false)
		return
	Game.sfx("select", -6.0)
	match Hud.PAUSE[i]:
		"RESTART": race()
		"SKIP SONG":                                          # and stay: the next one may be no better
			screen.next_song()
			screen.hud.row = i
		"GARAGE": menu("garage")


func _pause(on: bool) -> void:
	get_tree().paused = on
	screen.hud.paused = on
	screen.hud.row = 0
	if not screen.hud.picked.is_connected(_on_pause_menu): screen.hud.picked.connect(_on_pause_menu)


func _process(dt: float) -> void:
	_calm = maxf(0.0, _calm - dt)
	_tag_t -= dt
	if _tag and _tag_t <= 0.0: _tag.visible = false
	if _busy: return
	if screen is Menu and screen.page == "title":
		idle += dt
		if idle > patience: attract()
	if not (screen is Race): return
	if screen.mode == Race.DEMO:
		if screen.age > DEMO or screen.over_time > 8.0: _curtain(LOOPING)
		return
	if screen.over or screen.fly or screen.landed == Engine.get_process_frames(): return      # what skipped the flyover does not pause the race too
	var on := func(a: String) -> bool: return Input.is_action_just_pressed(a)
	if not get_tree().paused:
		if on.call("pause"): _pause(true)
	elif on.call("menu_up") or on.call("menu_down"):
		screen.hud.row = posmod(screen.hud.row + (-1 if on.call("menu_up") else 1), Hud.PAUSE.size())
		Game.sfx("blip", -8.0)
	elif on.call("accept"): _on_pause_menu(screen.hud.row)
	elif on.call("quit_race"): menu("garage")
	elif on.call("pause") or on.call("back"): _pause(false)
