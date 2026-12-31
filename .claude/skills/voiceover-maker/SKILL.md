---
name: voiceover-maker
description: Make a male storytelling English voiceover from the user's script. Use when the user asks for a voiceover.
---
# Voiceover maker

Model: Kokoro-82M (Apache-2.0). English only, no emotion control.

## Setup (once per session)
Python 3.12:
    uv venv -p 3.12 venv
    VIRTUAL_ENV=venv uv pip install kokoro soundfile pip

## Make a voiceover
Save the script exactly as given to script.txt, then:
    venv/bin/python make_voiceover.py script.txt voiceover.wav

- Voices rotate: Fenrir, then Michael, then Onyx, then Fenrir again.
- Add --onyx only when the user picks Onyx for this voiceover (the rotation does not move).
- The rotation is stored in last_voice.txt. After each voiceover, save that file back to the project (ask the user before pushing) so the next session continues the rotation.
- Send the finished audio file to the user and say which voice was used.
