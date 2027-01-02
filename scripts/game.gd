extends Node
## Autoload: input map, garage catalogue, settings, one-shot audio. What you own and have done is in scripts/save.gd.

# action: name, keyboard defaults, pad defaults. The first entry of each list is the main one: it is shown in prompts and replaced by remapping.
const ACTIONS := {
	"throttle": ["PEDAL", ["k:%d" % KEY_W, "k:%d" % KEY_UP], ["a:%d:1" % JOY_AXIS_TRIGGER_RIGHT]],
	"skid": ["SKID", ["k:%d" % KEY_S, "k:%d" % KEY_DOWN], ["a:%d:1" % JOY_AXIS_TRIGGER_LEFT]],
	"left": ["STEER LEFT", ["k:%d" % KEY_A, "k:%d" % KEY_LEFT], ["a:%d:-1" % JOY_AXIS_LEFT_X, "b:%d" % JOY_BUTTON_DPAD_LEFT]],
	"right": ["STEER RIGHT", ["k:%d" % KEY_D, "k:%d" % KEY_RIGHT], ["a:%d:1" % JOY_AXIS_LEFT_X, "b:%d" % JOY_BUTTON_DPAD_RIGHT]],
	"hop": ["HOP", ["k:%d" % KEY_SPACE], ["b:%d" % JOY_BUTTON_B]],
	"attack": ["SWING U-LOCK", ["k:%d" % KEY_E], ["b:%d" % JOY_BUTTON_X, "b:%d" % JOY_BUTTON_RIGHT_SHOULDER]],
	"eat": ["EAT NUTRITION BAR", ["k:%d" % KEY_F], ["b:%d" % JOY_BUTTON_DPAD_UP]],
	"aero": ["AERO TUCK", ["k:%d" % KEY_SHIFT], ["b:%d" % JOY_BUTTON_A]],
	"look_back": ["LOOK BACK", ["k:%d" % KEY_Q], ["b:%d" % JOY_BUTTON_DPAD_DOWN]],
	"reset_bike": ["RESET BIKE", ["k:%d" % KEY_R], ["b:%d" % JOY_BUTTON_BACK]],
	"pause": ["PAUSE", ["k:%d" % KEY_ESCAPE], ["b:%d" % JOY_BUTTON_START]]}
# Defaults that have moved: action, the BINDS they moved in, which device, what they were. An older save still holding one gets the new default; anything you chose yourself stays.
const BINDS := 3
const MOVED := {"eat": [2, "pad", ["b:%d" % JOY_BUTTON_A]], "aero": [2, "pad", ["b:%d" % JOY_BUTTON_B]], "look_back": [2, "pad", ["b:%d" % JOY_BUTTON_Y, "b:%d" % JOY_BUTTON_LEFT_SHOULDER]],
	"skid": [3, "key", ["k:%d" % KEY_S, "k:%d" % KEY_SPACE, "k:%d" % KEY_DOWN]]}
# menu navigation is not remappable, so no set of bindings can lock you out
const FIXED := {
	"menu_up": ["k:%d" % KEY_W, "k:%d" % KEY_UP, "b:%d" % JOY_BUTTON_DPAD_UP, "a:%d:-1" % JOY_AXIS_LEFT_Y],
	"menu_down": ["k:%d" % KEY_S, "k:%d" % KEY_DOWN, "b:%d" % JOY_BUTTON_DPAD_DOWN, "a:%d:1" % JOY_AXIS_LEFT_Y],
	"menu_left": ["k:%d" % KEY_Q, "b:%d" % JOY_BUTTON_LEFT_SHOULDER],                 # one page over
	"menu_right": ["k:%d" % KEY_E, "b:%d" % JOY_BUTTON_RIGHT_SHOULDER],
	"accept": ["k:%d" % KEY_ENTER, "k:%d" % KEY_SPACE, "b:%d" % JOY_BUTTON_A],
	"back": ["k:%d" % KEY_ESCAPE, "k:%d" % KEY_BACKSPACE, "b:%d" % JOY_BUTTON_B],
	"opt_prev": ["k:%d" % KEY_A, "k:%d" % KEY_LEFT, "b:%d" % JOY_BUTTON_DPAD_LEFT, "a:%d:-1" % JOY_AXIS_LEFT_X],      # change what is on it
	"opt_next": ["k:%d" % KEY_D, "k:%d" % KEY_RIGHT, "b:%d" % JOY_BUTTON_DPAD_RIGHT, "a:%d:1" % JOY_AXIS_LEFT_X],
	"spin": ["k:%d" % KEY_V, "b:%d" % JOY_BUTTON_Y],                                    # look at it from all sides
	"erase": ["k:%d" % KEY_X, "k:%d" % KEY_DELETE, "b:%d" % JOY_BUTTON_X],                   # a save slot
	"go": ["k:%d" % KEY_R, "b:%d" % JOY_BUTTON_START],
	"quit_race": ["k:%d" % KEY_BACKSPACE]}
const PAD_NAMES := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "BACK", JOY_BUTTON_START: "START",
	JOY_BUTTON_GUIDE: "GUIDE", JOY_BUTTON_LEFT_STICK: "L3", JOY_BUTTON_RIGHT_STICK: "R3", JOY_BUTTON_LEFT_SHOULDER: "LB", JOY_BUTTON_RIGHT_SHOULDER: "RB",
	JOY_BUTTON_DPAD_UP: "D-PAD UP", JOY_BUTTON_DPAD_DOWN: "D-PAD DOWN", JOY_BUTTON_DPAD_LEFT: "D-PAD LEFT", JOY_BUTTON_DPAD_RIGHT: "D-PAD RIGHT"}
