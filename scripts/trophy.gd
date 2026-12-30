class_name Trophy
## What the first three take home: one thing for every city, out of a thrift store or somebody's garage, on a base that is taller the better you did, sprayed gold, silver or bronze, with a sticker over whatever it was for. Models: tools/trophy_models.py.

const TH := ["", "1ST", "2ND", "3RD"]
const METAL := [Color.BLACK, Color("ffc832"), Color("d4dcec"), Color("d8803c")]
const SPRAY := ["", "shine_gold", "shine_silver", "shine_bronze"]
const CLOTH := "shine_gold#b8aeaa"             # as in tools/trophy_people.py
const FRONT := 0.060                            # how far the front of every base is from the middle
const STICKER := Vector2(0.114, 0.076)
const FONT := preload("res://assets/fonts/PermanentMarker.ttf")
# what each city's stands on, what color its columns are, and what there is to say about it
const CITIES := {
	"austin": ["Shed", "ffffff", "IT WAS A CONE. IT'S STILL A CONE."],
	"tucson": ["Shed", "ffffff", "SOLID COPPER. DOESN'T NEED WATER."],
	"sf": ["Club", "f0a828", "DON'T TRY THIS ON A HILL."],
	"montreal": ["Shop", "2a68e8", "SOMEBODY'S MOM KEPT THIS FOR YEARS."],
	"seattle": ["Shed", "ffffff", "THE OTHER ONE LEAKS."],
	"tokyo": ["Bin", "ffffff", "NOT PLUGGED INTO ANYTHING."],
	"barcelona": ["Shop", "e02838", "UNDER EIGHTS. STILL COUNTS."],
	"london": ["Club", "2a9a58", "NOBODY EVER FOUND THE DART."],
	"milan": ["Club", "e8508a", "THIS SEASON'S COLOR."],
	"bogota": ["Shop", "f0a828", "WRONG WHEELS. RIGHT ATTITUDE."],
	"melbourne": ["Bin", "ffffff", "THE CABLE TIES ARE FOR THE MAGPIES."],
	"jakarta": ["Shop", "e02838", "A FASTER SPORT THAN YOURS."],
	"cdmx": ["Shed", "ffffff", "IT SQUEAKS."],
	"paris": ["Shop", "2a68e8", "IT WAS FOR KARATE. IT'S YOURS NOW."],
	"nyc": ["Shed", "ffffff", "HE WAS HERE FIRST."],
	"warsaw": ["Shop", "e02838", "SOMEBODY'S AUNT WAS REALLY GOOD."],
	"lisbon": ["Club", "2a68e8", "IT LIVED ON A FRIDGE."],
	"pittsburgh": ["Bin", "ffffff", "NUTS, BOLTS AND A LUNCH BREAK."],
	"kigali": ["Shop", "2a9a58", "FINALLY. ONE WITH A BIKE."],
	"seoul": ["Shop", "a03ae0", "THIS WAY UP."],
	"hongkong": ["Bin", "ffffff", "WIND IT UP. IT'S OFF THE SHELF IN SECONDS."],
	"valparaiso": ["Club", "e02838", "BEST IN SHOW. DON'T ASK WHICH."],
	"la": ["Bin", "ffffff", "LANDED IT. ONCE."],
	"rome": ["Club", "a03ae0", "SLEPT THROUGH THE WHOLE RACE."],
}


## Standing on its origin, facing +Z.
static func make(place: int, level: int) -> Node3D:
	var city: String = CityMap.LEVELS[level]
	var all := Node3D.new()
	var base := _part("%s%d" % [CITIES[city][0], place], place, Color(CITIES[city][1]))
	all.add_child(base)
	all.add_child(_part("Plaque_" + city, place))
	var top := _part("Top_" + city, place)
	top.position.y = base.mesh.get_aabb().end.y - 0.001
	all.add_child(top)
	all.set_meta("tall", top.position.y + top.mesh.get_aabb().end.y)
	var sticker := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = STICKER
	sticker.mesh = q
	sticker.material_override = Psx.mat("sticker_%d" % place)
	sticker.position = Vector3(-0.012, 0.045, FRONT + 0.003)
	sticker.rotation.z = [0.0, 0.07, -0.09, 0.05][place]      # by hand, in a hurry
	all.add_child(sticker)
	_write(sticker, TH[place], 0.0018, 0.0185)
	_write(sticker, CityMap.info(level).NAME, -0.019, 0.0155)
	return all


static func says(level: int) -> String:
	return CITIES[CityMap.LEVELS[level]][2]


## One piece of it, sprayed for this place. tape: the color of the columns.
static func _part(object: String, place: int, tape := Color.WHITE) -> MeshInstance3D:
	var tints := {"oil_prism": tape}
	for who in Riders.ids(): tints["shine_face_" + who] = METAL[place]
	return Psx.part("trophies", object, {"shine_gold": SPRAY[place], CLOTH: CLOTH.replace(SPRAY[1], SPRAY[place])}, tints)


## A line in marker, as big as fits.
static func _write(on: Node3D, words: String, y: float, tall: float) -> void:
	var l := Label3D.new()
	l.text = words
	l.font = FONT
	l.font_size = 48
	l.outline_size = 0
	l.modulate = Color("1c1226")
	l.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	l.pixel_size = minf(tall / 34.0, STICKER.x * 0.9 / FONT.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 48).x)
	l.position = Vector3(0, y, 0.0006)
	on.add_child(l)
