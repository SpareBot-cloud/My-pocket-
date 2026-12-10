# Graph Report - My-pocket-  (2026-12-10)

## Corpus Check
- 108 files · ~99,328 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 747 nodes · 3381 edges · 48 communities (23 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 103 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9d99f4bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NvidiaDemo.tsx
- sys
- Person
- package.json
- MitBlackjack.tsx
- StainlessSteel.tsx
- compilerOptions
- Genesis.tsx
- MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)
- Ponytail
- stainless-steel/_ledger.md
- bench_render.sh
- README.md
- setup.sh
- _ledger.md
- CLAUDE.md
- CREATIVE-FREEDOM.md
- LEDGER.template.md
- QUALITY-CHECKLIST.md
- RULES.md
- STYLE-RULES-v2.md
- STYLE-SPEC.md
- START-HERE.md
- bootstrap_remotion.sh
- env_report.sh
- forensics.sh
- ENV-REPORT.md
- CLAUDE.md
- romanian-box/_ledger.md
- ACTION LIBRARY (what exists; extend and log new entries)
- genesis-crash/_ledger.md
- lerp
- Sarajevo.tsx
- FatalInsomnia.tsx
- NvidiaV4.tsx
- RomanianBox.tsx
- stockholm-syndrome/_ledger.md
- mit-blackjack/_ledger.md
- Main.tsx
- solid_check.sh
- camAt
- S3
- fatal-insomnia/_ledger.md
- Root.tsx
- puppet.ts
- S4
- sarajevo/_ledger.md

## God Nodes (most connected - your core abstractions)
1. `Box()` - 152 edges
2. `seg()` - 108 edges
3. `Cyl()` - 105 edges
4. `Cam()` - 96 edges
5. `Person()` - 91 edges
6. `Glow()` - 90 edges
7. `lerp()` - 88 edges
8. `Ball()` - 82 edges
9. `Floor()` - 68 edges
10. `CanvasPlane()` - 67 edges

