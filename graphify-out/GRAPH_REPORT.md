# Graph Report - My-pocket-  (2026-12-06)

## Corpus Check
- 67 files · ~43,029 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 389 nodes · 1267 edges · 31 communities (13 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5dec44e2`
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
- stills.mjs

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

## Communities (31 total, 18 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.10
Nodes (72): Arrow3D(), Barrier(), Bench(), Bin(), Building(), Cam(), camAt(), v() (+64 more)

### Community 1 - "sys"
Cohesion: 0.08
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "kit.tsx"
Cohesion: 0.10
Nodes (20): @react-three/fiber, @react-three/fiber@^8.17.10, Calendar(), mix3(), Room(), Stairs(), V3, Arms (+12 more)

### Community 3 - "package.json"
Cohesion: 0.08
Nodes (36): @fontsource/inter, lucide-react, react, react-dom, remotion, @remotion/cli, @remotion/layout-utils, @remotion/media-utils (+28 more)

### Community 4 - "NvidiaDemo.tsx"
Cohesion: 0.14
Nodes (58): analyst, Captions(), ceo, ceoPos(), crowdLooks, Ctx, CUTS, G (+50 more)

### Community 5 - "Main.tsx"
Cohesion: 0.12
Nodes (21): Inner(), Ctx, FPS, G, groups, hero, Inner(), LEAD (+13 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "RomanianBox.tsx"
Cohesion: 0.08
Nodes (28): Captions(), Key, Mug(), Grade(), NvidiaV4(), Scene(), buyer, Ctx (+20 more)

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

### Community 30 - "stills.mjs"
Cohesion: 0.20
Nodes (4): cands, found, [eng, id, out, scale, list], gl

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `package.json` to `NvidiaV4.tsx`, `kit.tsx`, `NvidiaDemo.tsx`, `Main.tsx`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.09945945945945946 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `package.json` to `NvidiaV4.tsx`, `kit.tsx`, `NvidiaDemo.tsx`, `Main.tsx`, `RomanianBox.tsx`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07922705314009662 - nodes in this community are weakly interconnected._
- **Why does `@remotion/cli` connect `package.json` to `stills.mjs`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `kit.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.10461538461538461 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.07692307692307693 - nodes in this community are weakly interconnected._