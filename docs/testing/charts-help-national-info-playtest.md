# Charts, Help pages and National Info: play-test checklist

What the next play-test should look at in the Help pages, the full-screen charts and National Info (spec
`docs/superpowers/specs/2026-11-02-charts-help-national-info-design.md` § 9; plan
`docs/superpowers/plans/2026-11-02-charts-help-national-info.md`). In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can
show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Logs.** Read `debug.log`, not `error.log`. Search it for `te_popups`, `te_ui_popup` and the type names each
  section gives.

## National Info (PR F1, 2026-11-02)

The Census Data window is National Info: Pops, then a tab for each public system, five a strip, for the country the
window shows (`gui/pop_browser_panel.gui`, its pieces generated into `gui/te_national_info_generated.gui`). PR F1
ships Pops and Demographics; each system's binding PR adds its tab. The tab shown is `te_ni_tab`. For the player's
own country each tab is the Timeline Extended window's full-screen mount, with the window's footer below it (Tax
Code's summaries); for another, the tab's header, its readout under the readout's gate and its sections under the
entry's, on the window's `Country`. Another country's chart opens in a viewer the window holds
(`te_ni_chart`). None of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **10. Observer** (spec § 9 item 7). As an observer, open National Info for two countries and their Demographics tabs. | No errors; each shows the country's figures, no controls. A chart's round button opens the window's own viewer for that country (`IsLocalPlayer` is false for an observer; the popups root, which an observer never sees, isn't needed). The header's "?" is hidden, since its Help page would open in that root. | Null-country lines name the read that fell back to `GetPlayer`. |

## Banking in National Info (PR F2, Banking, 2026-11-02)

Banking is public: another country's tab draws its own cycle, bars, Monetary Policy readings, Active Policies and
history, with every control, Available Interventions and the start notes under `te_own_country_only`. The player's
own panel draws the entry's own bars, as before; another country's draws `te_banking_bars`, the same markup from the
country variables the entry's bars are set from (`banking_disp_bar_*`). The text speaks of "the country";
the Not Started cell keeps the player's checklist through `SelectLocalization( Country.IsLocalPlayer, … )`. None of
it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **4. The interventions in force are France's** (spec § 9 item 3). France's Active Policies, against France's own journal entry when playing it. | The AI's own policies, through `market_triggers.txt`'s `je:` triggers. | A row shows yours: its scripted GUI's trigger reads the player, not its root (`GuiScope.SetRoot( Country.MakeScope )`). |

## Cultural Hegemony for another country (PR F4, Cultural Hegemony, 2026-11-03)

The Cultural Hegemony tab is public: its sections read `Country`, and the composers' and wide columns' gate is the
tab's scripted GUI rooted on `Country` (`te_society_ch_tab_sgui`, `has_journal_entry`). The funding stepper and each
program's Enable and Disable sit under `te_own_country_only`; the programs' buttons moved into a 112 × 28 slot in each
row (`programme_controls`), so the row keeps its width. Each program's Running or Idle reads the shown country's own
entry through `je:` (`ch_active_<programme>`). The overview's three Leading Powers flags read the player's copy of the
seats (`ch_leader_seat_N`, written for players only) on `# world:` lines, each slot's count gate and flag inside a
container on `Not( GetMetaPlayer.IsObserver )`; the board, the models and the history are global stores. "Where Our
Pull Comes From", "Our Rank" and the exported model's "(ours)" split on `Country.IsLocalPlayer`; the tier blurbs and
five hovers are reworded neutrally for everyone. None of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **2. Its programs.** The same tab, on an AI that runs a program, and the overview's Programs cell's hover. | Each program's Running or Idle and the funding level against its cap are that country's: the AI's own entry modifiers, read through `je:`. | Every program Idle for an AI that runs one: `ch_active_<programme>` (`je:je_cultural_hegemony ?= { has_modifier = … }`) isn't reaching the shown country's entry from a `Country` root; compare with the AI's journal entry in a game played as it. |

## Nuclear Weapons in National Info (PR F4, Nuclear, 2026-11-03)

