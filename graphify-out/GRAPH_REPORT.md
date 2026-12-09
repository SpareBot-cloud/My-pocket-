# Graph Report - My-pocket-  (2026-12-09)

## Corpus Check
- 94 files · ~80,974 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 602 nodes · 2631 edges · 39 communities (17 shown, 22 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 59 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7554f198`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NvidiaV4.tsx
- sys
- NvidiaDemo.tsx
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
- Box
- Person
- Main.tsx
- RomanianBox.tsx
- Root.tsx
- stockholm-syndrome/_ledger.md
- mit-blackjack/_ledger.md

## God Nodes (most connected - your core abstractions)
1. `Box()` - 117 edges
2. `Cyl()` - 84 edges
3. `seg()` - 79 edges
4. `lerp()` - 71 edges
5. `Person()` - 71 edges
6. `Glow()` - 70 edges
7. `Cam()` - 68 edges
8. `Ball()` - 62 edges
9. `Floor()` - 55 edges
10. `CanvasPlane()` - 53 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (39 total, 22 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.09
Nodes (28): clamp(), analyst, arrowR(), arrowY(), bigAng(), bigStart(), ceo, crowd (+20 more)

### Community 1 - "sys"
Cohesion: 0.07
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "NvidiaDemo.tsx"
Cohesion: 0.07
Nodes (61): react, @react-three/fiber, three, analyst, Captions(), ceo, ceoPos(), crowdLooks (+53 more)

### Community 3 - "package.json"
Cohesion: 0.06
Nodes (37): @fontsource/inter, lucide-react, react-dom, @remotion/cli, @remotion/layout-utils, @remotion/media-utils, @remotion/paths, @remotion/three (+29 more)

### Community 4 - "MitBlackjack.tsx"
Cohesion: 0.11
Nodes (67): BJTable(), Briefcase(), Cocktail(), Ping(), Cam(), Card(), ChipStack(), Curtain() (+59 more)

### Community 5 - "StainlessSteel.tsx"
Cohesion: 0.10
Nodes (33): R(), Rain(), ScrapHeap(), Sparkle(), SteelBar(), add(), Ctx, cutA (+25 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "Genesis.tsx"
Cohesion: 0.09
Nodes (39): Arrow3D(), Key, Capsule(), Dial(), GhostFoil(), GSwitch(), Heli(), Mesa() (+31 more)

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
Nodes (10): toWorld(), yawTo(), ACTION LIBRARY (what exists; extend and log new entries), Added in genesis-crash (engine/src/style/genesis.tsx), Added in romanian-box (engine/src/style/money.tsx), Added in stainless-steel (engine/src/style/steel.tsx), Added in stockholm (engine/src/style/stockholm.tsx, videos/Stockholm.tsx), Implemented in engine/src/style/puppet.ts (+2 more)

### Community 32 - "Box"
Cohesion: 0.07
Nodes (79): OddsScale(), Slot(), Barrier(), Bench(), Bin(), Building(), camAt(), v() (+71 more)

### Community 33 - "Person"
Cohesion: 0.22
Nodes (44): Demo(), FaceGroup(), hand(), HangLamp(), Mug(), Clock(), Desk(), Lights() (+36 more)

### Community 34 - "Main.tsx"
Cohesion: 0.16
Nodes (12): Captions(), Ctx, FPS, G, groups, hero, Inner(), LEAD (+4 more)

### Community 35 - "RomanianBox.tsx"
Cohesion: 0.09
Nodes (20): buyer, Ctx, CUTS, extras, io, K1, K2, K3 (+12 more)

### Community 36 - "Root.tsx"
Cohesion: 0.29
Nodes (8): remotion, Root(), Grade(), Inner(), NvidiaV4(), Scene(), RomanianBox(), warp()

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `NvidiaDemo.tsx` to `Box`, `NvidiaV4.tsx`, `Main.tsx`, `package.json`, `Root.tsx`, `StainlessSteel.tsx`, `MitBlackjack.tsx`, `Genesis.tsx`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08620689655172414 - nodes in this community are weakly interconnected._
- **Why does `Box()` connect `Box` to `NvidiaV4.tsx`, `Person`, `NvidiaDemo.tsx`, `RomanianBox.tsx`, `MitBlackjack.tsx`, `StainlessSteel.tsx`, `Genesis.tsx`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `Root.tsx` to `NvidiaV4.tsx`, `Box`, `NvidiaDemo.tsx`, `package.json`, `Main.tsx`, `MitBlackjack.tsx`, `RomanianBox.tsx`, `Genesis.tsx`, `StainlessSteel.tsx`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07404426559356136 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05813953488372093 - nodes in this community are weakly interconnected._