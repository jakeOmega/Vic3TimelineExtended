# Rebellions

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A rebellion is a stage of a **political movement**: one angry enough to fight and not strong enough for a civil war takes to the hills. The movement stays what it is and answers who the rebels are, what they want and how angry they are. This system adds one figure, the **Ground Held** (0 to 100), and what a government can do about it. It works from 1836 on and reads conditions, never a date. The design, its figures' reasons and what its reviews changed: `docs/superpowers/specs/2026-12-25-rebellions-design.md`.

**The switch** is the trigger `te_reb_on` (`common/scripted_triggers/te_rebellion_triggers.txt`), on since 2026-12-29 (owner). The game rule Rebellions and Proxy Warfare (`te_rebellions_rule`) turns it and Proxy Warfare's `te_proxy_war_on` off together. Everything starts from it. The monthly pulse also runs for a country that holds `te_reb_open`, so a save's records end when the switch goes off. What to look at in play: `docs/testing/rebellions-playtest.md`.

Files: `te_rebellion_*` in triggers, values (every figure), effects, modifiers, on-actions and scripted GUIs, `events/te_rebellion_events.txt`, the entry `je_te_rebellions` and its panel `gui/journal_entry_widgets/te_rebellions_widget.gui`. Tests: `test_rebellions.py`. The model: `scripts/analysis/rebellion_model.py`; try a change of balance there first, since the tests hold it to the script.

## The Record

The record is on the seat, a state, with the movement stored beside it (`te_reb_mv`); the header of `te_rebellion_effects.txt` lists every variable. A rising state holds `te_reb_in`, its seat, and the movement holds `te_reb_seat`. The country holds `te_reb_open`, which the entry stands on, the bill and the Long Campaign. The panel's list `te_reb_list` is drawn again from living states each month.

The movement is matched itself, never by type. A month that finds it gone closes the record. A revolution's winner inherits the country's variables: `te_reb_repair_after_civil_war` (`te_civil_war_on_won`) drops its timed waits and starts its rests again. A seat that goes to another country moves to the largest of its other states with us, at 25, or closes (`te_reb_move_seats`).

## How One Starts

Twice a year (`te_reb_look_over`) each movement that may rise (`te_reb_may_rise`) picks a seat and rolls 20% to 60% by its activism and the seat's ground (`te_reb_start_chance`; 10% to 40% until 2026-12-28, when the test games' two to four rebellions a decade in the whole world were judged too few). At most two in a country, one a movement.

