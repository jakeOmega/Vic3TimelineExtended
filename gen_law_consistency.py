# -*- coding: utf-8 -*-
"""Generate law-consistency cleanup scripted effects.

Vic3 enforces a law's `unlocking_laws` / `disallowing_laws` constraints only at
enactment time. When OTHER laws change, dependent laws can be left in a
violating state (e.g. country switches from law_wealth_voting to law_technocracy
while keeping law_unregulated_donations active — that finance law's
unlocking_laws aren't met any more, but vanilla never re-checks).

This script reads every law's `group`, `progressiveness`, `unlocking_laws`,
`disallowing_laws`, plus per-ideology attitudes (vanilla files +
`ideology_modifications.modifications`), and emits one scripted effect,
`te_fix_inconsistent_laws`, that walks all groups in priority order. Each group's
step (`emit_lawgroup_section`, under a `# ---- lawgroup_<group> ----` heading;
`group_section` finds it in the output) detects the active law's constraint
violations and replaces it with the closest-progressiveness valid alternative.
The steps are written in the effect's body rather than as an effect per group
(`te_fix_inconsistent_lawgroup_<group>`, until 2026-12-11), since the game stops
loading past about 8,190 scripted effects, vanilla's and every mod's together.
The effect is wired into `on_law_activated` and `on_monthly_pulse_country` from
`common/on_actions/extra_on_actions.txt`.

Replacement-candidate ordering when active law L is invalid:
    1. abs(progressiveness − L.progressiveness) ascending.
    2. Tiebreak by ideology-attitude distance to L
       (per-ideology attitude scored as strongly_disapprove=−2 .. strongly_approve=2;
        distance = sum |a_L[i] − a_C[i]|).
    3. Final tiebreak: file/source order.

Each candidate is emitted with a validity guard (`limit = { ... }`) that must
hold for the `activate_law` to fire: its own `unlocking_laws`/`disallowing_laws`
are satisfied, any variant gate matches, AND every `unlocking_technologies` tech
is researched. The tech check is essential because `activate_law` ignores a
law's `unlocking_technologies` — without it the walk could drop a country into a
law it could never enact. A candidate with none of these (constraint-free,
non-variant, tech-free) is the cascade's unconditional terminal fallback; groups
lacking such a law get a generation-time WARNING (their cascade may leave a
violation unresolved until the relevant tech is researched).

Carrier laws (CARRIER_LAW_DENYLIST) hold amendments only: they are never
replacement candidates, never a group's fallback, and never trigger a cascade.

An `unlocking_laws` entry from the law's OWN group is a transition gate, not a
standing requirement: law_legacy_slavery's `unlocking_laws = { law_slave_trade }`
means it can only be enacted from Slave Trade. Once it is held, Slave Trade
cannot be, so checking that entry as a violation fires on every holder. Until
this was fixed it moved every Legacy Slavery country to Colonial Slavery before
day one, so the USA's incorporated states stopped being slave states. Such
entries still gate a law as a replacement candidate (`_validity_clause`), but
never count as a violation of the held law (`held_unlocking_laws`).

Output: common/scripted_effects/extra_law_consistency_generated.txt
Auto-runs via mod_state_server `_run_post_load_generators`.

Vanilla input: the laws and ideologies come as parsed data, not raw text, so a
machine with no Victoria 3 install runs this too. `regenerate(mod_state)` takes
vanilla from `mod_state.base_parsers` (what the server loaded: the game files, or
the committed `vanilla_parsed/` snapshot); the CLI parses the game files when
they are there and loads the snapshot when not. Mod files are always read from
disk, so an `apply_ideologies` run earlier in the chain is seen.

Usage:
    python gen_law_consistency.py            # write the generated file
    python gen_law_consistency.py --dry-run  # show summary without writing
"""

import argparse
import copy
import os
import re
import sys

# These laws make PM defaults unavailable. A held law without its technology
# must be repaired on old saves/revolutions to keep a valid mandated PM.
# Other legacy laws intentionally retain the usual enactment-only tech gate.
ACTIVE_TECH_REQUIRED_LAWS = {"law_managed_fossil_phaseout"}

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from path_constants import mod_path
from paradox_file_parser import ParadoxFileParser

# ── Configuration ────────────────────────────────────────────────────────────

