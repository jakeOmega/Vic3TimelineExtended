# Treaty article Involvement play-test checklist

What the next play-test should look at in the Involvement the mod's treaty articles build (2026-11-03). In-game checks
do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and
adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through
with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** An article's tooltip in the treaty draft (the Involvement line reads "Increases the Involvement of
  … by a maximum of N in all strategic regions where … is local"), and a strategic region's interest-tier tooltip, whose
  "Involvement is due to" breakdown lists each treaty.
- **Logs.** Read `debug.log`, not `error.log`.

## Which side gains (the load-bearing assumption)

`target_involvement_applies_to` is read as naming the **local** side, the other party gaining (vanilla's investment
rights and guarantee only make sense this way). Values and reasoning: `docs/systems/mod_systems/treaties.md`
§ Involvement; offline, `treaty_leverage_side_audit` holds every article to that rule. **Fallback for the whole list:**
if the gainer comes out backwards, flip every directed article's `target_involvement_applies_to` (source ↔ target) and
the audit's `wrong_side` rule with it (`_BLOCK_SIDE` and the maintenance branch in `_judge_involvement`).

| Check | Expect | If it fails |
|---|---|---|
| **Aid.** Draft Education Aid as the donor; read the article tooltip. | The donor gains up to 1,000 where the recipient is local. | The recipient named as gainer: apply the fallback above. |
