# Political Violence and Counterterrorism

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

The country's side of political violence: how likely an attack is, how frightened people are, how the state fights it and what that costs in trust. Private Actors' organizations ([`private_actors.md`](private_actors.md)) are the groups; this system reads them and never founds one, sets a militancy or picks a victim. Design, with the reasoning and the simulated outcomes: [`2026-12-24-counterterrorism-design.md`](../../superpowers/specs/2026-12-24-counterterrorism-design.md).

**The switch** is the trigger `te_ct_on` (`common/scripted_triggers/te_ct_triggers.txt`), `always = no`: off for the next release (owner, 2026-12-25; it was on for a day from 2026-12-24). Its game rule, Political Violence (`te_political_violence_rule`), is commented out in `extra_game_rules.txt` so that the menu holds no rule that does nothing. To switch the system on, uncomment the rule (run `organize_loc.py`, which brings its texts back from `te_unused`), have `te_ct_on` read it against its disabled setting, so that a game begun before the rule runs the system, and put `disable_evaluation` back on the entry. While it is off no entry opens, nothing computes, Private Actors' exposure chance gains nothing, and the two older terror events (`social_tensions_events.1`, `society_technology_events.11`) fire as before; while it is on they stand down.

Files, all `te_ct_*`: triggers, `common/script_values/te_ct_values.txt` (every figure), `common/scripted_effects/te_ct_effects.txt`, modifiers, the panel's scripted GUIs, bars, the net in `common/on_actions/te_ct_on_actions.txt`, and the entry `je_te_political_violence`. Tests: `test_te_ct.py`.

## The Three Meters

Country variables, 0 to 100, moved by the entry's monthly pulse (`te_ct_month`).

| Meter | Rises | Falls | At 100 |
|---|---|---|---|
| Threat (`te_ct_threat`) | a tenth of the way to `te_ct_threat_target` a month | the same | the chance of a cell's attempt is 12% a month |
| Public Fear (`te_ct_fear`) | attacks | 6% of itself a month | Legitimacy −15, tourism −40%, and Extraordinary Powers cause a third of their Resentment |
| Resentment (`te_ct_resent`) | harsh policy | 3% of itself a month | movement activism +0.05, 25 points on the Threat target |

**The Threat target** adds the groups (2, 7 and 15 points for an organization at Militant, Underground and Armed, at most 55 together; with Private Actors off, 7 and 15 for a movement at activism 0.5 and 0.75), the foreign money those groups take (at most 10), radicals (0.5 a percent, at most 15), arms left by a decolonization war (`decol_arms_leak`, at most 10), states taken in a bitter peace (`te_ins_bitter_peace_modifier`, proxy_war.md: 2 a state, at most 10, nothing while that system is off), networks abroad (at most 20), a quarter of Resentment, and the doctrine's own reduction. An organization in an open uprising is left out: that is a war.

**Guarded reads.** Every variable is read through a `te_ct_v_<name>` value that answers 0 while it is unset. Private Actors' marks outlive its rule, so `te_ct_mv_is_org` asks `te_pa_on` first.

## Attacks

- **An organization's own** (Private Actors' verbs) keep their effects there. The pulse counts those since the month it last read (`te_ct_seen`) and adds 10 Fear for each. It counts by month stamp because a country's pulse is 30 days, so a calendar month can hold none or two.
- **A cell's.** With an Underground or Armed group at home, or networks abroad behind a Militant one, the chance of an attempt each month is Threat × 0.12%. The cause is drawn by the strength of the causes at home, then the attempt is foiled at the Foil Chance or strikes an incorporated state drawn by size and turmoil. Foiled: Fear +2. Minor, serious, major: Fear +6, +15, +30, and a year's mark on the state (`te_ct_struck_<size>`). None is major before Dynamite.
- **Causes** 1 to 5 (`te_ct_mv_cause`): the revolutionary left, the radical right, nationalists, religious militants, single causes. The text names a cause and never whose. No file of the system reads a culture, a faith or a homeland, and `test_te_ct.py` keeps it so.

