extends Node
## Plays the game to Godot's movie writer and says when it is done. Run it with tools/record.sh, which makes the MP4.
## film (with the credits) | demo <city> | attract (credits, film, title, demo, title, demo, title, film, title)
## ending (the party and the credits, from the loading card on)
## flyovers (the way into every city, one after another)
const TITLE := 4                              # seconds of the last title screen in attract
const LANDED := 24                            # frames of the grid after each flyover

var what: String = Game.args[0]
var main: Node
var was: Node
var shot := ""
var frame := 0
var films := 0
var stop := -1
var city := -1                                # which flyover
var cuts := 0
var worst := 0.0                              # seconds between a cut and its beat


func _ready() -> void:
	process_priority = 1000                   # look after everything else has moved
	main = load("res://scenes/main.tscn").instantiate()
	if what == "demo":
		main.show = 1                         # past the credits and the film
		main._deck = [Game.args[1]]
	add_child(main)
	main.set_process_input(false)             # a stray key must not skip anything
	if what == "flyovers": _next_city()
	if what == "ending": main.ending()


func _next_city() -> void:
	city += 1
	Game.level = city
	main._swap(Race.new(false, true))


func _process(_dt: float) -> void:
	frame += 1
	if not DisplayServer.window_can_draw():   # covered or minimised: macOS stops the drawing, and the video would freeze
		(func() -> void: RenderingServer.force_draw(false, 1.0 / 60.0)).call_deferred()      # last thing in the frame, as usual
	var s: Node = main.screen
	if s != was:
		was = s
		if s is Film: films += 1
		print("REC %6.2f  %s" % [frame / 60.0, "credits" if s is Credits else "film" if s is Film else "title" if s is Menu else ("flyover " if city >= 0 else "demo ") + CityMap.city])
		if s is Menu and what != "attract": stop = frame
		elif s is Menu and films == 2: stop = frame + 60 * TITLE
	if s is Film and not s is Ending and s.shot != shot:
		shot = s.shot
		if s.card == "" and shot != "":
			cuts += 1
			worst = maxf(worst, absf(Game._music.get_playback_position() - s._from * Film.BAR))
	if city >= 0 and s.landed >= 0 and Engine.get_process_frames() == s.landed + LANDED:
		if city + 1 < CityMap.LEVELS.size(): _next_city()
		else: stop = frame
	if frame == stop:
		if cuts: print("REC %d cuts, furthest from the beat: %.0f ms" % [cuts, worst * 1000])
		print("REC DONE %d" % frame)
		get_tree().quit()