const SPARES := {"key": [KEY_F, KEY_G, KEY_C, KEY_V, KEY_X], "pad": [JOY_BUTTON_Y, JOY_BUTTON_B, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_STICK, JOY_BUTTON_LEFT_STICK]}
const STATS := ["SPEED", "ACCEL", "HANDLING", "TOUGHNESS"]
const BASE := [3, 3, 3, 3]
const GEAR := {"steel": [0.06, 0.12, -0.01], "alloy": [0.07, -0.08, 0.0], "disc": [-0.08, -0.19, 0.02]}      # per type of CRANKS, what it does to your top speed: up a rolling hill, up a steep one, and on the way down
const MUSIC_DB := -13.0
const BUSES := ["ANNOUNCER", "OPPONENTS", "DRIVERS", "AMBIENT", "MUSIC"]      # one volume each. DRIVERS has the people on the sidewalk too, AMBIENT every sound effect
const LOUDEST := 10
# each option: display name, model/material key, stat deltas, blurb. Save files go by the key: never change one that players may own
const PARTS := {
	# bike. Key = models named <What>_<key> in bike.blend, a chain's and a grip's is its material ("stock": whatever the bars came with), a tire's is in BikeVisual.TIRES. Every variant of a type rides the same: same numbers.
	"FRAME": [["RUST BUCKET", "beater", [0, 1, 1, 3], "PULLED FROM A CREEK. WILL OUTLIVE YOU."],
		["GOLDEN HOUR", "keirin_dusk", [2, 1, 2, 1], "LOOKS BEST RIGHT BEFORE IT GETS DARK."],
		["LO-PRO 2099", "lopro", [3, 2, 1, -1], "STOLEN AERO. FAST, BRITTLE."],
		["RATTLE CAN", "beater_primer", [0, 1, 1, 3], "THREE COATS. ONE OF THEM ON THE BIKE."],
		["GRANDMA'S MIXTE", "beater_mixte", [0, 1, 1, 3], "SHE WANTS IT BACK BY SUNDAY."],
		["PAPER ROUTE", "beater_klunk", [0, 1, 1, 3], "LAST DELIVERY: 1987. THE DOG IS STILL ANGRY."],
		["SILENT TREATMENT", "keirin_bend_black", [2, 1, 2, 1], "SAYS NOTHING. SPARKLES ABOUT IT."],
		["CHROME ALONE", "keirin_lugs", [2, 1, 2, 1], "HAND-CUT LUGS. DON'T LEAN IT ON ANYTHING."],
		["SHORT TEMPER", "keirin_bend", [2, 1, 2, 1], "THEY BENT THE SEAT TUBE ON PURPOSE."],
		["KOGARASHI", "lopro_wind", [3, 2, 1, -1], "COLD WIND, FLAT TUBES, STEEP PRICES."],
		["LIQUIDATED", "lopro_lime", [3, 2, 1, -1], "FROG GREEN. THE SPONSOR RAN OUT OF GAS."],
		["BANNED TWICE", "lopro_mono", [3, 2, 1, -1], "NO SEAT STAYS. HALF A FORK. THE RULEBOOK HAS A PICTURE OF IT."],
		["FUDGE FACTOR", "lopro_fudge", [3, 2, 1, -1], "MARGIN OF ERROR: ABOUT ONE CAR DOOR."],
		["NOBLE GAS", "lopro_gas", [3, 2, 1, -1], "INERT UNTIL THE LIGHT CHANGES."],
		["JAWBREAKER", "keirin_speckle", [2, 1, 2, 1], "HARD CANDY SHELL. ASK YOUR DENTIST."],
		["CURLY FRIES", "keirin_curl", [2, 1, 2, 1], "THE STAYS ARE WAVY. NOBODY REMEMBERS WHY."],
		["MILK RUN", "beater_milk", [0, 1, 1, 3], "THE CRATE IS PROPERTY OF THE DAIRY. SO IS THE BIKE."],
		["FUDGE WARNING", "lopro_fudge_viz", [3, 2, 1, -1], "THEY STILL SAID THEY DIDN'T SEE YOU."],
		["PEARL CLUTCHER", "lopro_gas_pearl", [3, 2, 1, -1], "GASPS ARE STANDARD EQUIPMENT."],
		["PERMANENT WAVE", "keirin_curl_perm", [2, 1, 2, 1], "SET IN 1974. STILL HOLDING."]],
	"BARS": [["CHOPPED FLATS", "chop", [0, 0, 2, 0], "HACKSAWED TO FIT BETWEEN MIRRORS."],
		["BULLHORNS", "bull", [0, 2, 0, 0], "LEVERAGE FOR STANDING STARTS."],
		["TRACK DROPS", "drop", [2, 0, -1, 0], "LOW, LONG, UNCOMFORTABLE."],
		["HIGH RISE", "chop_rise", [0, 0, 2, 0], "THE RENT WENT UP. SO DID THE BARS."],
		["SHORT NOTICE", "chop_black", [0, 0, 2, 0], "SAME HACKSAW. BETTER SPRAY PAINT."],
		["SMALL FORTUNE", "chop_gold", [0, 0, 2, 0], "YOU SAWED OFF THE EXPENSIVE PART."],
		["BEAR MARKET", "bull_black", [0, 2, 0, 0], "EVERYTHING IS DOWN EXCEPT YOUR ELBOWS."],
		["BULL MARKET", "bull_gold", [0, 2, 0, 0], "BUY HIGH. RIDE LOW."],
		["DROP DEAD", "drop_black", [2, 0, -1, 0], "BLACK BARS, BLACK HEART, BLACK TOENAILS."],
		["OLYMPIC DROPOUT", "drop_gold", [2, 0, -1, 0], "THEY KEPT THE MEDAL. YOU KEPT THE COLOR."],
		["TUNNEL VISION", "drop_aero", [2, 0, -1, 0], "RAW CARBON, ONE PIECE. SO IS THE BILL."]],
	"GRIPS": [["AS FOUND", "stock", [0, 0, 0, 0], "WHATEVER THE BARS CAME WITH."],
		["GAFFER", "grip#24242a", [0, 0, 0, 0], "HOLDS THE BIKE TOGETHER. HOLDS YOU TOGETHER."],
		["FRESH LINEN", "grip#f6f3ea", [0, 0, 0, 0], "GRAY BY TUESDAY."],
		["BUBBLE WRAP", "grip#ff50ac", [0, 0, 0, 0], "PINK, SOFT, HARD TO LEAVE ALONE."],
		["POOL RULES", "grip#34e0dc", [0, 0, 0, 0], "NO RUNNING. NO DIVING. NO BRAKES."],
		["FIRE DRILL", "grip#ea2a1e", [0, 0, 0, 0], "LEAVE THE BUILDING. TAKE THE BIKE."],
		["PAINTER'S TAPE", "grip#2478ff", [0, 0, 0, 0], "COMES OFF CLEAN. YOU WON'T."],
		["KEY LIME", "grip#9eea20", [0, 0, 0, 0], "SOUR, STICKY, GONE BY SUMMER."],
		["LAVA LAMP", "swirl", [0, 0, 0, 0], "STARE AT IT. NOT WHILE RIDING."],
		["PARKING LOT", "petrol", [0, 0, 0, 0], "THE PRETTIEST PART OF ANY PUDDLE."],
		["SPEAKEASY", "brass", [0, 0, 0, 0], "KNOCK TWICE. LOSE YOUR GRIP ONCE."]],
	"RIMS": [["BENT BOX RIMS", "box", [0, 1, 0, 1], "32 SPOKES, 29 OF THEM TIGHT."],
		["DEEP-V PINKS", "deep", [1, 0, 0, 2], "HEAVY, LOUD, HARD TO KILL."],
		["TRI-SPOKES", "tri", [2, 0, 1, -1], "HUMS LIKE A UFO ABOVE 30."],
		["SUNDAY BEST", "box_polish", [0, 1, 0, 1], "POLISHED WITH SOMEBODY ELSE'S TOOTHBRUSH."],
		["SNOWFLAKES", "box_snow", [0, 1, 0, 1], "LACED BY A FRIEND. STILL A FRIEND, SOMEHOW."],
		["YARD SALE", "box_polo", [0, 1, 0, 1], "THE SIGN WAS FREE. THE SALE WAS OVER."],
		["FOOL'S GOLD", "deep_gold", [1, 0, 0, 2], "NOT REAL GOLD. REAL STUPID MONEY."],
		["BEST OFFER", "deep_odd", [1, 0, 0, 2], "TWO WHEELS, TWO SELLERS, NO QUESTIONS."],
		["BLACK EYES", "deep_pair", [1, 0, 0, 2], "PAIRED SPOKES. BREAK ONE, WALK HOME."],
		["AFTER HOURS", "tri_night", [2, 0, 1, -1], "BLACK WHEELS, NO LIGHTS. SEE YOU IN COURT."],
		["FIVE STAR", "tri_five", [2, 0, 1, -1], "ONE REVIEW. YOU WROTE IT."],
		["HYPNOSIS", "tri_disc", [2, 0, 1, -1], "YOU ARE GETTING VERY SLEEPY. YOU ARE IN TRAFFIC."],
		["CLEAN SLATE", "deep_white", [1, 0, 0, 2], "WHITE FOR EXACTLY ONE RACE."],
		["LIME & PUNISHMENT", "deep_lime", [1, 0, 0, 2], "THE STICKERS ARE THE CHEAP PART."],
		["FATAL ERROR", "deep_blue", [1, 0, 0, 2], "HAVE YOU TRIED FALLING OFF AND ON AGAIN?"]],
	"CRANKS": [["PARTS BIN", "steel", [0, 2, 0, 0], "SPINNY. EATS HILLS. RUNS OUT OF LEGS ON THE FLAT."],
		["PLAIN SILVER", "alloy", [1, 1, 0, 0], "THE HONEST GEAR. LIKES A ROAD THAT CAN'T MAKE UP ITS MIND."],
		["DINNER PLATE", "disc", [3, -1, 0, 0], "A WALL UPHILL. A MISSILE EVERYWHERE ELSE."],
		["CREAMSICLE", "steel_creme", [0, 2, 0, 0], "ORANGE OUTSIDE, RUST INSIDE. MELTS HILLS."],
		["ONE-PIECE WONDER", "steel_bmx", [0, 2, 0, 0], "OFF A KID'S BMX. CLIMBS LIKE A KID, TOO."],
		["HEART ATTACK", "steel_heart", [0, 2, 0, 0], "LOVES A HILL. YOURS IS A DIFFERENT STORY."],
		["BLACK COFFEE", "alloy_black", [1, 1, 0, 0], "NO SUGAR, NO SURPRISES. GOES WITH EVERYTHING."],
		["GRAPE SODA", "alloy_spider", [1, 1, 0, 0], "FIVE ARMS, ALL FLAT. NOT GREAT, NOT BAD, PURPLE."],
		["GOLD TOOTH", "alloy_gold", [1, 1, 0, 0], "FORTY-EIGHT OF THEM, ACTUALLY."],
		["CARBON DATING", "disc_carbon", [3, -1, 0, 0], "FOURTEEN LAYERS. OLDER THAN IT LOOKS. HATES HILLS."],
		["BUZZKILL", "disc_saw", [3, -1, 0, 0], "CUTS THROUGH TRAFFIC. AND PANTS. STALLS IN HILLS."],
		["BRAIN FREEZE", "alloy_blue", [1, 1, 0, 0], "TOO MUCH, TOO FAST, TOO BLUE."],
		["RED HANDED", "alloy_red", [1, 1, 0, 0], "CAUGHT WITH GREASE ON BOTH."],
		["GREEN LIGHT", "alloy_green", [1, 1, 0, 0], "YOU'VE HEARD OF THEM. NEVER WAITED FOR ONE."],
		["SWISS ACCOUNT", "disc_mill", [3, -1, 0, 0], "CUT FROM ONE BLOCK. NOBODY ASKED WHOSE."],
		["HEAT CHECK", "disc_ti", [3, -1, 0, 0], "TITANIUM. COLORED IN WITH A BLOWTORCH."]],
	"CHAIN": [["GRIMY", "chain#6a5a4a", [0, 0, 0, 0], "LUBED ONCE. BY RAIN."],
		["BLACK", "chain#2c2c34", [0, 0, 0, 0], "HIDES THE DIRT. AND THE LOCK YOU FORGOT."],
		["WHITE", "chain#f0f0f0", [0, 0, 0, 0], "WHITE FOR EXACTLY ONE BLOCK."],
		["PINK", "chain#ff3ca0", [0, 0, 0, 0], "LEAVES A PINK LINE ON YOUR CALF."],
		["ORANGE", "chain#ff7a1c", [0, 0, 0, 0], "VISIBLE FROM SPACE. NOT FROM AN SUV."],
		["GREEN", "chain#7ae022", [0, 0, 0, 0], "THAT IS PAINT. PROBABLY."],
		["BLUE", "chain#2c9cff", [0, 0, 0, 0], "COLD. EXPENSIVE. SKIPS ANYWAY."],
		["GOLD", "shine_chain#f0b020", [0, 0, 0, 0], "WORTH MORE THAN WHAT IT'S PULLING."]],
	"TIRES": [["BALD SLICKS", "slick", [0, 0, -1, 0], "LONG, GREASY SKIDS."],
		["GUMWALLS", "gum", [0, 0, 1, 0], "GRIPPY. MATCHES NOTHING."],
		["HOT PINKS", "pink", [0, 0, 2, -1], "SOFT COMPOUND. STICKS TO EVERYTHING."],
		["WHITEWALLS", "slick_white", [0, 0, -1, 0], "DRESSED FOR CHURCH. LATE FOR CHURCH."],
		["DRAG NIGHT", "slick_letters", [0, 0, -1, 0], "RAISED WHITE LETTERS. LOWERED EXPECTATIONS."],
		["TAN LINES", "gum_skin", [0, 0, 1, 0], "THE CLASSIC. EVERYBODY WILL MENTION IT."],
		["CHERRY COLA", "gum_red", [0, 0, 1, 0], "FLAT BY TOMORROW."],
		["BLUE COLLAR", "gum_blue", [0, 0, 1, 0], "PUNCHES IN AT NINE. PUNCTURES AT TEN."],
		["TITLE FIGHT", "pink_logo", [0, 0, 2, -1], "ONE PINK, ONE AQUA. LIKE THE SIGN SAYS."],
		["SOUR WORMS", "pink_lime", [0, 0, 2, -1], "DO NOT LICK. SOMEBODY LICKED."],
		["TIE-DIE", "pink_dye", [0, 0, 2, -1], "SWIRLED BY HAND, IN A BATHTUB."],
		["LICORICE", "pink_black", [0, 0, 2, -1], "BLACK, STICKY, AND NOBODY'S FAVORITE."],
		["SCHOOL GLUE", "pink_white", [0, 0, 2, -1], "STICKS TO EVERYTHING. YOU KNOW HOW IT TASTES."]],
	# clothes. Key = models named <Part>_<key> in rider.blend; "model/texture" where one model wears several textures.
	# Pieces whose key starts the same (up to the first _ or /) are variants of one type, see `kind`. Saves store the place in the list: add new ones at the end.
	"TOP": [["DEAD SPOKES TEE", "tee/shirt", [0, 0, 0, 0], "TOUR 2099. YOU WERE THERE."],
		["TUCSON TEE", "tee/shirt_tucson", [0, 0, 0, 0], "SHE SAYS HI. BRING WATER."],
		["SKID PATCH TEE", "tee/shirt_c", [0, 0, 0, 0], "TWO CHORDS, NO BRAKES."],
		["NO BRAKES TANK", "tank/tank", [0, 0, 0, 0], "SUNSCREEN IS FOR THE SLOW."],
		["'91 TEAM JERSEY", "jersey/jersey", [0, 0, 0, 0], "THREE CRASHES. ZERO WINS. ALL THE COLORS."],
		["AUSTIN TEE", "tee/shirt_austin", [0, 0, 0, 0], "THE BAT GOT HERE FIRST."],
		["BARCELONA TEE", "tee/shirt_barca", [0, 0, 0, 0], "ALMOST DONE SINCE 1882. SO IS YOUR BIKE."],
		["TOKYO TEE", "tee/shirt_tokyo", [0, 0, 0, 0], "IT LEFT ON TIME. YOU DIDN'T."],
		["NEW YORK TEE", "tee/shirt_nyc", [0, 0, 0, 0], "THE CAB DISAGREES."],
		["FRISCO TEE", "tee/shirt_sf", [0, 0, 0, 0], "WEAR IT THERE. SEE WHAT THEY CALL YOU."],
		["BIKE POLO TEE", "tee/shirt_polo", [0, 0, 0, 0], "THREE ON THREE. FOUR AFTER THE FIGHT."],
		["NO FEET TEE", "tee/shirt_feet", [0, 0, 0, 0], "ONE TOE ON THE GROUND AND YOU ARE FURNITURE."],
		["JUST A SHIRT", "plain/shirt_white", [0, 0, 0, 0], "WHITE. FOR NOW."],
		["ALSO A SHIRT", "plain/shirt_black", [0, 0, 0, 0], "BLACK. HIDES THE GREASE."],
		["STILL A SHIRT", "plain/shirt_teal", [0, 0, 0, 0], "FOUND IT AT THE LAUNDROMAT."],
		["COUCH STRIPES", "plain/shirt_couch", [0, 0, 0, 0], "MATCHES YOUR GRANDMA'S SOFA. SMELLS LIKE IT TOO."],
		["POPSICLE", "plain/shirt_popsicle", [0, 0, 0, 0], "FOUR FLAVORS. ALL OF THEM SUGAR."],
		["BUMBLEBEES", "league/shirt_bees", [0, 0, 0, 0], "EVERYBODY GETS A TROPHY. ONE KID GOT STUNG."],
		["GUPPIES", "league/shirt_guppies", [0, 0, 0, 0], "NOBODY KEEPS SCORE. YOU DID. IT WAS 31 TO 2."],
		["LAUNDRY DAY", "tank/tank_black", [0, 0, 0, 0], "THE LAST CLEAN THING YOU OWN."],
		["HEAT STROKE", "tank/tank_coral", [0, 0, 0, 0], "SAME COLOR AS YOUR SHOULDERS."],
		["SHOP RAG", "tank/tank_rag", [0, 0, 0, 0], "IT WAS A SHIRT. THEN IT WAS A RAG. WELCOME BACK."],
		["MASH POTATOES", "tank/tank_mash", [0, 0, 0, 0], "NO GEARS. ALL GRAVY."],
		["TAN LINES", "tank/tank_tan", [0, 0, 0, 0], "THEY STOP AT THE GLOVES."],
		["MOLTO TARDI", "jersey/jersey_molto", [0, 0, 0, 0], "WON EVERYTHING IN '72. STILL LATE WITH YOUR PACKAGE."],
		["PARK CHAMPION", "jersey/jersey_rainbow", [0, 0, 0, 0], "WORLD TITLE, PARKING LOT DIVISION."],
		["RETURN TO SENDER", "jersey/jersey_post", [0, 0, 0, 0], "NEITHER RAIN NOR SNOW. MONDAYS, MAYBE."],
		["9-TO-NEVER", "jersey/jersey_never", [0, 0, 0, 0], "OPEN LATE. CLOSED EMOTIONALLY."],
		["NO SPONSOR", "jersey/jersey_blue", [0, 0, 0, 0], "NOBODY ASKED."],
		["STILL NO SPONSOR", "jersey/jersey_wine", [0, 0, 0, 0], "WE CALLED AROUND."],
		["HIGHLIGHTER", "wind/wind_hilite", [0, 0, 0, 0], "THEY STILL WON'T SEE YOU."],
		["DRIZZLE", "wind/wind_grey", [0, 0, 0, 0], "WATER RESISTANT. SO ARE CATS."],
		["NIGHT SHIFT", "wind/wind_night", [0, 0, 0, 0], "BLACK ON BLACK ON ASPHALT. BOLD."],
		["PARACHUTE", "wind/wind_chute", [0, 0, 0, 0], "CATCHES WIND LIKE ONE TOO."],
		["BUS SEAT", "wind/wind_bus", [0, 0, 0, 0], "SOMEBODY ALREADY STUCK GUM ON IT."],
		["STATION FLOOR", "wind/wind_floor", [0, 0, 0, 0], "TERRAZZO. HIDES EVERYTHING. ASK THE JANITOR."],
		["RIGHT HOOK", "hoodie/hoodie_hook", [0, 0, 0, 0], "HARDCORE. NO TURN SIGNAL."],
		["DOOR ZONE", "hoodie/hoodie_door", [0, 0, 0, 0], "DOOM METAL. EVERY SONG ENDS THE SAME WAY."],
		["HARDCOURT CLUB", "hoodie/hoodie_court", [0, 0, 0, 0], "POLO, THE KIND WITHOUT THE CHAMPAGNE."],
		["GYM GREY", "hoodie/hoodie_grey", [0, 0, 0, 0], "NEVER BEEN TO ONE."],
		["BRICK", "hoodie/hoodie_brick", [0, 0, 0, 0], "WARM. HEAVY. NOT FOR THROWING."],
		["DEEP END", "hoodie/hoodie_teal", [0, 0, 0, 0], "THE STRINGS ARE UNEVEN. LEAVE IT."],
		["MILD OLIVE", "surplus/surplus_olive", [0, 0, 0, 0], "FIVE BUCKS A POUND, BY THE BIN."],
		["WET SAND", "surplus/surplus_sand", [0, 0, 0, 0], "THERE IS STILL SOME IN THE POCKETS."],
		["OVERCAST", "surplus/surplus_slate", [0, 0, 0, 0], "GOES WITH EVERY SKY IN SEATTLE."],
		["MUD SEASON", "surplus/surplus_mud", [0, 0, 0, 0], "YOU CAN'T TELL. THAT'S THE POINT."],
		["SHRUBBERY", "surplus/surplus_shrub", [0, 0, 0, 0], "WORKS GREAT IN A HEDGE. LESS SO ON BROADWAY."],
		["ORANGE SLICES", "league/shirt_slices", [0, 0, 0, 0], "THE ONLY REASON ANYBODY STAYED FOR THE SECOND HALF."],
		["DINO MITES", "league/shirt_dinos", [0, 0, 0, 0], "RAN STRAIGHT TO THIRD BASE. STILL COUNTS."]],
	"GLOVES": [["FINDERS KEEPERS", "mitt_band/glove", [0, 0, 0, 0], "TWO GLOVES, ONE SWEATBAND. NOBODY KNOWS WHY."],
		["CROCHET CLUB", "mitt/glove_crochet", [0, 0, 0, 0], "COTTON BACKS, LEATHER PALMS, NO PHONE NUMBER."],
		["DO NOT ENTER", "mitt/glove_stop", [0, 0, 0, 0], "HOLD ONE UP. SEE IF IT WORKS ON A TAXI."],
		["GEL PADS", "mitt/glove_gel", [0, 0, 0, 0], "SOFT HANDS. HARD LANDINGS."],
		["CHECKERED PAST", "bmx/glove_check", [0, 0, 0, 0], "TWO TIME CHAMPION OF THE CUL-DE-SAC."],
		["HALF PIPE DREAM", "bmx/glove_bolt", [0, 0, 0, 0], "IT'S 1986 FROM THE WRISTS DOWN."],
		["BONE IDLE", "bmx/glove_bones", [0, 0, 0, 0], "SAVES THEM AN X-RAY."],
		["PAINT FIGHT", "bmx/glove_splat", [0, 0, 0, 0], "YOU LOST."],
		["BELOW ZERO", "winter/glove_zero", [0, 0, 0, 0], "CAN'T FEEL YOUR FINGERS. NOW IT'S THE GLOVES."],
		["TURN SIGNALS", "winter/glove_signal", [0, 0, 0, 0], "THE ONLY WORKING PAIR IN TRAFFIC."],
		["NONE", "none", [0, 0, 0, 0], "THE ROAD WILL WANT SOME OF THAT BACK."]],
	"SOCKS": [["GYM STRIPES", "crew/sock_gym", [0, 0, 0, 0], "TWO STRIPES. ZERO GYM."],
		["BLACK CREW", "crew/sock_black", [0, 0, 0, 0], "WEDDINGS, FUNERALS, DELIVERIES."],
		["LOST TWIN", "crew/sock_grey", [0, 0, 0, 0], "THE DRYER HAS THE OTHER SIX."],
		["OVER EASY", "tall/sock_eggs", [0, 0, 0, 0], "BREAKFAST, SERVED SHIN HIGH."],
		["SPRINKLES", "tall/sock_sprinkles", [0, 0, 0, 0], "PEOPLE WILL WAVE. WAVE BACK."],
		["EARTHQUAKE", "tall/sock_quake", [0, 0, 0, 0], "YOUR CADENCE, AS SEEN BY SCIENCE."],
		["GOOD LUCK", "tall/sock_bugs", [0, 0, 0, 0], "FOUR SPOTS EACH. YOU'LL NEED MORE."],
		["ODD COUPLE", "tall/sock_odd", [0, 0, 0, 0], "THERE'S ANOTHER PAIR JUST LIKE IT AT HOME."],
		["MARGINAL GAINS", "tall/sock_aero", [0, 0, 0, 0], "FOUR WATTS. YOU LEFT THEM ON THE STAIRS."],
		["KNEE HIGH NOON", "tall/sock_tall", [0, 0, 0, 0], "BLACK, TALL, DOESN'T SAY MUCH."],
		["NO SHOW", "ankle/sock_low", [0, 0, 0, 0], "LOW AND BLACK. LIKE YOUR BANK BALANCE, HALF RIGHT."],
		["CLEAN SHEET", "ankle/sock_low_white", [0, 0, 0, 0], "WHITE UNTIL THE FIRST PUDDLE."],
		["AFTER DINNER", "ankle/sock_low_mint", [0, 0, 0, 0], "MINT. ONE EACH."]],
	"BOTTOM": [["CUTOFFS", "cutoffs/cut_blue", [0, 0, 0, 0], "THESE USED TO BE JEANS."],
		["CARGO SHORTS", "cargo/cargo_olive", [0, 0, 0, 0], "ELEVEN POCKETS. ALL ZIP TIES."],
		["BIKE SHORTS", "lycra/lycra_91", [0, 0, 0, 0], "THE PADDING IS NOT NEGOTIABLE."],
		["WORK PANTS", "work/work_tan", [0, 0, 0, 0], "ONE LEG ROLLED. YOU KNOW WHY."],
		["BLACK CUTOFFS", "cutoffs/cut_black", [0, 0, 0, 0], "MORE HOLE THAN SHORT."],
		["LAUNDROMAT BLUE", "cutoffs/cut_faded", [0, 0, 0, 0], "NINETEEN YEARS OF SPIN CYCLE."],
		["BUSINESS CASUAL", "cutoffs/cut_khaki", [0, 0, 0, 0], "THESE HAD A MEETING ONCE."],
		["WET CEMENT", "cargo/cargo_grey", [0, 0, 0, 0], "SOMEBODY WROTE THEIR NAME IN IT."],
		["BLACK HOLE", "cargo/cargo_black", [0, 0, 0, 0], "THINGS GO IN THE POCKETS. THAT'S ALL WE KNOW."],
		["TIGER STRIPE", "cargo/cargo_tiger", [0, 0, 0, 0], "YOU CAN HEAR THEM COMING."],
		["DEEP POCKETS", "cargo/cargo_navy", [0, 0, 0, 0], "NOTHING IN THEM. RENT WAS DUE."],
		["DIRT NAP", "cargo/cargo_brown", [0, 0, 0, 0], "WASHED ONCE. BY RAIN."],
		["RUSTY ZIPPER", "cargo/cargo_rust", [0, 0, 0, 0], "STUCK HALFWAY SINCE MARCH."],
		["JUST BLACK", "lycra/lycra_black", [0, 0, 0, 0], "GOES WITH ANY CRASH."],
		["NOT QUITE BLACK", "lycra/lycra_navy", [0, 0, 0, 0], "IT'S NAVY. NOBODY NOTICED."],
		["GREY AREA", "lycra/lycra_grey", [0, 0, 0, 0], "GREY LYCRA. YOU ARE BRAVE."],
		["MOLTO SHORTS", "lycra/lycra_molto", [0, 0, 0, 0], "MATCHES THE JERSEY. STILL LATE."],
		["PARK SHORTS", "lycra/lycra_rainbow", [0, 0, 0, 0], "THE REST OF THE WORLD TITLE."],
		["POSTAGE DUE", "lycra/lycra_post", [0, 0, 0, 0], "SIGNED FOR. NEVER DELIVERED."],
		["NEVER SHORTS", "lycra/lycra_never", [0, 0, 0, 0], "NO SHIRT, NO SHOES, NO SERVICE."],
		["SOOT", "work/work_black", [0, 0, 0, 0], "CLEAN OR DIRTY? EXACTLY."],
		["GRAPHITE", "work/work_grey", [0, 0, 0, 0], "HB. SMUDGES."],
		["SECOND SHIFT", "work/work_navy", [0, 0, 0, 0], "PAYS THE SAME AS THE FIRST."],
		["RAILROAD", "work/work_rail", [0, 0, 0, 0], "HICKORY STRIPE. NO TRAIN."],
		["FIRST COAT", "work/work_paint", [0, 0, 0, 0], "FIVE KITCHENS AND ONE MISTAKE."],
		["ROAD CREW", "work/work_orange", [0, 0, 0, 0], "STAND STILL AND THEY'LL HAND YOU A SHOVEL."],
		["BANANA PEEL", "work/work_yellow", [0, 0, 0, 0], "WATCH YOUR STEP."],
		["GYM CLASS", "runner/run_green", [0, 0, 0, 0], "PICKED LAST. STILL FAST."],
		["ELECTRIC PINK", "runner/run_pink", [0, 0, 0, 0], "UNPLUG BEFORE WASHING."],
		["LANE FOUR", "runner/run_blue", [0, 0, 0, 0], "RESERVED FOR FAVORITES. OOPS."],
		["FALSE START", "runner/run_red", [0, 0, 0, 0], "DISQUALIFIED WITH STYLE."],
		["NIGHT JOG", "runner/run_black", [0, 0, 0, 0], "RUNNING FROM SOMETHING."],
		["CLASS OF '78", "runner/run_gold", [0, 0, 0, 0], "SHORTER THAN YOU REMEMBER."]],
	"SHOES": [["CANVAS HI-TOPS", "hitop/canvas", [0, 0, 0, 0], "HOLES IN THEM BY FRIDAY."],
		["SHELL-TOE LOWS", "lowtop/lowtop", [0, 0, 0, 0], "TOO CLEAN. FIX THAT."],
		["CLIPLESS SHOES", "road/roadshoe", [0, 0, 0, 0], "CLACK CLACK CLACK CLACK."],
		["FIRE HYDRANT", "hitop/hi_red", [0, 0, 0, 0], "PARK IN FRONT OF THEM. SEE WHAT HAPPENS."],
		["DEEP END", "hitop/hi_blue", [0, 0, 0, 0], "NO LIFEGUARD ON DUTY."],
		["WHITE TIGER", "hitop/hi_tiger", [0, 0, 0, 0], "ENDANGERED. SO ARE YOU."],
		["SLOW JOGGER", "lowtop_run/low_tape", [0, 0, 0, 0], "IT'S 1972 AND YOUR KNEES ARE FINE."],
		["LOWRIDER", "lowtop_run/low_rider", [0, 0, 0, 0], "SLOW AND LOW. MOSTLY SLOW."],
		["LAWN CHAIR", "lowtop_run/low_lawn", [0, 0, 0, 0], "FOLDS UP WHEN YOU SIT DOWN."],
		["CHERRY COLA", "lowtop_run/low_cola", [0, 0, 0, 0], "FLAT SINCE YESTERDAY."],
		["FIVE-A-SIDE", "lowtop_hall/low_five", [0, 0, 0, 0], "INDOORS ONLY, SAYS THE BOX."],
		["AWAY KIT", "lowtop_hall/low_away", [0, 0, 0, 0], "LOST IN THESE TOO."],
		["GOALKEEPER", "lowtop_hall/low_keeper", [0, 0, 0, 0], "NOTHING GETS PAST. EXCEPT BUSES."],
		["HANDBALL", "lowtop_hall/low_wall", [0, 0, 0, 0], "PLAYED AGAINST A WALL. LIKE YOU RIDE."],
		["PIT LANE", "lowtop_pit/low_pit", [0, 0, 0, 0], "MADE FOR PEDALS. OTHER PEDALS."],
		["PHOTO FINISH", "lowtop_pit/low_photo", [0, 0, 0, 0], "SECOND, BY A TOE."],
		["POWDER BLUE", "lowtop_pit/low_powder", [0, 0, 0, 0], "MATCHES YOUR DAD'S TUXEDO."],
		["DOUBLE YELLOW", "lowtop_pit/low_line", [0, 0, 0, 0], "NO PASSING. YOU'LL PASS."],
		["CHECKED OUT", "slipon_deck/slip_check", [0, 0, 0, 0], "EVERY RECORD STORE HAS A PAIR."],
		["BLACKOUT", "slipon_deck/slip_blackout", [0, 0, 0, 0], "NOTHING TO TIE. NOTHING TO SEE."],
		["GREASE FIRE", "slipon_deck/slip_fire", [0, 0, 0, 0], "DO NOT PUT OUT WITH WATER."],
		["POOL'S CLOSED", "slipon_deck/slip_pool", [0, 0, 0, 0], "YOU WENT IN ANYWAY."],
		["OAT MILK", "slipon_rope/slip_oat", [0, 0, 0, 0], "A DOLLAR EXTRA."],
		["BUY ONE", "slipon_rope/slip_navy", [0, 0, 0, 0], "SOMEBODY ELSE GETS THE OTHER."],
		["DECKCHAIR", "slipon_rope/slip_deckchair", [0, 0, 0, 0], "SAND IN THE LEFT ONE. ALWAYS."],
		["SEMESTER ABROAD", "slipon_rope/slip_abroad", [0, 0, 0, 0], "YOU CAME BACK DIFFERENT."],
		["PIGEON NECK", "road_dial/pearl_road", [0, 0, 0, 0], "BLUE. NO, PURPLE. NO, HOLD STILL."],
		["CREEK CROSSING", "road_mud/road_mud", [0, 0, 0, 0], "MADE FOR MOUNTAINS. YOU HAVE A PARKING GARAGE."],
		["BLACK TIE", "road_lace/road_lace", [0, 0, 0, 0], "LEATHER, LACES, GUM SOLES. FORMAL SUFFERING."]],
	"BAG": [["RUSH 99", "messenger/bag", [0, 0, 0, 0], "SMELLS LIKE BLUEPRINTS AND COFFEE."],
		["DAILY GRIND", "messenger/bag_b", [0, 0, 0, 0], "CARRIED THE NEWS, BACK WHEN THERE WAS ANY."],
		["CAMO SLING", "sling/bag_c", [0, 0, 0, 0], "CAPACITY: ONE BURRITO."],
		["ROLLTOP PACK", "rolltop/bag_roll", [0, 0, 0, 0], "WATERPROOF. THE REST OF YOU ISN'T."],
		["GRAPE ESCAPE", "messenger/bag_grape", [0, 0, 0, 0], "FIVE PINS. ONE OF THEM IS HOLDING IT TOGETHER."],
		["COO YOU", "messenger_flap/bag_pigeon", [0, 0, 0, 0], "SEWN ON BY HAND. MEANT FROM THE HEART."],
		["HOUSE COLORS", "messenger_flap/bag_house", [0, 0, 0, 0], "OFFICIAL MERCHANDISE. NOBODY GOT PAID."],
		["SHOW AND TELL", "sling/bag_abc", [0, 0, 0, 0], "RED, YELLOW, BLUE. NO NAPS."],
		["NO FENDERS", "sling/bag_mud", [0, 0, 0, 0], "IT WAS YELLOW ON MONDAY."],
		["OFFICE GREY", "sling/bag_grey", [0, 0, 0, 0], "CLEAN. ORGANIZED. SUSPICIOUS."],
		["ROYAL FLUSH", "rolltop_neat/bag_royal", [0, 0, 0, 0], "ALL IN. MOSTLY LATE."],
		["HARD TO FIND", "rolltop_neat/bag_pixel", [0, 0, 0, 0], "PUT IT DOWN ONCE. NEVER SAW IT AGAIN."],
		["THANK YOU", "rolltop_neat/bag_thanks", [0, 0, 0, 0], "TEN CENTS AT THE REGISTER. HAVE A NICE DAY."],
		["NONE", "none", [0, 0, 0, 0], "LOCK IN THE BACK POCKET. LIKE IT USED TO BE DONE."],
		["ENZO", "pack/bag_pack", [0, 0, 0, 0], "AS IN FURRARI. RIDES LIKE A 12-LB BOWLING BALL WITH A TAIL."],
		["RUSTY", "pack/bag_pack_teal", [0, 0, 0, 0], "SAME COLOR AS YOUR CHAIN. MORE BATHS, THOUGH."],
		["BISCUIT", "pack/bag_pack_wine", [0, 0, 0, 0], "COMES WHEN CALLED. ALSO WHEN ANY OTHER SNACK IS CALLED."],
		["DOMINO", "pack/bag_pack_gold", [0, 0, 0, 0], "ONE OF THEM GOES DOWN, THEY ALL GO DOWN."]],
	"HEADWEAR": [["ATX99 RACING CAP", "cap/cap", [0, 0, 0, 0], "BRIM UP. ALWAYS."],
		["CLIMBER'S DOTS", "cap/cap_dots", [0, 0, 0, 0], "YOU LIVE IN A FLAT TOWN."],
		["WATCH CAP", "beanie/knit", [0, 0, 0, 0], "98 DEGREES. STILL WEARING IT."],
		["CREEK BUCKET", "bucket/bucket", [0, 0, 0, 0], "SMELLS LIKE BARTON SPRINGS."],
		["TRAFFIC CONE", "cone/cone", [0, 0, 0, 0], "TECHNICALLY HIGH VISIBILITY."],
		["CITY HELMET", "helmet/helmet", [0, 0, 0, 0], "YOUR MOM CALLED. SHE'S PROUD."],
		["TURBO CAP", "cap/cap_turbo", [0, 0, 0, 0], "MATCHES THE JERSEY. MATCHES NOTHING ELSE."],
		["MOLTO CAP", "cap/cap_molto", [0, 0, 0, 0], "KEEPS THE ESPRESSO OUT OF YOUR EYES."],
		["PARK CHAMP CAP", "cap/cap_rainbow", [0, 0, 0, 0], "NEVER WASHED. THE LUCK WOULD COME OUT."],
		["POSTAGE DUE CAP", "cap/cap_post", [0, 0, 0, 0], "LEAVE IT WITH A NEIGHBOR."],
		["9-TO-NEVER CAP", "cap/cap_never", [0, 0, 0, 0], "COMES WITH A FREE HOT DOG. DON'T."],
		["GREASE TRAP", "cap/cap_black", [0, 0, 0, 0], "IT WAS BLACK WHEN YOU BOUGHT IT, TOO."],
		["NO BRAKEMAN", "cap/cap_hickory", [0, 0, 0, 0], "CHOO CHOO. GET OUT OF THE WAY."],
		["SKA PHASE", "cap/cap_check", [0, 0, 0, 0], "EVERYBODY HAD ONE. YOURS IS ONGOING."],
		["PINK SLIP", "cap/cap_pink", [0, 0, 0, 0], "FIRED FROM THREE COURIER COMPANIES. SO FAR."],
		["CHUKKER CAP", "cap/cap_court", [0, 0, 0, 0], "WORN AT THE COURT. BOTH KINDS."],
		["LOOKOUT", "beanie/knit_black", [0, 0, 0, 0], "NOT A BURGLAR. JUST DRESSED LIKE ONE."],
		["DEER SEASON", "beanie/knit_orange", [0, 0, 0, 0], "SO NOBODY SHOOTS YOU. NO PROMISES."],
		["LOST AND FOUND", "beanie/knit_grey", [0, 0, 0, 0], "MOSTLY LOST. THE MOTHS FOUND IT."],
		["HOT MUSTARD", "beanie/knit_mustard", [0, 0, 0, 0], "NOT A STAIN. THAT'S THE COLOR."],
		["GRANDMA'S BEST", "beanie_pom/knit_gran", [0, 0, 0, 0], "SHE KNITS THEM. YOU LOSE THEM."],
		["SKI LODGE", "beanie_pom/knit_ski", [0, 0, 0, 0], "NEAREST SNOW: 900 MILES."],
		["MOP WATER", "bucket/bucket_black", [0, 0, 0, 0], "WAS BLACK. HAS SEEN THINGS."],
		["JORTS FOR HEADS", "bucket/bucket_denim", [0, 0, 0, 0], "MADE FROM THE LEGS OF YOUR CUTOFFS."],
		["TIGER BUCKET", "bucket/bucket_tiger", [0, 0, 0, 0], "GOES WITH THE SHORTS. YOU'RE STILL VISIBLE."],
		["BEACH TOWEL", "bucket/bucket_towel", [0, 0, 0, 0], "SAND INCLUDED."],
		["BACK OF THE BUS", "bucket/bucket_bus", [0, 0, 0, 0], "SOMEBODY IS MISSING A SEAT."],
		["LIME CONE", "cone/cone_lime", [0, 0, 0, 0], "FOR WHEN ORANGE IS TOO SUBTLE."],
		["RUN OVER", "cone/cone_wreck", [0, 0, 0, 0], "IT DID ITS JOB. ONCE."],
		["BLACK ICE", "helmet/helmet_black", [0, 0, 0, 0], "INVISIBLE, BUT SAFE."],
		["DUCT SEASON", "helmet/helmet_tape", [0, 0, 0, 0], "REPLACE AFTER ONE CRASH. OR DON'T."],
		["SPONSORED", "helmet/helmet_stickers", [0, 0, 0, 0], "THE STICKERS ARE LOAD-BEARING."],
		["WATERMELON", "helmet/helmet_melon", [0, 0, 0, 0], "THUMP IT. SOUNDS RIPE."],
		["PYLON", "helmet/helmet_pylon", [0, 0, 0, 0], "PEOPLE WILL PARK NEXT TO YOU."],
		["LEATHER HAIRNET", "helmet_hairnet/leather", [0, 0, 0, 0], "STATE OF THE ART, 1928."],
		["NONE", "none", [0, 0, 0, 0], "YOUR HAIR. YOUR PROBLEM."],
		["ORBITAL", "racer_orb/racer_white", [0, 0, 0, 0], "TWO SHELLS. ONE BRAIN CELL."],
		["NIGHT SHIFT", "racer_orb/racer_night", [0, 0, 0, 0], "MOSTLY HOLES. THEY CHARGE FOR THE HOLES."],
		["COLD PLUNGE", "racer_orb/racer_plunge", [0, 0, 0, 0], "YOU WON'T STOP TALKING ABOUT IT."],
		["BUBBLE GUM", "racer_drop/racer_gum", [0, 0, 0, 0], "ALREADY CHEWED."],
		["SOUR APPLE", "racer_drop/racer_apple", [0, 0, 0, 0], "MAKES THE SAME FACE YOU DO UPHILL."],
		["ORANGE SODA", "racer_drop/racer_soda", [0, 0, 0, 0], "SHAKEN. DO NOT OPEN."],
		["BLUE RASPBERRY", "racer_drop/racer_razz", [0, 0, 0, 0], "NOT A REAL FRUIT."],
		["FJORD FOCUS", "racer_edge/racer_fjord", [0, 0, 0, 0], "FOLDED BY HAND IN THE DARK."],
		["OSLO MOTION", "racer_edge/racer_oslo", [0, 0, 0, 0], "COSTS MORE THAN THE BIKE."],
		["MIDNIGHT SUN", "racer_edge/racer_sun", [0, 0, 0, 0], "NOBODY SLEEPS. NOBODY BRAKES."],
		["FOUR WATTS", "racer_aero/racer_watt", [0, 0, 0, 0], "A HUNDRED DOLLARS EACH."],
		["SMOOTH BRAIN", "racer_aero/racer_smooth", [0, 0, 0, 0], "NOTHING TO SLOW THE AIR DOWN IN THERE."],
		["FISHBOWL", "racer_bowl/racer_bowl", [0, 0, 0, 0], "THE WIND TUNNEL LAUGHED FIRST."],
		["THEY KNOW", "racer_bowl/racer_probe", [0, 0, 0, 0], "THEY TOOK YOU. THEY BROUGHT YOU BACK."]]}
