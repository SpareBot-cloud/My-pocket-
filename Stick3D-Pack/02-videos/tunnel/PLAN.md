# Tunnel signals Short: director's plan (voice 64.7 s after trimming pauses, 1080x1920)

Voice = Arghya's script word for word, EXCEPT the closing line "Trust the signals, not the silence." is not in the audio (last speech is "...to hear a train." at 64.7 s; found from word timing, not heard). Default: it appears as large end-card text over a 2.3 s hold. Times below are in the trimmed voice (+0.5 s thumbnail in front in the final file).
Character style: waiting for Arghya's pick (V1.2 or V2.2). Everything below works for both.

## Reading of the story (chosen, tell Arghya)
Twin-bore mountain tunnel: two parallel lines, two portals side by side, a crossover switch ("the junction") just outside, a signal mast and a lineside signal cabin with a lit block board. Hero line on the left, rival line on the right.
The rival's train makes three night passes, each faster: 50, 70, 90 mph (cab speedometer dial, no floating tags). A "spotter" rides in the rival cab and listens out of the window: he is the one who slams the brakes. Crews stand behind a steel safety barrier, never on the track.
At 70 a curved wall hides a blind pocket where sound dies; the hero's train waits at the red signal beyond it. At 90 the spotter hears nothing, brakes late, the train skids past the junction and stops, no collision, nobody hurt. The hero's train gets green, clears the switch and rolls out.

## Look
Night, after rain: wet rails and ballast, cold blue-teal rock cut, sodium work lamps, red/amber/green signal lamps, headlight beams in haze. Hi-vis vests glow so small people read in wide shots (hero lime + blue helmet, rival orange + white helmet). Rival train red, hero train blue, same loco shape recoloured (model-library: future electric loco; both halves), catenary and portal from kfworld.py.
People: small in wide shots (about 7% of frame height), 35-45% in talk shots. Head about a third of body height, per Arghya's reference.

## Shots
| # | Time | Words | Picture | Camera |
|---|---|---|---|---|
| 1 | 0.00-3.50 | He refused to trust his ears at the mouth of the mountain tunnel | Hero at the left portal, signal mast beside him; a faint horn from inside, he does not turn his head | slow push to his back, portal glow ahead |
| 2 | 3.58-7.12 | and kept his crew glued to the signal lights instead of the horn | Three crew in a row staring up at the signal lamp, a horn blast from a parked loco, nobody looks | low wide, lamp glow on faces |
| 3 | 7.42-13.29 | The rival foreman on the parallel line laughs, "Hear nothing, see nothing, your crew's jumping at ghosts." | Rival foreman at his portal, bent over laughing, his crew chuckling; hero a calm shape at the edge | medium, slight push on the laugh |
| 4 | 13.50-15.87 | He doesn't argue. He just checks the block board. | Hero walks into the signal cabin; board of lamps (BLOCK 1 / BLOCK 2, red = train in block) lights his face | close on the board |
| 5 | 16.10-18.98 | On the night run, both crews work the same cut beside the portal | Establishing: both portals, work lamps on tripods, two crews behind the barrier | slow crane-down |
| 6 | 19.16-23.72 | At 50 mph, the rival's train blasts in and his crew brags they can hear every axle a mile out | Rival loco headlight out of the dark far down the line, cab dial 50, crew hands cupped at ears, grinning | long lens down the line, then the pass-by |
| 7 | 23.91-30.00 | At 70 mph, a curved wall bends the sound waves away from a blind pocket... until the headlight hits the rock | Upright top-down diagram: curved wall, wave arcs bending away, shaded pocket, audio drops out; then the headlight sweeps the rock wall, train bursts out, dial 70 | diagram, cut to rock wall |
| 8 | 30.20-36.13 | At 90 mph, the rival's spotter waits for a roar that never comes, slams the brakes too late, and skids past the junction | Cab: spotter at the open window, hand at ear, dial 90; he slams the brake handle; outside wheels lock, sparks, the train overshoots the switch and stops | cab window, then side-on skid |
| 9 | 36.45-42.42 | Our engineer holds the line on signals alone, clears the switch without a scratch, and rolls out clean | Hero train waits at red; green; switch blades move; blue train glides past the stopped rival with a clear gap, out into the night | low beside the switch, follow |
| 10 | 42.74-45.94 | Ever try to hear someone calling behind a concrete wall? | A worker behind a big concrete slab cups his ear, a friend calls on the other side, nothing reaches him | medium, 2 people either side |
| 11 | 46.07-51.77 | Sound bends and drops in acoustic shadow zones, so silence doesn't mean the track is clear | Same wall from above: waves arc over and die in the shaded zone; then a quiet track with a red signal glowing | diagram, then signal close-up |
| 12 | 52.07-57.00 | From the radio behind him, the rival barks, "How did you know it was coming before the horn?" | Hero in front, radio on his strap; rival leans from his stopped cab with a handset | over the hero's shoulder |
| 13 | 57.25-61.15 | "Trust the signals, not the silence," our engineer grins back. | Hero close-up, grin, signal glow behind | slow push |
| 14 | 61.25-64.68 | "At least my crew doesn't need to lick the rails to hear a train." | One of the rival crew kneeling, ear pressed to the rail beside his stopped train; hero's crew grin | medium, then hero walks off |
| 15 | 64.7-67.0 | (end card, no voice) | Hero train rolls out of the tunnel mouth, freezes, large text TRUST THE SIGNALS, NOT THE SILENCE. | freeze + slow push |

## Logic check (before rendering)
- Voice has no closing line (see top). Text only, unless Arghya sends a new voice.
- Shots 6-8 show three separate passes (50, 70, 90 mph) of the same rival train, not one run.
- The spotter must be in the cab: only the cab can brake. Crews stand behind a steel barrier; nobody on a live track. At 90 mph a real train needs far more than the junction to stop: the picture shows an overshoot and a stop past the switch, no collision.
- "Block board" = lit panel in the signal cabin; its words are proofread: BLOCK 1, BLOCK 2, CLEAR, OCCUPIED.
- "Lick the rails" is shown as ear to the rail (a real old trick), not licking, and only on a stopped, blocked line.
- Sound diagrams are drawn upright on the phone, no 90-degree roll. Wave arcs are a stylised picture.
- Hero's train never touches the rival's stopped train (clear gap, parallel line).
- No trees on ballast or in the cut; forest only on the far slopes (alpha-cut firs).

## Models and code to reuse
Portal, track, catenary, terrain: blender-bg/kfworld.py. Electric loco + wagon: /mnt/project-files/models/future-electric-ore-train.blend. Cab glass, dial, brake handle, signal mast and cabin: new (small). 2D people: V1.2 sheet2d.tsx or V2.2 kit.
Audio: no-credit music (see no-credit-music.md); SFX from tools/voice/make_sfx.py; sound drops to near silence in shot 7 until the headlight hits the rock.
