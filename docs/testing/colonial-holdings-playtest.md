# Colonial Holdings play-test checklist

What the next play-test should look at in the Colonial Empire panel's Colonial Holdings section (2026-10-24): the
territory and colonial-subject lists, their per-row buttons and the three confirmation popups they open
(`decolonization_events.402`-`.404`). In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and
the play-test list"): the section landed on the offline gate, and this list holds what only the game can show. Add new
sections newest last, and strike through a fixed item with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The Colonial Empire journal entry, or the Colonial Empire tab of the Timeline Extended window:
  the overview's "Colonies · Colonial subjects" line, then Colonial Holdings, the first section under it.
- **Quick setup.** A 1950s save of an empire with overseas colonies and at least one Colony subject and one
  Protectorate (Britain, France or Portugal after researching Decolonization). `event te_debug_colonial_empire.2`
  opens each popup for the largest target through the rows' own effects (options h, i, j), if a row's button will not.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `colonial_empire_release_state_sgui`,
  `colonial_empire_free_subject_sgui`, `colonial_empire_dominion_subject_sgui`, `Failed to fetch`, `je_colonial_empire_subject`
  and `decolonization_events.40`.

## The panel after the GUI audit (2026-10-27, issue #1210)

The audit's Colonial Empire findings (CE-1 to CE-11, `docs/audits/gui_audit/monuments_colonial.md`) reworked the
panel offline. The territory and subject lists are datamodels over every bloc and every subject
(`colonial_empire_blocs`, `colonial_empire_subject_capitals`), so the "+N more" checks above no longer apply: every
row has its own figures and buttons. International Pressure is a table of great powers, one script container a row
(`colonial_empire_gp_rows`). The overview is four of Banking's cells. Every text is at the house sizes, 17 for rows,
20 for subheadings and 16 for the overview.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `ce_subject_row` | A subject row of the datamodel reads its country through `State.GetCountry` (proven before only from a stored variable, gui_modding_guide gotcha #15). The first row drawn in a game reports once: OK when the row read the subject's name, BROKEN when it read none though the capital has an owner. | `te_ce_subject_row`'s two 1x1 widgets, `colonial_empire_selfcheck_subject_sgui` | Store each subject's capital on a script container (`colonial_empire_gp_row`'s shape) and read `ScriptContainer.MakeScope.Var('x').GetState.GetCountry`, the covert rows' proven chain, or show the subject through a scripted GUI's `ExecuteTooltip` (gotcha #11, way (b)). No line at all after a subject row has shown means the `_show` state did not fire: check the row is drawn, then the Grand Monuments naming line's precedent. |

## Our Stance on Colonialism and The Colonial Powers (2026-11-03)

The two sections that outlive the entry, and the tab that opens with Decolonization alone
(`te_ce_sec_stance`, `te_ce_sec_powers`, `te_ce_readout`; script in
`common/scripted_effects/decolonization_stance_effects.txt`). Quick setup: a 1950s great power with no colonies (the USA)
for the readout, and Britain or France for the entry's view. Search `debug.log` for `colonial_empire_stance_sgui`,
`decol_world`, `ce_pw_` and `Failed to fetch`.

| Check | Expect | If it fails |
|---|---|---|
| **A great power that falls in rank.** Use the console to lower a great power holding a stance below the rank, then wait a month. | In force reads "Dormant: not a great power"; the influence cost and the policy modifier are gone; Stay Neutral is still enabled. | The modifier stays: `decol_stance_refresh` did not run. |

## Starting again after it ends (2026-11-03)

The owner's report: failing the entry did not let it come back, in a 1910 save. The engine deletes a finished
`je_colonial_empire` record, failed or completed, and never activates the type again: that save holds no record of it,
active or inactive, for Britain, France, Spain, the Netherlands or the USA, against an inactive one on 211 other
countries. A monthly pass now adds the entry back (`ce_reentry_monthly`, `common/scripted_effects/decolonization.txt`,
run from `colonial_geography_on_action` straight after the separation cache's step) once a country has been due it for a
whole month (`ce_reentry_due`, `colonial_empire_triggers.txt`: the entry's research and `possible`, not decentralized,
not a revolution's rebels, no record of the entry, active or inactive, and a year since a voluntary end; over an
inactive record the add is refused, #1416). So a collapse waits ten years and a
secured empire never returns, as the rules always said. A voluntary end sets no cooldown, but the pass waits a year after
one (`ce_reentry_voluntary_hold`), a guard against a colony test that flickers. Every modifier an ending adds is now
refreshed, not stacked, since a second ending is reachable. Search `debug.log` for `TE_CE_REENTRY` (one line per add)
and `ce_reentry`.

What the save shows (its history charts, read with `scripts/analysis/save_country_probe.py`): Britain's entry started
about 1897.10 at 50, fell at the monthly cap of 1.67 to 0 by 1900.04 and collapsed, so its ten-year cooldown ran out a
few weeks before the save. France (1898) and Spain (1898) collapsed the same way, and had been free of the cooldown for
about two years without the entry. The USA's ended at 30 in 1897, a voluntary end, and it holds no separated state now,
so it does not return. Britain holds 18 states the cache marks separated from London (Kenya, Tanganyika, Lindi, Rift
Valley, Amhara, Ceylon, Fiji, the Solomon Islands and others), so it is very likely due the entry again; whether each
state passes the rest of the colony test needs its pops, which the probe does not read.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `ce_reentry` | `add_journal_entry` brings back an entry type the country has finished (no vanilla precedent re-adds a finished type of its own). The pass marks each country it adds the entry to, naming the country, and notes whether its entry had run and ended (`colonial_empire_has_ended`, set at every ending since this change). The next monthly pass reads the mark before it can add again. One line per add: OK when the entry is running, BROKEN when it is not though the country is still due it, each with `ended_before=yes` or `ended_before=unknown`. Only `yes` answers the question: `unknown` is a country that may never have held a record (the engine leaves some out), or one whose entry ended before the variable existed (Britain in the 1910 save). A country no longer due it gives no verdict, nor does a revolution's winner holding the loser's mark. | `ce_reentry_monthly`, step 1 | BROKEN with `ended_before=yes`: the entry stays active through a failure, as a dormant phase in place of `fail`. A collapse or the last colony's loss runs its outcome and sets its cooldown as now, then leaves the entry dormant until the country is due it again. Until then every add is wasted: one `TE_CE_REENTRY` line per due country every two months. BROKEN with `ended_before=unknown` only: `add_journal_entry` gave a country no entry at all; read the `debug.log` lines around it. |

**2026-11-12: OK, `ended_before=yes`, three times.** A 1.15.1 game, launch of 21:13, `debug.log`: the United
Netherlands (added 1933.1.28, OK 1933.2.27), Spain (1933.9.15, OK 1933.10.15) and the Commonwealth of Britain
(1935.10.10, OK 1935.11.9). Each had run the entry and ended it before. So `add_journal_entry` does bring back a type
the country has finished, and the fallback is not needed. The same session's other two adds gave no verdict, as
the pass intends for a country no longer due: Bornu (1933.8.6, during its civil war) and Egypt (1934.8.29) each
ended the new entry within its first month with a voluntary end, so the 1937.10.1 autosave shows both with no
record of the entry, `colonial_empire_has_ended` and Negotiated Withdrawal (a small bonus, +5 diplomatic reputation among others, for
ten years, decaying). The colony test did not flicker: each time the AI pressed Planned Full Decolonization seconds after
the add (`DECOL_DEBUG`), Bornu during the civil war that had made its states look like colonies (#1735, fixed in #1746).

**2026-12-02: OK, `ended_before=yes`, four times, on 1.15.3.** The owner's campaign, launch of 16:56 (`main` at
about `380a1d4f9`), `debug.log`: the Qing (`ZHO`, added 2001.11.5, OK 2001.12.5), the Iberian Union (2002.7.2, OK
2002.8.1), the United Netherlands (2002.7.10, OK 2002.8.9) and Zealand (`D29`, 2003.3.26, OK 2003.4.25). No add went
without its verdict.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **A second collapse.** Let the returned entry collapse too (`event te_debug_colonial_empire.1`, Collapsing). | A colonial subject that went through both collapses holds one Imperial Collapse Aftershock (`country_liberty_desire_add` +0.50, not +1.00), and the country one Colonial Empire Collapsed or Negotiated Withdrawal. | Two copies: `remove_modifier_if_exists_effect` did not run before the add in `on_fail`, `.201` or `.204`. |

## The AI's stance on colonialism (2026-11-03, issue #1370)

The AI no longer condemns the colonialism it practices: The Colonial Question (`decolonization_events.14`) never gives
an empire Condemn, halves Condemn's weight for a regressive power (again for a slaveholding one) and for a partner of an
empire, and the monthly pass (`decol_stance_monthly`) drops Condemn from an AI empire once its 24-month cooldown is
over. Design:
`docs/systems/mod_systems/decolonization.md` § The AI's Stance on Colonialism. **What right looks like** is the
system's design target (that doc's Overview): "most colonial powers except the top 2-3 GPs will lose most of their
colonies". Quick setup: the owner's 1910 save (`new york_1910_05_13.v3`, where twelve great powers condemned and none
supported), or an observer game from 1836 to the 1950s. Read stances in the save (`gp_anti_colonial_stance`,
`gp_pro_colonial_stance`) or on each power's Colonial Empire tab through National Info, and the bars on the Colonial
Powers list. Search `debug.log` for `ai_condemn_factor_order`.

**Who condemns less.** Racialized Citizenship and the slavery laws count as regressive, and they are common starts:
vanilla starts the USA, Brazil and Belgium on Racialized Citizenship and Brazil and the Ottoman Empire (TUR) on the
Slave Trade. In the 1910 save the regressive condemners without an empire are the USA and Brazil (Racialized
Citizenship), TUR (Slave Trade) and India (BHA, Debt Slavery). A regressive power condemns at 62-80% instead of 87-98%
(Condemn 13-19.5 : Neutral 5 : Support 0-3, against 26-39 : 1 : 0-3), and at 33-49% when it is also allied with an
empire; slavery halves Condemn again (owner, 2026-11-03), so TUR and India condemn at 45-66%, or 20-33% beside an
empire. This is intended: a segregated or slaveholding power is a less convincing anti-colonial champion until it
reforms.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `ai_condemn_factor_order` | `ai_chance` applies its modifiers in order, so the `factor = 0` placed after Condemn's adds holds an empire's weight at 0 (at least 11 before it). No vanilla script shows that order matters. Once a game each: BROKEN when an AI that holds a colony, a colonial subject or the entry takes Condemn in `.14`; OK when such an AI takes Neutral or Support while it had the influence for Condemn. One OK is weak evidence, because a wrong order still leaves Support a share; read the verdict as no BROKEN line over a full observer run. Lines carry `country=` and `date=`. **First OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46): Great Britain, 19 July 1952, and no BROKEN line in the logs that survived (1946 to 1954.6; the run's first 17 years had rotated out): weak evidence, as above | `decol_selfcheck_empire_condemned` / `_declined`, `decolonization_stance_effects.txt`, called first in each of `.14`'s options | Make Condemn's weight one script value that order can't change: `decol_ai_condemn_weight` in `decolonization_stance_values.txt`, a `value` with `if` blocks that adds the terms, multiplies by the two halves and sets 0 for an empire or without the influence; then `.14`'s option a reads `ai_chance = { base = 0 modifier = { add = decol_ai_condemn_weight } }`, or the engine's equivalent. |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The balance target.** An observer run into the 1950s-60s. | The top two or three colonial great powers keep most of their colonies; the smaller colonial powers lose most of theirs. Great powers without colonies, with an elected government and without a regressive or colonizing law (a reformed USA, a democratic France or Britain after their empires) still mostly condemn; the regressive ones (the USA and Brazil while on Racialized Citizenship; TUR and India, holding slaves, least of all), the illiberal ones (an autocratic Russia or China, a single-party state that is not a Council Republic) and allies of an empire more often stay neutral or support. | Every empire holds on: the empires now back one another and too few powers condemn. Lower Support's +10 for an empire or the +8s for a partner, a colonizing law and an illiberal government, or raise Condemn's factor for a regressive or slaveholding power or a partner (`decolonization_events.14`). Still collapsing within 34 months (30 at the old 1.667 cap): look for condemners that hold an empire (the review should have cleared them). |

## The religion a release forms with (2026-11-12, issue #1499)

`form_decolonized_country` now passes `religion =` to `create_dynamic_country`: the metropole's own (`.religion`, which
changes nothing), or the released culture's when the metropole's state religion is atheist. Before, a release from an
atheist metropole kept State Religion with no religion, and vanilla's `law_state_religion` `on_activate` logged
`set_state_religion effect [ ... doesn't exist ]` at `common/laws/00_church_and_state.txt:37` once per country formed.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `decol_new_country_religion` | The released country's state religion is the one passed in. Once a game for a non-atheist metropole (every observer run that releases anyone: shows `.religion` on a country is its state religion, so the pass changes nothing) and once for an atheist one under a church law other than State Atheism (rare: shows `religion =` is honoured; a State Atheism metropole is left out, since the inherited law's `on_activate` sets atheism again whatever `religion =` says). Lines carry `country=`, `parent=` (a tag, which can print blank) and `date=`. Since 2026-11-17 the atheist case has its own name, `decol_new_country_religion_atheist`. **First verdict: OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46), 26 March 1952, for D32 (the parties created in that second were Northern Cape's), released by a planned decolonization; the line, one name for both kinds then, didn't say which kind its parent was, and `parent=` printed a null country | after the `random_list` in `form_decolonized_country`, `common/scripted_effects/decolonization.txt` | For the common case: pass the religion only for an atheist metropole, which means two `create_dynamic_country` blocks per colour branch. For the atheist case: set the religion in the legacy block after the call (`set_state_religion = scope:new_country_religion` on the capital's owner) |

## A civil war of its own, and the minor's Planned Decolonization (2026-11-13, #1735)

In the 2026-11-12 game (1.15.1, 1929–1939) the re-entry pass gave Bornu the entry during its civil war (1933.8.6): the
uprising had cut Timbuktu and Inner Mauritania off from the capital, so both read as colonies. Twelve seconds of play
later the AI pressed Planned Full Decolonization and released both, at a bar of 50. Egypt released Palestine the same
way (1934.8.29) with no civil war: the button gave every minor +30 whatever its state (whether either was under
pressure as well, for another 30, no save shows). Now the pass waits out a
civil war of the country's own (`colonial_in_own_civil_war`, last in `ce_reentry_due`; a colony's secession, recorded
as a war of independence, doesn't count), no AI lets a colony go during one while its entry runs with its bar at 40 or
more (the three release buttons and the release options of `.1`, `.3`, `.9`, `.13` and
`.75`; `colonial_ai_holds_colonies_in_civil_war`), and the minor's +30 needs three condemners, three badly unaccepted
colonies or a bar below 40. `test_colonial_civil_war_hold.py` holds the script offline. Search `debug.log` for
`DECOL_DEBUG` and `TE_CE_REENTRY`.

`colonial_in_own_civil_war` reads a civil war from the rebel country (`civil_war_origin_country` and
`is_revolutionary` / `is_secessionist`, as `nd_in_civil_war` does); no launch has shown that reading. Two once-a-game
self-checks compare it with the civil-war layer's own pointer, `te_cw_origin` (`colonial_civil_war_selfcheck`,
`decolonization.txt`, on every country's monthly pass).

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `ce_civil_war_read` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, July 15, 1837: `rebels=Baluchistan Uprising`) | On a live rebel (the layer's `te_cw_origin` names a live country other than itself): the country it rose against reads a civil war of its own. OK when `colonial_in_own_civil_war` is true there. | `colonial_civil_war_selfcheck`, first branch | The hold and the re-entry wait never apply. First check the `TE_CIVIL_WAR` lines: a rebel whose pointer the layer moved to a revolution's winner (`te_civil_war_repoint_uprisings`) can read BROKEN with nothing wrong. Otherwise read the war from the layer: `var:te_cw_origin ?= scope:ce_cw_self` in place of `civil_war_origin_country` in `colonial_in_own_civil_war`. |
| `ce_civil_war_over` | On a secession that won (a secessionist the month before, which the country it left then read as its civil war; alive; its `te_cw_origin` removed by the layer at the war's end): the country it left, with no other uprising against it, no longer reads a civil war. OK when `colonial_in_own_civil_war` is false there. | `colonial_civil_war_selfcheck`, second branch | The winner keeps `civil_war_origin_country` and a rebel flag, so the hold never lifts for the country it left. Same fallback: read the layer's pointer, which the layer removes at the war's end. |

| Check | Expect | If it fails |
|---|---|---|
| **A minor keeps its colony without pressure.** An AI minor holding one colony with no condemners and a bar of 50 (Egypt with Palestine). | It keeps the colony for years, unless three great powers condemn it, three colonies are badly unaccepted or its bar falls below 40. | It still releases within months: another term or event carries it; read the `DECOL_DEBUG` lines for which. |

## The Garrison's anger follows the groups' stance (2026-11-26, #2060)

The Military Garrison's anger at home no longer names the Intelligentsia and the Trade Unions: `colonial_garrison_ig_refresh`
adds `colonial_garrison_ig_modifier` (`interest_group_pol_str_mult`, -5% at level 3) to every interest group whose stance on
Colonial Exploitation is disapprove or worse (`sr_ig_anticolonial`), from the entry's monthly pulse. No self-check line: the
engine facts it rests on each already have a use in the mod (`law_stance` in interest group scope, in `zz_te_party_join_weights.txt`
and `sr_hold_ig_refresh`; an interest group modifier at a `local_var:` multiplier, in `sr_hold_ig_refresh`).

| Check | Expect | If it fails |
|---|---|---|
| **It ends with the entry, and with the programme.** Step Garrison to 0, and separately let the entry end. | No group carries it after the next pulse (level 0), or at once (the entry's end). | `colonial_empire_je_cleanup_effect`'s removal. |

## A player's subject asks first, and the bloc's land (2026-12-04, play-test notes D1)

While an AI subject's overlord is a player (`decol_overlord_decides`), its three release buttons ask the overlord
(`.405`), its release options in `.1`, `.3`, `.9`, `.13` and `.75` weigh 0, and its declarations go to the overlord
(`.70.e` sends `.406`). The separation fill counts the bloc's land: our direct subjects', and our overlord's and its
other direct subjects' (`decolonization.md` § A Player's Subject Asks First, § The bloc's land). Setup: a player
overlord with an AI Colony or Protectorate subject that holds colonies of its own and runs `je_colonial_empire`
(console `event te_debug_colonial_empire.1` as the subject, if the tag switch is allowed; otherwise wait for one).

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `ce_fill_front` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 1, 1836: `country=Great Britain`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | Once a game, the first country whose capital borders a state of its own by land reports whether the first land rings joined that state, read before the near islands and the states in the way can join it. OK proves the front list (`add_to_variable_list`, `every_in_list`, `clear_variable_list` in `ce_fill_rings`) and the neighbour walk. | `ce_fill_front_selfcheck`, `colonial_geography_effects.txt` | Every state but a capital reads separated. Go back to the ring fill (every unjoined state of the bloc tests its neighbours each ring, as in the D1 commit). |
| `ce_bloc_fill` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 1, 1836: `subject=Kishi Zhuz overlord=`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | Once a game, the first subject whose capital borders its overlord's land (not across a strait) reports whether the separation fill joined that overlord's state, with the overlord carrying the pass's bloc mark (`ce_fill_bloc`). OK proves `ce_fill_every_bloc_member`'s `$EFFECT$ = yes` parameter on the overlord, `overlord` as an effect, and the owner test the rings make. It does not exercise `every_direct_subject`: see the bloc's land check below. | `ce_fill_bloc_selfcheck`, `colonial_geography_effects.txt` | Write the walk out three times instead of the `$EFFECT$` parameter; if it still fails, replace `owner = { var:ce_fill_bloc ?= ... }` with an `OR` of the bloc's countries saved as scopes. No line at all after a few years means no subject's capital borders its overlord's land: read it from the census (`TE_CE_CENSUS`). |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **Freed while the popup waits.** With Our Subject's Colony Declares open, free the subject (or, in multiplayer, have a person take it over), then pick Fight. Separately, with A Subject Asks Leave open, free the subject, then Forbid. | No war starts and no land changes hands; the former subject's lock ends. The refusal costs it nothing (no Colonial Release Forbidden, no stability hit). | A war for an independent country, or the refusal's modifier on it: the subject tests in `decol_iw_overlord_answer` or `decol_overlord_forbid` did not hold. |
| **The hold's exits.** Switch to the subject's tag, or free it, with a request out. Separately, switch the Decolonization game rule off with a popup open, then answer it. | The hold lifts at once: as an independent country, or played, it decides itself; a request still out is never answered and lapses within 120 days. With the rule off, the answer opens nothing and forms nothing. | The buttons stay held: `decol_overlord_holds_releases` reads a stale variable (it should also read `decol_overlord_decides`). |
| **The bloc's land.** A subject whose land is split by its overlord's two or more states; and one split by a sibling subject's (this exercises `every_direct_subject`, which no self-check reads). | A month on, the census reads the far part not separated in both; the subject's Colonial Holdings no longer lists it. | Still separated through the overlord: see the self-checks. Only through a sibling: `every_direct_subject` as an effect iterator; write the siblings' walk as `every_subject_or_below` with `is_direct_subject_of`. |

## Support Colonial Empire (2026-12-04, the owner's note on the release requests)

An overlord's pact with a subject's colonial empire (`decolonization.md` § Support Colonial Empire): the subject's bar
rises by up to +0.5 a month over six months; the overlord pays 10% a year of the subject's colonial GDP base (a Colonial
Development line in the Budget panel), its infamy decays 25% more slowly, and its own bar falls by 0.2 a month while its
own entry runs. Setup: an overlord with a Colony or Protectorate subject that holds colonies and runs `je_colonial_empire`
(Britain or France in the 1950s, or console `event te_debug_colonial_empire.1` as the subject). Logs: `debug.log`, search
`TE_SELF_CHECK` and `decol_support`.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `decol_support_pact` | Once a game, the first overlord's monthly pass after a subject accepted (the subject marked `decol_support_signed` with that overlord, 62 days) reports whether `has_diplomatic_pact = { who = <subject> type = decol_support_colonial_empire }`, read from the overlord, finds the pact. Rule off, entry ended, freed subject and war are left out. | `decol_support_selfcheck`, `decol_support_effects.txt` | The support gives and costs nothing. Track the pact in a variable on the subject instead: set it in `accept_effect`, clear it in `manual_break_effect` and a new `auto_break_effect`, and read it in `decol_support_pact_held`. |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The rule off.** Switch the Decolonization rule off mid-pact (inside the first 12 months, and once after). | The subject's term goes to 0 at once. The overlord's modifiers and its own term go within a month. After the first year the pact itself ends; inside it the pact may stay listed until the forced months run out, giving and costing nothing. | Costs stay: `decol_support_refresh_due` does not see them, or the on_action call moved under a rule gate. |
| **An AI overlord.** Watch Britain or France in an observer run, 1950 to 1970. | An AI overlord offers support to a subject whose bar is under 50 when it can afford it, and ends it once the subject's bar is back at 80, or its own falls under 25. Supported subjects press their release buttons less often. A supported AI subject whose liberty desire reaches 75 breaks the pact (console `add_liberty_desire`). | Never offered: read `will_propose`'s gates against the overlord (income, infamy decay, its own bar). Offered and broken every year: the recovered line is too close to the offer's. |

## Settler exodus (2026-12-18, proposal Decolonization 3)

`decolonization.md` § Settler Exodus. A release or a lost war moves a share of the empire's people from the new country to the empire's capital, and the census books each move at both ends.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The census pairs the move.** Under Demographics Full, release a territory with 100,000 or more of our people (Algeria from France, Kenya from Britain), then `event te_debug_demog.120` before the capital's next census step. | The capital lists `te_dg_rs_in` about the people the notice names; the new country's state lists `te_dg_rs_out` the same. After the step, the capital's net migration in the Census panel is not about minus the arrivals. | The counters are missing: `te_demog_has_census` failed on a state that changed hands (the source) or the capital. The arrivals are counted twice: the residual also read them, and the step's `te_demog_rs_take` did not run on them. |

## Home rule (2026-12-19, proposal Decolonization 4)

`decolonization.md` § Home Rule. Release a territory as our protectorate, from `.402` or a declaration's `.70`.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `decol_home_rule` | Once a game, right after the pact: the new country is our subject and a protectorate. | `decol_home_rule`, `decolonization.txt` | Home rule frees the territory outright. Make the pact a day later, from a hidden event on the empire that reads `decol_home_rule_of` on the new country. |

## The pace of decolonization (2026-12-19, proposal Decolonization 1)

`decolonization.md` § The Pace of Decolonization: Planned Full Decolonization in stages, a collapse's declarations with no Fight, declarations during the lockout, no fall with no territory left.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The AI empires' shape.** An observer run, or the next play-test saves, 1930 to 1990: the release dates of the countries an empire frees (the evidence report's A4 reading: `recently_decolonized` days left). | No empire frees more than three countries on one day; Britain's and France's territories go over three or four decades; a collapse frees two or three; a country whose entry holds only subjects doesn't collapse. | One day with many: a stage of `decol_planned_step` forming several (a region), or a path this didn't touch (the Captains' Revolt's step-aside, `.75.a`). Faster than the model: the lockout's declarations, `decol_lockout_declaration_days`. |

## The AI's monthly review and one renewed bonus (2026-12-23)

`decolonization.md`: an AI overlord frees a subject at 75 or more liberty desire, and a liberal one raises a colony at 50 or more to a dominion.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The AI's review.** In an observer run's log, read the `TE_INFO decol_ai_review` lines, two a review: the empire, then the subject. | One country frees or raises one subject at a time, at least six months apart, and none during its own civil war. | Many in one month: `decol_ai_review_wait_start` isn't holding. None at all by 1950: read the liberty desire of the AI empires' subjects first, then `decol_ai_may_devolve`. |

## Prestige against the first country's (2026-12-28)

`decolonization.md` § Stability Bar Formula: the bar's prestige term (-2 to +2 a month), acceptance by people, and the monthly limit of 1.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The empires' shape from 1946.** A long game of the 1946 start to 1958 or later: the `colonial_empire_d_*` variables and the bar in the saves, and the release dates. | The American bar climbs and its territories stay. Britain's, France's, the Dutch and the Belgian bar are near 20 by the early 1950s and fall on from 1956. They collapse about 1958 to 1959, and each then frees a territory every three months: `TE_INFO decol_wave` logs each step past the third with the monthly change that decides it. | The American bar falls: read which term is under -1 (Colonial Crisis, a year after any release elsewhere, takes 1). A collapse stops after three: the `TE_INFO decol_wave` line's drift is 0 or more; if no line, the monthly step never ran. |

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `decol_top_prestige` | Once a game, in the first month: no country has more prestige than the figure the term divides by. | `decol_gp_prestige_on_action`, `extra_on_actions.txt` | `ordered_country` doesn't add its first country in a script value: walk `every_country` with a `min =` instead. |
