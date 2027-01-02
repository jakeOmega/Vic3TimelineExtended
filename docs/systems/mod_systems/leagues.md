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
| 5 Peace | none: has opened no war for ten years | none | nothing | 606 |
| 6 Socialism | Council Republic, Command Economy or Cooperative Ownership | 7 | Socialism | 607 |
| 7 Free Enterprise | 3 points of free enterprise laws (below) | 6 | International Trade | 608 |
| 8 Abolition | Slavery Banned | none | nothing | 609 |
| 9 The Vote | Universal Suffrage (or Liquid Democracy) and Women's Suffrage (or Protected Class) | none | nothing: the laws take their own | 611 |
| 10 Free Trade | Free Trade | none | International Trade | 612 |

A godly league is for one faith, its founder's (`te_io_lg_f`), and counts and speaks to countries of that state religion alone
(`te_io_lg_kin`). Name 605 is the Holy Alliance, 610 the fallback where a name is taken.
Peace goes by conduct, and has a section of its own below; the sections before it are about the others.

**Free enterprise is a score** (`te_io_fe_points`; the owner asked on 2027-01-01 that Interventionism can qualify): Laissez-Faire 2, and 1 each for Interventionism, Free Trade, Commercialized Agriculture, Freedom of Contract
or Trust Busting, and Private Health Insurance; 3 are needed (`te_io_fe_need`), and a socialist law leaves none. The list is the concept `concept_te_free_enterprise_points`, which the texts link. By the starts' laws that is 6 small trading states in 1836 (Britain joins them with Free Trade), 20 countries in
1946 with the United States, Britain and the Low Countries among them, and 56 in 2026. Its campaigns and tide push five of the laws: not Interventionism, which would undo Laissez-Faire, nor Trust Busting.

**Abolition starts ahead.** Slavery Banned holds over about 61% of the world's people in 1836 (China, Russia and most of Europe), so it wins at 95% if it began at 80% or less. Once it has won (`te_io_lg_freed`), or with under ten
slave-holding countries left, the AI founds no other (`te_io_lg_slaves_left`).

**Not built:** self-rule for colonies, climate and the rest of the ideas doc. Every figure is a first proposal, and causes 6 to 10 have not been seen in game (2027-01-01).

**Files:** `te_io_league_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`), the modifiers at the end of
`te_io_modifiers.txt`, `te_io_events.9`, `te_io_peace_*` with `te_io_peace_events` and `test_te_io_peace.py` for cause 5, the mark in `common/history/extra_history.txt` and `test_te_io_league.py`.

## Seats

- **The law is the seat** (`te_io_may_sit`). Who gives it up is out within the month; a player is told first (`te_io_lg_lapse`).
- **No influence**, and the door is open by default. The other rules are the founder's as usual.
- **Members** have +3 legitimacy, and the rival cause's laws are 10% less likely to pass there, times `te_io_power_6`: the rules'
  strength x members / (members + 6). Only the best league of a cause counts. A cause without a rival has the laws it stands against instead: the four kinds of slavery; Autocracy, Oligarchy and Single-Party State;
  Mercantilism, Protectionism and Isolationism.
- **The legitimacy is a modifier of its own** (`te_io_mod_lgl`), from the strongest of a country's leagues: a Western country of 2026 could sit in six.
- **The AI's stance** adds what its government thinks of the law (`te_io_lg_view`, +15 liked, -30 disliked) and, for a Catholic godly
  league, its Standing with Rome (`te_io_lg_rome`, -10 to +10).
- **Two leagues for one cause** clash as two of one purpose do; two for different causes don't (`te_io_lg_same`).

## Campaigns

Motion 5, acting against a country, is here a campaign in it, for 60 months or until it takes the law (`te_io_lg_month`). The target is
an outsider without the law, not decentralized or insignificant (`te_io_lg_target`), and need not be a rival. The movements there that
want the law have +25% support, the law is 10% likelier to pass, and prestige falls by 3%, all times `te_io_lg_push`: strength x the
members' share of the members' and target's GDP together. Each member pays a thousandth of its GDP a year (`te_io_mod_lgc`, in the
budget's International Organizations row) and loses 15 relations with the target.

