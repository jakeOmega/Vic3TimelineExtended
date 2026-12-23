# Citizenship laws: play-test list

What only the game can show about the mod's citizenship laws (`docs/systems/mod_systems/citizenship.md`). In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … confessional_primary` | Once a game, 40 days after a country enacts Confessional Citizenship, if its capital is a homeland of a primary culture with a pop there of a faith other than the state religion; a pop whose figure either reading allows gives no line, and the next country tries | The law's 60 for a primary culture is honored (read OK in Prussia, 2026-12-22) | A primary culture stands at 100 whatever the law says, or gets the language line on top of the 60; either way faith divides only the foreigners | First try `country_acceptance_primary_culture_add` at 20, which is 60 with the language line. If natives still stand at 100, take it to 100 and say in the law's text and the player guide that natives keep their citizenship |

## Checks

1. **How many AI countries hold it.** In an AI-only run, count the countries on Confessional Citizenship at each save. It is meant to be rare: about 5 to 15 at a time is the guess (220 of 272 held it in 1866 before the stances changed on 2026-12-23). Well above that, look at who leads the governments that took it and give the law a negative AI weight; if nobody ever takes it, make the Devout neutral.
2. **Service or Proprietary Citizenship in a country with the caste hierarchy** (British India or a successor, on Caste Not Enforced). A month after the law, the country holds the matching `te_cit_caste_*` modifier and Hindu soldiers stand at 80 (Service) or at least 60 (Proprietary); under Service, Brahmins stand at 79. A month after the law goes, the modifier is gone. Nothing logs it, and few games go there.
