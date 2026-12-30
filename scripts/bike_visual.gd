class_name BikeVisual extends Node3D
## Assembles the bike from garage parts and animates the drivetrain. Fixed gear: cranks and rear wheel are locked together.

const AXLE_R := Vector3(0, 0.34, 0.485)
const AXLE_F := Vector3(0, 0.34, -0.505)
const BB := Vector3(0, 0.295, 0.075)
const STEER := Vector3(0, 0.78, -0.36)
const STEER_AXIS := Vector3(0, 0.970, 0.243)
const CRANK := 0.165
const GEAR := 2.8
const GRIPS := {"chop": Vector3(0.155, 0.925, -0.405), "chop_rise": Vector3(0.155, 0.960, -0.405), "bull": Vector3(0.20, 0.945, -0.53), "drop": Vector3(0.20, 0.80, -0.55)}
const LEAN := {"chop": 0.70, "bull": 0.84, "drop": 1.0}

## Tread and sidewall of each of the TIRES; four of them where the back one is another.
const TIRES := {"slick": ["tread#202022", "sidewall#202022"], "slick_white": ["tread#202022", "sidewall#f0ece0"], "slick_letters": ["tread#202022", "sidewall_letters"],
	"gum": ["tread#a87840", "sidewall#a87840"], "gum_skin": ["tread#202022", "sidewall#d8a058"], "gum_red": ["tread#b02a2c", "sidewall#d8a058"], "gum_blue": ["tread#2c5cc0", "sidewall#d8a058"],
	"pink": ["tread#e83aa8", "sidewall#e83aa8"], "pink_logo": ["tread#ff3a9a", "sidewall#ff3a9a", "tread#38e8ff", "sidewall#38e8ff"], "pink_lime": ["tread#c8f020", "sidewall#c8f020"], "pink_dye": ["tread_dye", "tread_dye"],
	"pink_black": ["tread#202022", "sidewall_soft"], "pink_white": ["tread#e6e4dc", "sidewall#e6e4dc"]}

var bars := "chop"              # which type
var hold: Vector3 = GRIPS.chop  # where the right hand goes
var frame: Node3D
var fork: Node3D
var steer_node: Node3D
var handlebar: Node3D
var wheel_f: Node3D
var wheel_r: Node3D
var crank: Node3D
var pedals := []
var wheel_angle := 0.0          # the rear one
var front_angle := 0.0          # its own number: read back from the node, it sticks at a quarter turn as soon as the wheel is bent
var crank_angle := 0.0


func setup(build: Dictionary) -> void:
	for c in get_children():
		c.free()
	pedals.clear()
	steer_node = Node3D.new()
	var key: String = Game.option("FRAME", build)[1]
	var bar: String = Game.option("BARS", build)[1]
	bars = Game.kind("BARS", build.get("BARS", 0))
	hold = GRIPS.get(bar, GRIPS[bars])
	frame = Psx.part("bike", "Frame_" + key)
	add_child(frame)
	steer_node.position = STEER
	add_child(steer_node)
	fork = Psx.part("bike", "Fork_" + key)
	steer_node.add_child(fork)
	var grips: String = Game.option("GRIPS", build)[1]
	var wraps := {}                                          # whatever is "noise" on a bar is what you hold on to
	if grips != "stock": for i in Psx.mesh("bike", "Bars_" + bar).get_surface_count():
		var id: String = Psx.mesh("bike", "Bars_" + bar).surface_get_material(i).resource_name
		if id.begins_with("noise#"): wraps[id] = grips
	handlebar = Psx.part("bike", "Bars_" + bar, wraps)
	steer_node.add_child(handlebar)
	var rims: String = "Wheel_" + Game.option("RIMS", build)[1]
	var tire: Array = TIRES[Game.option("TIRES", build)[1]]
	wheel_f = Psx.part("bike", rims, {"tread#202022": tire[0], "sidewall#202022": tire[1]})
	wheel_f.position = AXLE_F - STEER
	steer_node.add_child(wheel_f)
	wheel_r = Psx.part("bike", rims + "_rear" if Psx.has("bike", rims + "_rear") else rims, {"tread#202022": tire[-2], "sidewall#202022": tire[-1]})
	wheel_r.position = AXLE_R
	add_child(wheel_r)
	crank = Psx.part("bike", "Crank_" + Game.option("CRANKS", build)[1])
	crank.position = BB
	add_child(crank)
	add_child(Psx.part("bike", "Chain_" + Game.kind("CRANKS", build.get("CRANKS", 0)), {"chain#6a5a4a": Game.option("CHAIN", build)[1]}))
	for i in 2:
		var p := Psx.part("bike", "Pedal")
		add_child(p)
		pedals.append(p)
	pose(0.0, 0.0)


## Whatever moves on it, for Weld.
func bones() -> Array[Node3D]:
	return [steer_node, wheel_f, wheel_r, crank, pedals[0], pedals[1]]


func roll(distance: float, locked: bool) -> void:
	front_angle = fposmod(front_angle + distance / 0.34, TAU)
	if not locked:
		wheel_angle = fposmod(wheel_angle + distance / 0.34, TAU * GEAR * 5.0)
		crank_angle = wheel_angle / GEAR


func pose(steer: float, wobble: float) -> void:
	steer_node.basis = Basis(STEER_AXIS.normalized(), -steer)
	wheel_r.basis = Basis(Vector3.UP, sin(wheel_angle) * wobble) * Basis(Vector3.RIGHT, -wheel_angle)
	wheel_f.basis = Basis(Vector3.UP, wobble * 1.4 * sin(front_angle)) * Basis(Vector3.RIGHT, -front_angle)
	crank.basis = Basis(Vector3.RIGHT, -crank_angle)
	for i in 2:
		pedals[i].position = pedal(i)


## Pedal centre in bike space. i: 0 = left, 1 = right.  The right arm hangs straight down at angle 0.
func pedal(i: int) -> Vector3:
	var a := crank_angle + (PI if i == 0 else 0.0)
	return BB + Vector3(0.115 * (1 if i else -1), -cos(a) * CRANK, sin(a) * CRANK)


func grip(i: int) -> Vector3:
	return steer_node.transform * (Vector3(hold.x * (1 if i else -1), hold.y, hold.z) - STEER)