const KINDS := {"beater": "BEATERS", "keirin": "KEIRIN FRAMES", "lopro": "CARBON FRAMES", "chop": "CHOPPED FLATS", "bull": "BULLHORNS", "drop": "TRACK DROPS", "box": "BOX RIMS", "deep": "DEEP-V RIMS", "tri": "AERO WHEELS", "steel": "STEEL CRANKS, 46T", "alloy": "ALLOY CRANKS, 48T", "disc": "DISC CRANKS, 53T", "slick": "SLICKS", "gum": "GUMWALLS", "pink": "SOFT COMPOUND",
	"cap": "RACING CAPS", "beanie": "BEANIES", "bucket": "BUCKET HATS", "cone": "TRAFFIC CONES", "helmet": "HELMETS", "racer": "RACE HELMETS", "plain": "PLAIN TEES", "tee": "T-SHIRTS", "league": "LITTLE LEAGUE", "tank": "TANK TOPS", "hoodie": "HOODIES", "surplus": "SURPLUS JACKETS", "jersey": "JERSEYS", "wind": "WINDBREAKERS",
	"cutoffs": "CUTOFFS", "cargo": "CARGO SHORTS", "work": "WORK PANTS", "runner": "RUNNING SHORTS", "lycra": "BIKE SHORTS", "hitop": "HIGH-TOPS", "lowtop": "LOW-TOPS", "slipon": "SLIP-ONS", "road": "ROAD SHOES",
	"messenger": "MESSENGER BAGS", "sling": "SLINGS", "rolltop": "ROLLTOPS", "pack": "BACKPACKS",
	"mitt": "FINGERLESS GLOVES", "bmx": "BMX GLOVES", "winter": "WINTER GLOVES", "crew": "CREW SOCKS", "tall": "TALL SOCKS", "ankle": "LOW SOCKS", "none": "NONE"}      # what each type is called on the rack, in the order they come round
