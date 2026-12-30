# Film-effects audit (night tunnel Short). Every effect from rules/FILM-EFFECTS.md; shots in PLAN.md. X = used, - = subject not in shot.
| Effect | 1-2 | 3-5 | 6 | 7 | 8 | 9 | 10-11 | 12-14 | 15 |
|---|---|---|---|---|---|---|---|---|---|
| Bloom + halation (lamps, headlights, red signals) | X | X | X | X | X | X | X | X | X |
| Film grade (cold teal night, warm lamps) | X | X | X | X | X | X | X | X | X |
| Depth of field (background only) | X | X | X | X | - cab | X | X | X | X |
| Haze + fake light beams (no volumetric fog) | X | X | X | X | X | X | X | X | X |
| Dust motes in beams (not sunny pollen) | X | X | X | X | X | X | X | X | X |
| Lens flare (small round ghosts only, no long streak) | - | - | X | X | X | X | - | - | X |
| Reflection (wet rails, wet ballast, puddles) | X | X | X | X | X | X | X | X | X |
| Animated normals (puddle ripples, portal drip) | X | X | - | - | - | X | X | X | - |
| Water caustics | - | - | - | - | - | - | - | - | - |
| Rim light (dark people/loco against dark rock) | X | X | X | X | X | X | X | X | X |
| Subsurface scattering (lit leaves at cut edge) | X | X | - | X | - | - | - | - | X |
| Ambient occlusion (cabin, cab, wall foot) | X | X | - | - | X | X | X | X | - |
| Roughness + normal maps, displacement (rock, ballast, concrete) | X | X | X | X | X | X | X | X | X |
| Scattering (ballast stones, tufts, rubble) | X | X | X | X | X | X | X | X | X |
| Alpha-cut foliage (far slopes) | X | X | X | X | - | X | - | - | X |
| Weathering (stained portal, rusty rails, dirty paint) | X | X | X | X | X | X | X | X | X |
| Real glass (cab windows, signal lenses, gauge cover) | X | - | X | X | X | X | - | - | X |
| Glossy clearcoat paint (locos) | - | X | X | X | X | X | - | X | X |
| Painted lettering (made-up loco numbers, cabin sign) | X | X | X | - | X | X | - | X | X |
| Character inside the object (spotter at the cab window) | - | - | X | - | X | - | - | X | - |
| Motion blur (pass-bys, wheels, sparks) | - | - | X | X | X | X | - | - | - |
| Falling debris / sparks and gravel at the skid | - | - | - | - | X | - | - | - | - |
| Spray, mist, vapour (brake dust, rail mist) | - | X | X | X | X | X | - | - | X |
| Radial blur (very light, corners) | X | X | X | X | X | X | X | X | X |
| Film grain (faint, last) | X | X | X | X | X | X | X | X | X |

## As made (2026-12-31)
- Done: bloom + halation, film grade (night), depth of field, radial blur (corners), film grain, dust motes, small lens-flare ghosts in shot 6 only, haze (a cool lifted band at the horizon, in the grade: `still_fx.py` "haze"), fake light beams (transparent emission cones from the loco headlights and the two floodlights: `tunshots.beam()`), rim light (a cool spot behind each loco: roof and nose edges), real grass, alpha-cut trees, rough/normal-mapped rock, ballast and concrete, weathered paint and rails, real glass with the spotter behind it, motion blur on the pass-bys, sparks at the skid.
- Not done, on purpose: wet reflections, puddles, animated normals, spray and mist (the ground is dry gravel in this story; the rails are glossy steel and already catch the lamps); water caustics (no water); subsurface scattering on leaves (the trees are alpha-cut cards seen far away); lens flare in shots other than 6.
- Sound (rule from main's CLAUDE.md): earshot recordings for train horn, pass-by, crickets, wind, clunks; the skid is built from tyre screech + grinder + thunder roll; pings, radio static and steam are synthesised (earshot has none). Music: an own dark ambient bed (tools/tun_music.py), because earshot read the saved cheerful tune as 82% "cheerful upbeat party music" against 17% "tense suspense".
