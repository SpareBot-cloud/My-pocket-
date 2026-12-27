# Frozen-lake truck Short (style V1.2), plan written before any code (2026-12-26)
Script + storyboard: Arghya's message (6 beats, 0:00-0:47). Voiceover comes later: shots are rendered as retimable sequences.

## Look
- Arctic twilight (#0E2A47) -> red warning (#FF2E2E) -> danger orange (#FF5E1A) -> calm teal (#00D4FF). Colour tells the story.
- Hero is the truck: a long-nose US-style tractor (Kenworth/Peterbilt shape: long hood, chrome grille, stacks, sleeper, fuel tanks) pulling a fuel tanker. Real shapes from photos; no free semi-truck model can be fetched from the cloud (all marketplace or low-poly), so it is built in Blender and saved to the model library.
- Driver: one V1.2 sheet character, small against the truck (40 tons must feel big): yellow insulated parka (reads in blue, red and teal light), fur-lined trapper hat, big gloves, boots. Only in cab shots (2D overlay on the 3D cab) and as a tiny figure at the cab window in side shots.
- Cutaway = a lake slice: translucent ice slab (SSS look, micro-cracks, bubbles) over deep navy water, truck on top in true 3D. The ice bends like a trampoline (exaggerated 2-3x) and rides in its own bowl under the truck; a glowing pressure wave runs ahead of the bumper (cyan -> amber -> red by strength). Force arrows show weight pressing down and water pushed outward. Physics follows the real story: below critical speed the bowl travels with the truck; at the wave's speed the crest stacks under the tires and the ice cracks.

## Shots (times are the storyboard's; they move with the voice)
1 hook 0-3: low-angle tracking beside the front-left tire, 24 mm, ice streaming past, headlight cones through flurries, spray.
2 cab 3-8: whip-pan through the windshield; driver grips the wheel, eyes dart to the speedometer, needle passes 25, red tint pulses, small shake.
3 dive + side 8-18: camera plunges through the surface into the cutaway, then side profile locked on the truck: ice bends, wave ahead of the bumper, arrows.
4 split 18-30: close on the front wheels, tires above, wave below; truck closes the gap, crest piles under the tires, flips orange-red, glowing fracture web, shards and bubbles; speed ramp to slow-mo at the crack.
5 payoff 30-42: cab (boot lifts off the pedal, needle settles at 15), pull back to the wide cutaway: wave slides ahead and flattens, palette cools to teal.
6 loop 42-47: overhead over the vast lake, tiny truck, faint glowing wake line, then tilt down to the ice and land on the opening frame.

## Film effects per shot
Grade + bloom + halation on all; depth of field on 1, 2, 6 (never on the driver); rim light from the horizon glow on the black truck; ice translucency + subsurface look; caustics on the cut face of the water; wet-ice reflection of the headlights; fake light beams (cones) in flurries; spray and snow as particles; lens flare on headlights only; ANIMATED NORMALS on the water face and ice sheen (new effect).

## Voice-independent build order
truck model (saved asset) -> ice/lake sky sets -> cab interior with gauge -> cutaway rig with parameter timeline -> key stills + one picture of key frames -> (voice arrives) prep_voice, cut by word index, render sequences at 15 fps, interpolate, effects, mix, thumbnail first, flicker + solid + sync checks.
