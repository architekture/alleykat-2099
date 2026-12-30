class_name Shop
## What a race pays and what everything costs. To tune the economy, change a number here.

const PURSE := [100, 50, 25]                 # first, second, third. Nobody else, on any difficulty

## What the first of a type costs, and each one after it. A type (or for chains and grips the whole category) goes by its name in Game.kind,
## and an item with a price of its own by its key in Game.PARTS. The free ones count: another beater is an "after it" from the start.
const PRICES := {
	"beater": [150, 90], "keirin": [500, 375], "lopro": [1250, 1125],
	"lopro_fudge": [1400, 1260], "lopro_fudge_viz": [1400, 1260], "lopro_gas": [1600, 1440], "lopro_gas_pearl": [1600, 1440],
	"box": [100, 60], "deep": [350, 265], "tri": [950, 855],
	"steel": [50, 30], "alloy": [150, 115], "disc": [400, 360],
	"chop": [50, 30], "bull": [120, 90], "drop": [250, 190], "drop_aero": [450, 400],
	"slick": [40, 25], "gum": [60, 45], "pink": [120, 90],
	"GRIPS": [30, 30], "swirl": [60, 60], "petrol": [60, 60], "brass": [60, 60],
	"CHAIN": [30, 30], "shine_chain#f0b020": [60, 60],
	"cap": [25, 15], "beanie": [25, 15], "bucket": [30, 20], "cone": [40, 25], "helmet": [60, 45], "racer": [150, 115],
	"plain": [25, 15], "tank": [30, 20], "tee": [35, 20], "league": [45, 25], "hoodie": [80, 60], "surplus": [90, 70], "jersey": [100, 75], "wind": [110, 85],
	"cutoffs": [25, 15], "cargo": [40, 25], "runner": [40, 25], "work": [60, 45], "lycra": [70, 55],
	"hitop": [50, 30], "slipon": [40, 25], "lowtop": [60, 45], "road": [150, 150],
	"messenger": [100, 60], "sling": [60, 45], "rolltop": [120, 90], "pack": [160, 120],
	"mitt": [25, 15], "bmx": [30, 20], "winter": [40, 25], "crew": [10, 5], "tall": [15, 10], "ankle": [10, 5]}


static func purse(place: int) -> int:
	return PURSE[place - 1] if place >= 1 and place <= PURSE.size() else 0


## What it costs you now.
static func price(cat: String, i: int) -> int:
	var what := Game.kind(cat, i)
	var pair: Array = PRICES.get(Game.PARTS[cat][i][1], PRICES.get(what, PRICES.get(cat, [])))
	return pair[int(Game.variants(cat, what).any(Save.owns.bind(cat)))]


## $1,240
static func cash(n: int) -> String:
	var s := str(n)
	for i in range(s.length() - 3, 0, -3): s = s.insert(i, ",")
	return "$" + s
