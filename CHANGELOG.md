# Changelog

[Semantic versioning](https://semver.org), before 1.0: the middle number is for milestones that change what the game is (0.2.0 was pedestrians). Everything else, features, cities and fixes alike, bumps the last.
The number also lives in `project.godot` (`config/version`), and each version from 0.2.9 on has a git tag. Earlier ones were counted afterwards from the request history and have no save point.

## 2026-12-27
- **0.5.0** Three save slots. WHO'S RIDING? comes after the title: each slot has its own rider, bike, outfit, wins, city and difficulty, shown riding, with a theme song of its own. Erasing one asks first, with NO already picked. Every save keeps a backup in case the file gets damaged. Everybody starts from zero, in a white shirt, with $20 that nothing takes yet: the shop comes next, and until then everything is still free to wear. Sound, controls and display carry over from 0.4
- **0.4.16** Traffic stops flickering. New cars no longer flash up in the middle of the map before they reach their street, they come and go where you cannot see it happen, and the neon under them fades out in the distance instead of blinking. Austin's cars no longer drive through the barriers past the finish, and an invisible wall is gone from the road in Tucson. Drafting reaches further and pulls harder: 6 m and 20% on EASY, 3.7 m and 17% on NORMAL, 2.4 m and 14% on HARD. Opponents still get 2 m and 12%
- **0.4.15** Landmarks put together properly in every city: Bellas Artes' dome sits on its roof, roofs that lay sideways across their buildings (Warsaw's Royal Castle, Notre-Dame and five more) point the right way, stadiums have stands inside, and roofs have an underside when you look up at them. The Louvre and Milan's castle no longer stick out into the street. No more line round the riders' necks
- **0.4.14** Riders no longer whirl round when you switch between them. Each one strikes a pose instead, then goes back to standing around: Gus comes up with empty pockets, Vik plays the bass, Sol cracks a fist into her palm, Mina throws a peace sign, Odarka crosses her arms and does not believe you, Walker checks the time and waves it off
- **0.4.13** Two more carbon frames: Fudge Factor in matte hi-viz yellow with black claw marks, and Noble Gas in pearl white with flakes that glitter as it turns. The black Noble Gas gets a glossy clear coat that changes color with the angle, like oil on water
- **0.4.12** Fudge Factor rebuilt after a real track bike: a deep drop-shaped head tube, webbed joints where the tubes meet, a fork and stays that sit close to the wheels, and new paint, deep teal over black with lettering the colors of an oil slick
- **0.4.11** Fudge Factor's down tube is straight, with daylight between it and the front tire
- **0.4.10** Bag straps lie flat on the chest on every rider, with no daylight behind them, and the strap of a sling reaches the bag at the shoulder. Jackets no longer poke through. Tank tops have straps over the shoulders instead of bare skin
- **0.4.9** Five more frames: two carbon (one wide-forked with half its steering out front, one cut round the front wheel and lit from inside), two keirin (a speckled one with painted lugs, one with wavy stays) and a beater with a milk crate. Tires have variants too, eleven in all: whitewalls, raised letters, real tan walls, tie-dye, and a pink and aqua pair in the colors of the logo. The frog green frame is mostly white now, and the deep-Vs that do not match are crimson and mustard

## 2026-12-26
- **0.4.8** The bike gets a wardrobe. BIKE works like FITS: left and right pick the type, Enter opens the rack with every variant of it. Four frames to each type (beater, keirin, carbon), among them a mixte with fenders, a paper boy's cruiser, chrome lugs, a bent seat tube, deep-tubed carbon in black and orange or in frog green, and a one-piece slab with half a fork. Four sets of each kind of rims: shiny gold deep-Vs, a pair that does not match, a hypno disc, and box rims with a spoke card each. Eleven cranksets, from a BMX one-piece to a saw blade. Chains are a part of their own, in eight colors, one of them gold. Variants are for looks: each rides exactly like the first of its type. The opponents have picked from the new parts too
- **0.4.7** In the opening film, no more oncoming cars driving through the camera as it swings round a rider
- **0.4.6** Bunny hops, on B or Space: a tap is a quick little one, holding on takes you higher (0.8 m). Both wheels land together, and your legs take the landing. It costs balance, and you can barely steer or pedal in the air. Bikes and people lying in the road are in your way now: riding into one puts you down on NORMAL and HARD, and costs speed and balance on EASY. Rivals steer round them, hop them, or get it wrong, and on NORMAL one who falls over your bike is your takedown. On the keyboard, skid is S or Down only. WRONG WAY stays quiet when you turn late or wide, and cutting a corner no longer misses its checkpoint
- **0.4.5** The hills are back. Race the city the menu opened on, or go again from the garage, and the streets of San Francisco, Bogota, Montreal and Seattle lay flat, with the mountain road starting 14 to 24 m up in the air where it leaves town. The slide-out at full lock is gone again: it did not feel good. Landmarks are back where they belong: since 0.4.4 they were all drawn in a heap in the middle of the map, missing from the flyover and standing in the road for you to ride through
- **0.4.4** From the first playtest. Full lock at top speed is a knife edge: the tires squeal, run wide and let go, unless you skid round (on EASY you only run wide). Small chainrings climb faster, big ones are faster along and down. Your slipstream reaches 4 m on EASY and 3 m on NORMAL, and pulls harder. Aero tuck can be a toggle (OPTIONS, GAME). A reset on a hill no longer leaves you under the road or up in the air, San Francisco, Tucson and Austin have no way off the map, and everything moves smoothly on 120 Hz screens
- **0.4.3a** Everybody keeps their own skin: a lighter opponent could rub off on the rider you picked, and turned Vik white. The opponents are recast so nobody rides with a clearly paler version of your face, each has a top of their own, and every field is a mix of bodies, women and men, and skin tones from deep to light
- **0.4.3** Crowds on the streets without cars: La Rambla, Central Park, the Galleria, Hosier Lane, Madero, Stare Miasto and the malls of Austin and Tucson, with a gap that winds through them and room to get going at a start. Most pedestrians have their head bent over a lit-up phone, and see you later for it. Knocked down, they sit up, get their knees under them, stand, shake a fist and walk on, without a jump anywhere. The opponents ride in the six bodies you can pick, sixteen skin tones between them, and half of them turn up with their hair dyed, differently every race. They steer round people
- **0.4.2** The announcer names eleven of the cities again, as keen as each other and with room to breathe: no more shrieking in Milan, Paris, London and Warsaw. Austin and Tucson go without their states. CRITERIUM GAMES has its last S back, a higher and angrier shout, and a skid that swings the back wheel out towards you

