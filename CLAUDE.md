# Once Animated

- Video pipeline: `Stick3D-Pack/` (start at `Stick3D-Pack/MASTER-PROMPT.md`).
- A code graph lives in `graphify-out/`. Before reading engine or tools code to find something, ask it first: `graphify query "<question>" --budget 800` (install with `pip install graphifyy` if missing).
- After changing code, refresh it for free (no LLM): `graphify update .`, then commit `graphify-out/`.

## Extra sound (for Once Animated videos)

- `earshot` (skill: `.claude/skills/earshot`) makes extra sound effects and ambience: `earshot make "WORDS" -o file.wav`. It is installed by `Stick3D-Pack/00-setup/setup.sh`.
- `real-sound` (skill: `.claude/skills/real-sound`) builds a fuller soundtrack from licensed recordings. It uses many more tokens, so use it only when asked.
- To listen or check sounds, first run `pip install "earshot[listen] @ git+https://github.com/Leonxlnx/earshot"` (about 1.1 GB of models on first use).
- Keep the Stick3D-Pack sound rules: voice stays clearly on top, effects sparse and quiet.
- Openverse (audio search, api.openverse.org) needs that domain allowed in the Claude network settings. Use only CC0 or CC BY results, and credit CC BY in the description.
