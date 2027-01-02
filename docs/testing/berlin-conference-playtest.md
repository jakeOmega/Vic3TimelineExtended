# Berlin Conference: play-test

The conference (`docs/systems/mod_systems/congresses.md`). Ships off: set `te_bc_on` to `always = yes` in the test copy first. The AI's half was seen once, on January 2, 2027, with all four self-checks OK; the rules added that day (era 4, the 400%, severe malaria, three years, colonial laws) have not been. One observed game from 1836 to about 1890 covers the AI's half; a player's half takes a save from the 1870s or later and `event berlin_conference.90` in the console, which calls it that day.

## Self-checks

| Line in `debug.log` | Good | Bad | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK … berlin_draft` | OK, with regions=73 or close, links over 20 and a navy above 0 | BROKEN, or links=0: the script can't list a region's neighbors | give each region its neighbors by hand |
| `TE_SELF_CHECK … berlin_passed_young` | OK, a week after the act: a state still being colonized changed hands | BROKEN | leave states under colonization out of the act until they are finished |
| `TE_SELF_CHECK … berlin_passed_old` | OK, the same for a finished state | BROKEN | hand land over by `create_dynamic_country` and annexation |
| `TE_SELF_CHECK … berlin_free_state` | OK: the neutral's colony exists and is a colonial country. Absent if no case went to a neutral | BROKEN | pass the land to the neutral itself |
| `TE_SELF_CHECK … berlin_protectorate` | OK at each acceptance: the state is the power's protectorate the same day | BROKEN | make the pact a day later from a hidden event |
| `TE_SELF_CHECK … berlin_press` | OK: the diplomatic play against a state that refused has begun | BROKEN | open the play from an event a day later, or leave the player vanilla's own button |

## Read in the `TE_BC` lines

- **The year, in every long game from 1836: add a row to "Years it met" below.** 1860 is fine as the early end (owner, 2027-01-02). If it is always around then, `te_bc_ripe` may want a later mark. Never by 1900, or before 1860, means it is off. The row below met on Civilizing Mission; since then it waits for an era 4 technology, about 1881 to 1886 in earlier AI games.
- **Split regions.** About 8 states move and 2 regions go to the host. A kingdom's or a settler republic's land never moves.
- **Stakes.** No power takes more than about 7, and a weak navy doesn't win a region next to a strong one's colony.
- **Walkouts and the vote.** One or two walk out at most, and the signatories hold well over 50%. A failed conference in an ordinary game means the worth figures are off.
- **Protection.** `accepts protection` and `refuses protection` with each state's will. About half the states accept within three years; Ethiopia and Sokoto refuse. All accepting, or none, means the figures of `te_bc_pr_will` are off.
- **After a refusal.** No signatory joins a play that `presses its offer by force`, on either side.
- **The neutral.** A name a player would believe, and one that isn't always the same country.

## Look at in saves

- **A year on**: the winner's own colony, not its homeland, holds what passed where it has one, and no reserved region has a new colony of anybody else.
- **Three years on**: `TE_BC: lapsed` names each reserved region its holder never settled, and others begin colonies there.
- **How fast**: colonies with `te_bc_reserved_modifier` gain far more provinces a year than others, severe malaria or not. If not, the engine's daily cap (`MAX_COLONIAL_GROWTH`) swallows the 400%.
- **Ten years on**: the reservations end, and the `te_bc_reserved_modifier` is gone from every state.
- **Money**: the payers' treasuries fall for twelve months and then stop.

## Years it met

| Game | Met | Outcome |
|---|---|---|
| AI only, January 2, 2027 (`cf91e975` plus PR 3624) | August 1, 1860 | signed November 1, 1860 by powers with 67% of the land; 9 states passed, 11 regions reserved (5 never settled), 2 Free States under Belgium |
