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
| 1 | Suppressing lowers support | Suppress one of the four movements from its panel. A week later, hover its support. | The support breakdown shows a "Suppressed" line, and support falls over the following months, as a vanilla movement's does under suppression. | No line: the block isn't read; look in `error.log` for `new_ideological_movements.txt`. A line but no fall: compare with a vanilla movement suppressed in the same country. |
| 2 | Bolstering raises support | The same with Bolster. | A "Bolstered" line, and support rises. | As check 1. |
| 3 | How hard suppression bites | Suppress one of the mod's movements and a vanilla one (the Liberal Movement, say) in the same country, and compare their support a year later. | The mod's movement loses a larger share, since its base weight is smaller (`social_movements.md` gives figures: about −45% of a typical pop's weight for Transhumanist, −13% to −38% for the others, and all of an Anti-War pop's weight at peace before Social Justice Movements, against −23% for vanilla's Feminist Movement). | It collapses to nothing within months and disbands: the owner may want the block scaled down for these movements (the PR's "Decisions"). |
| 4 | A beaten revolution's activism | A save where the Environmental, Civil Rights or Transhumanist Movement starts a revolution. Win the civil war on the government's side, then hover the movement's activism. | A "Movement Suppressed after Civil War" line near −100% right after the war, shrinking over 20 years. The movement doesn't turn revolutionary again at once. | No line: compare with a vanilla movement beaten the same way. If a vanilla one shows it and ours does not, the movement after the war may be a new one; record it in `scripting_best_practices.md`. |
| 5 | The pan-religious movement carries both pieces | Research Pan-Nationalism with the console in a country with a large share of a faith that two other countries also hold at 10% (the Ottoman Empire's Sunni, Austria's Catholic). Once the Pan-Sunni or Pan-Catholic Movement forms (2026-12-09), suppress it, then bolster it. | A "Suppressed" line and falling support, then a "Bolstered" line and rising support, as checks 1 and 2; its support breakdown also lists poverty, the clergy and low acceptance of the faith. | As check 1. |
