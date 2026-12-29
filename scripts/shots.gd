class_name Shots extends Node
## A camera crew for a race: on the bike, in the air, on the road. The opening film and the replays both cut between these.

const GOPRO := ["bars", "face", "drop", "tail", "fork"]      # strapped to the bike

var race: Race
var who: Bike                        # who the camera is on
var shot := ""
var clock := 0.0                     # seconds, for what shakes
var _side := 1.0
var _spot := Vector3.ZERO            # where a fixed camera was put down
var _turn := 0.0
var _s := 0.0                        # the rail: where along the route the camera car is, and how far right of the centre line.
var _lat := 0.0                      # It glides after the rider and never jumps, whatever the rider or the route does
var _near := 0                       # number of the route point nearest to them


## Where somebody is right now, between one physics step and the next.
func _at(b: Node3D) -> Transform3D:
	return b.get_global_transform_interpolated()


## Keep the rail level with whoever we are filming. Straight to them on a cut (dt 0), smoothly after that.
func _follow(dt: float) -> void:
	var o := _at(who).origin
	var p := Vector2(o.x, o.z)
	var line := CityMap.line
	var from := maxi(_near - 4, 0) if _near >= 0 else 0
	var to := mini(_near + 5, line.size()) if _near >= 0 else line.size()      # after that only nearby: the route may cross itself
	_near = from
	for i in range(from, to): if line[i].distance_squared_to(p) < line[_near].distance_squared_to(p): _near = i
	var best := INF
	var s := 0.0
	var lat := 0.0
	for i in range(maxi(_near, 1), mini(_near + 2, line.size())):      # and between the points, not on one: they are 4 m apart
		var a := line[i - 1]
		var q := Geometry2D.get_closest_point_to_segment(p, a, line[i])
		if q.distance_squared_to(p) < best:
			best = q.distance_squared_to(p)
			s = CityMap.line_s[i - 1] + a.distance_to(q)
			lat = (line[i] - a).normalized().cross(p - q)
	if dt <= 0.0:
		_s = s
		_lat = lat
		return
	_s += who.speed() * dt
	_s = lerpf(_s, s, 1.0 - exp(-5.0 * dt))
	_lat = lerpf(_lat, lat, 1.0 - exp(-3.0 * dt))


## The route with its corners rounded off: a point on it, and which way it goes there.
func _rail(s: float) -> Array:
	var a: Vector2 = CityMap.line_point(maxf(s - 4.0, 0.0))[0]
	var b: Vector2 = CityMap.line_point(maxf(s, 0.5))[0]
	var c: Vector2 = CityMap.line_point(s + 4.0)[0]
	return [(a + b * 2.0 + c) / 4.0, (c - a).normalized()]


## A point above the route: metres along it, to the right of the centre line, and up.
func _over(s: float, lat: float, up: float) -> Vector3:
	var p := _rail(maxf(s, 5.0))
	var q: Vector2 = p[0] + Vector2(-p[1].y, p[1].x) * lat
	return Vector3(q.x, CityMap.height(q) + up, q.y)


func _aim(from: Vector3, to: Vector3, fov: float, cant := 0.0, near := 0.2) -> void:
	race.cam.position = from
	race.cam.look_at(to, _at(who.visual).basis.y if shot in GOPRO else Vector3.UP)
	race.cam.rotate_object_local(Vector3.BACK, cant)
	race.cam.fov = fov
	race.cam.near = near
	race.cam.h_offset = 0.0