# Lawgroup priority for the cleanup walk. Higher-priority lawgroups appear
# first; their active laws are considered "fixed" by the time the walk reaches
# lower-priority groups, implementing the rule "keep more important laws,
# change less important." Groups absent from this list are treated as lowest
# priority (warned at generation time).
LAWGROUP_PRIORITY = [
    # Tier 1 — regime structure (defines "what kind of country this is")
    "lawgroup_governance_principles",
    "lawgroup_distribution_of_power",
    "lawgroup_economic_system",
    "lawgroup_citizenship",
    "lawgroup_church_and_state",
    "lawgroup_bureaucracy",
    "lawgroup_army_model",
    "lawgroup_navy_model",

    # Tier 2 — functional state laws (regime-affected, broad-impact)
    "lawgroup_internal_security",
    "lawgroup_policing",
    "lawgroup_state_power",
    # After Church and State, whose change can disallow Religious Courts.
    "lawgroup_judiciary",
    "lawgroup_trade_policy",
    "lawgroup_taxation",
    "lawgroup_land_reform",
    "lawgroup_colonization",
    "lawgroup_education_system",
    "lawgroup_health_system",
    "lawgroup_welfare",
    "lawgroup_migration",
    "lawgroup_free_speech",
    "lawgroup_labor_rights",
    "lawgroup_labour_associations",
    "lawgroup_childrens_rights",
    "lawgroup_rights_of_women",
    "lawgroup_slavery",
    "lawgroup_caste_hegemony",
    "lawgroup_edo_social_system",
    "lawgroup_rules_of_war",

    # Tier 3 — modern / modifier / overlay laws
    "lawgroup_minority_rights",
    "lawgroup_LGBTQ_rights",
    "lawgroup_criminal_justice",
    "lawgroup_intellectual_property",
    "lawgroup_monetary_policy",
    "lawgroup_right_to_information",
    "lawgroup_inheritance",
    "lawgroup_human_augmentation",
    "lawgroup_bodily_autonomy",
    "lawgroup_genetic_rights",
    "lawgroup_family_reproductive_policy",
    "lawgroup_language_policy",
    "lawgroup_antitrust",
    # Era 13 spec § 7.1: no law in it needs another law.
    "lawgroup_automation_policy",
    "lawgroup_financial_regulation",
    "lawgroup_internet_governance",
    # No constrained law today, so no step; listed for when one gains a
    # constraint (te_frontier_ai_laws.txt's header).
    "lawgroup_frontier_ai_control",
    "lawgroup_privacy_rights",
    "lawgroup_electoral_finance",

    # Tier 4 — institutions / ministries (toggleable, low coupling)
    "lawgroup_ministry_of_foreign_affairs",
    "lawgroup_ministry_of_war",
    "lawgroup_ministry_of_intelligence_and_security",
    "lawgroup_ministry_of_commerce",
    "lawgroup_national_bank",
    "lawgroup_ministry_of_the_environment",
    # Depends on the environment ministry (unlocking_laws), so after it.
    "lawgroup_resource_transition",
    "lawgroup_ministry_of_culture",
    "lawgroup_ministry_of_labor",
    "lawgroup_ministry_of_refugee_affairs",
    "lawgroup_ministry_of_propaganda",
    "lawgroup_ministry_of_science",
    "lawgroup_ministry_of_thought_control",
    "lawgroup_ministry_of_consumer_protection",
    "lawgroup_ministry_of_urban_planning",
    "lawgroup_ministry_of_religion",
    "lawgroup_ministry_of_international_aid",
]

ATTITUDE_SCORES = {
    "strongly_disapprove": -2,
    "disapprove": -1,
    "neutral": 0,
    "approve": 1,
    "strongly_approve": 2,
}

