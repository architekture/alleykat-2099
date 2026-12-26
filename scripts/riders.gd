class_name Riders
## Who you can play. Everything about them is in assets/characters.json, in the order they come round; tools/people_models.py says how to add one.
## Bodies are in metres; the rig was written on the first rider (Gus) and asks here where things are on the others. Nobody rides better than anybody else.

static var all: Array = (load("res://assets/characters.json") as JSON).data


static func ids() -> Array:
	return all.map(func(o: Dictionary) -> String: return o.id)


## Somebody who has since left counts as the first.
static func of(id: String) -> Dictionary:
	return all[maxi(ids().find(id), 0)]


static func body(id: String) -> Dictionary:
	return of(id).body


## What turns this one's own skin into skin of another color.
static func tint(id: String, color: String) -> Color:
	var own := Color(of(id).skin)
	var to := Color(color)
	return Color(to.r / own.r, to.g / own.g, to.b / own.b)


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
	var g := table(all[0].body.trunk, v.y)
	var w := table(b.trunk, v.y)
	var x: float = v.x * w[0] / g[0]
	var y: float = -v.z * (w[1] / g[1] if v.z < 0.0 else w[2] / g[2])
	for o in b.bulges:
		if y * o[4] > 0.0: y += o[4] * exp(-pow((absf(x) - o[0]) / o[2], 2) - pow((v.y - o[1]) / o[3], 2)) * minf(1.0, absf(y) / 0.05)
	return Vector3(x, v.y * (b.spine if v.y > 0.0 else 1.0), -y - w[3])


## How much further out the skin is than on Gus, at a height on a thigh, shin or arm. side: 0 = to the side, 1 = in front, 2 = behind.
static func extra(b: Dictionary, limb: String, y: float, side: int) -> float:
	return table(b[limb], y)[side] - table(all[0].body[limb], y)[side]


## How far a bag moves to rest against this back.
static func lift(b: Dictionary) -> Vector3:
	var w := table(b.trunk, 0.27)
	return Vector3(0, 0.27 * (b.spine - 1.0), 0.12 * (w[2] / table(all[0].body.trunk, 0.27)[2] - 1.0) - w[3])


## From the sole to the top of the skull, in metres.
static func height(b: Dictionary) -> float:
	return 0.10 + 0.848 * b.leg + 0.545 * b.spine + 0.265 * b.head


static func feet(b: Dictionary) -> String:
	var inches := roundi(height(b) / 0.0254)
	return "%d'%d\"" % [inches / 12, inches % 12]