## Surprising Connections (you probably didn't know these)
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in stockholm (engine/src/style/stockholm.tsx, videos/Stockholm.tsx)` --references--> `FamilyTree()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/insomnia.tsx
- `Added in stockholm (engine/src/style/stockholm.tsx, videos/Stockholm.tsx)` --references--> `ScanBox()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/insomnia.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (48 total, 25 thin omitted)

### Community 0 - "NvidiaDemo.tsx"
Cohesion: 0.13
Nodes (19): analyst, Captions(), ceo, crowdLooks, Ctx, CUTS, G, groups (+11 more)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "Person"
Cohesion: 0.10
Nodes (120): S1(), S2(), S3(), S4(), S5(), Demo(), Cam(), FaceGroup() (+112 more)

### Community 3 - "package.json"
Cohesion: 0.05
Nodes (41): @fontsource/inter, lucide-react, react-dom, @remotion/cli, @remotion/layout-utils, @remotion/media-utils, @remotion/paths, @remotion/three (+33 more)

### Community 4 - "MitBlackjack.tsx"
Cohesion: 0.10
Nodes (39): BJTable(), Cocktail(), Card(), ChipStack(), Curtain(), big, CARDS, COUNT (+31 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.08
Nodes (23): Calendar(), Ctx, cutA, cutB, CUTS, harry, io, K1 (+15 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "Genesis.tsx"
Cohesion: 0.09
Nodes (34): Key, Capsule(), GhostFoil(), Heli(), add(), Ctx, CUTS, Desert() (+26 more)

### Community 8 - "MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)"
Cohesion: 0.20
Nodes (9): 0. FIRST MESSAGE BEHAVIOUR (do this immediately, no questions first), 1. LOCKED SPEC, 2. WHAT "TOP TIER" MEANS HERE (non-negotiable quality), 3. CREATIVE FREEDOM (anti-template), 4. WHAT EXISTS (reuse, do not rewrite), 5. PUPPET / ENGINE FACTS LEARNED (avoid these bugs), 6. PIPELINE PER VIDEO, 7. HONEST LIMITS (state them, never over-promise) (+1 more)

### Community 9 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 27 - "ENV-REPORT.md"
Cohesion: 0.33
Nodes (5): Chromium, GPU, Network (HTTP status; 000 = blocked/unreachable), Python libs, Tools

### Community 30 - "ACTION LIBRARY (what exists; extend and log new entries)"
Cohesion: 0.18
Nodes (10): toWorld(), yawTo(), ACTION LIBRARY (what exists; extend and log new entries), Added in genesis-crash (engine/src/style/genesis.tsx), Added in romanian-box (engine/src/style/money.tsx), Added in stainless-steel (engine/src/style/steel.tsx), Implemented in engine/src/style/puppet.ts, Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt) (+2 more)

### Community 32 - "lerp"
Cohesion: 0.17
Nodes (18): ceoPos(), Inner(), Ping(), FamilyTree(), ScanBox(), CamSet(), ChartScreen(), clamp() (+10 more)

### Community 33 - "Sarajevo.tsx"
Cohesion: 0.08
Nodes (55): Domino(), SpotCone(), carPt(), SEAT, Water(), C0, carAt(), crowd (+47 more)

### Community 34 - "FatalInsomnia.tsx"
Cohesion: 0.05
Nodes (113): react, @react-three/fiber, three, Briefcase(), CctvWall(), Chalkboard(), CountBubble(), OddsScale() (+105 more)

### Community 35 - "NvidiaV4.tsx"
Cohesion: 0.10
Nodes (24): Globe(), analyst, ceo, crowd, crownSim(), Ctx, CUTS, DIR (+16 more)

### Community 36 - "RomanianBox.tsx"
Cohesion: 0.09
Nodes (43): Barrier(), Bench(), Bin(), Building(), Hydrant(), Stars(), StreetLamp(), StreetSign() (+35 more)

### Community 39 - "Main.tsx"
Cohesion: 0.16
Nodes (11): Captions(), Ctx, FPS, G, groups, hero, LEAD, Main() (+3 more)

### Community 41 - "camAt"
Cohesion: 0.50
Nodes (4): camAt(), v(), cr(), smooth()

### Community 42 - "S3"
Cohesion: 0.40
Nodes (6): bigAng(), bigStart(), S3(), smallAng(), smallP(), smallYaw()

### Community 44 - "Root.tsx"
Cohesion: 0.60
Nodes (3): remotion, Root(), SJ_FRAMES

### Community 45 - "puppet.ts"
Cohesion: 0.40
Nodes (3): Arms, INK, Look

### Community 46 - "S4"
Cohesion: 0.50
Nodes (5): R(), Rain(), ScrapHeap(), mixK(), S4()

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Box()` connect `FatalInsomnia.tsx` to `NvidiaDemo.tsx`, `Sarajevo.tsx`, `Person`, `NvidiaV4.tsx`, `MitBlackjack.tsx`, `RomanianBox.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`, `S3`, `S4`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._
- **Why does `react` connect `FatalInsomnia.tsx` to `NvidiaDemo.tsx`, `Sarajevo.tsx`, `Person`, `package.json`, `MitBlackjack.tsx`, `NvidiaV4.tsx`, `RomanianBox.tsx`, `Genesis.tsx`, `Main.tsx`, `StainlessSteel.tsx`, `Root.tsx`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `Root.tsx` to `NvidiaDemo.tsx`, `Sarajevo.tsx`, `FatalInsomnia.tsx`, `package.json`, `MitBlackjack.tsx`, `NvidiaV4.tsx`, `RomanianBox.tsx`, `Genesis.tsx`, `Main.tsx`, `StainlessSteel.tsx`, `Person`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `Person` be split into smaller, more focused modules?**
  _Cohesion score 0.10329201652672264 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.052244897959183675 - nodes in this community are weakly interconnected._