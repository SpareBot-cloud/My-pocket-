# Once Animated

- Video pipeline: `Stick3D-Pack/` (start at `Stick3D-Pack/MASTER-PROMPT.md`).
- A code graph lives in `graphify-out/`. Before reading engine or tools code to find something, ask it first: `graphify query "<question>" --budget 800` (install with `pip install graphifyy` if missing).
- After changing code, refresh it for free (no LLM): `graphify update .`, then commit `graphify-out/`.

## Sound (standard rule for every Once Animated video)

- Read the script first and choose sounds that fit the story: effects for actions that matter, ambience for the place. No sound where the story doesn't need one.
- Make sounds with `earshot` (skill: `.claude/skills/earshot`), or search Openverse (api.openverse.org) for real recordings. Use only CC0 or CC BY, and give CC BY credits in the description.
- Check every added sound with earshot's listening tools before the final mix. They are installed by `Stick3D-Pack/00-setup/setup.sh` (models, about 1.1 GB, download on first use).
- Voice stays clearly on top; effects stay sparse and quiet (Stick3D-Pack sound rules).
- `real-sound` (skill: `.claude/skills/real-sound`) uses many more tokens, so use it only when asked.
