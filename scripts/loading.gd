class_name Loading extends CanvasLayer
## While a city is being built: its name on a wall in marker, one remark, and you, already on your way there.

const LEAST := 1.5                 # seconds it stays, to be read
const LAZY := 12                   # milliseconds of building between two pictures
const DAY := {0: ["ff9a5a", "a04a9a", "2a1c5a"], 1: ["ffb060", "dc5650", "58285e"], 2: ["e8a898", "a86a90", "3a3468"]}      # low, mid, high for the skies that Psx.MOODS has no colors for
const REMARKS := {
	"austin": "WATCH FOR BATS. AND SCOOTERS.", "tucson": "DRINK SOMETHING. ANYTHING.", "sf": "IT'S UPHILL. BOTH WAYS.", "montreal": "THE POTHOLES HAVE SENIORITY.", "seattle": "IT'S ONLY RAIN.",
	"tokyo": "KEEP LEFT. KEEP UP.", "barcelona": "THE CHURCH ISN'T DONE. NEITHER ARE YOU.", "london": "LEFT. THE OTHER LEFT.", "milan": "TRAM TRACKS EAT SKINNY TIRES.", "bogota": "BREATHE LATER.",
	"melbourne": "PACK FOR ALL FOUR SEASONS.", "jakarta": "THERE'S A GAP. THERE'S ALWAYS A GAP.", "cdmx": "THIN AIR. THICK TRAFFIC.", "paris": "COBBLES. SORRY ABOUT YOUR HANDS.", "nyc": "NOBODY IS GOING TO MOVE.",
	"warsaw": "WIDE ROADS. WIDER TRAMS.", "lisbon": "UP IS PRETTY. DOWN IS FAST.", "pittsburgh": "BRING LOW GEARS.", "kigali": "SAVE SOMETHING FOR THE COBBLES.", "seoul": "THE RIVER IS THE EASY PART.", "hongkong": "THE ESCALATOR IS NOT FOR YOU.", "valparaiso": "THE DOGS KNOW THE RACING LINE.", "la": "FOUR MILES. ALLOW TWO HOURS. OR RIDE.", "rome": "NOTHING IS EVER FINISHED. LOOK AT THE STADIUM."}

const TRIPS := {"flat": "SIX CITIES. ONE WALLET. EMPTY.", "rolling": "PACK AN ADAPTER. AND A FLASHLIGHT.", "hills": "THE VIEWS ARE FREE. THE LEGS ARE NOT.", "grime": "WASH NOTHING. TRUST NOBODY."}

var t := 0.0
var level: int
var demo: bool
var cup: String                    # all of its cities at once, see CupIntro
var party := false                 # or none of them: see Ending
var rider := GearView.new(GearView.WIDE)
var _ui := Picture.new()
var _since := 0
var _last := 0


class Picture extends PixelUI:
	const ROAD := 214.0            # where the wall ends
	const SUN := Vector2(366, 146)
	const EDGE := 146.0            # where the sky changes color
	const DOT := 6.0
	const WHEEL := Vector2(340, 254)
	const LAMPS := [PixelUI.YEL, PixelUI.HOT, PixelUI.CYAN]
	var show: Loading

	func _draw() -> void:
		var id: String = CityMap.LEVELS[show.level]
		var mood: int = CityMap.info(show.level).MOOD
		var sky: Array = Loading.DAY[mood] if Loading.DAY.has(mood) else [Psx.MOODS[mood].low, Psx.MOODS[mood].mid, Psx.MOODS[mood].high]
		var low := Color(sky[0])
		var mid := Color(sky[1])
		var high := Color(sky[2])
		draw_rect(Rect2(Vector2.ZERO, size), high)
		draw_rect(Rect2(0, EDGE, size.x, size.y), mid)
		_dots(high, EDGE, 7)
		draw_circle(SUN, 74, low)
		draw_rect(Rect2(0, ROAD, size.x, size.y - ROAD), high.darkened(0.55))
		for k in 7:                                                          # the line in the middle of the road goes by
			draw_rect(Rect2(k * 90.0 - fmod(show.t * 110.0, 90.0), ROAD + 12, 44, 3), low)
		draw_texture_rect(show.rider.get_texture(), Rect2(SUN.x - 118, ROAD + 21 - 138, 236, 137.4), false)
		var place: String = CityMap.info(show.level).NAME if show.cup == "" else Cup.ALL[show.cup].REGION
		if show.party: place = "MY PLACE"
		var tall := minf(5.2, 5.2 * 290.0 / big_width(place, 5.2, "name"))
		big(place, Vector2(20, 62), tall, INK, 0, "name", -0.045)
		var said: PackedStringArray = ("BRING CUPS. BRING EVERYBODY." if show.party else Loading.REMARKS[id] if show.cup == "" else Loading.TRIPS[show.cup]).replace(". ", ".\n").split("\n")
		for k in said.size(): big(said[k], Vector2(24, 100 + k * 21), minf(2.2, 2.2 * 250.0 / big_width(said[k], 2.2, "name")), low.lightened(0.45), 0, "name", -0.045)
		var at := fmod(show.t * 0.55, LAMPS.size())
		var lamp: Color = LAMPS[int(at)].lerp(LAMPS[(int(at) + 1) % LAMPS.size()], smoothstep(0.3, 1.0, fmod(at, 1.0)))
		_ring(WHEEL, 8.0, show.t * 3.0, lamp)
		txt("DEMO RACE" if show.demo else "NOW LOADING", WHEEL.x + 14, WHEEL.y - 10, lamp, 2, 0, "loud")

	## Printed dots along an edge, smaller the further down.
	func _dots(c: Color, y: float, rows: int) -> void:
		for j in rows:
			for i in ceili(size.x / DOT) + 1:
				draw_circle(Vector2((i + 0.5 * (j % 2)) * DOT, y + j * DOT * 0.8), DOT * 0.62 * (1.0 - float(j) / rows), c)

	## A chainring.
	func _ring(at: Vector2, r: float, turn: float, c: Color) -> void:
		draw_arc(at, r - 1.5, 0, TAU, 24, c, 2.0)
		for k in 12:
			var way := Vector2.from_angle(turn + k * TAU / 12)
			draw_line(at + way * (r - 1.0), at + way * (r + 1.5), c, 1.6)
		for k in 5: draw_line(at, at + Vector2.from_angle(turn + k * TAU / 5) * (r - 2.0), c, 1.4)
		draw_circle(at, 2.0, c)


func _init(p_level: int, p_demo := false, p_cup := "", p_party := false) -> void:
	party = p_party
	level = p_level
	cup = p_cup
	demo = p_demo
	layer = 5


func _ready() -> void:
	add_child(rider)
	rider.show_all("WHO", Game.outfit())
	rider.spin = false
	rider.turn = 1.5 * PI + 0.08
	rider.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_ui.show = self
	add_child(_ui)
	_last = Time.get_ticks_msec()
	_since = _last


func _process(dt: float) -> void:
	t += minf(dt, 0.05)                    # building holds things up now and then: carry on from where we were
	_ui.queue_redraw()


## Still to be read? By the clock, because t stands still whenever the picture does; or by t, where the game runs faster than the clock.
func showing() -> bool:
	return t < LEAST and Time.get_ticks_msec() - _since < LEAST * 1000


## Builders call this between two pieces of work.
func breathe() -> void:
	if Time.get_ticks_msec() - _last < LAZY: return
	await get_tree().process_frame
	_last = Time.get_ticks_msec()
