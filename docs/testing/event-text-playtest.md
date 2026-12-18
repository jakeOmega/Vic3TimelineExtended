# Event text rewrites: in-game checks

The event text rewrites (#1539) change wording, and now and then a description's gating. The offline checks cannot show how the new flavor forms render. Each batch adds its rows here; the play-test before a release works through them.

Fire an event from the console with `event <id>` (debug mode). An event fired this way skips its trigger, so its scopes may be empty: a blank party name there is the console's doing, not the text's.

## Monuments, environment and people (#1550)

| Check | How | Expected |
|---|---|---|
| Land Disputes (`resettlement.8`) prints its loyalists or radicals once (owner, 2026-12-04) | With a Settlement Authority whose destination holds people below Provisional Acceptance, take `te_debug_resettlement.1` option b month after month until Land Disputes comes up (the console can't fire `.8`: its trigger needs `scope:rs_event_state`). Hover each option, then take one | Each option shows one line: "5% of the pops of each culture below Provisional Acceptance in <state> become more Loyalist" (Radical for the second option), with the state's name and the 5%, not the same line repeated. After the choice, each such culture's loyalists (or radicals) in the state rise once, by about 5% of its pops. If they rise many times over, the effect itself repeats: the guard in `resettlement_touch_pressed_cultures` failed, and the fallback is a walk of the state's cultures (`every_scope_culture`) |

## Script fixes the rewrite's reading found (#1612–#1621)

The script bugs the batches reported were fixed after the texts. These rows are what only the game can show of those fixes.

| Check | How | Expected |
|---|---|---|
| A banking draw's bonus counts only inside its gate (#1612) | Under Unregulated Banking or Light Prudence, before `consumer_credit` and `modern_financial_instruments` are researched, let the banking cycle run for some years | No Predatory Lending Scandal (`.44`) and no shadow-banking event (`.20`, `.120`, `.170`) before their technologies; each still arrives in a Boom or Frenzy once its technology is researched, so the nested bonus `if` has not emptied the draw |
| The elevator halt stops the site and its cost (#1621) | With a space elevator site on "Construction (1 year)", fire `wonder_events.2` and take "Halt construction". Look at the site's building panel at once, a week later, during the halt after switching it back to "1 year" by hand, and in the month after day 180 | At once the site is on "Construction (Paused)" and the option's tooltip said so. A week later it buys only the paused method's Advanced Materials and its staff is falling toward 500. The progress figure does not move for six months. A speed picked by hand is paused again at the next month's start, and is the speed the site returns to. Within a month of "Elevator Construction Halted" running out the site is back on its speed with no click, and hires again. A site already on Paused when the event came stays paused afterwards. If the scripted switch does not hold on this government building (the site stays on its speed, paying, with no progress), the fallback is a timed state modifier that takes the site's throughput to zero for the halt |
| An arsenal held without the technology lands (#1619) | Annex a nuclear power as a country without `nuclear_weapons`, open the Nuclear tab, then strike an undefended state | Delivery capability reads 100%, its tooltip and the strike's odds tooltip carry "+100% from warheads that were built before we held them", and the strike's success chance is 100%, not 5% |
| Air Raid Relief does not stand in for Home Front Strain (#1617) | In a world war's first year take `world_war_events.11.a`; look at the World War entry at year two, and take the option again after it | Home Front Strain arrives at year two on time; after it the entry shows one Home Front Strain and one Air Raid Relief, never two strains |
| The women's work events reach suffrage countries (#1616) | Research Second-Wave Feminism as a country already under Women's Suffrage | `society_technology_events.1` and `.2` can both arrive |

## What the guarantees tool assumes (#1697)

| Check | How | Expected |
|---|---|---|
| A law with two unlocking technologies needs both | As a country with `social_media` researched and `automated_surveillance` not, then the reverse, open the Privacy Rights laws | Intrusive Surveillance (`law_intrusive_surveillance`, the only law with two) is locked both times: the engine needs all of them. `event_guarantees.py` counts only what each gives, the safe reading while this is unknown; if locked, its `law_gate` may count both, and `extra_law_events.41`'s total gains `pop_culture` (era 7). If either one unlocks it, the tool's reading is the engine's: note it in `law_gate` |