Text stays at the level of newspapers and cabinets. It never describes means, materials or method.

## Networks Abroad

Causes cross borders. The global month (`te_ct_world_month`) sums each cause's strength over the world: 1 for an Underground group, 3 for an Armed one. A country then reads the causes it has at home, at Militant or above (`te_ct_read_networks`):

points = min(20, the sum over those causes of (the world's strength − its own + its neighbors') × 0.25 × connection) × (1 − 0.25 for each partner)

- A neighbor's strength counts twice, once in the world's and once by itself: the **safe haven**.
- **Connection** is 0.25, and 0.25 more for each of `mass_media`, `television_broadcasting` and `social_media`. A wave rises out of the world's own condition, and none has a date.
- **Partners** are the country's Security Cooperation treaties (`te_security_cooperation`), three at most. Each also adds 3 to the Foil Chance. The month's reading counts them, so the article carries no modifier.
- With networks abroad a country can have cells while its own groups are only Militant. The draw of a cell's cause gives them a small weight (`te_ct_weight_<n>`).
- Sponsors are not a new action: a foreign service pays a group through Private Actors' Foreign Backing or Covert Warfare, and the money shows in Threat.

## The Doctrine

One of four (`te_ct_doctrine`) and an Effort of 0 to 3. **Readiness** (0 to 100) moves toward Effort × 33 at 4 a month, 10 upward for Extraordinary Powers; strength is Readiness ÷ 33. A change of doctrine keeps a quarter of Readiness.

| Doctrine | A point of strength | Resentment a month | A level costs |
|---|---|---|---|
| 1 Protection | Foil +8, Fear from attacks −15%, milder strikes | none | a quarter of an institution level's bureaucracy |
| 2 Intelligence | Foil +12, Fear from attacks −5%, organizations' exposure chance +4 | +0.3, doubled under Guaranteed Liberties or Strong Privacy Rights, halved under Intrusive Surveillance | a quarter of an institution level's bureaucracy, 15 authority |
| 3 Extraordinary Powers | Foil +6, Threat target −10, Fear falls 2% a month faster | +1, less with Fear | 40 authority; 3 Legitimacy under Right of Assembly or Protected Speech |
| 4 Reconciliation | Threat target −6, Resentment falls 1% a month faster | −0.3 | three eighths of an institution level's bureaucracy; −1 approval from three interest groups while Fear is 30 or more |

