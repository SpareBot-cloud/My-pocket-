# Film effects, shot by shot (checked before the long render)
Shots: A climb, G gears strain, B wide, B2 48 % board, C ordinary gear, D climbs out, E/F workshop, H sideways gears, W gale, I disc lock, J station 1889, K summit, L freeze.

| Effect | Used in | Left out, why |
|---|---|---|
| Bloom, halation, film grade, radial blur (corners) | all (`tools/pil_seq_post.py`; gale mood in W) | |
| Film grain | all (last step of `pil_assemble.sh`) | |
| Depth of field | A G B2 C D E F H I J K W (real lens blur in Blender) | B, L: whole mountain in focus |
| Haze, soft shadows, clouds, photo sky, normal/roughness maps | all | |
| Dust / pollen | A G B B2 C D E F H I J K (`FilmLook` motes) | W: driven snow instead; L: frozen picture |
| Lens flare / sun glow | A (sun side of the frame) | others: sun behind the camera or indoors |
| Light beams | E F (window light, sun patch on the bench) | outdoors at noon: none |
| Reflection, clearcoat, real glass | trains, brass gears, polished bench, magnifier, windows (faint sky mirror) | |
| Water caustics, animated water normals | | the lake is kilometres away |
| Rim light | E F (Locher, `--rim`), people cards | |
| Subsurface / leaf translucency | firs, grass, flag cloth | |
| Ambient occlusion | all (path traced) | |
| Painted lettering | A B2 (PILATUS LUZERN, 48 %, car number), J K date stone 1889 | no dragon logo: trademark |
| Character inside the object | A B B2 W J K L (people behind the glass, driver at his window) | |
| Motion blur | A B2 J K (half-open shutter from the 30 fps step), W snow streaks | |
| Falling debris / sparks | D (sparks as the teeth skip) | nothing else breaks |
| Mist / driven snow | W (`Gale`: 170 streaks, same gust curve as the rocking car and the wind sound) | |
| Displacement, scattering, alpha-cut plants | cliff, wall, ballast, turf, rocks, firs on near and far slopes | E F indoors |
| Weathering | rails, rack, gears, wall, workshop | the 2023 train is clean on purpose |

# Logic check
- Train always climbs with the cab uphill; every slope is 48 % in the model; the platform is stepped because the line is.
- Ordinary gear stands upright on a ladder rail and rides up out of it; Locher's two gears lie flat and grip one double-toothed bar from both sides; discs sit under the rail head (overlap tests: no part touches another).
- 1889 gate-house with the 2023 train: old building, modern train, as the script says "still carries".
- The scene that shows the wind has the glass train rocking (glass train wherever the whole train is seen, so the passengers show; Arghya, 2026-12-30) away from the rock side, the way the snow flies.
- Not known: what Eduard Locher looked like (no portrait found), so his moustache and brown suit are a guess. The summit station is our own design, not a copy of the real one.
