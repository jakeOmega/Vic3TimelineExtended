# Naval modules play-test checklist

What the next play-test should look at in the ship modules sized to their hull and the utility and accuracy rework
(2026-11-03; design `docs/superpowers/specs/2026-11-03-ship-module-scaling-design.md`). In-game checks do not gate a
merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what
only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the
commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The ship designer (a module's tooltip, the ship's stat totals), a naval battle's log (each attack
  is listed as a hit or a miss), and the fleet panel.
- **Getting the ships.** Network Centric Warfare and Rapid Deployment Forces (era 9) unlock the Arsenal Ship, the
  Networked Air Defense Cruiser and the Stealth Attack Submarine; grant the technologies from the console in a late
  start rather than playing up to them.
- **Logs.** Read `debug.log`, not `error.log`.

## Utilities and accuracy (PR #1389)

The load-bearing unknown: how the engine combines a target's `ship_suffered_accuracy_mult` (built-in defense plus a
countermeasure) with the attacker's own accuracy bonuses. Multiplied, or added into one sum? The offline budget
(`test_ship_modules.py`, `test_accuracy_budget`) keeps either reading safe in calm water; the battle log tells which it
is. Counts assume calm water, medium propulsion on the target, and an attacker with Naval Fire Control Systems,
Precision Guided Munitions and Network Centric Warfare (+25% accuracy). Anti-Submarine Warfare adds +30% against
submarines, so the Submarine row gives both.

| Check | Expect (multiplied / added) | If it fails |
|---|---|---|
| **Submarine.** Arsenal Ships against Stealth Attack Submarines, then with the submarines on Camouflage. Note whether the attacker has Anti-Submarine Warfare. | Without it: about 40% misses, then 49% / 54%. With it: about 13%, then 26% / 27%. | About 5% either way: the capitals' −60% against submarines is ignored. Near 90%: the sum went negative under the added reading; lower the −60%. |
## High-module technology gates (#2222)

Each mod ship's four high modules need a second technology (`HIGH_MODULE_GATES` in `test_ship_modules.py`; the guide's
Heavy ship modification list), as the base game's have since 1.15.3. The offline tests check the keys exist and the
eras; only the game shows how the designer, the AI and old designs take a gate.

| Check | Expect | If it fails |
|---|---|---|
| **AI.** Watch an AI at war in the 1990s or later. | Its late ships carry medium modules until it has the gate technology, high after. No error lines for its designs. | AI ships stuck on light modules, or an AI that stops building a ship type: note the type and the technology it lacks. |

## Escort demand (2026-12-15)

Capitals and carriers carry much more vulnerability (Arsenal Ship 575 to Antimatter Battleship 800, carriers 280 / 320),
the cruiser escorts three quarters of their screening, and the screening utilities are escort-only (header of
`common/ship_types/extra_ship_types.txt`). The engine decides the AI's mix of battle line, screens and carriers; script
only picks the ship type within a category.

| Check | Expect | If it fails |
|---|---|---|
| **Unscreened damage.** Fight a lone Arsenal Ship against an escorted fleet; compare the hull damage it takes per hit with an escorted one. | Up to about 6.75x (1 + 575 / 100). | Much less: the extra damage is capped somewhere; the escort demand then rests on targeting alone. |
| **AI.** Watch an AI great power at war in the 2000s or later; count screens per battle-line ship and carrier in its main fleet. | About 2 or more. | Mostly capitals with one or no escort: AI fleets will melt. Fall back to lower vulnerability (the first proposal, 380-530) or raise the escorts' screening. |