# ── Variant candidate gates ─────────────────────────────────────────────────
#
# Vanilla marks tag/condition-restricted flavor variants with `parent = law_X`.
# These can be legitimate replacements *for the country they're flavored for*
# (e.g. JAP should be allowed to land on Terakoya when private_schools becomes
# invalid). Each entry below is the variant's `is_visible` block minus any
# same-lawgroup `NOT = { has_law = law_type:X }` mutex clauses — those are
# implicitly satisfied at activate_law time, since each group permits only one
# active law. Variants not listed here are excluded from candidate sets.
#
# Source-of-truth: vanilla `is_visible` blocks in common/laws/*.txt. Regenerate
# this table when vanilla changes (warning printed at generation if unknown
# `parent = law_X` laws appear).
VARIANT_CANDIDATE_GATES = {
    # Japan-specific
    "law_terakoya":              ["c:JAP ?= this"],
    "law_bakufu":                ["c:JAP ?= this"],
    "law_sakoku":                [
        "country_has_primary_culture = cu:japanese",
        "any_scope_state = { state_region = s:STATE_KYUSHU is_largest_state_in_region = yes }",
    ],
    "law_shinsengumi":           ["country_has_primary_culture = cu:japanese"],
    "law_warrior_caste":         ["country_has_primary_culture = cu:japanese"],

    # Han/China-specific
    "law_canton_system":         [
        "any_primary_culture = { has_discrimination_trait = heritage_han }",
        "any_scope_state = { state_region = s:STATE_GUANGDONG is_largest_state_in_region = yes }",
    ],

    # Austria/Romania
    "law_neo_absolutism":        ["c:AUS ?= this", "has_global_variable = neo_absolutism_victory"],
    "law_manorialism":           [
        "OR = {",
        "\tc:AUS ?= this",
        "\tAND = {",
        "\t\texists = c:AUS",
        "\t\tis_subject_of = c:AUS",
        "\t\tOR = {",
        "\t\t\tis_subject_type = subject_type_crown_land",
        "\t\t\tis_subject_type = subject_type_personal_union",
        "\t\t}",
        "\t\tc:AUS ?= { has_law = law_type:law_manorialism }",
        "\t}",
        "\tcountry_has_primary_culture = cu:romanian",
        "}",
    ],
    "law_crownland_diets":       [
        "OR = {",
        "\tc:AUS ?= this",
        "\tAND = {",
        "\t\texists = c:AUS",
        "\t\tis_subject_of = c:AUS",
        "\t}",
        "}",
    ],
    "law_organic_regulation":    ["country_has_primary_culture = cu:romanian", "is_subject = yes"],

    # Islamic / Ottoman
    "law_people_of_the_book":    ["country_is_islamic = yes", "NOT = { c:TUR ?= this }"],
    "law_millet_system":         ["c:TUR ?= this"],

    # Russia (1.15). Third Section's NAND with its own `has_law` reduces to the
    # tech clause, since the walk only activates it when another law is active.
    "law_okhrana":               ["c:RUS ?= this", "country_has_monarchy_law = yes"],
    "law_third_section":         [
        "c:RUS ?= this",
        "country_has_monarchy_law = yes",
        "NOT = { has_technology_researched = central_archives }",
    ],
    "law_caesaropapism":         [
        "OR = {",
        "\tc:RUS ?= this",
        "\tAND = {",
        "\t\texists = c:RUS",
        "\t\tis_subject_of = c:RUS",
        "\t\tcountry_is_subject_type_valid_for_caesaropapism = yes",
        "\t}",
        "}",
        "NOT = { has_law_or_variant = law_type:law_theocracy }",
    ],
    "law_official_nationality":  ["c:RUS ?= this"],

    # Mongolia
    "law_chiefs_distribute_aid": ["c:MON ?= this"],
    "law_women_in_the_fields":   ["c:MON ?= this"],  # NOR of same-group women's-rights laws stripped (mutex)

    # Latin/Romance-language Mediterranean
    "law_latifundias":           [
        "any_primary_culture = { OR = {",
        "\thas_discrimination_trait = language_hispanophone",
        "\thas_discrimination_trait = language_lusophone",
        "\thas_discrimination_trait = language_italian",
        "} }",
        "hidden_trigger = { NOT = { has_variable = upgraded_latifundias_law_var } }",
    ],
    "law_expanded_latifundias":  [
        "any_primary_culture = { OR = {",
        "\thas_discrimination_trait = language_hispanophone",
        "\thas_discrimination_trait = language_lusophone",
        "\thas_discrimination_trait = language_italian",
        "} }",
        "hidden_trigger = { has_variable = upgraded_latifundias_law_var }",
    ],

    # Generic colonial / new-world
    "law_homesteading":          [
        "OR = {",
        "\tcountry_is_colonial_or_company = yes",
        "\tcapital ?= { is_in_geographic_region = geographic_region_new_world }",
        "}",
    ],
    "law_colonial_administration": ["country_is_colonial_or_company = yes"],
}

# ── Enactment gates ─────────────────────────────────────────────────────────
#
# activate_law ignores a law's `can_enact` as it ignores its technologies, so a
# standard law that vanilla keeps to one kind of country needs that condition
# as a gate, or the walk hands it to anybody. Extraction Economy is for
# subjects, and it dismantles the holder's heavy industry: a great power given
# it lost its steel, chemicals, engines and cars at once.
# Source-of-truth: vanilla `can_enact` blocks in common/laws/*.txt.
ENACTMENT_GATES = {
    "law_extraction_economy": ["is_subject = yes"],
}

# ── Carrier laws ─────────────────────────────────────────────────────────────
#
# Carrier laws exist only to hold amendments (the tax-code probe harness's debug
# carrier and the production `law_te_tax_code`). They are constraint-free,
# tag-free and tech-free, so left in the table the walk would adopt one as the
# group's unconditional terminal fallback and move every country whose
# Per-Capita/Proportional/Graduated law is invalid onto a zero-rate law, with the
# game rule off and no engine warning. Laws in this set are never replacement
# candidates, never count as a group's fallback, and never trigger a cascade.
CARRIER_LAW_DENYLIST = {"law_te_probe_carrier", "law_te_tax_code"}

# Real laws the sweep never hands out, though it still moves a country off them when they turn invalid. Confessional
# Citizenship is meant to be rare (owner, 2026-12-23), and most groups oppose it, but its progressiveness ties it with
# Subjecthood and Proprietary Citizenship, so a country losing either was given it.
NEVER_REPLACEMENT = {"law_confessional_citizenship"}

OUTPUT_PATH = os.path.join(
    mod_path, "common", "scripted_effects", "extra_law_consistency_generated.txt"
)
HEADER = (
    "# AUTO-GENERATED by gen_law_consistency.py - do not edit manually\n"
    "# See the script header for the algorithm and output contract.\n"
)


# ── Parsing ─────────────────────────────────────────────────────────────────