const ON_ROW := {"beater": "BEATER", "keirin": "KEIRIN", "lopro": "CARBON", "chop": "CHOPPED FLATS", "bull": "BULLHORNS", "drop": "TRACK DROPS", "box": "BOX RIMS", "deep": "DEEP-V RIMS", "tri": "AERO WHEELS", "steel": "STEEL 46T", "alloy": "ALLOY 48T", "disc": "DISC 53T", "slick": "SLICKS", "gum": "GUMWALLS", "pink": "SOFT COMPOUND",
	"plain": "JUST A TEE", "tee": "GRAPHIC TEE", "league": "LITTLE LEAGUE TEE", "tank": "TANK TOP", "hoodie": "ZIP-UP HOODIE", "surplus": "SURPLUS JACKET", "jersey": "CYCLING JERSEY", "wind": "CYCLING WINDBREAKER",
	"cap": "CYCLING CAP", "beanie": "BEANIE", "bucket": "BUCKET HAT", "cone": "TRAFFIC CONE", "helmet": "HELMET", "racer": "RACE HELMET", "cutoffs": "CUTOFFS", "cargo": "CARGO SHORTS", "work": "WORK PANTS", "runner": "RUNNING SHORTS", "lycra": "CYCLING SHORTS",
	"hitop": "HIGH-TOPS", "lowtop": "LOW-TOPS", "slipon": "SLIP-ONS", "road": "CYCLING SHOES", "messenger": "MESSENGER BAG", "sling": "SLING BAG", "rolltop": "ROLLTOP PACK", "pack": "BACKPACK", "none": "NONE",
	"mitt": "FINGERLESS", "bmx": "BMX GLOVES", "winter": "WINTER GLOVES", "crew": "CREW SOCKS", "tall": "TALL SOCKS", "ankle": "LOW SOCKS"}      # what the main menu calls a type. Chains and grips go by their own names
