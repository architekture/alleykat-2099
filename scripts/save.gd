class_name Save
## The save slots: who rides, what they own and what they have done. Sound, controls and display belong to all of them, see Game.save_settings.
## ARCADE has a file of its own: there everything is yours and nothing is at stake. It remembers what you had on, and counts its own lifetime stats.
## A slot is a JSON file. Items go by their key in Game.PARTS and cities by their id, so adding or moving some never mixes up what anybody has.

const SLOTS := 3
const CASH := 45                             # what a new rider has in their pocket

static var slot := 0                         # the one you are playing, from 1. 0: none, and nothing is at stake (ARCADE, demos, tests, --race)
static var arcade := false
static var mine := {}                        # what is in it


static func path(n: int) -> String:
	return Game.save_path.get_basename() + ("_slot_%d.json" % n if n > 0 else "_arcade.json")


## What everybody starts in, as places in Game.PARTS.
static func starters() -> Dictionary:
	var fit := {}
	for cat in Game.PARTS: fit[cat] = maxi(place(cat, Game.FREE.get(cat, "")), 0)
	return fit


## Where an item is in Game.PARTS[cat], or -1 if there is no such thing.
static func place(cat: String, key: String) -> int:
	for i in Game.PARTS[cat].size(): if Game.PARTS[cat][i][1] == key: return i
	return -1


static func _keys(fit: Dictionary) -> Dictionary:
	var keys := {}
	for cat in Game.PARTS: keys[cat] = Game.PARTS[cat][fit[cat]][1]
	return keys


static func fresh() -> Dictionary:
	var fit := _keys(starters())
	var owned := {}
	for cat in fit: owned[cat] = [fit[cat]]
	return {"version": 1, "money": CASH, "rider": Riders.all[0].id, "city": CityMap.LEVELS[0], "difficulty": "NORMAL", "loadout": fit, "owned": owned, "races": 0, "wins": 0, "trophies": {}, "stats": {}, "career": Cup.fresh(), "log": []}


## What is in a slot, from its backup if need be. Empty if nobody is there, and {"broken": true} if somebody was but neither file can be read.
static func read(n: int) -> Dictionary:
	var files := [path(n), path(n) + ".bak"]
	for f in files:
		var d := _parse(f)
		if not d.is_empty(): return d
	return {"broken": true} if files.any(FileAccess.file_exists) else {}


## What used to be something else: whoever had the one has the other.
const SWAPPED := {"league/shirt_lug": "league/shirt_bees", "league/shirt_sal": "league/shirt_guppies", "wind/wind_zebra": "wind/wind_floor",
	"keirin": "keirin_dusk", "keirin_photo": "keirin_bend_black", "disc_vinyl": "disc_carbon"}

static func _parse(file: String) -> Dictionary:
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or not json.data is Dictionary: return {}
	for k in ["loadout", "owned"]: if not json.data.get(k) is Dictionary: return {}
	var d: Dictionary = json.data.merged(fresh())
	for k in ["money", "races", "wins"]: d[k] = int(d[k])      # JSON only knows fractions
	for cat in d.loadout: d.loadout[cat] = SWAPPED.get(d.loadout[cat], d.loadout[cat])
	for cat in d.owned: if d.owned[cat] is Array: d.owned[cat] = d.owned[cat].map(func(key: Variant) -> Variant: return SWAPPED.get(key, key))
	var first: Dictionary = fresh().owned
	for cat in first: if not cat in d.owned: d.owned[cat] = first[cat]      # from before there was such a thing: everybody gets the first pair
	if not json.data.has("trophies"):                          # from before there were any: they were earned all the same
		for l in d.log: if l.has("place"): _shelve(d, l.city, int(l.place))
	for c in d.trophies: d.trophies[c] = int(d.trophies[c])
	if not json.data.has("career"):
		for l in d.log: if l.has("place") and not l.city in d.career.kept: d.career.kept.append(l.city)
	return d


## The outfit in a slot, with who is in it. Whatever is not theirs (unless `all` is), or no longer in the game, is back to what you started with.
static func outfit(d: Dictionary, all := false) -> Dictionary:
	var fit := starters()
	for cat in fit:
		var key := str(d.loadout.get(cat, ""))
		if place(cat, key) >= 0 and (all or key == "none" or key in d.owned.get(cat, [])): fit[cat] = place(cat, key)
	return fit.merged({"WHO": Riders.of(d.rider).id})


## Everything there is to own, and how much of it is in a slot. Going without a hat or a bag is not a thing you own.
static func total(cats: Array = Game.PARTS.keys()) -> int:
	var n := 0
	for cat in cats: for o in Game.PARTS[cat]: n += int(o[1] != "none")
	return n