def _vanilla_game_dir():
    """<base_game_path>/game, or None when this machine has no game install
    configured (path_constants raises RuntimeError for an unresolvable path)."""
    try:
        from path_constants import base_game_path
    except RuntimeError:
        return None
    return os.path.join(base_game_path, "game")


def _txt_files(root):
    """Top-level `.txt` files of `root` in sorted order; [] if it isn't a directory."""
    if not os.path.isdir(root):
        return []
    return [os.path.join(root, n) for n in sorted(os.listdir(root)) if n.endswith(".txt")]


def _vanilla_files(entity_dir):
    """Vanilla `common/<entity_dir>` script files, for a parse with no `vanilla`
    data. Raises when there are none: a parse without vanilla would emit
    mod-only content that looks complete (the server used to guard this by
    skipping the generator; `load_vanilla` is the way to get vanilla now)."""
    game_dir = _vanilla_game_dir()
    files = _txt_files(os.path.join(game_dir, "common", entity_dir)) if game_dir else []
    if not files:
        raise FileNotFoundError(
            f"no vanilla common/{entity_dir} files to parse (game dir: {game_dir}); "
            "pass `vanilla=` data from load_vanilla() (the committed vanilla_parsed/ snapshot "
            "or a ModState)"
        )
    return files


def _list_law_files(vanilla_files=()):
    return [*vanilla_files, *_txt_files(os.path.join(mod_path, "common", "laws"))]


def load_vanilla(mod_state=None):
    """The vanilla laws and ideologies as parsed data, `{"laws": ..., "ideologies": ...}`,
    in the shape `parse_laws` / `parse_ideologies` take as `vanilla`.

    Given a `mod_state`, its own vanilla (the server's choice of game files or
    snapshot). Without one, None ("parse the game files") when this machine has
    them, else the committed `vanilla_parsed/` snapshot."""
    if mod_state is None:
        game_dir = _vanilla_game_dir()
        if game_dir and os.path.isdir(os.path.join(game_dir, "common", "laws")):
            return None
    import vanilla_parsed

    data = vanilla_parsed.parsed_entities(("Laws", "Ideologies"), mod_state)
    return {"laws": data["Laws"], "ideologies": data["Ideologies"]}


def _string_value(v):
    """Unwrap (operator, value) tuples from ParadoxFileParser."""
    while isinstance(v, tuple) and len(v) >= 2:
        v = v[1]
    return v


def _law_id_list(v):
    """Extract list of law_* identifiers from an unlocking/disallowing block.

    A law may write the block twice (vanilla's Extraction Economy does); the
    parser then folds both into a list, and every law of either counts."""
    v = _string_value(v)
    if v is None:
        return []
    if isinstance(v, str):
        return [v] if v.startswith("law_") else []
    if isinstance(v, list):
        out = []
        for item in v:
            item = _string_value(item)
            if isinstance(item, str) and item.startswith("law_"):
                out.append(item)
            elif isinstance(item, list):
                out.extend(lid for lid in _law_id_list(item) if lid not in out)
            elif isinstance(item, dict):
                # Rare: parser folded a list into a single-key dict pseudo-list
                for key in item:
                    if isinstance(key, str) and key.startswith("law_"):
                        out.append(key)
        return out
    if isinstance(v, dict):
        return [k for k in v.keys() if isinstance(k, str) and k.startswith("law_")]
    return []


def _id_list(v):
    """Extract a flat list of identifiers from a `{ a b c }`-style block.

    Like `_law_id_list` but accepts any identifier (e.g. technology names in an
    `unlocking_technologies` block), not just `law_*`.
    """
    v = _string_value(v)
    if v is None:
        return []
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        out = []
        for item in v:
            item = _string_value(item)
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                out.extend(k for k in item if isinstance(k, str))
        return out
    if isinstance(v, dict):
        return [k for k in v if isinstance(k, str)]
    return []


