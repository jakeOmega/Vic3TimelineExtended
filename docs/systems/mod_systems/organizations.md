# International Organizations

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and Design

**What it is:** standing organizations beside the power blocs, of which a country can join several, whatever bloc it is
in: NATO, the Commonwealth, the Arab League, the European Community, OPEC and the Non-Aligned Movement are the models. A
power bloc is one leader's sphere with one membership a country; an organization has members with a vote each, one
purpose and a charter.

**Off by default.** The game rule `te_organizations_rule` starts disabled (the owner, 2026-12-25: new systems may merge
behind a default-off rule until they are ready). Everything reads it through `te_io_on`, written against the *enabled*
setting, so no game runs the system unasked. Off, the pulses' triggers fail on the rule and nothing else is evaluated.

**Rules of thumb.** Soft limits, not gates: an outsider may apply to any organization and is only much less welcome, and
the number of seats is limited by influence, not by a cap. Nothing goes by date: technology opens founding, and the AI
decides by relations, need and rivalry.

**Files:** `te_io_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`, `scripted_guis`,
`customizable_localization`, `static_modifiers`, `messages`, `modifier_type_definitions`), `events/te_io_events.txt`, the
alert `te_io_vote_open`, `gui/te_organizations.gui` and `test_te_organizations.py`. Every variable is listed at the head of
`te_io_effects.txt`.

## Purposes and What They Give

| Purpose | Founding takes | Bonus for each point of strength | Asked of members |
|---|---|---|---|
| Defense | Multilateral Alliances | +2% unit defense, +5 maneuvers | stand with a member under attack |
| Trade | International Exchange Standards | +5% trade advantage, +5% trade capacity | nothing |
| Consultation | Pan-Nationalism | +3% prestige, +5% infamy decay, +10% speed of improving relations; members' relations rise 1 a year, to 50 | nothing |
| Producers | International Exchange Standards | the good's highest export tariff +10% and +5% export advantage for each step of the agreed duty | nothing |

- **Strength** (`te_io_power`) is the charter's level, 1 to 3. Trade multiplies it by share / (share + 0.1) of world GDP,
  consultation by members / (members + 6).
- **Only the best organization of each purpose counts** (`te_io_refresh`), so a second one for defense adds obligations
  and no bonus. Duties count for each good.
- **A seat costs 50 influence** (`te_io_mod_seat`) and each charter level past the first 25 authority (`te_io_mod_charter`).
- **For whom** (`te_io_fits`): a region, the founder's heritage, its former empire, countries outside any bloc, anyone; a
  producers' organization is for the ten largest makers of its good, and each good has one organization at most.
- **The name** (`te_io_name_pick`, `te_io_name`) follows purpose and circle, with the founder's adjective where the proper
  name is taken.

## Votes

One motion at a time (`te_io_motion`): admit, deepen, loosen, expel, raise or lower the duty. One vote a member. AI
members vote as it opens, by `te_io_opinion`; with no player left to vote it is settled at once, otherwise within three
months. More for than against carries it, or two for each one against to deepen the charter or expel (`te_io_needed`).
The next motion waits one month after an admission, six after anything else carried, three after a defeat. The second
level of the charter takes Multilateral Alliances or International Exchange Standards, the third Intergovernmental
Organizations, in the country that moves it.

## A Member Is Attacked

`te_io_play_opened` (`on_diplomatic_play_started`) asks every other member of the target's organizations for defense,
once each, unless the country that opened the play is a member of the same organization. An AI member answers by
`te_io_call_chance`: relations with both sides, and 30 more for each charter level past the first. A player is asked by
`te_io_events.2`. Who answers joins the play (`add_target_backers`), or the war if it has begun (`join_war`). Staying out
costs 5 relations at the first level, 25 and `te_io_forsaken` (-10% prestige for five years) above it. A member that goes
to war with another loses its seat in every organization they share but a producers' one (`te_io_war_opened`). Civil
wars call nobody.

## The AI

- **Founding** (`te_io_ai_found`): 3% a month for a great power, 2% for a major, 1% for a minor. It picks a purpose and
  a circle, draws up a draft and sounds out every country it is for; two must be willing (`te_io_stance` of 30).
- **Stance** (`te_io_stance`): half the average relations with the members, +20 or -40 by fit, need (each rival is worth
  15 toward defense, a rich market up to 25 toward trade), less 40 for a like organization already joined, 60 without
  the influence, 60 under Isolationism, 40 for a common defense led from another bloc and 200 at war with a member.
- **Members** move something about one idle month in four, mostly to let in a country that wants in, and leave at a
  stance of -15 or less.
- At most fourteen organizations (`te_io_max`); one with a single member left ends.

## State and Pulses

The global `te_io_store` is a container listing every organization; an organization is a container whose list `te_io_m` is
the one record of its members. `te_io_month` drops members that died or lost their own foreign policy, settles votes, lets
the AI act and puts each member's modifiers right, setting one again only when its size changes. Members get the
modifiers through variables (`te_io_v_*` now, `te_io_a_*` applied), since `add_modifier` reads a `var:` against ROOT.

- **A revolution's winner** takes the old government's seats and its place as founder (`te_io_repair_after_civil_war`):
  lists aren't inherited.
- **Switched off mid-game**, the next month ends every organization and takes the modifiers off (`te_io_teardown`).
- **A companion mod's starting organizations:** in the founder's scope set `te_io_pk` and `te_io_pb` (and `te_io_pg`), run
  `te_io_store_make` and `te_io_draft`, clear and refill `te_io_w` on `scope:te_io_o` with the members wanted, and run
  `te_io_activate`. The 1946 start's NATO, Commonwealth and Coal and Steel Community are its own and don't use this.

## The Window

`te_organizations_popup` (`te_popup` = `organizations`) opens from the Nation tab's International section and the alert
Vote Open: the list on the left, the chosen organization's page beside it, and the founding page (`te_io_page` = `found`).
A page is the one item of a list on the player (`te_io_view`, `te_io_dl`), because a container becomes a data context only
as a list's item. Its rows are containers drawn again by `te_io_show` each month and after each press. Notices and events
can't reach a container by name, so `te_io_ev_set` copies what they say to the player's `te_io_ev_*`.
