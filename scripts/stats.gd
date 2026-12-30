class_name Stats
## Everything that ever happened to you in a save, for the STATS window on the laptop. What is counted: Race._count. Races, places and money come from the save's log, so they go back to the first race.

const SINCE := "* SINCE 0.5.27"        # before that nobody was counting
const LOGGED := ["races", "wins", "podiums", "won", "spent", "home"]      # these go back to the first race all the same
## [section, [[what it is called, how to work it out from the save, what there is to say about it], ...]]
const PAGE := [
	["THE LONG ROAD", [
		["RACES", "races", "FINISHED, ONE WAY OR THE OTHER."],
		["WINS", "wins", "NOBODY REMEMBERS SECOND. YOU DO."],
		["PODIUMS", "podiums", "CLOSE ENOUGH TO GET PAID."],
		["DISTANCE", "miles", "AND YOU'RE STILL IN THE GARAGE."],
		["TIME IN THE SADDLE", "saddle", "YOU CAN'T FEEL YOUR HANDS."],
		["TOP SPEED", "top", "THE BRAKES WERE NEVER AN OPTION."],
		["MONEY WON", "won", "WHERE DID IT ALL GO?"],
		["MONEY SPENT", "spent", "OH."],
		["MOST RACED CITY", "home", "THEY KNOW YOUR FACE THERE."]]],
	["HOW IT HURT", [
		["HIT BY CARS", "down/CAR", "THEY DIDN'T SEE YOU. THEY SAY."],
		["HIT BY BUSES", "down/BUS", "IT WAS ON TIME FOR ONCE."],
		["HIT FROM BEHIND", "down/REAR", "LOOK BACK. IT'S FREE."],
		["TRIPPED OVER A CRASH", "down/TRIP", "IT WAS LYING RIGHT THERE."],
		["RAN INTO SOMEBODY", "down/PED", "THEY HAD THE RIGHT OF WAY."],
		["RODE INTO A WALL", "down/WALL", "THE WALL HASN'T MOVED IN YEARS."],
		["SLID OUT", "down/SLIDE", "TOO FAST. TOO LONG. TOO BAD."],
		["TAKEN OUT BY A U-LOCK", "down/U-LOCK", "IT'S A LOCK. READ THE BOX."],
		["BIKES TOTALED", "totaled", "THE FRAME IS FINE. IT ISN'T."],
		["ALL OF IT TOGETHER", "falls", "GET UP. YOU'RE BLOCKING THE LANE."]]],
	["WHAT YOU DID", [
		["U-LOCK HITS", "hit", "THEY STARTED IT. MOST OF THEM."],
		["SWINGS THAT LANDED", "aim", "THE AIR HAD IT COMING TOO."],
		["RIDERS TAKEN DOWN", "takedowns", "ONE BAR EACH. FAIR TRADE."],
		["PEDESTRIANS BUMPED", "person", "SORRY. SORRY. SORRY."],
		["DISTANCE SKIDDED", "skidded", "THAT USED TO BE A TIRE."],
		["SLIDE BOOSTS", "boost", "ON PURPOSE, EVERY TIME."],
		["HOPS", "hop", "MOST OF THEM OVER NOTHING."],
		["BARS EATEN", "eat", "THEY ALL TASTE LIKE CARDBOARD."]]],
	["YOUR FAVORITE PERSON", [
		["YOU KEEP FIGHTING", "foe", "ONE OF YOU SHOULD APOLOGIZE."],
		["YOU HIT THEM", "foe/hit", "ROUGHLY WHERE IT HURTS."],
		["THEY HIT YOU", "foe/struck", "THEY REMEMBER IT DIFFERENTLY."],
		["YOU PUT THEM DOWN", "foe/takedowns", "GENTLY. WITH A LOCK."],
		["THEY PUT YOU DOWN", "foe/downed", "YOU TRIPPED."]]]]