def parse_laws(vanilla=None):
    """Return dict: law_id -> {group, progressiveness, unlocking_laws,
    disallowing_laws, unlocking_technologies, file_order}.

    `vanilla` is the parsed vanilla laws (`load_vanilla()["laws"]`); None parses
    the game files instead. Mod files are parsed over it either way.

    File order: integer rank in the order laws are first encountered across
    vanilla files (alphabetical) then mod files (alphabetical). Used as the
    final candidate-sort tiebreak. Parsed vanilla data keeps its key order in
    that same file order, so it ranks the vanilla laws without the files.
    """
    parser = ParadoxFileParser()
    file_order = {}
    rank = 0

    if vanilla is not None:
        parser.data = copy.deepcopy(vanilla)
        for law_id in vanilla:
            if isinstance(law_id, str) and law_id.startswith("law_") and law_id not in file_order:
                file_order[law_id] = rank
                rank += 1

    files = _list_law_files(_vanilla_files("laws") if vanilla is None else ())
    law_def_re = re.compile(
        r"^(?:INJECT:|REPLACE:|REPLACE_OR_CREATE:)?(law_[A-Za-z0-9_]+)\s*=\s*\{",
        re.MULTILINE,
    )

    for fp in files:
        with open(fp, encoding="utf-8-sig") as f:
            text = f.read()
        for m in law_def_re.finditer(text):
            law_id = m.group(1)
            if law_id not in file_order:
                file_order[law_id] = rank
                rank += 1
        try:
            parser.parse_file(fp)
        except Exception as e:
            print(f"WARNING: parse error in {fp}: {e}", file=sys.stderr)

    laws = {}
    for law_id, value in parser.data.items():
        if not isinstance(law_id, str) or not law_id.startswith("law_"):
            continue
        body = _string_value(value)
        if not isinstance(body, dict):
            continue
        group = _string_value(body.get("group"))
        if not (isinstance(group, str) and group.startswith("lawgroup_")):
            continue
        progressiveness = _string_value(body.get("progressiveness"))
        try:
            progressiveness = int(progressiveness) if progressiveness is not None else 0
        except (TypeError, ValueError):
            try:
                progressiveness = int(float(progressiveness))
            except (TypeError, ValueError):
                progressiveness = 0
        # Vanilla also uses `requires_law_or` (e.g. law_neo_absolutism). It has
        # the same "at least one of these must be active" semantics as
        # unlocking_laws, so merge them.
        unlocking = _law_id_list(body.get("unlocking_laws"))
        unlocking += [lid for lid in _law_id_list(body.get("requires_law_or")) if lid not in unlocking]

        # Vanilla marks tag/condition-restricted flavor variants with
        # `parent = law_X` (e.g. law_terakoya parent=law_private_schools,
        # law_bakufu parent=law_autocracy, law_sakoku parent=law_isolationism).
        # These have `is_visible` country/tag gates and `can_impose = always = no`;
        # they are not legitimate replacement candidates for the consistency walk.
        parent = _string_value(body.get("parent"))
        if not (isinstance(parent, str) and parent.startswith("law_")):
            parent = None

        laws[law_id] = {
            "group": group,
            "progressiveness": progressiveness,
            "unlocking_laws": unlocking,
            "disallowing_laws": _law_id_list(body.get("disallowing_laws")),
            "unlocking_technologies": _id_list(body.get("unlocking_technologies")),
            "parent": parent,
            "file_order": file_order.get(law_id, 1_000_000),
        }
    return laws


# ── Ideology attitudes ───────────────────────────────────────────────────────


def parse_ideologies(vanilla=None):
    """Return dict: ideology_id -> { law_id: attitude_score }.

    Built from vanilla ideologies first (`vanilla`, the parsed data from
    `load_vanilla()["ideologies"]`; None parses the game files), with
    ParadoxFileParser applying INJECT/REPLACE for any mod-side ideology .txt
    files we also load, then overlaid with mod-only attitudes from
    `ideology_modifications.modifications`.
    """
    parser = ParadoxFileParser()
    if vanilla is not None:
        parser.data = copy.deepcopy(vanilla)
        files = []
    else:
        files = _vanilla_files("ideologies")
    for path in files + _txt_files(os.path.join(mod_path, "common", "ideologies")):
        try:
            parser.parse_file(path)
        except Exception as e:
            print(f"WARNING: ideology parse error in {os.path.basename(path)}: {e}", file=sys.stderr)

    attitudes = {}
    for ideology_id, value in parser.data.items():
        if not isinstance(ideology_id, str) or not ideology_id.startswith("ideology_"):
            continue
        body = _string_value(value)
        if not isinstance(body, dict):
            continue
        law_attitudes = {}
        for sub_key, sub_value in body.items():
            if not (isinstance(sub_key, str) and sub_key.startswith("lawgroup_")):
                continue
            sub_body = _string_value(sub_value)
            if not isinstance(sub_body, dict):
                continue
            for law_id, attitude in sub_body.items():
                attitude = _string_value(attitude)
                if isinstance(law_id, str) and law_id.startswith("law_") and isinstance(attitude, str):
                    if attitude in ATTITUDE_SCORES:
                        law_attitudes[law_id] = ATTITUDE_SCORES[attitude]
        attitudes[ideology_id] = law_attitudes

    # Overlay ideology_modifications.modifications (mod-only attitudes that the
    # apply_ideologies generator writes into common/ideologies/modified.txt;
    # parsing modified.txt above already accounts for them, but reading the
    # source dict directly avoids depending on apply_ideologies having run).
    try:
        from ideology_modifications import modifications as ideology_mods
    except Exception:
        ideology_mods = {}

    for ideology_id, group_dict in ideology_mods.items():
        target = attitudes.setdefault(ideology_id, {})
        for _group, law_attitude_pairs in group_dict.items():
            for law_id, attitude in law_attitude_pairs:
                if attitude in ATTITUDE_SCORES:
                    target[law_id] = ATTITUDE_SCORES[attitude]

    return attitudes


