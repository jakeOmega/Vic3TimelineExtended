# System improvement proposals: evidence from the play-test saves and one console session (2026-12-18)

The owner asked for this before any work is planned from the system improvement proposals (the claude.ai artifact of that name): what their play-test saves and one in-game console session can show, so that no AI-only observer run is needed. It is a read-and-report: no gameplay script changed. Bugs found are recorded here with their evidence, each with a GitHub issue (§ Issues filed).

Build: `main` at `b406b34bf` (the deployed mod matched it; `scripts/deploy.sh` dry run listed no change). Victoria 3 1.15.3.

## Summary

| Item | Verdict | Why, in one line |
|---|---|---|
| A1. Private Actors balance (PA 1) | **CONCERN** | Five of seven § 9 targets met in every save, but A Friendly Law is still the largest goal (28–44% of AI firms). Late in both campaigns the AI firms' holdings and point buying fall away, because their prices follow world GDP, 96–98% of it the player's by then (#2747): the world's firms consolidate into the player's. |
| A2 (5). PA self-checks | **CONCERN** | `pa_works_hq_input` BROKEN in today's log, most likely confounded. A bug: `cc_names_firm` can never arm (#2736). Four checks BROKEN on their latest harness reading. |
| A2 (6). PA timing, rule on against off | **Not run** | It needs at least two launches a save; the brief said to skip it then. |
| A2 (7). The 20 largest AI economies | **CONCERN** | None in default. But a Construction Site with no worker stops all of a country's construction (#1787): mostly for a moment, but Peru, the 10th AI economy, spent under 0.3 construction points a week in three saves over 15 months (2007.11 to 2009.2) and had no site in its capital in one, although the weekly pulse should put one back. Atlantica's stall in 2009 is under 74 days old. GBR's investment pool (154B in 2062) is fed by British-owned buildings abroad, 57% of them in India, and it spends almost nothing (#2737). |
| A3. Banking 2, rows 24–28 | **OK** (24, 25, 26), **can't be read** (27, 28) | No country at 50% inflation or more in any save (2062 AI median 3.23%). The trap of row 26 never formed. A deflation tail among anchored countries is a CONCERN. |
| A4. Decolonization 1 | **CONCERN** | Empires shrink over decades in total (Britain 28 territories in 1909, 8 in 1994), but in one-day bursts: 15 countries from Britain on ~1946.3.18, 6 from the Dutch East Indies on ~1964.3.20. Britain collapses every 12.9 years as predicted, but each collapse frees 0 to 2 territories, not 3. |
| A5. Automation 3 | **OK** | Only small AI countries hold the Dividend (largest: the 19th AI economy). Holders grew no faster than comparable countries (median 2.57% against 4.67% a year, 2044–2062). |
| A6. Space 4/5, AI solvency | **OK**, with a **CONCERN** for a deficit-keyed self-check | No AI programme holder in default, and no programme over 12.8% of its owner's revenue. But holders run deficits from other spending in 6 of 7 saves, so a check keyed to "in deficit" would fire in most games. |
| A7. Treaties 2 | **CONCERN** | The AI breaks pegs (`te_peg.2`, six times) and leaves money transfers it has defaulted on. There is no sign it ever leaves an aid, swap or lender line it pays for: AI anchors hold them for 50 to 116 years. |
| A8. Military buildings' share of the workforce (the owner's look at Britain, 2062) | **CONCERN** | Army Logistics Centers and Naval Administrations employ 30.5% of Britain's workforce (8.3% in 2044). The logistics levels follow the mod's late units' goods upkeep, up to 50 times vanilla's. The AI keeps Naval Administrations its fleet doesn't need. The owner chose staff-saving methods and a downsizing pass (#2745). |
| B1. Automation marker | **OK** | `TE_SELF_CHECK OK automation_marker` logged afresh. The automation share reads 0.87 (DAR) and 0.09 (BRZ), far from 0. Quotas moved BRZ and JAP from 324 and 249 automated levels to 0 within a week. |
| B2. Home rule: `create_diplomatic_pact` from an event | **OK** | From a setup's effect, a fresh minor and a released subject both became protectorates of DAR the same day. |
| B3. Judiciary phases 2–4 (item 20) | **Can't be answered** in this save | No war anywhere in 2009, and the amendment didn't attach at peace (so, inferred, it can't be). |
| B4. Nuclear delivery self-checks | **OK** for `nuclear_raze_rebuild` (fresh line) and for the ICBM force sum (read directly); **no verdict** for `nd_reach_state_adjacency` | The session crashed before the weekly pulses that log the last two. |
| B5. A frozen article keeps its modifier | **Can't be answered** from the saves; not read before the crash | Saves don't store article modifiers. One read on the 2062 Roman save answers it (B5). No Nuclear Program Freeze article exists in any save. |

**The session crashed** (11:42 local) when a harness `read` was typed into a game the harness had left running. That is the crash class of #1963, filed as #2738. The restore was clean (`outcome: restored`, `held: false`, `doctor` ok). The harness copy `save games/te_qa_copy_dar2009_20261218.v3` (a byte-identical copy of `autosave_exit.v3`) is still in the owner's `save games/` folder.

## Sources

### The saves (Part A)

Copies in `/mnt/d/vic3te-data/evidence-2026-12-18/saves/`, read offline. The Ottoman saves were played on builds of 2026-12-12 to 12-18. The Roman saves were played on builds of 2026-12-03 (the day of the fixes) to 12-08, so on older Private Actors code.

| Campaign | Save copy | Game date | File date | Player (left out of every AI figure) |
|---|---|---|---|---|
| Ottoman | ott_19090118 | 1909.1.18 | 2026-12-12 | TUR |
| Ottoman | ott_19430107, ott_19520220, ott_19690120 | 1943.1.7, 1952.2.20, 1969.1.20 | 2026-12-13 | DAR (Dar al-Islam, the "Ottoman Caliphate") |
| Ottoman | ott_19820425, ott_19940522 | 1982.4.25, 1994.5.22 | 2026-12-15 | DAR |
| Ottoman | ott_20070207, ott_20071123 (read for A2's stall only) | 2007.2.7, 2007.11.23 | 2026-12-17 | DAR |
| Ottoman | ott_20081130 | 2008.11.30 | 2026-12-17 | DAR |
| Ottoman | ott_2009_exit (`autosave_exit.v3`) | 2009.2.12 | 2026-12-18 | DAR |
| Roman | rom_20200316, rom_20311113, rom_20440201, rom_20620227 | 2020.3.16, 2031.11.13, 2044.2.1, 2062.2.27 | 2026-12-03, 12-05, 12-06, 12-08 | BYZ |

The player was read from the save's `player_manager` record. Readers: `scripts/analysis/pa_save_scan.py`, `save_country_probe.py`, `econ_save_series.py` and `save_world_report.py`, with scratch extractors built on them. Scratch outputs and scripts sit beside each part's notes in `/mnt/d/vic3te-data/evidence-2026-12-18/{pa,econ,banking,decol}/`, outside the repo.

### The owner's logs of today

`python3 scripts/analysis/log_triage.py --out <scratch>/logs-owner` at 11:18. Launch #6, 10:37 to 11:17: the 2009 exit save loaded, then the 1952 save, played from 1952.2.20 to 1955.4.12. Every `TE_SELF_CHECK` line, verbatim:

```
common/scripted_effects/te_pa_wk_effects.txt:413: TE_SELF_CHECK BROKEN pa_works_hq_input buy_before=2498.16 buy_after=2321.57 want=18.05 (the buy orders did not rise by half the headquarters' input: the building modifier missed, or other buyers fell. Fallback: a timed country construction-demand modifier) date=April 15, 1952
common/scripted_effects/te_rb_effects.txt:564: TE_SELF_CHECK OK rb_floor_counts country=DAR (a bloc under the floor counted a refresh toward dissolving) date=May 15, 1952
common/scripted_effects/cultural_hegemony_effects.txt:1032: TE_SELF_CHECK OK ch_art_market country=HON got=651664 own=651664 caller=25768685 (ch_art_market_gdp read at the census in another market's country is that market's GDP) date=July 24, 1952
common/scripted_effects/te_pa_wk_effects.txt:373: TE_SELF_CHECK OK pa_works_place level=53->54 (a firm's works placed one level it owns) date=October 8, 1952
common/scripted_effects/decolonization.txt:1255: TE_SELF_CHECK OK ce_reentry country=BIC name=British Raj ended_before=yes date=February 1, 1954 (the re-entry pass added je_colonial_empire last month to a country whose entry had run and ended, and the entry is running)
common/scripted_effects/te_culture_merge_selfcheck_effects.txt:437: TE_SELF_CHECK OK cm_conversion_merges_pops before=35 after_first=51 before_second=40 after_second=52 first_pass=+16 second_pass=+12 part_first=120 part_second=116 merge_predicts=51 split_predicts=56 kept=5 date=January 10, 1955 (after_second is nearer what a merge predicts, after_first, than what a split predicts, before_second + first_pass: the second pass merged what it converted into the result pops the first pass made, remaking only those lost over the year)
common/scripted_effects/te_judiciary_effects.txt:297: TE_SELF_CHECK OK judiciary_law_type_variable country=Guatemala
```

`judiciary_law_type_variable` OK is a first verdict that `docs/testing/judiciary-playtest.md` doesn't yet record.

The same logs hold the errors behind two issues:
- About 15,300 lines from `common/scripted_guis/ch_world_event_sguis.txt:83, 87`, 1953.11 to 1955.4 (#2735).
- Two `create_building` "must have invented" errors from Private Actors works abroad (#2739).
- `ch_cultural_institutes_on` "used but never set" (in #2735).

### The console session (Part B)

| | |
|---|---|
| Run | `20261218T183315Z` (`/mnt/d/vic3_qa_backups/runs/20261218T183315Z`: `steps.jsonl`, `debug.log`, `summary.md`) |
| Launch | `python3 -m game_qa start --save te_qa_copy_dar2009_20261218 --playset current --as DAR --unresponsive-s 120` with six `--setup NAME=FILE`, 18:33:15Z to 18:35:45Z. Permission as recorded: "Jake, 2026-12-18, in the pasted task prompt: 'I grant game launches for this task today (Jake, 2026-12-18), one game instance at a time, through python3 -m game_qa only.'" Scripted effects loaded: 6,696. |
| Save | `te_qa_copy_dar2009_20261218.v3`, a copy of the owner's `autosave_exit.v3` (2009.2.12), `cmp` identical |
| Playset | the owner's (`current`): five Workshop mods (the Empires of History map mod among them), this mod, the harness overlay |
| Setups | `rearm` (remove the done flags of `automation_marker`, `nd_icbm_force_sum`, `nd_reach_state_adjacency`), `quotas` (Brazil and Japan take Human Labor Quotas), `hr_fresh`, `hr_release` (home rule, B2), `habeas` (B3), `raze` (B4) |
| End | `stop`: `outcome: restored`, `held: false`, `overlay_kept: false`. `doctor`: ok, no problems. |

What happened, in order:
1. Reads at 2009.2.12 (18:36).
2. The six setups (18:36:30–32). `raze` logged nothing as DAR, since it skips the played country and DAR is the only major power in 2009. So it was run again under `tag CHL`, which razed DAR's Doğu Trakya, then `tag DAR` back.
3. `advance 5` (18:39:15Z) reached 2009.2.13 in two rounds. The second round's read event didn't stop the game within 15 s (`no_stop`), so it answered `left_running`, with the game running unpaused.
4. The game ran on to 2009.2.19. The `selfchecks` flush got no answer for 120 s (`game_gone`).
5. A `read` at 18:42:33Z returned its values. The game then logged `Assertion failed: Calling global random function without having called ALLOW_RANDOM_IN_SCOPE in this thread` and crashed with `EXCEPTION_ACCESS_VIOLATION` (`crashes/victoria3_01261118_114232`).

So the weekly and monthly pulses that log `nd_icbm_force_sum`, `nd_reach_state_adjacency` and `automation_quotas` never came round before the crash. The session's `debug.log` also rotated seven times (mostly the engine's validation lines, 56,713 of `Adding effect after PostInitAndValidate`), so a line logged in those minutes could be lost; the harness's `summary.md` says so. The read was mine: under `left_running` only `stop` is safe on a late save, and the harness doesn't enforce that (#2738).

---

## Part A: the play-test saves

### A1. Private Actors balance (proposal PA 1): CONCERN

**Ran:** `pa_save_scan.py <label>=<save>.v3 --csv --json` on each of the 12 saves. A scratch `ai_only.py` then took the player's firms, concessions and ledgers out and re-ran `pa_save_scan.readings()`. `--power` ran on the largest AI firm-holding country per save: BOH 1969; UNA and INM 1994; CHL 2009; ETH and BHA 2044; BHA 2062.

**§ 9 readings, AI firms only** (targets: `docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md` § 9):

| Reading (old → target) | 1909 | 1943 | 1952 | 1969 | 1982 | 1994 | 2008 | 2009 | R2020 | R2031 | R2044 | R2062 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AI firms | 126 | 163 | 192 | 226 | 279 | 283 | 274 | 274 | 424 | 414 | 432 | 401 |
| Seeking Dominance (90% → under half) | 20% | 23% | 21% | 13% | 6% | 11% | 15% | 15% | 7% | 4% | 6% | 4% |
| Goals held by 5% or more (1 → 4+) | 4 | **3** | 6 | 6 | 6 | 6 | 7 | 7 | 6 | 6 | 5 | 5 |
| Firms with a cartel (81% → under 40%) | 10% | 11% | 11% | 11% | 7% | 9% | 12% | 12% | 7% | 7% | 8% | 7% |
| Presses at 100 (52% → under 10%) | 2% | 3% | 5% | 9% | **10%** | 7% | 0% | 0% | 1% | 8% | 4% | 0% |
| Boldness 100 (27% → under 5%) | 2% | 2% | 4% | 4% | 3% | 2% | 3% | 3% | 0% | 0% | 0% | 0% |
| Standing exactly 50 (66% → under a third) | 0% | 0% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Protection petitions (0 → some) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **Targets met**: five of seven in every save. Goals at 5% miss only in 1943, and presses at 100 sit on the line in 1982 (11 of 105).
- **Protection petitions read 0, but they do happen.** 6 to 18 AI firms a save carry `te_pa_pr_again`, which only the three answers to a protection petition write (`te_pa_protect_effects.txt:123`, `:137`, `:162`). The lines roll out of the 20–22-line ledgers before a save, so the scan undercounts (#2741).
- **A Friendly Law is still the largest goal** in 11 of 12 saves: 28–44% of AI firms, against 49% in #2210's run. It wins by default. The other goals' pressures mostly sit at 0 (Cheaper Inputs, A Protected Market and Security Abroad have a median pressure of 0). Its median lead over a firm's next goal is 21–30 points.
- **Against #2210:**
  - Rival pressure fires now, rarely, and thins out late.
  - Ottoman median Favor is 17–22 (#2210: 8). The Roman saves, on older builds, stay at 7–10.
  - Invest Here grants appear in every save.
  - The AI answers law petitions, mostly by granting. #2210's "never answers" does not reproduce.
- **Caps and floors**: none at a cap. Standing, Boldness and Connections are spread, with no pile-up at 0 or 100.
- **Late-game decline (CONCERN).**
  - AI firms that bought points in their last turn-year: 56% (1909) falling to 27% (1994), then 10% (2008, 2009). Roman: 18%, 15%, 9%, 3%.
  - Holders, 1994 → 2009: press 95 → 46, laboratory 35 → 11, company town 107 → 69.
  - Unpaid last quarter in 2009: 18 cartels, 20 presses, 31 foundations, 41 towns.
  - The world factor (`te_pa_world_factor`, world GDP over 1836's) reads 303 in 1994, 1,425 in 2009 and 42,565 in Roman 2062.
  - **Why** (the owner asked whether a few mega-corporations owning everything explain it): **the price index follows the player.** #2747.
    - Every holding's price and upkeep is £ × `te_pa_world_factor`, world GDP over 1836's.
    - The player's share of world GDP grows: TUR 12% in 1909; DAR 39% in 1969, 76% in 1994, 96% in 2009; BYZ 55% in 2020, 90% in 2044, 98% in 2062.
    - So the factor is 1.1 times what the rest of the world alone would give in 1909, 4.2 times in 1994, 28 times in 2009 and 62 times in 2062. Byzantium's GDP in 2062 is 17,963B, China's 126B. An AI firm's income follows its own country's investment pool.
    - The factor itself is computed correctly: each save's country GDPs sum to it times a stable 1836 base of 405M–447M.
  - The AI firms whose last turn-year's income would keep one holding at strength 40:

    | Save | At the world factor | At the factor without the player |
    |---|---|---|
    | 1909 | 63% | 67% |
    | 1994 | 35% | 51% |
    | 2009 | 14% | 47% |
    | R2044 | 18% | 33% |
    | R2062 | 5% | 30% |

  - **Consolidation into the player's firms, not among the AI's** (the owner: "I would say it is consolidation - the share of the world economy all the non-player firms own is falling, with the share that the handful of player firms own skyrocketing").
    - Among AI firms nothing concentrated: the 20 largest hold 60% to 75% of AI firm levels in every save, with no trend; the median firm holds 24 to 30 levels.
    - The largest AI firms are hit last: 15 to 20 of the top 20 bought points in every save to 2044, and 6 in 2062.
    - The player's firms took over. Their share of all firm levels: 12% (1909, 6 firms), 46% (1969), 62% (1994), 76% (2009, 15 firms). Their share of firm income last turn-year: 34%, 82%, 93%, 97%. Roman 2031: 66% of levels, 97% of income. Roman 2044 and 2062 read lower on income, probably because those firms sit at the Funds cap and keep nothing back (not checked).
  - **What stops a firm buying**, each firm counted once, in the first class that applies:

    | Save | No holding paid in Funds | Every holding at its ceiling | Funds under the reserve | Retrenching | Free to buy |
    |---|---|---|---|---|---|
    | 1909 (132 firms) | 11 | 24 | 38 | 3 | 52 |
    | 2009 (274) | 110 | 5 | 99 | 30 | 24 |
    | R2062 (402) | 204 | 9 | 127 | 49 | 3 |

    The classes left out of the table are small: 3 to 13 firms a save keep nothing back because their Funds are at the cap (`te_pa_funds_cap`), so their buying budget, half of what the quarter kept back, is 0 however much they hold (#2747), and 0 to 4 keep nothing back below the cap. Scratch `pa_why.py` and `pa_afford.py`.
- **Market Power at 0** for 9% of AI firms in 2009 and 20% in Roman 2062. Most are small firms in huge markets, a true near-zero. But 4 to 16 a save read an import share of exactly 1 while holding most of their market (UNA's Boeing 444 of 502 levels, ZHO's Vale 3,989 of 4,537), which zeroes Hold (#2740).

Full tables: `/mnt/d/vic3te-data/evidence-2026-12-18/pa/findings.md` § Item 1.

### A2. Private Actors on by default, steps 5–7

#### (5) PA self-checks: CONCERN

**Ran:**
- Today's owner logs, every generation, grepped (above).
- `docs/testing/private-actors-playtest.md` § Self-checks.
- The QA harness's run folders and fixtures under `/mnt/d/vic3_qa_backups/`: 529 PA lines, counted by run.
- `save_country_probe.py --globals` on every save, for each check's done flag.

- **Today's log**:
  - **`pa_works_hq_input` BROKEN** (line above). The construction good's buy orders in the headquarters' market fell by 176.59, against an expected rise of 18.05. A fall ten times the expected rise can hide that rise. Inferred: confounded, not proof that the modifier missed. What would answer it: a re-read in a quiet market (a small country at peace), or a reading relative to the same month's world change.
  - `pa_works_place` and `rb_floor_counts` OK.
  - Both pa_works flags were already set in the 1982 save, so today's lines came from reloading the 1952 save.
- **Latest harness readings BROKEN**:
  - `org_ai_suppress` (2026-12-14, `type=11 country=Uruguay authority=156 took=1 promoted=1`; its fallback, dropping the step, was taken on 2026-12-22, #2717).
  - `org_took_power` (2026-12-02, `type=none`).
  - `tariff_from_script` (2026-12-02, `ask=3 want=0 now=0 month=1 ai=1 country=TUR`).
  - `involvement_taken_back` (2026-11-30, `tier_before=4`).
- **`org_war_reads_started`** left its BROKEN flag (`te_pa_sc_org_war_broken = 1`) in every Ottoman save and in Roman 2044 and 2062. The script's comment allows that case (a civil war already exists). The line itself is lost, so its numbers can't be read.
- **Bug: `cc_names_firm` can never arm.** It shares the done flag `te_pa_sc_cc_done` with `law_camp_chance` (`te_pa_debug_effects.txt:2071, 2131`; `te_pa_rights_effects.txt:614, 717-718`). `law_camp_chance` always fires first, by about 1840–1880. Issue #2736.
- **Never armed** in any save: `org_regicide_succession` (no organization has killed a head of state).
- **No surviving verdict line** for 21 checks. Their done flags show that all but `cc_names_firm` and `org_regicide_succession` reached a verdict in at least one campaign, but those logs have rotated away. They include `favor_cartel_eased`, `favor_invest_could` and `fix_inv_take`, three of the four #2210 found never armed. The fourth, `favor_invest_pull`, logged OK in the harness on 2026-12-02. To read them, take a copy of a save, remove the done flag by setup, and play until the check arms.
- One more OK line, in the 2026-12-04 crash snapshot of the Roman game:

```
common/scripted_effects/te_pa_politics_effects.txt:1549: TE_SELF_CHECK OK pa_ties_ranked n=2 (a firm the Politics section names as a group's largest patron has that group among its Political Ties: ordered_interest_group reads the firm's records through te_pa_gen_tie_pu) date=June 3, 2029
```

The rule is on in every save (`te_private_actors_enabled` in all 12; its default is off), so the owner plays with it on.

Per-check table (owner logs, play-test list, harness, done flag by campaign): `/mnt/d/vic3te-data/evidence-2026-12-18/pa/findings.md` § Item 2.

#### (6) Time with the rule on against off, past 1930: not run

Neither `docs/systems/mod_systems/private_actors.md` nor the PA play-test list gives a timing method. The one that exists is the harness's `profile` route (`docs/audits/late_game_performance.md` § "Through the game QA harness"): `profile start`, play a quarter, `profile dump`, `profile summary`. It needs each save run once with the rule on and once with it off, so at least two launches a save; a rule switched mid-game pauses the system rather than removing its state. More than one launch, so skipped as the brief says. Saves past 1930 that would serve: Ottoman 1943 on, Roman 2020 on.

#### (7) The twenty largest AI economies: CONCERN

**Ran:** a scratch `extract.py` on each save, then `ai_health.py` and `site_scan.py`, all under `/mnt/d/vic3te-data/evidence-2026-12-18/econ/scripts/`.
- **GDP**: the newest sample of the GDP ring.
- **Budget**: block 0x3171, the 16 income and 22 expense slots, weekly. "Own revenue" leaves out the pool's transfer to construction.
- **Debt and limit**: `principal` and `credit`.
- **Default**: vanilla's `country_default` modifier. It agrees with debt at or past the limit.
- **Construction**: owned construction-sector levels and the two queues.

**2009.2.12** (DAR's GDP 614.11B; the largest AI economy is 2.1% of it):

| # | Country | GDP | Growth/yr since 1994 | Balance/wk (% of own revenue) | Debt / limit | Default or bankruptcy | Queue gov / priv | Points/wk gov / priv |
|---|---|---|---|---|---|---|---|---|
| 1 | ZHO | 12.93B | +5.2% | −3.1M (−19%) | 4.92B / 9.77B (50%) | no | 2 / 255 | 119 / 20,635 |
| 2 | UNA | 2.59B | **+0.2%** | +4.3M (+48%) | 305M / 2.14B (14%) | no | 0 / 14 | 0 / 298 |
| 3 | JAP | 1.59B | +4.3% | 0% | 0 / 1.31B | no | 0 / 23 | 0 / 1,889 |
| 4 | CHL | 898M | +13.0% | +12% | 0 / 531M | no | 1 / 36 | 90 / 823 |
| 5 | MEX | 769M | new | −73% | 0 / 470M | no | 8 / 77 | 344 / 415 |
| 6 | DAI | 527M | +6.3% | −59% | 30M / 393M (8%) | no | 8 / 7 | 40 / 98 |
| 7 | SHA | 497M | +4.1% | +3% | 0 / 506M | no | 8 / 42 | 356 / 611 |
| 8 | ATL | 424M | +3.8% | −8% | 24M / 371M (7%) | no | 4 / 34 | **0.0005 / 0.23** |
| 9 | KOR | 421M | **+0.2%** | −19% | 93M / 530M (18%) | no | 3 / 114 | 355 / 4,787 |
| 10 | PEU | 370M | +1.8% | +3% | 124M / 302M (41%) | no | 2 / 44 | **0 / 0.11** |
| 11 | BRZ | 308M | **−4.7%** | −8% | 103M / 250M (41%) | deep default restructuring, declared_bankruptcy | 54 / 4 | 0 / 91 |
| 12 | ARG | 199M | +7.6% | 0% | 0 / 181M | no | 2 / 19 | 173 / 265 |
| 13 | E13 (W. Australia) | 169M | +19.6% | −7% | 3M / 111M (3%) | no | 7 / 5 | 36 / 34 |
| 14 | NOR | 111M | +3.3% | **−133%** | 64M / 83M (**76%**) | partial default event | 93 / 24 | 49 / 523 |
| 15 | BOL | 102M | +3.5% | +21% | 4M / 110M (3%) | no | 27 / 11 | 70 / 145 |
| 16 | E37 (Zambia) | 96M | new | −3% | 0 / 82M | no | 3 / 2 | 0.5 / 37 |
| 17 | E39 (Sao Paulo) | 56M | new | +22% | 18M / 56M (32%) | no | 5 / 3 | 24 / 0.2 |
| 18 | GZA | 54M | +2.4% | −13% | 0 / 59M | no | 2 / 10 | 153 / 96 |
| 19 | PRG | 49M | +3.8% | −6% | 1M / 66M (2%) | no | 1 / 9 | 74 / 151 |
| 20 | SAF | 36M | **+0.2%** | +4% | 1M / 53M (1%) | no | 1 / 5 | 42 / 57 |

Of all 76 AI countries in 2009, 6 are in default (AGC, D61, E16, E25, E30, E31), all small.

**2062.2.27** (BYZ's GDP 17,962.78B; the largest AI economy is 0.7% of it):

| # | Country | GDP | Growth/yr since 2044 | Balance/wk (% of own revenue) | Debt / limit | Default or bankruptcy | Queue gov / priv | Points/wk gov / priv | Pool (× GDP) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ZHO | 125.93B | +6.3% | +73% | 0 / 73.89B | no | 13 / 209 | 2,900 / 48,920 | 1.92 |
| 2 | BHA | 97.97B | +13.8% | **−219.3M (−99%)** | 22.52B / 53.73B (42%) | no | 38 / 1,000 | 0 / 106,939 | 0.07 |
| 3 | AFU | 33.74B | new | −30% | 0 / 19.00B | no | 0 / 55 | 0 / 20,495 | 0.41 |
| 4 | RUS | 7.26B | +0.9% | +8% | 168M / 4.84B (3%) | partial default event, declared_bankruptcy | 0 / 132 | 0 / 13,179 | 0.22 |
| 5 | HUN | 7.19B | +12.3% | +2% | 0 / 4.20B | no | 3 / 16 | 730 / 3,990 | 0.11 |
| 6 | UNA | 4.93B | +3.7% | +42% | 0 / 3.50B | no | 4 / 22 | 580 / 3,380 | **4.66** |
| 7 | AFG | 2.45B | +6.5% | −5% | 0 / 1.42B | no | 16 / 74 | 454 / 2,047 | 0.12 |
| 8 | PER | 1.48B | +8.2% | −11% | 0 / 1.01B | declared_bankruptcy | 98 / 15 | 1,145 / 5,140 | 0.25 |
| 9 | TWT | 1.42B | +1.3% | **−196%** | 257M / 865M (30%) | no | 0 / 59 | **0 / 0.08** | 0.13 |
| 10 | GER | 1.36B | +2.8% | −18% | 297M / 928M (32%) | no | 1 / 3 | 107 / 600 | 0.34 |
| 11 | BAL | 1.29B | +9.6% | −34% | 336M / 711M (47%) | partial default event | 3 / 2 | 0 / 299 | 0.06 |
| 12 | JAP | 1.14B | +3.4% | +3% | 0 / 1.21B | no | 2 / 7 | 203 / 820 | **8.38** |
| 13 | UNL | 1.04B | **+0.3%** | **−91%** | 77M / 571M (13%) | deep default restructuring, declared_bankruptcy | 0 / 1 | 0 / 240 | 0.10 |
| 14 | E02 (Bangkok) | 726M | +5.6% | −22% | 78M / 399M (19%) | no | 3 / 6 | 0 / 19 | 0.00 |
| 15 | E96 (N. Borneo) | 687M | new | −53% | 0 / 527M | no | 4 / 13 | 560 / 1,820 | 0.46 |
| 16 | TRN | 450M | +7.0% | −22% | 0 / 338M | no | 9 / 15 | 134 / 1,493 | 0.55 |
| 17 | BOH | 443M | +2.8% | +59% | 0 / 286M | no | 0 / 4 | 0 / 350 | 0.13 |
| 18 | DAI | 384M | +4.0% | −34% | 0.5M / 329M (0%) | no | 2 / 2 | 98 / 280 | 1.73 |
| 19 | NSW | 351M | +6.7% | +6% | 0 / 224M | no | 30 / 32 | 4.7 / 2,493 | 0.32 |
| 20 | GBR | 336M | **−2.8%** | +6% | 0 / 354M | deep default restructuring, declared_bankruptcy | 6 / 4 | 1,000 / 960 | **458.25** |

**1969.1.20**: healthy on the whole. Most of the top 20 grow 4–11% a year since 1952 (GBR +1.4%, DEI +1.9%, KOR +2.6%), and none is in default. UNA's and GER's deficits are 90% and 62% of their own revenue, but their debt is only 32% and 9% of the limit. India (BHA) shrank slightly from 1952 and is under `declared_bankruptcy`. The largest AI economy (ZHO) is 30% of DAR's GDP.

What stands out:
- **Construction stalled by a Construction Site with no worker** (`te_construction_market_site`, employees read from the building record). AI countries with a queue and no staffed site:
  - 8 in 1969, 3 in 1994 and 4 in 2009 (ATL 8th, PEU 10th).
  - 6 in 2031, **37** in 2044 (SMB 7th, GER 11th, JAP 14th, OYO 16th) and 6 in 2062 (TWT 9th).
  - ATL's and PEU's sites read level 1, staffing 0.1, no employee, throughput 0.99. Chile's capital site, by contrast, has 1 employee and a throughput of 728.9.
  - **How long a stall lasts**, from the Ottoman saves closest together (points a week spent on construction, and the sites):

    | Save | ATL | PEU |
    |---|---|---|
    | 1994.5.22 | 395; 7 sites, all staffed | 330; 3 sites, all staffed |
    | 2007.2.7 | 825; 7 sites, 6 staffed | 227; 4 sites, all staffed |
    | 2007.11.23 | 756; 6 sites, all staffed | **0.29**; 2 sites (the capital's among them), none staffed |
    | 2008.11.30 | 988; 7 sites, all staffed (the capital's standing by) | **0.13**; **no site at all** |
    | 2009.2.12 | **0.23**; the capital's site only, unstaffed | **0.11**; 1 site (not the capital's), unstaffed |

    So Atlantica's stall began less than 74 days before the 2009 save; it could be a week old. Peru's lasted at least the 15 months from 2007.11.23 to 2009.2.12, with 39 to 50 projects queued in its two queues; the saves can't show whether it lifted in between.
  - **Peru had no site in its capital, Lima, on 2008.11.30.** The weekly pulse puts one back (`te_construction_market_ensure_site`), and the pulse ran: Peru's price stabilizer and calibration variables changed between the saves. Either the site's placement fails there or something removes it each week. Added to #1787.
    - **A second session settled the first half: placing it works.** Run `20261218T194108Z`, on `te_qa_copy_peu2008_20261218.v3` (a `cmp`-identical copy of the owner's `ottoman caliphate_2008_11_30.v3`), as DAR on the owner's playset, at the owner's go-ahead ("Sure go ahead - if you cannot determine it, I will look as well", 2026-12-18). Paused reads: Lima had no site, no Peruvian state had one, and Chile's capital had one (the read that must say yes). After a setup ran `c:PEU = { te_construction_market_ensure_site = yes }`, Lima had a site, and `error.log` gained no line (272 before and after).
    - So something removes the site between pulses. `advance 8` was to show what, but the game crashed 4 days in, inside the advance's own date read, the same crash as the first session's (#2738). Candidates: the AI downsizing it (the site is `downsizeable = yes`, `ai_value` 0 in a market game), or something else. Vanilla's auto-downsize needs an empty privately held level, which a government site shouldn't have. The mod's own removals spare the capital. The owner will look in game.
    - **Under the player, Peru recovers within a couple of weeks** (the owner, playing Peru in that save: sites in Lima and Arequipa, 2 levels, 759 of 759 points spent). So the AI removes it. The likely remover is the AI's own spending cuts (inferred, not seen):
      - Vanilla's AI cuts government buildings when income falls below 1.05 to 1.20 times expenses (`MONEY_SPENDING_MAX_RATIO_TO_REMOVE_*`). In market games the site's `ai_value` is 0.
      - Peru on 2008.11.30 took in 2.20M against 2.13M of expenses (1.03), with no money and 124M of debt principal.
      - Atlantica in 2009 ran 0.92. Chile, whose site stayed staffed, ran 1.10.
      - Placement has no AI-only gate. Fix options are on #1787; its fourth comment corrects the third, since `construction.md` records that a high `ai_value` didn't stop the AI removing sites in direct games.
      - `construction.md`'s market-game play-test item foresaw this: an AI country that keeps downsizing its sites "would keep losing construction, and would need a further guard". A re-placed site counts only after about three weeks, once its crew settles, so an AI that cuts it within that window keeps it at zero.
  - Peru's GDP fell 19.7% from 2007.2.7 to 2009.2.12, while the median of the 25 largest economies grew 3.1%. Others fell more with no stall (BRZ −52.7%, SAF −28.9%), and in the last 74 days alone most large economies fell (CHL −22.3%, KOR −7.1%, ATL −7.4%; median −1.6%), so the stall is not shown to be the cause.
  - In the saves scanned for every country, years apart, few stalls recur. Ottoman 1969, 1994 and 2009: no country stalled in two in a row. Roman 2031, 2044 and 2062: Chiang Mai (CMI) stalled in 2044 and 2062 (93 then 162 projects, no points) and Oman in all three (4 projects); the 2044 four (SMB, GER, JAP, OYO) were no longer stalled in 2062.
  - The mod's `construction_site_unstaffed` check can't see it: it stops at `te_cm_site_crew_delivery_check2_done`, which every save from 1909 holds.
  - Added to #1787 as a comment.
- **GBR's investment pool runs away** in the Roman game: 7.21B (2020), 14.21B (2031), 19.09B (2044), then 154.08B (2062), on a GDP of 336M. Its weekly income, 25.2M, is mostly one slot (23.4M) whose name the save doesn't give. JAP (8.4× GDP) and UNA (4.7×) show the same in a milder form. Issue #2737.
  - **Where it comes from: British-owned buildings abroad.** From the building ownership records (scratch `foreign.py`; field meanings decoded from a 1.14.5 save in October, #1050, and inferred to hold on 1.15.3, where every owner record resolved):

    | | 2044.2.1 | 2062.2.27 |
    |---|---|---|
    | Levels British owners hold abroad | 13,228 | 12,694 |
    | of them in India (BHA) | 7,798 | 7,261 |
    | Their share of those buildings' weekly profit after reserves | 40.2M | 116.5M |
    | of it from India | 33.1M | 100.1M |
    | Levels in Britain's own states (owned by foreigners) | 32,441 (101) | 48,399 (157) |

    The owners abroad in 2062: manor houses 4,112 levels, financial districts 3,087, companies 5,146 (Guinness 1,405, Hudson's Bay 1,291), the government 349. The holdings stayed about the same size; their profit nearly tripled as India's GDP grew tenfold. The pool grew 143M a week on average from 2044 to 2062, the same order as that profit, and spends 1.12M a week. Measured against the profit from abroad, the pool is about 25 years of it. For comparison: UNA holds 2,479 levels abroad (8.7M a week) and JAP 652 (0.24M).
  - **Why it can't spend.** At home, British owners queue little: 2 private projects in 2020, 8 in 2031, 48 in 2044 and 4 in 2062. All four of 2062's are in one state, each at the per-project cap of 240 points a week, so the pool pays for 960 points. Britain has no spare workers: 1,761 unemployed in a workforce of 6.9M, and its population halved from 34.1M (2044) to 17.8M (2062). Inferred: investors queue nothing they can't staff. Most of the shortage is two military buildings, which employ 30.5% of the workforce (A8). Abroad, no country's queue holds a British-owned project. Britain's four foreign-investment-rights articles are all with BYZ, the player, whose private queue sits at the engine's 1,000 in 2044 and 2062. India's queue is also at 1,000, all Indian-owned, and Britain holds no rights there. Comment on #2737.
- **India runs a deficit equal to its own revenue** (−219.3M a week, 2062). Its debt is 42% of the limit and rising, with 1,000 private projects queued.
- **Flat or shrinking**: BRZ −4.7% a year (2009, under a deep default restructuring); UNA, KOR and SAF +0.2% (2009); GBR −2.8% and UNL +0.3% (2062).

Full tables, 1969 included: `/mnt/d/vic3te-data/evidence-2026-12-18/econ/findings.md` § Item 1.

### A3. Banking 2: play-test rows 24–28

**Ran:** scratch `scan.py` (on `save_country_probe` and `econ_save_series`) on all 12 saves, then `analyze.py`, `series.py`, `row25.py`, `drift.py`, `defl.py` and `floor.py`. Also `save_country_probe.py rom_20620227.v3 --tag E90 --tag RUS --tag BHA --tag D88 --var '^te_peg_'`. Rows 25–28 were cut from `docs/testing/banking-playtest.md` today by #2720 (`1e1a86f9b`), so they were read from `git show 1e1a86f9b^`. No banking change since 2026-12-08 alters any row's reading.

| Row | Verdict | Numbers |
|---|---|---|
| 24. The late-game median falls | **OK** | No country at 50% inflation or more in any save. AI median: 0.79% (2009), 2.08% (2044), 3.23% (2062); 3.74% over all 81 tags in 2062. Before #1086: 21–31%, with 31–36 tags at 50% or more. |
| 25. A dollarized or defaulting microstate prints Deficit 0 | **OK (inferred)**; the dollarized half can't be answered | No country is dollarized in any save. Defaulting microstates with deficits of 200% to 22,916% of GDP run −2.7% to 16.1%, consistent with a zero term. In the 2009 save `c:E30`, `c:E31`, `c:D61` and `c:E16` `.te_mon_pressure_deficit` should read 0, and `c:VNZ` and `c:E28` 1.5: not read, since the session crashed first. |
| 26. A trapped giant gets out without a reform | **OK, the trap never formed** | No fiat AI reached 30%; the highest is 24.7%. China runs 3.8% (2009) and 2.2% (2062). AI dials above the old ceiling of 25 are in use (up to 46). |
| 27. The tooltips read the new drift | **Can't be read from saves** | Offline, the text is right: 17% / 0.33 (33% / 0.67 digital) and the 0-to-60 range, printed "0.0% to 60.0%". The Policy Rate tooltip now points to the Target row (reworded in #1215). |
| 28. Overshooting gains nothing with inflation on target | **Can't be read from saves** | Needs a dial moved by hand: test country D25, with a stepper. In the 74 days between the two late Ottoman saves, every AI hike near target was a third of a point a month, as designed. Both players hold Central Bank Independence. |

- **Related, a CONCERN: a deflation tail among anchored countries.**
  - In 2044, 13 of 102 AI countries sit at the −10% floor, 12 of them currency-board subjects importing a policy rate of 5.25–5.92%.
  - Treaty-pegged to the player: Bharat (BHA) at −8.1% and Russia at −10.0% in 2062, and D88 at −9 to −10% in all four Roman saves.
  - This follows from design ruling U2 (one `OR` in a branch's limit). No bug found.
- Notes: `/mnt/d/vic3te-data/evidence-2026-12-18/banking/findings.md`.

### A4. Decolonization 1: colonial territories per AI empire: CONCERN

**Ran:** scratch `extract.py` and `extract2.py` on each of the 12 saves, one at a time (7–13 s each). They read countries, variables with the days left on timed ones, states, journal entries, diplomatic pacts and treaties. Then `d1.py` to `d6.py`, all under `/mnt/d/vic3te-data/evidence-2026-12-18/decol/scripts/`.

**What counts as a colonial territory here**: a state the empire owns, whose monthly separation cache `ce_separated` names that empire, with at least 100,000 people (`te_dg_pop_last`). Those are the parts of the mod's colony test that a save keeps. The count is an upper bound on the journal entry's own count:

| Where both exist | Entry's count | This count |
|---|---|---|
| NET 1952 | 1 | 1 |
| BHA 2062 | 3 | 3 |
| FRA 1969 | 1 | 4 |
| FRA 1982 | 0 | 2 |

"Left" means owned by the empire at one save and by another country at the next. Release dates come from the new country's timed variables (`recently_decolonized`, `decol_collapse_grace`): save date minus (duration minus days left), so they are inferred, marked ~.

**Held at each save** (territories of 100k or more; in brackets, more under 100k still named):

| Empire | 1909.1 | 1943.1 | 1952.2 | 1969.1 | 1982.4 | 1994.5 | 2008.11 |
|---|---|---|---|---|---|---|---|
| GBR | 28 (+2) | 24 (+1) | 15 (+5) | 14 (+1) | 12 (+3) | 8 (+1) | conquered by the player |
| FRA | 9 (+5) | 2 (+7) | 3 (+6) | 4 (+5) | 2 (+5) | 3 (+4) | conquered by the player |
| POR | 7 (+7) | 6 (+8) | 6 (+9) | 1 (+8) | gone | | |
| DEI | 9 (+2) | 9 (+1) | 9 (+1) | 0 (+1) | 5 (+2) | gone (to the player) | |
| DEN | 4 (+3) | 4 (+3) | 0 (+7) | 0 (+5) | gone | | |
| NET | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| UNA | – | – | – | 4 (+1) | 0 (+2) | 0 (+2) | 0 (+1) |

In the Roman game no large AI empire is left: GBR holds 2, 3, 3 and 2 from 2020 to 2062; BHA 0, 0, 0 and 3; RUS and ZHO 0–2.

**What left between saves, freed as new countries** (the rest went to conquest, mostly the player's):

| Empire | Interval | Left | Freed as new countries |
|---|---|---|---|
| GBR | 1909→1943 | 5 | 1 (~1940.7.16) |
| GBR | 1943→1952 | 20 | **17 states as 15 countries, all ~1946.3.18** |
| GBR | 1952→1969 | 4 | 2 (~1962.11.4, ~1963.1.2) |
| GBR | 1969→1982 | 9 | 6 countries for 7 states: **4 of them on ~1973.9.7**, 1 ~1972.5.5, 1 ~1977.10.24 (a rebels' release, Britain's subject by 1982) |
| GBR | 1982→1994 | 4 | **4, all ~1986.6.11** |
| FRA | 1969→1982 | 2 | **2, both ~1969.5.6** |
| FRA | 1994→2008 | 3 | 1 (~2003.12.9) |
| POR | 1909→1952 | 0 | nothing in 43 years |
| POR | 1952→1969 | 5 | **4, all ~1960.10.4** |
| DEI | 1909→1952 | 0 | nothing in 43 years |
| DEI | 1952→1969 | 9 | **all 9 as 6 countries, all ~1964.3.20** |
| NET | 1952→1969 | 1 | 1 (~1952.5.2) |
| DEN | all | 0 | never freed anything; ended its entry by choice ~1968.3 |
| UNA | 1969→1982 | 0 | its 4 territories were integrated, not freed |
| GBR (Roman) | 2020→2062 | 2 | 1 per interval at most; Guayana and the South Atlantic Islands stay British through four collapses |

**Britain's collapses**, dated from `colonial_empire_collapsed_recently`'s days left:
- Ottoman game: ~1949.12.1, ~1962.11.2, ~1975.9.30, ~1988.9.1.
- Roman game: ~2013.8.31, ~2026.8.2, ~2039.6.30, ~2052.6.1.

Each is 12.9–13.0 years after the last: the ten-year lockout plus about 34 months of the bar falling at the cap, as the proposal predicted. Also ZHO ~2017.8 and ~2030.7, RUS ~2035.12, DEI ~1972.6.

- **Empires shrink over decades in total.** Britain went from 28 to 8 territories in 85 years.
- **But in one-day bursts, not as a stream.** Every multi-country loss fell on a single day:
  - Britain 15 countries on ~1946.3.18, 4 on ~1973.9.7 and 4 on ~1986.6.11;
  - the Dutch East Indies 6 on ~1964.3.20;
  - Portugal 4 on ~1960.10.4;
  - France 2 on ~1969.5.6.

  Only the all-at-once paths free several countries on one day: `decolonization_events.401` option a (Planned Full Decolonization) and `.75` option a (the Captains' Revolt's step-aside). A collapse wave spaces its declarations 60 days apart. The save records the release, not the event, but for **Britain's 15 in 1946** the evidence points to one path:
  - **One day.** All 15 hold `recently_decolonized` with exactly 5,136 days left on 1952.2.20 (reading key 0x0385 as days left is inferred), so it was set 2,164 days earlier, ~1946.3.18. Britain's own `peaceful_decolonization_modifier` starts at hour 60,848,784, also 2,164 days before the save (a recorded start, not inferred), and runs 3,650 days, `long_modifier_time`. The new countries' first modifiers start 24 hours later.
  - **Planned Full Decolonization, chosen by the AI.** Only `.1`, `.401` option a and `decol_chosen_release_rewards` with long time add that modifier at that length; `.75` option a adds none, and only `.401` option a frees several countries at once. The AI reaches `.401` through the journal entry's `ce_planned_decolonization` button, whose weight rises with the great powers that condemn the empire and the territories that accept it poorly.
  - **Britain's own states, not a subject's.** In 1943 Britain itself owned a state in each of the 17 regions released (Himalayas, Guatemala, Ceylon, Guayana, the Solomon Islands, Western and Eastern New Guinea, Kachin, Mandalay, the Shan States, Panama, Fiji, Malaya, Jamaica, the Bahamas, Bermuda and the West Indies). All 15 new countries name Britain as `former_overlord`, and in 1952 none is its subject.
- **A collapse wave frees 0 to 2 territories**, not the 3 the proposal assumed:
  - 1949: Vanuatu declared, was fought, and stayed British until 1986.
  - 1962: two countries, 2 and 61 days after the collapse.
  - 1975: one, two years later, and it ended as Britain's subject.
  - Roman game: one per cycle at most.
- **Nothing moves before the decolonization technology.** No AI country held it in 1909 or 1943. DEI and Portugal kept every territory from 1909 to 1952.
- **An entry with no colony still falls at the cap and collapses**, locking the country out for ten years with nothing freed: FRA 1982 (bar 35, colonies 0), BHA 2020 (25, 0), RUS 2031 (45, 0; collapsed ~2035.12). This follows from the formula (the base −0.5, the not-a-great-power −0.5 and the era techs apply with no colonies). Not a bug, but the 13-year rhythm runs whatever the empire holds.
- `decol_iw_running = 1` with `decol_iw_total_months = 7` on DEI in 1982 is not stale. The monthly settle recomputes it from the running wars (`common/on_actions/extra_on_actions.txt:2380`), so a war of independence about seven months old was under way.

**Verdict: CONCERN.** The target, "a large empire dissolves over decades, not years", is met in total but not in shape. Most of an empire's loss goes in one day, then little for a decade or more, and the collapse cycle that was meant to carry the pace frees 0 to 2 territories each time.

What would settle the rest:
- the entry's own count where the entry isn't running: `read "c:GBR.te_jmap_ce_colony_count"`, or the census event `te_debug_colonial_empire.4`;
- which event freed each burst: the `DECOL_DEBUG: decolonization_events.401 option A` lines in those sessions' logs, if any survive.

Notes: `/mnt/d/vic3te-data/evidence-2026-12-18/decol/findings.md` § Item 1.

### A5. Automation 3: who holds each law, and does the Dividend win?: OK

**Ran:** the same `extract.py`. The laws come from the law database (`lawgroup_automation_policy`); the variables read are `te_automation_share`, `te_ap_automated`, `te_ap_automatable` and the self-checks' own. Then scratch `automation.py`, `automation_tables.py` and `dividend_growth.py`.

| Save | AI countries | Unrestricted | Robot Tax | Quotas | Dividend | Player |
|---|---|---|---|---|---|---|
| 1969, 1982 | all | all | – | – | – | Unrestricted (only law open) |
| 1994.5.22 | 93 | 83 | 3 | 5 | 2 | DAR Unrestricted, share 0.053 |
| 2009.2.12 | 76 | 55 | 8 | 6 | 7 | DAR Unrestricted, 0.873 |
| 2031.11.13 | 130 | 89 | 19 | 7 | 15 | BYZ Unrestricted, 0.901 |
| 2044.2.1 | 115 | 69 | 24 | 8 | 14 | BYZ Unrestricted, 0.931 |
| 2062.2.27 | 93 | 52 | 20 | 6 | 15 | BYZ Unrestricted, 0.994 |

- **Robot Tax** is the larger AI economies' law: CHL (4th, 2009), India (from 2031; 2nd in 2044 and 2062), UNA (5th, 2044) and Persia (8th, 2062).
- **Quotas**: every holder in every save is a small country with an automation share of 0. Nobody gives up real automation for it.
- **The Dividend**: held only by small AI countries. The largest holders are NSW (19th, 2062), PHI and JAV. Its modifier runs at a multiplier of 0 to 0.30, and no player has held it.
- **Growth**, AI countries matched by id, against countries on Unrestricted of similar size:

| Period | Dividend holders at both saves | Holders' median growth/yr | Comparables | Comparables' median |
|---|---|---|---|---|
| 2031 → 2062 | 6 | 3.81% | 17 | 3.58% (−9.79 to 8.04) |
| 2031 → 2044 | 10 | 2.12% | 36 | 2.57% |
| 2044 → 2062 (modifier active) | 8 | 2.57% | 19 | 4.67% (−16.25 to 20.86) |

  In the one period with the modifier on, holders grew 2.1 points a year slower, inside the comparables' spread, on 8 countries under 360M GDP. No sign the Dividend dominates. Robot Tax holders of the same size: medians of 0.3% (2031–2062), 0.6% (2031–2044) and 3.1% (2044–2062) a year.
- **The marker works** (the question behind Automation 1):
  - `te_automation_share` is above 0 in 44 AI countries and the player in 2062. The highest AI shares are AFU 0.68, HUN 0.65 and BAL 0.63.
  - The script's `te_ap_automated` matches an independent count of building levels on the 44 marked methods. In 2009: 68 of 73 countries exactly, all but one within 2%; the sums are 748,931 against 747,366.

### A6. Space 4/5: AI programme solvency: OK, with a CONCERN for the self-check's wording

**Ran:** `extract.py` plus scratch `space.py` on seven saves (1994, 2008, 2009, 2020, 2031, 2044, 2062). Read for each AI Space Program:
- the building's mission method, Mission Limit, staffing and weekly goods bill;
- the owner's `sr_ai_mission_ceiling`, `sr_ai_mission_target`, `sr_completed_*` and `sr_active_*`;
- its budget, as in A2 (7).

| Save | Country (AI rank) | Mission / ceiling, target | Bill/wk (% of own revenue) | Milestones done | Balance (% of own) | Debt / limit | Default |
|---|---|---|---|---|---|---|---|
| 2009.2.12 | ZHO (1) | Mars Mission / 4, 3 | 1.2M (7.4%) | 4 | −19% | 50% | no |
| 2009.2.12 | JAP (3) | Moon Mission / 2, 2 | 313k (7.3%) | none | 0% | 0 | no |
| 2009.2.12 | ARG (12) | Earth Orbit / 1, 1 | 81k (7.3%) | none | 0% | 0 | no |
| 2044.2.1 | ZHO (1) | Solar Colonization / 5, 4 | 9.0M (6.4%) | 5 | +53% | 0 | no |
| 2044.2.1 | BHA (2) | Solar Colonization / 4, 4 | 1.9M (7.2%) | none | +36% | 0 | no |
| 2044.2.1 | RUS (3) | Earth Orbit / 1, 1 | 103k (0.4%) | 5 | −7% | 0 | declared_bankruptcy (stepped down, as designed) |
| 2044.2.1 | GBR (15) | Mars Mission / 3, 3 | 1.1M (9.3%) | none | −10% | 0 | no |
| 2062.2.27 | ZHO (1) | Solar Colonization / 6, 4 | 27.5M (5.6%) | 5 | +73% | 0 | no |
| 2062.2.27 | BHA (2) | Solar Colonization / 6, 4 | 1.3M (0.6%) | none | **−99%** | 42% | no |

- **Solvency (OK).** No AI holder is in default in any of the seven saves. The highest programme cost is 12.8% of own revenue (ZHO 2031).
- **A deficit-keyed self-check would misfire (CONCERN).** Holders run deficits in 6 of 7 saves, from other spending: GER 1994 at −102% of own revenue (programme 8% of the deficit) and India 2062 at −99% (0.6%). A Space 4 check keyed to default, to the share of the credit limit or to the programme's share of the deficit would tell these apart.
- **Spending with no milestone (an input to Space 5).** JAP, GBR, ARG, KOR, D88 and India run missions for years without ever completing a milestone: JAP 1994–2009, GBR 2020–2044, India 2044–2062. Likely the top-three rule (`sr_ai_should_participate`; inferred, ranking not read).
- **The mission budget's own check**: `sr_ai_mission_ceiling_ok_logged` is set in both campaigns. Only the pre-#2610 BROKEN marker exists, and no save holds the `_2` marker that a BROKEN line on the fixed build would set.

### A7. Treaties 2: does the AI withdraw from a costly recurring article?: CONCERN

**Ran:** the same extraction, then scratch `t7.py` and `t9.py` to `t13.py`.
- Treaty fields were decoded by key order against a 1.15.1 text save (inferred): `frozen_by_countries` 0x60d6, `withdrawn_countries` 0x60d5, `enforced_on_country` 0x60e2. `save_world_report.py` reads none of these, and reads `binding_started_on` at the 1.14 key (#2742).
- "Costly" covers the aid articles (development, education, health, security, science, military, nuclear program, nuclear security, nuclear guarantee, nuclear basing), the swap line, the lender of last resort, the currency peg, the imposed peg, debt receivership, money transfer and the influence articles.
- AI-only means neither party is the player.

**Held at each save, AI-only** (count, and in brackets the oldest one's age in years). No imposed peg or debt receivership exists in any save.

| Save | Swap line | Lender | Peg | Development aid | Other aid | Influence | Money transfer |
|---|---|---|---|---|---|---|---|
| 1909 | 20 (72.7) | 6 (68.0) | 6 (41.2) | 0 | 1 (84.1) | 0 | 12 |
| 1943 | 23 (106.6) | 5 (101.9) | 4 (9.3) | 0 | 3 (8.0) | 0 | 18 (63.3) |
| 1952 | 14 (115.7) | 0 | 9 (18.4) | 0 | 2 (17.2) | 4 (5.5) | 16 (72.4) |
| 1969 | 17 (116.0) | 1 (12.6) | 10 (35.3) | 18 (13.9) | 9 (34.1) | 14 (18.2) | 9 (26.9) |
| 1982 | 4 (73.7) | 0 | 3 (6.1) | 4 (25.7) | 12 (47.3) | 3 (24.1) | 5 (40.2) |
| 1994 | 1 (85.8) | 0 | 0 | 2 (25.6) | 12 (59.4) | 1 (25.6) | 5 (50.6) |
| 2009 | 1 (0.5) | 0 | 1 (5.7) | 0 | 1 (5.7) | 0 | 7 (65.4) |
| 2020 | 8 (53.4) | 3 (18.5) | 6 (39.9) | 0 | 8 (18.5) | 0 | 7 (6.5) |
| 2031 | 9 (52.3) | 3 (30.1) | 7 (51.6) | 0 | 7 (23.7) | 0 | 12 (18.1) |
| 2044 | 7 (42.3) | 2 (42.3) | 5 (63.8) | 0 | 5 (30.4) | 0 | 5 (9.8) |
| 2062 | 2 (60.4) | 1 (60.4) | 1 (81.8) | 0 | 2 (48.5) | 0 | 7 (22.9) |

**The longest held**, all far past their five-year binding period:
- swap lines: FRA→MEX 1852–1969 (116 years), GBR→GAR 1836–1952 (116), GBR→GER 1908–1994 (86);
- GBR→BER lender of last resort, 1841–1943 (102);
- D88→JAP currency peg, 1980–2062 (82);
- ZHO→DAI swap line and lender line, 2001–2062 (60);
- GER→RUS security aid, 1934–1994 (59);
- GBR→PER military assistance, 2013–2062 (49).

**Where AI countries do withdraw:**
- **The mod's "Break the peg" (`te_peg.2` option b), six times**, dated from `te_mon_peg_broken_premium`: POL ~1905.3; GBR 1966.1.10 and 1968.5.30; E74 2016.7.17, 2030.8.6 and 2040.7.17. E74 re-pegged to China within one to three years each time.
- **The engine, as the defaulting payer of a money transfer.** `withdrawn_countries` is set on 5 treaties. In two the AI leaving is the payer of a money transfer in contravention: ARS from ARS–AGC (1969, 635 contraventions) and BGI from BGI–KBA (2020, 559). The other three carry nothing costly paid by the leaver (NET–POR 1943, KOR–BEL 1982), or are with the player (ZHO, 2062). None survives to the next save.
- **Articles dropped from treaties that went on** (same treaty id and dates): 7 currency pegs, 1 swap line and 3 of China's nuclear guarantee and basing articles. Who proposed the change isn't saved.

**Where they don't:** there is no record of an AI leaving an aid article, swap line or lender line it pays for. Many costly articles vanished with their whole treaty while both parties lived (2 to 26 per interval), but a save can't tell an AI withdrawal from a break forced by an influence deficit, or from a war.

**Verdict: CONCERN.** The AI leaves pegs (through the mod's event) and money transfers it has defaulted on (through the engine). As the proposal suspected, it carries the aid, swap and lender lines it pays for for 50 to 116 years.

What would answer it for sure: a `debug_log` line in those articles' `on_withdrawal` hooks (the monetary ones already fire `te_monetary_internal.2`), naming the article, the parties and who withdrew. That is a script change, so not made here.

Notes: `/mnt/d/vic3te-data/evidence-2026-12-18/decol/findings.md` § Item 2.

---

### A8. Military buildings' share of the workforce: CONCERN

Asked by the owner after a look at Britain's building list in `politeia of the romans_2062_02_27.v3`, which showed 1.56M workers in 19,151 Army Logistics Centers and 536K in 560 Naval Administrations, against 23.1K sailors needed. The owner's words: "Seems like they have an absurd number of people working in army logistics and naval admin. I think for the former, we perhaps need more advanced PMs that take less people. For the latter, I am guessing they have downsized their navy but not disbanded their admin."

**Britain** (read from the building records, scratch `mil_share.py`):

| | 2044.2.1 | 2062.2.27 |
|---|---|---|
| Workforce | 12.0M | 6.9M |
| Army Logistics Center levels (workers) | 4,769 (455K) | 19,107 (1.57M) |
| Naval Administration levels (workers) | 541 (541K) | 560 (532K) |
| Share of the workforce in the two | 8.3% | 30.5% |

**Other countries.** In 2062, two small countries reach 32% (UNL, BAL), AFU 10.8%, NSW 8.2%, GER 5.6% and RUS 5.2%. The median of the 20 largest AI economies is 1.6%, against 0.7% in 2044 and 0.8% in the Ottoman game in 2009. Barracks aren't in these figures: the scan looked for `building_barracks`, an alias, and the type is `building_barrack`.

**Army Logistics Center: the engine sizes it from the units' goods upkeep.**
- The building is vanilla's, and only the engine sizes it: `buildable`, `expandable` and `downsizeable` are all `no`.
  - The engine adds one level per 10 base supply consumed by the formations that use the state as their hub (`LOGISTICS_CENTER_SUPPLY_PER_LEVEL = 10`).
  - Each level employs 100 workers (60 laborers, 30 bureaucrats, 10 officers) through `pm_basic_army_logistics_center`, the only method of `pmg_army_logistics_center`. The mod changes none of this.
- The owner's supply tooltip shows that base supply is the units' goods upkeep: 28 DEW Tanks draw 17.9K a week, made up of ammunition, wireless gear, artillery, electronic components, oil, industrial robotics and tanks.
- Goods upkeep per battalion (1,000 soldiers):

  | Source | Unit | Goods upkeep |
  |---|---|---|
  | Vanilla | heavy tank (the most) | 15 |
  | Vanilla | light tanks | 10 |
  | Vanilla | mechanized infantry | 9 |
  | Mod | orbital weapons platforms | 797 |
  | Mod | DEW tank | 763 |
  | Mod | railgun tank | 508 |
  | Mod | bioenhanced marines | 379 |
  | Mod | reactive armor tank | 181 |
  | Mod | swarm bots | 153 |

  So one DEW tank battalion brings 64 to 76 logistics levels, 6,400 to 7,600 workers (639 a battalion in the owner's tooltip, 763 in the unit's file), where a vanilla heavy-tank battalion brings about 150 workers.
- The mod's supply cuts (`unit_supply_consumption_mult` in an era 8 technology, two power bloc principles and one method) probably don't shrink the building: the define reads base consumption, and the tooltip labels that figure "Base" (inferred).

**Naval Administration: kept when the fleet doesn't need it.**
- The building is vanilla's. Each level holds 1,000 sailors and employs 1,000 workers (900 soldiers and 100 officers, `pm_simple_sailor_recruitment`, the group's only method).
- The AI doesn't downsize it. Britain already had 541 levels in 2044, so the saves don't show whether its navy shrank under the levels or the levels always outran it. Its fleet's history in game would tell.
- Script can see the need: the engine has `has_sufficient_sailors` and can count ships (`any_scope_ship`).

**The owner's decision** (2026-12-18): build staff-saving era methods for the Army Logistics Center, and for Naval Administration the same kind of methods plus an AI pass that removes surplus levels while the navy still has enough sailors. Options 1 and 4 of #2745; a higher `LOGISTICS_CENTER_SUPPLY_PER_LEVEL` and lower unit upkeep were not chosen.

## Part B: the console session

All reads were made in DAR's scope, and are the harness's `read` answers verbatim (values; trigger reads answer yes or no). Setup bodies: `/tmp/claude-1000/s/811413302382/scratchpad/setups/`, summarized under each item.

### B1. Automation marker: OK

Read at 2009.2.12, before any setup ran:

| Read | Answer |
|---|---|
| `c:DAR.var:te_automation_share` | 0.87251 |
| `c:BRZ.var:te_automation_share` | 0.09186 |
| `c:BRZ.te_ap_marker_sample_levels` / `te_ap_marker_read_levels` | 59 / 59 |
| `c:BRZ.te_ap_automated_levels` / `te_ap_automatable_levels` | 324 / 3538 |
| `c:JAP.te_ap_automated_levels` | 249 |
| `c:DAR.te_ap_marker_sample_levels` / `te_ap_marker_read_levels` | 550051 / 550051 |

The save's globals already held `te_ap_marker_checked` (its OK was logged in an earlier session, per the frozen `te_ap_marker_sample_lv = te_ap_marker_read_lv = 1549` on DAR). The `rearm` setup removed it (read back as no at 18:37:28), and the check logged afresh:

```
common/scripted_effects/te_automation_policy_effects.txt:79: TE_SELF_CHECK OK automation_marker country=ARG sample=1 marked=1 (every level on the sample methods reads building_robotic_or_ai_managed_bool, so the automated share counts them) date=February 15, 2009
```

**`automation_quotas`.** The `quotas` setup had BRZ and JAP enact `law_human_labor_quotas` on 2009.2.12:

```
common/scripted_effects/te_qa_effects.txt:122: QA_EVIDENCE quotas country=BRZ automated=324 date=February 12, 2009
common/scripted_effects/te_qa_effects.txt:127: QA_EVIDENCE quotas country=JAP automated=248 date=February 12, 2009
```

On 2009.2.19 both held the law and `te_ap_automated_levels` read 0 for each: the engine moved their buildings off the withdrawn methods within a week. The check's own line needs two monthly pulses, and the session crashed first, so no `automation_quotas` line was logged. The Roman save's variables show it OK there (A5's notes: E40, then D60, lost all automated levels after taking the law).

The share is not 0 anywhere it should be above it.

### B2. Home rule: `create_diplomatic_pact` from an event: OK

Setups, run through the overlay's event in DAR's scope:
- `hr_fresh`: a `random_country` that is no subject, minor or below, at peace and with no subjects, saved and marked `qa_hr_fresh_target`. Then `create_diplomatic_pact = { country = scope:qa_hr_fresh type = protectorate }`.
- `hr_release`: a `random_subject_or_below` that is DAR's direct subject and not a protectorate, marked `qa_hr_rel_target`. Then, in its own scope, `make_independent = yes`, followed in the same effect by the same `create_diplomatic_pact`.

Read the same day (2009.2.12, 18:36:47):

| Read | Answer |
|---|---|
| `any_country = { has_variable = qa_hr_fresh_target is_subject_of = c:DAR }` | yes |
| `any_country = { has_variable = qa_hr_fresh_target is_subject_type = subject_type_protectorate }` | yes |
| `any_country = { has_variable = qa_hr_rel_target is_subject_of = c:DAR }` | yes |
| `any_country = { has_variable = qa_hr_rel_target is_subject_type = subject_type_protectorate }` | yes |
| `any_country = { has_variable = qa_hr_rel_target is_subject = no }` | no |

The pact works from an event's effect, with no diplomatic action, acceptance or delay: a fresh country becomes a protectorate at once. Released and re-bound in one effect, the subject ends up a protectorate the same day. The released subject's earlier type wasn't recorded, so whether `make_independent` took first and the pact re-bound it, or the pact simply changed the type, can't be told apart from these reads. Either way the home-rule step works. The setups' `debug_log` lines printed `target=` blank: a saved scope prints nothing there (#2315), so the reads go by variables.

### B3. Judiciary phases 2–4: can't be answered in this save

The Phases 2–4 section of `docs/testing/judiciary-playtest.md` holds one item, 20, "Habeas corpus lapses". It needs a country at war holding the Suspension of Habeas Corpus, which then makes peace.

| Read (2009.2.12) | Answer |
|---|---|
| `any_country = { is_at_war = yes }` | no |
| `any_country = { is_at_war = yes exists = ig:ig_armed_forces OR = { has_law = law_type:law_statutory_courts has_law = law_type:law_constitutional_review } }` | no |
| `any_country = { is_at_war = no exists = ig:ig_armed_forces OR = { … same … } }` | yes |

No country in the world is at war in February 2009. The `habeas` setup's peace branch picked South Africa (`QA_EVIDENCE habeas peace=SAF`) and ran `active_law:lawgroup_judiciary = { add_amendment = { type = amendment_habeas_corpus_suspension sponsor = PREV.ig:ig_armed_forces cooldown = 0 } }`. Afterwards `c:SAF = { active_law:lawgroup_judiciary ?= { has_amendment = amendment_type:amendment_habeas_corpus_suspension } }` read no, with no error logged.

Inferred, not proven, since no positive control was run: a script `add_amendment` honors the amendment's `possible = { is_at_war = yes }`. So the lapse can only be tested in a game with a war.

What would answer it: a save with a war under way and an allowed court law (a 1900–1950 save of either campaign), the same setup's war branch, then peace by console, then a month.

Related, from today's owner log: `judiciary_law_type_variable` OK (Guatemala), which phase 1's list awaits.

### B4. Nuclear delivery self-checks

**`nuclear_raze_rebuild`: OK.** The `raze` setup removed `nd_raze_sc_armed`, picked a major power not under Laissez-Faire at peace, and ran `nd_raze_city_run` on its capital. It ran under `tag CHL`, since DAR is the world's only major power, so it struck DAR:

```
common/scripted_effects/nuclear_raze_effects.txt:67: TE_NUCLEAR: type=raze; state=Doğu Trakya; share=0.38; lost=3976; nationalized=6248; date=February 12, 2009; country=
common/scripted_effects/nuclear_raze_effects.txt:288: TE_SELF_CHECK OK nuclear_raze_rebuild: Aerospace Industry in Doğu Trakya rebuilt at level=1745 expected=1745, gov=1.00 gov_before=0.00, methods put back 5 of 5 (type=2; date=February 15, 2009)
```

**`nd_icbm_force_sum`: OK by direct read; its line wasn't logged.** The check compares `modifier:country_nd_k_ratio_add` with `nd_sc_icbm_k_expected`, and the attack success with `nd_sc_icbm_attack_floor`. Read at 2009.2.12:

| Country | `nd_fields_icbms` | `modifier:country_nd_k_ratio_add` | `nd_sc_icbm_k_expected` | `modifier:country_nuclear_weapon_attack_success_add` | `nd_sc_icbm_attack_floor` |
|---|---|---|---|---|---|
| UNA | yes | 1 | 1 | 2 | 1.5 |
| ZHO | yes | 1 | 1 | 1.5 | 1.5 |
| DAR | (fields ICBMs, per the save) | 1 | 1 | | |
| BRZ (control) | no | | | | |

For each ICBM holder the counterforce sum equals what is expected and the attack success meets its floor: the check's OK condition. So the script-only field reaches the `modifier:` read. The once-a-game line itself needs three weekly pulses in a row after the `rearm`, which the crash cut off. The save's globals show the check had already logged once in this campaign (`nd_icbm_force_sum_done` set before the rearm), in a log since rotated.

**`nd_reach_state_adjacency`: no verdict.** Re-armed by `rearm` but never logged before the crash. The save's globals show it, too, had already reached a verdict in this campaign; its line is lost.

**The rest of the delivery list:**
- **Phase 1:** has no section of its own in the list; its self-checks are the three above.
- **Item 118 (2a), the AI's choice of focus:** in today's owner log only the USA writes `type=ai_focus` lines, 1952–1955, always `focus=1 reason=warheads`, with a stockpile of 8–11 against a desired 8–11. Consistent with the item (a power with its rivals within bomber reach builds warheads). One country is not the observer count the item asks for.
- **Item 121 (2a), an AI under an arms-control ceiling:** needs such an AI, which a console session can't make in the time.
- **Item 128 (2b), a rival's project hidden in the panels:** a GUI look, for the owner's eye.

What would answer the two missing lines: a second session on a copy of the same save, with the reads typed only while paused (or the checks' steps run from setups), and no `advance` past a `left_running`.

### B5. Treaties: does a frozen article keep its modifier?: can't be answered from the saves; not read in the session

The session crashed before this read. The saves can't answer it either: the engine applies an article's `source_modifier` and `target_modifier` without writing them into the country's saved modifier list, so a save shows neither presence nor absence.

**Frozen treaties exist** in 10 of the 12 saves. Each was frozen by the side in contravention, nearly always over a trade privilege or a goods transfer (the vanilla articles whose `non_fulfillment` freezes). Some run for decades:
- GER–ZAN, frozen by ZAN from 1943 to 1982, its contraventions rising from 1008 to 3057;
- HAW–GBR, about 72 years;
- CLM→HAI goods transfer, at 3903 contraventions against `max_consecutive_contraventions = 3`, still in force in 2020.

So a freeze has no time limit, and the maximum ends nothing. That may be vanilla's design; it is an observation for the treaty proposal.

One oddity: MEX–D71 is frozen by MEX in 1982 and 1994, though its only articles (MEX→D71 development assistance and a cultural exchange) have no `non_fulfillment` block and no contravention. Not shown to be the mod's: the freeze reason needs the game's treaty panel.

**The read that answers it**, on a copy of `rom_20620227` (the Roman 2062 save):

```
python3 -m game_qa read "c:BHA.modifier:country_legitimacy_min_add"
```

BHA's treaty with the player, frozen by BHA, carries the player's crisis resolution for BHA, whose `target_modifier` grants `country_legitimacy_min_add = 40`. The only other sources are three power-bloc principles at 20 or 25 (`scripts/query.py modifier-grants`). So 40, 60 or 65 means the frozen article's modifier still applies, and 0, 20 or 25 means the freeze removed it.

**Which side a Nuclear Program Freeze binds** ("Which side is frozen" in `docs/testing/nuclear-treaty-ai-playtest.md`): no `nuclear_program_pause`, `nuclear_disarmament` or `forced_disarmament` article exists in any save. The only nuclear-limiting articles are two mutual Nuclear Arms Limitation articles of 2046 in the player's treaties, neither enforced nor frozen. To answer it: in a session, enforce a `nuclear_program_pause` war goal on a country with a programme and read `modifier:country_nuclear_program_pause_bool` for both sides. The article puts the freeze in its `source_modifier`, with `maintenance_paid_by = target_country`.

---

## Issues filed

| Issue | What |
|---|---|
| #2735 | Cultural Hegemony: `ch_we_boycott_sgui` reads `scope:op` unguarded, 15,000 script errors in 12 minutes (and `ch_cultural_institutes_on` never set) |
| #2736 | Private Actors: `cc_names_firm` can never arm (it shares `te_pa_sc_cc_done` with `law_camp_chance`) |
| #2737 | Great Britain's investment pool runs away in a late game (154B on a 336M GDP); a comment adds its source, British-owned buildings abroad |
| #2738 | game_qa: verbs that type still run under `left_running`; a read into a running late save crashed it |
| #2739 | Private Actors works abroad place a building whose technology the host lacks |
| #2740 | Private Actors: dominant firms read an import share of exactly 1, zeroing their Market Power |
| #2741 | `pa_save_scan`: protection petitions read 0 though AI firms are answered |
| #2742 | `save_world_report`: a treaty's `binding_started_on` is read at the 1.14 key; frozen, withdrawn and enforced aren't read |
| #2747 | Private Actors: point prices and upkeep follow world GDP, which the player supplies (96–98% late), so AI firms are priced out of their holdings; a firm at its Funds cap buys nothing. Explains A1's late decline |
| #2745 | Army Logistics Centers employ up to a quarter of a late AI workforce (the mod's late units' goods upkeep at vanilla's one level per 10 supply); the AI keeps Naval Administrations it doesn't need. Holds the owner's decision (A8) |
| #2737 (third comment) | Most of Britain's labour shortage is the two military buildings of A8 |
| #1787 (four comments) | AI Construction Sites with no worker stall all construction; the self-check is spent early. The second corrects the first (only Peru's stall is shown to last) and adds Peru's missing capital site. The third: under the player Peru recovers, so the AI removes the site, likely by its spending cuts; fix options. The fourth corrects the third's recommendation |

## What remains unread, and what would read it

| Question | What would answer it |
|---|---|
| `nd_reach_state_adjacency` and the formal `nd_icbm_force_sum` line | A second short session on a copy of the 2009 save: re-arm, then let three weekly pulses pass with every read typed while paused |
| `automation_quotas`' own line in the Ottoman game | The same session, two monthly pulses after `quotas` (already proven in effect: 324 and 249 automated levels to 0) |
| Judiciary item 20 (habeas corpus lapses) | A save with a war under way (1900–1950 in either campaign) |
| Banking row 25's printed term | Six reads in the 2009 save (listed under A3) |
| Banking rows 27 and 28 | A player's dial moved by hand (test country D25) |
| PA timing, rule on against off | Two launches per save past 1930, through `profile` |
| PA verdicts lost to log rotation (21 checks) | Remove a done flag on a copy and play until the check arms |
| Whether Byzantium's full queue is what keeps British projects out, and what GBR's 23.4M income line is | A look at GBR's budget, construction and investment panels in `politeia of the romans_2062_02_27.v3` |
| Whether the AI's spending cuts are what remove Peru's capital site (A2: under the player it recovers) | Watching AI Peru's Lima for a week in `ottoman caliphate_2008_11_30.v3`, or a fix's self-check (#1787) |
| Whether Britain's navy shrank under its Naval Administrations, or the levels always outran it (A8) | Britain's fleet in the military panel of `politeia of the romans_2062_02_27.v3`, and of an earlier save of that game |
| B5, a frozen article's modifier | `read "c:BHA.modifier:country_legitimacy_min_add"` on a copy of the 2062 Roman save |
| Which side a Nuclear Program Freeze binds | A session that enforces a `nuclear_program_pause` war goal |
| Which event freed the other decolonization bursts (Britain's of 1946 is answered under A4) | The `DECOL_DEBUG` lines of those sessions, if their logs survive |
| Treaty withdrawals by article | A `debug_log` line in the costly articles' `on_withdrawal` hooks (a script change) |