- The bill is on the **higher** of Effort and strength (`te_ct_bill_level`), so an idle doctrine can't be kept ready for free.
- The Foil Chance starts at 10 plus Private Actors' `country_org_exposure_add`, held to 0 to 30, and never passes 80. Intelligence's exposure points are a term of their own in `te_pa_org_expose_value` (`te_ct_expose_term`), not a `country_org_exposure_add`, or they would count twice.
- A government that answers a [rebellion](rebellions.md) with Columns or Guarded Villages adds 0.4 or 0.3 Resentment a month, half again overseas (`te_reb_resent`, behind that system's switch).
- The bill is bureaucracy since 2026-12-31 (`te_ct_bur_now`; it was 0.10% and 0.15% of GDP a year a level). An institution level is 1 for each 100,000 people in incorporated states, at least 10 (`te_institution_level_bur_value`), so a level of Protection takes 167 in a country of 67 million, about 760 officials (a late administration level makes 220 bureaucracy with 1,000 staff).
- Private Actors' Emergency Measures and Sweeps add Resentment too.
- **The AI** looks twice a year and changes doctrine at most every two years (`te_ct_ai_doctrine`, `te_ct_ai_effort`). Effort follows Threat, one less in debt or while it is short of the authority or bureaucracy its doctrine takes, and none in default.

## The Events

`events/te_ct_events.txt`, a player's alone; an AI country's cells and doctrine run without them.

| Event | Comes | Its answers |
|---|---|---|
| `te_ct.1` The attack | a serious or major strike, once a year at most (a notice otherwise) | stand firm, Extraordinary Powers at once, hunt the cell, ask why |
| `te_ct.2` The plot foiled | a foiled attempt, every three years at most (a notice otherwise) | announce it, or say nothing |
| `te_ct.3` Held without charge | Extraordinary Powers at Readiness 50, Fear under 20, Resentment 40 | release them, or hold the line |
| `te_ct.4` The informant | Intelligence at Readiness 33 under Right of Assembly or Protected Speech | tell the court, or close the file, which may come out later (`te_ct_leak`) |
| `te_ct.5` The former members | Reconciliation at Readiness 65 | sit with them, or stay away |
| `te_ct.6` Calls for action | Fear 50 at Effort 0 or 1 | more Effort, Extraordinary Powers, or nothing |
| `te_ct.7` The quiet year | Threat under 15 and Fear under 10 after Threat passed 40 (`te_ct_peak`) | wind down (5 Legitimacy for a year, lost for good once Effort is raised again, owner 2027-01-01: `te_ct_home_until`), or keep the measures |

- The last five are drawn by `te_ct_draw_event`: 25% a month once one is due, at most one a year, and none twice in ten years.
- **What an answer gives for a time is a month stamp** on the country (`te_ct_grant = { G MONTHS }`, read by `te_ct_granted`), not a timed modifier, so a revolution's winner goes on under it. A grant never cuts short a longer one of its kind. The figures that read one: Foil Chance (`hunt`, `quiet`), the bill (`hunt`), an attack's Fear (`vow`), approval (`soft`), Legitimacy (`credit`, and `home`, which ends for good when Effort rises: `te_ct_end_home`).
- Nothing an option does prints by itself, since it moves variables only. Each has a tooltip, and the test holds its figures to the script's.

## The Panel

`gui/journal_entry_widgets/te_political_violence_widget.gui`, on the journal entry: the three meters with next month's figure (red for a rise, green for a fall), the Foil Chance and the attempts to expect in ten years, the four doctrines with what a level does and costs, the Effort stepper with Readiness and the bill, and a row for each cause with a militant group at home.

- Its controls are `common/scripted_guis/te_ct_sguis.txt`. The entry has no scripted buttons: the AI sets its doctrine and Effort in the month's pulse.
- The doctrine in force is a pressed stand-in, as in Private Actors (`gui_review_lessons.md` § "Showing which option is in force").
- The entry's own three bars are hidden by `te_je_bars_on_top_marker`, and its status line is empty while it is active.
- The link at the foot opens the Private Actors tab, where the organizations are.
- **On the National Politics tab** (2026-12-24) the system has a card, `te_np_card_violence`, and a box in the overview, not a window tab of its own: the window's three strips are full, and the owner chose that tab over a fourth strip (2026-12-10). The player's own card is the same `te_ct_panel`, controls and all, under `te_own_country_only`. Another country's shows only the three meters and the Foil Chance, whose text is neutral. The card is drawn while `te_np_ct_state` is 1, so from the entry's opening.
- **The map** (2026-12-25) is the Map Room's 107, Political Violence ([`journal_map_modes.md`](journal_map_modes.md) § The Systems' Maps): countries by Threat, states attacked in the last year striped. The entry's own page draws it too, and the card's header has a map button (`te_jmap_ct_map_button`). Not seen in game.
- **The Help page** is `te_political_violence_help_popup` (`te_popup = help_political_violence`). The "?" on the entry and in the card's header open it.
- The panel was seen in game on 2026-12-24. The card, its overview box and the Help page have not been.

## The Entry and its Teardown

`je_te_political_violence` opens once a country has a group that hides or is armed, and stays. Every standing modifier is one of its `scaling_modifiers_while_active`, so all go with it, and a script never adds or removes one. They refresh a few days late, and `has_modifier` does not see them. `te_ct_close` removes every variable (the test checks the list). A revolution's winner re-runs `te_ct_open` holding the nation's variables, so it writes only what is unset.