def ideology_distance(law_a, law_b, attitudes):
    """Sum |attitude(law_a, ideology) − attitude(law_b, ideology)| over all
    ideologies that have an opinion on either. Missing attitude defaults to 0
    (neutral); ideologies with no opinion on either law contribute 0."""
    distance = 0
    for ideology_id, law_attitudes in attitudes.items():
        a = law_attitudes.get(law_a, 0)
        b = law_attitudes.get(law_b, 0)
        distance += abs(a - b)
    return distance


# ── Algorithm ───────────────────────────────────────────────────────────────


def laws_by_group(laws):
    """Group law ids by lawgroup, leaving out CARRIER_LAW_DENYLIST laws."""
    grouped = {}
    for law_id, law in laws.items():
        if law_id in CARRIER_LAW_DENYLIST:
            continue
        grouped.setdefault(law["group"], []).append(law_id)
    return grouped


def held_unlocking_laws(law, laws=None):
    """The `unlocking_laws` a law must keep satisfied while it is held.

    An entry from the law's own group only says which law it can be enacted
    from (see the module docstring), so it is dropped. Without `laws` to look
    groups up in, or for an id `laws` doesn't know, every entry is kept.
    """
    if laws is None:
        return list(law["unlocking_laws"])
    return [
        lid for lid in law["unlocking_laws"]
        if lid not in laws or laws[lid]["group"] != law["group"]
    ]


def has_constraints(law, laws=None):
    return bool(held_unlocking_laws(law, laws)) or bool(law["disallowing_laws"])


def constraint_having_groups(laws):
    """Groups where at least one law declares cross-group constraints."""
    grouped = laws_by_group(laws)
    out = []
    for group_id, law_ids in grouped.items():
        if any(has_constraints(laws[lid], laws) for lid in law_ids):
            out.append(group_id)
    return out


def candidate_order(active_law_id, group_law_ids, laws, attitudes):
    """Return list of candidate replacement law_ids (excluding active_law_id),
    ordered by progressiveness distance, then ideology distance, then file order.

    Laws in CARRIER_LAW_DENYLIST and NEVER_REPLACEMENT are never candidates.

    Variant laws (`parent = law_X`) are included only if listed in
    VARIANT_CANDIDATE_GATES. Their gate clauses are added to the validity check
    at emit time so the replacement only fires for the country/condition the
    variant is flavored for (e.g. JAP for Terakoya).
    """
    L = laws[active_law_id]

    def sort_key(c_id):
        c = laws[c_id]
        prog_dist = abs(c["progressiveness"] - L["progressiveness"])
        ideo_dist = ideology_distance(active_law_id, c_id, attitudes)
        return (prog_dist, ideo_dist, c["file_order"], c_id)

    candidates = [
        lid for lid in group_law_ids
        if lid != active_law_id
        and lid not in CARRIER_LAW_DENYLIST | NEVER_REPLACEMENT
        and (laws[lid].get("parent") is None or lid in VARIANT_CANDIDATE_GATES)
    ]
    candidates.sort(key=sort_key)
    return candidates


# ── Emission ────────────────────────────────────────────────────────────────


def _violation_clause(law, indent, law_id=None, laws=None):
    """Emit the trigger clauses that detect law's own constraints being violated.

    The full violation predicate (used inside a `limit = { has_law=...; OR={...} }`
    block) is `unlocking_violated OR any_disallowing_active`. We compose it with
    a single OR. Pass `laws` so same-group unlocking_laws are left out
    (`held_unlocking_laws`).
    """
    parts = []
    held_unlocking = held_unlocking_laws(law, laws)
    if held_unlocking:
        unlocking = "\n".join(
            f"{indent}\t\thas_law = law_type:{lid}" for lid in held_unlocking
        )
        parts.append(f"{indent}\tNOR = {{\n{unlocking}\n{indent}\t}}")
    for d_law in law["disallowing_laws"]:
        parts.append(f"{indent}\thas_law = law_type:{d_law}")
    if law_id in ACTIVE_TECH_REQUIRED_LAWS:
        for tech in law.get("unlocking_technologies", []):
            parts.append(f"{indent}\tNOT = {{ has_technology_researched = {tech} }}")
    if not parts:
        return ""
    return f"{indent}OR = {{\n" + "\n".join(parts) + f"\n{indent}}}"


