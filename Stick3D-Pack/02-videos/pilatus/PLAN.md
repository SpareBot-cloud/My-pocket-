# Sideways-gripping mountain train Short: director's plan (31.5 s voice, 1080x1920)

Voice = Arghya's script word for word. Times are in the trimmed voice track (+0.5 s thumbnail in front in the final file).
Character style: waiting for Arghya's pick (V1.2 or V2.2). Everything below works for both.

## Look
Filmed-looking Blender scenes: pale limestone face, grey rubble wall, alpine turf, blue Alpine sky, lake far below. Red trains modelled on Arghya's photos
(older red car with the leaning windows for the story, the 2023 car for the last lines). Dark oily rail, brass-coloured gears: red + brass stand out against grey and blue.
People are small on the mountain (the train and the slope are the stars), full size in the workshop.

## Shots
| # | Time | Words | Picture | Camera |
|---|---|---|---|---|
| 1 | 0.00-1.45 | This train climbs a slope so steep, | Old red car climbs hard toward us along the cliff wall, driver in the window | low beside the rail, car passes close |
| 2 | 1.51-2.70 | its gears could jump out | Under the car: gear teeth straining, a shudder, a spark | push in under the nose |
| 3 | 2.76-5.75 | On Switzerland's Mount Pilatus, the track rises at 48 percent | Whole mountain with lake below, tiny red car on the line, then a trackside slope post that reads 48% | wide drift, then settle on the post as "48" is spoken |
| 4 | 5.93-8.75 | But ordinary mountain-railway gears had a dangerous weakness | Ordinary system: upright gear walking down into a flat ladder rail | side on, close |
| 5 | 8.85-11.00 | on slopes this steep, they could climb out of the rack | Same gear on the steep line rides up over the rungs, skips, drops back | tilt to the slope as the gear lifts |
| 6 | 11.11-13.45 | Engineer Eduard Locher had to find another way | 1880s workshop, mountain in the window, Locher at the bench with the ladder-rail model, thinking | slow push to the face |
| 7 | 13.60-15.05 | So he turned the teeth sideways | He lays the upright gear flat: it turns 90 degrees in the hand | close on the hands and gear |
| 8 | 15.26-18.25 | Two horizontal cogwheels grip opposite sides of a central rack | Two flat gears close in from left and right, bite, and roll uphill | above the rail, gliding with the gears |
| 9 | 18.41-21.05 | But what stops the carriage lifting away in fierce crosswinds? | Red car on an exposed bend, gale from the side: streaks of snow, a hat flies, the car body rocks on its springs | wide from the valley side |
| 10 | 21.28-23.55 | Guide discs beneath the gears lock it onto the track | Dramatic close-up: car tries to lift, smooth disc catches under the toothed rail and holds | rail level, push in to the disc edge |
| 11 | 23.72-26.25 | The railway opened in 1889 | Summit station: date stone 1889 over the arch, 2023 train climbing in below it | tilt down from the stone to the train |
| 12 | 26.41-29.25 | Locher's strange system still carries passengers up the mountain | 2023 train reaches the summit, passengers at the glass and on the platform | alongside, rising to the view |
| 13 | 29.45-31.54 | What would you nickname this sideways-gripping train? | Train freezes on the mountain, question in large text | freeze + slow push |

## Logic check (before rendering)
- The gears and rails really fit: tested on 40 positions, the sideways gears never touch the rail body (1.3 mm of play), the upright gear never cuts a rung.
- The disc sits under the teeth of the rail (50 mm of overlap), so it can only slide along, not lift. In shot 10 the car may rise by the 9 mm of play and no more.
- Shot 5: only the upright gear climbs out. The Locher gears never leave the rail in any shot; shot 2 is a shudder, not a jump.
- 1889 is spoken over the modern train (as Arghya's visual note says), so the year is a date stone on the building, not something the train is doing in 1889.
- Above the tree line: grass, scree and rock near the track, small firs only far below. No trees on the cliff.
- The wind in shot 9 blows sideways across the track: flags, grass, snow streaks and the hat all go the same way.
- Nobody is hurt; the hat is the only thing that leaves the train.
- Question text stays inside the safe area; it is the only large text. "48%" and "1889" are real objects in the scene, no floating labels.

## Models
Old red car, 2023 car, Locher track, gears with discs, ordinary ladder rail + upright gear: Stick3D-Pack/blender-bg/pilatus.py. Mountain: pilatusworld.py.