const FREE := {"TOP": "plain/shirt_white"}      # what you start with, by key, where that is not the first of its kind

# damage: bike damage taken. stall: time spent off the bike. grace: seconds of protection after remounting.
# bump: m/s of impact you can shrug off. traffic: cars nearby. pace / temper: rival speed and aggression. shove: how hard their hits unbalance you.
# band: how much a rival far ahead of you eases off. chase: how much faster one far behind you can go. Both grow in a straight line with the gap.
# trip: riding into something lying in the road puts you down. trap: a rival who falls over your bike is your takedown.
# slip: how fast you lose your balance in a corner taken too hard. 0: you wobble and run wide, but never fall.
# bars: nutrition bars you start with; takedowns earn more. rude: share of drivers who will not lift for you.
const DIFFICULTY := [
	["EASY", {"damage": 0.32, "stall": 0.80, "grace": 3.0, "bump": 6.0, "traffic": 42, "pace": 0.91, "temper": 0.6, "shove": 0.75, "band": 0.18, "chase": 0.10, "bars": 3, "rude": 0.15, "crowd": 40, "mall": 1.0, "gap": 2.0, "draft": 6.0, "pull": 0.20, "trip": false, "trap": false, "slip": 0.0}, "A FAIR FIGHT. A FEW CRASHES WON'T END YOU."],
	["NORMAL", {"damage": 0.50, "stall": 1.0, "grace": 2.2, "bump": 4.5, "traffic": 65, "pace": 1.0, "temper": 1.0, "shove": 1.0, "band": 0.12, "chase": 0.16, "bars": 1, "rude": 0.30, "crowd": 60, "mall": 1.4, "gap": 1.7, "draft": 3.7, "pull": 0.17, "trip": true, "trap": true, "slip": 1.0}, "RUSH HOUR. THEY WANT YOUR TEETH."],
	["HARD", {"damage": 0.95, "stall": 1.25, "grace": 1.4, "bump": 3.6, "traffic": 90, "pace": 1.06, "temper": 1.6, "shove": 1.35, "band": 0.07, "chase": 0.19, "bars": 0, "rude": 0.50, "crowd": 80, "mall": 1.8, "gap": 1.4, "draft": 2.4, "pull": 0.14, "trip": true, "trap": false, "slip": 1.25}, "GRIDLOCK. NO MERCY. BRING A BETTER BIKE."]]
