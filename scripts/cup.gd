class_name Cup
## CAREER: four cups of six races, one after the other. A medal in one opens the next, and its cities with it.
## The first three of every race score, and most points take a cup. Level on points: most wins, then most second places, and so on down. How far you are is in your save, under "career":
##   cup      the one you are riding, or "" for one-off races
##   medals   {cup: the best you have done}
##   kept     cities raced before there were cups: those stay open
##   runs     {cup: {"field": the nine you ride against, by where they are from, "results": [everybody in order, for each race], "used": continues gone, "beef": {rival: U-lock hits between you}}}

const RACES := 6
const CONTINUES := {"EASY": 6, "NORMAL": 4, "HARD": 3}      # for a whole cup
const POINTS := [5, 3, 1]                     # for the first three of a race, nobody else
const PURSE := [200, 100, 50]                 # on top of what the races paid
const BEEF := 4                               # hits that make a nemesis: two knock somebody down
const YOU := "you"
const TH := ["", "1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH"]
const IDS := ["flat", "rolling", "hills", "grime"]
const ALL := {
	"flat": {"NAME": "FLAT BROKE", "FULL": "FLAT BROKE CUP", "REGION": "NORTH AMERICA", "COLORS": ["ff4a58", "5a96ff"], "CITIES": ["austin", "cdmx", "la", "nyc", "tucson", "seattle"]},
	"rolling": {"NAME": "ROLLING BLACKOUT", "FULL": "ROLLING BLACKOUT INVITATIONAL", "REGION": "EUROPE, AND KIGALI", "COLORS": ["ffd21e", "ff9a1e"], "CITIES": ["barcelona", "warsaw", "rome", "paris", "kigali", "lisbon"]},
	"hills": {"NAME": "HILLS TO PAY", "FULL": "HILLS TO PAY CHALLENGE", "REGION": "AROUND THE PACIFIC", "COLORS": ["2ee0c4", "ff7a62"], "CITIES": ["tokyo", "seoul", "sf", "jakarta", "hongkong", "valparaiso"]},
	"grime": {"NAME": "GRIME TRIALS", "FULL": "THE GRIME TRIALS", "REGION": "FOUR CONTINENTS", "COLORS": ["b87aff", "a8ee3a"], "CITIES": ["melbourne", "london", "montreal", "milan", "pittsburgh", "bogota"]}}


static func fresh() -> Dictionary:
	return {"cup": IDS[0], "medals": {}, "kept": [], "runs": {}}


static func _career() -> Dictionary:
	return Save.mine.career


## The cup your next race is in. "" for one-off races, in ARCADE, and with no slot open.
static func now() -> String:
	return _career().cup if Save.slot > 0 else ""


static func pick(id: String) -> void:
	_career().cup = id


static func medal(id: String) -> int:
	return int(_career().medals.get(id, 0)) if Save.slot > 0 else 0


static func is_open(id: String) -> bool:
	var i := IDS.find(id)
	return i == 0 or medal(IDS[i - 1]) > 0


## Which cup a city is in.
static func of(city: String) -> String:
	for id in IDS: if city in ALL[id].CITIES: return id
	return ""


## Can you ride a one-off there?
static func city_open(city: String) -> bool:
	return Save.slot == 0 or is_open(of(city)) or city in _career().kept


## The medal that opens it.
static func key_to(id: String) -> String:
	return "NEEDS A %s MEDAL." % ALL[IDS[maxi(IDS.find(id) - 1, 0)]].NAME


static func _run(id: String) -> Dictionary:
	return _career().runs.get(id, {}) if Save.slot > 0 else {}


static func started(id: String) -> bool:
	return Save.slot > 0 and not _run(id).is_empty()


## Races behind you.
static func done(id: String) -> int:
	return _run(id).get("results", []).size()


## Continues left, on the difficulty you are on now: change it in the middle of a cup and what you have used stays used.
static func continues(id: String) -> int:
	return maxi(allowed() - _used(id), 0)


static func allowed() -> int:
	return CONTINUES[Game.DIFFICULTY[Game.difficulty][0]]


static func _used(id: String) -> int:
	var run := _run(id)
	return int(run.get("used", 3 - int(run.get("continues", 3))))          # up to 0.6.2 a cup wrote down what was left of three


## Where race number `k` is, the next one if you do not say.
static func city(id: String, k := -1) -> String:
	return ALL[id].CITIES[mini(done(id) if k < 0 else k, RACES - 1)]


## Your place in race `k`, or 0 if that is still to come.
static func place(id: String, k: int) -> int:
	return _run(id).results[k].find(YOU) + 1 if k < done(id) else 0