## 2026-12-25
- **0.4.1** Cars no longer drive through each other: they check the lane they move into, turn only where it crosses nobody, and wait for the junction and the street beyond it to clear. Jakarta: no puppet in the middle of Sudirman at Pelabuhan, and the schooners at the docks have their sails on the masts and booms and a deck that fits the hull. Mexico City: the library tower stands on pillars, jacarandas are joined to their trunks, and an invisible wall across half of Avenida Juarez is gone. New York: no hot dog carts on the Brooklyn Bridge. Subtitles never share a line, also after the finish. The flyover clears the poles on the trams of Milan, Melbourne and Warsaw
- **0.4.0** Two cards when the game starts. CRITERIUM GAMES: one of the riders, in random clothes, skids past the name, and a new voice shouts it. Made with Claude: a team of couriers delivers the logo in pieces. A race from the garage opens with two sights of the city and a swoop down to the start, while the announcer calls the name. Any button skips a card or the flyover
- **0.3.20** SKIP SONG on the pause menu, which also names the song that is on
- **0.3.19** The laptop opens on SOUND, GAME and CONTROLS, each a window of its own. SOUND has the volumes, the subtitles and a new sound test that plays every song in the game. GAME has the difficulty and the blood. The race button on RACES keeps its text and its controller button inside the pink
- **0.3.18** Twelve new songs, twenty in all: three pop punk, four emo, two screamo and three dance punk, with singers and a screamer. Songs are dealt like cards, all twenty before any repeats. RESET on BIKE and FITS puts back what the game gave you. The whole menu works with a mouse, with a pointer of its own, and so do pause and results. With a controller plugged in, prompts show its buttons instead of naming them, in the key list too. At the finish, a car can no longer push two parked riders into the same spot
- **0.3.17** 37 new things to wear. RACE HELMETS are a type of their own, 14 of them with holes you can see the liner through: vented road ones in white and two colors, four in candy colors, three folded ones, two aero ones, and two time trial fishbowls with a visor down to the nose. Three high-tops (red, blue, white tiger), twelve low-tops (foam runners, indoor soccer shoes, driving shoes) and a new type, SLIP-ONS: four with a skate sole and four with a rope one. A few drops of blood when somebody goes down or takes a U-lock, which stay on the road; BLOOD in the options turns it off
- **0.3.16** Mac build for Apple Silicon: `tools/build_mac.sh`
- **0.3.15** Riders scratch their neck like people: hand up in front, then over the shoulder, instead of elbow first with the forearm dangling. No more snapping elbows when they see to their clothes, and without a hat they touch their hair, not the air beside it. Walker's bald spot is wider and runs further down the back. In the opening film, nobody rides into an oncoming bus and bounces off it
- **0.3.14** Walker's hair: parted a little to one side and out of his eyes, longer, falling outward, dark auburn brown. He is only bald at the crown now

