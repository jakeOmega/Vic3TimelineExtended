# Leagues for a Cause

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What a League Is

An international organization ([organizations.md](organizations.md)) whose members share a law and work to spread it: purpose 6, with
no other purpose beside it, and basis 8. It uses the same container, window, rules, votes and AI. `te_io_is_league = yes` asks an
organization, and `te_io_lg` says which cause:

| Cause | The law (`te_io_lg_holds_<n>`) | Rival | Founding takes | Name |
|---|---|---|---|---|
| 1 The Old Order | Monarchy | 2 | nothing | 601 |
| 2 The Republic | Presidential or Parliamentary Republic | 1 | Democracy | 602 |
| 3 A Godly State | Theocracy, or State Religion with Religious Schools | 4 | nothing | 603 |
| 4 Separation of Faith and State | Freedom of Conscience or Total Separation | 3 | Rationalism | 604 |

A godly league is for one faith, its founder's (`te_io_lg_f`), and counts and speaks to countries of that state religion alone
(`te_io_lg_kin`). Name 605 is the Holy Alliance, 610 the fallback where a name is taken.

**Not built:** a peace movement, which the owner asked for and which admits by conduct and not by law, and the other causes of the
ideas doc. Every figure is a first proposal, and none of it has been seen in game (2026-12-30).

**Files:** `te_io_league_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`), the modifiers at the end of
`te_io_modifiers.txt`, `te_io_events.9`, the mark in `common/history/extra_history.txt` and `test_te_io_league.py`.

## Seats

- **The law is the seat** (`te_io_may_sit`). Who gives it up is out within the month; a player is told first (`te_io_lg_lapse`).
- **No influence**, and the door is open by default. The other rules are the founder's as usual.
- **Members** have +3 legitimacy, and the rival cause's laws are 10% less likely to pass there, times `te_io_power_6`: the rules'
  strength x members / (members + 6). Only the best league of a cause counts.
- **The AI's stance** adds what its government thinks of the law (`te_io_lg_view`, +15 liked, -30 disliked) and, for a Catholic godly
  league, its Standing with Rome (`te_io_lg_rome`, -10 to +10).
- **Two leagues for one cause** clash as two of one purpose do; two for different causes don't (`te_io_lg_same`).

## Campaigns

Motion 5, acting against a country, is here a campaign in it, for 60 months or until it takes the law (`te_io_lg_month`). The target is
an outsider without the law, not decentralized or insignificant (`te_io_lg_target`), and need not be a rival. The movements there that
want the law have +25% support, the law is 10% likelier to pass, and prestige falls by 3%, all times `te_io_lg_push`: strength x the
members' share of the members' and target's GDP together. Each member pays a thousandth of its GDP a year (`te_io_mod_lgc`, in the
budget's Cultural Hegemony row) and loses 15 relations with the target.

The window's button is a second one on the same row (op 5 of `te_io_row_sgui`), since op 3 is hidden for a league.

## The Tide and the End

- `te_io_lg_tally`, once a year and at the founding: the share of the world's people and economy under the law, and their mean `te_io_lg_w`.
- **The tide**: while a league stands, its law is 1% likelier to pass for each 5% of the world won, 15% at most, in every
  country without it (`te_io_events.9`, a country's own event because `add_modifier` reads its multiplier against ROOT).
- **It closes at 90%** (`te_io_lg_close_at`) if it began at 60% or less (`te_io_lg_close_from`). A league for a law most of the world
  already has guards it instead and never closes. Each member then has +10% prestige for ten years, twice that after ten years in a
  league for the cause, three times after twenty (`te_io_lg_honor`).

## The Holy Alliance

A new game of 1836 has one from its first month: Russia, Austria and Prussia, since 1815. `te_io_lg_holy` is set for 100 days in
`extra_history.txt`, which the companion starts replace, so those and older saves don't get it. It is an ordinary league for the old
order: other monarchies may apply, and it goes if they leave.

## The AI

It founds a league only for a law it has and its government likes, and one per cause (per faith for a godly state). As the mover of a
league it proposes a campaign, first where the rival cause holds and never where its own relations are 20 or more. The more
of its credit limit it owes, past half, the more it votes against the cost (`te_io_sa_means`), up to 60 points.

## Tuning

`te_io_power_6`, `te_io_lg_push`, `te_io_lg_tide`, `te_io_lg_close_at` and `te_io_lg_close_from` in `te_io_league_values.txt`; the unit
figures in `te_io_modifiers.txt`. The page states them through `te_io_show_6_*` and `te_io_show_push_*`; the tide's and the close's are
written in `te_io_lg_line_tt` and `te_io_lg_line_*`, which the tests compare.
