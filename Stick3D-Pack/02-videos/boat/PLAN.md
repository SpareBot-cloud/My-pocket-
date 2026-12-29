# Turbinia Short: director plan (2026-12-27)
Story: Turbinia, Charles Parsons, Spithead review 1897 (new, not on the Used list). Voice 34.97 s, 31.91 s after silence trim (108 words aligned, `words.json`); +0.5 s thumbnail opening = 32.4 s. Style: waits for the owner's V1.2 / V2.2 card.
Words match the typed script (checked with an offline transcript, I cannot hear it). Last line is spoken, so it is also the on-screen question (owner's NOTE: pin as first comment).

## Look, scale, proportions (director thinking)
- Turbinia is 32 m long and only 2.7 m wide (12:1). In a 9:16 frame a 12:1 boat is a thin line if shot from the side, so the two "needle" shots use a LOW camera at water level, 3/4 from the front or behind, and warship hulls as grey cliffs on both sides. Huge grey wall above + tiny white-wake needle below = the whole story in one frame.
- Warships are 120-160 m, 4-5x the boat's length: always show them taller than the frame, never fully in shot next to Turbinia. Turbinia itself is always shown whole in the wide shots (no half boat), close ups only where the story needs the deck, the turbine or the propellers.
- Characters at true scale against a 2.7 m wide deck (1.7 m men fill the deck); they stay small in wides, big in the two story close-ups (stopwatch man at the rail, Parsons in the workshop). Head about a third of height (V1.2 sheet look; V2.2 round look keeps its big head).
- Captions are the usual 1-2 words at y~69%. Question at the end is in-world big type on the sky/sea above the boat.
- Loop: last shot ends on the tiny boat in the same place as shot A's first frame, so the Short loops (curiosity: "how did it get away?" answers itself on replay).

## Shots (post-trim seconds / frames at 30 fps)
| # | Time | Voice | Picture | Camera |
|---|---|---|---|---|
| A | 0.00-3.13 (f0-94) | The world's strongest navy could not catch this tiny boat. | Needle boat shoots between huge grey warships, black smoke, spray | Low, side track left to right; ships glide by (parallax); ends on a push to whole boat |
| B | 3.13-8.10 (f94-243) | In 1897, it raced through their grand parade, and patrol boats fell behind. | Two lines of dressed warships (bunting), long white wake; steam patrol boats chase and shrink | High 3/4 behind, then slow lift; patrol boats lag |
| C | 8.10-12.45 (f243-374) | Its secret was an engine with no pistons. But at first, the boat was a flop. | Deck opens (hatch hinges up), spinning bladed turbine drum, steam; end: engine winds down | Push in through the hatch, then pull back as the boat slows |
| D | 12.45-15.25 (f374-458) | It was far too slow, but the engine was not to blame. | Boat chugs on a grey river, thin wake; man on deck frowns at stopwatch | Wide whole-boat, cut to medium of the man |
| E | 15.25-18.80 (f458-564) | The propeller spun so fast that it made bubbles and lost its grip. | X-ray slice under the boat: one propeller whips into a cloud of bubbles, hull barely moves | Underwater side, push in |
| F | 18.80-21.67 (f564-650) | So Charles Parsons tried something that sounds silly. | Workshop: Parsons stares at a bronze propeller, then grins | Medium, slow push |
| G | 21.67-24.60 (f650-738) | He swapped one propeller for nine, and the boat took off. | Stern view: three shafts, three props each click on one by one; boat lifts bow and leaps away | Low behind stern, then follow side |
| H | 24.60-26.02 (f738-781) | So what did the navy do? | Officers on a bridge wing slowly lower telescopes | Medium push-in |
| I | 26.02-29.58 (f781-887) | Nine years later, its mightiest new battleship ran on his engine. | Giant grey battleship slides down the ways into the sea, hull glass-clear for a beat to show a glowing turbine | Low on the water, big splash, ship fills frame |
| J | 29.58-31.91 (f887-957) | What slow thing would you give nine propellers? | Calm sea, tiny boat low in frame, question above | Static, tiny boat in A's start spot |

## Models (owner's list)
1 Turbinia (ref photo "Turbinia At Speed": two-tone hull, low deck with wire rail, windowed deckhouse, round conning tower with portholes and mast + pennant, short thick funnel aft, white life rings, ensign, bow high at speed) / 2 grey 1897 battleships (hull, tumblehome, turrets, funnels, tripod masts, bunting) / 3 steam patrol boats (picket boat: tall thin funnel, canopy) / 4 turbine under the deck (rotor drum with rows of blades, casing, steam pipes) / 5 propeller x1 then x9 on 3 shafts / 6 HMS Dreadnought (5 twin turrets, 2 funnels, tripod masts, slipway) / 7 characters (Parsons, stopwatch man, 3 officers) / 8 stopwatch, telescopes.
Note: real 1897 battleships were black-hulled with buff funnels; the script says grey, so grey.

## Film effects audit (owner 2026-12-27: every effect with a subject in the shot; skip only the ones with no subject)
Named for this video: water reflections, water caustics, soft shadows, ACES. Everything below is checked per shot once the shots are built; this is the plan.
| Effect | A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|---|
| Bloom/halation/grade, grain, ACES | x | x | x | x | x | x | x | x | x | x |
| Soft shadows, AO, haze | x | x | x | x | x | x | x | x | x | x |
| Depth of field (never the characters) | x | x | x | x | x | x | x | x | x | x |
| Water reflection (planar, rippled) | x | x | - | x | - | - | x | - | x | x |
| Water caustics (hull side, underwater, slipway) | x | x | - | x | x | - | x | - | x | x |
| Animated normals on water | x | x | - | x | x | - | x | - | x | x |
| Wake foam, spray, mist, exhaust smoke | x | x | steam | x | bubbles | - | x | - | x | - |
| Motion blur (prop, wake, ship slide) | x | x | x | - | x | - | x | - | x | - |
| Falling debris / splash droplets | - | - | - | - | - | - | x | - | x | - |
| Clearcoat paint, lettering (TURBINIA, ship names), weathering | x | x | x | x | - | x | x | x | x | x |
| Real glass (conning tower windows, telescope lenses, stopwatch, hatch) | x | - | x | x | - | - | - | x | x | - |
| Rim light, subsurface (sails/bunting/ensign, ears) | x | x | - | x | - | x | x | x | x | x |
| Lens flare, dust/pollen, light beams | sun | sun | beams | sun | rays | beams | sun | sun | sun | sun |
| Leaf cards / scattering (far shore trees, river bank) | - | far shore | - | bank | - | - | - | - | - | far shore |
| Displacement (waves), normal/roughness maps, radial blur | x | x | x | x | x | x | x | x | x | x |