- Its kind fights (`te_reb_kind_fights`): peoples, faiths, national causes, land, the revolutionary left, radicals, the radical and dynastic right. A movement type that only a companion mod has says so by a variable on the movement, `te_reb_may_fight` (the 2026 start's Home Rule Movement).
- With an organization (Private Actors): it is Armed, its armed wing has 5, and activism is 50%. One that is not Armed keeps its movement out. Without one: activism 60% at two looks running (65% until 2026-12-28).
- None of its own in the last five years: kept on its states, on the movement, and by kind on the country for kinds with no people or faith.

The seat is the capital only in a country with no other state. For a people it is a homeland where they are 20%, for a faith a state where it is 20%, by share, obstinance, turmoil and cover (`te_reb_seat_score`). For the rest it is a state 40% of whose people live off the land, by turmoil and cover, because script cannot read a movement's support by state.

## Ground Held

It moves toward `te_reb_heading`, at most 2.5 a month up and 1.5 down. What comes from abroad slows the fall by 0.07 a point, 1 at most (`te_reb_push`): in the first test game a fading rebellion fell at the same pace with arms and without.

activism × 20 + fighters + ground + from abroad + arms from an earlier war − the answer − 3 a year after the third year

- **Fighters** (`te_reb_arms_now`): the organization's armed wing × 0.75. Without one, at most 25: the people's or faith's share of the seat × 30, or for the rest the movement's support × 150.
- **Ground** is 15, 10, 5 or 0, from `te_reb_ground_generated.txt`. A state cannot iterate its provinces, so `scripts/generators/gen_rebellion_ground.py` works it out from the terrain file.
- **From abroad** is what other systems send: 5 for a country that runs Support Separatism on this people, 5 more if one borders us, and 5 for a covert operation that funds the organization. The panel says when a source is unknown. Countries that arm it openly add up to 20 ([Proxy Warfare](proxy_war.md), Arm the Rebels).

From 40 it may also cut a state's lines to its power grid ([`power_grids.md`](power_grids.md) § What brings the lines down).

At 40 it has a 10% chance a month to reach a neighboring state where its people live, at most four states. Under 25 it falls back to its seat. Its states carry `te_reb_rising_modifier` × 1 to 4, with no tax penalty: obstinance and the organizations' own verbs are that.

## The Answers

| Answer | Takes off the heading | The movement's activism, at once and after two years | A year's cost, × the rebel states' share of our people |
|---|---|---|---|
| 0 Hold the Towns | 10 | none | none |
| 1 Columns | 10 + 45 × Army's Reach | +6%, +18% | 2% of GDP |
| 2 Guarded Villages | 10, and after ten months 60 × Reach more and half of what comes from abroad | +3%, +10% | 4% of GDP; farms and plantations there −20% |
| 3 Relief | 10 | −5%, −25%; its organization's Grievance −1 a year | 3% of GDP; 50 authority |

**One sum on the movement.** The answer's part (`te_reb_act`) and the ground's (15% at 100) are one step, placed as a timed modifier from a ladder of literals, since a movement modifier's multiplier is read in ROOT (`te_reb_stir`). A part earned under an earlier answer fades by 0.75% a month, so a burst of force is never free. The months under an answer start again in the monthly step, and only if the answer is not last month's (`te_reb_answer_was`), so switching it off and on saves nothing. What events did is kept apart (`te_reb_act_event`), since the month writes the answer's part anew, and fades by 0.25% a month.

**The Army's Reach** (30% to 100%) sets half the army against 20 soldiers for every 1,000 people in all our rebel states, and a war elsewhere halves it. The share of our people is held to 5% to 50%.

The AI waits until the third month and then keeps an answer three years (`te_reb_ai_month`). It judges by the activism there would be without the rebellion, or its own answer would talk it out of itself: Columns if they would bring the heading to 5, Relief at 65% or less (72% with an organization) and only with 50 authority to spare (`te_reb_ai_can_relieve`), Guarded Villages if the movement would stay under 97%, else Hold the Towns.

## The Forecast

Under each answer, below the caption "Expected in Two Years", the panel says where it leaves things: Goes on, Calms down, Beaten or Civil war (`te_reb_fc_v_*`), with the Ground Held and activism behind it in the tooltip. The Rising's options say the same figures. It is one sum from today's figures, not a run of the months: it can't see a Sweep, a new backer or a law, and it warns of a civil war from 98% activism. `forecast` in `rebellion_model.py` is the same sum, and `test_rebellions.py` holds it to the month-by-month model.

## How One Ends

| End | When |
|---|---|
| Beaten | 10 or less for three months, after a year. Its organization is defeated in its next month (`te_pa_org_rebellion_lost`): Underground, no armed wing for five years, half its network |
| Its people go home | activism under 40% for six months, or an organization that was Armed in this rebellion no longer is |
| Civil war | its movement's war begins. The start's hook (`te_reb_on_uprising`) closes the record and gives the uprising `te_reb_veterans_modifier` × 1 to 3 by the ground held, until the war ends. Its states, its movement and its kind rest five years as after any end |
| A colony declares independence | the same, when the seat is found with the new country |
| The movement is gone | the month closes it |

## At Home

Columns and Guarded Villages add to Political Violence's Resentment (`te_reb_resent`) and put a **Long Campaign** on the country: 3 points and 2 more for each year, at most 12, half again when a seat we fight over is overseas. Each point is 1 legitimacy and 4% more attraction to the peace movement, times what people see of the fighting (`te_tv_campaign_felt`, x0.5 to x1.5, [war_news.md](war_news.md)). It fades by 0.6 a month, and the entry stays until it is gone.

## Hooks in Other Systems

| Where | What |
|---|---|
| [Garrisons](garrisons.md) | the chance, the activism needed, the ground at the start and the Reach all read how well a state is held |
| `te_pa_org_mob_base_value` | leaves out the rebellion's step (`te_reb_act_now`), or Mobilization's band would cancel what an answer does |
| `te_pa_osa_located` | an organization whose movement has a rebellion can be found |
| `te_pa_orgv_can_parallel`, `te_pa_orgv_c_parallel_break` | no Parallel Administration beside a rebellion; one that stands ends as it begins |
| `te_pa_org_ai_armed` | the AI runs no Sweep on people it answers with Relief |
| `te_pa_org_open_arm` | no armed wing for five years after `te_pa_org_rebel_month` |
| `te_ct_resent_gain` | the Resentment of force |
| `colonial_stability_term_independence_orgs` | the larger of the organizations' loss and the rebellion's (at most 1 a month) |

## Starting One From a Script

Save the movement as `scope:te_reb_mv` and call `te_reb_start = { HELD = 40 }` on a state. `te_reb_set_answer = { N = 2 }` may follow. It fires no event and tests nothing, so the caller tests `te_reb_on` and `te_reb_can_reach`. The 1946 companion's wars in Greece (the communists), Malaya, Kenya and Algeria (a people's movement in the British or French empire) could move over this way. Kashmir is two states' war and stays its own.

## On the Map

The Map Room's Rebellions (117) colors each state by its rebellion's Ground Held, and the entry's page draws the same map ([`journal_map_modes.md`](journal_map_modes.md) § The Systems' Maps).
