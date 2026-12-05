# Project: Once Animated (YouTube Shorts, stick figures in a 3D toon world)
Standing rules from the user — apply on every video:
1. **Duplicate check first.** When the user sends a script, run `python3 once-animated/check_story.py <script.txt>` (and read `once-animated/STORIES.md`). If it matches an animated story, TELL THE USER before building anything, so a story is never posted twice.
2. **Engine:** use `once-animated/pack/` (latest pack, already has the locked proportions). If the user attaches an older pack zip, still use the puppet/style/tools from `once-animated/pack/` (copy them over the zip). Follow `once-animated/pack/MASTER-PROMPT.md` (run setup, read the rules, no technical questions, reply in the user's language).
3. **Character proportions are locked:** see `once-animated/CHARACTER-PROPORTIONS.md`. Never go back to the big-head look.
4. **Always make a thumbnail** (1080x1920) from the rendered video: render a caption-free still (`--props '{"nocap":true}' --scale=1.5`) of the funniest/most dramatic frame, then `python3 pack/tools/thumbnail.py frame.png thumb.jpg "HOOK LINE" "TITLE"`.
5. **Deliver only the final MP4 + thumbnail** to the user. Do NOT send the pack zip.
6. **After delivery:** add the story to `once-animated/stories.json` + `STORIES.md`, save script/words/sfx/ledger/thumbnail in `once-animated/videos/<id>/`, copy updated engine sources into `once-animated/pack/`, commit and push.
