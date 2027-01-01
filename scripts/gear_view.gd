class_name GearView extends SubViewport
## A shop window: something turning slowly in a small world of its own. One piece of clothing on a dummy, one part of the bike, or all of the bike, the rider on it, or the outfit.

const PIXELS := Vector2i(352, 340)        # twice as fine as the garage, so the print on things can be read
const WIDE := Vector2i(584, 340)          # the same, for all of it
const FIRST := {"BIKE": 1.5 * PI, "WHO": 1.5 * PI + 0.75, "FITS": -0.35}      # what you see of it first: the chain side, that with a face, the front
const PACE := 7.0                          # metres a second on the bike: 70 turns of the pedals a minute
const TURN := 0.49                         # radians a second: once round in thirteen seconds
const PUSH := 4.0                          # the same with the stick all the way over
const REST := 0.6                          # seconds it stays the way you left it before it goes back to turning
const LIE := 0.32                          # how far round a medal lies on its table
const HIT := 0.40                          # seconds a medal falls: to the third chord in trophy.wav
const DUMMY := Color("57506e")
const SHOW := {"HEADWEAR": ["Head"], "TOP": ["Torso", "UpperArmL", "UpperArmR"], "BOTTOM": ["Pelvis", "ThighL", "ThighR"], "SHOES": ["FootL", "FootR"], "SOCKS": ["FootL", "FootR"], "GLOVES": [], "BAG": ["Bag"]}
const FACING := {"HEADWEAR": 0.5, "TOP": 0.0, "BOTTOM": 0.4, "SHOES": 1.0, "SOCKS": 0.7, "GLOVES": 0.0, "BAG": PI - 0.3, "FRAME": 1.5 * PI, "RIMS": 1.5 * PI, "TIRES": 1.5 * PI, "CRANKS": 1.5 * PI + 0.35, "BARS": PI + 0.5, "GRIPS": PI + 0.5, "CHAIN": 1.5 * PI}      # what you see first

var turn := 0.0
var spin := true
var hand := 0.0                         # somebody turning it: how far they push to the right, or to the left below zero
var _speed := TURN
var _rest := 0.0
var _table := Node3D.new()
var _cam := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _shown := []
var _t := 0.0
var _rig: RiderRig                      # somebody alive, to keep moving
var _bike: BikeVisual
var _pup: Pup
var _medal: Node3D
var _paper: ShaderMaterial


func _init(pixels := PIXELS) -> void:
	size = pixels
	scaling_3d_scale = 1.0                 # not the quarter that the world gets
	own_world_3d = true
	transparent_bg = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.66, 0.64, 0.70)
	_cam.environment = e
	_cam.fov = 24
	add_child(_cam)
	_sun.light_energy = 0.6
	_sun.rotation = Vector3(-0.6, 0.5, 0)
	add_child(_sun)
	add_child(_table)


## Put this on the table. Turning carries on where it was, so you can compare two of a kind.
func show_gear(cat: String, i: int) -> void:
	var now := [cat, i, Game.rider, Game.loadout.TIRES, Game.loadout.RIMS]
	if _shown == now: return
	if _shown.is_empty() or _shown[0] != cat: turn = FACING[cat]
	_shown = now
	_clear()
	var box := _part(cat, i) if cat in Menu.CATS[Menu.BIKE] else _worn(cat, i)
	for c in _table.get_children(): c.position -= box.get_center()
	var wide := Vector2(box.size.x, box.size.z).length()                   # corner to corner, so it stays in the window all the way round
	_cam.position = Vector3(0, 0.22, 1).normalized() * maxf(box.size.y * 1.1, wide * PIXELS.y / PIXELS.x) * 0.56 / tan(deg_to_rad(_cam.fov / 2))
	_cam.look_at_from_position(_cam.position, Vector3.ZERO)
	_table.rotation.y = PI - turn


