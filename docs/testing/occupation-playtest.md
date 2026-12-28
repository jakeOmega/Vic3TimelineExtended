# Occupation play-test checklist

`docs/systems/mod_systems/occupation.md`. **Off** (`te_occ_on = always = no`): set it to `yes` in the test copy only.
In-game checks do not gate a merge. `grep TE_OCC debug.log` lists each enforced Regime Change, the
winner's answer, and each end with its months, Rooted and Consent.

## What only the game can settle

| Question | How to see it | If not |
|---|---|---|
| Is the winner asked, once at peace? | after `Regime Change enforced`, a line `is asked whether it stays`, then `stays` or `goes home`. Our `on_enforced` does run (2026-12-25, Britain on Siam) | no line at all: the loser's monthly pulse never saw the two at peace, or `te_occ_due` was lost |
| Does it run when the target backs down in the play, and more than once for allies with the same goal? | the same line, with its date | nothing to do: the last winner to be noted is asked |
| Does it run in mid-war, when a goal is taken by its timer, and is the goal then reversed? | a line dated before the peace, for a loser whose laws were given back | clear `te_occ_due` where the laws are not the winner's |
| Is Resistance still there when the goal is enforced? | after a resisted war, Bitterness in the entry is below 0 | keep the level in the war's own monthly step |
| What are relations after enforcement? | the diplomacy window on the first day of peace | tune the end's relations |
| Does an occupied country keep its pacts and guarantees? | an occupied ally of a third country | the marker must be replaced |

## To look at

1. **The question.** `te_occ.1` comes within a month of the peace, and not during the war. "Bring them home" leaves everything as it is
   without the system.
2. **The two entries.** Each has a bar, the seven terms add up to the number Consent moves toward, and no line shows a raw key.
3. **The occupied country can't start a play**, and a subject still can for independence.
4. **The money.** The garrison, the levy and the aid show in both treasuries, and none is above 1% of the occupier's GDP a
   year, the levy apart.
5. **The laws.** Change the occupied country's Distribution of Power to one that is neither the first day's nor the occupier's: Rooted falls
   by 4 a month.
   Accept the New Laws then appears for the occupier, and Rooted climbs again from 15 less. An AI occupier presses it soon after
   Rooted reaches 0.
6. **The ends.** Leave Now at 0, 45 and 80 Rooted (`set_variable = { name = te_occ_rooted value = 80 }`); a subject freed and
   kept. **A failed one** after a real Regime Change offers the old constitution, and the laws it names are those from before the war
   (two laws equal to the winner's would mean `te_occ_remember_laws` ran too late); with Rebellions on, keeping the government starts
   a rebellion.
7. **The breaks.** War between the two, a revolution on each side, the switch turned off mid-game: both entries and all its modifiers are
   gone within a month.
8. **The AI.** In an unattended run, count the occupations each decade, the courses and the endings. Regime Change is rare, so none in
   thirty years is possible. All endings the same means the base in `te_occ_t_base` needs tuning.