## 2026-12-24
- **0.3.13** Two more people to ride as: Odarka, who used to race track, and Walker, who used to have hair. Six in all, and everything on the rack fits them. Sol and Mina have a little more bust again
- **0.3.12** Sol and Mina have a slightly fuller bust, with every top cut to it. The rolltops' chest strap sits higher on Vik, Sol and Mina
- **0.3.11** The rider in the RIDER pop-up pedals. Riders no longer twitch on the bars, there or in a race, nor jerk when a lock swing starts: they lean in just as far as it takes to reach, instead of in steps
- **0.3.10** V (Y on a controller) on BIKE, RIDER and FITS opens it all in the middle of the screen, turning as slowly as the clothes on the rack: the bare bike, the rider on it, or the rider standing around in the outfit. Sol and Mina have a chin, a jawline and a better nose. The announcer yells RIDER DOWN
- **0.3.9** Vik, Sol and Mina have bodies of their own instead of Gus's at another size: shoulders, chest, waist, hips, back, thighs and calves measured one by one, every piece of clothing cut to them, and their own way of standing. Heights from 5'5" to 5'11", on the RIDER screen. What you can hit and what can hit you is the same size for everybody
- **0.3.8** Four people to ride as: Gus, who was always there, and Vik, Sol and Mina, each with their own build, face, hair and tattoos. New section RIDER between BIKE and FITS. Everything on the rack fits everybody, and changing rider does not change your clothes. Nobody is faster than anybody else
- **0.3.7** 29 new hats, 35 in all: a cap for each of the five team jerseys and five more, beanies (two with a pom), bucket hats, cones, helmets and a leather hairnet. NONE is headwear too: under it is a short fro, and some of it shows under every hat
- **0.3.6** NONE is a bag: the U-lock goes in the right back pocket, which bulges round it. The FITS menu names the type of everything you wear, not just tops. Bottoms come round as cutoffs, cargo shorts, work pants, running shorts, cycling shorts
- **0.3.5** The FITS menu names the type of top (JUST A TEE, GRAPHIC TEE, VINTAGE TEE, TANK TOP, ZIP-UP HOODIE, SURPLUS JACKET, CYCLING JERSEY, CYCLING WINDBREAKER), in that order. The rack still has every piece by its own name
- **0.3.4** 29 new bottoms, 33 in all: cutoffs, cargo shorts, bike shorts (four pairs match a jersey), work pants, and a new type, running shorts. Rips are real holes, left and right leg have their own pattern
- **0.3.3** 43 new tops, 47 in all, in eight types. New: windbreakers, zip hoodies, surplus jackets with rolled sleeves, plain and striped tees, Little League shirts, city and bike polo tees, more tanks and jerseys. SKID PATCH has a new print, CHAIN WITCH is gone, every top has its own sleeves. Long lists on the rack scroll. Jerseys no longer show skin at the shoulders, the sling's strap reaches the bag
- **0.3.2** The model on the clothes rack turns slower: once round in thirteen seconds, was nine
- **0.3.1** The clothes rack: Enter or A on a piece of clothing opens a popup with every variant, a slowly turning model and its story. Browsing changes nothing until you put it on
- **0.3.0** Clothes come in types and variants. Nine new bags: three messenger bags, three slings, three rolltops. Yellow piping on RUSH 99, no wheel on DAILY GRIND, no odd handle on either
- **0.2.14** `tools/record.sh` makes videos of the intro, a demo race or the whole attract mode
- **0.2.13** Controller: eat on D-pad up, look back on D-pad down, aero tuck on A. Paused: B resumes, restart is the first choice
- **0.2.12** Fullscreen with F11. Windows build
- **0.2.11** Pause menu with restart. Exit from the garage. No car drives through the last shot of the intro. The rug in the garage lies flat after the intro
- **0.2.10** Fonts. Text sharper than the world behind it, lighter shadows on big text. The announcer calls the title as it comes up
- **0.2.9** Intro film: smooth camera, no repeated passes, no cars in shot
- **0.2.8** Attract mode: intro film, demo race for every city, announcer on the title screen. Menu: Q/E changes page, A/D changes options
- **0.2.7** Jakarta runs faster. Front wheels turn on damaged bikes
- **0.2.6** Melbourne, Jakarta, Mexico City, Paris, New York, Warsaw
- **0.2.5** Skid sound stops when the race does
- **0.2.4** Skid stop at the finish. Options on the laptop: controls, difficulty, volumes, subtitles

## 2026-12-23
- **0.2.3** Ten riders, one from each city. Starting grid clear of oncoming traffic
- **0.2.2** Workshop floor back on the ground
- **0.2.1** Montreal, Seattle, Tokyo, Barcelona, London, Milan, Bogota
- **0.2.0** Pedestrians
- **0.1.11** Hitting something solid or being hit by a car ends a boost, a nudge does not
- **0.1.10** U-lock swings, powerslides and being hit by a rival end a boost
- **0.1.9** Aero tuck. Rivals close the gap when you lead
- **0.1.8** Globe takes the short way round, still camera on the bike, clothes clip less
- **0.1.7** Main menu sections: globe, bike stand, outfits
- **0.1.6** San Francisco. Realistic crushed voices, harsher lines
- **0.1.5** Nutrition bars for takedowns. First voices. Flickering fixed
- **0.1.4** Drafting, nutrition bars, faster traffic, hip hop tracks, hats
- **0.1.3** Tucson. More traffic, more songs, difficulty rebalanced
- **0.1.2** Difficulty settings, lower top speed, pop punk music
- **0.1.1** Remappable controls
- **0.1.0** First prototype: Austin