The Nuclear tab reads the shown `Country`, so National Info can show it for any country, with what the world knows
of it. Another country's tab opens only once the world's first warhead has made the taboo
(`te_ni_nuclear_tab_sgui`); before it, it is grayed for every country. Shown for another country: the overview's
crisis box (its hover ends on World Crises, not on the player's moves), a row of its own in place of the player's
Rows 2 to 4 (Warheads as the world estimates them, `nd_shown_public_estimate`, "None known" until its first device;
Guarantees, the nuclear guarantees it gives and holds) and the taboo bar; World Crises; the taboo section's score,
band, last use and charts; Nuclear Powers; the How link. Hidden, each section's root collapsing on
`Country.IsLocalPlayer` with its body under `te_own_country_only`: The Program and its progress bar, Nuclear Crisis
(its breakdowns would give readiness and survivability away), Nuclear Posture, Forces, At Home, Reputation, Delivery
and Defense, the overview's Rows 2 to 4, and the taboo section's costs and arsenal burden. The owner's rule: the true
stockpile never shows for another country, in a figure, a hover or a chart. The Warheads cell and Nuclear Powers'
rows read `nd_shown_public_estimate`: the seeded estimate (`nd_public_estimate`, which `nd_init_posture` seeds from
the entry's `immediate`, the first armed week and the monthly update), or 0 while it is unset, never the live count
that `nd_display_public_estimate` falls back to. Nothing another country's view draws reads the true state, derived
from its variables through every script value and trigger (`test_nuclear_layout.py`'s `PrivateTest`). In the wide
layout another country's column 2 holds the taboo, Nuclear Powers and How, and its column 3 is empty, at the right
edge.

| Check | Expect | If it fails |
|---|---|---|
| **1. An armed country's warheads.** Pick an armed power, note its figure in your own Nuclear Powers list, then open its National Info on the Nuclear tab. `tag` into it from the console to read its true count from its own Warheads box. | Its Warheads box shows the Nuclear Powers figure with "World estimate" beneath, not the true count, and its hover gives the estimate and how it is re-observed. No other number on the tab, in a box, a hover or a chart, is its true count. | The true count: a read of `nd_display_public_estimate` or `nd_stockpile` is drawn for another country (`PrivateTest.test_nothing_drawn_reads_the_true_count`), or the window doesn't supply that country's `Country`. |
| **6c. An observer's journal entry.** As an observer, open an observed armed country's Nuclear journal entry. | The public view, as in National Info: an observer has no local country, so `Country.IsLocalPlayer` is false there; the private sections collapse and the overview's second row is the public one. | The private sections show: a section's root lost its `Country.IsLocalPlayer`. |

## Space Race in National Info (PR F5, Space Race, 2026-11-03)

The Space Race tab reads the shown `Country`, so National Info can show it for any country: each milestone it has
under way, as an overview with its first (or stage) cell and its Program row, a progress band in the exact bar's
place, its own Space Powers row (name and eight icons), a brief list of the colonies it holds under Solar System
Colonization, and Orbit (debris, satellites, strikes so far, the moratorium). Hidden for another country, under
`te_own_country_only`: each milestone's live sections and Open Journal Entry (they read the player's entry), the
approach and setback-risk cells, the exact bar, Staged in Orbit and the "what needs us" cells, the exact progress in its
Space Powers row, the other powers' rows (the viewer's list and the viewer's estimates) and Our Anti-Satellite Strike.
The band is the open one, ±25% of the goal, around progress plus the country's yearly offset `sr_fuzz_<m>`, which each
country running a milestone draws as it starts it (`sr_power_fuzz_first`) and again a year on in its own monthly pulse
(`sr_own_fuzz_refresh`). Needs PR F1's National Info,
which shows the tab while its `public` flag is set.

| Check | Expect | If it fails |
|---|---|---|
| **3. The band is off the true figure.** A new game, before your Suborbital Flight: a great power's National Info from the day its own Suborbital Flight starts, and again some months on. Compare the band's middle (the marker) with its true progress: `tag` into the country and read its exact bar, then `tag` back. | From the first day, the middle sits off the true figure by a multiple of 6.25 points of the goal (the offset, −1 to +1 in quarters, times the band's 25 points), the same offset for a year; on the true figure only for a draw of 0 (1 in 9), or while 0% or 100% clamps it. | On the true figure in the first month, then off: `sr_power_fuzz_first` didn't run as the milestone started. On it month after month: no country draws its own offset (`sr_own_fuzz_refresh`), only players' refreshes. |

## A revolution's winner keeps the nation's history (#1477, 2026-11-12)

When the rebels win, `te_history_repair_after_civil_war` (`te_history_civil_war_effects.txt`, from the shared
`te_civil_war_on_won`) moves the dead loser's samples older than the winner's own oldest to the winner with
`set_parent` and adds them to the winner's lists, `te_hist` (the system charts) and `te_dg_hist` (the census), then cuts
each to its cap (evicting the oldest directly) and sorts it once. Before, every rebel win reset the nation's charts. Two engine facts are unverified, and
each has a self-check. Any game with a rebel win over a played country or a major power reads them; the observer
runs' revolutions are enough.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … history_after_civil_war` | Once a game, at the first rebel win whose loser kept a monthly store (`te_hist_since_y`). A loser whose samples were all newer than the winner's logs nothing | the dead loser's lists and their containers read at `on_civil_war_won`: `hist_moved` / `dg_moved` samples reached the winner (`hist_before` / `dg_before` were its own, from the war's months) | `hist_loser=0`: the loser kept a store and its list read empty at that hook, so lists or their containers are gone by then | Copy the samples before the war ends: at `on_revolution_start` re-parent nothing, but at each month of the war give the rebels' own store the original's older samples, so a rebel win needs no read of the dead loser |
| `TE_SELF_CHECK … history_after_civil_war_kept` | Once a game, two months after the OK above, when it moved three or more monthly samples (two new months would mask the loss of fewer). The census half (`dg`) is judged only when three or more of its samples moved; otherwise it reads `dg=… of 0` and says nothing | both stores still hold at least the samples they held after the repair (`hist=N of M`): the moved containers outlived the loser's deletion | fewer: `set_parent` did not keep them, and they died with the loser | Copy instead of moving: create a container parented to the winner for each sample and copy its variables, every `te_hist_v_<METRIC>` and `te_hist_mk_<MARK>` and the census's `te_dg_h_*`, with a test that the list of names covers every recorder |

**2026-11-12: both read OK** (a 1.15.1 game, launch of 21:13, `debug.log`). Singapore's rebels won on 1933.10.1:
`history_after_civil_war` OK with `hist_before=0 hist_loser=240 hist_moved=240 dg_before=0 dg_loser=24 dg_moved=24`, so
the dead loser's lists and containers still read at `on_civil_war_won`. `history_after_civil_war_kept` OK on
1933.12.21 with `hist=240 of 240 dg=24 of 24`, so the moved containers outlived the loser. Neither fallback is
needed. Check 1 (the charts reach back before the war) is still to do by eye.

| Check | Expect | If it fails |
|---|---|---|
| **1. The charts go on.** A save before and two weeks after a rebel win over a tracked country (the player's, or a major power's). Open its National Info charts, or run `python3 scripts/analysis/check_save_history_order.py` and `scripts/analysis/save_country_probe.py --tag <TAG>` on the later save. | The winner's Banking or Monetary charts and its Demographics history reach back before the war; "History available since" names the loser's first month; both stores `ascending=True`, at most 240 and 100 samples. | Empty before the war: read the two self-checks above. Out of order: the sort's completeness gate (`te_hcw_n_sorted = te_hcw_n_live`) did not pass. |

## The slow series' 100-year charts (2026-12-15)

The owner, 2026-12-15: "Can we have the global warming have 100 year graphs like the demographics, rather than the 20
year max now?", then yes to UN Authority and the Nuclear Taboo too. Six charts (Global Warming's temperature and emission
share, UN Authority and its target, the Nuclear Taboo and its target) moved from the shared monthly store (240 months) to
a shared yearly store, `te_yhist`, one container a year, at most 100 (`te_history_yearly_effects.txt`), with 5 / 20 /
100 Years buttons (`te_yhist_range`, default 100, one variable for all three sections). The taboo keeps the year's
lowest month; every other series the year's last. The panel keeps the monthly charts' 496 × 96 frame (kind
`annual_flat`): 96 / 24 / 4 px bars, the 100 years' 400 px padded 40 px to either side. An old save builds the yearly
store from its monthly samples once. None of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **2. An old save.** Load a save from before this change with some years of history in each. | Each chart shows a bar for each past year the old chart held, plus this year's, from the next monthly tick. | Only this year's bar: `te_history_yearly_take_monthly` found no samples; check `te_hist_y` on the old samples. |
