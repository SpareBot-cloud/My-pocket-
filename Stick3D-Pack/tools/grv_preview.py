#!/usr/bin/env python3
"""usage: grv_preview.py <rendered jpg> <out jpg> <shot>   apply the same film grade the video gets (grv_post.py) to one picture"""
import sys, os, shutil, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import grv_post as P
src, out, shot = sys.argv[1:4]; look = P.PLAN[shot][3]
with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as g:
    os.symlink(os.path.abspath(src), f"{d}/p.jpg"); P.fx((d, g, ["p.jpg"], look)); shutil.copy(f"{g}/p.jpg", out)
