# Graph Report - My-pocket-  (2026-12-06)

## Corpus Check
- 53 files · ~32,314 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 1 file(s) not represented in the graph (top: (none) 1)

## Summary
- 336 nodes · 930 edges · 27 communities (11 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d3ccbbaf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- NvidiaV4.tsx
- sys
- NvidiaDemo.tsx
- package.json
- S1
- Main.tsx
- compilerOptions
- stills.mjs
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

## God Nodes (most connected - your core abstractions)
1. `S1()` - 40 edges
2. `Box()` - 38 edges
3. `CanvasPlane()` - 29 edges
4. `S4()` - 29 edges
5. `S1()` - 28 edges
6. `S2()` - 27 edges
7. `Cyl()` - 27 edges
8. `lerp()` - 26 edges
9. `S2()` - 25 edges
10. `S3()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `camAt()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `Cam()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `FaceGroup()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Added in nvidia-v4 (engine/src/style/extra.tsx + puppet.ts)` --references--> `hand()`  [INFERRED]
  Stick3D-Pack/rules/ACTION-LIBRARY.md → Stick3D-Pack/engine/src/style/extra.tsx
- `Inner()` --calls--> `clamp()`  [EXTRACTED]
  Stick3D-Pack/engine/src/Main.tsx → Stick3D-Pack/engine/src/style/kit.tsx

## Import Cycles
- None detected.

## Communities (27 total, 16 thin omitted)

### Community 0 - "NvidiaV4.tsx"
Cohesion: 0.07
Nodes (66): ceoPos(), Arrow3D(), Barrier(), Bench(), Bin(), v(), Card(), ChipStack() (+58 more)

### Community 1 - "sys"
Cohesion: 0.08
Nodes (5): note(), save(), t(), circle_logo(), square_crop()

### Community 2 - "NvidiaDemo.tsx"
Cohesion: 0.09
Nodes (37): analyst, Captions(), ceo, crowdLooks, Ctx, CUTS, G, groups (+29 more)

### Community 3 - "package.json"
Cohesion: 0.07
Nodes (36): @fontsource/inter, lucide-react, react-dom, @react-three/fiber, remotion, @remotion/cli, @remotion/layout-utils, @remotion/media-utils (+28 more)

### Community 4 - "S1"
Cohesion: 0.20
Nodes (36): S1(), S2(), S4(), S5(), Building(), Cam(), camAt(), FaceGroup() (+28 more)

### Community 5 - "Main.tsx"
Cohesion: 0.11
Nodes (24): react, three, Captions(), Ctx, Demo(), FPS, G, groups (+16 more)

### Community 6 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowJs, esModuleInterop, jsx, module, moduleResolution, noEmit, resolveJsonModule (+4 more)

### Community 7 - "stills.mjs"
Cohesion: 0.20
Nodes (4): cands, found, [eng, id, out, scale, list], gl

### Community 8 - "MASTER PROMPT — "Stick-in-3D" video factory (9:16, locked)"
Cohesion: 0.20
Nodes (9): 0. FIRST MESSAGE BEHAVIOUR (do this immediately, no questions first), 1. LOCKED SPEC, 2. WHAT "TOP TIER" MEANS HERE (non-negotiable quality), 3. CREATIVE FREEDOM (anti-template), 4. WHAT EXISTS (reuse, do not rewrite), 5. PUPPET / ENGINE FACTS LEARNED (avoid these bugs), 6. PIPELINE PER VIDEO, 7. HONEST LIMITS (state them, never over-promise) (+1 more)

### Community 9 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 10 - "ACTION LIBRARY (what exists; extend and log new entries)"
Cohesion: 0.40
Nodes (4): ACTION LIBRARY (what exists; extend and log new entries), Implemented in engine/src/style/puppet.ts, Implemented patterns in examples/NvidiaDemo.tsx (copy, then adapt), To build the first time they are needed (recipe)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `Main.tsx` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `package.json`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `NvidiaV4.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.06540825285338016 - nodes in this community are weakly interconnected._
- **Why does `@remotion/cli` connect `package.json` to `stills.mjs`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.07922705314009662 - nodes in this community are weakly interconnected._
- **Why does `remotion` connect `package.json` to `NvidiaV4.tsx`, `NvidiaDemo.tsx`, `Main.tsx`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `NvidiaDemo.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.09191583610188261 - nodes in this community are weakly interconnected._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.07422402159244265 - nodes in this community are weakly interconnected._