## Ready for the next race: with nothing raced yet, this is where everybody signs up.
static func enter(id: String) -> void:
	if not _run(id).is_empty(): return
	_career().runs[id] = {"field": Rival.field(ALL[id].CITIES).map(func(k: int) -> String: return Rival.ROSTER[k][5]), "results": [], "used": 0, "beef": {}}


static func drop(id: String) -> void:
	_career().runs.erase(id)


## The nine, as numbers in Rival.ROSTER.
static func field(id: String) -> Array:
	return _run(id).field.map(Rival.from)


## What a race did for your feuds. rivals: as in Race.stats.
static func fight(id: String, rivals: Dictionary) -> void:
	var beef: Dictionary = _run(id).beef
	for racer in rivals:
		var hits := int(rivals[racer].get("hit", 0)) + int(rivals[racer].get("struck", 0))
		for r in Rival.ROSTER: if r[0] == racer and hits > 0: beef[r[5]] = int(beef.get(r[5], 0)) + hits


## A race is over. order: YOU and where the others are from, first to last.
static func record(id: String, order: Array) -> void:
	_run(id).results.append(order)


## The same race, now that more of them are in.
static func amend(id: String, order: Array) -> void:
	_run(id).results[-1] = order


## Another go at the race you just finished.
static func again(id: String) -> void:
	_run(id).results.pop_back()
	_run(id).used = _used(id) + 1


## You left in the middle of a race. That costs a continue, and without one you are last.
static func walk_out(id: String, order: Array) -> void:
	if continues(id) > 0:
		_run(id).used = _used(id) + 1
		return
	order.erase(YOU)
	record(id, order + [YOU])


## Your points so far.
static func points(id: String) -> int:
	var sum := 0
	for k in done(id): sum += _worth(place(id, k))
	return sum


static func _worth(at: int) -> int:
	return POINTS[at - 1] if at >= 1 and at <= POINTS.size() else 0


## Everybody, best first, as it was after `upto` races: [who, how often they were first, second, ... last, their place in each race, their points].
static func table(id: String, upto := RACES) -> Array:
	var results: Array = _run(id).get("results", []).slice(0, upto)
	var all := []
	for who in [YOU] + _run(id).get("field", []):
		var counts := []
		counts.resize(Rival.FIELD)
		counts.fill(0)
		var places := results.map(func(order: Array) -> int: return order.find(who) + 1)
		var sum := 0
		for at in places:
			counts[at - 1] += 1
			sum += _worth(at)
		all.append([who, counts, places, sum])
	all.sort_custom(func(a: Array, b: Array) -> bool:
		if a[3] != b[3]: return a[3] > b[3]
		for k in Rival.FIELD: if a[1][k] != b[1][k]: return a[1][k] > b[1][k]
		return not a[2].is_empty() and a[2][-1] < b[2][-1])                 # level all the way down: whoever won the last round
	return all


static func title(who: String) -> String:
	return "YOU" if who == YOU else Rival.ROSTER[Rival.from(who)][0]


## Whoever you have traded the most U-lock hits with, and how many: ["", 0] if it is not worth mentioning.
static func nemesis(id: String) -> Array:
	var worst := ["", 0]
	var beef: Dictionary = _run(id).get("beef", {})
	for who in beef: if int(beef[who]) >= maxi(BEEF, worst[1] + 1): worst = [who, int(beef[who])]
	return worst


## All six raced: hands out the medal and the money, and clears the way for another go. {"place", "won", "opened": the cup that is open now and was not before, or ""}
static func finish(id: String) -> Dictionary:
	var at := 1
	for row in table(id):
		if row[0] == YOU: break
		at += 1
	var after := IDS.find(id) + 1
	var shut: bool = after < IDS.size() and not is_open(IDS[after])
	var won: int = PURSE[at - 1] if at <= PURSE.size() else 0
	if won > 0:
		_career().medals[id] = mini(at, medal(id) if medal(id) > 0 else at)
		Save.mine.money += won
	var opened: String = IDS[after] if won > 0 and shut else ""
	if opened != "": pick(opened)
	Save._note({"cup": id, "difficulty": Game.DIFFICULTY[Game.difficulty][0], "medal": at, "won": won})
	drop(id)
	Save.write()
	return {"place": at, "won": won, "opened": opened}


## A slot in a few words, for its card.
static func brief(career: Dictionary) -> String:
	if career.cup == "": return "ONE-OFF RACES"
	return "%s  %d/%d" % [ALL[career.cup].NAME, career.runs.get(career.cup, {}).get("results", []).size(), RACES]
