class_name Riders
## Who you can play. Everything about them is in assets/characters.json, in the order they come round; tools/people_models.py says how to add one.
## A body is the first rider's (Gus), whose measurements the rig was written in, times a few numbers. Nobody rides better than anybody else.

const PLAIN := {"leg": 1.0, "arm": 1.0, "spine": 1.0, "head": 1.0, "hip": 0.088, "foot": 1.0, "trunk": [[0.0, 1.0, 1.0, 1.0]], "thigh": [[0.0, 1.0]]}
static var all: Array = (load("res://assets/characters.json") as JSON).data


static func ids() -> Array:
	return all.map(func(o: Dictionary) -> String: return o.id)


## Somebody who has since left counts as the first.
static func of(id: String) -> Dictionary:
	return all[maxi(ids().find(id), 0)]


static func body(id: String) -> Dictionary:
	return of(id).get("body", PLAIN)


## Straight lines between the rows, by height. Rows go down or up.
static func table(rows: Array, y: float) -> Array:
	var low: Array = rows[0]
	var high: Array = rows[0]
	for r in rows:
		if r[0] <= y and (low[0] > y or r[0] > low[0]): low = r
		if r[0] >= y and (high[0] < y or r[0] < high[0]): high = r
	if low[0] > y: low = high
	if high[0] < y: high = low
	var k: float = 0.0 if high[0] == low[0] else (y - low[0]) / (high[0] - low[0])
	return range(1, low.size()).map(func(i: int) -> float: return lerpf(low[i], high[i], k))


## Where a place on Gus's torso is on this one. Same sum as `trunk` in tools/people_models.py, but -Z is the front.
static func trunk(b: Dictionary, v: Vector3) -> Vector3:
	var w := table(b.trunk, v.y)
	return Vector3(v.x * w[0], v.y * (b.spine if v.y > 0.0 else 1.0), v.z * (w[1] if v.z < 0.0 else w[2]))


## How far a bag moves to rest against this back.
static func lift(b: Dictionary) -> Vector3:
	return Vector3(0, 0.27 * (b.spine - 1.0), 0.12 * (table(b.trunk, 0.27)[2] - 1.0))