const SONGS := [["race_1", "RED LIGHT ROMANCE", "DEAD SPOKES"], ["race_2", "NO REFUNDS, NO REGRETS", "SKID PATCH"],
	["race_3", "DETENTION BICYCLE CLUB", "THE FLAT TIRES"], ["race_4", "LAST BUS OUT OF TOWN", "CHAIN WITCH"],
	["race_5", "YOUR COUCH, MY PROBLEM", "TWO DOLLAR TUBES"], ["race_6", "32 SPOKES OF FURY", "U-LOCK CLAN"],
	["race_7", "PORCH LIGHT SUNDAY", "CORNER STORE CREW"], ["race_8", "VILLAIN IN THE BIKE LANE", "IRON HELMET"],
	["race_9", "HALF A TANK TO NEW HAVEN", "THE PARTS BIN"], ["race_10", "CHAIN GREASE SUMMER", "LATE FOR PRACTICE"], ["race_11", "LAST RITES, RED LIGHT", "THE PALLBEARINGS"],
	["race_12", "HEADWIND FOR AUGUST", "MESA AVENUE"], ["race_13", "TIRE PATCH KISSES", "MILWAUKEE MITTENS"], ["race_14", "PAVEMENT AND PENNIES", "PRETTY STITCHES"], ["race_15", "YOU WIN, I CRASH", "GENTLY USED"],
	["race_16", "DISPATCH THE AVALANCHE", "TWICE REMOVED"], ["race_17", "FIVE FLIGHTS UP", "WEDNESDAY VIGIL"],
	["race_18", "LOADING DOCK, LOADING DOCK", "FIBBERS"], ["race_19", "MEET ME AT THE VELODROME", "THE ARCHDUKES"], ["race_20", "ELEVATOR ETIQUETTE", "WARM WARM WEATHER"],
	["race_21", "SPARE KEY, SPARE TUBE", "MISSES THE BUS"], ["race_22", "OUR CURB", "THE (REGIONAL) NOISE COMPLAINT"], ["race_23", "LEAVE THE DYNAMO ON", "EXTRADITION"],
	["race_24", "GLITTER ON MY GEARS", "THE SURE SURE SURES"], ["race_25", "LEATHER JACKET IN JULY", "THE PEDALSTROKES"], ["race_26", "SLOW ROLL, LOUD HUB", "DR. DRIVETRAIN"],
	["race_27", "NOBODY DOORED ME TODAY", "COLD SET"], ["race_28", "WEST SIDE OF THE ROAD", "COASTER BRAKE"],
	["race_29", "KILOMETER ZERO", "KETTENWERK"], ["race_30", "GREEN LIGHT AT 4 A.M.", "OVER & UNDERPASS"], ["race_31", "EVERY DOOR YOU CLOSED", "PUDDLE LAB"],
	["race_32", "CHASING TAILLIGHTS", "SUPER 8 & TUBE"], ["race_33", "SIGN HERE, SAY GOODBYE", "DJ NIGHT SHIFT"], ["race_34", "NO BRAKES", "DAS WUNDERKIND"],
	["race_35", "SPROKKITT 48X17", "DROPOUT TWIN"], ["race_36", "ANGLE GRINDER, 3 A.M.", "SHEFFIELD STAND"],
	["race_37", "WRONG BUZZER", "THE GLASS JAWS"], ["race_38", "TOO WIDE FOR THE BIKE LANE", "THE KNEECAPS"]]

