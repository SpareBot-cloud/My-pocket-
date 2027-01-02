# "He lit another fire" Short (Mann Gulch escape fire, 1949)
Style V1.2 (Arghya's card, 2027-01-02). Script and visual plan are Arghya's own: followed word for word, no fact check. Voice: Fenrir (voiceover-maker), 66.28 s. Video 67.3 s + 0.5 s thumbnail. Skin: default warm tone. Arghya's change (2027-01-02): the grass hill itself also has trees.

| shot | time (s) | voice | picture |
|---|---|---|---|
| S1 | 0.00-4.70 | With a wall of fire ... lights another fire. | match flares close up (0.0), pull back: Dodge kneeling, fire wall behind. Sign HE LIT ANOTHER FIRE |
| S2 | 4.70-10.98 | Montana, 1949. Sixteen men ... behind them. | wide from the air, 16 men on the steep hill, smoke from the gulch. Sign MONTANA, 1949 |
| S3 | 10.98-15.90 | It's 5:45. The fire is running uphill ... | low in the grass, flames race up toward the camera. Clock 5:45 |
| S4 | 15.90-17.70 | Less than a hundred yards now. | crew runs uphill, fire behind. Sign 100 YARDS |
| S5 | 17.70-23.70 | And their foreman, Wag Dodge, stops ... | he stops, kneels, strikes the match (20.2), the grass in front catches (21.3) |
| S6 | 23.70-25.42 | Then he waves his men into it. | he waves, the men look at the flames |
| S6b | 25.42-30.10 | They think he's lost his mind ... | the red bandana man shouts and runs past. Sign TO HELL WITH THAT |
| S7 | 30.10-32.45 | So they all run. Everybody but Dodge. | crew runs up the ridge, Dodge alone looks the other way |
| S8 | 32.45-37.80 | He steps into the black patch ... hot ash. | walks onto the smoking black circle, lies down on his face (36.1) |
| S9 | 37.80-42.00 | 5:55. The big fire arrives. And it goes around him. | straight down: the fire parts around the black circle. Clock 5:55 |
| S10 | 42.00-47.95 | Fire eats grass ... the plate was empty. | dinner plate: small flame eats the grass, second flame finds it empty and shrugs |
| S11 | 47.95-50.10 | You can't burn the same grass twice. | burned ground beside unburned golden grass; a little flame dies at the edge. Sign YOU CAN'T BURN IT TWICE |
| S12 | 50.10-54.20 | Thirteen men died ... crack in the rocks. | quiet burned hill, two men climb out of the gap. Sign 13 OF 16 |
| S13 | 54.20-56.30 | And Dodge stood up out of the ashes. | rises slowly, grey with ash, blue sky |
| S14 | 56.30-63.70 | The Forest Service ... An escape fire. | thick book, stamp comes down 50,000 FIRES (58.3), pages flip (59.95), page ESCAPE FIRE |
| S15 | 63.70-67.30 | He didn't run ... He took away its food. | Dodge on the black patch, the fire moves away over the ridge. Sign HE TOOK AWAY ITS FOOD |

## Logic check
- S11: the plan asked for GREEN grass beside the burned ground; the rest of the hill is dry gold. Both versions were sent; Arghya left the choice to the thread, and GOLDEN is used.
- S5/S6: his fire is lit uphill of him and burns away from him, the big fire comes from below.
- S8/S9/S13: the black patch is burned out before he steps on it; no flames on it.
- S12: no bodies, no graves. Dodge is the third survivor (13 + 2 + 1 = 16).
- S2: sixteen figures, counted.
## How it is made (new: light layers, much faster than a full render per picture)
1. Blender draws each place ONCE, as light layers (sun, sky, own colour, surface direction, distance): `blender-bg/escplate.py <ABS dir> <shot> <variant>` (A golden grass, B burned, G green line (not used); table, desk and signs in `escprops.py`). Ground and grass `escground.py` / `escworld.py`, pines `esctrees.py`, rocks `escrock.py`, cameras `escshots.py`.
2. `tools/esc_flame.py` simulates flame and smoke clips (own solver); `tools/esc_cards.py` draws all people poses with Remotion (`EscCast.tsx`).
3. `tools/esc_scenes.py <plates> <out> <shot>` mixes every picture at 30 a second: fire fronts that follow an arrival time, burned ground, firelight, real shadows, smoke, haze, sparks, heat shimmer, bloom, focus, moving grass, ACES 2.0. SCALE=0.5 for a quick look, PART/PARTS to share the work.
4. `tools/esc_sound.py`, `tools/esc_assemble.sh` put it together (signs and captions in `Escape.tsx`).
Setup: bpy venv (python 3.11, bpy, numpy 1.26.4, opencv, scipy, opencolorio, OpenEXR), `python3 -I tools/esc_fetch.py` (CC0 Poly Haven).
