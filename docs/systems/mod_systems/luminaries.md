# Luminaries

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and Design

**What it is:** named scientists, artists, stars and pioneers, as characters. A country with good schools produces the
first two, a rich, populous one the third and a great deed the fourth, each gives the country it lives in a small bonus, and each leaves for a country that suits it better. The player keeps ours by fixing
what drives them away, and invites others' with Offer a Chair. Approved by the owner on 2026-12-22 from a proposal and
a mock-up. The World Prize is the second step ([`world_events.md`](world_events.md)), the
public stands the third, stars the fourth and pioneers the fifth (both approved 2026-12-23 from
[a proposal](https://claude.ai/artifact/L4e3CqCuExRLtxyeiJsnsT)).

**The owner's rulings (2026-12-22):** a country's strength in a luminary's field draws them; the panel uses the game's
own modifier names; the biggest reason for leaving is named as such; an offer can be paid in money or in Soft Power,
and the money price is never a share of GDP; no event tells of a departure, only a top-bar alert.

**Files:** `te_lum_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`,
`scripted_guis`, `customizable_localization`, `messages`), `common/character_roles/te_luminary_roles.txt`, the
modifiers `te_lum_scientists`, `te_lum_artists`, `te_lum_stars`, `te_lum_pioneers` and `te_lum_astronauts`, the alert `te_lum_leaving`, `gui/te_luminaries.gui`, and
`test_luminaries.py`. Every variable is listed at the head of `te_lum_effects.txt`.

## Who Appears

- **Weight.** Once a year each country gets a weight for scientists and one for artists (`te_lum_weight_sci`,
  `te_lum_weight_art`): literate people against 20 million, times literacy, times up to 3 for university or arts
  academy levels (25 levels double it). Free speech law moves the artists' weight.
- **Chance.** A country's yearly chance is its share of the world's weight times `te_lum_world_births` (130%), at most
  40%, split between the two kinds, each then 25% lower for each luminary of the kind over the country's room, the next one
  counted. So numbers settle by themselves, and a great power doesn't hold them all. The month's roll is split in two (`te_lum_roll_high`, `te_lum_roll_low`), so no fraction reaches a `chance`.
- **Room** (`te_lum_room_now`, stored yearly as `te_lum_rm`): how many of each kind, stars too, a country has before the
  25% cut starts, by its literate people. Each step costs much more than the last (owner, 2026-12-26, after Krakow won as
  many World Prizes as a country of 211 million). It also spares the strength in their field, so a large country keeps
  and draws luminaries better, and their World Prize points are higher.

  | Literate people | Under 1 million | 1 million | 5 million | 25 million | 100 million | 250 million |
  |---|---|---|---|---|---|---|
  | Room for each kind | 0 | 1 | 2 | 3 | 4 | 5 |

- **The person.** Culture, religion and home state come from a random pop of an educated profession, so a people kept
  out of school yields nobody. The interest group is the Intelligentsia. Scientists lean pacifist or humanitarian (10%
  each), 5% are made jingoist and, with Pan-Nationalism, 3% ethno-nationalist; every other ideology stays possible. 15% are women.
- **The start.** A new 1836 game opens on 25 real people (`te_lum_world_1836`, `common/character_templates/te_lum_templates.txt`), whom the owner approved on 2026-12-23
  ([the list](https://claude.ai/artifact/4ezhW4MK8jbyBeCf7u1o1u)): their own names, birth dates, professions and home
  states. None is a character of the base game's own. They live by the same rules as everyone, and generated people
  take over as they die. A rule switched on later rolls eight years of births at once instead (`te_lum_world_start`).

## Field Traits

Each luminary carries a trait for their job (`te_lum_trait_<field>`, `common/character_traits/te_luminary_traits.txt`;
the owner asked for them on 2026-12-27), named "Luminary: Physicist" and so on, because the base game has its own
Engineer and Explorer. `te_lum_trait_give` adds it when they appear, and monthly for those of an older save;
`te_lum_trait_clear` takes it back when they retire or the rule goes off. The trait holds no modifiers, since a trait's
own reach the country only from a ruler. Its text gives the field's bonus to the country they live in, a modifier a
field (`te_lum_field_<field>`), on top of what their kind gives. One counts 1, a World Prize laureate 2, one Kept In 0.5
(`te_lum_worth`); `te_lum_fd_<field>` is the country's sum.

**Each further scientist counts for less** (2027-01-01, against hoarding them in one country). The first two count in full
and x past them as x / (1 + 0.21x) (`te_lum_falls`, `te_lum_full`, `te_lum_fall_rate`), so research speed is +5%, +10%,
+14%, +17% and +19% for one to five, +25% for ten, and never above +34%. The same holds within each of the six
scientist fields, so ten physicists give +25% production research. It works on the sums, not on each scientist in turn,
because the count runs in the order the player picked for the panel. Artists, stars and pioneers add up in full.

| Field | Bonus | Field | Bonus |
|---|---|---|---|
| Physicist | +5% production research | Composer | +2% influence |
| Chemist | +5% chemical plant throughput | Playwright | -5% radicals from movements |
| Biologist | +3% agriculture throughput | Filmmaker | +3% Cultural Pull |
| Mathematician | +3% bureaucracy | Film star | +5% leverage generation |
| Physician | -1% mortality | Singer | +5% loyalists from movements |
| Engineer | +2% construction efficiency | Athlete | +1 legitimacy |
| Novelist | +5% society research | Explorer | +5% colony growth |
| Poet | +5% assimilation | Aviator | +5% aerospace throughput |
| Painter | +2% Prestige | Astronaut | none beside their +3% Space Race progress |
| Sculptor | +5% tourism throughput | | |

`te_lum_field_size` repeats the figures for the card's hover (`te_lum_gives_tt`), and `test_luminaries.py` holds the
three together. The cards are drawn by `scripts/image_pipeline/gen_luminary_trait_icons.py`.

## Stars

Film stars (job 21), singers (22) and athletes (23), role `character_role_te_star`. Each gives `te_lum_stars`: +3% Mass
Migration Attraction and +3% Cultural Pull.

- **Counted apart.** A new star makes no scientist or artist less likely: each kind has its own room and its own cut
  (`te_lum_left_sci`, `te_lum_left_art`, `te_lum_left_star`).
- **Weight** (`te_lum_weight_star`), once a country knows Film: population against 30 million, times the average
  standard of living above 5, times one plus its fit in Cinema, Music and Sport. The world has `te_lum_star_births`
  (50%) a year, a country at most 25%. The kind is drawn by one part each, plus three for the fit; singers need Mass
  Media. They come from any pop, 40% are women, 20% are made pacifist, and half are in the Trade Unions.
- **Their field** is up to 20 for its size here against the world's most, which is what the specialty counts
  (`ch_sp_cinema_field`, `ch_sp_music_field`, `ch_sp_sport_field`, stored yearly as `te_lum_f_*`), and up to 10 for the
  country's fit in that specialty; both 25% less for each star over the country's room.
- **Athletes** retire ten years after they appear (`te_lum_retire`), and while one lives in a country its bids for the
  Games and the Cup weigh 10% more (`te_lum_athlete`, `te_lum_athlete_bid`).
- **The World Prize** doesn't consider them.

## Pioneers

Explorers (job 31), aviators (32) and astronauts (33), role `character_role_te_pioneer`. A deed makes one:

- **Explorer:** the leader of a base game expedition that succeeded, who stays a commander. Vanilla keeps the leader
  alive and has no hook, so `te_lum_pioneer_month` notes the leader (`expedition_leader_var`) and how many expeditions
  the country had completed (`te_lum_expeditions`) while one is under way, and compares once `on_expedition` is gone.
  It covers the AI's simulated expeditions too, which store the leader nowhere on the country. A second success makes
  their fame new again.
- **Aviator:** the base game's first flight (`first_flight_achievement_check`), then `te_lum_fly_births` (25%) a year
  in the world, shared by GDP among countries between Military Aviation and Rocketry, at most 10% each.
- **Astronaut:** `te_lum_astronaut`, called by the Orbital Flight, Moon Landing and Mars Landing entries when complete.
  The first country's counts double (`te_lum_first`).

**Fame** (`te_lum_fame_now`): +5% Prestige, falling evenly to +1% over ten years from `te_lum_fame`. The country's sum
is `te_lum_b_pio`, laid as `te_lum_pioneers`, 1% a point. Each astronaut adds +3% Space Race progress for life
(`te_lum_astronauts`). They have no field term, and ties to home count 40, so only bad treatment loses one.

**The list of ours** folds away under its header (`te_lum_ours_closed`, open until closed), which still gives their number
and says when one is leaving.

**The overview** names the deeds open to the country (`te_lum_deed_*`), which repeat the `is_shown` of vanilla's
expedition decisions: check them when vanilla changes those.

## Chief Physicist

A physicist (job 1) who isn't a pacifist or a humanitarian (`te_lum_would_build`) adds `te_lum_chief_physicist`, +5% nuclear
program progress, while the program is funded and running (`nuclear_program_is_proliferating`). `te_lum_b_phys` counts
as the other bonuses do, a Kept In one half and a laureate two, and is capped at 2. It goes when they leave. The Nuclear
tab's foreign line takes it out of its figure (`nuclear_program_display_aid_bonus`).

## Appeal and Leaving

`te_lum_appeal` is a country-scope value that reads `scope:te_lum_c`: 40, plus

| Term | Range |
|---|---|
| Strength in their field: levels against the world's most, 25% less for each luminary of the kind over the country's room, themselves counted | 0 to 20 (a star 0 to 30, a pioneer none) |
| Acceptance of their culture | -30 to 0 |
| Free speech: Outlawed Dissent -20, Censorship -15, Right of Assembly 0, Protected Speech +10; half for a star | -20 to 10 |
| Average standard of living | 0 to 10 (a star 0 to 20) |
| Taxes, for a star only: Graduated Taxation -10, Proportional Taxation -5; under the full Tax Code, a dividend tax of 20% and 10% | -10 to 0 |
| A shared language, abroad | 5 |
| War | -10 |
| Ties, where they live | 20 (a pioneer 40) |
| Public stands: +10 or -20 for ten years, in the country that answered one | -20 to 10 |
| World Prize: a laureate, to every country abroad +10; to the country that refused it for them -20 | -20 to 10 |

Home and the best country abroad are read each month and stored on the luminary, term by term, so the panel reads
variables. The best country is searched for once a year for each luminary, or when the last one no longer takes them
(`te_lum_takes`: at peace with home, not decentralized, and its migration law admits them).

Abroad ahead of home makes them **Leaving**, with 12 months to go, but not in their first 24 months in a country
(`te_lum_stay_months`, `te_lum_here`), nor while they rule, command troops or lead an interest group (`te_lum_in_office`),
when they are Tempted at most; within 10, **Tempted**; home under Closed Borders,
**Kept In**, for half the bonus. A World Prize laureate counts for two. Home pulling level ends the countdown. `te_lum_fx_*` store what each fix is worth, and
the panel says which is enough alone.

## Offer a Chair

At most two offers open. The chance is 50%, plus 2% for each point our appeal, with 15 for the chair, is above home's
(5% to 95%). The answer comes in two to six months, and only a yes is paid for: the price of one university level at
our construction prices and 10 relations, or 100 Soft Power. An offer we can no longer pay, or they can no longer take,
lapses with a notice. A refusal bars us for five years. AI major and great powers with reserves in hand make one now
and then, to someone likelier than not to come.

## Public Stands

`te_lum_stand`, in a country's own month, gives a luminary with cause a 4% chance (`te_lum_stand_chance`) of
speaking up. One takes at most two stands in a career (`te_lum_st_n`), and a country meets one in six years
(`te_lum_st_wait`). The AI gets the same events.

| Event | Who, and when | Answers |
|---|---|---|
| `te_lum_stand_events.1` | A pacifist or humanitarian scientist, while the nuclear program is funded | Hear them (program 10% slower, taboo +1), dismiss them (radical academics), revoke their clearance (hurt) |
| `.2` | A jingoist or fascist scientist, with a nuclear program possible | Back them (program 10% faster, taboo -1), decline (they may try again: the stand isn't counted), rebuke them (Armed Forces, hurt) |
| `.3` | An ethno-nationalist or fascist scientist, with a cultural majority or fascist movement | Ignore the politics (movement grows), denounce them (it shrinks and hardens, hurt), an official post (authority, it grows more) |
| `.4` | A novelist, poet or playwright under Censorship or Outlawed Dissent, with a movement in `te_lum_book_movement` | Lift the ban (authority), let it stand (movement famous and angrier), exile them (they move abroad, 50 Soft Power) |
| `.5` | A film star or singer who is no pacifist, at war | Send them on tour (10% less war support lost to casualties until the peace, 5% chance they are killed), keep them home (Armed Forces) |
| `.6` | A pacifist or humanitarian star, at war | Excuse them (5% more war support lost to casualties until the peace), bring charges (radicals, hurt) |
| `.7` | An athlete whose culture we discriminate against, while the Games or the Cup are ours | Promise changes (their culture's acceptance +5 in each state it has a community in, fading, Petty Bourgeoisie), let them stay away (-3% prestige), bar them (their people's radicals, hurt) |
| `.8` | A pioneer whose fame has half faded (five years) | Pay for the next attempt (two university levels: their Prestige goes back to +5%, and the option gives it now, after and once faded, and an astronaut brings +10% Space Race progress for five years), decline (nothing) |

An answer they take well or badly is stored on them (`te_lum_st_c`, `te_lum_st_v`) and is the appeal term
`te_lum_t_stand`; the term can be the biggest reason they leave (`te_lum_why` 6). The modifiers last five years, under
the six between stands, so none meets a copy of itself.

## Pulses and Traps

- **Two pulses.** The global month and year (`on_monthly_pulse`, `on_yearly_pulse`) update the luminaries and touch no
  modifier, because `add_modifier`'s `multiplier` is read against ROOT and those pulses have none. Each country's own
  month is the one place that lays the two bonuses (`te_lum_bonus`).
- **The order of the two pulses is not fixed.** In a game's first month the countries' ran first and found no list, so
  the player's figures and the window's list are written at the end of the world's month (seen in game, 2026-12-22).
- **A creation is finished inside its `random_list` branch** (`te_lum_star_make`, `te_lum_pioneer_make`, `te_lum_birth_kind`, each ending in
  `te_lum_appears`): after the list the saved character is gone. Until 2026-12-23 stars and aviators had no job, an aviator's
  +5% Prestige never faded, and nobody's arrival was announced. `te_lum_job_check` repairs those in a running game.
- **`set_home_state` inside `on_created` did not take** on the one character looked at (NULL_STATE). It now runs on the saved character after the creation, and
  `te_lum_home` checks it.
- **A revolution's winner** inherits the variables and neither lists nor modifiers; its next month lays them afresh.
- **A role of the mod's own** has no archetype and no `career_length`, as vanilla's `character_role_notable`. Whether
  the engine keeps such a character is read by the self-check `te_lum_role_kept`, and a move by `te_lum_move`
  (`docs/testing/luminaries-playtest.md`).
- **Annexation** takes the annexed country's characters with it, luminaries included.
- **Those who died** can't be shown: the panel's list of those who left holds the living only.
- **Switched off mid-game**, the next global month takes the roles off (`te_lum_world_teardown`) and each country's
  month its state (`te_lum_country_teardown`).
- **Icons:** its own, listed in [`../luminaries_gui_icons.md`](../luminaries_gui_icons.md).
