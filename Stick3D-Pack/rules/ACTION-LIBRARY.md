# ACTION LIBRARY (what exists; extend and log new entries)
## Implemented in engine/src/style/puppet.ts
- Pose params: mood (smile, grin, laugh, shock, worry, gulp, angry, deadpan), arms (down, up, hold, point, head, chest, box, shrug) + armK blend, nerv (tremble > 0.5, blush, brow twitch), sweat (sliding + flung drops), squash (+stretch/-squash), tilt, lookX, flip, hunch, air, walk phase + speed.
- Outfits: suit(+tie), blazer, leather, hoodie, shirt; hair: short, swept, bob, grey; glasses, badge, hat, shoe colour.
## Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt)
- Jump-back shock (anticipation squash -> stretch air -> landing squash), analytic stair hops + tumble + slide, walk-to-door-reach-open-walk-through, carrying a box (box follows hand with bob), crowd cheering behind a door with camera flashes, quake (throne shake with decay), counters, calendar circle draw, chart line draw.
## To build the first time they are needed (recipe)
- Throw: wind-up (arm back, squash) -> release at hand position -> projectile parabola p = p0 + v t + g t^2/2, spin, impact reaction.
- Pick up / put down: reach (arms: point to object height), grasp frame, object parented to hand with offset, release with settle.
- Eat / drink: object to mouth along arc, mouth opens (laugh/gulp mouth), chew bob 6 Hz small, swallow = throat dip + eyes close.
- Fight: stance, wind-up, strike with extended arm + stretch, hit-stop 3 frames, target knock-back with squash and tilt, cartoon-safe.
- Farm work: dig (arm arc + tool prop), sow (hand scatter + seed sprites), water (can tilt + droplet particles), growth (scale spring on sprout meshes timed to words), harvest (pull + carry basket).
- Fear / cry / celebrate: cower (hunch + tremble + arms head), tears particles, jump with arms up + confetti.
- Sit / stand: pose with chair contact, hips lower, legs bent (add `sit` leg mode to puppet.ts).
- Day->night: sun/moon on arc meshes + sky gradient plane + directional light colour + window glow; stars as small additive Glow sprites with twinkle; lamp glow turns on at dusk.
Add every new pose/prop here with its pose-param names and the scene where first used.
## Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)
- puppet.ts: `armR` / `armL` IK hand targets ([x, y] in puppet-height units, x from body centre, y from feet) + `armRK` / `armLK` blend. Used for: sipping a mug, lifting a crown off the head, carrying it, pushing a domino, holding press cameras / phones.
- extra.tsx helpers: `Cam` (Catmull-Rom camera path, micro handheld <=0.004, impact shake decaying < 0.5 s, FOV kicks), `camAt`, `FaceGroup` + `hand()` (props that stay glued to a puppet's hand).
- extra.tsx props: Arrow3D, Extrude (any outlined polygon), Domino (pivots on its leading edge; chain rule: next starts when angle = asin(gap/h), rest angle = acos(th/spacing)), Globe, Crown, Throne, SpotCone, Curtain, Lectern, Building (lit windows), StreetLamp, StreetSign, Taxi, Hydrant, Bench, Bin, Barrier, PressCam, ChipStack, Card, Dice, HangLamp, Mug, Stars.
- Patterns in videos/NvidiaV4.tsx: cable snap + falling arrow spearing the floor (parabolic drop + rotation + crack decal + debris arcs); mug released into a ballistic arc then a puddle; crown lift -> carry -> place with settle bounce; domino chain + winding small chain + hinged sign flipping up; 240 Hz crown physics sliding off a shaking throne and bouncing on a sphere; whip transition (translateX + blur).
## Added in romanian-box (engine/src/style/money.tsx)
- `Bill` (generic banknote; blank / custom text variants), `CashBrick` (banded bundle), `MoneyBox` (mahogany box, brass rollers + crank: `feed` 0..1 paper in, `out` 0..1 sheet out tilting to camera with `outLabel`, `spin` rollers, `glint`, `cut` x-ray cutaway with hidden `drawer`).
- Patterns in videos/RomanianBox.tsx: bills held up to a lamp (armR/armL IK + FaceGroup), clock spinning backward for a flashback, cash toss parabola caught in "hold" arms, lift box from bench into "box" arms then walk, night->dawn window (sky canvas with sun arc + fading stars), snail gag on bench, taxi receding down a one-point road with dust puffs, hinged sign with bounce.
- `Scene` and `toWorld` are exported from videos/NvidiaV4.tsx for reuse.
## Added in stainless-steel (engine/src/style/steel.tsx)
- `SteelBar` (rust 0..1, shine glow), `Knife` (rust variant), `Rain` (falling streaks in a box), `ScrapHeap` (seeded pile of rusty bars), `Beaker` (liquid + `boil` bubbles), `Grinder` (spinning wheel + spark arcs), `Sparkle` (4-point glint star).
- Patterns in videos/StainlessSteel.tsx: object dipped by an overhead rail carriage (no hand IK needed), micro-world scale shot (tiny character on a material surface, atoms + film + needle scratch + reseal), scrub loop (armR sine + soap bubbles), umbrella walk in rain, failed object thrown through a real doorway onto a heap.
## Added in genesis-crash (engine/src/style/genesis.tsx)
- `Heli` (hovering helicopter facing +x, spinning rotors, hook on a cable; open cockpit: put a Person at local [1.5, 0.5, 1.7] with shadow={false}, the dash hides the legs), `Capsule` (blunt-cone sample return capsule; `heat` glow, `open` lifts the chute lid), `GSwitch` (open-frame g-switch: `w` weight travel, `flip` installs it backwards, `on` LED), `Mesa`, `Sage`, `Rock`, `GhostFoil` (dashed "what should happen" outline, `x` slashes it with a red X), `Dial` (speed dial on a post).
- Patterns in videos/Genesis.tsx: callback ghost outline (shown in S1, crossed out in S10), checklist with ticks driven by a marker hand, blueprint drawn on a flat CanvasPlane with an animated red circle, impact with ballistic debris + expanding dust + crater decals. Desert ground is one flat Box (the tile Floor reads as a grid outdoors).
## Added in stockholm (engine/src/style/stockholm.tsx, videos/Stockholm.tsx)
- Props: VaultDoor (round, hinged, spinning wheel), DepositWall, Phone + Receiver (lift receiver to ear with armL IK [-0.16, 0.84], glue via FaceGroup+hand), Rifle (held across body, non-graphic), Drill (spinning bit + sparks), GasCloud (tear gas puffs, k 0..1), SwedenFlag, Heart (extruded), CaseBoard (cork board, red strings draw 0..1), Stand (witness stand / dock / bench).
- Patterns: phone call travelling as dots to a sign; cross-section two-floor set (drill -> hole -> falling debris -> canister -> gas fill); day/night window cycling for "N days"; mug clink between two puppets; glowing "bond" line ending in a heart handed to another puppet.
- (MitBlackjack) `style/blackjack.tsx`: BJTable (half-moon felt, shoe, chip tray, `frost`), StandCard (upright flying card), Cocktail (holdable, `slosh`), Slot (spinning reels), CountBubble (+1/-1), OddsScale (HOUSE/PLAYER balance, `tip` -1..1), CctvWall (monitor grid, `hi`, `scan`), Chalkboard (lines write on with `k`), Briefcase (`open`, `cash`), Ping (glow ring signal). Drunk walk = normal walk + `tilt: sin` sway. Ear-touch signal = `armR: [0.2, 0.75]` IK.
- Sleep / brain kit (`style/insomnia.tsx`, first used in FatalInsomnia): `Bed` (solid, head at -z) + `LyingMan` (puppet drawn on a plane propped back on a pillow, legs under a flat blanket; `empty` for a made, empty bed), `Nightstand` (solid), `TableLamp` (on 0..1), `VeniceWindow`, `BolognaWindow`, `PillBottle`/`Pill` (holdable), `Vanity` (solid bathroom counter + mirror), `EegCart` (solid, live brainwaves), `FamilyTree` (generations, heads light red via hk[]), `Ledger` (old book, page flip, year), `ScanBox` (lightbox scans circled), `BrainModel` (solid pedestal, thalamus glow + `eat` holes), `Prion`, `Helix` (DNA, red bad rung), `PowerBubble` (thought bubble power button: press/fail), `Zzz`.

## Sarajevo 1914 additions (style/sarajevo.tsx)
- OpenCar: open-top 1910s car; only hood and boot are solid-tagged so seated riders (Person h~1.8 at SEAT.* via carPt, shadow off) sit in the open cabin, legs hidden by the body panel. carPt(p,yaw,local) maps seats/points to world.
- Bomb + Puff (non-graphic blast: flash + smoke balls), RouteMap (route arrow redraw + red cross), Deli shopfront (solid), Pistol (held via FaceGroup+hand), PlumeHat, Memo envelope, Railing + Water (river quay).

## J-Com fat finger additions (style/jcom.tsx)
- TradeDesk (solid) + Screen (framed monitor, any draw fn, 400 px/unit for close-ups) + drawForm (order ticket: SHARES/PRICE boxes, highlight, `bad` red pulse, status line, WARNING popup with OK, CANCEL FAILED bar). Hero stands behind the desk at HP, screen on the desk to his right, so a camera in front sees both (portrait frame: keep camera >= 5.5 units back to fit desk + screen).
- Pattern: numbers jump out of their boxes and swap places in an arc (Sign blocks over a blank form) = "typed in the wrong boxes".
- CertStack (share-certificate stack, banded), GhostCert (dashed, additive: shares that don't exist), Rack (solid server rack, blinking LEDs, `glitch` turns red), Envelope (CANCEL request that bounces off), Crate (solid open crate, empty), YenCoin, RedTower (generic Tokyo lattice tower).
- Pattern: scale reveal (one small stack on a pedestal, then 40 tall stacks rise around it while the camera pulls back).

## Vasa 1628 additions (style/vasa.tsx)
- Ship: 17th-c. warship (hull profile extrude, two rows of open gunports with bronze muzzles, gilded stern, 3 masts, sails 0..1 + billow, Swedish flags). roll>0 heels to +z; pour = water into lower ports; mast<1 = broken masts on seabed. Scale 0.11 = table model.
- On-deck rolling: keep the deck static and rotate the sea/horizon group by -roll; puppets lean with pose.tilt.
- Sea (opaque, hides sunken parts), DeckGun / Crate / Barrel / Mast (solid-tagged), Rowboat, Weed (grows with h), Fish, Letter ("TO THE KING"), Quill, Candle, Flag.

## Zeigarnik additions (style/zeigarnik.tsx, videos/Zeigarnik.tsx)
- puppet.ts `sit` 0..1: hips drop onto a seat at `seatY(h)` = 0.154 h, knees spread; blend 1->0 to stand up. Seated person sits behind a table (camera side +z), chair 0.34 behind them.
- CafeChair is solid-tagged on its backrest only (the sitter overlaps the seat by design). CafeTable (solidRound), Counter, LabDesk solid.
- Props: Plate/Cup, CoffeeMachine (steam), Bubble (thought bubble with any canvas draw, `pop` bursts it) + dishIcon, Blocks (tower with red nagging missing block), Beads, Sketch (draws on), HandBell, Hourglass, Clipboard, ChalkChart (two bars + "2x"), DoorLeaf (glazed door swinging toward +z), WallClock (minutes hand spins), Coin.
- Patterns: plates thrown in arcs from cook to waiter's stack; juggling plates on a circle in a FaceGroup that vanish one by one; bill passed hand to hand via world positions from billboard yaw (R9 in S9).

## Face on Mars additions (style/mars.tsx, videos/FaceOnMars.tsx)
- MarsGlobe (textured planet), MarsGround (desert + craters + rocks), FaceMesa (solid; `shadow` 0..1 low-sun face decals, `ridges` 0..1 worn-rock detail, glow rings per feature), Ring (flat glowing ring that draws on), drawPhoto1976 / drawPhoto1998 (drawn orbital photos, `reveal` scan line), Viking + Surveyor spacecraft (`cam` flash), ScanBeam, LightTable (solid), StripPrinter (solid, photo slides out), WallScreen, Paper + PaperStack (headline newspapers), TV (solid, any canvas show), Armchair (solid back, sit pose), Book (titled cover), Outlet (face-like, `eyes` glow), Cloud (puffs drift into a face with `face`), Telescope (solid), Placard (held via FaceGroup+hand), Fence (solid chain-link).
- Patterns: same set lit two ways (shadow decals on/off) for "it was the lighting"; dashed ghost outline crossed out for "it's gone"; hand-held lamp raised low->overhead driving a shadow parameter.

## Eagle killer additions (style/eagle.tsx, videos/EagleKiller.tsx)
- Sprite (generic yaw-only canvas billboard with any aspect + anchor), Eagle/drawEagle (cartoon bald eagle side view: `flap` -1..1, `fold` wings on back, `legs`, `talon` open, `tilt`, moods calm/fierce/dazed/sleep/shock/weak, `stars`, purple `glow`), Coot/drawCoot (floats with waterline clip, `peck`, `dizzy`, `full` body when carried), Snag (dead-tree perch, solid) + SNAG_PERCH, Cliff (rock wall, solid), Pine (solid), Lake, Hydrilla mat (`bac` glow, `dead` browning), Microscope (`glow`, `slide`), Flask (`glow` toxin bubbles), Dropper bottle (label), SprayBoat (tank label, spray mist), Feather.
- Patterns: dive -> flare -> miss -> wall impact (squash, shake, stars, feathers) with no gore; carry = second sprite hung under the talons; food chain = three pedestals with a poison orb hopping up; microscope view = full-frame canvas with pan + highlight ring; death shown as an empty perch.

## Yellow-Yellow additions (style/bear.tsx, videos/YellowYellow.tsx)
- `Bear` sprite (yaw-only): walk/speed, sit, rear (stand up), head (nose down), mouth (shows one tooth), chew, paw target + pawK, moods calm/shy/happy/focus/puzzled/angry/sleepy, `tags` (two yellow ear tags), `grizzly` variant (brown + hump). Animals are not Persons: eyeball stills vs solids.
- `tooth(bp, h, head)` helper in YellowYellow.tsx puts a prop exactly under the bear's tooth for macro shots.
- `Canister` (solid): lid turn, press/press2 latches, latches 1|2, open (lid lifts off), tip (lying on side), empty/food. Tipped canisters' solid footprint is in local frame: keep people >=1.4 away.
- `Food`, `Wrapper`, `Tent`, `Bush`, `Boulder`, `Log`, `Campfire`, `Kiosk` (trailhead board, draw()), `PawPrint`, `Fence` (chain-link pen). Tent/Boulder/Log/Campfire/Kiosk/Fence are solid-tagged.

## Stratton additions (style/stratton.tsx, videos/Stratton.tsx)
- Puppet Look: `goggle` (brass inverting lens tube over right eye, blanked left eye, strap), `blind` (blindfold), `mustache` (color).
- Upside-down / POV world: give camera Keys `roll: Math.PI` (and animate roll back to 2π for "turns upright"). Avoid face-camera bubbles in rolled shots.
- `StudyDoor` (opens AWAY from camera, brass knob; reach knob then open), `SkyWindow` (time-of-day sky d + sun arc), `WritingDesk` (solid), `Bookcase` (solid), `OilLamp`, `Inkwell`, `Paper`, `Teacup`, `Goggle` (3D held prop).
- Bubble drawings: `drawHands` (hands from the top), `drawTouch` (glow on one hand, red ?), `drawHouse` (rotating picture + green tick).

## Fake wine additions (style/wine.tsx, videos/FakeWine.tsx)
- `Bottle` (label name/year, red circle `mark`, red X `cross`, noLabel/cork for fakes), `drawLabel`, `WineGlass`, `Gavel`, `Paddle`, `Jug`, `Funnel`, `Printer` (label slides out).
- Solid: `DisplayTable` (draped), `Rostrum` (LOT card), `Barrel`, `WorkTable`, `JudgeBench`, `House`. Also `Bars` (prison bars drop), `Palm`.
- Chalkboard text does not shrink: keep each line short (~16 chars on a 3.4-wide board) or it clips.
- (Scotchgard, style/scotch.tsx) TennisShoe (wet sheen), Bead + beadPos (drop falls, beads, rolls off an edge, falls), Duck, Sink island (solid, SINK_SPOUT), Splash/Burst (shattered beaker + latex puddle), RubberRing, Jet (toy jet on stand), FuelDrum (solid), SprayCan (labelled, spray puff), CanShelf (solid store shelf), Swatch (fabric with soak stain). Note: toon Ball adds a fixed 0.07 outline, so tiny balls need ink ~0.18*r or they turn into black rings.
- (Alkemade) style/alkemade.tsx: Lancaster bomber (glass turret, turretYaw, fire), toon Flame/Smoke, Glass dome, ChutePack (burnt), Harness, NightSky, Moon, Puff clouds, SnowPine (solid trunk, bendable boughs), SnowField/SnowRim, IronDesk (solid). videos/Alkemade.tsx `Spin` = person rotated in the picture plane around its middle (tumbling, lying) with world-space p so solid_check stays right. Puppet mood "out" = eyes shut (knocked out).
- (Didius) style/roman.tsx: Column, Dais (solid), RomanThrone (not solid, RTHRONE_SEAT for sit pose), Laurel wreath, CampWall with crenellations (solid, walk on top), Ladder, CoinBag, Chest of gold, senate Bench, Brazier with fire, Drape banner. Puppet Look `crest` (Roman helmet crest, use with hat) and `laurel` (leaf wreath). videos/Didius.tsx: climb-a-ladder pose (alternating IK hands), thrown-bag arcs caught by guards, flash-cut to empty throne + falling wreath (non-graphic death).
