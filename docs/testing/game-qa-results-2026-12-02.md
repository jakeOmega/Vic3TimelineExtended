# In-game QA harness results: 2026-12-02, the checks before 1.5.0

Three sessions of `python3 -m game_qa` on what merged since the 1.4.0 tag, then a log triage of each run
(`scripts/analysis/log_triage.py --snapshot <run folder>`). They found three defects, each with an issue and a fix
pull request, and answered a handful of play-test items. Three more sessions the same evening re-checked the three
fixes in the game (§ The fixes re-checked). What none of them looked at is at the end.

**Game:** Victoria 3 1.15.3. **Builds:** session 1 on `b34591687`, sessions 2 and 3 on `019b4e80c` (`main`'s head,
deployed from the main checkout before each). **Launches:** three sessions and two unattended runs that made fresh
saves, on the owner's request of 2026-12-02 18:38 ("Please run some tests of the new features since the last release
using /game-qa and then use /log-triage to look for issues"). Every stop restored the owner's files
(`outcome: restored`, 52, 58 and 52 files put back, nothing held) and left no overlay;
`player/game_rules/presets.txt` was never touched. The copy of the owner's save made for session 2,
`te_qa_copy_byz2005_20261202.v3` (about 67 MB), is still in `save games/`. Sessions 4 to 6 and the three sessions of
the release's guide-picture capture (`python3 -m game_qa capture --write`, on the copies of the 1964, 2043 and 2050
games) ran on the same request; each of the six restored (`outcome: restored`, nothing held). For sessions 4 and 5
the game folder held `main` with the three fix branches merged (a local branch, never pushed); `main`'s own build was
deployed again before session 6, and is what the folder holds now.

**Rules:** the fresh saves ran under the owner's last applied rules, which differ from the defaults in at least
Private Actors (enabled), the Tax Code (Light), Assimilation Across Heritages (Hybrid Cultures) and Free Market
Construction (no retooling); World War was disabled and Demographics Full. The 2005 save carries its own.

| Session | Run folder (under the backup root) | Save, country, playset |
|---|---|---|
| 1 | `runs/20261203T014610Z/` | fresh 1836 (`te_qa_fixture_ed2080a2549b`), France, this mod only |
| 2 | `runs/20261203T020753Z/` | a copy of the owner's 2005 Byzantium game, Byzantium, the owner's playset |
| 3 | `runs/20261203T023146Z/` | fresh 1836 (`te_qa_fixture_256f046b1e72`), France, this mod only |
| 4 | `runs/20261203T032200Z/` | the 2005 copy again, Byzantium, the owner's playset; `main` + the fixes of #2320, #2321, #2322 |
| 5 | `runs/20261203T033300Z/` | the same save, country, playset and build as session 4 |
| 6 | `runs/20261203T033933Z/` | the same save, country and playset on `main` `019b4e80c`: the control for #2321 |

## What the game answered

| Check | Result |
|---|---|
| The Timeline Extended window's Full Screen on the Private Actors tab (`te-window-wide-playtest.md`) | **OK** (session 1). The frame and the tab's columns draw. The flash at the window's first opening was not looked for |
| `te_demog_wave.11`, A Report on Social Insurance, each option as France | **OK** (session 1). Option a put Public Health Insurance in force, read directly after the pick; option b Private Health Insurance; option c left the laws alone and added its modifier |
| `enact_law` puts a law in force for a country with no enactment under way (`vanilla-1-15-playtest.md`) | **OK**, read directly: the law was in force at once after options a and b. The run's `TE_SELF_CHECK BROKEN enact_law` line is the test's own doing, see below |
| The four steel methods (`steel-methods-playtest.md`, items 1, 2 and 5 in part) | **OK** (session 2, 2005). AI mills run Basic Oxygen Steelmaking, Hydrogen Direct Reduction, Continuous Casting and Computerized Process Control, and Byzantium's mills switched to each pair and back by `activate_production_method`. The figures and the emissions lines (items 3 and 4) were not read |
| The Private Actors window and tab on a 2005 game | **OK** (session 2). The tab lists 15 firms; the window opens on the Union's page from the Movements row with no error |
| Three months of play, 2005.7 to 2005.10, the owner's playset | No mod error that no registry entry explains, other than the defects below. First verdicts: `TE_SELF_CHECK OK org_strike_seat` (Tunisia, 2005.9.4) and `OK ma_revolution` (2005.9.25) |
| World Crises' row and Back (`nuclear-playtest.md`, items 132 to 134) | The row and the button draw, and Back is greyed for want of a quarrel, as item 133 says. Its tooltip is the defect #2320. Items 132 and 134 (an enabled Back, the row's width with "Withdraw") were not reached |
| The Nuclear Crisis alert (`top-bar-alerts-playtest.md`, item 5) | It shows at once for the issuer of an ultimatum, and its hover names the opponent, the stage (Confrontation), the danger and the weeks to the deadline. It draws red where its script says yellow: the defect #2322. The Urgent alert (item 6) was not reached |
| The Nuclear Reach map's hovers | No `GetState.Var` error while hovering states. The text was not read: debug mode's own map tooltip stands in for it in a session |
| Self-checks, session 3 (fresh 1836, `019b4e80c`) | 24 OK, 2 START with no verdict yet (`conscription_term_read`, a week on), none BROKEN |

## The three defects

