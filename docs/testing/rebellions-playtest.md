# Rebellions play-test checklist

`docs/systems/mod_systems/rebellions.md`. Off (`te_reb_on = { always = no }`): a test game sets it to `yes` in its own copy. In-game checks do not gate a merge.

`grep TE_REB debug.log` lists every start and end with the state, the country and the date, and every five years a census: organizations that are Armed, movements that could rise at that moment, and rebellions going.

## Self-checks

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `reb_civil_war_handover` | a movement with a rebellion starts its civil war | the start's hook matched the movement and gave the uprising its fighters | the war began and the seat still held its record: the hook read the movement before the engine linked it to the war | call `te_reb_on_uprising` a day later, from a hidden event |

## To look at

1. **How many.** From the census in an unattended run of fifty years: a handful going at a time in the whole world is the aim. How many organizations are Armed has never been counted, and `te_reb_start_chance` is set from it.
2. **How they end.** Count the ends by kind. All beaten within two years means force is too strong. Most turning into civil wars means `te_reb_act_goal` is too high.
3. **Activism moves.** With Relief on a movement that has an organization, its activism falls over two years. If it stays level, Mobilization still fills the gap.
4. **A seat lost in an ordinary war**: the old owner's record moves to another of its states or closes within a month, and the new owner has none.
5. **A revolution's winner** that had a rebellion: the entry is there or gone, never an empty panel.
6. **Turned off mid-rebellion**: the entry, the state modifiers and the movement's modifiers are gone within two months.
