---
name: add-formable-country
description: Add one or more new formable countries to the Vic3TimelineExtended mod, with optional government-flavored dynamic names. Use whenever the user mentions adding a "formable", "unification", "nation formation", "pan-X union", "Greater Y", or wants a new tag that other countries can form into (Pan-African Union, Intermarium, Greater India, etc.) — even if they don't say the word "formable". Also triggers when the user wants to convert an existing minor formable into a major one (candidacy + leadership/unification plays), or wants to add government-conditional dynamic names to a tag.
---

# Add a formable country

## When to use

The user wants the mod to support forming a new country tag — by states-control (minor formation) or candidacy + diplomatic plays (major formation, like vanilla Germany / Italy / Yugoslavia). They may also want each variant of the formed country to display a different name based on government type (republic / communist / fascist / monarchy / theocracy / technocracy), like how vanilla USA becomes "United Syndicates of America" under communism.

This skill is a workflow, not a script — every formable involves judgment calls (cultures, capital, geography, name flavor) that need user input or grounded research. Drive the workflow; don't try to one-shot a full file dump.

## Decisions to make first (ask the user, don't guess)

Before touching any files, lock these decisions for each country. Use `AskUserQuestion` with 1–4 questions if any are ambiguous.

1. **Tag** (3 letters). Verify it's unused: `grep -rE "^TAG = " "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/common/country_definitions/" common/country_definitions/` (run from the repo root). Vanilla uses ISO-ish codes; pick something semantic (AFU = African Union, INM = Intermarium).
2. **Minor or major formation.** Major = competing candidates among same-culture great powers, leadership/unification diplomatic plays (rich gameplay, lots of files). Minor = whoever directly controls enough required states forms it (lightweight). Default to major when there are realistically multiple cultural candidates (continental / pan-X formables); minor when one country is the obvious unifier.
3. **Tier**: principality → kingdom → empire → hegemony. Match the scope.
4. **Primary cultures.** Verify each exists: `grep -E "^<culture>\s*=" "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/common/cultures/00_cultures.txt"`. Watch for vanilla quirks: `british` (not `english`), `berber` (not `amazigh`), `panjabi` (not `punjabi`), `oriya` (not `oria`), `telegu` (not `telugu`), `byelorussian` (not `belarusian`).
5. **Capital state.** Pick the historical/cultural capital. Verify with `grep -nE "^STATE_X = \{" "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/map_data/state_regions/"*.txt`.
6. **Geographic anchor**: a vanilla `geographic_region_*` (preferred), an explicit state list, or a new mod-side region. Vanilla regions to know: `geographic_region_europe`, `geographic_region_africa`, `geographic_region_subsaharan_africa`, `geographic_region_north_america`, `geographic_region_india`, `geographic_region_south_east_asia`, `geographic_region_yugoslavia`, `geographic_region_greater_germany`, `geographic_region_scandinavia`. Full list: `grep -hE "^geographic_region_[a-z_]+ = \{" "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/common/geographic_regions/"01_*.txt 02_*.txt 03_*.txt 04_*.txt | sort -u`.
7. **Tech gate.** Era-6 mod tech `decolonization` (`common/technology/technologies/era_6.txt`, currently line 784) for Cold-War / decolonization-era formables. Vanilla `pan-nationalism` / `nationalism` for earlier ones. Stack both for hegemony-tier modern formables.
8. **Dynamic-name flavor.** Per government type: republic default, communist, fascist, monarchy, theocracy, technocracy — and any 2nd-axis flavor (ruler culture, `was_formed_from = X`). The Intermarium "Promethean Empire" under fascism, AU "Solomonic African Empire" with Ethiopian-led monarchy, UNA "Empire of the Americas" with Mexican-led monarchy are good models. Keep names grounded in real history/political projects — never campy.

If any decision is genuinely flexible, present 2–3 options to the user; don't silently pick.

## File layout

All paths are repo-relative (`mod_path` in `path_constants`). The mod's existing convention is `te_*.txt`. These sort after vanilla's `00_*.txt`, and the first bare definition of a key wins, so a bare entry here for a tag vanilla already defines is **dropped** (`Duplicated key` in debug.log; `docs/guides/scripting_best_practices.md` § Load Order (probed 2026-10-26)). Extend a vanilla tag with `INJECT:` and override it with `REPLACE:`, as the file does for BHT and IDN.