1. **World Crises' Back button, #2320.** While its tooltip is shown the game logs about 200 script errors a second
   (`Undefined event target 'nd_bk_backer'`, `is_direct_subject_of trigger [ Invalid Country! ]`), and the tooltip
   lists "They are under a nuclear threat from another country" as unmet when it is met. `nd_can_back_crisis` saved
   its backer and issuer inside a `hidden_trigger`; the pass that builds a trigger's tooltip does not see them, though
   plain evaluation does, so the button's greyed state was right. The lesson is in `scripting_best_practices.md` with
   the fix.
2. **An organization's campaign money, #2321.** `te_pa_cm_line_prev` compared a ledger line's actor, a company, with
   the spender, which is a movement when the Union campaigns: "Left side and right side during comparison were of
   different types". Seen in the owner's own play logs of the day; it did not recur in session 2's three months.
3. **Round top-bar alerts, #2322.** The engine tints an alert's round background by the alert type's `color`
   (`gui/topfrontend.gui`, `Alert.GetColor`), so the texture must be an object on a clear ground.
   `nuclear_icons/crisis.dds` is itself a red disc and hides the tint: the yellow Nuclear Crisis alert drew red beside
   vanilla's green one, with the mod alone as with the owner's playset (session 3). The seabed and banking alerts'
   textures may hide theirs the same way; neither alert was active to look at.

## The fixes re-checked

Sessions 4 and 5 ran the build with the three fix branches merged; session 6 put `main` back for a control.

| Fix | What the game showed |
|---|---|
| #2320, the Back button's tooltip (PR #2325) | **OK** (session 4). The same hover as session 2's: Back greyed, the tooltip listing the quarrel line alone and then the effects; the crisis line is gone from it. `error.log` was 1,808 lines before and after 13 seconds of the tooltip, where session 2 gained about 180 a second. The enabled Back and the withdrawn line (items 132 and 135) are unread: East Rome has no quarrel with a crisis's target in that save |
| #2321, the Union's campaign money (PR #2326) | **OK**, with a control. A setup gave the Union 100,000,000 Funds and called `te_pa_campaign_spend = { SIZE = full }`. Fixed build (session 5): two spends, its one campaign line rewritten each time (1,750,769.7, then 3,604,215.6, then 5,457,661.5), six firms' campaign lines in the ledger, no `different types` line then or in the month played after. `main` (session 6): the same spend once, six `different types` lines at `te_pa_politics_effects.txt:899`, one for each firm's line |
| #2322, the alerts' textures (PR #2327) | **OK** for three of four (session 4). Nuclear Crisis drew yellow, the grey bomb and its badge on it; 38 days on, with the crisis Acute, Urgent Nuclear Crisis stood in its place in red; Unused Seabed Claims drew green with the crawler. Banking Crash Risk High could not show: the save has Moral Suasion and Reserve Requirements on |
| A month and 38 days of play on the fixed build | Nothing from the mod that no registry entry explains, the seabed lines below aside |
| `enact_law`, a game's own line (`vanilla-1-15-playtest.md`) | **OK** (session 4): `TE_SELF_CHECK OK enact_law law=Fiat Money country=Ivory Coast enacting_before=1 enacting_now=1`, August 10, 2005: the law in force a day after `enact_law`, and the enactment already running kept |

## Read this before trusting a line of these runs

- **Session 1's `TE_SELF_CHECK BROKEN enact_law` is not a defect.** `try-event` ran the three options in one game
  with a setup that puts No Health System back by `activate_law` before each. That undid the option's law, and the
  check, which looks a day later, found the law neither in force nor being enacted. Session 3, with no such setup,
  logged no BROKEN line. The `game-qa` skill now says so under `try-event`.
- **`delayed_state_event` read BROKEN in session 1**, as it has on every fixture since 2026-11-08; its play-test row
  already names the fallback in use.
- **One watch-list line**, "Attempted to create relations with dead countries", once in session 2 during the
  Philippines' civil war.
- **An `add-setup` reload took about nine minutes** on the fresh save (5,976 scripted effects). Give every setup at
  `start`.
- **Session 4's `Value of wrong type in 'common/alert_types/te_system_alerts.txt:241'` lines are the test's doing**
  (148 in `error.log`, four every eight seconds from the seabed setup to the stop). The setup set
  `te_seabed_unbuilt_pacific` alone on a country with no seabed record, and `te_seabed_unbuilt_total` adds the
  five basins' variables once it finds the Pacific one; `te_seabed_init_country` always creates the five together.
- **The first campaign-money setup spent nothing** (`spent=2`, session 4): it gave the Union 5,000 Funds, and a full
  campaign costs half a year of its funds, 1,853,445.9 in that save. Session 5's copy gave 100,000,000.
- **Count a hover's log lines while it lasts.** A session's first `read` or `run-setup` on the 2005 save made the
  game log its "used but never set" pass again, which turned `error.log` over five times in eight seconds; the
  run folder's copy then no longer holds the minutes before.

## Not looked at

The other ten new alerts (none was active; Banking Crash Risk High among them), the alerts' clicks, the ship models, the terraforming migration on a
1.4.0 save, the Union's stages and actions, a firm's cartel, the batch investment rule in a large economy, the AI's
backing of a crisis, the per-state bomber reach against a real neighbor, and every item of the lists above not named
in the table.