## The rows for a save: [[called, value, comment, the section that starts here or ""], ...]. ARCADE has no money, and without a rival there is nothing to say about them.
static func rows(d: Dictionary, money := true) -> Array:
	var all := []
	for part in PAGE:
		var first := true
		for r: Array in part[1]:
			if not money and r[1] in ["won", "spent"] or r[1].begins_with("foe/") and foe(d.get("stats", {})) == "": continue
			var now := value(d, r[1])
			all.append([r[0] + ("*" if old(d) and not r[1] in LOGGED else ""), now, "GIVE IT TIME." if now == "NOBODY YET" else r[2], part[0] if first else ""])
			first = false
	return all


## Has it raced since before everything was counted?
static func old(d: Dictionary) -> bool:
	return d.get("races", 0) > d.get("stats", {}).get("starts", 0)


static func value(d: Dictionary, what: String) -> String:
	var s: Dictionary = d.get("stats", {})
	match what:
		"races", "wins": return many(d.get(what, 0))
		"podiums": return many(_raced(d).filter(func(l: Dictionary) -> bool: return int(l.place) in [1, 2, 3]).size())
		"miles": return far(s.get("metres", 0.0))
		"saddle": return spell(s.get("secs", 0.0))
		"top": return "%d MPH" % int(s.get("top", 0.0) * 2.237)      # as on the screen in a race
		"won", "spent": return Shop.cash(roundi(_sum(d, "won" if what == "won" else "for")))
		"home": return _home(d)
		"falls": return many(_all(s.get("down", {})))
		"aim": return "%d%%" % mini(roundi(100.0 * s.get("hit", 0) / s.swing), 100) if s.get("swing", 0) > 0 else "-"
		"skidded": return far(s.get("skidded", 0.0))
	if what.begins_with("foe"):
		var them := foe(s)
		if them == "": return "NOBODY YET" if what == "foe" else "-"
		return them if what == "foe" else many(s.rivals[them].get(what.get_slice("/", 1), 0))
	if what.begins_with("down/"): return many(s.get("down", {}).get(what.get_slice("/", 1), 0))
	return many(s.get(what, 0))


## The rival you have traded the most U-lock hits with, if it is enough to call it something. The same idea as the nemesis of a cup.
static func foe(s: Dictionary) -> String:
	var worst := ""
	var most := Cup.BEEF - 1
	for who in s.get("rivals", {}):
		var hits := int(s.rivals[who].get("hit", 0)) + int(s.rivals[who].get("struck", 0))
		if hits > most:
			worst = who
			most = hits
	return worst


static func _raced(d: Dictionary) -> Array:
	return d.get("log", []).filter(func(l: Dictionary) -> bool: return l.has("place"))


static func _sum(d: Dictionary, key: String) -> float:
	return d.get("log", []).reduce(func(sum: float, l: Dictionary) -> float: return sum + float(l.get(key, 0)), 0.0)


static func _all(of: Dictionary) -> int:
	return of.values().reduce(func(sum: int, n: Variant) -> int: return sum + int(n), 0)


static func _home(d: Dictionary) -> String:
	var n := {}
	var best := ""
	for l in _raced(d):
		n[l.city] = n.get(l.city, 0) + 1
		if best == "" or n[l.city] > n[best]: best = l.city
	return "-" if not best in CityMap.LEVELS else CityMap.info(CityMap.LEVELS.find(best)).NAME


## 12,345
static func many(n: Variant) -> String:
	var s := str(int(n))
	for at in range(s.length() - 3, 0, -3): s = s.insert(at, ",")
	return s


## Metres in, feet or miles out, like the speed.
static func far(metres: float) -> String:
	var miles := metres / 1609.344
	if miles < 0.2: return many(roundi(metres * 3.2808)) + " FT"
	return "%.1f MILES" % miles if miles < 100.0 else many(roundi(miles)) + " MILES"


static func spell(secs: float) -> String:
	var min_ := int(secs) / 60
	return "%d H %02d MIN" % [min_ / 60, min_ % 60] if min_ >= 60 else "%d MIN" % min_