| File | Required for | What goes in |
|---|---|---|
| `common/country_definitions/te_formable_countries.txt` | new tags only | tag, color, country_type=recognized, tier, cultures, capital. **Skip for BHT/IDN/etc. that already exist in vanilla** — vanilla's definition stays. |
| `common/country_formation/te_formable_countries.txt` | every formable | formation rule per tag. To convert a vanilla minor formable to major: `REPLACE:<TAG>` here, restating vanilla's whole body plus `is_major_formation = yes` etc. A bare re-declaration would be dropped against vanilla's earlier-sorting copy. |
| `common/dynamic_country_names/te_formable_countries.txt` | if you want gov-flavored names | one block per tag, multiple `dynamic_country_name = { … }` entries inside. |
| `common/diplomatic_plays/te_unification_plays.txt` | major formations only | one `dp_unify_X` + one `dp_leadership_X` per major. Reuse vanilla `gfx/interface/icons/war_goals/unification.dds`. |
| `common/geographic_regions/te_formable_regions.txt` | only if no vanilla region fits | new `geographic_region_*` definitions. |
| `localization/english/te_formable_countries_l_english.yml` | every formable | tag display name + adjective + every `dyn_c_*` and `dp_*` key referenced. |
| `common/coat_of_arms/coat_of_arms/te_formable_countries.txt` | new tags only | the flag: a coat of arms named after the tag, built from vanilla patterns and colored emblems (`texture_reference_audit` checks the names). With no coat of arms and no `common/flag_definitions/` entry, the engine draws a **random** flag, silently. To reuse a vanilla country's flags with their government variants, restate its `flag_definitions` block under the new tag instead (ZHO restates CHI in `common/flag_definitions/te_formable_countries.txt`). |