var level := 0
var song := -1
var tune := ""                 # the file that is on, whatever it is
var _deck := []                # songs still to come
var difficulty := 1
var loadout := {}               # category -> place in PARTS
var rider := "gus"            # who you are: an id in assets/characters.json. The outfit is the same for everybody
var binds := {}
var volumes := {}             # bus -> 0..LOUDEST
var subtitles := true
var blood := true             # a few drops when somebody goes down or takes a lock: scripts/blood.gd
var aero_toggle := false      # the tuck stays on until you press again, instead of for as long as you hold it
var fullscreen := -1          # 1 yes, 0 no, -1 never asked: then only if the window is too big for the screen
var save_path := "user://garage.cfg"
var args := OS.get_cmdline_user_args()
var tape: Replay               # writes down what is heard
var _pool: Array[AudioStreamPlayer] = []
var _kept := []                # every voice and every sound but the songs, see fetch
var _fetcher: Thread
var _enough := false
var _music: AudioStreamPlayer


func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false                     # see leave
	loadout = Save.starters()
	for a in ACTIONS:
		InputMap.add_action(a, 0.12)
	for a in FIXED:
		InputMap.add_action(a, 0.5)
		for id in FIXED[a]: InputMap.action_add_event(a, to_event(id))
	InputMap.add_action("mash", 0.5)
	if "--test" in args:                                   # never touch the player's real save from a test
		save_path = "user://test_%d.cfg" % OS.get_process_id()
	for b in BUSES:
		volumes[b] = LOUDEST
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	reset_binds()
	load_settings()
	apply_volumes()
	for i in 10:
		var p := AudioStreamPlayer.new()
		p.bus = "AMBIENT"
		add_child(p)
		_pool.append(p)
	_music = AudioStreamPlayer.new()
	_music.volume_db = MUSIC_DB
	_music.bus = "MUSIC"
	add_child(_music)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:                  # the window was closed on you
		save_settings()
		leave()


## Quiet first, then out: the sound card holds on to whatever is still playing for a moment.
func leave() -> void:
	for p: AudioStreamPlayer in get_tree().root.find_children("*", "AudioStreamPlayer", true, false): p.stop()
	await get_tree().create_timer(0.1).timeout
	get_tree().quit()


## Every voice and sound, from disk to memory, while the credits are on: 5 MB. load() forgets what nobody holds, so each line used to be read at the moment it was said,
## and that can take longer than a picture is on screen.
func fetch() -> void:
	if _fetcher or not _kept.is_empty(): return
	_fetcher = Thread.new()
	_fetcher.start(func() -> Array:
		var all := []
		for dir in ["res://assets/audio/", "res://assets/voice/"]:
			for f in ResourceLoader.list_directory(dir):
				if _enough: return all
				if f.ends_with(".wav") and not f.begins_with("race_"): all.append(load(dir + f))
		return all, Thread.PRIORITY_LOW)


## Is it still at it?
func fetching() -> bool:
	if _fetcher == null: return false
	if _fetcher.is_alive(): return true
	_kept = _fetcher.wait_to_finish()
	_fetcher = null
	return false


func _exit_tree() -> void:                                  # drop static caches so shutdown is clean
	_enough = true
	if _fetcher: _fetcher.wait_to_finish()
	_kept.clear()
	Psx._mats.clear()
	Psx._scenes.clear()
	Voices.lines = {}
	PixelUI.font = null
	PixelUI._files.clear()
	PixelUI._sheets.clear()
	PixelUI._fits.clear()


func load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(save_path) != OK:
		return
	for b in BUSES: volumes[b] = clampi(int(cfg.get_value("sound", b, LOUDEST)), 0, LOUDEST)
	subtitles = bool(cfg.get_value("sound", "SUBTITLES", true))
	blood = bool(cfg.get_value("display", "BLOOD", true))
	aero_toggle = bool(cfg.get_value("controls", "AERO_TOGGLE", false))
	fullscreen = clampi(int(cfg.get_value("display", "FULLSCREEN", -1)), -1, 1)
	apply_volumes()
	var old := int(cfg.get_value("controls", "BINDS", 1))
	var moved := func(a: String, dev: String) -> bool: return a in MOVED and old < MOVED[a][0] and dev == MOVED[a][1] and cfg.get_value("controls", a + "_" + dev, []) == MOVED[a][2]
	for a in ACTIONS:
		for dev in ["key", "pad"]:
			if moved.call(a, dev): continue
			var ids: Variant = cfg.get_value("controls", a + "_" + dev, [])
			if ids is Array:
				var ok: Array = ids.filter(func(id: Variant) -> bool: return id is String and is_pad(id) == (dev == "pad") and to_event(id) != null)
				if not ok.is_empty(): binds[a][dev] = ok
	for a in ACTIONS:                                       # an action added or moved since this file was saved must not steal a key you already use
		for dev in ["key", "pad"]:
			if cfg.has_section_key("controls", a + "_" + dev) and not moved.call(a, dev): continue
			var taken := []
			for o in ACTIONS:
				if o != a: taken += binds[o][dev]
			if binds[a][dev].any(func(id: String) -> bool: return id in taken):
				for n in SPARES[dev]:
					var id := ("k:%d" if dev == "key" else "b:%d") % n
					if id not in taken:
						binds[a][dev] = [id]
						break
	apply_binds()


## Your slot goes with it.
func save_settings() -> void:
	Save.write()
	var cfg := ConfigFile.new()
	cfg.load(save_path)                                     # [garage] in there belongs to 0.4, which reads the same file
	for b in BUSES: cfg.set_value("sound", b, volumes[b])
	cfg.set_value("sound", "SUBTITLES", subtitles)
	cfg.set_value("display", "BLOOD", blood)
	cfg.set_value("controls", "AERO_TOGGLE", aero_toggle)
	cfg.set_value("display", "FULLSCREEN", fullscreen)
	cfg.set_value("controls", "BINDS", BINDS)
	for a in ACTIONS:
		for dev in ["key", "pad"]: cfg.set_value("controls", a + "_" + dev, binds[a][dev])
	cfg.save(save_path)


## When the game opens.
func open_window() -> void:
	if "--test" in args or DisplayServer.get_name() == "headless": return
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN              # the menus draw their own pointer, see PixelUI
	var room := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen()).size
	var need := DisplayServer.window_get_size_with_decorations()
	if fullscreen == 1 or fullscreen == -1 and (need.x > room.x or need.y > room.y): _fill(true)


## F11.
func toggle_fullscreen() -> void:
	var on := not filled()
	fullscreen = int(on)
	_fill(on)
	save_settings()


## The exclusive kind: with the other one Windows puts the picture together itself, as it does for any window, and now and then one comes late (0.6.8 to 0.6.10).
## The price: it hands the screen over a moment after the game opens, and depending on the driver that is one black picture. So the credits start with a black screen, see Main.
func _fill(on: bool) -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)


func filled() -> bool:
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]


