# World Events and the World Prize

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and Design

**What it is:** one window for whatever the world holds on a schedule. A ten-year calendar, a card each for the World's
Fair, the Olympic Games, the World Cup and the World Prize, and the records of past hosts and winners. The three hosted
events and their rules are Cultural Hegemony's ([`cultural_hegemony.md`](cultural_hegemony.md) § World Events); the
prize is the second step of [`luminaries.md`](luminaries.md). Approved by the owner on 2026-12-22 from a mock-up.

**The owner's rulings (2026-12-22):** the prize is named after someone in the game, and its founding is an event every
player sees; the scheduled events share one place, which should serve as a template for more; the line between what is
held and when bids open is prominent; an event that lets a player send a prize back must show why they would. A setting
for how often award events show (always, only when we win, never) waits for play-testing.

**Files:** `te_world_event_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`,
`scripted_guis`, `customizable_localization`, `static_modifiers`, `messages`), `events/te_world_prize_events.txt`, the
alert `te_we_bids_open`, `gui/te_world_events.gui` and `test_world_events.py`. Prefixes: `te_wp_` the prize, `te_we_`
the window, `te_wr_` a record, `te_wy_` a year of the calendar. Every variable is listed at the head of
`te_world_event_effects.txt`.

## The World Prize

- **Founding** (`te_wp_found`). Once any country knows Mutual Funds, each month in which one of the world's large
  companies (`te_wp_co_size` 6 or more) has an executive of 60 or more, a 5% chance that the head of the largest such
  company dies and leaves the fortune to a prize. The prize takes the founder's last name, and its seat is the
  company's capital, for +2% prestige on whoever owns that state. The first award falls in the first December at least
  six months off.
- **The founder is never killed.** A dead character is deleted, and the name with them. A successor is appointed with
  `set_character_as_executive`, and the founder is made immortal and sent to the void. `te_wp_name` falls back to the
  company's name, then to "The World Prize". The self-check `te_wp_founder` reads the name five years on.
- **Awards** every 24 months, Science, then the Arts, then Peace.
- **Points.** A luminary with five years of work gets a point a year (at most 40), up to 20 for the country's strength
  in their field, 5 if home holds the seat, 20 if lobbied for. For Peace, rulers at peace count their country's deeds
  (`te_wp_deed`: a war ended by agreement 10, warheads given up 30, a country freed 20; at most 60, 0.25 off a month)
  less half their infamy. The best five make the short list and the draw goes by points (`te_wp_award`).
- **Lobby the Jury:** 100 Soft Power, once an award, for our best candidate. AI countries with 300 in hand and a fair
  chance do so six months out.
- **A win:** the winner's bonus counts double (`te_wp_won`, read by `te_lum_count_one`), every other country's appeal
  to them rises by 10, and their country gets +5% prestige for four years.
- **An awkward win** (`te_wp_awkward`): Outlawed Dissent or Censorship, a people we don't fully accept, or a pacifist
  or humanitarian winner while we are at war. Accepting also costs 10 legitimacy for four years. Refusing keeps the
  legitimacy and forgoes the rest, upsets the Intelligentsia and takes 20 off our appeal to them. Any other win offers
  no refusal, since there would be no reason for one.
- **Living people** a start places carry `te_wp_plain`: they win like anyone, but never awkwardly, and the event's flavor
  isn't in their voice.
- **Who is told** is decided in one place, the end of `te_wp_give`: the winner's player gets an event, every other
  player a feed message. The setting the owner may want goes there.

## The Window

`te_world_events_popup` (`te_popup` = `world_events`) opens from the Cultural Hegemony tab, the Nation tab's Luminaries
section and the top-bar alert Bids Open. It reads `GetPlayer` only.

- **The store.** `global_var:te_we_store` is a script container that holds the lists: `te_we_years` (ten containers,
  one a year), `te_we_shown` (records, newest first, 60 at most), `te_we_past_1` to `_4` (each card's last three) and
  `te_we_bid_<event>`. `te_we_month` rewrites it monthly. `te_we_ready` guards every read before the first month.
- **The clock.** `te_we_month_on_action` (`on_monthly_pulse`) ticks the hosted events (`ch_we_monthly`), then writes the
  calendar. It marks no call for an event whose host is chosen, however far off. The Fair and the Games are founded once any country knows Mass Media (the Electric Telegraph under the early
  unlock), when Cultural Hegemony can open and someone can bid; until then a card says what it waits for.
- **A card's state** is a script value: `te_we_<event>_mode` (0 not founded, 1 waiting, 2 bids open, 3 another host
  builds, 4 we build, 5 our year; the Games also 6, a host will be drawn since nobody can bid yet) and `te_wp_mode` (0 off, 1 waiting to be founded, 2 founded).
- **Bids** are placed here (`te_we_bid_sgui`). The events that used to call for bids are gone: the alert asks, unless
  the standing instruction says Never or Modest Bid. Those who bid hear the result in `ch_world_events.5`; the rest get
  the feed message `te_we_host_chosen_<event>`.
- **Records** (`te_we_log_add`) keep the country and the winner with flags for whether each still exists
  (`te_wr_c_ok`, `te_wr_who_ok`), so a dead winner's row falls back to their profession.

## Adding Another Event

Give it a `te_we_card` beside the four with the same groups (header, bar, one group a state, footer), a `_mode` value, a
line and a chip in the custom loc, a mark on the calendar (`te_we_mark`), a list number for its past, and a `CODE` for
its records. A hosted one also needs its `ch_we_tick` line.