## Puts a piece of clothing on the table, on as much of a dummy as it needs. Gives back how big it is.
func _worn(cat: String, i: int) -> AABB:
	var rig := RiderRig.new()
	_table.add_child(rig)
	rig.setup({cat: i, "WHO": Game.rider})
	rig.stand(0.0, 0.0, 0.0)
	var keep: Array = SHOW[cat].duplicate()
	if cat == "BOTTOM" and Game.kind(cat, i) == "work": keep += ["ShinL", "ShinR"]
	if cat == "TOP" and Game.kind(cat, i) in RiderRig.LONG: keep += ["ForearmL", "ForearmR"]
	var pieces := keep.map(func(n: String) -> Array: return [rig.parts[n], rig.parts[n].transform if rig.parts[n].get_parent() == rig else rig.parts.Torso.transform * rig.parts[n].transform])
	for k in 2:                                                            # a pair of gloves stands next to each other, backs to the front, and socks stand in somebody's shoes
		var s := k * 2 - 1
		if cat == "GLOVES": pieces.append([rig.hands[k], Transform3D(Basis(Vector3.UP, s * PI / 2) * Basis(Vector3.RIGHT, PI), Vector3(s * 0.058, 0, 0))])
		if cat == "SOCKS": pieces.append([rig.socks[k], rig.parts["ShinR" if k else "ShinL"].transform])
	var live: Array = {"GLOVES": ["glove", "noise#e8641c"], "SOCKS": ["sock"]}.get(cat, [])
	var box := AABB()
	for piece: Array in pieces:
		var p: MeshInstance3D = piece[0]
		var at: Transform3D = piece[1]
		var n: String = keep[pieces.find(piece)] if pieces.find(piece) < keep.size() else ""
		p.reparent(_table, false)
		p.transform = at
		for m in p.find_children("*", "MeshInstance3D", true, false) + [p]:
			if (n == "Torso" and m != p) or m.name.begins_with("Hair"): m.visible = false      # the head and the bag hang on it. The dummy is bald
			else: _undress(m, live if live else (["nothing"] if m in rig.hands + rig.socks else []))
		var b: AABB = at * p.get_aabb()
		if n == "Bag" and rig.pup:
			_pup = rig.pup
			b = b.merge(at * _pup.transform * AABB(Vector3(-0.08, 0, -0.08), Vector3(0.16, 0.14, 0.16)))
		if n == "Head": b = b.merge(at * rig.hat_node.transform * rig.hat_node.get_aabb())
		box = b if box.size == Vector3.ZERO else box.merge(b)
	rig.free()
	return box


## The same for a part of the bike. The wheels stand side by side at an angle, so there is always one you can see.
func _part(cat: String, i: int) -> AABB:
	var b := BikeVisual.new()
	_table.add_child(b)
	b.setup(Game.loadout.merged({cat: i}, true))
	b.wheel_f.rotation.y = 0.55
	b.wheel_r.rotation.y = -0.55
	b.wheel_f.position += Vector3(0, 0, 0.17)
	b.wheel_r.position -= Vector3(0, 0, 0.17)
	var box := AABB()
	if cat == "CHAIN": b.add_child(folded(i))
	for p: MeshInstance3D in {"FRAME": [b.frame, b.fork], "BARS": [b.handlebar], "GRIPS": [b.handlebar], "RIMS": [b.wheel_f, b.wheel_r], "TIRES": [b.wheel_f, b.wheel_r], "CRANKS": [b.crank] + b.pedals, "CHAIN": [b.get_child(-1)]}[cat]:
		var at := (b.steer_node.transform if p.get_parent() == b.steer_node else Transform3D.IDENTITY) * p.transform
		p.reparent(_table, false)
		p.transform = at
		box = at * p.get_aabb() if box.size == Vector3.ZERO else box.merge(at * p.get_aabb())
	b.free()
	return box


## A chain off the bike, folded up.
static func folded(i: int) -> MeshInstance3D:
	return Psx.part("bike", "Chain_folded", {"chain#6a5a4a": Game.PARTS.CHAIN[i][1]})


