# Cease-Fire Lines and Divided Countries

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

**The switch.** `te_cease_fire_on` (`common/scripted_triggers/te_cease_fire_triggers.txt`) turns the whole system on, and is
`always = no`: merged ahead of the release that will carry it (owner, 2026-12-25), not yet played. There is no game rule.
With it off nobody can offer an armistice and no country has a line. Loaded with it off, a save's lines end at the next
monthly pulse. Every number is a first proposal, in `common/script_values/te_cease_fire_values.txt`. Play-test list:
`docs/testing/cease-fire-playtest.md`.

**What it is for.** Vanilla ends a war by a peace deal or a white peace, so a war fought to a standstill either gives all of a
war goal or puts every border back. This adds the third ending: the armies stop where they stand, and the line between
them is a place with its own tension until somebody settles it.

## The armistice

**Offer an Armistice** (`te_cfl_armistice_action`, `common/diplomatic_actions/te_cease_fire_actions.txt`): an action with
approval and no pact, between the two countries that began a war, after 6 months, where one occupies a state of the other
that is not its capital. No civil war, secession or war of independence (`te_cfl_may_sign`), and no country whose own
script draws its line (`te_cfl_own_script`, a hook for the 1946 companion).

- **It takes four days**, in three hidden events, because the occupation goes with the war and a state can merge as it changes
  hands: `te_cfl.90` writes each occupied state's holder on it (`te_cfl_mark_land`) and runs `end_play`, `.91` hands the
  states over, `.92` draws the line. Allies take and lose what they hold too, but only the two signers get a line.
- **The loser keeps a claim** on each state. **The taker pays half the infamy** of a conquest (`te_cfl_infamy_share` x
  `state_infamy_value`). States come unincorporated, as after any conquest.
- **The AI** offers (`te_cfl_ai_wish`) and answers (`accept_score`) from the same weights: -60, +45 at a stalemate, +10 for each
  year up to four, +25 under a UN cease-fire order, +15 in default, +20 when much of it is occupied, up to -50 for the
  share of its people behind the line, -60 when it is winning.

## The line

**One number for both countries, 0 to 100** (`te_cfl_tension`), written on both together (`te_cfl_mirror_tension`), stepped by
one of the two (`te_cfl_lead`) in its monthly pulse, at most 3 a month toward `te_cfl_target`. It starts at 50.

| Term | Points |
|---|---|
| Base | 35 |
| Relations | relations / -5, from -20 to +20 |
| Rivalry | +10 |
| Opposed governments | +10 |
| Divided people | +10 |
| Fortifications | +10 for each side |
| Talks | -15 for 24 months |
| UN peacekeepers in either country | -20 |
| Years | -2 a year, to -20 |

- **Under 75 the truce renews itself.** From 75 it runs out, and either side can go to war as usual.
- **Incidents** (`te_cfl_incident`): a chance of Tension / 8 percent a month, at least 240 days apart, on each side in turn.
- **`je_te_cease_fire_line`** shows it and holds the buttons, which the AI presses too: Open Talks, Fortify the Line / Stand
  Down, Offer to Recognize the Line, Propose Reunification, Break the Cease-Fire. One offer in two years for the pair.
- **Land taken** (`te_cfl_held` on the state) pays 20% less tax and feels turmoil 20% more while the line lasts.
- **One line a country.** A new one shelves the old: the border and the claims stay, the entry goes.

## Two governments, one people

`te_cfl_divided` is true where the two share a primary culture. It adds 10 Tension, three incidents and reunification.

- **A rival government** (`te_cfl.2`, `te_cfl_set_up_government`): the side that took more land, if the people there are not its own
  and number 250,000, can make it a country of the loser's culture and its own puppet. It gets half its infamy back, and
  the line moves to run between the two halves, each with claims on the other.
- **Reunification** (`te_cfl.12`): both halves must be nobody's subject. The larger economy takes in the smaller, whoever asked, and
  a player of the smaller goes on as the larger. It uses irredentism's notices and `annex_with_incorporation`.
- **The crowd** (`te_cfl.8`): a half with legitimacy under 35, next to one whose standard of living is 3 higher, can be asked by
  its own people to join it.

## How it ends

| Ending | What happens |
|---|---|
| Recognized (`te_cfl.10`) | claims across the line go, the side that took more people pays 0.5% of its GDP (at most 2% of the other's), ten years' truce |
| Reunified | one country |
| Ten years at Tension 20 or less, or nothing held and nobody divided | an ordinary border |
| War between the two, by any route | the line ends |
| Break the Cease-Fire | the truce ends, a play for a claimed state opens, infamy (75 - Tension) / 5 |

A revolution's winner inherits the variables. `te_cfl_repair_after_civil_war` (`te_civil_war_on_won`) points the other side's record at
it, and its own pulse brings the entry back.

## For another script

`te_cfl_open_line = { A = <country> B = <country> }` opens a line between two countries at peace, with the entry, the bar and the
truce. It moves no land and no claims. The 1946 companion's own lines (China, Korea, Palestine, Kashmir, Vietnam) stay as
they are for now: each could keep its events up to the armistice, call this once, and drop its own truce upkeep.

A demilitarized zone that can be violated is left out (owner, December 18).

## Before switching it on

1. Play through `docs/testing/cease-fire-playtest.md`.
2. Run `scripts/run_audits.py` with the switch at `always = yes`: the text audits skip what sits behind `always = no`.
3. Write the player guide's part: the war chapter gets "Ending a war with an armistice" (the offer, what each side keeps, the
   infamy, Tension's two thresholds, the four endings, the rival government), and the reference its diplomatic action.
4. Translate the new text (`i18n/README.md`).
