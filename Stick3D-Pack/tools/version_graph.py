#!/usr/bin/env python3
"""Build the style-versions page from rules/versions.json, with Graphify drawing the version graph.

1. cd engine && npx remotion still VersionSheet /tmp/sheet.png --scale=1.5
2. python3 tools/version_graph.py <out_dir> /tmp/sheet.png
Writes <out_dir>/index.html, one picture per version, graph.json and graph.html (Graphify).
The tiles in VersionSheet.tsx must be in the same order as versions.json.
"""
import html
import json
import sys
from pathlib import Path

from graphify.build import build_from_json
from graphify.export import to_html, to_json
from PIL import Image

SRC = "rules/versions.json"
versions = json.loads((Path(__file__).resolve().parent.parent / SRC).read_text())["versions"]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)

# the graph itself (Graphify)
nodes = [{"id": v["id"], "label": v["id"], "file_type": "concept", "source_file": SRC} for v in versions]
edges = [{"source": v["from"], "target": v["id"], "relation": v["change"], "confidence": "EXTRACTED", "source_file": SRC}
         for v in versions if "from" in v]
graph = build_from_json({"nodes": nodes, "edges": edges}, directed=True)
families = {f - 1: [v["id"] for v in versions if v["family"] == f] for f in sorted({v["family"] for v in versions})}
labels = {f: f"Version {f + 1} family" for f in families}
to_json(graph, families, str(out / "graph.json"), force=True, community_labels=labels)
to_html(graph, families, str(out / "graph.html"), community_labels=labels)
page = (out / "graph.html").read_text()
(out / "graph.html").write_text(page.replace("</head>", "<style>@media (max-width:700px){#sidebar{display:none}}</style></head>", 1))

# one picture per version, cut from the VersionSheet still (3 tiles per row)
sheet = Image.open(sys.argv[2]).convert("RGB")
tw = sheet.width // 3
th = tw * 16 // 9
pics = {}
for i, v in enumerate(versions):
    x, y = (i % 3) * tw, (i // 3) * th
    pics[v["id"]] = f'{v["id"].lower().replace(".", "-")}.jpg'
    sheet.crop((x + tw // 9, y + th * 17 // 96, x + tw * 8 // 9, y + th * 63 // 64)).save(out / pics[v["id"]], quality=90)

e = html.escape
cols = []
for f in families:
    cards = []
    for v in (v for v in versions if v["family"] == f + 1):
        parent = next((p for p in versions if p["id"] == v.get("from")), None)
        if parent:
            where = f'from {e(parent["id"])}: ' if parent["family"] != v["family"] else ""
            cards.append(f'<div class="step">&darr;<span>{where}{e(v["change"])}</span></div>')
        tag = '<em>latest</em>' if v.get("latest") else ""
        cards.append(f'<figure class="{"latest" if v.get("latest") else ""}"><img src="{pics[v["id"]]}" alt="{e(v["id"])} character">'
                     f'<figcaption><b>{e(v["id"])}</b>{tag}<small>{e(v["short"])}</small></figcaption></figure>')
    cols.append(f'<section><h2>Version {f + 1}</h2>{"".join(cards)}</section>')
details = "".join(f'<dt>{e(v["id"])} <small>{e(v["date"])}</small></dt><dd>{e(v["what"])}</dd>' for v in versions)
latest = " or ".join(v["id"] for v in versions if v.get("latest"))

(out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Style versions</title>
<meta name="claude:search" content="A diagram of every character style version, with a picture of each and what changed between them. Read top to bottom in two columns. Includes an interactive Graphify map of the same versions.">
<style>
:root{{--bg:#f3eee3;--fg:#1c1a17;--soft:#6a6256;--card:#fbf8f1;--line:#d8d0c0;--gold:#d99a12}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161412;--fg:#f1ece3;--soft:#b3aa9c;--card:#fbf8f1;--line:#3b362f;--gold:#f0b22a}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.45 system-ui,sans-serif}}
main{{max-width:560px;margin:0 auto;padding:20px 12px 40px}}h1{{font-size:24px;margin:0 0 6px}}p{{color:var(--soft);margin:0 0 16px}}
h2{{font-size:18px;margin:8px 0;text-align:center}}.cols{{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}}
figure{{margin:0;background:var(--card);border:2px solid var(--line);border-radius:14px;overflow:hidden;color:#1c1a17;text-align:center}}
figure.latest{{border:4px solid var(--gold)}}img{{display:block;width:100%;height:auto}}figcaption{{padding:4px 6px 10px}}
figcaption b{{font-size:22px}}figcaption em{{font-style:normal;font-size:12px;font-weight:700;background:var(--gold);color:#1c1a17;border-radius:9px;padding:2px 8px;margin-left:6px;vertical-align:4px}}
small{{display:block;color:#6a6256;font-size:13px}}.step{{text-align:center;font-size:22px;padding:4px 0;color:var(--soft)}}
.step span{{display:block;font-size:13px;line-height:1.3}}dt{{font-weight:800;margin-top:14px}}dt small{{display:inline;font-weight:400;color:var(--soft)}}dd{{margin:2px 0 0;color:var(--soft)}}
iframe{{width:100%;height:420px;border:1px solid var(--line);border-radius:14px;background:#0f0f1a}}
</style></head><body><main>
<h1>Style versions</h1>
<p>When you send a script, I ask you to pick a latest one: {e(latest)}.</p>
<div class="cols">{"".join(cols)}</div>
<h2 style="text-align:left;margin-top:28px">What each one is</h2>
<dl>{details}</dl>
<h2 style="text-align:left;margin-top:28px">Graphify map</h2>
<p>Drag the circles to move them. Pinch to zoom.</p>
<iframe src="graph.html" title="Graphify map of the style versions"></iframe>
</main></body></html>
""")
