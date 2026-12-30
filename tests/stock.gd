extends RefCounted
## Shortcuts for trying the shop out, by key: in the garage M is $1,000, and on an empty save slot T starts somebody a few races in and Y somebody with nearly everything.
## Shared builds leave tests/ out, and the shortcuts with it.

static func hint(m: Menu) -> String:
	return "TEST KEYS  T A FEW RACES IN   Y NEARLY EVERYTHING" if m.page == "slots" and m.card < Save.SLOTS and m.saves[m.card].is_empty() else "TEST KEY  M +$1,000" if m.page == "garage" and m.section in Menu.CATS else ""


static func key(m: Menu, k: Key) -> void:
	if m.page == "garage" and Save.slot > 0 and k == KEY_M:
		Save.mine.money += 1000
		Save.write()
		Game.sfx("count", -6.0)
	if m.page != "slots" or m.card == Save.SLOTS or not m.saves[m.card].is_empty() or m.hard >= 0 or not k in [KEY_T, KEY_Y]: return
	Save.open(m.card + 1)
	if k == KEY_T: few()
	else: lots()
	Save.write()
	m._look_in()
	m._show_card()


static func few() -> void:
	Save.mine.merge({"money": 85, "races": 6, "wins": 1}, true)
	for it in [["HEADWEAR", "beanie", 0], ["TOP", "tee", 1], ["TIRES", "gum", 0]]:
		var i: int = Game.variants(it[0], it[1])[it[2]]
		Save.mine.owned[it[0]].append(Game.PARTS[it[0]][i][1])
		Game.loadout[it[0]] = i


## All but the last of everything.
static func lots() -> void:
	Save.mine.merge({"money": 2400, "races": 420, "wins": 275}, true)
	for cat in Game.PARTS:
		var keys: Array = Game.PARTS[cat].map(func(o: Array) -> String: return o[1])
		Save.mine.owned[cat] = keys.slice(0, -1).filter(func(k: String) -> bool: return k != "none")
		Game.loadout[cat] = keys.size() - 2