static func count(d: Dictionary, cats: Array = Game.PARTS.keys()) -> int:
	var n := 0
	for cat in cats: for o in Game.PARTS[cat]: n += int(o[1] != "none" and o[1] in d.owned.get(cat, []))
	return n


## Is it yours? With no slot open everything is.
static func owns(i: int, cat: String) -> bool:
	var key: String = Game.PARTS[cat][i][1]
	return slot == 0 or key == "none" or key in mine.owned.get(cat, [])


## False if you cannot pay for it.
static func buy(cat: String, i: int) -> bool:
	var cost := Shop.price(cat, i)
	if owns(i, cat) or cost > mine.money: return false
	mine.money -= cost
	mine.owned.get_or_add(cat, []).append(Game.PARTS[cat][i][1])
	_note({"bought": Game.PARTS[cat][i][1], "for": cost})
	write()
	return true


## Play this slot. With nobody in it, a new rider starts there. A broken one stays as it is: false.
static func open(n: int) -> bool:
	var d := read(n)
	if d.has("broken"): return false
	mine = d if d else fresh()
	slot = n
	arcade = false
	_step_in()
	return true


## Everything unlocked, nothing at stake.
static func open_arcade() -> void:
	var d := read(0)
	mine = fresh() if d.is_empty() or d.has("broken") else d
	slot = 0
	arcade = true
	_step_in()


static func _step_in() -> void:
	var fit := outfit(mine, arcade)
	Game.rider = fit.WHO
	fit.erase("WHO")
	Game.loadout = fit
	Game.level = maxi(CityMap.LEVELS.find(mine.city), 0)
	Game.difficulty = maxi(Game.DIFFICULTY.map(func(o: Array) -> String: return o[0]).find(mine.difficulty), 0)
	write()


## The new file is finished before the old one makes way, and the old one stays as a backup: a power cut costs you nothing.
static func write() -> void:
	if slot == 0 and not arcade: return
	mine.merge({"rider": Game.rider, "city": CityMap.LEVELS[Game.level], "difficulty": Game.DIFFICULTY[Game.difficulty][0], "loadout": _keys(Game.loadout)}, true)
	var p := path(slot)
	var f := FileAccess.open(p + ".new", FileAccess.WRITE)
	if f == null: return
	var whole := f.store_string(JSON.stringify(mine, "\t"))
	f.close()
	if not whole: return
	if not _parse(p).is_empty(): DirAccess.rename_absolute(p, p + ".bak")
	DirAccess.rename_absolute(p + ".new", p)


static func erase(n: int) -> void:
	for end in ["", ".bak", ".new"]:
		if FileAccess.file_exists(path(n) + end): DirAccess.remove_absolute(path(n) + end)
	if slot == n: slot = 0


## The best trophy of every city goes on the shelf: {city: place}.
static func _shelve(d: Dictionary, city: String, place_: int) -> void:
	if place_ in [1, 2, 3]: d.trophies[city] = mini(place_, d.trophies.get(city, 3))


## Which one you have from a city, or 0.
static func trophy(level: int) -> int:
	return mine.trophies.get(CityMap.LEVELS[level], 0) if slot > 0 else 0


## You crossed the line, or totaled the bike: then the place is 0. Pays the purse, and says how much that is.
static func raced(won_place: int, time: float, stats := {}) -> int:
	if slot == 0 and not arcade: return 0
	var won := 0 if arcade else Shop.purse(won_place)
	mine.races += 1
	mine.money += won
	if won_place == 1: mine.wins += 1
	_add(mine.stats, stats)
	if not arcade: _shelve(mine, CityMap.LEVELS[Game.level], won_place)
	_note({"city": CityMap.LEVELS[Game.level], "difficulty": Game.DIFFICULTY[Game.difficulty][0], "place": won_place, "time": snappedf(time, 0.01), "won": won}.merged({"in": Cup.now()} if Cup.now() != "" else {}))
	write()
	return won


## You left before the end. What happened until then still happened.
static func left(stats: Dictionary) -> void:
	if slot == 0 and not arcade or stats.is_empty(): return
	_add(mine.stats, stats)
	write()


## Lifetime stats, see Race._count. It all adds up, except your top speed.
static func _add(to: Dictionary, what: Dictionary) -> void:
	for k in what:
		if what[k] is Dictionary: _add(to.get_or_add(k, {}), what[k])
		elif k == "top": to[k] = maxf(to.get(k, 0.0), what[k])
		else: to[k] = to.get(k, 0) + what[k]


## Everything won and bought, with the date, to tune the prices by.
static func _note(what: Dictionary) -> void:
	mine.log.append({"at": Time.get_datetime_string_from_system()}.merged(what))
