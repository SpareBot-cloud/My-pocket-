# Blender reel demo (opt-in experiment)
Free route: `uv venv -p 3.13 v && uv pip install bpy==5.3.1`, then
`v/bin/python -I rome.py OUT_DIR 0 299 66 16` (frames, resolution %, Cycles samples; re-run resumes, existing frames are skipped).
Text: `npx remotion render ReelText text.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --scale=1.5`, then ffmpeg overlay on the upscaled frames.
Measured: ~16 s/frame at 713x1267, 16 samples, 4 CPU cores (300 frames = ~80 min).
