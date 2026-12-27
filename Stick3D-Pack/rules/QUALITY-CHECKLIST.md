# QUALITY CHECKLIST (run on stills before showing; fix and re-check)
Physics: [ ] every character's feet touch a surface, shadow present [ ] no foot sliding (walk phase = distance) [ ] jumps/throws follow arcs with anticipation/landing squash [ ] nothing passes through walls/props [ ] tables/desks are solid: `bash tools/solid_check.sh <Comp>` prints SOLID CHECK OK [ ] doors open away, hand reaches handle first [ ] carried objects stay attached to hands
Continuity: [ ] no teleport/morph/pop-in without cause [ ] exits/entries via openings [ ] the same character looks the same across scenes
Camera: [ ] no unwanted shake [ ] subject framed in the upper 65% (captions own the lower third) [ ] no clipping into props/lens [ ] each move has a reason
Environment: [ ] 15-20 props, textures, depth layers, light [ ] colour world differs from the previous scene
Captions/sync: [ ] 1-2 words, readable, correct text [ ] key visual on its spoken word frame [ ] length = audio
Sound: [ ] SFX sparse and quiet, voice dominant, no SFX on every word
Thumbnail: [ ] all text inside the safe area (y 240-1500 of 1920; channel grid crops the edges, owner rule 2026-12-15)
Thumbnail: [ ] proofread EVERY word on the thumbnail (and any on-screen sign/board text) for typing mistakes before delivering (owner rule, 2026-12-10)
Final: [ ] 1-fps contact sheet of the exported mp4 viewed [ ] duration/streams verified (h264 720x1280 30 fps + aac) [ ] files delivered to the user
- [ ] Final mp4 opens with the thumbnail for 0.5 s (`tools/thumb_first.sh`), voice and visuals still in sync in the finished file, thumbnail also sent as a separate jpg.
- [ ] No blipping faces (owner, 2026-12-24): talking moves only the mouth (`talk: true`), the mood never switches per lip flap. Run `python3 tools/flicker_check.py final.mp4` on the FINISHED file, open every strip it saves, and fix anything that flips back and forth before delivering.
- [ ] Frames shown to the owner are separate 1080x1920 pictures, one file per frame, never a combined sheet (owner, 2026-12-27).