The window's button is a second one on the same row (op 5 of `te_io_row_sgui`), since op 3 is hidden for a league.

## The Tide and the End

- `te_io_lg_tally`, once a year and at the founding: the share of the world's people and economy under the law, and their mean `te_io_lg_w`.
- **The tide**: while a league stands, its law is 1% likelier to pass for each 5% of the world won, 15% at most, in every
  country without it (`te_io_events.9`, a country's own event because `add_modifier` reads its multiplier against ROOT).
- **It closes at 90%** (`te_io_lg_close_at`) if it began at 60% or less (`te_io_lg_close_from`); `te_io_lg_at` and `te_io_lg_from` give a cause's own. A league for a law most of the world
  already has guards it instead and never closes. Each member then has +10% prestige for ten years, twice that after ten years in a
  league for the cause, three times after twenty (`te_io_lg_honor`).

## The League for Peace

Cause 5 (`te_io_is_peace`), asked for by the owner on 2026-12-30. `te_io_peace_effects.txt` lists its variables.

- **The seat is conduct** (`te_io_lg_holds_5`). `on_diplo_play_war_start` notes who opened a war (`te_io_pm_w`, on whom; `te_io_pm_y`, the year, set again when the last it opened ends), league or
  none, so that one founded later knows. What counts is `te_io_pm_attack`: not a civil war, a subject's bid for freedom, a unification or a UN mandate. Wars from before the patch don't count.
- **The promise** is the mark of Renunciation of War (`te_io_mod_pmb` carries `country_te_renounced_plays_bool`), so the two scripted rules on plays and the mod's own plays already obey it. To attack, a
  member leaves first. A war some event opens for it costs the seat within the month.
- **At home** (`te_io_mod_lg5`, times `te_io_power_6`): +3 legitimacy, the anti-war movement +25% support, Intelligentsia +1, Armed Forces -2, and losses cost 10% more war support.
- **The AI** wants in with a pacifist or humanitarian in power (+15) and not with the Armed Forces or a jingoist in it (-30); great powers -20, major powers -10 (`te_io_pm_view`; at +10 for the others, 102 countries sat in it within three months, seen in game 2027-01-01).

**A congress.** When a play opens that is such an attack, one league with 3 members or more may call both sides together, once a year. A player with a seat is asked to host (three days in), else the
leader, else any member. Each side answers two weeks later, in `te_io_peace_events.2`. If both come, `end_play` ends the crisis with nothing won, and a five-year truce follows; an AI comes with 50% between equal armies, less when
stronger, 20 more when attacked (`te_io_pm_yes`). Who stays away pays for two years (`te_io_pm_refused`), and the host gains or loses prestige by how it went. An answer after war has begun changes nothing (`te_io_pm_sits`).

**A campaign** is motion 5 as for every league, but only in a country fighting a war it opened or one with nuclear warheads (`te_io_pm_cause`). It ends when neither is so, or after five years as any campaign. Beside `te_io_mod_xlg5` it takes 0.5 war support, times `te_io_lg_push`, at each step in that war
(`te_io_pm_tire`), which works before there is an anti-war movement. An AI member leans 15 more toward one against an attacker than in
another league (`te_io_op_need`), and picks an attacker before a country that only has warheads.

**Warheads** (2027-01-01, the owner's suggestion). The league's members without warheads raise the nuclear taboo's target by their `nd_taboo_rank_weight`, 5 at most (`te_io_pm_taboo`, as the Church's word does). A country with
warheads may sit in the league; it adds nothing to the taboo, and as a member it can't be campaigned against.

**The long peace.** `te_io_pm_q` counts the months without a war between two great powers, from the founding. From ten years each member has 1% prestige, and 1% more a year up to 15% (`te_io_pm_honor`). Such a
war sets the count to 0. The league never closes, and has no tide.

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
