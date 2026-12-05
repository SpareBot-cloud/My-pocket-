#!/usr/bin/env python3
"""check_story.py <script.txt | -> : is this story already animated for the channel?
Compares the new script with every entry in stories.json (word-sequence similarity + shared keywords + shared rare names).
Exit 0 = new story, exit 3 = possible duplicate (prints the match)."""
import sys, json, re, os, difflib
here = os.path.dirname(os.path.abspath(__file__))
txt = sys.stdin.read() if sys.argv[1] == '-' else open(sys.argv[1]).read()
norm = lambda s: re.findall(r"[a-z0-9']+", s.lower())
caps = lambda s: {w.lower() for w in re.findall(r"\b[A-Z][a-zA-Z]{2,}\b", s)} - {"the", "then", "but", "and", "his", "her", "this", "that", "when", "there", "they", "she", "aboard", "nobody", "some", "every"}
new_w, new_c, low = norm(txt), caps(txt), txt.lower()
hits = []
for s in json.load(open(os.path.join(here, 'stories.json'))):
    sim = difflib.SequenceMatcher(None, new_w, norm(s['script'])).ratio()
    kw = [k for k in s['keywords'] if k in low]
    names = new_c & caps(s['script'])
    score = max(sim, min(1, len(kw) * 0.25 + len(names) * 0.08))
    if sim > 0.35 or len(kw) >= 2 or len(names) >= 4: hits.append((score, sim, kw, sorted(names), s))
if not hits: print('NEW STORY: no match in', len(json.load(open(os.path.join(here, 'stories.json')))), 'animated stories'); sys.exit(0)
for score, sim, kw, names, s in sorted(hits, key=lambda h: h[0], reverse=True):
    print(f"POSSIBLE DUPLICATE of '{s['title']}' (animated {s['animated']}): text similarity {sim:.0%}, keywords {kw}, shared names {names}")
sys.exit(3)