def _validity_clause(law_id, law, indent):
    """Emit the inverse: candidate `law` is currently valid (constraints met).

    Uses an AND-by-default `limit = { ... }`-style block. Returns the inner
    lines (without the surrounding `limit = { ... }`). Empty string means the
    law has no constraints, no variant gate, and no unlocking_technologies — it
    is unconditionally valid and serves as the cascade's terminal fallback.

    For variants with an entry in VARIANT_CANDIDATE_GATES, the gate clauses
    are prepended so the candidate only fires for the country/condition the
    variant is flavored for. A law in ENACTMENT_GATES gets its gate likewise.
    """
    lines = []
    for gates in (VARIANT_CANDIDATE_GATES, ENACTMENT_GATES):
        for gate_line in gates.get(law_id, []):
            lines.append(f"{indent}{gate_line}")
    if law["unlocking_laws"]:
        body = "\n".join(
            f"{indent}\thas_law = law_type:{lid}" for lid in law["unlocking_laws"]
        )
        lines.append(f"{indent}OR = {{\n{body}\n{indent}}}")
    if law["disallowing_laws"]:
        body = "\n".join(
            f"{indent}\thas_law = law_type:{lid}" for lid in law["disallowing_laws"]
        )
        lines.append(f"{indent}NOR = {{\n{body}\n{indent}}}")
    # activate_law ignores a law's unlocking_technologies, so the consistency
    # walk must check them itself or it can drop a country into a law it could
    # never enact. Multiple techs are an AND gate (AND-by-default limit block).
    for tech in law.get("unlocking_technologies", []):
        lines.append(f"{indent}has_technology_researched = {tech}")
    return "\n".join(lines)


# Set on the country around each replacement, so the on_law_activated hook
# te_law_sweep_notice_from_law_scope (common/on_actions/extra_on_actions.txt)
# can tell a law this sweep put in place from one the country enacted, and
# post te_law_replaced_notice naming it. The hook clears it; the line after
# the activate_law clears it when the engine refused the law and no hook ran.
SWEEP_MARK = "te_law_sweep_replacing"


def _replacement_lines(cand_id):
    """The lines that put `cand_id` in place and mark it as the sweep's doing."""
    return [
        f"\t\t\tset_variable = {SWEEP_MARK}",
        f"\t\t\tactivate_law = law_type:{cand_id}",
        f"\t\t\tremove_variable = {SWEEP_MARK}",
    ]


def group_heading(group_id):
    """The comment line that opens a group's step in `te_fix_inconsistent_laws`."""
    return f"\t# ---- {group_id} ----"


def emit_lawgroup_section(group_id, group_law_ids, laws, attitudes):
    """One group's step of `te_fix_inconsistent_laws`: its heading, then an `if`
    per constrained law that detects the held law's violation and cascades
    through the replacements. Written in the dispatcher's body, not as an effect
    of its own: one effect per group cost 42 of the scripted effects the game
    loads (it stops loading past about 8,190, vanilla's and every mod's
    together)."""
    out = [group_heading(group_id)]

    constrained = [
        lid for lid in group_law_ids
        if lid not in CARRIER_LAW_DENYLIST and has_constraints(laws[lid], laws)
    ]
    # Stable order for diffability: sort by file_order
    constrained.sort(key=lambda lid: (laws[lid]["file_order"], lid))

    for active_id in constrained:
        active = laws[active_id]
        violation_clause = _violation_clause(active, "\t\t\t", active_id, laws)
        # Sanity: should always be non-empty since `has_constraints(active)` was True
        if not violation_clause:
            continue

        out.append(f"\t# Active: {active_id}  ->  detect violation, cascade replacements")
        out.append("\tif = {")
        out.append("\t\tlimit = {")
        out.append(f"\t\t\thas_law = law_type:{active_id}")
        out.append(violation_clause)
        out.append("\t\t}")

        candidates = candidate_order(active_id, group_law_ids, laws, attitudes)

        first = True
        for cand_id in candidates:
            cand = laws[cand_id]
            validity = _validity_clause(cand_id, cand, "\t\t\t\t")
            kw = "if" if first else "else_if"
            first = False
            if validity:
                out.append(f"\t\t{kw} = {{")
                out.append("\t\t\tlimit = {")
                out.append(validity)
                out.append("\t\t\t}")
                out.extend(_replacement_lines(cand_id))
                out.append("\t\t}")
            else:
                # Unconditionally valid candidate — terminal in cascade.
                out.append(f"\t\t{kw} = {{")
                out.append("\t\t\tlimit = { always = yes }")
                out.extend(_replacement_lines(cand_id))
                out.append("\t\t}")
                # Once we hit an unconditionally-valid candidate, no later
                # candidate can ever be reached, so stop emitting.
                break

        out.append("\t}")
        out.append("")

    return "\n".join(out)


def group_section(text, group_id):
    """The text of `group_id`'s step in a generated file's `te_fix_inconsistent_laws`
    (from its heading to the next group's, or the dispatcher's end), or None."""
    start = text.find(group_heading(group_id) + "\n")
    if start < 0:
        return None
    end = text.find("\n\t# ---- lawgroup_", start + 1)
    if end < 0:
        end = text.find("\n}", start)
    return text[start:end]


def emit_dispatcher(sections):
    # The on_law_activated wrapper `te_fix_inconsistent_laws_from_law_scope`
    # is defined as an on_action in common/on_actions/extra_on_actions.txt
    # (must be an on_action, not a scripted_effect, since on_actions invoke
    # other on_actions by tag and won't resolve scripted_effect names).
    out = [
        "# Every law group with a constrained law, in LAWGROUP_PRIORITY order: a group's",
        "# step moves a law whose unlocking_laws / disallowing_laws no longer hold to the",
        "# closest valid law of its group, so a later group sees the earlier ones fixed.",
        "te_fix_inconsistent_laws = {",
    ]
    out.extend(section.rstrip("\n") if i == len(sections) - 1 else section
               for i, section in enumerate(sections))
    out.append("}")
    return "\n".join(out)