func _shoot(k: float) -> void:
	var b := who
	var x := _at(b.visual)
	var here := _at(b).origin
	var s := _s
	var lat := _lat
	var along: Vector2 = _rail(maxf(s, 5.0))[1]
	var me := here + Vector3.UP * 0.95
	var e := smoothstep(0.0, 1.0, k)
	var z := _side
	var buzz := Vector3(sin(clock * 71.0), sin(clock * 93.0 + 1.0), sin(clock * 57.0)) * 0.006 * clampf(b.speed() / 12.0, 0.0, 1.0)
	var tilt := 0.02 * sin(clock * 13.0) + 0.012 * sin(clock * 41.0)
	match shot:
		# strapped to the bike
		"bars": _aim(x * (Vector3(0.0, 1.03, -0.52) + buzz), x * Vector3(0.0, 0.66, -2.6), 98.0, 0.13 * z + tilt, 0.08)
		"face": _aim(x * (Vector3(0.13 * z, 0.97, -0.80) + buzz), x * Vector3(0.0, 1.20, 0.10), 86.0, 0.16 * z + tilt, 0.08)
		"drop": _aim(x * (Vector3(0.24 * z, 0.27, 0.86) + buzz), x * Vector3(0.03 * z, 0.50, -0.90), 88.0, -0.24 * z + tilt, 0.06)
		"tail": _aim(x * (Vector3(0.24 * z, 0.40, 0.20) + buzz), x * Vector3(0.10 * z, 0.66, 3.4), 90.0, 0.20 * z + tilt, 0.06)
		"fork": _aim(x * (Vector3(0.40 * z, 0.22, -1.20) + buzz), x * Vector3(0.0, 0.66, 0.0), 80.0, -0.18 * z + tilt, 0.08)
		# in the air
		"swoop": _aim(_over(s - lerpf(46.0, 4.6, e), lerpf(0.0, lat, e), lerpf(58.0, 1.5, sin(e * PI / 2.0))), _over(s + lerpf(26.0, 3.0, e), lerpf(0.0, lat, e), 1.0), lerpf(58.0, 82.0, e), lerpf(0.55 * z, 0.0, e))
		"crane": _aim(_over(s + lerpf(38.0, 3.9, e), lerpf(0.0, lat + z, e), lerpf(40.0, 0.7, sin(e * PI / 2.0))), me, lerpf(52.0, 66.0, e), lerpf(-0.45 * z, 0.10 * z, e))
		"top":
			var f := Vector3(along.x, 0, along.y)
			race.cam.near = 0.25
			race.cam.fov = 70.0
			race.cam.transform = Transform3D(Basis.looking_at(Vector3.DOWN + f * 0.12, f.rotated(Vector3.UP, z * lerpf(0.75, 0.25, k))), here + f * 1.5 + Vector3.UP * lerpf(7.0, 4.5, k))
		# on the road
		"orbit":
			var off := _round(k, along)
			_aim(_clear(me + Vector3(off.x, 0, off.y) + Vector3.UP * lerpf(1.4, -0.35, e), me), me + Vector3.UP * lerpf(0.0, 0.1, e), 58.0, 0.12 * z)
		"dolly": _aim(_over(s + lerpf(-1.6, 2.0, k), lat - CityMap.side * 2.5, 0.5), me - Vector3.UP * 0.1, 62.0, 0.14 * z)
		"lead": _aim(_over(s + lerpf(4.0, 2.3, k), lat + 0.8 * z, 0.4), me, 64.0, -0.16 * z)
		"curb": _aim(_spot, me, 66.0, 0.2 * z)
		"skid":
			var q := race.photo(b.stop_to, b.stop_turn)
			_aim(Vector3(q.x, CityMap.height(q) + lerpf(0.5, 1.0, e), q.y), me.lerp(here + Vector3.UP * 0.8, e), lerpf(66.0, 50.0, e), 0.1 * z)
		"pose0", "pose1", "pose2":
			var i := int(shot[4])
			var a := b.heading + _turn
			var at := here + Vector3.UP * 0.9
			_aim(at + Vector3(-sin(a), 0, -cos(a)) * (2.5 - 0.5 * k) + Vector3.UP * [-0.5, 0.7, -0.3][i], at + Vector3.UP * 0.1, 56.0, [0.25, -0.2, 0.18][i])


## Where the orbiting camera is, seen from the rider: from behind them round to the front.
func _round(k: float, along: Vector2) -> Vector2:
	var e := smoothstep(0.0, 1.0, k)
	var a := atan2(-along.x, -along.y) + _side * lerpf(2.5, 0.45, e)
	return Vector2(-sin(a), -cos(a)) * lerpf(3.8, 2.5, e)


## Closer in rather than inside a building.
func _clear(from: Vector3, to: Vector3) -> Vector3:
	for i in 8:
		if not race.city.map.blocked(Vector2(from.x, from.z)): break
		from = from.lerp(to, 0.12)
	return from