This file is rebuilt by `python organize_loc.py` (which auto-runs on every `POST /reload`). Make sure `organize_loc.py`'s `categorize_key` routes your new tag's loc keys to `FORMABLE_COUNTRIES` — the mod already routes `dyn_c_*`, `dp_unify_*`, `dp_leadership_*`, and the registered tag/adjective set `{AFU, INM, EAF, EUN, UNA, UNE, ZHO, BHA, NUS, DAR, *_ADJ}` (see `organize_loc.py`'s `categorize_key`). Add new tags to that set when you introduce them, otherwise their `TAG:` and `TAG_ADJ:` keys land in MISCELLANEOUS or CONCEPTS. (Both keys count as used for every tag in `common/country_definitions/`, through `find_country_keys`, so an adjective no dynamic name repeats no longer drifts to `te_unused_l_english.yml`.)

**A releasable country instead of a formable** (one its owner releases, or a Liberate Country war goal frees) is a `common/country_creation/` entry, not a formation rule: `states = { … }`, `use_culture_states = yes`, or `provinces = { x… }` to take only part of a state, as vanilla's Hamburg and the mod's city-states in `te_city_states.txt` do. The country definition, flag and loc rows above apply to it too (the loc is `TAG` and `TAG_ADJ`, both); the city-states' loc files in `te_city_states_l_english.yml` through `organize_loc.py`'s `CITY_STATE_TAGS`.

## Country formation DSL (essentials)

```
TAG = {
    # exactly one of these:
    use_culture_states = yes        # = every state with a homeland of one of the tag's primary cultures
    states = { STATE_A STATE_B … }
    geographic_region = geographic_region_X

    is_major_formation = yes        # major formation only
    unification_play = dp_unify_X   # major formation only
    leadership_play = dp_leadership_X  # major formation only

    required_states_fraction = 0.5  # 0.0–1.0

    ai_will_do = { has_technology_researched = decolonization }

    possible = {
        has_technology_researched = decolonization
        # additional triggers
    }

    # major formation only:
    max_num_formation_candidates = 3
    can_be_formation_candidate = {
        country_rank >= rank_value:major_power   # or minor_power for low-GP regions
    }
}
```

Reference: `references/vanilla_examples.md` quotes the canonical Germany / Italy / Scandinavia / Andes major formations and a few minor ones (Poland, Arabia) verbatim.

## Dynamic-name DSL

```
TAG = {
    dynamic_country_name = {
        name = dyn_c_some_loc_key       # name shown in UI
        adjective = TAG_ADJ             # or dyn_c_some_adj_loc_key

        is_main_tag_only = yes          # default: no — almost always set yes here
        priority = 0                    # higher wins on multi-match; ties → first in file

        trigger = {                     # country scope
            coa_def_<X>_flag_trigger = yes
            # additional conditions
        }
    }
    # repeat for every government variant
}
```

Available government triggers (canonical, no-registration scripted triggers in vanilla `00_coa_triggers.txt`):
- `coa_def_republic_flag_trigger` — any republic (corporate state, presidential, parliamentary, council). Council-republic also matches communist.
- `coa_def_communist_flag_trigger` — `law_council_republic`.
- `coa_def_fascist_flag_trigger` — oligarchy/dictatorship/fascist-social-monarchy with fascist leader/ideology.
- `coa_def_monarchy_flag_trigger` — any monarchy law variant.
- `coa_def_absolute_monarchy_flag_trigger` / `coa_def_undemocratic_monarchy_flag_trigger` — narrower monarchy variants.
- `coa_def_theocracy_flag_trigger` — `law_theocracy`.
- `coa_def_technocracy_flag_trigger` — `law_technocracy`.
- `coa_def_dictatorship_flag_trigger`, `coa_def_anarchy_flag_trigger`, `coa_def_nihilist_flag_trigger`, `coa_def_corporate_state_flag_trigger`.

**Default-entry trick** (mirrors vanilla USA): the republic default needs `NOT = { coa_def_communist_flag_trigger = yes }` and `NOT = { coa_def_technocracy_flag_trigger = yes }` to avoid double-matching against more-specific entries. Even though council-republic/technocracy aren't strictly republic-OR'd, the explicit NOTs prevent ambiguous overlaps.

**2nd-axis flavor** (priority 5+): combine the gov trigger with `was_formed_from = TAG` (which country formed this; e.g. INM-from-Hungary → Crown of Saint Stephen) or `ruler ?= { has_culture = cu:X }` (AU-with-Amhara-ruler → Solomonic African Empire). Higher priority wins on match.

If no entry matches, the engine falls back to the tag's own loc key (e.g. `AFU:0 "African Union"`), so always ship a `TAG:` and `TAG_ADJ:` loc. The engine logs nothing for a missing one: the 22 city-states (#1266) shipped names and no adjectives, so war and treaty names printed a blank. `test_country_definition_loc.py` now fails on any tag in `common/country_definitions/` without both.

Reference: `references/dynamic_name_patterns.md` has the full vanilla USA block plus a worked Intermarium example.

## Diplomatic plays for major formations

Two thin entries per major formation. Reuse vanilla `unification.dds` icon unless you have a custom one:

```
dp_unify_<name> = {
    war_goal = unification
    requires_interest_marker = no
    blocked_by_diplomatic_status = no
    add_infamy_for_starting_initiator_wargoals = no
    texture = "gfx/interface/icons/war_goals/unification.dds"
    selectable_in_lens = { always = no }
    possible = {
        NOT = { exists = c:TAG }
        NOT = { is_country_type = decentralized }
        has_technology_researched = decolonization
    }
    on_weekly_pulse = {} on_war_begins = {} on_war_end = {}
}

dp_leadership_<name> = {
    war_goal = unification_leadership
    requires_interest_marker = no
    mirror_war_goal = yes
    texture = "gfx/interface/icons/war_goals/unification.dds"
    selectable_in_lens = { always = no }
    possible = { has_technology_researched = decolonization }
    on_weekly_pulse = {} on_war_begins = {} on_war_end = {}
}
```

Each play needs five loc keys: `<name>:0`, `<name>_tooltip:0`, `<name>_desc:0`, plus for leadership `<name>_tooltip_desc:0`. Vanilla `dp_unify_germany` / `dp_leadership_germany` are good templates; copy and rename.

## Localization conventions

- Indent each entry with one leading space, format `key:0 "Value"`.
- Adjective for short tags: `TAG_ADJ:0 "Adjective"`.
- Long flavored names: `dyn_c_<snake_case>:0` and matching `dyn_c_<snake_case>_adj:0`.
- A new regional union needs no gating triggers of its own: `te_union_*` and `te_is_major_union_power` in `formable_gating_triggers.txt` take the geographic region's short key as `REGION`. Put `te_union_ai_outranked` and `te_union_ai_long_partners` in its `ai_will_do` and, for AI initiators, in its unification play, which also asks everyone for `te_union_bloc_aligned`, and set its share above what the region's largest country and its small neighbors hold (`test_regional_union_gates.py`). A minor formation needs `capital ?= { is_in_geographic_region = … }` in `potential`, since merged cultures let countries elsewhere qualify, and every region needs a `geographic_region_<x>` loc key for the tooltip.
- Don't hand-edit `te_formable_countries_l_english.yml` after `organize_loc.py` runs — it sorts alphabetically. Add keys in the file then re-run organize_loc.

## Standard workflow (do these in order)

1. **Lock decisions** with `AskUserQuestion` for ambiguous fields (tier? major or minor? scope of cultures?).
2. **Verify cultures + states + tags** with grep against vanilla and mod (commands in "Decisions" above).
3. **Write tag definition** in `common/country_definitions/te_formable_countries.txt` (skip for vanilla tags).
4. **Write geographic region** if needed in `common/geographic_regions/te_formable_regions.txt`.
5. **Write diplomatic plays** in `common/diplomatic_plays/te_unification_plays.txt` (major only).
6. **Write country formation** in `common/country_formation/te_formable_countries.txt`.
7. **Write dynamic names** in `common/dynamic_country_names/te_formable_countries.txt`.
8. **Update `organize_loc.py`** if introducing new tag prefixes — add the tag and its `_ADJ` to the `FORMABLE_COUNTRIES` routing rule.
9. **Add localization** to `localization/english/te_formable_countries_l_english.yml`. Run `python organize_loc.py` (it'll re-sort; verify the new keys land in the formable file).
10. **Validate**:
    - `curl -s http://localhost:8950/status` (start server with `.venv/bin/python mod_state_server.py` if not running; warmup ~60–110s).
    - `curl -X POST http://localhost:8950/reload` to pick up the new files.
    - `curl -s http://localhost:8950/validate/engine-coverage` — expect 0 unknown / 0 suspicious modifiers.
    - `curl -s http://localhost:8950/localize/<tag>` and `/localize/<dyn_c_key>` — confirm roundtrips.
    - `curl -s 'http://localhost:8950/raw/Diplomatic%20Plays/dp_unify_<name>'` — confirm it parses.
    - `curl -s "http://localhost:8950/logs/debug?summary=true&dedupe=true&mod_only=true"` — only matters after the user re-launches Vic3 (logs are runtime, not parse-time). Watch for `script_parse_error`, `Duplicated key`, `Unknown trigger type`. Ignore stale entries from prior sessions.

## Known gotchas

- **Vanilla tag overrides**: re-declaring a vanilla tag (e.g. `BHT`, `IDN`) in `common/country_formation/te_*.txt` overrides vanilla cleanly because the engine merges per-tag and last-write wins. This is **not** a top-level entity collision — those only happen for things like culture/good/modifier names declared at the top level. If you see a `Duplicated key X` in debug.log for a country_formation tag, switch to `REPLACE:TAG = { … }` directive prefix.
- **`on_country_formed` extends, doesn't replace**: Vic3 merges `on_xxx` definitions across files. The mod already extends it in `common/on_actions/extra_on_actions.txt` (search `on_country_formed = {`). The cleanest way to wire a custom flavor event for a new tag is to add it to that block's `events = { … }` list with the event self-guarding on its tag (`trigger = { c:TAG ?= this }`) — you can't partial-edit vanilla's giant if/else chain anyway. Worked example: `events/te_formable_formation_events.txt` + `common/scripted_effects/te_formable_claims_effects.txt` (the India/Indonesia core-shrink + claims-on-formation pass).
- **Generic `formation.17` auto-fires** for new tags not on its NOR-list — it's triggered from the **final `else`** of vanilla `on_country_formed` (`00_code_on_actions.txt`), so the `NOR` inside `events/misc_unifications.txt:1042` is a self-guard. For MVP, leave it (it grants `unification_prestige` + `unification_claims_effect`, i.e. claims on all cultural-homeland states). To replace it with bespoke flavor, add your tag to the `NOR` of the mod's copy in `events/00_te_formation_overrides.txt`. The copy works only while its file sorts before vanilla's `misc_unifications.txt`. **Verify in a launch's `debug.log`**: the `Duplicated event ID 'formation.17'` line must name the mod's file as the `New Location`.
- **Subjects and the tag**: `is_main_tag_only = yes` on dynamic names means subjects with the same tag don't use these names. Vanilla BHT has a priority-1 "Dominion of India" entry gated on `is_subject = yes`; mod entries should be priority 0 to fall through.
- **Loc key routing**: any new prefix you introduce that doesn't match a `categorize_key` rule lands in MISCELLANEOUS. The 5 `dp_*_tooltip` keys for unification plays land in UNUSED unless `organize_loc.py` learns about implicit diplomatic-play keys (mod ships `te_unused_l_english.yml` so they still load — but they're harder to find). Optional improvement: add a `find_diplomatic_play_keys` function modeled on `find_diplo_action_keys`.
- **State name pitfalls**: vanilla doesn't have `STATE_RWANDA`, `STATE_BUGANDA`, `STATE_BURUNDI`, `STATE_LIVONIA` — they're folded into `STATE_KAZEMBE`, `STATE_UGANDA`, `STATE_RIGA`/`STATE_COURLAND`. Always grep before using.
- **Candidacy is gated on CULTURE, not capital/region** (major formations). The engine offers a country as a unification candidate iff it has ≥1 of the formable's primary `cultures` AND passes `can_be_formation_candidate` (vanilla checks only `country_rank` there). It does **not** check the candidate's capital location — `geographic_region`/`states` only sets the territorial % needed to *form*, not who's eligible. Vanilla avoids leaks via tight, region-coherent culture lists; the mod's broad pan-region lists **overlap across regions** (e.g. `misri` ∈ both AFU and DAR, `malay` ∈ both NUS and DAR, `bengali/panjabi/sindi/baluchi` ∈ both BHA and DAR), so a Misri-primary Arabia leaks in as an African Union candidate. **Fix**: bind `can_be_formation_candidate` to a capital-in-region check — `te_is_major_union_power = { REGION = <short key> }` for the pan-region unions (it is in `common/scripted_triggers/formable_gating_triggers.txt` and combines `country_rank >= major_power` + `capital = { is_in_geographic_region = ... }`), or an explicit `capital = { is_in_geographic_region = geographic_region_<x> }` line for state-list/`use_culture_states` formables (vanilla `geographic_region_india`/`_indonesia`/`_china` work here — `is_in_geographic_region` traverses their `strategic_regions`, unlike the formation `geographic_region` field). Always confirm the formable's OWN capital resolves in the chosen region first, or you break its candidacy. UNE (global) intentionally stays rank-only. When adding any new pan-region formable, add the capital-in-region gate from the start.
- **A culture's heritage can switch on vanilla content.** Forming adds every listed culture to the country's primary cultures, and vanilla content keyed on `any_primary_culture = { has_discrimination_trait_group = … }` then treats the formable as that kind of country. Métis in UNA's list put vanilla's Turtle Island entry in front of UNA; its `change_tag = TIS` button and UNA's re-formation made the AI alternate between the two tags. For each culture, grep the vanilla clone for its heritage group (`git grep -n "heritage_group_<x>" common events`) before settling the list. Details: `docs/guides/scripting_best_practices.md` § "Forming a Country Can Switch On Vanilla Content Meant for Someone Else".

## Output expectations

When invoked, this skill should produce a **complete, validated** set of files for the requested formable(s). The user shouldn't need to fill in blanks. Specifically:

- All cultures verified to exist in vanilla.
- All states verified to exist in vanilla.
- All loc keys present in `te_formable_countries_l_english.yml`.
- `organize_loc.py` runs clean and routes the new keys correctly.
- `mod_state_server` reloads clean; `/validate/engine-coverage` reports 0 unknown / 0 suspicious modifiers attributable to the new content.

If any verification step fails, fix it before reporting done. Don't claim success on partial work.

## Reference files

- `references/vanilla_examples.md` — Canonical formation entries (GER, ITA, SCA, FND, YUG major; POL, ARA, IDN minor) and full USA dynamic-name block, quoted verbatim with file paths and line numbers for re-verification.
- `references/dynamic_name_patterns.md` — Worked example (Intermarium) showing every government variant and 2nd-axis flavor, plus the `coa_def_*_flag_trigger` table.
- `references/loc_routing.md` — Exact `categorize_key` extension snippet to drop into `organize_loc.py` when introducing new tags.
