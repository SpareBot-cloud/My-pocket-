# Graph Report - My-pocket-  (2026-12-06)

## Corpus Check
- 62 files · ~41,146 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 385 nodes · 1261 edges · 30 communities (12 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `29848551`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NvidiaV4.tsx
- sys
- kit.tsx
- package.json
- NvidiaDemo.tsx
- Main.tsx
- compilerOptions
- RomanianBox.tsx
- MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)
- Ponytail
- ACTION LIBRARY (what exists; extend and log new entries)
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

## God Nodes (most connected - your core abstractions)
1. `Box()` - 53 edges
2. `S1()` - 40 edges
3. `Cyl()` - 37 edges
4. `lerp()` - 34 edges
5. `CanvasPlane()` - 33 edges
6. `S4()` - 29 edges
7. `seg()` - 29 edges
8. `S1()` - 28 edges
9. `Person()` - 28 edges
10. `S3()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Added in romanian-box (engine/src/style/money.tsx)` --references--> `toWorld()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/videos/NvidiaV4.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx

## Import Cycles
- None detected.

## Communities (30 total, 18 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.09
Nodes (70): Arrow3D(), Barrier(), Bench(), Bin(), Building(), Cam(), camAt(), v() (+62 more)

### Community 1 - "sys"
Cohesion: 0.08
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "kit.tsx"
Cohesion: 0.12
Nodes (19): react, @react-three/fiber, three, mix3(), Room(), V3, Arms, drawPuppet() (+11 more)

### Community 3 - "package.json"
Cohesion: 0.06
Nodes (37): @fontsource/inter, lucide-react, react-dom, @remotion/cli, @remotion/layout-utils, @remotion/media-utils, @remotion/paths, @remotion/three (+29 more)

### Community 4 - "NvidiaDemo.tsx"
Cohesion: 0.15
Nodes (57): analyst, Captions(), ceo, crowdLooks, Ctx, CUTS, G, groups (+49 more)

### Community 5 - "Main.tsx"
Cohesion: 0.12
Nodes (25): ceoPos(), Inner(), stairPos(), Ctx, FPS, G, groups, hero (+17 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "RomanianBox.tsx"
Cohesion: 0.09
Nodes (28): remotion, Captions(), Root(), Key, Grade(), CashBrick(), NvidiaV4(), Scene() (+20 more)

### Community 8 - "MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)"
Cohesion: 0.20
Nodes (9): 0. FIRST MESSAGE BEHAVIOUR (do this immediately, no questions first), 1. LOCKED SPEC, 2. WHAT "TOP TIER" MEANS HERE (non-negotiable quality), 3. CREATIVE FREEDOM (anti-template), 4. WHAT EXISTS (reuse, do not rewrite), 5. PUPPET / ENGINE FACTS LEARNED (avoid these bugs), 6. PIPELINE PER VIDEO, 7. HONEST LIMITS (state them, never over-promise) (+1 more)

### Community 9 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 10 - "ACTION LIBRARY (what exists; extend and log new entries)"
Cohesion: 0.25
Nodes (7): toWorld(), yawTo(), ACTION LIBRARY (what exists; extend and log new entries), Added in romanian-box (engine/src/style/money.tsx), Implemented in engine/src/style/puppet.ts, Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt), To build the first time they are needed (recipe)

### Community 27 - "ENV-REPORT.md"
Cohesion: 0.33
Nodes (5): Chromium, GPU, Network (HTTP status; 000 = blocked/unreachable), Python libs, Tools

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `kit.tsx` to `NvidiaV4.tsx`, `package.json`, `NvidiaDemo.tsx`, `Main.tsx`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.09311424100156494 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `RomanianBox.tsx` to `NvidiaV4.tsx`, `kit.tsx`, `package.json`, `NvidiaDemo.tsx`, `Main.tsx`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07922705314009662 - nodes in this community are weakly interconnected._
- **Should `kit.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.12307692307692308 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.05813953488372093 - nodes in this community are weakly interconnected._
- **Should `Main.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.1164021164021164 - nodes in this community are weakly interconnected._