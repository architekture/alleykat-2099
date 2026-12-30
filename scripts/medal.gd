class_name Medal
## What the first three of a cup take home: one medallion and one ribbon for each cup, in gold, silver or bronze. Models: tools/medal_models.py.

const DROP := 0.23                 # from the nail to the middle of the medallion
const TABLE := 0.0045              # how far behind its middle the table is, lying down


## Hanging from its origin, facing +Z. thrown: the ribbon as it falls on a table, for one that lies on its back.
static func make(cup: String, place: int, thrown := false) -> Node3D:
	var all := Node3D.new()
	var tints := {}
	for what in ["shine_medal_" + cup, "shine_medal_edge"]: tints[what] = Trophy.METAL[place]
	for part in ["Medal_", "Lay_" if thrown else "Ribbon_"]: all.add_child(Psx.part("medals", part + cup, {}, tints))
	return all
