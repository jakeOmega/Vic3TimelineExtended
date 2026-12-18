# Probe: Directed Privatization in game (PR #2635), with screenshots

Use the game-qa skill. The owner's blanket launch permission (2026-12-14) applies.

**Deploy.** Main as merged: `git fetch origin main claude/project-thread-vh21cl`, check out `main`, `./scripts/deploy.sh --apply`.
The setups come from this branch: `git show origin/claude/project-thread-vh21cl:docs/testing/probes/pa_privatize/pzp_prep.txt > /tmp/pzp_prep.txt`, and the same for `pzp_read.txt`.

**Start.** The fresh 1836 BEL fixture, `--switch-rule te_private_actors_rule=te_private_actors_enabled` (the rule is off by default), `--setup pzp_prep=/tmp/pzp_prep.txt --setup pzp_read=/tmp/pzp_read.txt`. Run `enter-game`, then `advance 35`, because the firms get their records at the first monthly pulse after the rule is on.

## Steps

1. `run-setup pzp_prep`. It does four things:
   - adds 3 government levels of steel mill in Wallonia, beside John Cockerill's 2;
   - adds 3 government levels of tooling workshop in Flanders;
   - gives Cockerill 2,000,000 Funds;
   - logs the `TE_PZP prep` lines.

   The firm line must read `init=1`. If it reads `init=0`, `advance 31` and run it again.
2. Open the Timeline Extended window, then its Private Actors tab, then the Private Actors window, and pick John Cockerill. Scroll to **Privatize to This Firm**. **Shot A**: the section before any list.
3. Click **Find Government Buildings**. **Shot B**: the list. Expect the Wallonia steel mill and the Flanders tooling workshop, each with its levels and the Sell, Discount and Grant buttons. **Shots C, D and E**: hover Sell, Discount and Grant on the steel mill line.
4. Click **Sell** on the Flanders tooling workshop, then `run-setup pzp_read`. **Shot F**: the section afterwards.
5. Click **Discount** on the Wallonia steel mill, then `run-setup pzp_read`.
6. Click Find Government Buildings again, then **Grant** on whatever line remains, then `run-setup pzp_read`. **Shot G**: the list afterwards.
7. **Shot H**: the firm page's recent-ledger section with the new lines. **Shot I**: the Wallonia steel mill's building panel, its ownership breakdown.

## Expected

On every click:

- the building's level stays the same;
- the government's levels fall by k and Cockerill's rise by k.

What each tier costs:

| Tier | Funds | Treasury | Favor |
|---|---|---|---|
| Sell | fall by the market cost | rises by the market cost | no change |
| Discount | fall by half the cost | rises by half the cost | rises by 2 per 400 construction points, at most 15 |
| Grant | no change | no change | rises by 5 per 400 construction points, at most 30 |

## Report

- Every `TE_PZP` line (`grep -a TE_PZP` on debug.log).
- The `selfchecks` verb's output. Expect `pa_privatize_transfer` OK; a BROKEN line names the counts.
- Any error.log line that names `te_pa_pz`. Take `wc -l` of the log before and after the clicks.
- What each click pressed.
- The paths of the shots. Copy them where Claude can read them, if possible.
