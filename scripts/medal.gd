class_name Medal
## What the first three of a cup take home: one medallion and one ribbon for each cup, in gold, silver or bronze. Models: tools/medal_models.py.

const DROP := 0.23                 # from the nail to the middle of the medallion


## Hanging from its origin, facing +Z.
static func make(cup: String, place: int) -> Node3D:
	var all := Node3D.new()
	var tints := {}
	for what in ["shine_medal_" + cup, "shine_medal_edge"]: tints[what] = Trophy.METAL[place]
	for part in ["Medal_", "Ribbon_"]: all.add_child(Psx.part("medals", part + cup, {}, tints))
	return all
