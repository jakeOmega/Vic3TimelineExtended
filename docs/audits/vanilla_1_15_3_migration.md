# Vanilla 1.15.3 migration record (2026-12-01)

The mod's last migrated version was 1.15.2. Hotfix 1.15.3 "Ivan-Chai" came out on 2026-12-01 and changed 552 of
the files the vanilla mirror tracks (548 modified, 4 added; mirror commit `6e2cc48c`, on `95c5f73a` for 1.15.2).
This is what the hotfix did to the mod, what was changed, and what is left for the owner. Method:
`docs/guides/vanilla_patch_runbook.md`, in one sitting, with both versions in the mirror: the GUI overrides were
3-way merged on their exact base and every `REPLACE:`/`INJECT:` target was diffed between the two commits
(`vanilla_patch_diff.py targets 95c5f73a 6e2cc48c`). No patch notes were out on the day.

The hotfix's largest pieces: interest group strength by pop type moved from multipliers to a flat base strength
set by law; protectorate and tributary treaty articles; Trade Centers that expand only while their state lacks
trade capacity and may downsize; a construction amount menu (25, 50, 100 levels) and bulk building actions;
Dynamite adding construction speed in mountain states; personal unions allowed to change governance principles
but held to a monarchy; a stronger troopship.

## What changed under the mod, and what was done

