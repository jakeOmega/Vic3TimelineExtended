# Resistance by state: can script read who holds a state in a war?

The build in `docs/systems/mod_systems/proxy_war.md` (Resistance) counts a state's provinces by the enemy who controls them.
That reading was confirmed only in peace (`gm_occupation_read`). This run asks it in a war, before the rest is built on it.
Nothing is deployed: the installed mod stays as it is.

    P=docs/testing/probes/resistance_states_2026_12_29
    python3 -m game_qa start --permission "<his words>" --as GBR --capture --setup rs_list=$P/rs_list.txt

1. `advance 60`, `run-setup rs_list`, read the `TE_QA_RS` lines in every `debug.log` generation. The start's wars (Texas and Mexico,
   Spain's Carlists) usually hold land by then. If no country is listed, advance 60 more, up to 360 days.
2. For two listed states, compare `held by` with the map: `view`/`gui-show` or a crop with the war's occupation drawn.
3. Again 60 days later: do the counts move with the front?
4. `error.log` lines that name `every_province`, `controller` or `rs_list`.

**Reads well if** `held by` adds up to `lost`, and countries with an `enemy_occupation` over 0.1 list at least one state.

## Run on 29 December (main 608e9408, 1836)

| State (owner) | 6 February | 5 April | 8 May |
|---|---|---|---|
| Kashmir (Ladakh) | 0 of 27 lost | 27 of 27 | the country is gone |
| Santa Catarina (Brazil) | not at war there | 20 of 20 | 20 of 20 |
| Fezzani Tripoli (Fezzan) | not at war there | 0 of 48 | 48 of 48 |

- **It reads well.** `held by` added up to `lost` each time, and the map agreed where it was checked.
- **A state fell whole** in all three. `enemy_occupation` climbs first: Ladakh had 0.256 and Fezzan 0.335 with nothing lost.
  So the second half of "reads well" above was wrong.
- **Count in a script value.** The same `every_province` count written as an effect gave 0 for a fully lost state, and
  `any_province` in a trigger named holders that weren't there.
- A decree in an occupied state stays and can be canceled. Whether one can be issued there wasn't seen.
