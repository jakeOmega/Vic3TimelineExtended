# The Red Cross

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) that raises money for countries struck by a disaster and whose
members agree on limits to war: purpose 7, with no other beside it, for anyone (basis 5), and only one in the world
(`te_io_rc_absent`). It uses the same container, window, rules, votes and AI. `te_io_is_relief = yes` asks an organization,
`te_io_rc_member = yes` a country. Founding takes Modern Nursing.

**Not built:** refugees taken in by members, more weight for a Limited War member when conduct is judged, prisoners who come home
sooner (the engine has no such lever; keeping the second convention saves war support instead), and any tie to the later UN agencies.
The ideas doc had it founded after a war that filled the founder's hospitals; here the technology is enough. Every figure is a first
proposal, and none of it has been seen in game (2026-12-30).

**Files:** `te_io_relief_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `scripted_guis`), the modifiers at
the end of `te_io_modifiers.txt`, `te_io_events.10` and `test_te_io_relief.py`.

## Seats

- **No influence**, and the door is open. Rivals, enemies in a war and countries under an embargo sit side by side: relations, wars and
  embargoes count for nothing in the AI's stance (`te_io_st_rel`, `te_io_why_war`, `te_io_embargoed`).
- **The AI's stance** (`te_io_why_relief`) is +30, +5 with War Crimes Forbidden, +15 with a law that keeps all three conventions, -50
  under Total War, and -25 for a country without Modern Nursing. So it grows as the technology spreads.
- It acts against nobody (`te_io_opposes`, `te_io_threat`).

## Appeals

Six months after the last one (`te_io_rc_gap`), the country with the most people in struck states gets an appeal for a year, member or
not, if they are 100,000 or more and it has had none for three years (`te_io_rc_look`). A state is struck by severe
starvation, a disease outbreak, an earthquake or tsunami, a flood, cyclone or wildfire, or city damage of 10% in the air war
(`te_io_rc_struck_1` to `_5`). The states are marked when it opens (`te_io_rcs`), so relief outlasts the disaster itself.

- **The need** is 5% of what the people struck would earn in a year as average members (`te_io_rc_need`). A member's share is its
  economy's part of that, at most 0.05% of GDP a year (`te_io_rc_most`). Measured this way it means the same in 1870 and 2070.
- **What a member gives** (`te_io_rcl`): nothing, its share or double. A giver has +1% prestige, or +2% for double, twice that while it
  keeps all three conventions, and gains 1 or 2 relations a month with the country helped. The charge is `te_io_mod_rcd`, in the budget's
  International Organizations row. An AI settles it afresh each month (`te_io_rc_ai_gives`). It gives nothing to an enemy, rival or country it is at -50 with, and double at +50,
  less by degrees as its debt passes half its credit limit and nothing at the limit or in default (`te_io_sa_means`, the space agencies' rule).
- **Forgiveness** (`te_io_mod_rcf`, owner 2027-01-01): a member's infamy decays 10% faster while it is set to give its share and 20% for
  double, between appeals too, and half that under Total War (`te_io_rc_mercy`). It follows the choice at once. While the member isn't
  paying for an appeal, it is held to what it gave the last one on average (`te_io_rc_record`, noted each month by `te_io_rc_note`), so double
  between appeals and nothing during them earns nothing. A member that no appeal has asked yet has its choice. An AI's cut for debt
  lowers it in proportion, since both read `te_io_rc_giving`.
- **Relief** (`te_io_rc_relief`): up to -30% deaths in the marked states, times how much of the need is met (`te_io_rc_met`). It lasts two
  months and is renewed each month in the country's own event, so a lost state needs no cleaning up. Its size is kept on the state as
  well as the country (`te_io_v_rcm`), since the engine reads it there; the end of an appeal takes both away (`te_io_rc_unfeel`).

## Conventions

| | Adopted | Laws that keep it |
|---|---|---|
| 1 The wounded | at the founding | all but Total War |
| 2 Prisoners | by motion 10 | War Crimes Forbidden, Humanitarian Regulations, Limited War |
| 3 Civilians | by motion 10, after the second | Humanitarian Regulations, Limited War |

`te_io_rc_level` is how many a country's law keeps, `te_io_rc_kept` how many of those adopted. Only a member that keeps the next one may
move it. A member that keeps it already leans for it by 30; one, two or three steps short is -5, -25 or -45 (`te_io_rc_view`).

- **Kept:** +3% recovery for each, times `te_io_power_7` (the rules' strength x members / (members + 6)); with two, 10% less war
  support lost in battles.
- **Short:** the laws that keep the first one it lacks are 10% likelier to pass, from the adoption on. After five years, -2% prestige for
  each it lacks. Nobody is put out for being slow.
- **Total War:** +25% infamy generation, and a vote on the seat each year it is at war (`te_io_rc_year`).
- **Bombing cities** ([air_war.md](air_war.md)): half as much infamy again (`te_io_rc_bombs` in `te_aw_cities_infamy`) and a vote on the
  seat, both through `te_io_rc_accuse`, which puts a member before the others at most once a year.

## The Host

The founder first (`te_io_rch`), with +15 prestige. A host that is at war or has left hands the seat to the member at peace that suits it best
(`te_io_rc_host_fit`: small, little infamy, outside any bloc, literate). With all of them at war the seat stays empty.

## The AI

A country at peace that is no great power and not under Total War may found it (`te_io_rc_ai_would`). One outsider with Modern Nursing asks for a
seat each month while nothing is before the members (`te_io_rc_welcome`). As the mover it proposes the next
convention when it keeps it. It never moves to expel a member for bad relations here.

## Tuning

The head of `te_io_relief_values.txt`, and the unit figures in `te_io_modifiers.txt`; `test_te_io_relief.py` holds the page's words to them.
`debug.log` has `TE_ORGANIZATIONS appeal`, `relief_host` and `convention_adopted`.