func _clear() -> void:
	for c in _table.get_children(): c.free()
	hand = 0.0
	_speed = TURN
	_rest = 0.0
	_rig = null
	_bike = null
	_pup = null


## What you won. It gets all the light there is.
func show_trophy(place: int, level: int) -> void:
	_clear()
	_shown = ["TROPHY", place, level]
	var it := Trophy.make(place, level)
	_table.add_child(it)
	var tall: float = it.get_meta("tall")
	it.position.y = -tall / 2.0
	_cam.look_at_from_position(Vector3(0, 0.10, 1).normalized() * (0.35 + tall * 0.55) / 2.0 / tan(deg_to_rad(_cam.fov / 2)), Vector3.ZERO)
	turn = PI
	_table.rotation.y = 0.0


## A medal on a table, seen from above and a little from the side, as in a magazine. It does not turn round, it sways: just enough for the light to move over it.
## aside: how far to the left of the middle it lies, in halves of the picture's height.
func show_medal(cup: String, place: int, aside := 0.0) -> void:
	_clear()
	_shown = ["MEDAL", cup, place]
	spin = false
	_medal = Medal.make(cup, place, true)
	_table.add_child(_medal)
	_medal.rotation.x = -PI / 2
	var sheet := MeshInstance3D.new()
	sheet.mesh = PlaneMesh.new()
	sheet.mesh.size = Vector2(3, 3)
	_paper = ShaderMaterial.new()
	_paper.shader = preload("res://shaders/table.gdshader")
	var ink := Color(Cup.ALL[cup].COLORS[1])
	_paper.set_shader_parameter("ground", ink.lerp(Color("1c0c38"), 0.86))
	_paper.set_shader_parameter("burst", ink.lerp(Color("2a1450"), 0.58))
	sheet.material_override = _paper
	add_child(sheet)
	_sun.shadow_enabled = true
	_sun.rotation = Vector3(-0.80, -0.80, 0)
	_sun.light_energy = 0.9
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 2.0
	_sun.shadow_bias = 0.03
	_sun.shadow_normal_bias = 1.2
	var lens := tan(deg_to_rad(_cam.fov / 2))
	var back := 0.122 / lens
	_cam.look_at_from_position(Vector3(0.0, 1.0, 0.80).normalized() * back, Vector3.ZERO)
	_cam.h_offset = aside * back * lens
	land(9.0)


## Where it is `t` seconds after it was let go: in the air until HIT, then on the table for good.
func land(t: float) -> void:
	var fall := clampf(t / HIT, 0.0, 1.0)
	var up := 1.0 - fall * fall
	var since := maxf(t - HIT, 0.0)
	_medal.position = Vector3(0, Medal.TABLE + 0.20 * up, -Medal.DROP + 0.052)      # the middle of all of it, ribbon included, in the middle of the picture
	_medal.rotation.x = -PI / 2 + 0.55 * up
	turn = PI + LIE + 0.9 * up + 0.12 * sin(since * 0.7)
	_table.rotation.y = PI - turn
	_paper.set_shader_parameter("reach", 1.6 * smoothstep(0.0, 0.35, since))
	_paper.set_shader_parameter("turn", since * 0.05)
	_paper.set_shader_parameter("flash", exp(-since * 7.0) if since > 0.0 else 0.0)


## The same medal on a nail: sway() lets it swing.
func hang_medal(cup: String, place: int) -> void:
	_clear()
	_shown = ["HANGING", cup, place]
	spin = false
	turn = PI
	_medal = Medal.make(cup, place)
	_table.add_child(_medal)
	_medal.position.y = 0.15
	_sun.light_energy = 0.9
	_cam.look_at_from_position(Vector3(0, 0, 0.152 / tan(deg_to_rad(_cam.fov / 2))), Vector3.ZERO)
	sway(0.0)


