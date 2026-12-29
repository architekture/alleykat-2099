class_name Flyover
## The way into a race from the garage: two of the city's sights, then down round the starting grid and into the seat of the race camera.

## What to show, and from where: [landmark, from, to]. Eighths of a turn round it, 0 = from the south, 2 = from the east.
const SIGHTS := {
	"austin": [["Capitol", 1.2, 2.1], ["CampusTower", 2.5, 1.8]], "tucson": [["AMountain", 2.5, 1.7], ["Courthouse", 3.4, 2.6]],
	"sf": [["GGTower", 1.3, 0.6], ["Pyramid", 3.4, 2.7]], "montreal": [["GrandeRoue", -0.4, 0.4], ["Basilica", 4.6, 3.9]],
	"seattle": [["SpaceNeedle", 1.5, 0.7], ["GreatWheel", 5.3, 6.2]], "tokyo": [["TokyoTower", 1.5, 2.3], ["ThunderGate", 6.4, 5.5]],
	"barcelona": [["Sagrada", 1.2, 2.1], ["SailHotel", 2.1, 1.2]], "london": [["BigBen", 4.6, 3.8], ["TowerBridge", 2.5, 1.6]],
	"milan": [["Duomo", 3.2, 4.1], ["ArcoPace", 2.6, 1.7]], "bogota": [["Monserrate", 2.25, 1.95], ["Catedral", 6.5, 5.6]],
	"melbourne": [["Flinders", 0.7, -0.1], ["LunaPark", -0.8, 0.1]], "jakarta": [["Monas", 0.3, -0.4], ["Istiqlal", 5.4, 4.6]],
	"cdmx": [["Angel", 4.3, 5.0], ["BellasArtes", 5.4, 4.5]], "paris": [["Eiffel", 1.5, 2.3], ["NotreDame", 2.6, 1.7]],
	"nyc": [["Liberty", 1.4, 2.2], ["BrooklynBridge", 2.4, 1.6]], "warsaw": [["Palac", 1.4, 0.6], ["Zamek", 2.5, 1.6]],
	"lisbon": [["Ponte25", 2.6, 3.4], ["Castelo", 5.2, 4.4]],
	"pittsburgh": [["GlassCastle", 0.8, 1.6], ["SisterBridge", 5.4, 6.2]],
	"kigali": [["CityTower", 0.6, 1.4], ["Convention", 2.8, 2.0]],
	"seoul": [["Gwanghwamun", -0.5, 0.4], ["NamsanTower", 2.6, 1.8]],
	"hongkong": [["PrismTower", 0.6, 1.4], ["PeakTower", 2.6, 1.8]],
	"valparaiso": [["RelojTurri", 5.4, 6.2], ["Iglesia", 1.0, 1.8]],
	"la": [["RecordStack", 0.8, 1.6], ["Observatory", 2.6, 1.8]],
	"rome": [["Colosseo", 4.2, 1.6], ["Castel", 0.3, 1.6]]}
const EACH := 1.35                   # seconds a sight
const DOWN := 1.8                    # and the way down
const LONG := EACH * 2 + DOWN

var race: Race
var t := 0.0
var shot := -1


func _init(p_race: Race) -> void:
	race = p_race


## Moves the race camera, which is where the race wants it at the time. True when it is there to stay.
func shoot(dt: float) -> bool:
	if shot >= 0: t += minf(dt, 0.05)                      # the first frame comes after all the loading
	var now := mini(int(t / EACH), 2)
	if now != shot:
		shot = now
		Game.sfx("whoosh", -5.0, [0.9, 1.0, 0.55][shot])
		if shot == 0: race.voices.announce("ann_" + CityMap.city, 1)
	if t >= LONG: return true
	if shot < 2: _sight(SIGHTS[CityMap.city][shot], (t - shot * EACH) / EACH)
	else: _down((t - 2.0 * EACH) / DOWN)
	return false


## Past a landmark, closing in.
func _sight(s: Array, k: float) -> void:
	var it: MeshInstance3D = race.city.get_node(s[0])
	var box := it.global_transform * it.get_aabb()
	var foot := maxf(box.position.y, -5.0)                  # some stand in the water
	var tall := box.end.y - foot
	var away := (maxf(tall * 1.15, maxf(box.size.x, box.size.z) * 0.95) + 12.0) * lerpf(1.34, 1.08, k)
	var a := lerpf(s[1], s[2], k) * TAU / 8.0
	var mid := box.get_center()
	race.cam.look_at_from_position(Vector3(mid.x + sin(a) * away, foot + maxf(tall * lerpf(0.75, 0.5, k), 22.0), mid.z + cos(a) * away), Vector3(mid.x, foot + tall * 0.34, mid.z))
	race.cam.rotate_object_local(Vector3.BACK, 0.10 * signf(s[2] - s[1]) * (1.0 - k))
	race.cam.fov = 62.0


## From high up the road, over the traffic (trams have poles on the roof) on the empty side, and round behind you.
func _down(k: float) -> void:
	var seat := race.cam.transform
	var fov := race.cam.fov
	var e := smoothstep(0.0, 1.0, k)
	var d := CityMap.leg_dir(1)
	var right := Vector2(-d.y, d.x)
	var p := race.player.pos
	var lat := (p - CityMap.ROUTE[0]).dot(right)
	var round_ := PI * smoothstep(0.25, 1.0, k)
	var at := p + d * cos(round_) * lerpf(62.0, 5.0, sin(e * PI / 2.0)) + right * (lerpf(lat, -CityMap.side * CityMap.LEG_HALF[0] * 0.45, sin(round_)) - lat)
	var from := Vector3(at.x, CityMap.height(at) + lerpf(36.0, 5.6, sin(e * PI / 2.0)), at.y)
	race.cam.look_at_from_position(from, race.player.position + Vector3.UP * 1.1)
	race.cam.transform = race.cam.transform.interpolate_with(seat, smoothstep(0.6, 1.0, k))
	race.cam.fov = lerpf(78.0, fov, e)
