class_name GearView extends SubViewport
## A shop window: one piece of clothing turning slowly on a dummy, in a small world of its own.

const PIXELS := Vector2i(352, 340)        # twice as fine as the garage, so the print on things can be read
const TURN := 0.49                         # radians a second: once round in thirteen seconds
const DUMMY := Color("57506e")
const SHOW := {"HEADWEAR": ["Head"], "TOP": ["Torso", "UpperArmL", "UpperArmR"], "BOTTOM": ["Pelvis", "ThighL", "ThighR"], "SHOES": ["FootL", "FootR"], "BAG": ["Bag"]}
const FACING := {"HEADWEAR": 0.5, "TOP": 0.0, "BOTTOM": 0.4, "SHOES": 1.0, "BAG": PI - 0.3}      # what you see first

var turn := 0.0
var _table := Node3D.new()
var _cam := Camera3D.new()
var _shown := []


func _init() -> void:
	size = PIXELS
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
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.6
	sun.rotation = Vector3(-0.6, 0.5, 0)
	add_child(sun)
	add_child(_table)


## Put this on the table. Turning carries on where it was, so you can compare two of a kind.
func show_gear(cat: String, i: int) -> void:
	if _shown == [cat, i, Game.rider]: return
	if _shown.is_empty() or _shown[0] != cat: turn = FACING[cat]
	_shown = [cat, i, Game.rider]
	for c in _table.get_children(): c.free()
	var rig := RiderRig.new()
	_table.add_child(rig)
	rig.setup({cat: i, "WHO": Game.rider})
	rig.stand(0.0, 0.0, 0.0)
	var keep: Array = SHOW[cat].duplicate()
	if cat == "BOTTOM" and Game.kind(cat, i) == "work": keep += ["ShinL", "ShinR"]
	if cat == "TOP" and Game.kind(cat, i) in RiderRig.LONG: keep += ["ForearmL", "ForearmR"]
	var box := AABB()
	for n in keep:
		var p: MeshInstance3D = rig.parts[n]
		var at: Transform3D = p.transform if p.get_parent() == rig else rig.parts.Torso.transform * p.transform
		p.reparent(_table, false)
		p.transform = at
		for m in p.find_children("*", "MeshInstance3D", true, false) + [p]:
			if (n == "Torso" and m != p) or m.name.begins_with("Hair"): m.visible = false      # the head and the bag hang on it. The dummy is bald
			else: _undress(m)
		var b: AABB = at * p.get_aabb()
		if n == "Head": b = b.merge(at * rig.hat_node.transform * rig.hat_node.get_aabb())
		box = b if box.size == Vector3.ZERO else box.merge(b)
	rig.free()
	for c in _table.get_children(): c.position -= box.get_center()
	var wide := Vector2(box.size.x, box.size.z).length()                   # corner to corner, so it stays in the window all the way round
	_cam.position = Vector3(0, 0.22, 1).normalized() * maxf(box.size.y * 1.1, wide * PIXELS.y / PIXELS.x) * 0.56 / tan(deg_to_rad(_cam.fov / 2))
	_cam.look_at_from_position(_cam.position, Vector3.ZERO)
	_table.rotation.y = PI - turn


## Whoever wears it is a shop dummy.
func _undress(m: MeshInstance3D) -> void:
	for k in m.mesh.get_surface_count():
		if m.mesh.surface_get_material(k).resource_name in ["skin", "face", "arm", "noise#26262a"]: m.set_surface_override_material(k, Psx.mat("noise", DUMMY))


func _process(dt: float) -> void:
	if render_target_update_mode == SubViewport.UPDATE_DISABLED: return
	turn = fposmod(turn + dt * TURN, TAU)
	_table.rotation.y = PI - turn