def build_output(laws, attitudes):
    grouped = laws_by_group(laws)
    have_constraints = constraint_having_groups(laws)

    # Order groups: priority list first (only those that actually have
    # constraint-having laws), then any constraint-having groups missing from
    # the priority list, sorted by name for stability.
    priority_index = {g: i for i, g in enumerate(LAWGROUP_PRIORITY)}
    in_list = [g for g in LAWGROUP_PRIORITY if g in have_constraints]
    out_of_list = sorted(g for g in have_constraints if g not in priority_index)

    if out_of_list:
        print(
            f"WARNING: lawgroups not in LAWGROUP_PRIORITY (treating as lowest priority): {out_of_list}",
            file=sys.stderr,
        )

    ordered_groups = in_list + out_of_list

    # Lawgroups in LAWGROUP_PRIORITY but with no constraint-having laws are
    # silently skipped; print summary so the user sees what's actually emitted.
    print(f"[gen_law_consistency] {len(ordered_groups)} groups emit a step: {ordered_groups}")

    carriers = sorted(lid for lid in laws if lid in CARRIER_LAW_DENYLIST)
    if carriers:
        print(f"[gen_law_consistency] {len(carriers)} carrier laws excluded: {carriers}")

    variants = sorted(lid for lid, law in laws.items() if law.get("parent"))
    gated = [lid for lid in variants if lid in VARIANT_CANDIDATE_GATES]
    skipped = [lid for lid in variants if lid not in VARIANT_CANDIDATE_GATES]
    if gated:
        print(
            f"[gen_law_consistency] {len(gated)} variant laws included with candidate gate: {gated}"
        )
    if skipped:
        # If this prints, vanilla added a new variant; add it to VARIANT_CANDIDATE_GATES.
        print(
            f"WARNING: {len(skipped)} variant laws have parent= but no entry in VARIANT_CANDIDATE_GATES (excluded from candidates): {skipped}",
            file=sys.stderr,
        )

    # A cascade is only guaranteed to resolve a violation if its group contains
    # at least one law that is a valid candidate under every condition: no
    # unlocking_laws, no disallowing_laws, not a tag-restricted variant, and no
    # unlocking_technologies. Tech gating (added because activate_law ignores
    # unlocking_technologies) means a tech-gated constraint-free law is no longer
    # an unconditional terminal. Warn for any group lacking such a fallback — its
    # cascade may leave a violating law in place until the relevant tech is
    # researched (benign: re-checked on monthly pulse / on_law_activated).
    def _has_unconditional_fallback(group_id):
        for lid in grouped.get(group_id, []):
            law = laws[lid]
            if (not law["unlocking_laws"]
                    and not law["disallowing_laws"]
                    and not law.get("parent")
                    and not law.get("unlocking_technologies")):
                return True
        return False

    no_fallback = [g for g in ordered_groups if not _has_unconditional_fallback(g)]
    if no_fallback:
        print(
            f"WARNING: {len(no_fallback)} constrained lawgroups have no tech-free, "
            f"constraint-free fallback law; their consistency cascade may not resolve "
            f"a violation until the relevant tech is researched: {no_fallback}",
            file=sys.stderr,
        )

    sections = [emit_lawgroup_section(g, grouped[g], laws, attitudes) for g in ordered_groups]
    return "\n".join([HEADER, emit_dispatcher(sections), ""])


def write_output(content, dry_run=False):
    if dry_run:
        print(f"[dry-run] Would write {len(content)} bytes to {OUTPUT_PATH}")
        return
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    # utf-8-sig prepends the UTF-8 BOM the Clausewitz parser requires.
    with open(OUTPUT_PATH, "w", encoding="utf-8-sig") as f:
        f.write(content)
    print(f"[gen_law_consistency] wrote {OUTPUT_PATH} ({len(content)} bytes)")


# ── Entry points ────────────────────────────────────────────────────────────


def generate(mod_state=None):
    """The output text, from `mod_state`'s vanilla when given (see `load_vanilla`)."""
    vanilla = load_vanilla(mod_state) or {}
    laws = parse_laws(vanilla.get("laws"))
    attitudes = parse_ideologies(vanilla.get("ideologies"))
    return build_output(laws, attitudes)


def regenerate(mod_state=None):
    """Auto-run entrypoint invoked by mod_state_server post-load.

    Vanilla comes from `mod_state.base_parsers`, so this runs with or without
    the game files. Without `mod_state` (standalone) it reads the game files,
    else the `vanilla_parsed/` snapshot.
    """
    write_output(generate(mod_state), dry_run=False)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dry-run", action="store_true", help="Print summary without writing.")
    args = p.parse_args()
    write_output(generate(), dry_run=args.dry_run)


if __name__ == "__main__":
    main()
