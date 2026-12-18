# The mod's political movements: play-test list

On 2026-12-04 the mod's four political movements (Environmental, Civil Rights, Anti-War and Transhumanist) gained two
pieces of script that every vanilla ideological movement carries: the suppression and bolstering block in their pop
support, and the post-defeat damping of their activism (`docs/systems/mod_systems/social_movements.md` § The Mod's
Political Movements). The change passed the offline gate (`test_movement_vanilla_parity.py`, the audits). What it does
in play only the game shows. In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **The movements form** with a technology: Environmental with Pollution Control (and no Ministry of the Environment),
  Civil Rights with Civil Rights Movement, Anti-War with Anti-War Movement, Transhumanist with Brain-Computer
  Interfaces (and no Unrestricted Augmentation). A late-game save with one of them at a few percent support is enough
  for checks 1 to 3.

| # | Check | How | What to look for | If it fails |
|---|---|---|---|---|
| 4 | A beaten revolution's activism | A save where the Environmental, Civil Rights or Transhumanist Movement starts a revolution. Win the civil war on the government's side, then hover the movement's activism. | A "Movement Suppressed after Civil War" line near −100% right after the war, shrinking over 20 years. The movement doesn't turn revolutionary again at once. | No line: compare with a vanilla movement beaten the same way. If a vanilla one shows it and ours does not, the movement after the war may be a new one; record it in `scripting_best_practices.md`. |