# ---------------------------------------------------------------- controls
# A binding is a short string: "k:<physical keycode>", "b:<pad button>" or "a:<pad axis>:<sign>".
static func is_pad(id: String) -> bool:
	return not id.begins_with("k:")


static func to_event(id: String) -> InputEvent:
	var f := id.split(":")
	if f.size() < 2 or not f[1].is_valid_int():
		return null
	match f[0]:
		"k":
			var e := InputEventKey.new()
			e.physical_keycode = int(f[1]) as Key
			return e
		"b":
			var e := InputEventJoypadButton.new()
			e.button_index = int(f[1]) as JoyButton
			e.device = -1
			return e
		"a":
			if f.size() < 3: return null
			var e := InputEventJoypadMotion.new()
			e.axis = int(f[1]) as JoyAxis
			e.axis_value = signf(float(f[2]))
			e.device = -1
			return e if e.axis_value != 0.0 else null
	return null


## The binding a raw press represents, or "" if it is not a deliberate press.
static func from_event(e: InputEvent) -> String:
	if e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.physical_keycode if e.physical_keycode else e.keycode
		return "k:%d" % k if k and k != KEY_F11 else ""      # F11 is fullscreen, everywhere
	if e is InputEventJoypadButton and e.pressed:
		return "b:%d" % e.button_index
	if e is InputEventJoypadMotion and absf(e.axis_value) > 0.6:
		return "a:%d:%d" % [e.axis, int(signf(e.axis_value))]
	return ""


func reset_binds() -> void:
	binds = {}
	for a in ACTIONS:
		binds[a] = {"key": ACTIONS[a][1].duplicate(), "pad": ACTIONS[a][2].duplicate()}
	apply_binds()


func apply_binds() -> void:
	for a in ACTIONS:
		InputMap.action_erase_events(a)
		for id in binds[a].key + binds[a].pad: InputMap.action_add_event(a, to_event(id))
	InputMap.action_erase_events("mash")                    # getting up: whatever swings the lock, plus Enter / A
	for id in binds.attack.key + binds.attack.pad + ["k:%d" % KEY_ENTER, "b:%d" % JOY_BUTTON_A]:
		InputMap.action_add_event("mash", to_event(id))


## Make `id` the main binding of `action`. Another action holding it falls back to its spare,
## or takes our old one if it has none, so nothing is ever left unbound.
func rebind(action: String, id: String) -> String:
	if action == "pause" and id == "k:%d" % KEY_BACKSPACE:
		return "%s QUITS TO THE GARAGE WHILE PAUSED" % name_of(id)
	var dev := "pad" if is_pad(id) else "key"
	var old: String = binds[action][dev][0]
	var note := "%s IS NOW %s" % [ACTIONS[action][0], name_of(id)]
	if id != old:
		binds[action][dev].erase(id)
		for a in ACTIONS:
			var list: Array = binds[a][dev]
			if a == action or id not in list:
				continue
			if list.size() == 1:
				list[0] = old
				note = "SWAPPED WITH " + ACTIONS[a][0]
			else:
				list.erase(id)
				note = "%s TAKEN FROM %s, WHICH KEEPS %s" % [name_of(id), ACTIONS[a][0], name_of(list[0])]
		binds[action][dev][0] = id
	apply_binds()
	save_settings()
	return note


static func name_of(id: String) -> String:
	var f := id.split(":")
	var n := int(f[1])
	match f[0]:
		"k":
			if n == KEY_ESCAPE: return "ESC"
			var s := ""
			if DisplayServer.get_name() != "headless":          # show what is printed on this keyboard's keycap
				s = OS.get_keycode_string(DisplayServer.keyboard_get_label_from_physical(n as Key))
			for c in s:
				if c.unicode_at(0) > 122: s = ""
			return (s if s != "" else OS.get_keycode_string(n as Key)).to_upper()
		"b": return PAD_NAMES.get(n, "BUTTON %d" % n)
		_:
			if n == JOY_AXIS_TRIGGER_LEFT: return "LT"
			if n == JOY_AXIS_TRIGGER_RIGHT: return "RT"
			var plus := int(f[2]) > 0
			var dir := ("RIGHT" if plus else "LEFT") if n in [JOY_AXIS_LEFT_X, JOY_AXIS_RIGHT_X] else ("DOWN" if plus else "UP")
			return ("L" if n < JOY_AXIS_RIGHT_X else "R") + "-STICK " + dir


## The same, for PixelUI to draw: the button itself where there is a picture of it.
static func sign_of(id: String) -> String:
	var called := name_of(id)
	return PixelUI.buttons("{%s}" % called) if is_pad(id) and called in PixelUI.PADS else called


## Main binding for prompts, for whichever device is in use.
func label(action: String) -> String:
	return sign_of(binds[action].pad[0]) if has_pad() else PixelUI.buttons("[%s]" % name_of(binds[action].key[0]))


func steer_label() -> String:
	var dev := "pad" if has_pad() else "key"
	var l := name_of(binds.left[dev][0])
	var r := name_of(binds.right[dev][0])
	if l.ends_with(" LEFT") and r == l.trim_suffix("LEFT") + "RIGHT":      # one thing, both ways
		return PixelUI.buttons("{D-PAD LEFT/RIGHT}" if l == "D-PAD LEFT" else "{%s}" % l.trim_suffix(" LEFT"))
	return label("left") + label("right")


## What the game gives you to start with, for some of the categories.
func reset_parts(cats: Array) -> void:
	var free := Save.starters()
	for cat in cats: loadout[cat] = free[cat]


## You: what you wear and ride, and who is in it.
func outfit() -> Dictionary:
	return loadout.merged({"WHO": rider})


func option(cat: String, build: Dictionary) -> Array:
	return PARTS[cat][build.get(cat, 0)]


## What type of thing it is: every "messenger..." bag is one type, each of them a variant.
static func kind(cat: String, i: int) -> String:
	return PARTS[cat][i][1].get_slice("/", 0).get_slice("_", 0)


## What the main menu says you have on: the type if it has a name there, or else the piece itself.
func on_row(cat: String, fit := loadout) -> String:
	return ON_ROW.get(kind(cat, fit[cat]), PARTS[cat][fit[cat]][0])


## Name of the texture it is made of.
static func cloth(cat: String, i: int) -> String:
	return PARTS[cat][i][1].get_slice("/", 1)


static func kinds(cat: String) -> Array:
	var all := []
	for i in PARTS[cat].size(): if not kind(cat, i) in all: all.append(kind(cat, i))
	var sorted := KINDS.keys().filter(func(k: String) -> bool: return k in all)
	return sorted if sorted.size() == all.size() else all      # chains and grips have no types


## Everything of one type, as places in PARTS[cat].
static func variants(cat: String, what: String) -> Array:
	return range(PARTS[cat].size()).filter(func(i: int) -> bool: return kind(cat, i) == what)


## What hangs together on one rack: the variants of a type, or all of it where there are no types.
static func rack(cat: String, i: int) -> Array:
	return range(PARTS[cat].size()) if kinds(cat).size() == PARTS[cat].size() else variants(cat, kind(cat, i))


func stats(build: Dictionary) -> Array:
	var s := BASE.duplicate()
	for cat in PARTS:
		for i in 4:
			s[i] += option(cat, build)[2][i]
	return s.map(func(v: int) -> int: return clampi(v, 1, 12))


func has_pad() -> bool:
	return "--pad" in args or not Input.get_connected_joypads().is_empty()      # --pad: for pictures


func stream(id: String, loop := false) -> AudioStreamWAV:
	var s: AudioStreamWAV = load("res://assets/audio/%s.wav" % id)
	if loop:
		s = s.duplicate()                                     # load() hands everyone the same copy: looping that one would make sfx() play it for ever
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
	return s


## Half way down sounds about half as loud; 0 is silent.
func apply_volumes() -> void:
	for b in BUSES:
		var i := AudioServer.get_bus_index(b)
		AudioServer.set_bus_mute(i, volumes[b] == 0)
		AudioServer.set_bus_volume_db(i, 40.0 * log(maxf(volumes[b], 1.0) / LOUDEST) / log(10.0))


func sfx(id: String, volume := 0.0, pitch := 1.0) -> void:
	if tape: tape.note("sfx", [id, volume, pitch])
	for p in _pool:
		if not p.playing:
			p.stream = stream(id)
			p.volume_db = volume
			p.pitch_scale = pitch
			p.play()
			return


## Pull the music down by this many dB while somebody is talking.
func duck(db: float) -> void:
	_music.volume_db = move_toward(_music.volume_db, MUSIC_DB - db, 0.6)


func music(id: String, loop := true) -> void:
	tune = id
	_music.stream = stream(id, loop)
	_music.volume_db = MUSIC_DB
	_music.play()


## How far into the music we are, or -1 if it is not playing.
func music_at() -> float:
	return _music.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency() if _music.playing else -1.0


## Did somebody just press something? Any key, any button, a click, or a good shove of a stick.
static func any_press(e: InputEvent) -> bool:
	if e is InputEventKey and e.physical_keycode in [KEY_META, KEY_CTRL, KEY_ALT]: return false      # on their way to another window
	return from_event(e) != "" or (e is InputEventMouseButton or e is InputEventAction) and e.pressed


## The next race track off a shuffled deck: all of them before any comes round again, and never the same one twice in a row. Returns [file, title, band].
func race_music() -> Array:
	if _deck.is_empty():
		_deck = range(SONGS.size())
		_deck.shuffle()
		if _deck.back() == song: _deck.reverse()
	song = _deck.pop_back()
	music(SONGS[song][0])
	return SONGS[song]