| Finding | Evidence | Done |
|---|---|---|
| `base_values` lost `country_officers_pol_str_mult = 3` and `country_soldiers_pol_str_mult = 1.5`. Every vanilla army model and bureaucracy law, Religious Schools, Homesteading, Peasant Proprietorship, the three free speech laws and the Schools institution now set a flat `country_<pop type>_pol_str_add` ("Base Political Strength of each of the X", 15 new modifier types) where most had a multiplier. The mod's Private Military Contractors, Contracted Administration and Automated Bureaucracy set none, so under them officers, soldiers, aristocrats and bureaucrats sat below every vanilla law of their group; and with the ×4 officer base gone, an officer multiplier weighs about four times what it did | `vanilla_patch_diff.py parsed`: `base_values`, 25 laws; engine docs, 16 added modifiers | Owner call 1 |
| Vanilla's governance principles: personal unions may now change them (dropped from the group's `change_allowed_trigger`), but every law but the two monarchies refuses a personal-union or crown-land subject in `can_enact`. The mod's Neocameralism and Direct Democracy had no such gate | Target sweep: `lawgroup_governance_principles`, seven laws | Ported: both carry vanilla's `trigger_if` |
| Vanilla's troopship: carrying capacity 1.25 → 2, naval invasion efficiency +0.25 (none before). The mod's five later troop ships carried 0.5 to 4.0 with +10% to +50%: the Amphibious Assault Ship, "Modern LHA: replaces vanilla troop ship", carried less than the ship it replaces | `parsed`: `ship_types` | Owner call 3 |
| Vanilla's Market panel gained a Straits tab in slot 3 (Food Security and Members move to 4 and 5). The mod's Climate tab sat in slot 5: the merge had no conflict there and kept both `fifth_button` sets | § 5 merge of `market_panel.gui` (2 conflicts, both two blocks appended after Members' content, kept side by side) | Owner call 2 |
| Seven REPLACEd ideologies changed (four moralists and Shinto/Hindu/Buddhist take Total Separation at disapprove, the revolutionary socialist movement's economic stances, Ilustrado's duplicated National Guard line) | Target sweep, all generator-owned | `apply_ideologies.py` |
| Seven GUI overrides changed in vanilla, and the `custom_tooltip.gui` fixture | § 5 loop | See GUI |
| 41 companies changed (building lists, home states, `ai_will_do`) under the mod's `INJECT`s; vanilla's own building lists moved for Allatini Mills, Douro Wine, CGV, FCM, Krupp, Schneider-Creusot | `parsed`: `company_types`; each new list checked against the mod's appended buildings | No collision (`Duplicate base building type` needs a building on both); `gen_pa_concession_pull.py` restated the concession pull for the new lists; `gen_private_actors.py` and `gen_cred_monopoly_ladder.py` follow Allatini Mills (food industry and farms), Douro Wine (vineyards, port) and Krupp (arms and munitions), whose `building_types` moved. Neither was on the runbook's regenerate list: the preflight's freshness tests caught them, and both are on it now |
| Vanilla moved banana plantations off Beira, Estremadura, Alentejo and Marrakech onto Cape Verde and the Canary Islands, whose arable land went from 7 to 33 | `game/map_data/state_regions` diff | `resources.py` rewrote the two copies |
| Vanilla's power plant `ai_value` gained a term favoring industrialized, populous states (manufacturing levels × 100 × population in millions, at most 2, capped at 8000). The mod's `INJECT:building_power_plant` restates the whole field (#1822), and an `INJECT`ed script-value field replaces vanilla's, so the term never reached the game | A field-by-field check of each changed `INJECT:` target against the fields the mod's block sets: this was the one replaced field (the others are `modifier` blocks that sum, company building lists that append, and generator-owned ideologies) | Ported; `test_ai_building_values.py` compares the term with vanilla's |
| Vanilla defines 1,383 scripted effects (+1, `acquire_subject_through_treaty`) | `test_scripted_effect_budget.py` | `VANILLA_EFFECTS` 1,383; the mod has 582 of room (5,724 of 6,306) |
| Engine reference docs and catalogs were 1.15.2's | | `vanilla_parsed/` rebuilt; `docs/engine/` rendered from the 1.15.3 dump; the effect/trigger catalog (+8, −0), its context list (+4, −0), the asset catalog (+`construction_amount_menu.gui`) rebuilt; 3 loc accessors folded (`GetGDPChangeOverPastYear`, `GetGDPGrowthOverPastYear`, `GetGDPGrowthRanking`); the culture-merge reads rescanned (only the version moved) |
| `supported_game_version` 1.15.2 | The launcher's version warning | `.metadata/metadata.json` → 1.15.3 |

## Engine surface

The game binary changed and no Modding-Digests dump existed, so `python3 -m game_qa script-docs` took the
mods-off dump unattended (pinned at `~/src/vic3-engine-docs/1.15.3/docs`), under the runbook's standing launch
grant, and restored the owner's files. `vanilla_patch_diff.py docs --mod-uses --show-changed`: nothing removed
from effects, triggers, event targets, modifiers or on-actions.

- **Added**: the trigger `trade_capacity_delta`; the event target `ai_become_subject_value`; the modifier types
  `country_<pop type>_pol_str_add` for all 15 pop types and `country_liberate_without_secession_movement_bool`
  (Mass Propaganda grants it); the on-action `separatist_arms_caches_remove_on_state_lost`. Script: the scripted
  effect `acquire_subject_through_treaty`, the scripted triggers `ai_is_threatening_neighbor` and
  `trade_center_downsizing_allowed`, three infamy script values, the static modifiers `separatist_arms_caches`
  and `argentinian_frontier_modifier`, the treaty articles `establish_protectorate` and `establish_tributary`
  (Alliance, Defensive Pact and Guarantee Independence exclude both).
- **Removed**: the define `NDiplomacy|INTEREST_CAPITAL_NEIGHBOR_TARGET_INVOLVEMENT` (each interest tier now has a
  `neighbor_involvement`) and two loc keys; the mod used none.
- **Changed meaning, same name.** `has_or_is_contesting_state_in_state_region` and
  `owns_entire_or_is_contesting_state_region` now count a diplomatic play as well as a war; the mod uses
  neither. The character modifier types gained `tags = { army }` or `{ navy }`; the mod defines none.
- **Not ported: vanilla now gates the high tier of each hull's armor, guns, propulsion and range modules** behind
  a later technology (76 modules). The mod's 76 `_high` modules have no gate and come with the hull. Choosing a
  technology for each is design work, not a breakage: an issue holds it.

## GUI

Vanilla changed 19 GUI files, seven of which the mod overrides by path. All seven were 3-way merged on 1.15.2
(`git merge-file`, BOM and CR stripped) and proved: the non-blank changed lines of `diff(1.15.2, mod)` equal those
of `diff(1.15.3, result)`. Each file's insertions match vanilla's own diff of it.

| Override | Conflicts | What the mod's copy now takes from vanilla |
|---|---|---|
| `building_browser_panel.gui` | 0 | The bulk actions line: subsidies, privatization and auto-expand for a whole building type |
| `building_details_panel.gui` | 0 | The construction amount menu on Expand; "always privatize" on a type |
| `market_panel.gui` | 2, resolved by hand | The Straits tab and its content; see owner call 2 |
| `right_click_menu.gui` | 0 | The construction amount menu, "hand to AI", the always-privatize toggles |
| `states_panel.gui` | 0 | The construction amount menu on a building row, the state's trade capacity tooltip, the queue's go-to button |
| `states_panel_buildings.gui` | 0 | The construction amount menu's open state on a building |
| `tooltip.gui` | 0 | Vanilla's three new lines |

- **The two conflicts**: vanilla appended `market_panel_straits_content` after Members' content, where the mod
  had appended its Climate tab's content. Both stay, vanilla's first.
- **The clean merge that wasn't**: the strip took vanilla's Straits button without a conflict and kept the mod's
  Climate tab on `fifth_button`, now vanilla's Members. Found by reading the strip, not by the proof, which
  compares the mod's lines and passed.
- **Gates.** No line vanilla added sits inside a block whose `visible` or `enabled` the mod changed (a script
  over all seven files).
- **Dropped names.** One loc key left vanilla's GUI (`NATIONALIZE_FILTERED_BUILDINGS_LABEL`); no mod GUI file names
  it. Every changed vanilla type the mod redefines is in one of the seven files.
- **Fixtures.** `test_fixtures/vanilla_gui/custom_tooltip.gui` is 1.15.3's; `gen_law_effects_gui.py` reran to the
  same output. The other fixtures' files did not change.

**Verified clean.** No mod entry, event or English loc key collides with anything the hotfix added (32 entries,
1 event, 144 keys). Of what vanilla removed, the mod used nothing. The mod sets and reads no define vanilla
removed or changed. The changed `INJECT:` targets take vanilla's additions beside the mod's: the trade center's `should_auto_expand` and
`can_downsize`, Dynamite's tooltip, Mass Propaganda's new modifier, the free speech laws' academics, Homesteading
and Peasant Proprietorship's farmers, the bureaucracy and army model laws' new adds (the mod's `INJECT`s on them
set no strength), and the troopship's capacity under the mod's obsolescence `INJECT`. `on_state_owner_change`
gained vanilla's separatist caches entry beside the mod's eight blocks. No mod event redefines a vanilla event.
The § 6b mirrors hold: `base_values` still has `country_loan_interest_rate_add = 0.2`; no rank, Laissez-Faire,
finance technology, health, child or women's rights law, subject type, scripted rule, power bloc name or
principle file changed. The maps' other generators, the regions and the culture merges came out unchanged.

## Owner calls

1. **Interest group strength: the mod's laws anchored to their peers** (owner, 2026-12-01). The scale of the new
   add isn't documented; vanilla's own conversions fit one reading. Homesteading's farmers went from ×1.25 to +0.5
   base and Peasant Proprietorship's from ×1.15 to +0.25, so a farmer's base is near 2; Professional Army's
   officers went from ×4.5 (the base ×4 and the law's +50%) to base + 25, which matches an officer base near 7;
   its soldiers from ×2.5 to base + 1.5, a soldier base near 1. On that reading vanilla kept Professional Army
   and lowered the other army laws' officers by a third to a half.

   | Law | 1.15.2 | Now |
   |---|---|---|
   | Private Military Contractors (army model) | officers −20% (×3.8 on the ×4 base, 84% of Professional Army's ×4.5) | officers +20 base, soldiers +1; the −20% dropped, as it would now cut a fifth rather than a twentieth. Armed Forces −10% stays |
   | Contracted Administration (bureaucracy) | bureaucrats −25%, capitalists +15% | aristocrats +5 base and bureaucrats +5 base, the group's lowest; both multipliers stay |
   | Automated Bureaucracy (bureaucracy) | bureaucrats −25%, engineers +15% | the same +5 and +5; both multipliers stay |
   | Littoral Defense (navy model) | officers −10% | officers −2.5%, its old weight on the old base |

   The play-test list checks the reading: the Armed Forces' clout under Private Military Contractors should come
   to about four fifths of Professional Army's.
2. **The Market panel's tabs: seven slots** (owner, 2026-12-01, after weighing six slots with one tab moved to the
   Timeline Extended window, and the loss of the Climate tab's read-only view of another market, which National
   Info doesn't carry: the 2026-11-02 National Info design left Global Warming out partly because this tab showed
   it). The strip is `te_tab_buttons_seven`, `te_tab_buttons_six` with a seventh slot, and the mod's Climate and
   Reserve take slots 6 and 7 after vanilla's five. The seven labels together come to about 561 units of the
   strip's 524 at the house budget's margin, so every tab is narrower than vanilla's when both of the mod's show;
   each label fits a seventh of the strip at the tab font alone (`SEVEN_SLOT` in the two layout tests).
3. **Troop ships: ×1.6 capacity and +0.25 invasion efficiency, as vanilla's troopship** (owner, 2026-12-01).

   | Ship | Capacity | Invasion efficiency |
   |---|---|---|
   | Amphibious Assault Ship | 1.2 → 1.92 | +20% → +45% |
   | Marine Assault Ship | 1.6 → 2.56 | +25% → +50% |
   | Expeditionary Fast Transport | 0.5 → 0.8 | +10% → +35% |
   | Expeditionary Sea Base | 2.0 → 3.2 | +30% → +55% |
   | Orbital Support Mothership | 4.0 → 6.4 | +50% → +75% |

   `test_ship_modules.py` (`TroopCapacity`) holds each to vanilla's troopship, so a vanilla change fails it until
   the five are re-derived.

## In-game checks

Listed in `docs/testing/vanilla-1-15-playtest.md` § "1.15.3 hotfix". None gates the merge.