## `t` seconds after somebody hung it there.
func sway(t: float) -> void:
	_medal.rotation = Vector3(0.0, 2.6 * exp(-1.5 * t) * cos(t * 4.2) + 0.30 * sin(t * 0.9), 0.30 * exp(-1.1 * t) * cos(t * 5.6) + 0.02 * sin(t * 1.3))


## The whole thing. BIKE: only the bike, to look at the details. WHO: `fit` riding it. FITS: `fit` on foot, passing the time.
func show_all(what: String, fit: Dictionary) -> void:
	_clear()
	_shown = [what, -1, fit.WHO]
	turn = FIRST[what]
	_t = 0.0
	if what != "FITS":
		_bike = BikeVisual.new()
		_table.add_child(_bike)
		_bike.setup(fit)
		_bike.roll(PI / 2 * BikeVisual.GEAR * 0.34, false)           # cranks level
		_bike.pose(0.0, 0.0)
	if what != "BIKE":
		_rig = RiderRig.new()
		_table.add_child(_rig)
		_rig.setup(fit)
	_pose(0.0)
	_table.transform = Transform3D.IDENTITY
	var box := AABB()
	for m: MeshInstance3D in _table.find_children("*", "MeshInstance3D", true, false):
		if not m.is_visible_in_tree(): continue
		var b := m.global_transform * m.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var shade := Psx.blob(Vector2(0.9, 0.8) if what == "FITS" else Vector2(1.0, 2.2), 0.5)
	_table.add_child(shade)
	var mid := Vector3(0, box.get_center().y, 0.0 if what == "FITS" else box.get_center().z)      # on foot they turn on the spot
	for c in _table.get_children(): c.position -= mid
	var round_ := maxf(box.end.z - mid.z, mid.z - box.position.z)
	var lens := tan(deg_to_rad(_cam.fov / 2))
	_cam.look_at_from_position(Vector3(0, 0.12, 1).normalized() * maxf(box.size.y * 0.54 / lens + round_ * 0.5, round_ * 1.05 / (lens * size.x / size.y) + round_ * 0.4), Vector3.ZERO)
	_table.rotation.y = PI - turn


## Turning by itself, or by hand: it goes where it is pushed, waits a moment when it is let go, then carries on.
func _revolve(dt: float) -> void:
	_rest = REST if hand != 0.0 else maxf(0.0, _rest - dt)
	var free := _rest <= 0.0
	_speed = lerpf(_speed, TURN if free else -hand * PUSH, 1.0 - exp(-(3.0 if free else 12.0) * dt))
	turn = fposmod(turn + _speed * dt, TAU)


## On the bike: riding along, as in a race. On foot: whatever people do while they wait.
func _pose(dt: float) -> void:
	_t += dt
	if _rig and _bike:
		_bike.roll(PACE * dt, false)
		var sway := 0.20 * sin(_bike.crank_angle)
		_bike.pose(0.05 * sin(_t * 0.8), 0.0)
		_bike.basis = Basis(Vector3.BACK, -sway * 0.09)
		_rig.basis = _bike.basis
		_rig.ride(_bike, 0.35, sway, 0.0, 1, 0.0, 0.30 * sin(_t * 0.5))
		if _rig.pup: _rig.pup.sit(_t, 0.5)
	elif _rig: _rig.idle(_t, {})
	elif _pup: _pup.sit(_t)


## Whoever wears it is a shop dummy. live: if this is about one thing only, what that is made of.
func _undress(m: MeshInstance3D, live := []) -> void:
	for k in m.mesh.get_surface_count():
		var made_of := m.mesh.surface_get_material(k).resource_name
		if made_of in ["skin", "neck", "face", "arm"] or (live and not made_of in live): m.set_surface_override_material(k, Psx.mat("noise", DUMMY))


func _process(dt: float) -> void:
	if render_target_update_mode == SubViewport.UPDATE_DISABLED: return
	_pose(dt)
	if spin: _revolve(dt)
	_table.rotation.y = PI - turn
