# Blastpipe Short ("Why would a train driver choke his own chimney?"): director's plan
Style V1.2 (Arghya's card pick 2026-12-31). Voice = Arghya's script word for word (voiceover-maker, Onyx), 54.06 s after trimming pauses. Final = 0.5 s thumbnail + voice + about 1.5 s hold on the closing question. 1080x1920, 30 fps.
Shot order, texts, looks and sounds follow Arghya's own visual plan (in the thread); this file only adds how each shot is built.

## Look
Real wet autumn day in a mountain pass: grey broken cloud, mist lying in the valley, orange / russet / yellow broadleaf trees with some dark firs, long tawny-green 3D grass, wet rails and ballast. Shots 2-3 before the trip = dry overcast depot. Shot 11 = sunny yard. Shot 14 = rain over, sun through the clouds.
Green engine: 4-6-0, dark green boiler with cream lining, brass dome, tall SLIM black chimney, black smokebox, spoked wheels and working rods, tender with coal, maroon MAIL vans. Its steam is a tight, tall, WHITE jet in sharp chuffs.
Silver engine: bigger 4-6-2, polished silver boiler casing and cab with a red line, red wheels, a WIDE flared open chimney, silver and blue MAIL vans. Its smoke is a wide, lazy, GREY drift that lies back over the train.
So the two always differ by hue, by chimney shape and by smoke (Arghya's gravel Short note).
People: engineer = orange hi-vis vest, white hard hat, short grey beard; rival = navy cap, red scarf, thin moustache; rival's fireman = small extra. Head about a third of body height. Cab / talk shots 35-45 % of frame height, wides 5-8 %.

## Shots (voice time, s)
| # | Time | Words | Picture | Camera |
|---|---|---|---|---|
| 1 | 0.00-2.85 | Why would a train driver choke his own chimney? | Close at chimney height in the rain: slim chimney fires a tight white jet straight up, sparks in it; boiler runs back to the cab, fire glow orange in the cab and under the firebox. Text HE CHOKED HIS CHIMNEY? | slow rise + push |
| 2 | 2.85-7.60 | One engineer fitted ... inside his chimney | Smokebox cut open across the chimney: blastpipe stands under the chimney, flue tubes behind; engineer tightens the narrow steel nozzle with a spanner. BLASTPIPE label on the word (5.44) | held, push |
| 3 | 7.60-11.85 | His rival laughs ... through a straw? | Rival leans out of the silver cab, laughing, pointing forward at the green engine's slim chimney on the next track; his own wide chimney puffs lazily | held, push |
| 4 | 11.85-17.15 | Then, one wet autumn afternoon ... steep pass | Drone: both trains side by side with long mail trains, winding toward the misty pass | drone, slow glide |
| 5 | 17.15-19.90 | Ten miles in ... surges ahead | Flat valley: silver pulls ahead, rival and fireman smirk in the cab. MILE 10 | side tracking |
| 6a | 19.90-22.20 | Twenty-five miles in, the climb steepens | Low beside the track: the line tilts up hard, both engines dig in. MILE 25 | low, held |
| 6b | 22.20-24.00 | The rival's steam pressure drops | Silver cab: the needle falls through the green band into the red; the rival sweats | held |
| 7 | 24.00-26.25 | because his fire can't pull in enough air | Inside the silver firebox: weak smoky flames, a few slow blue air arrows trickle up through the grate | held, push |
| 8 | 26.25-30.75 | Forty miles in, his fire glows dull red, and he crawls into a siding | Starts on the cab with the dull red fire hole, draws back: the express crawls off the main line into the siding, steam drifting. MILE 40 | pull back |
| 9a | 30.75-33.50 | But the blastpipe fires used steam up the chimney | X-ray of the green engine's front: used steam leaves the cylinders, shoots from the narrow nozzle up the chimney | held |
| 9b | 33.50-36.05 | sucking fresh air through the fire like a bellows | X-ray slides back along the tubes to the firebox: blue arrows rush in through the grate, the fire flares yellow-white | slide back |
| 10 | 36.05-38.15 | and the engineer roars over the top | Summit in the rain: green engine bursts over the crest, tall jet above | low, held |
| 11 | 38.15-41.75 | It's like pinching a garden hose ... harder | Hand pinches a garden hose, the lazy flow turns into a long hard jet across the yard | held |
| 12 | 41.75-46.40 | On the radio, the rival barks ... wet climb? | Silver express on the siding, rival shouts into the handset; far up the pass the white steam goes over the top | held, push |
| 13 | 46.40-51.85 | The engineer grins ... weather changes | Green cab, rain on the window, fire glowing, he grins into the radio | held, push |
| 14 | 51.85-55.60 | So, what would you stick up your chimney? | Rain over, sun through the clouds, green train steams down the far side. Text WHAT WOULD YOU STICK UP YOUR CHIMNEY? | wide, slow crane |

## Logic check
- The fire is at the BACK of a steam engine and the chimney at the FRONT, so in shot 1 the orange glow is in the cab and under the firebox behind the chimney, not straight below the chimney.
- The blastpipe stands in the smokebox, right under the chimney. Shot 2 shows exactly that (the script's "inside his chimney" is close enough in words).
- Shot 9: air enters under the grate, goes through the fire and the tubes to the smokebox and leaves with the steam. Air arrows never go in at the chimney.
- Two running lines all the way; the siding in shot 8 is a third track leaving the rival's line on the outside. The green line is never blocked.
- The green engine is over the summit in shot 10, so in shot 12 only its steam shows beyond the crest, and shot 13 is on the way over.
- Same weather from 4 to 13 (rain), same afternoon light; the sun only in 11 (another place) and 14.
- Steam engines need a driver's cab at the back: the rival looks and points FORWARD along his boiler.
- Trains 4.5 m apart, nobody on a live line, nobody through a wall; cab people stand on the cab floor.

## Method
Blender (Cycles) for everything solid, with a depth picture per frame. Mist, steam and smoke are laid in afterwards from the depth (tools/bls_post.py), so steam passes correctly behind and in front of things and can be changed without rendering again. Rain, drops on glass, captions and titles in Remotion.
