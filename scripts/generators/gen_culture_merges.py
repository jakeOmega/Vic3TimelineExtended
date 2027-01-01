"""Generate the culture merges' mod data from the roster in culture_merges_config.py.

A culture merge (docs/superpowers/archive/specs/2026-11-07-culture-merges-design.md)
turns closely related cultures (North and South German) into one national
culture. Merges that fold into an existing culture (Hungarian, Han) need no
new data. The rest get a **result culture** (``cm_<merge key>``), and the
merges that start at tier 3 (the roster's highest tier among their core
parts) also get a new language trait, and a new heritage trait unless their
core parts already share one, so that their acceptance sits at least as high
as the parts' acceptance of one another.

Outputs, all rewritten only when their content changes (UTF-8 BOM):

* ``common/cultures/te_merged_cultures.txt``: one culture per new result, in
  roster order. It takes its heritage, language, religion, graphics,
  ethnicities and obsessions from the merge's **first core part** (a result
  that is itself a part, like Latin's ``cm_italian``, supplies what it took),
  and its name lists from **every core and optional part**, in roster order,
  without duplicates. The color comes from the roster. A part without a given
  list adds nothing to it. One exception: a culture with no gendered surname
  list (``female_common_last_names`` ...) names its women from the plain
  surname list, so a part that lacks the gendered list lends that one to the
  gendered list. Otherwise Pan-Slavic's women would draw only on the East
  Slavic parts' surnames, while its men draw on all of them.
* ``common/discrimination_traits/te_merged_culture_traits.txt``: for each
  merge that starts at tier 3, ``language_cm_<key>``, whose group is the
  language group every core part shares (at tier 4, a family of its own,
  ``language_group_cm_<key>``, defined in
  ``common/discrimination_trait_groups/te_merged_culture_trait_groups.txt``), and ``heritage_cm_<key>`` only when
  the core parts do not all have the same heritage trait (R16: East African and
  Pan-Malay share theirs, so their result takes it and mints none). A minted
  heritage takes its group from the **first core part**, so Pan-Turkic's is
  ``heritage_group_middle_eastern`` (from Turkish), although Kazak and Kirgiz
  have the Kipchak heritage (a central Asian group) and Tatar a European one.
  A tier-3 result uses the traits it was given as its language and heritage.
* ``common/static_modifiers/te_merged_culture_static_modifiers.txt``: the six
  static modifiers the engine expects of every culture (vanilla's
  ``07_culture_standard_of_living.txt``, ``10_culture_cultural_acceptance_modifiers.txt``
  and ``11_culture_fervor_target_modifiers.txt``, a positive and a negative
  each), for each new result, in vanilla's shape. Without them the engine logs
  ``Missing expected culture static modifier`` six times per result at every
  load (126 lines, 2026-11-08).
* ``common/modifier_type_definitions/te_merged_culture_modifier_types.txt``: the
  three modifier types those static modifiers use
  (``state_<c>_standard_of_living_add``, ``country_<c>_cultural_acceptance_add``,
  ``country_fervor_target_<c>_add``), which vanilla registers for every culture
  (``99_todo_sort_into_other_files.txt``, ``10_`` and ``11_`` there). The engine
  creates none itself: without them each static modifier logged ``Unknown
  modifier type`` at load and loaded empty (126 lines, the first launch after
  the static modifiers, 2026-11-08). No loc: the engine names them from the
  culture, as it does vanilla's, and ``loc_coverage_audit`` knows the families.
* ``localization/english/te_culture_merges_generated_l_english.yml``: the
  display name of every ``cm_`` culture and new trait, rendered through
  ``organize_loc`` (category CULTURE_MERGES_GENERATED, whose keys
  ``organize_loc.CULTURE_MERGE_RESULT_KEYS`` lists) so that a run of
  ``organize_loc.py`` leaves it intact.
* ``common/scripted_triggers/te_culture_merges_generated_triggers.txt`` and
  ``common/scripted_effects/te_culture_merges_generated_effects.txt``: the yearly
  census and the per-part gates of **every** merge in the roster, absorb merges
  included (they too need their parts held and accepted). Per merge ``<m>``:
  ``te_cmg_<m>_is_candidate``, ``_core_ok``, ``_census_wanted`` (triggers);
  ``te_cmg_<m>_<c>_available``, ``_measured``, ``_years_met`` (tiers 2 and 3),
  ``_switched_in`` and ``_can_join`` per slot culture; ``te_cmg_census_<m>_country`` (effects; for a merge with
  optional parts it walks the result's standard of living where it needs it, ``result_sol_text``), plus the global
  ``te_cmg_census_all`` and ``te_cmg_census``, the census every merge shares, called with ``MERGE``
  (``census_call``).
  A part that has switched is skipped by the census and counts as met in
  ``core_ok``; a part that has joined is walked with its merge's result.
  The hand-written helpers they call are in
  ``common/scripted_effects/te_culture_merge_effects.txt``.
* ``common/journal_entries/te_culture_merges_generated.txt``,
  ``common/scripted_buttons/te_culture_merges_generated_buttons.txt``,
  ``common/scripted_progress_bars/te_culture_merges_generated_bars.txt`` and
  ``common/script_values/te_culture_merges_generated_values.txt``: starting a merge. A
  journal entry ``je_te_cm_<m>``, a start button ``te_cmg_start_<m>_button`` and a bar
  ``te_cmg_<m>_bar`` per merge, the progress values the bar shows, and the entry's loc
  (``entry_loc``) in the generated loc file above. The triggers and effects above gain
  ``te_cmg_<m>_can_start`` (each condition its own custom_tooltip), ``_is_starter``,
  ``_has_other_starter``, ``_starter_gone``, ``_all_switched``, ``te_cmg_<m>_join_ready``, the census's tail (a merge
  with a core wait has its own, written in place at the end of its census; the others share ``te_cmg_settle``:
  ``settle_call``, ``settle_text``), the start button's effect (``te_cmg_start``,
  ``_switchable``, ``_gated`` or ``_switchable_gated``, shared and called with ``MERGE`` and ``RESULT``:
  ``start_call``) and ``te_cmg_release_lost_starters``. (The effects alike but for the merge are shared since
  2026-11-30, when the game was found to stop loading once vanilla and the mods define about 8,190 scripted
  effects. For the same reason, since 2026-12-11 what one call of this generator's would run as an effect of its
  own, a merge's result walk, its own settle, its tell and a result's parts in the homeland tie-in, is written in
  place at that call, under the comment it had: a scripted-effect call expands its body in place, so the script is
  the same.)
* The same two files carry the running merge (Task 6). Triggers: ``te_cmg_<m>_core_switched`` (no joined core
  part is left unswitched, and one has switched: the merge is then complete), and over every culture that can
  switch into a result ``te_cmg_is_switched_part`` and ``te_cmg_switched_part_kept`` (a switched part's homeland
  that Dynamic Homeland Progress leaves alone while its successor's homeland is in the state). Effects:
  ``te_cmg_yearly_country`` (each country's own conversion of the joined, unswitched parts of the merges it is
  in the sphere of: ``te_cm_convert_part`` at the part's own tier), ``te_cmg_dominance_all`` (the dominance of
  each such part, then its switch: ``te_cm_census_dominance`` and ``te_cm_switch_part``),
  ``te_cmg_monthly_country`` (``te_cm_monthly_switched_culture`` for each switched culture),
  ``te_cmg_copy_fervor_all`` (``te_cm_copy_fervor`` for each switched culture but ``cfg.NO_FERVOR_COPY``, a culture
  after the one it switched into: ``fervor_copy_order``; owner, 2026-11-07, in place of the German unification and
  Balkan League waits), ``te_cmg_set_fervor_from_source`` (the literal ladder it sets with: ``fervor_ladder``),
  ``te_cmg_formed_country`` (the same on ``on_country_formed``, then the result back as a primary culture in a
  sphere country that had begun converting, where a part that joined is primary: R34) and
  ``te_cmg_remove_switched_part_homelands`` (the homeland of every part that switched into the culture whose
  homeland was just removed, and down the chain, written in place, the parts of a part that is itself a result:
  ``remove_parts_text``). Merges chain only after the lower one is finished (R33): another merge's result is available
  only once that merge is complete with every joined part switched, or has no part joined, and a merge whose
  result has switched into a higher merge's (``te_cmg_<m>_result_switched``, the one place that test is written)
  joins, converts, measures and switches nothing more and is no candidate. A lower merge takes no new part once a
  higher one has joined its result (R38), a complete merge whose starter is gone for good lets go of its joined,
  unswitched parts (R38), and a merge whose core slot a higher merge has switched is no candidate
  (``te_cmg_<m>_core_left``, R38). The hand-written helpers are in the same ``te_culture_merge_effects.txt``.
* A merge with a bespoke gate (``cfg.Gate``, owner, 2026-11-09: Germany formed, slavery settled ...) gains
  ``te_cmg_<m>_gate_ok`` (a trigger calling the gate's hand-written ``te_cm_gate_*`` in
  ``common/scripted_triggers/te_culture_merge_gate_triggers.txt``), a ``can_start`` line after the technology, a status
  row before the slots and, for a standing gate, a ``paused`` row and a whole-merge stall of joining and conversion; a
  milestone is latched in ``te_cm_gate_met_<m>`` by the census and the start. An optional part's own gate joins its
  ``can_join`` and its conversion.
* A switched part leaves the primary cultures once nothing is tied to it (owner, 2026-11-09). The triggers file gains
  ``te_cmg_part_held_<c>`` per culture that can switch (from ``culture_merge_primary_ledger.part_holds``: the ledger of
  vanilla's reads of a part as a primary culture, scanned into ``culture_merge_primary_reads.json``) and
  ``te_cmg_<m>_untouched`` per merge that makes a culture; the effects file ``te_cmg_resolve_switched_result`` (the end
  of a chain of switches), ``te_cmg_strip_untouched_results`` and ``te_cmg_carry_traditions`` (``carried_traditions``).
  ``is_candidate`` and ``can_start`` accept the merge's result beside its core cultures (``_primary_cultures``).
* ``common/country_definitions/zz_te_culture_merge_definitions.txt``: an ``INJECT`` per vanilla formable that lists a
  part and owns no state in 1836, adding the merged cultures to its ``cultures`` list (``definition_additions``; the
  engine appends an injected list, so the block names only them), so a country whose parts are gone can still form
  it. The mod's own formables are
  hand-written; ``mod_definition_gaps`` says what they lack.
* ``common/scripted_triggers/00_a_te_culture_merge_vanilla_triggers.txt``: bare copies of the vanilla triggers in
  ``ledger.TRIGGER_OVERRIDES`` with the merged cultures added (``trigger_override_additions``).
* ``common/government_types/zz_te_culture_merge_government_types.txt``: ``REPLACE`` copies of the vanilla government
  types whose culture test names every core culture of a merge (``ledger.restated_government_types``: the Kaiser
  family, the American forms), the merged culture added (``restate_with_result``), so the ruler keeps the title; and
  of those that name one nation of a merge (``ledger.nation_government_types``: the French republics, Folkhemmet),
  the merged culture added for a country whose capital is in that nation's homeland (``restate_for_nation``).
* The notices (2026-11-14): who else is told of a merge's start, a culture's switch and its completion
  (``docs/systems/mod_systems/culture_merges.md`` § The Notices). The triggers file gains ``te_cmg_<m>_involves`` (a
  culture of the merge is a primary culture here, or a state here is a homeland of one: ``involving_cultures``); the
  effects file the merge's tell, which ``te_cmg_dominance_all`` holds at the end of a merge's pass and runs when a
  culture switched in it (``tell_text``), and a ``te_cm_tell_start`` call at the end of each start effect. The loc
  file gains
  ``te_cmg_<m>_core_names`` and ``te_cmg_<m>_core_switched``, and
  ``common/customizable_localization/te_culture_merges_generated_custom_loc.txt`` the culture-typed ``te_cm_core_names``
  and ``te_cm_core_switched`` that pick them by result (``render_custom_loc``), so one generic text names the cultures a
  merge folds into its result, and says they have switched with the verb their number takes.
* The effects file ends with ``te_cmg_debug_dump`` (plan Task 8), the console menu's option D: for each merge that is running,
  complete or has this country as a candidate, ``te_cm_debug_dump_merge`` and a ``te_cm_debug_dump_part`` per slot culture a
  starter can bring in (hand-written, ``common/scripted_effects/te_debug_cm_effects.txt``).

Also carried: ``traditions`` is what every core part shares (usually nothing,
so ``{ }``), and ``name_format``, ``seal_and_signature_texture`` and the other
optional fields a vanilla culture may carry (``taboos``, ``assimilation_rate``)
come from the first core part when it has them. ``CARRIED_FIELDS`` names every
field the generator knows; a test fails if a vanilla patch adds one it doesn't.

Vanilla comes from the committed ``vanilla_parsed/`` snapshot (and, for what the
snapshot doesn't hold, the committed ``culture_merge_primary_reads.json``), never
from the live ModState: that one also holds the ``cm_`` cultures this script writes, so
the roster's validation would call them "already defined", and the output
would depend on which vanilla version the machine has installed.

Run ``python3 scripts/generators/gen_culture_merges.py [--dry-run | --check]``.
No game install or running server is needed. Full server reloads call
``regenerate`` (mod_state_server.POST_LOAD_REGENERATORS). Every output is in
``plan_outputs``, one ``render_*`` function each.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import textwrap
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import culture_merge_primary_ledger as ledger  # noqa: E402
import culture_merge_primary_reads as primary_reads  # noqa: E402
import culture_merges_config as cfg  # noqa: E402
from culture_merges_config import culture_traits, trait_group, unwrap  # noqa: E402
from organize_loc import _render_loc_file, section_label  # noqa: E402

HEADER = "# AUTO-GENERATED by scripts/generators/gen_culture_merges.py - do not edit manually."

CULTURES_OUT = Path("common/cultures/te_merged_cultures.txt")
TRAITS_OUT = Path("common/discrimination_traits/te_merged_culture_traits.txt")
# A tier 4 result's language family (own_family): discrimination trait groups are a database of their own, which a
# trait_group must name.
TRAIT_GROUPS_OUT = Path("common/discrimination_trait_groups/te_merged_culture_trait_groups.txt")
STATIC_MODIFIERS_OUT = Path("common/static_modifiers/te_merged_culture_static_modifiers.txt")
MODIFIER_TYPES_OUT = Path("common/modifier_type_definitions/te_merged_culture_modifier_types.txt")
LOC_OUT = Path("localization/english/te_culture_merges_generated_l_english.yml")
TRIGGERS_GEN_OUT = Path("common/scripted_triggers/te_culture_merges_generated_triggers.txt")
EFFECTS_GEN_OUT = Path("common/scripted_effects/te_culture_merges_generated_effects.txt")
JE_OUT = Path("common/journal_entries/te_culture_merges_generated.txt")
BUTTONS_OUT = Path("common/scripted_buttons/te_culture_merges_generated_buttons.txt")
BARS_OUT = Path("common/scripted_progress_bars/te_culture_merges_generated_bars.txt")
VALUES_OUT = Path("common/script_values/te_culture_merges_generated_values.txt")
DEFINITIONS_OUT = Path("common/country_definitions/zz_te_culture_merge_definitions.txt")
# Sorts before vanilla's 00_scripted_triggers.txt: the first bare definition of a scripted trigger wins
# (scripting_best_practices.md, Load Order, fact 3).
VANILLA_TRIGGERS_OUT = Path("common/scripted_triggers/00_a_te_culture_merge_vanilla_triggers.txt")
GOVERNMENT_TYPES_OUT = Path("common/government_types/zz_te_culture_merge_government_types.txt")
CUSTOM_LOC_OUT = Path("common/customizable_localization/te_culture_merges_generated_custom_loc.txt")
OPTIONAL_CUSTOM_LOC_OUT = Path("common/customizable_localization/te_culture_merges_generated_optional_custom_loc.txt")
LOC_CATEGORY = "CULTURE_MERGES_GENERATED"

SNAPSHOT_DIR = "vanilla_parsed"
# The tier at which a merge gets its own language and heritage traits.
TRAIT_TIER = 3
# The tier whose result speaks a language in a family of its own, language_group_cm_<m> (cross-family spec section 6):
# borrowing the lead culture's family would make a European culture a Romance one.
OWN_FAMILY_TIER = 4
# A tier as the player guide and the original spec name it: the script's 2 is the spec's 1b, its 3 the spec's 2.
TIER_LABEL = {1: "1", 2: "1b", 3: "2", 4: "3"}

# Every name list a vanilla culture may carry, in the order vanilla writes them.
NAME_LISTS = (
    "male_common_first_names",
    "female_common_first_names",
    "noble_last_names",
    "common_last_names",
    "male_noble_first_names",
    "female_noble_first_names",
    "male_regal_first_names",
    "female_regal_first_names",
    "regal_last_names",
    "female_common_last_names",
    "female_noble_last_names",
    "female_regal_last_names",
)
# A gendered surname list and the plain list the engine uses for women without it.
FEMALE_SURNAMES = {
    "female_common_last_names": "common_last_names",
    "female_noble_last_names": "noble_last_names",
    "female_regal_last_names": "regal_last_names",
}
# Single-valued fields copied from the first core part when it has them; written
# before ("name_format") or after the name lists, in vanilla's order.
OPTIONAL_SCALARS = ("name_format", "seal_and_signature_texture", "assimilation_rate")
# Every field a vanilla culture may carry that the generator handles: "color" is
# the roster's, "traditions" the core parts' common ground, the rest the first
# core part's (name lists: merged).
CARRIED_FIELDS = frozenset(
    ("color", "religion", "heritage", "language", "graphics", "ethnicities", "obsessions", "taboos", "traditions")
    + OPTIONAL_SCALARS
    + NAME_LISTS
)
# Lines of a name list wrap at this many characters after the indent.
WRAP = 96

_BARE_TOKEN = re.compile(r"[A-Za-z0-9_.\-]+")


# ---------------------------------------------------------------------------
# Vanilla
# ---------------------------------------------------------------------------


def load_vanilla(root: Path = ROOT) -> dict:
    """Vanilla cultures by id, with the discrimination traits under ``"__traits__"``.

    Reads the two entity types from the committed snapshot rather than
    ``vanilla_parsed.load()``, which decodes all sixty of them.
    """
    import vanilla_parsed

    directory = root / SNAPSHOT_DIR
    manifest = vanilla_parsed.read_manifest(str(directory))
    if manifest is None:
        raise FileNotFoundError(f"no vanilla snapshot at {directory}")
    if manifest.get("format_version") != vanilla_parsed.FORMAT_VERSION:
        raise ValueError("vanilla snapshot format changed; rebuild it with `python3 vanilla_parsed.py build`")

    def read(kind):
        with open(directory / manifest["entity_types"][kind]["file"], encoding="utf-8") as f:
            return vanilla_parsed.decode(json.load(f))

    cultures = dict(read("Cultures"))
    cultures[cfg.TRAITS_KEY] = dict(read("Discrimination Traits"))
    return cultures


# ---------------------------------------------------------------------------
# Planning: what each merge's culture and traits hold
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Trait:
    key: str
    kind: str  # "language" or "heritage"
    group: str
    name: str


@dataclass
class Built:
    merge: cfg.Merge
    fields: dict  # heritage, language, religion, graphics, ethnicities, obsessions, name lists
    traits: tuple[Trait, ...]


def _fields(body) -> dict:
    body = unwrap(body)
    return body if isinstance(body, dict) else {}


def _repeats(value) -> list | None:
    """The values of a key the file wrote more than once, else None.

    The parser returns such a key as a list of (operator, value) pairs, so
    vanilla's ``1 = arab`` and ``1 = slavic`` in one ethnicities block, or
    Marathi's three name lists written twice, arrive as ``[("=", x), ("=", y)]``.
    """
    if isinstance(value, list) and value and all(isinstance(v, tuple) and len(v) == 2 and v[0] in ("=", "?=") for v in value):
        return [unwrap(v) for v in value]
    return None


def _single(fields: dict, name: str, who: str) -> str:
    value = unwrap(fields.get(name))
    if not isinstance(value, str):
        raise ValueError(f"{who} has no single {name}: {value!r}")
    return value


def _list(fields: dict, name: str) -> list[str]:
    """The names in a list field ([] when it is absent or empty), all repeats of it joined.

    Raises ValueError for anything but names, so that a shape the generator
    doesn't know fails loudly instead of being written out as Python.
    """
    value = unwrap(fields.get(name))
    if value is None:
        return []
    names: list[str] = []
    for chunk in _repeats(value) or [value]:
        if chunk == {}:  # `obsessions = { }` parses as an empty dict
            continue
        if not isinstance(chunk, list) or not all(isinstance(v, str) for v in chunk):
            raise ValueError(f"{name} is not a list of names: {chunk!r}")
        names.extend(chunk)
    return names


def _ethnicities(fields: dict) -> list[tuple[str, str]]:
    """The ``ethnicities`` block as (weight, ethnicity) entries in source order.

    A weight vanilla writes twice (``1 = arab`` ``1 = slavic``) is two entries.
    A built result's entries are already in this shape.
    """
    value = unwrap(fields.get("ethnicities"))
    if isinstance(value, list) and not _repeats(value):
        return [tuple(entry) for entry in value]
    if not isinstance(value, dict):
        return []
    entries = []
    for weight, raw in value.items():
        for ethnicity in _repeats(raw) or [unwrap(raw)]:
            if not isinstance(ethnicity, str):
                raise ValueError(f"ethnicity {weight} = {ethnicity!r} is not a name")
            entries.append((weight, ethnicity))
    return entries


# A threshold merge's culture is drawn with the largest few of its roster's ethnicities (cross-family spec section 7).
ROSTER_ETHNICITIES = 4


def roster_ethnicities(fields: list[dict]) -> list[tuple[str, str]]:
    """A threshold merge's ethnicities: every roster culture's, each culture weighing the same (its own weights scaled
    to sum to one), the largest ``ROSTER_ETHNICITIES`` kept, as whole weights out of ten in order of weight, the lead's
    order breaking ties. The spec weighs by 1836 population, which the vanilla snapshot does not hold."""
    totals: dict[str, float] = {}
    for body in fields:
        entries = _ethnicities(body)
        whole = sum(float(w) for w, _ in entries) or 1.0
        for weight, ethnicity in entries:
            totals[ethnicity] = totals.get(ethnicity, 0.0) + float(weight) / whole
    kept = sorted(totals, key=lambda e: -totals[e])[:ROSTER_ETHNICITIES]
    top = sum(totals[e] for e in kept) or 1.0
    return [(str(max(1, round(10 * totals[e] / top))), e) for e in kept]


def shared_traditions(core_fields: list[dict]) -> list[str]:
    """The traditions every core part has, in the first core part's order."""
    shared = _list(core_fields[0], "traditions")
    for fields in core_fields[1:]:
        have = _list(fields, "traditions")
        shared = [t for t in shared if t in have]
    return shared


def merged_names(ids, list_name: str, cultures: dict) -> list[str]:
    """Every name of ``list_name`` in the cultures ``ids``, in order, without duplicates.

    A culture without the list adds nothing, except to a gendered surname list
    (see FEMALE_SURNAMES), where it adds the plain list its women use.
    """
    plain = FEMALE_SURNAMES.get(list_name)
    names: list[str] = []
    for culture in ids:
        fields = _fields(cultures[culture])
        found = _list(fields, list_name) or (_list(fields, plain) if plain else [])
        names.extend(n for n in found if n not in names)
    return names


def _has(ids, list_name: str, cultures: dict) -> bool:
    return any(_list(_fields(cultures[c]), list_name) for c in ids)


def start_tier(merge: cfg.Merge, cultures: dict, merges) -> int:
    """The highest tier among the merge's core parts; a threshold merge's own tier."""
    if is_threshold(merge):
        return merge.threshold.tier
    return max(cfg.derive_tier(merge, part.cultures[0], cultures, merges) for part in merge.core)


def is_threshold(merge: cfg.Merge) -> bool:
    """A threshold merge (cross-family spec section 7): no core, a population threshold and pillars."""
    return merge.threshold is not None


def lead_parts(merge: cfg.Merge) -> tuple[cfg.Part, ...]:
    """The parts a new culture is built from as its core: the core parts, or a threshold merge's lead first and then its
    other parts (a threshold merge's culture is the whole roster's)."""
    if not is_threshold(merge):
        return merge.core
    lead = cfg.first_culture(merge)
    return tuple(p for p in merge.optional if lead in p.cultures) + tuple(p for p in merge.optional if lead not in p.cultures)


def _core_traits(merge: cfg.Merge, cultures: dict, merges) -> list[tuple]:
    """(heritage, language) of each core part (a result part counts as its first core part); a threshold merge's every
    part, its lead first."""
    traits = []
    for part in lead_parts(merge):
        found = culture_traits(part.cultures[0], cultures, merges)
        if found is None:
            raise ValueError(f"{merge.key}: no traits for {part.cultures[0]}")
        traits.append(found)
    return traits


def _group_of_core_parts(merge: cfg.Merge, cultures: dict, merges, index: int, what: str, strict: bool) -> str:
    """The trait group of the core parts' heritage (index 0) or language (index 1).

    The group every core part shares; when they share none, an error with
    ``strict`` and the first core part's group without.
    """
    groups = [trait_group(traits[index], cultures) for traits in _core_traits(merge, cultures, merges)]
    if is_threshold(merge):
        # The lead's: validate holds every part to the lead's family at tier 3, and a minted heritage takes the lead's group.
        strict = False
    if None in groups:
        raise ValueError(f"{merge.key}: a core part has no {what} group")
    if len(set(groups)) == 1 or not strict:
        return groups[0]
    raise ValueError(f"{merge.key}: the core parts share no {what} group ({sorted(set(groups))})")


def own_family(merge: cfg.Merge) -> str:
    """The language family a tier 4 result's language is minted in (cross-family spec section 6). Vanilla's families are
    bare strings on the trait, named by a loc key of their own; the self-check cm_own_family reads that one works."""
    return f"language_group_cm_{merge.key}"


def _traits_for(merge: cfg.Merge, cultures: dict, merges) -> tuple[Trait, ...]:
    """The traits a merge mints: none below tier 3, else a language trait and,
    unless every core part has the same heritage trait (then the result takes
    that one), a heritage trait."""
    if merge.new is None or start_tier(merge, cultures, merges) < TRAIT_TIER:
        return ()
    if start_tier(merge, cultures, merges) >= OWN_FAMILY_TIER:
        family = own_family(merge)
    else:
        family = _group_of_core_parts(merge, cultures, merges, 1, "language", strict=True)
    traits = [Trait(f"language_cm_{merge.key}", "language", family, merge.new.name)]
    if len({heritage for heritage, _ in _core_traits(merge, cultures, merges)}) > 1:
        traits.append(Trait(f"heritage_cm_{merge.key}", "heritage",
                            _group_of_core_parts(merge, cultures, merges, 0, "heritage", strict=False), merge.new.name))
    return tuple(traits)


def build_plan(cultures: dict, merges: tuple[cfg.Merge, ...] | None = None) -> list[Built]:
    """The result culture (and traits) of every merge that makes a new culture, in roster order.

    ``cultures`` is vanilla alone (``load_vanilla``). Raises ValueError for a
    roster ``cfg.validate`` rejects.
    """
    merges = cfg.MERGES if merges is None else merges
    errors = cfg.validate(cultures, merges)
    if errors:
        raise ValueError("the culture merge roster is invalid:\n  " + "\n  ".join(errors))

    by_result = {m.result: m for m in merges if m.new is not None}
    # Vanilla's cultures, then each result as it is built, so a result that is
    # itself a part (Latin's cm_italian) is read like any other culture.
    pool = {c: body for c, body in cultures.items() if c != cfg.TRAITS_KEY}
    built: dict[str, Built] = {}
    building: set[str] = set()

    def build(result: str) -> Built:
        if result in built:
            return built[result]
        if result in building:
            raise ValueError(f"{result} is a part of itself")
        building.add(result)
        merge = by_result[result]
        part_ids = [c for part in merge.core + merge.optional for c in part.cultures]
        for culture in part_ids:
            if culture in by_result:
                build(culture)

        traits = _traits_for(merge, cultures, merges)
        first_id = cfg.first_culture(merge)
        first = _fields(pool[first_id])
        who = f"{merge.key}'s first core part {first_id}"
        fields = {
            "religion": _single(first, "religion", who),
            "heritage": _single(first, "heritage", who),
            "language": _single(first, "language", who),
            "graphics": _single(first, "graphics", who),
            "ethnicities": (roster_ethnicities([_fields(pool[p.cultures[0]]) for p in lead_parts(merge)])
                            if is_threshold(merge) else _ethnicities(first)),
            "obsessions": _list(first, "obsessions"),
            "taboos": _list(first, "taboos"),
            "traditions": shared_traditions([_fields(pool[p.cultures[0]]) for p in lead_parts(merge)]),
        }
        for name in OPTIONAL_SCALARS:
            if name in first:
                fields[name] = _single(first, name, who)
        if not fields["ethnicities"]:
            raise ValueError(f"{who} has no ethnicities")
        for trait in traits:
            fields[trait.kind] = trait.key
        for list_name in NAME_LISTS:
            if list_name in FEMALE_SURNAMES and not _has(part_ids, list_name, pool):
                continue
            names = merged_names(part_ids, list_name, pool)
            if names:
                fields[list_name] = names

        pool[result] = fields
        building.discard(result)
        built[result] = Built(merge, fields, traits)
        return built[result]

    return [build(m.result) for m in merges if m.new is not None]


def result_loc_keys(root: Path = ROOT) -> set[str]:
    """Every loc key the generator writes: the ``cm_`` ids, the new trait keys and a tier 4 result's own language family."""
    keys = set()
    for entry in build_plan(load_vanilla(root)):
        keys.add(entry.merge.result)
        keys.update(trait.key for trait in entry.traits)
        keys.update(trait.group for trait in entry.traits if trait.group == own_family(entry.merge))
    return keys


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def _token(value: str) -> str:
    """A name or good as the script writes it: bare, or quoted when it has a space or other symbol."""
    if _BARE_TOKEN.fullmatch(value):
        return value
    if '"' in value or "\n" in value:
        raise ValueError(f"{value!r} can't be written as a script token")
    return f'"{value}"'


# The vanilla readers and the token writer under public names, for gen_assimilation_cultures, which reads its
# reference cultures and writes its hybrids the way this generator does.
culture_fields = _fields
single = _single
name_list = _list
ethnicities = _ethnicities
token = _token


def render_name_list(list_name: str, names: list[str]) -> str:
    """A tab-indented ``list_name = { ... }`` block, wrapped at WRAP characters. "" for no names."""
    if not names:
        return ""
    lines = []
    line = ""
    for name in map(_token, names):
        if line and len(line) + 1 + len(name) > WRAP:
            lines.append(line)
            line = ""
        line = f"{line} {name}" if line else name
    lines.append(line)
    body = "".join(f"\t\t{row}\n" for row in lines)
    return f"\t{list_name} = {{\n{body}\t}}\n"


def _part_names(parts) -> str:
    return ", ".join("/".join(part.cultures) for part in parts)


def render_culture(entry: Built) -> str:
    merge = entry.merge
    comment = f"# {merge.new.name}: {_part_names(lead_parts(merge))}"
    if merge.optional:
        comment += f" (optional: {_part_names(merge.optional)})"
    return render_culture_block(merge.result, comment, merge.new.color, entry.fields)


def render_culture_block(key: str, comment: str, color: tuple[int, int, int], fields: dict) -> str:
    """One culture definition, ``comment`` its first line; ``fields`` in ``Built.fields``' shape.

    gen_assimilation_cultures writes its hybrids through this too, so both
    families of generated culture keep one field order.
    """
    r, g, b = color
    out = [
        comment + "\n",
        f"{key} = {{\n",
        f"\tcolor = rgb{{ {r} {g} {b} }}\n",
        f"\treligion = {fields['religion']}\n",
        f"\theritage = {fields['heritage']}\n",
        f"\tlanguage = {fields['language']}\n",
    ]
    if "name_format" in fields:
        out.append(f"\tname_format = {fields['name_format']}\n")
    for list_name in ("obsessions", "taboos"):
        if fields[list_name]:
            out.append(f"\t{list_name} = {{\n" + "".join(f"\t\t{_token(o)}\n" for o in fields[list_name]) + "\t}\n")
    out.append("\ttraditions = { " + "".join(f"{_token(t)} " for t in fields["traditions"]) + "}\n")
    out.extend(render_name_list(name, fields.get(name, [])) for name in NAME_LISTS)
    out.append(f"\tgraphics = {fields['graphics']}\n")
    out.append("\tethnicities = {\n" + "".join(f"\t\t{weight} = {ethnicity}\n" for weight, ethnicity in fields["ethnicities"]) + "\t}\n")
    for name in OPTIONAL_SCALARS[1:]:
        if name in fields:
            out.append(f"\t{name} = {fields[name]}\n")
    out.append("}\n")
    return "".join(out)


def render_cultures(plan: list[Built]) -> str:
    return HEADER + "\n\n" + "\n".join(render_culture(entry) for entry in plan)


def render_traits(plan: list[Built]) -> str:
    blocks = []
    for entry in plan:
        for trait in entry.traits:
            blocks.append(
                f"# {entry.merge.new.name}\n"
                f"{trait.key} = {{\n\ttype = {trait.kind}\n\ttrait_group = {trait.group}\n}}\n"
            )
    return HEADER + "\n\n" + "\n".join(blocks)


def render_trait_groups(plan: list[Built]) -> str:
    """The language families the tier 4 results mint (own_family), each defined as vanilla's are
    (common/discrimination_trait_groups/01_language_groups.txt); the self-check cm_own_family reads that one works."""
    blocks = [
        f"# {entry.merge.new.name}\n{trait.group} = {{\n\ttype = language\n}}\n"
        for entry in plan
        for trait in entry.traits
        if trait.group == own_family(entry.merge)
    ]
    return HEADER + "\n\n" + "\n".join(blocks)


# The static modifiers the engine expects of every culture: (vanilla file, kind, modifier type pattern, display name).
# Vanilla gives each culture a positive and a negative one of each kind, with the same unit value and the flag icons.
CULTURE_STATIC_MODIFIER_KINDS = (
    ("07_culture_standard_of_living.txt", "standard_of_living", "state_{c}_standard_of_living_add", "Standard of Living"),
    ("10_culture_cultural_acceptance_modifiers.txt", "cultural_acceptance", "country_{c}_cultural_acceptance_add",
     "Cultural Acceptance"),
    ("11_culture_fervor_target_modifiers.txt", "fervor_target", "country_fervor_target_{c}_add", "Fervor Target"),
)
CULTURE_STATIC_MODIFIER_SIGNS = ("positive", "negative")
# Where vanilla registers each kind's modifier type for every one of its cultures. The engine creates none of them
# itself: a static modifier naming an unregistered one logs `Unknown modifier type` at load and loads empty, so the
# effects that scale it (add_culture_standard_of_living_modifier, add_culture_acceptance_modifier,
# add_fervor_target_modifier) do nothing for that culture (126 lines for the 21 results, 2026-11-08). The engine names
# the types from a template (STATE_CULTURE_SOL_MODIFIER, COUNTRY_CULTURE_CULTURAL_ACCEPTANCE_MODIFIER,
# COUNTRY_FERVOR_TARGET_CULTURE_MODIFIER), so vanilla gives them no loc key and neither does the mod.
CULTURE_MODIFIER_TYPE_FILES = {
    "standard_of_living": "99_todo_sort_into_other_files.txt",
    "cultural_acceptance": "10_country_cultural_acceptance_culture_modifier_types.txt",
    "fervor_target": "11_country_fervor_taget_culture_modifier_types.txt",
}


def culture_modifier_types(culture: str) -> list[str]:
    """The three modifier types ``culture``'s expected static modifiers use, in the order they are written."""
    return [pattern.format(c=culture) for _, _, pattern, _ in CULTURE_STATIC_MODIFIER_KINDS]


def culture_static_modifier_keys(culture: str) -> list[str]:
    """The six static modifier keys the engine expects of ``culture``, in the order they are written."""
    return [
        "%s_%s_modifier_%s" % (culture, kind, sign)
        for _, kind, _, _ in CULTURE_STATIC_MODIFIER_KINDS
        for sign in CULTURE_STATIC_MODIFIER_SIGNS
    ]


def render_static_modifiers(plan: list[Built]) -> str:
    """Each new result's six expected static modifiers, in vanilla's shape (vanilla's three files, one section each)."""
    return render_static_modifiers_for([entry.merge.result for entry in plan], HEADER)


def render_static_modifiers_for(cultures: list[str], header: str) -> str:
    """The six expected static modifiers of each of ``cultures``, in vanilla's shape, under ``header``."""
    out = [header, "", "# The static modifiers the engine expects of every culture; vanilla's live in three files, named in each section.",
           "# The engine logs `Missing expected culture static modifier <key>` at load for a culture without them."]
    for vanilla_file, kind, pattern, _ in CULTURE_STATIC_MODIFIER_KINDS:
        out += ["", "# ---- as vanilla's %s ----" % vanilla_file]
        for culture in cultures:
            for sign in CULTURE_STATIC_MODIFIER_SIGNS:
                out += [
                    "",
                    "%s_%s_modifier_%s = {" % (culture, kind, sign),
                    '\ticon = "gfx/interface/icons/timed_modifier_icons/modifier_flag_%s.dds"' % sign,
                    "\t%s = 1" % pattern.format(c=culture),
                    "}",
                ]
    return "\n".join(out) + "\n"


def render_modifier_types(plan: list[Built]) -> str:
    """Each new result's three culture modifier types, in vanilla's shape (one section per vanilla file)."""
    return render_modifier_types_for([entry.merge.result for entry in plan], HEADER, STATIC_MODIFIERS_OUT.name)


def render_modifier_types_for(cultures: list[str], header: str, static_file: str) -> str:
    """The three culture modifier types of each of ``cultures``, in vanilla's shape, under ``header``.

    ``static_file`` is the name of the file whose static modifiers use them, which the comment cites.
    """
    out = [header, "", "# The modifier types the engine expects of every culture, which its static modifiers",
           "# (%s) use; vanilla's live in three files, named in each section." % static_file,
           "# Without them each static modifier logs `Unknown modifier type` at load and does nothing.",
           "# The engine names them from the culture, so they carry no loc key, as vanilla's don't."]
    for _, kind, pattern, _ in CULTURE_STATIC_MODIFIER_KINDS:
        out += ["", "# ---- as vanilla's %s ----" % CULTURE_MODIFIER_TYPE_FILES[kind]]
        for culture in cultures:
            out += [
                "",
                "%s = {" % pattern.format(c=culture),
                "\tdecimals = 1",
                "\tcolor = good",
                "\tgame_data = {",
                "\t\tai_value = 0",
                "\t}",
                "}",
            ]
    return "\n".join(out) + "\n"


def static_modifier_loc(plan: list[Built]) -> dict[str, str]:
    """Display names of the expected static modifiers (vanilla's carry none; the mod's are named so none shows raw)."""
    return static_modifier_loc_for([entry.merge.result for entry in plan])


def static_modifier_loc_for(cultures: list[str]) -> dict[str, str]:
    """Display names of the expected static modifiers of each of ``cultures``: the culture spliced, then the kind."""
    out = {}
    for culture in cultures:
        for _, kind, _, label in CULTURE_STATIC_MODIFIER_KINDS:
            for sign in CULTURE_STATIC_MODIFIER_SIGNS:
                out["%s_%s_modifier_%s" % (culture, kind, sign)] = "$%s$ %s" % (culture, label)
    return out


def render_loc(plan: list[Built], extra: dict[str, str] | None = None) -> str:
    """The generated loc file: each result and trait name, then ``extra`` (the entries' keys, key -> text)."""
    entries = {}
    for entry in plan:
        name = entry.merge.new.name
        if '"' in name:
            raise ValueError(f"{entry.merge.key}: a display name can't hold a quote mark")
        entries[entry.merge.result] = f'0 "{name}"'
        for trait in entry.traits:
            entries[trait.key] = f'0 "{trait.name}"'
            if trait.group == own_family(entry.merge):
                entries[trait.group] = f'0 "{trait.name}"'
    for key, text in (extra or {}).items():
        if key in entries:
            raise ValueError(f"{key} is defined twice")
        entries[key] = f'0 "{text}"'
    return _render_loc_file([(section_label(LOC_CATEGORY), entries)]).decode("utf-8-sig")


# ---------------------------------------------------------------------------
# The census and the per-part gates (scripted triggers and effects)
# ---------------------------------------------------------------------------


class _Script:
    """A tab-indented script writer: ``with out.block("name"):`` opens ``name = {``."""

    def __init__(self):
        self.lines: list[str] = []
        self.depth = 0

    def line(self, text: str = "") -> None:
        self.lines.append("\t" * self.depth + text if text else "")

    @contextmanager
    def block(self, header: str, comment: str = ""):
        """``header = {``, its body, ``}``; ``comment`` trails the opening line (a REVIEWED tag reads there)."""
        self.line(header + " = {" + (" # " + comment if comment else ""))
        self.depth += 1
        try:
            yield
        finally:
            self.depth -= 1
            self.line("}")

    def text(self) -> str:
        return "\n".join(self.lines) + "\n"


def slot_cultures(merge: cfg.Merge) -> list[str]:
    """Every culture in the merge's slots, core first, in roster order."""
    return [c for part in merge.core + merge.optional for c in part.cultures]


def _joinable_slot_cultures(merge: cfg.Merge) -> list[str]:
    """Every slot culture a starter can bring in: all but an absorb merge's result, which is never joined."""
    return [c for c in slot_cultures(merge) if not _is_absorb_result(merge, c)]


def _part_of(merge: cfg.Merge, culture: str) -> cfg.Part:
    for part in merge.core + merge.optional:
        if culture in part.cultures:
            return part
    raise ValueError("%s is not a part of the %s merge" % (culture, merge.key))


def _core_cultures(merge: cfg.Merge) -> list[str]:
    return [c for part in merge.core for c in part.cultures]


def _primary_cultures(merge: cfg.Merge) -> list[str]:
    """The cultures that make a country a candidate for the merge when one is primary: its core cultures, and its
    result. A core part that has switched is removed from the primary cultures (te_cm_monthly_switched_culture), so
    after a merge returned to idle with its starter gone, the result is all a country may have left of them. No
    country has an untouched merge's result (te_cmg_strip_untouched_results), so the result opens nothing early."""
    cultures = _core_cultures(merge) if not is_threshold(merge) else _joinable_slot_cultures(merge)
    return cultures if merge.result in cultures else cultures + [merge.result]


def _is_absorb_result(merge: cfg.Merge, culture: str) -> bool:
    """An absorb merge's result culture: held and acceptance-tested only, never joined or switched."""
    return merge.new is None and culture == merge.result


def switchable_cultures(merges: tuple[cfg.Merge, ...]) -> list[str]:
    """Every culture some merge can join and switch, once, in roster order: all slot cultures but an
    absorb merge's own result (British is Anglophone's core part though it is the British merge's result)."""
    seen: dict[str, None] = {}
    for merge in merges:
        for culture in _joinable_slot_cultures(merge):
            seen.setdefault(culture)
    return list(seen)


def _on(merge: cfg.Merge) -> str:
    """The rule test a merge pauses on: the Culture Merges rule, and for a cross-family merge the Cross-Family Culture
    Merges rule too (cross-family spec section 6, te_cm_cross_family_on)."""
    return "te_cm_cross_family_on = yes" if merge.cross_family else "te_cm_system_enabled = yes"


def _state_idle(key: str) -> str:
    return "NOR = { global_var:te_cm_state_%s ?= 1 global_var:te_cm_state_%s ?= 2 }" % (key, key)


def _state_running_or_complete(key: str) -> list[str]:
    return ["OR = {", "\tglobal_var:te_cm_state_%s ?= 1" % key, "\tglobal_var:te_cm_state_%s ?= 2" % key, "}"]


def _available_clauses(merge: cfg.Merge, culture: str, merges: tuple[cfg.Merge, ...]) -> list[str]:
    """What makes a slot culture free for this merge.

    Not joined to any other merge that lists it (``te_cm_in_<c>`` holds the index of
    the merge it joined, so each other index is its own ``?=`` test: a missing
    variable is false there, which is the idle case), and, for the result of
    another merge M (an absorb result such as ``french`` or a ``cm_`` id), only once M is
    finished (R33): complete with every part that joined switched, or with no part
    joined at all. Merges chain only after the lower one is done, so a higher merge never
    switches a result that parts of the lower one are still converting into.
    """
    clauses = []
    for index, other in enumerate(merges, start=1):
        if other is not merge and culture in slot_cultures(other):
            clauses.append("NOT = { global_var:te_cm_in_%s ?= %d }" % (culture, index))
    for other in merges:
        if other is not merge and other.result == culture:
            clauses.append("OR = {")
            clauses.append("\tAND = {")
            clauses.append("\t\tglobal_var:te_cm_state_%s ?= 2" % other.key)
            clauses.append("\t\tte_cmg_%s_all_switched = yes" % other.key)
            clauses.append("\t}")
            clauses.append("\tNOR = {")
            for part in _joinable_slot_cultures(other):
                clauses.append("\t\tglobal_var:te_cm_joined_%s_%s ?= 1" % (other.key, part))
            clauses.append("\t}")
            clauses.append("}")
    return clauses


def switched_into(merges: tuple[cfg.Merge, ...]) -> dict[str, list[str]]:
    """For each result culture some merge makes, the cultures that can switch into it, in roster order. A part
    that is itself a result (cm_italian, a part of Latin) has parts of its own: the chain the homeland tie-in
    follows. The roster nests results one way only, so the chain ends (checked here: no culture is below itself)."""
    below: dict[str, list[str]] = {}
    for merge in merges:
        for culture in _joinable_slot_cultures(merge):
            if culture not in below.setdefault(merge.result, []):
                below[merge.result].append(culture)

    def walk(culture: str, seen: tuple[str, ...]) -> None:
        if culture in seen:
            raise ValueError("the merge roster nests %s inside itself: %s" % (culture, " > ".join(seen + (culture,))))
        for part in below.get(culture, ()):
            walk(part, seen + (culture,))

    for result in below:
        walk(result, ())
    return below


def fervor_copy_order(merges: tuple[cfg.Merge, ...]) -> list[str]:
    """Every culture that can switch, ordered so the fervor copy settles a chain in one pass: a culture copies from the
    one it switched into, so that one is copied first. A culture's height is how many switches lie above it (cm_italian
    switches into cm_latin: 1; North Italian into cm_italian: 2), taken over every merge it could switch in (overlapping
    merges); lower heights first, roster order within a height."""
    above: dict[str, list[str]] = {}
    for merge in merges:
        for culture in _joinable_slot_cultures(merge):
            if merge.result not in above.setdefault(culture, []):
                above[culture].append(merge.result)
    switched_into(merges)  # raises on a roster that nests a culture inside itself, which would loop below

    def height(culture: str) -> int:
        return max((1 + height(result) for result in above.get(culture, ())), default=0)

    cultures = switchable_cultures(merges)
    return sorted(cultures, key=lambda c: (height(c), cultures.index(c)))


def fervor_ladder() -> list[tuple[int, list[float], float]]:
    """The fervor copy's ladder, as data: for each band of ten, from the top, its lower bound, the steps tested inside
    it (highest first) and the value its ``else`` sets. A culture's fervor is set to the highest step at or below the
    source's (0.5 apart), so a copy never reads above the culture it copies and loses less than half a point.
    Vanilla's ``set_fervor`` is documented with a literal only (``set_fervor = 3.0``), and an effect that reads a
    named script value as 0 would zero the culture, so every set is a literal (R41)."""
    bands = []
    for low in range(90, -1, -10):
        top = 100.0 if low == 90 else low + 9.5
        steps = []
        v = top
        while v > low:
            steps.append(v)
            v -= 0.5
        bands.append((low, steps, float(low)))
    return bands


def _fervor_literal(value: float) -> str:
    return ("%.1f" % value).rstrip("0").rstrip(".")


def result_can_switch(merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> bool:
    """Some merge lists this merge's result as a part (a ``cm_`` result that is a component, or an absorb result
    such as ``french`` that another merge lists), so it can switch into a wider culture (R33, R36)."""
    return merge.result in switchable_cultures(merges)


def _result_switched(merge: cfg.Merge) -> str:
    """The merge's result has switched into a higher merge's result (R33): the merge does nothing more.

    A call of the generated ``te_cmg_<m>_result_switched``, the one place the rule is written (M6): is_candidate,
    can_start, can_join, join_ready, the start effect, census_wanted, the yearly conversion, dominance, the
    formation hook and the entry's invalid outcome all read it."""
    return "te_cmg_%s_result_switched = yes" % merge.key


def _result_joined_higher(merge: cfg.Merge) -> str:
    """A higher merge has joined this merge's result and not yet switched it (te_cm_in_<r>, R38 I1). The lower merge
    then takes no new part: a late part would make its result unavailable to the higher merge again (R33), and
    once the result switched, the late part would be stranded joined and unswitched."""
    return "has_global_variable = te_cm_in_%s" % merge.result


def _write_result_switched(out: "_Script", merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> None:
    """``te_cmg_<m>_result_switched``, any scope (R33, M6). For a result no other merge can take, ``always = no``:
    nothing ever sets ``te_cm_switched_<r>`` for it, and reading the name anyway logs ``is used but is never set`` at
    every load (13 results, 2026-11-08)."""
    out.line()
    out.line("# Any scope. The %s merge's result has switched into a higher merge's (R33): the merge then joins, converts," % merge.key)
    out.line("# measures and switches nothing more, and is no candidate. Never true for a result no other merge lists.")
    with out.block("te_cmg_%s_result_switched" % merge.key):
        if result_can_switch(merge, merges):
            out.line("has_global_variable = te_cm_switched_%s" % merge.result)
        else:
            out.line("always = no")


def _joinable_elsewhere(merge: cfg.Merge, culture: str, merges: tuple[cfg.Merge, ...]) -> bool:
    """Another merge can join and switch ``culture`` (it is a slot culture there and not that merge's own absorb result)."""
    return any(other is not merge and culture in _joinable_slot_cultures(other) for other in merges)


def core_left_slots(merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> list[cfg.Part]:
    """The core slots another merge can empty (R38 M2): every alternative is a culture some other merge can join and
    switch. A slot with an alternative only this merge can switch is never empty, since that culture switches only
    after joining here; a slot that is only this merge's absorb result is the result-switched test's."""
    slots = []
    for part in merge.core:
        if all(_joinable_elsewhere(merge, c, merges) for c in part.cultures) and not all(
            _is_absorb_result(merge, c) for c in part.cultures
        ):
            slots.append(part)
    return slots


def _write_core_left(out: "_Script", merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> None:
    """``te_cmg_<m>_core_left``, any scope, for a merge with core slots another merge can empty (R38 M2)."""
    key = merge.key
    out.line()
    out.line("# Any scope. Every core slot of the %s merge that another merge can take still has an alternative that has not" % key)
    out.line("# switched there: unswitched, or joined to this merge (and so switched here). Once a higher merge has switched")
    out.line("# a core part, the %s merge can never start: it is no candidate, and a candidate's entry ends." % key)
    with out.block("te_cmg_%s_core_left" % key):
        for part in core_left_slots(merge, merges):
            with out.block("OR"):
                for culture in part.cultures:
                    out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                    if not _is_absorb_result(merge, culture):
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))


def can_carry_on_lines(merge: cfg.Merge, merges: tuple[cfg.Merge, ...], tier: int) -> list[str]:
    """``te_cmg_<m>_can_carry_on``'s body (owner, 2026-12-12): ``is_candidate`` with the state test turned round. The
    rule, the result exists, a core culture or the result is primary, the start tier's technology, the merge complete,
    its result not switched into a wider merge (R36) and Brazil's content check. Not ``core_left`` nor the milestone
    gate: both are about starting, and a complete merge has started. A standing gate is read where a culture joins and
    converts (``join_ready``, the yearly conversion), as for the starter."""
    lines = [_on(merge)]
    if merge.new is not None:
        lines.append(_result_exists(merge))
    lines.append("OR = {")
    lines += ["\tcountry_has_primary_culture = cu:%s" % c for c in _primary_cultures(merge)]
    lines.append("}")
    lines.append(tech_line(merge, tier))
    lines.append("global_var:te_cm_state_%s ?= 2" % merge.key)
    if result_can_switch(merge, merges):
        lines.append("NOT = { %s }" % _result_switched(merge))
    if merge.skip_if_dlc:
        lines.append("NOT = { has_dlc_feature = %s }" % merge.skip_if_dlc)
    return lines


def _part_gate_lines(merge: cfg.Merge, culture: str) -> list[str]:
    """The gates one joined part converts behind, read on its driver (country scope): the hold, ``te_cm_ok_<m>_<c>``
    (R29), an optional part's standard-of-living gate ``te_cm_sol_ok_<m>_<c>`` (R23), and any gate of the part's own."""
    lines = ["var:te_cm_ok_%s_%s ?= 1" % (merge.key, culture)]
    if any(culture in part.cultures for part in merge.optional):
        lines.append("var:te_cm_sol_ok_%s_%s ?= 1" % (merge.key, culture))
    part_gate = _part_of(merge, culture).gate
    if part_gate:
        lines.append("%s = yes" % part_gate.trigger)
    return lines


def _write_carry_on(out: "_Script", merge: cfg.Merge, merges: tuple[cfg.Merge, ...], tier: int) -> None:
    """The triggers of a complete merge carried on by whoever qualifies (owner, 2026-12-12): ``can_carry_on``,
    ``outstanding``, each joinable culture's ``drives``, ``drives_any`` and ``carries_on``."""
    key = merge.key
    joinable = _joinable_slot_cultures(merge)
    out.line()
    out.line("# Country scope. Could this country carry the complete %s merge on (owner, 2026-12-12)? A complete merge belongs to" % key)
    out.line("# no one: any country with the result or a core culture as a primary culture and the merge's technology brings in")
    out.line("# a culture that qualifies in it, at its census (te_cmg_settle). is_candidate with the state test turned round.")
    with out.block("te_cmg_%s_can_carry_on" % key):
        for line in can_carry_on_lines(merge, merges, tier):
            out.line(line)
    out.line()
    out.line("# Any scope. A culture of the %s merge is still to be had: it has neither joined nor switched, is free of" % key)
    out.line("# other merges and has people somewhere. Read by the census only (it walks the world per culture); the entry,")
    out.line("# its rows and the census's own wanted test read the census's record of it, the global te_cm_open_%s." % key)
    if result_can_switch(merge, merges):
        out.line("# None once a higher merge has joined the result (R38 I1): join_ready takes nothing more then.")
    with out.block("te_cmg_%s_outstanding" % key):
        if result_can_switch(merge, merges):
            out.line("NOT = { %s }" % _result_joined_higher(merge))
        with out.block("OR"):
            for culture in joinable:
                with out.block("AND"):
                    out.line("NOT = { global_var:te_cm_joined_%s_%s ?= 1 }" % (key, culture))
                    out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                    out.line("te_cmg_%s_%s_available = yes" % (key, culture))
                    out.line("any_country = { culture_percent_country = { target = cu:%s value > 0 } }" % culture)
    for culture in joinable:
        out.line()
        out.line("# Country scope. This country converts %s in the complete %s merge: the culture joined and has not" % (culture, key))
        out.line("# switched, and the country brought it in after completion (te_cm_brought_%s_%s, set beside the global" % (key, culture))
        out.line("# te_cm_by_%s and inherited by a revolution's winner), or, where nobody did, it is the starter. The global is" % culture)
        out.line("# not compared: it may name a country that is gone, and a read of a deleted one logs every evaluation.")
        with out.block("te_cmg_%s_%s_drives" % (key, culture)):
            out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
            out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
            with out.block("trigger_if"):
                out.line("limit = { has_global_variable = te_cm_by_%s }" % culture)
                out.line("has_variable = te_cm_brought_%s_%s" % (key, culture))
            with out.block("trigger_else"):
                out.line("te_cmg_%s_is_starter = yes" % key)
    for culture in joinable:
        out.line()
        out.line("# Country scope. As the driver of %s in the complete %s merge, this country passes its gates for it this" % (culture, key))
        out.line("# year, as te_cmg_yearly_country reads them. te_cm_part_converts reads it on the driver, for te_cm_release_part's")
        out.line("# count of the years in a row a part has converted nothing (te_cm_idle_<c>, owner 2026-12-12).")
        with out.block("te_cmg_%s_%s_converts" % (key, culture)):
            if standing_gate(merge):
                out.line(_gate_ok(merge))
            for line in _part_gate_lines(merge, culture):
                out.line(line)
    out.line()
    out.line("# Country scope. This country converts a culture in the complete %s merge." % key)
    with out.block("te_cmg_%s_drives_any" % key):
        with out.block("OR"):
            for culture in joinable:
                out.line("te_cmg_%s_%s_drives = yes" % (key, culture))
    out.line()
    out.line("# Country scope. This country carries the complete %s merge on: it converts a culture in it, or it could bring" % key)
    out.line("# one in while one is still to be had (te_cm_open_%s, the census's record). The census measures such a" % key)
    out.line("# country. Not once the result has switched into a wider culture (R36): nothing converts then.")
    with out.block("te_cmg_%s_carries_on" % key):
        out.line("global_var:te_cm_state_%s ?= 2" % key)
        out.line("NOT = { te_cmg_%s_result_switched = yes }" % key)
        with out.block("OR"):
            out.line("te_cmg_%s_drives_any = yes" % key)
            with out.block("AND"):
                out.line("global_var:te_cm_open_%s ?= 1" % key)
                out.line("te_cmg_%s_can_carry_on = yes" % key)
    out.line()
    out.line("# Country scope. The complete %s merge's journal entry has something to say to this country: it converts a" % key)
    out.line("# culture in the merge, or by the last census its sphere holds a fair part (te_cm_late_notice) of one still to be")
    out.line("# had. Without this a finished merge stayed in the journal for good over a culture nobody was near (2026-12-28).")
    with out.block("te_cmg_%s_on_offer" % key):
        out.line("te_cmg_%s_carries_on = yes" % key)
        with out.block("OR"):
            out.line("te_cmg_%s_drives_any = yes" % key)
            for culture in joinable:
                held = "te_cm_held_%s_%s" % (key, culture)
                with out.block("AND"):
                    out.line("NOT = { global_var:te_cm_joined_%s_%s ?= 1 }" % (key, culture))
                    out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                    out.line("has_variable = %s" % held)
                    out.line("var:%s >= te_cm_late_notice" % held)


def _live_culture(culture: str) -> list[str]:
    """A slot culture that has neither switched nor vanished from the world."""
    return [
        "AND = {",
        "\tNOT = { has_global_variable = te_cm_switched_%s }" % culture,
        "\tany_country = { culture_percent_country = { target = cu:%s value > 0 } }" % culture,
        "}",
    ]


def _years_clause(tier: int) -> str:
    """The counter a tier 2, 3 or 4 part must have reached: the 1b years, or the tier-2 years for tiers 3 and 4 (the
    cross-family spec's 50 years)."""
    return "te_cm_years_tier2" if tier == 2 else "te_cm_years_tier3"


def tech_tier(merge: cfg.Merge, tier: int) -> int:
    """The tier whose technology and years a part of ``tier`` takes: its own, or the merge's ``tech_tier`` where that is
    lower (the indigenous merges, cross-family spec section 9.5: tier 4's rules with tier 2's technology and years)."""
    if merge.tech_tier is not None and tier > merge.tech_tier:
        return merge.tech_tier
    return tier


def tech_line(merge: cfg.Merge, tier: int) -> str:
    """``te_cm_tier_tech`` for a part of ``tier``. A tier 4 part that takes a lower tier's technology takes the
    Cross-Family Culture Merges rule with it (``te_cm_tier_tech_<n>_xf``), as tier 4's own trigger does."""
    gate = tech_tier(merge, tier)
    token = "%d_xf" % gate if gate != tier and tier == 4 else "%d" % gate
    return "te_cm_tier_tech = { TIER = %s }" % token


def years_for(merge: cfg.Merge, tier: int) -> str:
    """The years counter a part of ``tier`` must reach in this merge (``tech_tier`` applied)."""
    return _years_clause(tech_tier(merge, tier))


def tech_name(merge: cfg.Merge, tier: int) -> str:
    """The technology a part of ``tier`` needs in this merge (``tech_tier`` applied)."""
    return TIER_TECH[tech_tier(merge, tier)]


def years_so_far_value(key: str, culture: str) -> str:
    """The script value a core slot's start condition shows as the culture's years together so far."""
    return "te_cmg_%s_%s_years_so_far" % (key, culture)


def wait_years_so_far_value(key: str) -> str:
    """The script value a wait's start condition and status row show as the years the merge has waited."""
    return "te_cmg_%s_wait_years_so_far" % key


def counted_cultures(merge: cfg.Merge, tiers: dict[str, int]) -> list[str]:
    """The core cultures whose route counts years together (tiers 1b and 2), in slot order: the ones
    ``_slot_routes`` gives a ``years_met`` clause, so a value over their counters names nothing new."""
    return [c for part in merge.core for c in part.cultures if tiers[c] > 1]


# A figure read off this country, in a start condition or a status row (both render with the entry as ROOT).
COUNTRY_SV = "[ROOT.GetCountry.MakeScope.ScriptValue('{}')|{}]"


def _years_so_far_text(key: str, cultures: list[str], tiers: dict[str, int], sv: str) -> str:
    """A core slot's count so far, after its condition: ``Years so far: 12 of 30.``, or one figure for
    each alternative (``$yankee$ 12 of 30, $cm_american$ 0 of 30``), each with its own counter. ``sv``
    reads the constants, as the text around it does."""

    def figure(culture: str) -> str:
        return "%s of %s" % (COUNTRY_SV.format(years_so_far_value(key, culture), "0"), sv.format(_years_clause(tiers[culture]), "0"))

    if len(cultures) == 1:
        shown = figure(cultures[0])
    else:
        shown = ", ".join("$%s$ %s" % (c, figure(c)) for c in cultures)
    return "Years so far: %s. Each yearly census that finds them held and accepted adds one." % shown


def _wait_so_far_text(key: str, sv: str) -> str:
    """The years a merge has waited on a vanilla entry, out of the most it waits; ``sv`` reads the cap."""
    return "Years waited so far: %s of %s." % (
        COUNTRY_SV.format(wait_years_so_far_value(key), "0"), sv.format("te_cm_wait_cap_years", "0"))


def _slot_routes(merge: cfg.Merge, part: cfg.Part, tiers: dict[str, int]) -> list[list[str]]:
    """The ways one core slot is met, each a list of clauses all of which must hold.

    An alternative is met when it passes its gates now (and, in tier 1b or tier 2, has its years
    together, and, when its tier is not the one the merge starts at, the technology of its own
    tier: ``is_candidate`` asks only for the start tier's, and ``can_join`` for the part's own),
    or when it joined this merge and has switched. ``core_ok``, ``can_start`` and the status
    line all read the same routes.
    """
    key = merge.key
    start = max(tiers[p.cultures[0]] for p in merge.core)
    routes = []
    for c in part.cultures:
        route = ["te_cmg_%s_%s_measured = yes" % (key, c)]
        if tiers[c] != start:
            route.append("te_cm_tier_tech = { TIER = %d }" % tiers[c])
        if tiers[c] > 1:
            route.append("te_cmg_%s_%s_years_met = yes" % (key, c))
        routes.append(route)
        if not _is_absorb_result(merge, c):
            routes.append(["te_cmg_%s_%s_switched_in = yes" % (key, c)])
    return routes


def _write_routes(out: "_Script", routes: list[list[str]]) -> None:
    if len(routes) == 1:
        for clause in routes[0]:
            out.line(clause)
        return
    with out.block("OR"):
        for route in routes:
            if len(route) == 1:
                out.line(route[0])
            else:
                with out.block("AND"):
                    for clause in route:
                        out.line(clause)


def core_waits(merge: cfg.Merge) -> list[cfg.Part]:
    """The core parts that wait on a vanilla journal entry, one per distinct set of entries.

    Two parts that wait on the same entry (German's North and South, both on the unification idea)
    share a start condition, a status row and a tooltip, named for the first of them, so the entry
    lists the wait once.
    """
    waits: list[cfg.Part] = []
    for part in merge.core:
        if part.wait_for and all(set(w.wait_for) != set(part.wait_for) for w in waits):
            waits.append(part)
    return waits


def _wait_cap_reached(out: "_Script", key: str) -> None:
    """The merge's wait years have reached te_cm_wait_cap_years (false while the counter is unset)."""
    counter = "te_cm_wait_years_%s" % key
    with out.block("AND"):
        out.line("has_variable = %s" % counter)
        out.line("trigger_if = { limit = { has_variable = %s } var:%s >= te_cm_wait_cap_years }" % (counter, counter))


def _wait_entry_open(out: "_Script", entries: tuple[str, ...]) -> None:
    """A vanilla entry the part waits on is open in any country (R37).

    Not only the candidate's: a switch turns the part's pops into the result in every country, and
    the entry's fervor or share reads, in every country that holds it, break with them. ``any_country``
    takes no ``limit``, so the entries sit in one ``OR`` inside it.
    """
    with out.block("any_country"):
        if len(entries) == 1:
            out.line("has_journal_entry = %s" % entries[0])
            return
        with out.block("OR"):
            for entry in entries:
                out.line("has_journal_entry = %s" % entry)


def _gate_ok(merge: cfg.Merge) -> str:
    """The merge's own precondition holds (cfg.Gate): a call of the generated ``te_cmg_<m>_gate_ok``."""
    return "te_cmg_%s_gate_ok = yes" % merge.key


def gate_latch(merge: cfg.Merge) -> str:
    """The country variable that keeps a milestone gate met once it was: the census and the start set it."""
    return "te_cm_gate_met_%s" % merge.key


def standing_gate(merge: cfg.Merge) -> bool:
    """The merge has a gate that is read for as long as it runs (slavery, schooling, independence)."""
    return merge.gate is not None and not merge.gate.milestone


def milestone_gate(merge: cfg.Merge) -> bool:
    """The merge has a gate that, once met, stays met (a formation, the Meiji restoration)."""
    return merge.gate is not None and merge.gate.milestone


def takes_late_part(merge: cfg.Merge) -> bool:
    """A part can still join after the merge is complete: it has an optional culture, or a core slot that more than
    one culture can fill (Anglophone's Yankee or American). Every other core part joins at the start, since one still
    waiting on a vanilla entry holds the start back, so a merge with neither has nothing left to join (#1806)."""
    return bool(merge.optional) or any(len(part.cultures) > 1 for part in merge.core)


def _sentence(clause: str) -> str:
    """A gate's clause as a condition line: capitalized, with a full stop."""
    return clause[0].upper() + clause[1:] + "."


def _write_gate_ok(out: "_Script", merge: cfg.Merge) -> None:
    """``te_cmg_<m>_gate_ok``, country scope, for a merge with a gate. A milestone is met for good once the census or the
    start has latched it; a standing one is its trigger alone."""
    gate = merge.gate
    out.line()
    if gate.milestone:
        out.line("# Country scope. The %s merge's own precondition, a milestone (%s): met now, or latched in %s" % (merge.key, gate.trigger, gate_latch(merge)))
        out.line("# by a census or the start while it was, so a later formation or a civil war's winner keeps it. Read only to start.")
        with out.block("te_cmg_%s_gate_ok" % merge.key):
            with out.block("OR"):
                out.line("has_variable = %s" % gate_latch(merge))
                out.line("%s = yes" % gate.trigger)
    else:
        out.line("# Country scope. The %s merge's own precondition, a standing one (%s): read to start and, on the starter," % (merge.key, gate.trigger))
        out.line("# for as long as the merge runs. While it fails, no culture joins and none converts, complete or not.")
        with out.block("te_cmg_%s_gate_ok" % merge.key):
            out.line("%s = yes" % gate.trigger)


def _result_exists(merge: cfg.Merge) -> str:
    """A new result culture is there to merge into. The engine makes a culture's object when a game starts, so a game
    begun before the culture was added has none: ``cu:<result>`` is empty there, and starting the merge would add that
    empty culture as a primary culture and convert pops into it (a 1883 save from before #1509, 2026-11-08: every
    vanilla trigger that walks a primary culture logged ``Culture (-1)``, about 8,700 lines in two hours). Such a game
    never starts the merge. Vanilla guards a culture the same way (``exists = cu:venezuelan``, 00_major_formables.txt)."""
    return "exists = cu:%s" % merge.result


def _write_start_items(out: "_Script", merge: cfg.Merge, tier: int, tiers: dict[str, int], merges: tuple[cfg.Merge, ...]) -> None:
    """The conditions that let a country start the merge, except its waits, each in its own
    custom_tooltip so the button lists the one that fails. They restate every condition of ``is_candidate``
    (the rule, which the button and the entry gate on their own, apart), so a country that is no candidate
    cannot start: the merge being idle, a core culture primary, the technology, the merge's result not
    switched into a wider culture (R36: pressing the button would start a merge whose result has gone) and
    the skipped DLC absent. Then the merge's own gate (cfg.Gate), ``core_ok``'s slots (the same routes), the
    standard-of-living gate and the component merges. ``test_culture_merge_switch`` pins that none of ``is_candidate``'s conditions is missing."""
    key = merge.key
    if merge.new is not None:
        # The result culture exists (is_candidate's first test), out of the button's reasons: it fails only in a game
        # started before the culture was added.
        with out.block("hidden_trigger"):
            out.line(_result_exists(merge))
    with out.block("custom_tooltip"):
        out.line("text = te_cm_tt_idle")
        out.line(_state_idle(key))
    if result_can_switch(merge, merges):
        with out.block("custom_tooltip"):
            out.line("text = te_cm_tt_result_not_merged_on")
            out.line("NOT = { %s }" % _result_switched(merge))
    if merge.skip_if_dlc:
        with out.block("custom_tooltip"):
            out.line("text = te_cm_tt_dlc_off_%s" % merge.skip_if_dlc)
            out.line("NOT = { has_dlc_feature = %s }" % merge.skip_if_dlc)
    with out.block("custom_tooltip"):
        out.line("text = te_cmg_%s_primary_tt" % key)
        with out.block("OR"):
            for culture in _primary_cultures(merge):
                out.line("country_has_primary_culture = cu:%s" % culture)
    if tier != CANDIDATE_TIER:
        # is_candidate's technology, Pan-nationalism, restated out of the list: the start tier's own line below is what
        # a player waits on, and the button must not pass for a country that is no candidate.
        out.line("hidden_trigger = { te_cm_tier_tech = { TIER = %d } }" % CANDIDATE_TIER)
    with out.block("custom_tooltip"):
        out.line("text = te_cm_tt_tech_%d" % tech_tier(merge, tier))
        out.line(tech_line(merge, tier))
    if merge.gate:
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_gate_tt" % key)
            out.line(_gate_ok(merge))
    for index, part in enumerate(merge.core, start=1):
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_core_%d_tt" % (key, index))
            _write_routes(out, _slot_routes(merge, part, tiers))
    # An inactive entry's page lists these lines and no status row (2026-11-09), so the gap line itself names the two
    # ends and the gap once the census has kept them; reading them unset would log on every redraw, hence the guard.
    # The pair tests one gate either way (a trigger_if whose limit fails passes, so the trigger_else must follow it).
    with out.block("trigger_if"):
        out.line("limit = { has_variable = te_cm_sol_gap_%s }" % key)
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_sol_tt" % key)
            out.line("var:te_cm_sol_ok_%s ?= 1" % key)
    with out.block("trigger_else"):
        with out.block("custom_tooltip"):
            out.line("text = te_cm_tt_sol")
            out.line("var:te_cm_sol_ok_%s ?= 1" % key)
    for component in merge.components:
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_comp_%s_tt" % (key, component))
            out.line("global_var:te_cm_state_%s ?= 2" % component)


def pillar_cultures(merge: cfg.Merge, vanilla: dict, merges: tuple[cfg.Merge, ...]) -> list[list[str]]:
    """For each pillar of a threshold merge, in order, the parts that belong to it (``cfg.pillars_of``)."""
    return [[c for c in _joinable_slot_cultures(merge) if pillar in cfg.pillars_of(c, vanilla, merges)]
            for pillar in merge.threshold.pillars]


def share_var(key: str) -> str:
    """The share of a threshold merge's roster homeland population its qualifying cultures hold, set by the census."""
    return "te_cm_th_share_%s" % key


def pillar_var(key: str, index: int) -> str:
    """The share of one pillar's homeland population its qualifying cultures hold (index from 1)."""
    return "te_cm_th_p%d_%s" % (index, key)


def run_share_var(key: str) -> str:
    """A running threshold merge's share of the roster homeland population held by cultures that joined and are held
    or switched: the whole-merge stall reads it."""
    return "te_cm_th_rshare_%s" % key


def run_pillar_var(key: str, index: int) -> str:
    return "te_cm_th_rp%d_%s" % (index, key)


def _at_least(var: str, bar: str) -> str:
    """A country variable at or over a named value, false while it is unset."""
    return "trigger_if = { limit = { has_variable = %s } var:%s >= %s }" % (var, var, bar)


def threshold_met_lines(merge: cfg.Merge) -> list[list[str]]:
    """The threshold's start conditions, each a list of clauses: the share, then each pillar."""
    key = merge.key
    rows = [["has_variable = %s" % share_var(key), _at_least(share_var(key), "te_cm_th_start_share")]]
    for index in range(1, len(merge.threshold.pillars) + 1):
        rows.append(["has_variable = %s" % pillar_var(key, index), _at_least(pillar_var(key, index), merge.threshold.pillar_share)])
    return rows


def _write_threshold_start_items(out: "_Script", merge: cfg.Merge, tier: int, merges: tuple[cfg.Merge, ...]) -> None:
    """A threshold merge's start conditions (cross-family spec section 7), each its own custom_tooltip: is_candidate's
    (the merge idle, its result not switched, the skipped DLC absent, a roster culture or the result primary, a sphere
    large enough, Pan-nationalism, then the merge's technology), its own gate, then the share of the roster's homeland
    population that qualifies and each pillar."""
    key = merge.key
    with out.block("hidden_trigger"):
        out.line(_result_exists(merge))
    with out.block("custom_tooltip"):
        out.line("text = te_cm_tt_idle")
        out.line(_state_idle(key))
    if result_can_switch(merge, merges):
        with out.block("custom_tooltip"):
            out.line("text = te_cm_tt_result_not_merged_on")
            out.line("NOT = { %s }" % _result_switched(merge))
    if merge.skip_if_dlc:
        with out.block("custom_tooltip"):
            out.line("text = te_cm_tt_dlc_off_%s" % merge.skip_if_dlc)
            out.line("NOT = { has_dlc_feature = %s }" % merge.skip_if_dlc)
    with out.block("custom_tooltip"):
        out.line("text = te_cmg_%s_primary_tt" % key)
        with out.block("OR"):
            for culture in _primary_cultures(merge):
                out.line("country_has_primary_culture = cu:%s" % culture)
    with out.block("custom_tooltip"):
        out.line("text = te_cmg_%s_reach_tt" % key)
        out.line("var:te_cm_reach_%s ?= 1" % key)
    if tier != CANDIDATE_TIER:
        out.line("hidden_trigger = { te_cm_tier_tech = { TIER = %d } }" % CANDIDATE_TIER)
    with out.block("custom_tooltip"):
        out.line("text = te_cm_tt_tech_%d" % tech_tier(merge, tier))
        out.line(tech_line(merge, tier))
    if merge.gate:
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_gate_tt" % key)
            out.line(_gate_ok(merge))
    names = ["share"] + ["pillar_%d" % i for i in range(1, len(merge.threshold.pillars) + 1)]
    for name, clauses in zip(names, threshold_met_lines(merge)):
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_%s_tt" % (key, name))
            for clause in clauses:
                out.line(clause)


def _write_wait_items(out: "_Script", merge: cfg.Merge) -> None:
    """One custom_tooltip per wait: its vanilla entries are closed in every country, or the
    merge has waited long enough."""
    key = merge.key
    for part in core_waits(merge):
        with out.block("custom_tooltip"):
            out.line("text = te_cmg_%s_wait_%s_tt" % (key, part.cultures[0]))
            with out.block("OR"):
                with out.block("NOT"):
                    _wait_entry_open(out, part.wait_for)
                _wait_cap_reached(out, key)


def render_triggers(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None,
                    holds: dict[str, ledger.Holds] | None = None) -> str:
    """The per-merge scripted triggers.

    Per merge: ``result_switched``, ``core_left`` (where another merge can take a core part),
    ``is_candidate``, ``core_ok``, ``census_wanted``, ``is_starter``,
    ``has_other_starter``, ``can_start`` (and ``start_basics`` where a core part waits on a
    vanilla entry). Per slot culture: ``available``, ``measured`` (passing its gates now and
    not switched), ``years_met`` (tiers 2 and 3), ``switched_in`` (joined to this merge and
    switched: met for good), ``can_join`` and, where its part waits on a vanilla entry,
    ``waiting``. ``holds`` is the ledger's hold per switchable culture (the real roster's by default; none for a test
    roster).
    """
    if holds is None:
        holds = ledger.part_holds() if merges is None else {}
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    for merge in merges:
        key = merge.key
        tier = start_tier(merge, vanilla, merges)
        optional = {c for part in merge.optional for c in part.cultures}
        tiers = {c: cfg.derive_tier(merge, c, vanilla, merges) for c in slot_cultures(merge)}
        core_left = bool(core_left_slots(merge, merges))
        out.line()
        out.line("# ---- %s (%s) ----" % (key, ", ".join("/".join(p.cultures) for p in merge.core)))
        _write_result_switched(out, merge, merges)
        if core_left:
            _write_core_left(out, merge, merges)
        if merge.gate:
            _write_gate_ok(out, merge)
        out.line()
        out.line("# Country scope. Is this country a candidate for the %s merge (its entry shows, its census runs)? The" % key)
        out.line("# system is on, a core culture is primary, Pan-nationalism is known (every tier: the years together count from")
        out.line("# it, cross-family spec section 5; the start tier's own technology is in can_start), the merge is not complete")
        out.line("# and, where its result is a part of another merge, that result has not switched into it (R33: then the merge")
        out.line("# does nothing more). Where another merge can take a core part, that part has not switched there")
        out.line("# (te_cmg_<m>_core_left, R38).")
        if is_threshold(merge):
            out.line("# A threshold merge (cross-family spec section 7): only a country whose sphere's population is at least")
            out.line("# te_cm_th_reach_share of the roster's homeland population could ever start it, so only such a country is a")
            out.line("# candidate (te_cm_reach_%s, set each year by te_cm_th_reach for every country that may reach it)." % key)
        with out.block("te_cmg_%s_%s" % (key, "may_reach" if is_threshold(merge) else "is_candidate")):
            out.line(_on(merge))
            if merge.new is not None:
                out.line(_result_exists(merge))
            with out.block("OR"):
                for culture in _primary_cultures(merge):
                    out.line("country_has_primary_culture = cu:%s" % culture)
            out.line("te_cm_tier_tech = { TIER = %d }" % CANDIDATE_TIER)
            out.line("NOT = { global_var:te_cm_state_%s ?= 2 }" % key)
            if result_can_switch(merge, merges):
                out.line("NOT = { %s }" % _result_switched(merge))
            if core_left:
                out.line("te_cmg_%s_core_left = yes" % key)
            if merge.skip_if_dlc:
                out.line("NOT = { has_dlc_feature = %s }" % merge.skip_if_dlc)
        if is_threshold(merge):
            out.line()
            out.line("# Country scope. A candidate for the %s merge: it may reach it, and its sphere is large enough (the" % key)
            out.line("# census's te_cm_reach_%s)." % key)
            with out.block("te_cmg_%s_is_candidate" % key):
                out.line("te_cmg_%s_may_reach = yes" % key)
                out.line("var:te_cm_reach_%s ?= 1" % key)
        else:
            out.line()
            out.line("# Country scope. Every core slot is met: an alternative that passes its gates now (and, in tier 1b or")
            out.line("# tier 2, has its years together), or one that joined this merge and has switched.")
            with out.block("te_cmg_%s_core_ok" % key):
                for part in merge.core:
                    _write_routes(out, _slot_routes(merge, part, tiers))
        for culture in slot_cultures(merge):
            ctier = tiers[culture]
            out.line()
            out.line("# Any scope. %s is free for the %s merge." % (culture, key))
            with out.block("te_cmg_%s_%s_available" % (key, culture)):
                clauses = _available_clauses(merge, culture, merges)
                for clause in clauses or ["always = yes"]:
                    out.line(clause)
            out.line()
            out.line("# Country scope. %s passes its gates for the %s merge now: held and accepted, free for it," % (culture, key))
            out.line("# and not yet switched (a switched part has no pops left to measure).")
            with out.block("te_cmg_%s_%s_measured" % (key, culture)):
                out.line("var:te_cm_ok_%s_%s ?= 1" % (key, culture))
                out.line("te_cmg_%s_%s_available = yes" % (key, culture))
                out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
            if ctier > 1:
                years = "te_cm_years_%s_%s" % (key, culture)
                out.line()
                out.line("# Country scope. %s (tier %s) has spent the years together its tier asks for." % (culture, TIER_LABEL[ctier]))
                with out.block("te_cmg_%s_%s_years_met" % (key, culture)):
                    out.line("has_variable = %s" % years)
                    out.line("trigger_if = { limit = { has_variable = %s } var:%s >= %s }" % (years, years, years_for(merge, ctier)))
            if not _is_absorb_result(merge, culture):
                out.line()
                out.line("# Country scope. %s joined the %s merge and has switched into its result." % (culture, key))
                with out.block("te_cmg_%s_%s_switched_in" % (key, culture)):
                    out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                    out.line("has_global_variable = te_cm_switched_%s" % culture)
            out.line()
            out.line("# Country scope. %s (tier %s) passes its gates and can join the %s merge now: it has not switched" % (culture, TIER_LABEL[ctier], key))
            if result_can_switch(merge, merges):
                out.line("# (R32), the merge's own result has not (R33) and no higher merge has joined that result (R38), and the rest")
                out.line("# of its gates hold.")
            else:
                out.line("# (R32), the merge's own result has not (R33), and the rest of its gates hold.")
            with out.block("te_cmg_%s_%s_can_join" % (key, culture)):
                out.line("var:te_cm_ok_%s_%s ?= 1" % (key, culture))
                out.line("te_cmg_%s_%s_available = yes" % (key, culture))
                out.line("NOT = { global_var:te_cm_joined_%s_%s ?= 1 }" % (key, culture))
                out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                out.line("NOT = { %s }" % _result_switched(merge))
                if result_can_switch(merge, merges):
                    out.line("NOT = { %s }" % _result_joined_higher(merge))
                out.line(tech_line(merge, ctier))
                if ctier > 1:
                    out.line("te_cmg_%s_%s_years_met = yes" % (key, culture))
                if culture in optional:
                    out.line("var:te_cm_sol_ok_%s_%s ?= 1" % (key, culture))
                part_gate = _part_of(merge, culture).gate
                if part_gate:
                    out.line("%s = yes" % part_gate.trigger)
            if is_threshold(merge):
                out.line()
                out.line("# Country scope. %s qualifies for the %s merge, for its threshold and pillars: held, accepted, free" % (culture, key))
                out.line("# for it, unswitched, its years together and its standard of living close enough to the reference.")
                with out.block("te_cmg_%s_%s_qualifies" % (key, culture)):
                    out.line("te_cmg_%s_%s_measured = yes" % (key, culture))
                    if ctier > 1:
                        out.line("te_cmg_%s_%s_years_met = yes" % (key, culture))
                    out.line("var:te_cm_sol_ok_%s_%s ?= 1" % (key, culture))
            wait_for = _part_of(merge, culture).wait_for
            if wait_for and not _is_absorb_result(merge, culture):
                out.line()
                # Only a core part's wait counts years: elsewhere the counter is never set, and a read of it logs.
                capped = bool(core_waits(merge))
                if capped:
                    out.line("# Country scope. %s waits on a vanilla journal entry that some country holds (%s, R37) and the merge" % (culture, ", ".join(wait_for)))
                    out.line("# has not yet waited te_cm_wait_cap_years: it doesn't join, and a core part doesn't let the merge start.")
                else:
                    out.line("# Country scope. %s waits on a vanilla journal entry that some country holds (%s, R37): it doesn't join." % (culture, ", ".join(wait_for)))
                with out.block("te_cmg_%s_%s_waiting" % (key, culture)):
                    _wait_entry_open(out, wait_for)
                    if capped:
                        with out.block("NOT"):
                            _wait_cap_reached(out, key)
        out.line()
        out.line("# Any scope. Is the yearly census of the %s merge worth running? An idle merge with a" % key)
        out.line("# candidate; a running one whose starter is alive and which still has a part that has neither")
        out.line("# switched nor left the world; or a complete one (owner, 2026-12-12: it belongs to no one) with a culture")
        out.line("# still converting, or one still to be had and a country that could bring it in. An absorb merge's")
        out.line("# result never switches, so it doesn't count. Not once the merge's own result has switched into a")
        out.line("# higher merge's (R33): nothing more is joined or measured.")
        with out.block("te_cmg_%s_census_wanted" % key):
            with out.block("OR"):
                with out.block("AND"):
                    out.line(_state_idle(key))
                    out.line("any_country = { te_cmg_%s_%s = yes }" % (key, "may_reach" if is_threshold(merge) else "is_candidate"))
                with out.block("AND"):
                    out.line("global_var:te_cm_state_%s ?= 2" % key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                    with out.block("OR"):
                        for culture in slot_cultures(merge):
                            if _is_absorb_result(merge, culture):
                                continue
                            with out.block("AND"):
                                out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                                out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                        # te_cmg_census_all has just recorded te_cmg_<m>_outstanding in te_cm_open_<m>; every read of
                        # this trigger is in that effect, after the record.
                        with out.block("AND"):
                            out.line("global_var:te_cm_open_%s ?= 1" % key)
                            out.line("any_country = { te_cmg_%s_can_carry_on = yes }" % key)
                with out.block("AND"):
                    out.line("global_var:te_cm_state_%s ?= 1" % key)
                    out.line("exists = global_var:te_cm_starter_%s" % key)
                    with out.block("trigger_if"):
                        out.line("limit = { exists = global_var:te_cm_starter_%s }" % key)
                        out.line("global_var:te_cm_starter_%s = { is_country_alive = yes }" % key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                    with out.block("OR"):
                        for culture in slot_cultures(merge):
                            if _is_absorb_result(merge, culture):
                                continue
                            for line in _live_culture(culture):
                                out.line(line)
        out.line()
        out.line("# Any scope. The %s merge's starter is missing, or is no longer a living country. Each read of the" % key)
        out.line("# starter sits in a trigger_if behind its exists: the entry's tooltip lists every child of an AND, so a")
        out.line("# guard beside the read stops nothing there (2026-11-08). A trigger_if passes when its limit fails.")
        with out.block("te_cmg_%s_starter_gone" % key):
            with out.block("trigger_if"):
                out.line("limit = { exists = global_var:te_cm_starter_%s }" % key)
                out.line("global_var:te_cm_starter_%s = { is_country_alive = no }" % key)
        out.line()
        out.line("# Country scope. This country started the %s merge, which is running or complete: it is the global starter," % key)
        out.line("# or it carries te_cm_started_%s (set by te_cm_start_merge, inherited by a civil war's winner, which" % key)
        out.line("# continues the nation) while the global starter is missing or dead.")
        with out.block("te_cmg_%s_is_starter" % key):
            for line in _state_running_or_complete(key):
                out.line(line)
            with out.block("OR"):
                with out.block("AND"):
                    out.line("exists = global_var:te_cm_starter_%s" % key)
                    with out.block("trigger_if"):
                        out.line("limit = { exists = global_var:te_cm_starter_%s }" % key)
                        out.line("this = global_var:te_cm_starter_%s" % key)
                with out.block("AND"):
                    out.line("has_variable = te_cm_started_%s" % key)
                    out.line("te_cmg_%s_starter_gone = yes" % key)
        out.line()
        out.line("# Country scope. The %s merge is running or complete under another living country: this one is not its" % key)
        out.line("# global starter and carries no te_cm_started_%s." % key)
        with out.block("te_cmg_%s_has_other_starter" % key):
            for line in _state_running_or_complete(key):
                out.line(line)
            out.line("exists = global_var:te_cm_starter_%s" % key)
            with out.block("trigger_if"):
                out.line("limit = { exists = global_var:te_cm_starter_%s }" % key)
                out.line("global_var:te_cm_starter_%s = { is_country_alive = yes }" % key)
                out.line("NOT = { this = global_var:te_cm_starter_%s }" % key)
            out.line("NOT = { has_variable = te_cm_started_%s }" % key)
        _write_carry_on(out, merge, merges, tier)
        out.line()
        out.line("# Any scope. No part of the %s merge that joined is still unswitched: a part that joins late, after the" % key)
        out.line("# core has switched and the merge is complete, keeps the merge from concluding until it has switched too.")
        with out.block("te_cmg_%s_all_switched" % key):
            with out.block("NOR"):
                for culture in _joinable_slot_cultures(merge):
                    with out.block("AND"):
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                        out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
        out.line()
        out.line("# Any scope. The %s merge's core is switched: no core part that joined is left unswitched, and at least one" % key)
        out.line("# has switched. The second clause keeps an optional part that switches first from completing a merge whose core")
        out.line("# has not begun. te_cm_switch_part sets the merge's state to 2 on this.")
        if is_threshold(merge):
            out.line("# A threshold merge has no core: its founders (te_cm_founder_%s_<c>, every culture that joined at the" % key)
            out.line("# start) stand for it, so here no founder that joined is left unswitched, and at least one has switched.")
        with out.block("te_cmg_%s_core_switched" % key):
            joinable_core = [c for c in _core_cultures(merge) if not _is_absorb_result(merge, c)]
            if is_threshold(merge):
                joinable_core = _joinable_slot_cultures(merge)
            with out.block("OR"):
                for culture in joinable_core:
                    with out.block("AND"):
                        if is_threshold(merge):
                            out.line("has_global_variable = te_cm_founder_%s_%s" % (key, culture))
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                        out.line("has_global_variable = te_cm_switched_%s" % culture)
            with out.block("NOR"):
                for culture in joinable_core:
                    with out.block("AND"):
                        if is_threshold(merge):
                            out.line("has_global_variable = te_cm_founder_%s_%s" % (key, culture))
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                        out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
        _write_involves(out, merge)
        waits = core_waits(merge)
        out.line()
        if waits:
            out.line("# Country scope. Everything the %s merge needs to start except its waits on vanilla entries" % key)
            out.line("# (each condition its own custom_tooltip). The census adds a wait year while this holds and an entry is open.")
            with out.block("te_cmg_%s_start_basics" % key):
                _write_start_items(out, merge, tier, tiers, merges)
            out.line()
        out.line("# Country scope. Can this country start the %s merge now? The merge is idle, a core culture is" % key)
        out.line("# primary, the technology is known, every core slot is met, the standard-of-living gap is closed, the" )
        out.line("# component merges are complete and no vanilla entry on a core part is still open in any country (or the wait ran its course)." )
        out.line("# Each condition sits in its own custom_tooltip, which the button and the entry show as a reason.")
        with out.block("te_cmg_%s_can_start" % key):
            if waits:
                out.line("te_cmg_%s_start_basics = yes" % key)
            elif is_threshold(merge):
                _write_threshold_start_items(out, merge, tier, merges)
            else:
                _write_start_items(out, merge, tier, tiers, merges)
            _write_wait_items(out, merge)
    cultures = switchable_cultures(merges)
    out.line()
    out.line("# ---- Switched parts ----")
    out.line()
    out.line("# Culture scope. This culture is one of the %d that can switch into a merge's result, and it has." % len(cultures))
    out.line("# A test for the flavor patches of spec 7 (party names, formable names ...); nothing reads it yet.")
    with out.block("te_cmg_is_switched_part"):
        with out.block("OR"):
            for culture in cultures:
                with out.block("AND"):
                    out.line("has_global_variable = te_cm_switched_%s" % culture)
                    out.line("this = cu:%s" % culture)
    out.line()
    out.line("# Culture scope; ROOT = the state, as in te_homeland_removal_candidate. Dynamic Homeland Progress leaves this")
    out.line("# culture's homeland in ROOT alone: it is a part that has switched, and the culture it switched into is")
    out.line("# a homeland of the state too (owner, 2026-11-07). The part's homeland follows its successor's: once that is removed")
    out.line("# (te_cmg_remove_switched_part_homelands) the part's goes with it. Not behind the rule: it is about map state.")
    out.line("# has_global_variable comes first in every clause, so a game with nothing switched prunes all %d at once." % len(cultures))
    with out.block("te_cmg_switched_part_kept"):
        with out.block("OR"):
            for culture in cultures:
                with out.block("AND"):
                    out.line("has_global_variable = te_cm_switched_%s" % culture)
                    out.line("this = cu:%s" % culture)
                    out.line("ROOT.state_region = { is_homeland = global_var:te_cm_switched_%s }" % culture)
    _write_dead_primary_triggers(out, merges, holds)
    return out.text()


def involving_cultures(merge: cfg.Merge) -> list[str]:
    """The cultures that make a country one the merge reaches when one is a primary culture there: every slot culture,
    core and optional, every alternative of a slot, and the result. No culture further down a chain: a lower merge's
    part reaches a higher merge through the lower result, which its switch makes a primary culture and a homeland
    wherever the part was one (te_cm_monthly_switched_culture, te_cm_switch_part)."""
    cultures = slot_cultures(merge)
    return cultures if merge.result in cultures else cultures + [merge.result]


def _write_involves(out: "_Script", merge: cfg.Merge) -> None:
    """``te_cmg_<m>_involves``, country scope: the notices' test of whether the merge reaches this country."""
    key = merge.key
    out.line()
    out.line("# Country scope. Does the %s merge reach this country? One of its primary cultures is a culture of the merge (a" % key)
    out.line("# core or optional culture, any alternative of a slot, or the result), or it owns a state that is a homeland of a")
    out.line("# core or optional culture. The notices send such a country an event and any other a feed notice (te_cm_tell_start,")
    out.line("# the tell in te_cmg_dominance_all). Read only when the merge starts, a culture switches or the merge completes, for")
    out.line("# human countries.")
    with out.block("te_cmg_%s_involves" % key):
        with out.block("OR"):
            for culture in involving_cultures(merge):
                out.line("country_has_primary_culture = cu:%s" % culture)
            with out.block("any_scope_state"):
                with out.block("state_region"):
                    with out.block("OR"):
                        for culture in slot_cultures(merge):
                            out.line("is_homeland = cu:%s" % culture)


def _write_dead_primary_triggers(out: "_Script", merges: tuple[cfg.Merge, ...], holds: dict[str, ledger.Holds]) -> None:
    """``te_cmg_<m>_untouched`` per merge that makes a culture, and ``te_cmg_part_held_<c>`` per culture that can
    switch (owner, 2026-11-09: a switched part leaves the primary cultures once nothing is tied to it)."""
    out.line()
    out.line("# ---- Dead primary cultures ----")
    for merge in merges:
        if merge.new is None:
            continue
        key = merge.key
        out.line()
        out.line("# Any scope. The %s merge never began: it is idle and no part has joined it (a merge returned to idle" % key)
        out.line("# keeps its joined parts). Its result then has no people, and no country should have it as a primary culture:")
        out.line("# a formable's definition lists it (zz_te_culture_merge_definitions.txt), and forming adds every culture listed.")
        with out.block("te_cmg_%s_untouched" % key):
            with out.block("NOR"):
                out.line("global_var:te_cm_state_%s ?= 1" % key)
                out.line("global_var:te_cm_state_%s ?= 2" % key)
                for culture in _joinable_slot_cultures(merge):
                    out.line("has_global_variable = te_cm_joined_%s_%s" % (key, culture))
    out.line()
    out.line("# Any scope, one per culture that can switch. Is anything still tied to this culture being a primary culture? While")
    out.line("# it is, te_cm_monthly_switched_culture leaves the switched culture among a country's primary cultures. From the")
    out.line("# ledger of vanilla's reads (scripts/generators/culture_merge_primary_ledger.py): a vanilla journal entry that")
    out.line("# tests the culture and that some country has running holds it whenever (one only on offer does not, but for the")
    out.line("# ledger's ON_OFFER_HOLDS); until %s, vanilla's end date" % ledger.WINDOW_END)
    out.line("# so do the reads the owner ruled to keep (historical characters, decisions, laws, Siberian exile; \"none should")
    out.line("# hold past 1936\") and, by the designer's extension of that date, a formable that needs the culture and does not")
    out.line("# exist. Any country, not this one: an entry also tests its targets' and its overlord's cultures.")
    for culture in switchable_cultures(merges):
        hold = holds.get(culture, ledger.Holds())
        out.line()
        with out.block("te_cmg_part_held_%s" % culture):
            if not hold.any:
                out.line("always = no")
                continue
            with out.block("OR"):
                if hold.cases:
                    out.line("game_date < %s # %s" % (ledger.WINDOW_END, ", ".join(hold.cases)))
                elif hold.unformed or hold.on_offer or hold.conditional:
                    with out.block("AND"):
                        out.line("game_date < %s" % ledger.WINDOW_END)
                        with out.block("OR"):
                            for case in hold.conditional:
                                out.line("%s # %s" % (ledger.CASES[case].condition, case))
                            for tag in hold.unformed:
                                out.line("NOT = { exists = c:%s }" % tag)
                            if hold.on_offer:
                                with out.block("any_country"):
                                    with out.block("OR"):
                                        for entry in hold.on_offer:
                                            out.line("has_inactive_journal_entry = %s" % entry)
                if hold.entries:
                    with out.block("any_country"):
                        with out.block("OR"):
                            for entry in hold.entries:
                                out.line("has_journal_entry = %s" % entry)


# The merges' shared effects (2026-11-30: the game stops loading once vanilla and the mods define about 8,190 scripted
# effects, so effects alike but for the merge are one effect called with MERGE). A stand-in for a merge in their
# bodies: the parameters where the key and the result go.
_PARAMETER_MERGE = SimpleNamespace(key="$MERGE$", result="$RESULT$")


def start_effect(merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> str:
    """The shared effect a merge's start button runs: te_cmg_start, with _switchable where the merge's result can
    switch into a wider culture (R36) and _gated where a milestone gate is latched (cfg.Gate)."""
    return ("te_cmg_start" + ("_switchable" if result_can_switch(merge, merges) else "")
            + ("_gated" if milestone_gate(merge) else ""))


def start_call(merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> str:
    return "%s = { MERGE = %s RESULT = %s }" % (start_effect(merge, merges), merge.key, merge.result)


def settle_call(merge: cfg.Merge) -> str | None:
    """The tail of a merge's census: the call of te_cmg_settle, shared, or None where a core part waits on a vanilla
    entry, whose settle names the entries in its wait year and is written in place (``settle_text``)."""
    if core_waits(merge):
        return None
    return "te_cmg_settle = { MERGE = %s }" % merge.key


def _write_settle_tail(out: "_Script", merge: cfg.Merge) -> None:
    """The census's tail: the shared settle's call, or the merge's own settle written in place, under its note."""
    call = settle_call(merge)
    if call is not None:
        out.line(call)
        return
    out.line("# Country scope: the tail of te_cmg_census_%s_country, run after the part gates are fresh." % merge.key)
    for line in _SETTLE_NOTE:
        out.line(line)
    _write_settle(out, merge, core_waits(merge))


def settle_text(merge: cfg.Merge) -> str:
    """The census's tail as ``te_cmg_census_<m>_country`` ends in it (``_write_settle_tail``), unindented."""
    out = _Script()
    _write_settle_tail(out, merge)
    return out.text()


def census_call(merge: cfg.Merge) -> str:
    return "te_cmg_census = { MERGE = %s }" % merge.key


def _write_join_ready(out: "_Script", merge: cfg.Merge, merges: tuple[cfg.Merge, ...]) -> None:
    """``join_ready`` (country scope): joins every slot culture, except an absorb merge's result, that
    passes ``can_join`` and isn't waiting on a vanilla entry. The start button and the yearly
    census (for a running or complete merge's starter, so a part that comes up late still joins) run it.
    """
    key = merge.key
    index = 1 + merges.index(merge)
    out.line()
    out.line("# Country scope. Joins every part of the %s merge that can join now and isn't waiting on a" % key)
    out.line("# vanilla entry: when the merge starts, and each census while its starter holds it. Nothing joins once the")
    if result_can_switch(merge, merges):
        out.line("# merge's own result has switched into a higher merge's (R33), nor once a higher merge has joined it (R38).")
    else:
        out.line("# merge's own result has switched into a higher merge's (R33).")
    if standing_gate(merge):
        out.line("# Nor while the merge's standing gate (%s) fails." % merge.gate.trigger)
    with out.block("te_cmg_%s_join_ready" % key):
        with out.block("if"):
            if result_can_switch(merge, merges) or standing_gate(merge):
                with out.block("limit"):
                    out.line("NOT = { %s }" % _result_switched(merge))
                    if result_can_switch(merge, merges):
                        out.line("NOT = { %s }" % _result_joined_higher(merge))
                    if standing_gate(merge):
                        out.line(_gate_ok(merge))
            else:
                out.line("limit = { NOT = { %s } }" % _result_switched(merge))
            for culture in slot_cultures(merge):
                if _is_absorb_result(merge, culture):
                    continue
                with out.block("if"):
                    with out.block("limit"):
                        out.line("te_cmg_%s_%s_can_join = yes" % (key, culture))
                        if _part_of(merge, culture).wait_for:
                            out.line("NOT = { te_cmg_%s_%s_waiting = yes }" % (key, culture))
                    out.line("te_cm_join_part = { MERGE = %s CULTURE = %s INDEX = %d }" % (key, culture, index))
                    if is_threshold(merge):
                        # A culture that joins as the merge starts (the start effect's te_cm_starting) is a founder: the
                        # merge is complete once every founder has switched (te_cmg_<m>_core_switched).
                        with out.block("if"):
                            out.line("limit = { has_local_variable = te_cm_starting }")
                            out.line("set_global_variable = { name = te_cm_founder_%s_%s value = 1 }" % (key, culture))


def _write_start(out: "_Script", merge, switch: bool, gate: bool) -> None:
    """A start effect's body: the button's effect. ``merge`` is a merge, or the parameters' stand-in."""
    key = merge.key
    with out.block("if"):
        if switch:
            with out.block("limit"):
                out.line(_state_idle(key))
                out.line("NOT = { %s }" % _result_switched(merge))
        else:
            out.line("limit = { %s }" % _state_idle(key))
        out.line("te_cm_start_merge = { MERGE = %s RESULT = %s }" % (key, merge.result))
        # Read by a threshold merge's join_ready: the cultures that join now are its founders.
        out.line("set_local_variable = { name = te_cm_starting value = 1 }")
        if gate:
            # can_start held, so the milestone did: latch it, as the census would.
            out.line("set_variable = { name = %s value = 1 }" % gate_latch(merge))
        out.line("te_cmg_%s_join_ready = yes" % key)
        out.line("te_cm_tell_start = { MERGE = %s RESULT = %s }" % (key, merge.result))


def _write_settle(out: "_Script", merge, waits: list) -> None:
    """``settle`` (country scope), the tail of the per-country census: a wait year, the journal entry's net, the late
    joins. ``merge`` is a merge, or the parameters' stand-in (no waits)."""
    key = merge.key
    entry = "je_te_cm_%s" % key
    if waits:
        counter = "te_cm_wait_years_%s" % key
        with out.block("if"):
            with out.block("limit"):
                out.line("te_cmg_%s_start_basics = yes" % key)
                with out.block("OR"):
                    for part in waits:
                        _wait_entry_open(out, part.wait_for)
            with out.block("if"):
                out.line("limit = { NOT = { has_variable = %s } }" % counter)
                out.line("set_variable = { name = %s value = 0 }" % counter)
            with out.block("if"):
                out.line("limit = { var:%s < te_cm_wait_cap_years }" % counter)
                out.line("change_variable = { name = %s add = 1 }" % counter)
    # A starter with no record of a complete merge has seen its entry conclude (an active entry is never pruned), the
    # gold outcome among it: marked, so the entry the net adds back doesn't run that outcome a second time. A save from
    # before te_cm_done_<m> needs it; since, the outcome marks itself.
    with out.block("if"):
        with out.block("limit"):
            out.line("global_var:te_cm_state_%s ?= 2" % key)
            out.line("te_cmg_%s_is_starter = yes" % key)
            out.line("NOT = { has_variable = te_cm_done_%s }" % key)
            out.line("NOT = { has_journal_entry = %s }" % entry)
            out.line("NOT = { has_inactive_journal_entry = %s }" % entry)
        out.line("set_variable = { name = te_cm_done_%s value = 1 }" % key)
    with out.block("if"):
        with out.block("limit"):
            out.line("te_cm_system_enabled = yes")
            out.line("NOT = { has_journal_entry = %s }" % entry)
            out.line("NOT = { has_inactive_journal_entry = %s }" % entry)
            with out.block("OR"):
                out.line("te_cmg_%s_can_start = yes" % key)
                with out.block("AND"):
                    out.line("global_var:te_cm_state_%s ?= 1" % key)
                    out.line("te_cmg_%s_is_starter = yes" % key)
                out.line("te_cmg_%s_on_offer = yes" % key)
        out.line("add_journal_entry = { type = %s }" % entry)
    with out.block("if"):
        with out.block("limit"):
            with out.block("OR"):
                with out.block("AND"):
                    out.line("global_var:te_cm_state_%s ?= 1" % key)
                    out.line("te_cmg_%s_is_starter = yes" % key)
                out.line("te_cmg_%s_can_carry_on = yes" % key)
        out.line("te_cmg_%s_join_ready = yes" % key)


_SETTLE_NOTE = [
    "# 1. A wait year, while the merge could start but a vanilla entry on a core part is open in any country (once a census,",
    "#    up to te_cm_wait_cap_years).",
    "# 2. The journal entry's net: an idle merge's candidate that can start, a running merge's starter, or a country",
    "#    that carries a complete merge on gets the entry back if it holds neither the active nor the inactive record (a",
    "#    rule switched off and on prunes the inactive ones; a concluded entry is gone). It reads the entry's own gate.",
    "#    A complete merge's starter with no record has seen its gold outcome, and is marked te_cm_done_<m> first, so",
    "#    the entry it gets back doesn't run it again. Merge mechanics never key on the entry.",
    "# 3. Late joins: the starter of a running merge, or any country that can carry a complete one on (owner,",
    "#    2026-12-12), brings in every part that now qualifies in it.",
]


def _write_shared_effects(out: "_Script", merges: tuple[cfg.Merge, ...]) -> None:
    """The effects every merge shares, called with MERGE (and RESULT): the census, the settle of a merge with no core
    wait, and the four kinds of start (te_cmg_start, _switchable, _gated, both)."""
    m = _PARAMETER_MERGE
    out.line()
    out.line("# ---- Shared by the merges ----")
    out.line("# Effects alike but for the merge are one effect each, called with MERGE, the merge's key, and RESULT, its")
    out.line("# result culture (the game stops loading once vanilla and the mods define about 8,190 scripted effects).")
    out.line()
    out.line("# Any scope. An idle merge: every country that can start it. A running one: only its starter. A complete one")
    out.line("# (owner, 2026-12-12): every country that carries it on, the starter among them where it does, so a culture")
    out.line("# that comes up late joins under whichever country it qualifies in first.")
    with out.block("te_cmg_census"):
        with out.block("if"):
            out.line("limit = { %s }" % _state_idle(m.key))
            with out.block("every_country"):
                out.line("limit = { te_cmg_%s_is_candidate = yes }" % m.key)
                out.line("te_cmg_census_%s_country = yes" % m.key)
        with out.block("else_if"):
            out.line("limit = { global_var:te_cm_state_%s ?= 2 }" % m.key)
            with out.block("every_country"):
                out.line("limit = { te_cmg_%s_carries_on = yes }" % m.key)
                out.line("te_cmg_census_%s_country = yes" % m.key)
        with out.block("else_if"):
            out.line("limit = { exists = global_var:te_cm_starter_%s }" % m.key)
            with out.block("global_var:te_cm_starter_%s" % m.key):
                out.line("te_cmg_census_%s_country = yes" % m.key)
    out.line()
    out.line("# Country scope: the tail of te_cmg_census_<m>_country, run after the part gates are fresh, for a merge with no")
    out.line("# core part waiting on a vanilla entry (one that waits has its own, written in place in its census).")
    for line in _SETTLE_NOTE[2:]:
        out.line(line.replace("# 2. The", "# 1. The").replace("# 3. Late", "# 2. Late"))
    with out.block("te_cmg_settle"):
        _write_settle(out, m, [])
    for switch, gate in ((False, False), (True, False), (False, True), (True, True)):
        members = [merge for merge in merges if (result_can_switch(merge, merges), milestone_gate(merge)) == (switch, gate)]
        if not members:
            continue
        out.line()
        out.line("# Country scope: the start button's effect. The country starts the merge and brings in the parts it holds")
        out.line("# that qualify now. Only an idle merge starts: a second click on the same day finds it running.")
        if switch:
            out.line("# Not once its result has switched into a wider culture (R36): that culture has gone, and a start would make it a")
            out.line("# primary culture again. The button's can_start says so too; this is the guard behind it.")
        if gate:
            out.line("# Its milestone gate held (can_start), so it is latched, as the census would.")
        out.line("# Last, every other human country hears of the start (te_cm_tell_start). The merges that take this one:")
        for line in textwrap.wrap(", ".join(merge.key for merge in members) + ".", 115):
            out.line("# " + line)
        with out.block("te_cmg_start" + ("_switchable" if switch else "") + ("_gated" if gate else "")):
            _write_start(out, m, switch, gate)


def _write_result_sol(out: "_Script", merge: cfg.Merge) -> None:
    """The result's standard of living, the reference for an optional part (country scope: the candidate, or the
    running merge's starter), written in place in the census where it is needed (until 2026-12-11 an effect of its
    own, te_cmg_<m>_result_sol, which the census called once)."""
    out.line("# Country scope: the candidate (or the running merge's starter). The %s result's average standard of" % merge.key)
    out.line("# living, pop-weighted, over its pops in the sphere's part of the core parts' homeland states (a state")
    out.line("# that is the homeland of several counts once). Sets te_cm_sg_ref, 0 when the result has no pops there.")
    out.line("# The reference an optional part is held against once no core part has a figure left; run only then.")
    out.line("save_temporary_scope_as = te_cm_starter")
    out.line("set_local_variable = { name = te_cm_sg_rpops value = 0 }")
    out.line("set_local_variable = { name = te_cm_sg_rsolw value = 0 }")
    with out.block("every_country"):
        out.line("limit = { te_cm_in_sphere = yes }")
        with out.block("every_scope_state"):
            with out.block("limit"):
                with out.block("OR"):
                    for culture in _core_cultures(merge):
                        out.line("state_region = { is_homeland = cu:%s }" % culture)
            with out.block("every_scope_pop"):
                out.line("limit = { culture = cu:%s }" % merge.result)
                out.line("change_local_variable = { name = te_cm_sg_rpops add = total_size }")
                out.line("change_local_variable = { name = te_cm_sg_rsolw add = { value = standard_of_living multiply = total_size } }")
    with out.block("if"):
        out.line("limit = { local_var:te_cm_sg_rpops >= 1 }")
        with out.block("set_local_variable"):
            out.line("name = te_cm_sg_ref")
            with out.block("value"):
                out.line("value = local_var:te_cm_sg_rsolw")
                out.line("divide = local_var:te_cm_sg_rpops")


def result_sol_text(merge: cfg.Merge) -> str:
    """The result walk as the census holds it (``_write_result_sol``), unindented."""
    out = _Script()
    _write_result_sol(out, merge)
    return out.text()


def _write_th_pop(out: "_Script", merge: cfg.Merge, culture: str) -> None:
    """Sets local te_cm_th_pop to one roster culture's homeland population, as the census last counted it, inside an
    ``if`` the caller opens: the culture's own pops in its homeland (te_cm_home_<c>), and, once it has joined this
    merge, the result's pops there too (te_cm_home_r_<c>), so a pop that converts keeps counting. A culture that has
    switched keeps the figures of its last census when it switched here, and counts for nothing when it switched into
    another merge's culture (a lower one's result is a part of its own)."""
    key = merge.key
    out.line("set_local_variable = { name = te_cm_th_pop value = global_var:te_cm_home_%s }" % culture)
    with out.block("if"):
        with out.block("limit"):
            out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
            out.line("has_global_variable = te_cm_home_r_%s" % culture)
        out.line("change_local_variable = { name = te_cm_th_pop add = global_var:te_cm_home_r_%s }" % culture)


def _th_counted(merge: cfg.Merge, culture: str) -> list[str]:
    """The limit under which a roster culture's homeland population counts: censused, and not switched elsewhere."""
    key = merge.key
    return ["has_global_variable = te_cm_home_%s" % culture,
            "OR = { NOT = { has_global_variable = te_cm_switched_%s } global_var:te_cm_joined_%s_%s ?= 1 }" % (culture, key, culture)]


def _write_roster_pop(out: "_Script", merge: cfg.Merge) -> None:
    """Sets local te_cm_th_all to the roster's homeland population (``_write_th_pop`` over every roster culture)."""
    out.line("set_local_variable = { name = te_cm_th_all value = 0 }")
    for culture in _joinable_slot_cultures(merge):
        with out.block("if"):
            with out.block("limit"):
                for line in _th_counted(merge, culture):
                    out.line(line)
            _write_th_pop(out, merge, culture)
            out.line("change_local_variable = { name = te_cm_th_all add = local_var:te_cm_th_pop }")


def _write_share(out: "_Script", var: str, num: str, den: str) -> None:
    """Sets the country variable ``var`` to local ``num`` over local ``den``, 0 when ``den`` is 0."""
    out.line("set_variable = { name = %s value = 0 }" % var)
    with out.block("if"):
        out.line("limit = { local_var:%s > 0 }" % den)
        out.line("set_variable = { name = %s value = { value = local_var:%s divide = local_var:%s max = 1 } }" % (var, num, den))


def _write_threshold_census(out: "_Script", merge: cfg.Merge, vanilla: dict, merges: tuple[cfg.Merge, ...]) -> None:
    """A threshold merge's census after its parts are measured (cross-family spec section 7), country scope (the
    candidate, or the running merge's starter).

    1. The standard-of-living reference, te_cm_sol_ref_<m>: the average of the cultures that pass the hold and
       acceptance, weighted by their homeland population. Each part's own gate (te_cm_sol_gate_part) is held against
       it, so a culture better off always passes; with no culture passing there is no reference and the gates stay.
    2. The shares: of the roster's homeland population, what its qualifying cultures hold (te_cm_th_share_<m>), and
       per pillar (te_cm_th_p<i>_<m>); the start reads both.
    3. For the starter of a running merge, the run gate te_cm_th_run_<m>: the same shares over the cultures that joined
       and are held or switched (te_cm_th_rshare_<m>, te_cm_th_rp<i>_<m>). It shuts below te_cm_th_stall_share or with a
       pillar under te_cm_th_pillar_share, and opens again at te_cm_th_start_share with every pillar met; progress is
       kept while it is shut. Removed on any other country, so a later start begins open.
    """
    key = merge.key
    cultures = _joinable_slot_cultures(merge)
    pillars = pillar_cultures(merge, vanilla, merges)
    out.line("# The standard-of-living reference: the qualifying cultures' average, weighted by homeland population.")
    out.line("set_local_variable = { name = te_cm_th_w value = 0 }")
    out.line("set_local_variable = { name = te_cm_th_sw value = 0 }")
    for culture in cultures:
        with out.block("if"):
            with out.block("limit"):
                out.line("te_cmg_%s_%s_measured = yes" % (key, culture))
                out.line("has_global_variable = te_cm_home_%s" % culture)
            out.line("change_local_variable = { name = te_cm_th_w add = global_var:te_cm_home_%s }" % culture)
            out.line("change_local_variable = { name = te_cm_th_sw add = { value = var:te_cm_sol_%s_%s multiply = global_var:te_cm_home_%s } }"
                     % (key, culture, culture))
    out.line("set_local_variable = { name = te_cm_sg_ref value = 0 }")
    with out.block("if"):
        out.line("limit = { local_var:te_cm_th_w > 0 }")
        out.line("set_local_variable = { name = te_cm_sg_ref value = { value = local_var:te_cm_th_sw divide = local_var:te_cm_th_w } }")
        out.line("set_variable = { name = te_cm_sol_ref_%s value = local_var:te_cm_sg_ref }" % key)
    with out.block("else_if"):
        out.line("limit = { has_variable = te_cm_sol_ref_%s }" % key)
        out.line("remove_variable = te_cm_sol_ref_%s" % key)
    out.line("set_local_variable = { name = te_cm_sg_n value = 0 }")
    out.line("set_local_variable = { name = te_cm_sg_all value = 1 }")
    for culture in cultures:
        with out.block("if"):
            out.line("limit = { NOT = { has_global_variable = te_cm_switched_%s } }" % culture)
            out.line("te_cm_sol_gate_part = { MERGE = %s CULTURE = %s }" % (key, culture))
    out.line("# The shares of the roster's homeland population: all (te_cm_th_all), qualifying (_q) and, for the run gate,")
    out.line("# joined and held or switched (_r); the same per pillar (_a<i>, _q<i>, _r<i>).")
    locals_ = ["te_cm_th_all", "te_cm_th_q", "te_cm_th_r"]
    for index in range(1, len(pillars) + 1):
        locals_ += ["te_cm_th_a%d" % index, "te_cm_th_q%d" % index, "te_cm_th_r%d" % index]
    for name in locals_:
        out.line("set_local_variable = { name = %s value = 0 }" % name)
    for culture in cultures:
        mine = [i for i, members in enumerate(pillars, start=1) if culture in members]
        with out.block("if"):
            with out.block("limit"):
                for line in _th_counted(merge, culture):
                    out.line(line)
            _write_th_pop(out, merge, culture)
            for suffix in [""] + ["%d" % i for i in mine]:
                out.line("change_local_variable = { name = te_cm_th_a%s add = local_var:te_cm_th_pop }" % suffix
                         if suffix else "change_local_variable = { name = te_cm_th_all add = local_var:te_cm_th_pop }")
            with out.block("if"):
                out.line("limit = { te_cmg_%s_%s_qualifies = yes }" % (key, culture))
                for suffix in [""] + ["%d" % i for i in mine]:
                    out.line("change_local_variable = { name = te_cm_th_q%s add = local_var:te_cm_th_pop }" % suffix)
            with out.block("if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                    out.line("OR = { has_global_variable = te_cm_switched_%s var:te_cm_ok_%s_%s ?= 1 }" % (culture, key, culture))
                for suffix in [""] + ["%d" % i for i in mine]:
                    out.line("change_local_variable = { name = te_cm_th_r%s add = local_var:te_cm_th_pop }" % suffix)
    _write_share(out, share_var(key), "te_cm_th_q", "te_cm_th_all")
    for index in range(1, len(pillars) + 1):
        _write_share(out, pillar_var(key, index), "te_cm_th_q%d" % index, "te_cm_th_a%d" % index)
    with out.block("if"):
        with out.block("limit"):
            out.line("global_var:te_cm_state_%s ?= 1" % key)
            out.line("te_cmg_%s_is_starter = yes" % key)
        _write_share(out, run_share_var(key), "te_cm_th_r", "te_cm_th_all")
        for index in range(1, len(pillars) + 1):
            _write_share(out, run_pillar_var(key, index), "te_cm_th_r%d" % index, "te_cm_th_a%d" % index)
        with out.block("if"):
            out.line("limit = { var:te_cm_th_run_%s ?= 0 }" % key)
            with out.block("if"):
                with out.block("limit"):
                    out.line("var:%s >= te_cm_th_start_share" % run_share_var(key))
                    for index in range(1, len(pillars) + 1):
                        out.line("var:%s >= %s" % (run_pillar_var(key, index), merge.threshold.pillar_share))
                out.line("set_variable = { name = te_cm_th_run_%s value = 1 }" % key)
        with out.block("else_if"):
            with out.block("limit"):
                with out.block("OR"):
                    out.line("var:%s < te_cm_th_stall_share" % run_share_var(key))
                    for index in range(1, len(pillars) + 1):
                        out.line("var:%s < %s" % (run_pillar_var(key, index), merge.threshold.pillar_share))
            out.line("set_variable = { name = te_cm_th_run_%s value = 0 }" % key)
    with out.block("else_if"):
        out.line("limit = { has_variable = te_cm_th_run_%s }" % key)
        out.line("remove_variable = te_cm_th_run_%s" % key)


def render_effects(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """The per-merge census effects and te_cmg_census_all, after the effects the merges share."""
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    _write_shared_effects(out, merges)
    for merge in merges:
        key = merge.key
        cultures = slot_cultures(merge)
        optional = [c for part in merge.optional for c in part.cultures]
        out.line()
        out.line("# ---- %s ----" % key)
        out.line()
        out.line("# Country scope: one candidate (or the running merge's starter). Measures every part that hasn't")
        out.line("# switched, then the standard-of-living gap over the core parts, te_cm_sol_ok_%s, with hysteresis:" % key)
        out.line("# it closes above te_cm_sol_gap_close and reopens below te_cm_sol_gap_open, and opens only while every")
        out.line("# core slot is met (has a figure, or joined and switched). Each optional part then gets its own gate,")
        out.line("# te_cm_sol_ok_%s_<culture>, over the core range plus that part; with no core figure left, against the" % key)
        out.line("# result's (walked only then, and only while an optional part whose own gates are on has not switched, joined or")
        out.line("# not: the gate of a part that has joined must keep following the result, or one dip would freeze it for good).")
        out.line("# The status row names the core gap's two ends: te_cm_sol_best_%s and te_cm_sol_worst_%s (cultures)," % (key, key))
        out.line("# te_cm_sol_hi_%s, te_cm_sol_lo_%s and te_cm_sol_gap_%s, removed while no core part has a figure." % (key, key, key))
        with out.block("te_cmg_census_%s_country" % key):
            if milestone_gate(merge):
                # The milestone, once met, stays met (cfg.Gate): a later formation changes the tag the trigger reads.
                with out.block("if"):
                    with out.block("limit"):
                        out.line("NOT = { has_variable = %s }" % gate_latch(merge))
                        out.line("%s = yes" % merge.gate.trigger)
                    out.line("set_variable = { name = %s value = 1 }" % gate_latch(merge))
            for culture in cultures:
                tier = cfg.derive_tier(merge, culture, vanilla, merges)
                with out.block("if"):
                    out.line("limit = { NOT = { has_global_variable = te_cm_switched_%s } }" % culture)
                    out.line(
                        "te_cm_census_part = { MERGE = %s CULTURE = %s RESULT = %s TIER = %d }"
                        % (key, culture, merge.result, tier)
                    )
            if is_threshold(merge):
                _write_threshold_census(out, merge, vanilla, merges)
            else:
                out.line("set_local_variable = { name = te_cm_sg_min value = 999 }")
                out.line("set_local_variable = { name = te_cm_sg_max value = -1 }")
                out.line("set_local_variable = { name = te_cm_sg_n value = 0 }")
                out.line("set_local_variable = { name = te_cm_sg_slots value = 0 }")
                out.line("set_local_variable = { name = te_cm_sg_all value = 0 }")
                for part in merge.core:
                    for culture in part.cultures:
                        with out.block("if"):
                            out.line("limit = { te_cmg_%s_%s_measured = yes }" % (key, culture))
                            out.line("te_cm_sol_track = { MERGE = %s CULTURE = %s }" % (key, culture))
                    met = ["te_cmg_%s_%s_measured = yes" % (key, c) for c in part.cultures]
                    met += ["te_cmg_%s_%s_switched_in = yes" % (key, c) for c in part.cultures if not _is_absorb_result(merge, c)]
                    with out.block("if"):
                        if len(met) == 1:
                            out.line("limit = { %s }" % met[0])
                        else:
                            with out.block("limit"):
                                with out.block("OR"):
                                    for clause in met:
                                        out.line(clause)
                        out.line("change_local_variable = { name = te_cm_sg_slots add = 1 }")
                with out.block("if"):
                    out.line("limit = { local_var:te_cm_sg_slots = %d }" % len(merge.core))
                    out.line("set_local_variable = { name = te_cm_sg_all value = 1 }")
                with out.block("if"):
                    out.line("limit = { NOT = { has_variable = te_cm_sol_ok_%s } }" % key)
                    out.line("set_variable = { name = te_cm_sol_ok_%s value = 0 }" % key)
                # The figures the gate reads, kept for the status row: the best- and worst-off core cultures (culture
                # scopes), their standards of living and the gap. None while no core part has a figure.
                kept = (("best", "te_cm_sg_best"), ("worst", "te_cm_sg_worst"), ("hi", "te_cm_sg_max"),
                        ("lo", "te_cm_sg_min"), ("gap", "te_cm_sg_gap"))
                with out.block("if"):
                    out.line("limit = { local_var:te_cm_sg_n > 0 }")
                    out.line("set_local_variable = { name = te_cm_sg_gap value = local_var:te_cm_sg_max }")
                    out.line("change_local_variable = { name = te_cm_sg_gap subtract = local_var:te_cm_sg_min }")
                    for name, local in kept:
                        out.line("set_variable = { name = te_cm_sol_%s_%s value = local_var:%s }" % (name, key, local))
                    with out.block("if"):
                        out.line("limit = { var:te_cm_sol_ok_%s = 1 }" % key)
                        with out.block("if"):
                            out.line("limit = { local_var:te_cm_sg_gap > te_cm_sol_gap_close }")
                            out.line("set_variable = { name = te_cm_sol_ok_%s value = 0 }" % key)
                    with out.block("else"):
                        with out.block("if"):
                            with out.block("limit"):
                                out.line("local_var:te_cm_sg_gap < te_cm_sol_gap_open")
                                out.line("local_var:te_cm_sg_all = 1")
                            out.line("set_variable = { name = te_cm_sol_ok_%s value = 1 }" % key)
                with out.block("else"):
                    for name, _ in kept:
                        out.line("remove_variable = te_cm_sol_%s_%s" % (name, key))
                if optional:
                    # The walk only feeds te_cm_sol_gate_part, which reads its figure only for a part whose own gates are on
                    # (R38 M1): no walk for a finished merge whose optional parts don't qualify.
                    out.line("set_local_variable = { name = te_cm_sg_ref value = 0 }")
                    with out.block("if"):
                        with out.block("limit"):
                            out.line("local_var:te_cm_sg_n = 0")
                            out.line("local_var:te_cm_sg_all = 1")
                            with out.block("OR"):
                                for culture in optional:
                                    with out.block("AND"):
                                        out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                                        out.line("var:te_cm_ok_%s_%s ?= 1" % (key, culture))
                        _write_result_sol(out, merge)
                for culture in optional:
                    with out.block("if"):
                        out.line("limit = { NOT = { has_global_variable = te_cm_switched_%s } }" % culture)
                        out.line("te_cm_sol_gate_part = { MERGE = %s CULTURE = %s }" % (key, culture))
            _write_settle_tail(out, merge)
        _write_join_ready(out, merge, merges)

    # ---- a running merge whose starter is gone ----
    out.line()
    out.line("# ---- All merges ----")
    out.line()
    out.line("# Any scope. A merge whose starter no longer exists, or is no longer a living country, is picked up by the")
    out.line("# country that carries te_cm_started_<m> (a civil war's winner inherits the loser's variables and continues the")
    out.line("# nation): the first such living country becomes the starter. Only a running merge with no such country goes")
    out.line("# back to idle (te_cm_release_starter), so another country can start it. In a complete merge each part that")
    out.line("# joined and has not switched answers to its driver (te_cm_release_part): one brought in after completion to the")
    out.line("# country that brought it in, the rest to the starter; a part whose driver is gone with no heir is let go")
    out.line("# (te_cm_unjoin_part, R38), so the merge can finish and a higher merge take its result (R33), and any country that")
    out.line("# carries the merge on can bring it in again (owner, 2026-12-12). Run first by te_cm_yearly_on_action.")
    with out.block("te_cmg_release_lost_starters"):
        for index, merge in enumerate(merges, start=1):
            key = merge.key
            with out.block("if"):
                with out.block("limit"):
                    for line in _state_running_or_complete(key):
                        out.line(line)
                    out.line("te_cmg_%s_starter_gone = yes" % key)
                with out.block("every_country"):
                    with out.block("limit"):
                        out.line("is_country_alive = yes")
                        out.line("has_variable = te_cm_started_%s" % key)
                    # The first one takes it; once the global names a living country, the rest find it is not gone.
                    with out.block("if"):
                        out.line("limit = { te_cmg_%s_starter_gone = yes }" % key)
                        out.line("set_global_variable = { name = te_cm_starter_%s value = this }" % key)
            with out.block("if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_state_%s ?= 1" % key)
                    out.line("te_cmg_%s_starter_gone = yes" % key)
                out.line("te_cm_release_starter = { MERGE = %s }" % key)
            with out.block("if"):
                out.line("limit = { global_var:te_cm_state_%s ?= 2 }" % key)
                for culture in _joinable_slot_cultures(merge):
                    # PART names the generated te_cmg_<m>_<c>_converts in one token (te_cm_part_converts).
                    out.line("te_cm_release_part = { MERGE = %s CULTURE = %s INDEX = %d PART = %s_%s }" % (key, culture, index, key, culture))

    # ---- the global census ----
    wanting: dict[str, list[cfg.Merge]] = {}
    for merge in merges:
        for culture in slot_cultures(merge):
            wanting.setdefault(culture, []).append(merge)
    out.line()
    out.line("# Any scope. First records, for each complete merge, whether a culture is still to be had (the global")
    out.line("# te_cm_open_<m>, which te_cmg_<m>_carries_on, the journal entry and the census read: the walk of the world is")
    out.line("# made once a year here, not each time a trigger is read). Then measures every culture of a merge that is")
    out.line("# worth censusing, once, then runs each merge's census. A culture that has switched is skipped; one that has")
    out.line("# joined a merge is walked together with that merge's result (te_cm_census_culture_joined), the others alone.")
    out.line("# Called from te_cm_yearly_on_action behind the rule, the year and the 330-day lock.")
    with out.block("te_cmg_census_all"):
        for merge in merges:
            with out.block("if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_state_%s ?= 2" % merge.key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                    out.line("te_cmg_%s_outstanding = yes" % merge.key)
                out.line("set_global_variable = { name = te_cm_open_%s value = 1 }" % merge.key)
            with out.block("else_if"):
                out.line("limit = { has_global_variable = te_cm_open_%s }" % merge.key)
                out.line("remove_global_variable = te_cm_open_%s" % merge.key)
        for culture, owners in wanting.items():
            joinable = [m for m in owners if not _is_absorb_result(m, culture)]
            with out.block("if"):
                with out.block("limit"):
                    out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                    if len(owners) == 1:
                        out.line("te_cmg_%s_census_wanted = yes" % owners[0].key)
                    else:
                        with out.block("OR"):
                            for owner in owners:
                                out.line("te_cmg_%s_census_wanted = yes" % owner.key)
                for index, owner in enumerate(joinable):
                    with out.block("if" if index == 0 else "else_if"):
                        out.line("limit = { global_var:te_cm_joined_%s_%s ?= 1 }" % (owner.key, culture))
                        out.line("te_cm_census_culture_joined = { MERGE = %s CULTURE = %s RESULT = %s }"
                                 % (owner.key, culture, owner.result))
                if joinable:
                    with out.block("else"):
                        out.line("te_cm_census_culture = { CULTURE = %s }" % culture)
                else:
                    out.line("te_cm_census_culture = { CULTURE = %s }" % culture)
        # A threshold merge that is idle: the roster's homeland population, then which countries' spheres reach it
        # (te_cm_th_reach, the candidate test), before the census reads is_candidate.
        for merge in merges:
            if not is_threshold(merge):
                continue
            with out.block("if"):
                with out.block("limit"):
                    out.line(_state_idle(merge.key))
                    out.line("any_country = { te_cmg_%s_may_reach = yes }" % merge.key)
                _write_roster_pop(out, merge)
                out.line("set_global_variable = { name = te_cm_roster_%s value = local_var:te_cm_th_all }" % merge.key)
                with out.block("every_country"):
                    out.line("limit = { te_cmg_%s_may_reach = yes }" % merge.key)
                    out.line("te_cm_th_reach = { MERGE = %s }" % merge.key)
        for merge in merges:
            with out.block("if"):
                out.line("limit = { te_cmg_%s_census_wanted = yes }" % merge.key)
                out.line(census_call(merge))
    _write_conversion_effects(out, vanilla, merges)
    _write_debug_dump(out, merges)
    return out.text()


def _write_debug_dump(out: "_Script", merges: tuple[cfg.Merge, ...]) -> None:
    """``te_cmg_debug_dump`` (plan Task 8): the console menu's option D. Country scope. For each merge that is running or
    complete, or that this country is a candidate for, ``te_cm_debug_dump_merge`` and, per joinable slot culture,
    ``te_cm_debug_dump_part`` (te_debug_cm_effects.txt), which log every te_cm_ variable the merge keeps. The names embed
    the merge key and the culture, so the list is generated from the roster."""
    out.line()
    out.line("# ---- The console menu's dump (events/te_debug_cm_events.txt, option D) ----")
    out.line()
    out.line("# Country scope. Logs (TE_CM_DEBUG) every te_cm_ variable of each merge that is running or complete, or that this country")
    out.line("# is a candidate for: te_cm_debug_dump_merge, then te_cm_debug_dump_part per slot culture a starter can bring in.")
    # Each call names only variables something sets, since a read of a name nothing sets logs "is used but is never
    # set" at every load (116 names, 2026-11-08): the wait counter only for a merge with a core wait, and a part's own
    # standard-of-living gate only for an optional part (a core part's is the merge's, te_cm_sol_ok_<m>).
    with out.block("te_cmg_debug_dump"):
        for merge in merges:
            key = merge.key
            optional = {c for part in merge.optional for c in part.cultures}
            with out.block("if"):
                out.line(
                    "limit = { OR = { global_var:te_cm_state_%s ?= 1 global_var:te_cm_state_%s ?= 2 te_cmg_%s_is_candidate = yes } }"
                    % (key, key, key)
                )
                if is_threshold(merge):
                    out.line("te_cm_debug_dump_merge_threshold = { MERGE = %s }" % key)
                elif core_waits(merge):
                    out.line("te_cm_debug_dump_merge_waiting = { MERGE = %s }" % key)
                else:
                    out.line("te_cm_debug_dump_merge = { MERGE = %s }" % key)
                # Only a milestone has a latch: naming it for a standing gate would read a name nothing sets.
                if milestone_gate(merge):
                    out.line("te_cm_debug_dump_gate_milestone = { MERGE = %s }" % key)
                elif standing_gate(merge):
                    out.line("te_cm_debug_dump_gate = { MERGE = %s }" % key)
                for culture in _joinable_slot_cultures(merge):
                    gate = "te_cm_sol_ok_%s_%s" % (key, culture) if culture in optional else "te_cm_sol_ok_%s" % key
                    out.line("te_cm_debug_dump_part = { MERGE = %s CULTURE = %s SOL_OK = %s }" % (key, culture, gate))


# The notices of a switch and of a completion, at the head of te_cmg_dominance_all.
_TELL_NOTE = [
    "# The tell, one per merge, at the end of the merge's pass when a culture switched in it (an effect of its own,",
    "# te_cmg_<m>_tell, until 2026-12-11). Every human country but the one with te_culture_merge.1 and the journal entry",
    "# is told, from the locals the pass set: the starter, or for a culture brought into a complete merge the country",
    "# that brought it in (te_cm_by_<c>, owner 2026-12-12):",
    "# - The merge completed in this pass (te_cm_tl_done): a country the merge reaches (te_cmg_<m>_involves) gets",
    "#   te_culture_merge.4, naming one of its own cultures that switched in the same pass if one did (one event, not",
    "#   two): a primary culture first, so the event says the result becomes one too, then one whose homeland it holds,",
    "#   each in roster order; any other country a feed notice.",
    "# - Otherwise: a country tied to a culture that switched (te_cm_tied_to: a primary culture, or a homeland it holds)",
    "#   gets te_culture_merge.3 for each such culture. A country the switch doesn't touch hears nothing.",
    "# The branches of each event's text are decided here, as saved scopes (te_cm_ev_note_part), not when it is read: the",
    "# monthly upkeep can take the switched culture off the primary cultures before the player opens the event.",
]


def _write_tell(out: "_Script", merge: cfg.Merge) -> None:
    """The merge's tell (any scope), written in place at the end of its pass in te_cmg_dominance_all: ``_TELL_NOTE``."""
    key = merge.key
    told = _joinable_slot_cultures(merge)
    out.line("# The %s merge's tell: the other human countries hear what this pass switched or completed." % key)
    out.line("# The starter may be gone once the merge is complete (owner, 2026-12-12: a complete merge belongs to no one).")
    out.line("# A saved scope lasts the whole pass, so without a starter clear the one an earlier merge's tell saved:")
    out.line("# te_culture_merge.3 then names no starter.")
    with out.block("if"):
        out.line("limit = { exists = global_var:te_cm_starter_%s }" % key)
        out.line("global_var:te_cm_starter_%s = { save_scope_as = te_cm_ev_starter }" % key)
    with out.block("else_if"):
        out.line("limit = { exists = scope:te_cm_ev_starter }")
        out.line("clear_saved_scope = te_cm_ev_starter")
    out.line("cu:%s = { save_scope_as = te_cm_ev_result }" % merge.result)
    with out.block("every_country"):
        out.line("limit = { is_ai = no }")
        with out.block("if"):
            with out.block("limit"):
                out.line("local_var:te_cm_tl_done = 1")
                out.line("NOT = { this = scope:te_cm_ev_starter }")
            with out.block("if"):
                out.line("limit = { te_cmg_%s_involves = yes }" % key)
                out.line("te_cm_ev_clear_part = yes")
                # A switched primary culture first: a homeland held only would hide that the result becomes
                # a primary culture here too. Then any switched culture tied to the country.
                picks = ([(c, "country_has_primary_culture = cu:%s" % c) for c in told]
                         + [(c, "te_cm_tied_to = { CULTURE = %s }" % c) for c in told])
                for index, (culture, test) in enumerate(picks):
                    with out.block("if" if index == 0 else "else_if"):
                        with out.block("limit"):
                            out.line("local_var:te_cm_tl_%s = 1" % culture)
                            out.line(test)
                        out.line("te_cm_ev_note_part = { CULTURE = %s }" % culture)
                out.line("te_cm_tell_complete = yes")
            with out.block("else"):
                out.line("post_notification = te_cm_merge_complete_notice")
        with out.block("else_if"):
            out.line("limit = { local_var:te_cm_tl_done = 0 }")
            # Each culture's own driver has te_culture_merge.1: the country that brought it into the complete merge
            # (te_cm_by_<c>, kept after the switch), else the starter.
            for culture in told:
                with out.block("if"):
                    with out.block("limit"):
                        out.line("local_var:te_cm_tl_%s = 1" % culture)
                        out.line("te_cm_tied_to = { CULTURE = %s }" % culture)
                        with out.block("trigger_if"):
                            out.line("limit = { has_global_variable = te_cm_by_%s }" % culture)
                            out.line("NOT = { this = global_var:te_cm_by_%s }" % culture)
                        with out.block("trigger_else"):
                            out.line("NOT = { this = scope:te_cm_ev_starter }")
                    out.line("te_cm_tell_switch = { CULTURE = %s }" % culture)


def tell_text(merge: cfg.Merge) -> str:
    """The merge's tell as te_cmg_dominance_all holds it (``_write_tell``), unindented."""
    out = _Script()
    _write_tell(out, merge)
    return out.text()


def _write_conversion_effects(out: "_Script", vanilla: dict, merges: tuple[cfg.Merge, ...]) -> None:
    """The yearly conversion, the switch, the monthly upkeep of the primary cultures, the fervor copy and the homeland
    tie-in (plan Task 6): ``te_cmg_yearly_country``, ``te_cmg_dominance_all``, ``te_cmg_monthly_country``,
    ``te_cmg_copy_fervor_all``, ``te_cmg_formed_country`` and ``te_cmg_remove_switched_part_homelands``."""
    cultures = switchable_cultures(merges)

    # ---- the yearly conversion ----
    out.line()
    out.line("# ---- Conversion, the switch and the primary cultures ----")
    out.line()
    out.line("# Country scope. This country's own yearly pulse (te_cm_yearly_on_action, behind the rule, not behind the census's")
    out.line("# year guard): every part that joined a running or complete merge and has not switched converts here (te_cm_convert_part)")
    out.line("# when this country is in its driver's sphere. The driver is saved as scope:te_cm_starter before the sphere test reads it:")
    out.line("# a scope left over from the census in the same on_action may hold another country.")
    out.line("# - A running merge (state 1): the driver is the starter, alive. The whole merge stalls when it fails")
    out.line("#   te_cmg_<m>_core_ok or te_cm_sol_ok_<m>: both cover the core cultures only.")
    out.line("# - A complete merge (state 2) belongs to no one (owner, 2026-12-12): each part's driver is the country that brought it")
    out.line("#   in after completion (te_cm_by_<c>), alive, or, for a part joined while the merge ran, the starter, alive. A complete")
    out.line("#   merge has no core part left to stall it.")
    out.line("# - Nothing converts once the merge's own result has switched into a higher merge's (R33).")
    out.line("# - A merge with a standing gate (cfg.Gate: slavery, schooling, independence) stalls, complete or not, while the driver")
    out.line("#   fails te_cmg_<m>_gate_ok.")
    out.line("# - One part stalls on its own gates, read on the driver: te_cm_ok_<m>_<c> (the hold alone, once joined: R29) and,")
    out.line("#   for an optional part, its own standard-of-living gate te_cm_sol_ok_<m>_<c> (R23) and any gate of its own (Afro-American")
    out.line("#   pops once slavery is banned). Progress is kept while stalled.")
    with out.block("te_cmg_yearly_country"):
        for merge in merges:
            key = merge.key

            def part_gates(culture, merge=merge):
                return _part_gate_lines(merge, culture)

            def convert(culture, key=key, merge=merge):
                tier = cfg.derive_tier(merge, culture, vanilla, merges)
                return ("te_cm_convert_part = { MERGE = %s CULTURE = %s RESULT = %s TIER = %d }"
                        % (key, culture, merge.result, tier))

            with out.block("if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_state_%s ?= 1" % key)
                    out.line("exists = global_var:te_cm_starter_%s" % key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                out.line("global_var:te_cm_starter_%s = { save_temporary_scope_as = te_cm_starter }" % key)
                with out.block("if"):
                    with out.block("limit"):
                        out.line("scope:te_cm_starter = { is_country_alive = yes }")
                        out.line("te_cm_in_sphere = yes")
                        with out.block("scope:te_cm_starter"):
                            for line in running_gate_lines(merge):
                                out.line(line)
                        if standing_gate(merge):
                            out.line("scope:te_cm_starter = { %s }" % _gate_ok(merge))
                    for culture in _joinable_slot_cultures(merge):
                        with out.block("if"):
                            with out.block("limit"):
                                out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                                out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                                with out.block("scope:te_cm_starter"):
                                    for line in part_gates(culture):
                                        out.line(line)
                            out.line(convert(culture))
            with out.block("else_if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_state_%s ?= 2" % key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                for culture in _joinable_slot_cultures(merge):
                    with out.block("if"):
                        with out.block("limit"):
                            out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                            out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                        out.line("set_local_variable = { name = te_cm_cv_drv value = 0 }")
                        with out.block("if"):
                            out.line("limit = { has_global_variable = te_cm_by_%s }" % culture)
                            with out.block("if"):
                                out.line("limit = { NOT = { te_cm_sponsor_gone = { CULTURE = %s } } }" % culture)
                                out.line("global_var:te_cm_by_%s = { save_temporary_scope_as = te_cm_starter }" % culture)
                                out.line("set_local_variable = { name = te_cm_cv_drv value = 1 }")
                        with out.block("else_if"):
                            out.line("limit = { NOT = { te_cmg_%s_starter_gone = yes } exists = global_var:te_cm_starter_%s }" % (key, key))
                            out.line("global_var:te_cm_starter_%s = { save_temporary_scope_as = te_cm_starter }" % key)
                            out.line("set_local_variable = { name = te_cm_cv_drv value = 1 }")
                        with out.block("if"):
                            with out.block("limit"):
                                out.line("local_var:te_cm_cv_drv = 1")
                                out.line("te_cm_in_sphere = yes")
                                with out.block("scope:te_cm_starter"):
                                    if standing_gate(merge):
                                        out.line(_gate_ok(merge))
                                    for line in part_gates(culture):
                                        out.line(line)
                            out.line(convert(culture))

    # ---- dominance and the switch ----
    out.line()
    out.line("# Any scope. Run by te_cm_yearly_on_action at the end of the census, behind the rule, the year and the lock: the")
    out.line("# dominance of every part that joined a running or complete merge and has not switched (te_cm_census_dominance reads")
    out.line("# the census's figures, no walk of its own), then the switch of each part at or over te_cm_switch_share. Only for a")
    out.line("# running merge whose starter is alive (a dead one's census wasn't taken), or a complete one, whose every part still")
    out.line("# joined has a living driver once te_cm_release_part has run (owner, 2026-12-12), and whose own result has not switched")
    out.line("# into a higher merge's (R33). Debug targets call it on its own.")
    out.line("# The notices: te_cm_switch_part marks each culture that switches in a merge's pass (te_cm_tl_<c>, te_cm_tl_any) and a")
    out.line("# completion (te_cm_tl_done), in locals reset at the start of the pass, and once the pass is over the merge's tell (the")
    out.line("# last block of its pass) tells the other human countries, so a pass that switches a country's culture and completes")
    out.line("# the merge sends it one event.")
    for line in _TELL_NOTE:
        out.line(line)
    with out.block("te_cmg_dominance_all"):
        for merge in merges:
            key = merge.key
            with out.block("if"):
                with out.block("limit"):
                    with out.block("OR"):
                        out.line("global_var:te_cm_state_%s ?= 2" % key)
                        with out.block("AND"):
                            out.line("global_var:te_cm_state_%s ?= 1" % key)
                            out.line("NOT = { te_cmg_%s_starter_gone = yes }" % key)
                    out.line("NOT = { %s }" % _result_switched(merge))
                out.line("set_local_variable = { name = te_cm_tl_any value = 0 }")
                out.line("set_local_variable = { name = te_cm_tl_done value = 0 }")
                for culture in _joinable_slot_cultures(merge):
                    out.line("set_local_variable = { name = te_cm_tl_%s value = 0 }" % culture)
                for culture in _joinable_slot_cultures(merge):
                    with out.block("if"):
                        with out.block("limit"):
                            out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                            out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                        out.line("te_cm_census_dominance = { MERGE = %s CULTURE = %s }" % (key, culture))
                        out.line("te_cm_switch_part = { MERGE = %s CULTURE = %s RESULT = %s }" % (key, culture, merge.result))
                with out.block("if"):
                    out.line("limit = { local_var:te_cm_tl_any = 1 }")
                    _write_tell(out, merge)

    # ---- the monthly upkeep ----
    out.line()
    out.line("# Country scope. Run monthly (on_monthly_pulse_country, behind the rule) and by te_cmg_formed_country: for every")
    out.line("# culture that has switched, the culture its people ended up in becomes a primary culture where the part is one, pops")
    out.line("# of the part that came back convert, and the part leaves the primary cultures once nothing is tied to it")
    out.line("# (te_cm_monthly_switched_culture). One variable check per culture while nothing has switched.")
    with out.block("te_cmg_monthly_country"):
        for culture in cultures:
            with out.block("if"):
                out.line("limit = { has_global_variable = te_cm_switched_%s }" % culture)
                out.line("te_cm_monthly_switched_culture = { CULTURE = %s }" % culture)
    _write_dead_primary_effects(out, vanilla, merges)

    # ---- the fervor copy ----
    out.line()
    out.line("# Any scope. Once a month, with no rule gate (te_cm_fervor_on_action, on the global on_monthly_pulse): every culture that has")
    out.line("# switched takes the fervor of the culture it switched into (te_cm_copy_fervor), so vanilla's reads of its fervor read")
    out.line("# the merged culture's. A culture is copied after the one it switched into (fervor_copy_order): cm_italian, which")
    out.line("# switches into cm_latin, before North Italian, so a chain settles in one pass. One variable check per culture while")
    out.line("# nothing has switched.")
    out.line("# Not Ukrainian or Byelorussian (cfg.NO_FERVOR_COPY): vanilla reads their fervor only for an identity apart from")
    out.line("# Russian (their renaissances, the Russian Civil War's releases), which their merge into East Slavic has ended.")
    with out.block("te_cmg_copy_fervor_all"):
        for culture in fervor_copy_order(merges):
            if culture in cfg.NO_FERVOR_COPY:
                continue
            with out.block("if"):
                out.line("limit = { has_global_variable = te_cm_switched_%s }" % culture)
                out.line("te_cm_copy_fervor = { CULTURE = %s }" % culture)

    out.line()
    out.line("# Culture scope = the culture to set; scope:te_cm_fervor_source = the culture whose fervor it takes. Sets the")
    out.line("# fervor to the highest half point at or below the source's (fervor_ladder), with literals only: set_fervor is")
    out.line("# documented with a literal, and a named value it read as 0 would zero the culture. Two levels, bands of ten and")
    out.line("# then half points, so a set costs at most 30 tests.")
    with out.block("te_cmg_set_fervor_from_source"):
        bands = fervor_ladder()
        for i, (low, steps, rest) in enumerate(bands):
            opener = "if" if i == 0 else ("else" if i == len(bands) - 1 else "else_if")
            with out.block(opener):
                if opener != "else":
                    out.line("limit = { scope:te_cm_fervor_source = { culture_current_fervor >= %d } }" % low)
                for j, step in enumerate(steps):
                    with out.block("if" if j == 0 else "else_if"):
                        out.line("limit = { scope:te_cm_fervor_source = { culture_current_fervor >= %s } }" % _fervor_literal(step))
                        out.line("set_fervor = %s" % _fervor_literal(step))
                with out.block("else"):
                    out.line("set_fervor = %s" % _fervor_literal(rest))

    # ---- the formation hook ----
    out.line()
    out.line("# Country scope = the newly formed country (on_country_formed, behind the rule). The monthly upkeep first, so a country")
    out.line("# formed from a definition that lists only parts gets the result at once. Then, for every running or complete merge whose")
    out.line("# starter has this country in its sphere and which has already converted here (te_cm_converted_<m>, set by")
    out.line("# te_cm_convert_part), the result as a primary culture if the formation dropped it, but only where a part that joined is")
    out.line("# primary here, as te_cm_convert_part gives it (R34); the starter, which carries te_cm_started_<m>, always qualifies.")
    out.line("# Not once the merge's result has switched into a higher merge's (R33): that culture has no pops left, and the")
    out.line("# monthly upkeep above already gives the higher result.")
    with out.block("te_cmg_formed_country"):
        out.line("te_cmg_monthly_country = yes")
        for merge in merges:
            key = merge.key
            with out.block("if"):
                with out.block("limit"):
                    for line in _state_running_or_complete(key):
                        out.line(line)
                    out.line("exists = global_var:te_cm_starter_%s" % key)
                    with out.block("OR"):
                        out.line("has_variable = te_cm_started_%s" % key)
                        with out.block("AND"):
                            out.line("has_variable = te_cm_converted_%s" % key)
                            with out.block("OR"):
                                for culture in _joinable_slot_cultures(merge):
                                    with out.block("AND"):
                                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                                        out.line("country_has_primary_culture = cu:%s" % culture)
                    out.line("NOT = { country_has_primary_culture = cu:%s }" % merge.result)
                    out.line("NOT = { %s }" % _result_switched(merge))
                out.line("global_var:te_cm_starter_%s = { save_temporary_scope_as = te_cm_starter }" % key)
                with out.block("if"):
                    out.line("limit = { te_cm_in_sphere = yes }")
                    out.line("add_primary_culture = cu:%s" % merge.result)

    # ---- the homeland tie-in ----
    out.line()
    parts_of = switched_into(merges)
    out.line("# State region scope. Dynamic Homeland Progress has just removed the homeland of scope:te_cm_removed_culture here")
    out.line("# (te_homeland_removal_monthly_effect): the homeland of every part that switched into that culture goes with it, so an old")
    out.line("# homeland never outlives its successor. It follows the chain: a part that is itself a result (cm_italian into cm_latin,")
    out.line("# Corsican into cm_italian) takes the parts that switched into it with it, written in place under its own branch")
    out.line("# (an effect of its own, te_cmg_remove_parts_of_<culture>, until 2026-12-11).")
    out.line("# Not behind the rule: it is about map state.")
    with out.block("te_cmg_remove_switched_part_homelands"):
        for culture in cultures:
            with out.block("if"):
                with out.block("limit"):
                    out.line("global_var:te_cm_switched_%s ?= scope:te_cm_removed_culture" % culture)
                    out.line("is_homeland = cu:%s" % culture)
                out.line("remove_homeland = cu:%s" % culture)
                if culture in parts_of:
                    _write_remove_parts(out, culture, parts_of)


def _write_remove_parts(out: "_Script", result: str, parts_of: dict[str, list[str]], chain: tuple[str, ...] = ()) -> None:
    """The homeland of each part that switched into ``result``, removed where ``result``'s was just removed, and down the
    chain those of the parts that switched into a part that is itself a result (state region scope)."""
    if result in chain:
        raise ValueError("the switches run in a circle: %s" % " > ".join(chain + (result,)))
    out.line("# State region scope. The homeland of %s has just been removed here: so is that of each part that switched into it," % result)
    out.line("# and, down the chain, of the parts that switched into those.")
    for part in parts_of[result]:
        with out.block("if"):
            with out.block("limit"):
                out.line("global_var:te_cm_switched_%s ?= cu:%s" % (part, result))
                out.line("is_homeland = cu:%s" % part)
            out.line("remove_homeland = cu:%s" % part)
            if part in parts_of:
                _write_remove_parts(out, part, parts_of, chain + (result,))


def remove_parts_text(result: str, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """What follows the removal of ``result``'s homeland in te_cmg_remove_switched_part_homelands
    (``_write_remove_parts``), unindented."""
    out = _Script()
    _write_remove_parts(out, result, switched_into(cfg.MERGES if merges is None else merges))
    return out.text()


def cultures_below(result: str, merges: tuple[cfg.Merge, ...]) -> list[str]:
    """Every culture whose people can end up in ``result``: the cultures that switch into it, and down the chain the
    ones that switch into those (cm_latin: French, cm_italian, North Italian, Corsican ...), nearest first."""
    below = switched_into(merges)
    found: list[str] = []
    frontier = [result]
    while frontier:
        following = []
        for culture in frontier:
            for part in below.get(culture, ()):
                if part not in found and part != result:
                    found.append(part)
                    following.append(part)
        frontier = following
    return found


def _chain_order(merges: tuple[cfg.Merge, ...]) -> list[str]:
    """The results that can themselves switch, the lowest in a chain first (cm_italian before cm_latin), so one pass
    over them follows a chain to its end."""
    results = {merge.result for merge in merges}
    return [culture for culture in reversed(fervor_copy_order(merges)) if culture in results]


def own_traditions(culture: str, vanilla: dict, merges: tuple[cfg.Merge, ...]) -> list[str]:
    """The traditions a culture is defined with: vanilla's, or for a new result the ones every core part shares."""
    for merge in merges:
        if merge.new is not None and merge.result == culture:
            parts = lead_parts(merge)
            shared = own_traditions(parts[0].cultures[0], vanilla, merges)
            for part in parts[1:]:
                have = own_traditions(part.cultures[0], vanilla, merges)
                shared = [t for t in shared if t in have]
            return shared
    body = vanilla.get(culture)
    return _list(_fields(body), "traditions") if body is not None else []


def carried_traditions(vanilla: dict, merges: tuple[cfg.Merge, ...]) -> dict[tuple[str, str], list[str]]:
    """(merge key, part) -> the traditions the part gives the merge's result when it switches: its own and the ones it
    took from its own parts (cm_east_slavic passes Russian's on into Pan-Slavic), less what the result is defined
    with. Only the parts ``cfg.carries_traditions`` names; a pair with nothing to give is left out."""

    def all_of(culture: str, seen: tuple[str, ...] = ()) -> list[str]:
        found = list(own_traditions(culture, vanilla, merges))
        if culture in seen:
            return found
        for merge in merges:
            if merge.result != culture:
                continue
            for part in _joinable_slot_cultures(merge):
                if cfg.carries_traditions(merge, part):
                    found.extend(t for t in all_of(part, seen + (culture,)) if t not in found)
        return found

    carried: dict[tuple[str, str], list[str]] = {}
    for merge in merges:
        have = own_traditions(merge.result, vanilla, merges)
        for part in _joinable_slot_cultures(merge):
            if cfg.carries_traditions(merge, part):
                gives = [t for t in all_of(part) if t not in have]
                if gives:
                    carried[(merge.key, part)] = gives
    return carried


def _write_dead_primary_effects(out: "_Script", vanilla: dict, merges: tuple[cfg.Merge, ...]) -> None:
    """The effects behind removing a switched part from the primary cultures (owner, 2026-11-09):
    ``te_cmg_resolve_switched_result``, ``te_cmg_strip_untouched_results`` and ``te_cmg_carry_traditions``."""
    out.line()
    out.line("# Any scope; scope:te_cm_switched_result = the culture a part switched into. Follows the chain to the culture")
    out.line("# its people are in now: North Italian switched into cm_italian, and cm_italian into cm_latin, so the answer is")
    out.line("# cm_latin. The lowest result first, so one pass reaches the end. Without it the monthly upkeep would give a")
    out.line("# country cm_italian back each month after removing it.")
    with out.block("te_cmg_resolve_switched_result"):
        chain = _chain_order(merges)
        if not chain:
            out.line("# no result of this roster is a part of another merge")
        for culture in chain:
            with out.block("if"):
                with out.block("limit"):
                    out.line("has_global_variable = te_cm_switched_%s" % culture)
                    out.line("scope:te_cm_switched_result ?= cu:%s" % culture)
                out.line("global_var:te_cm_switched_%s = { save_temporary_scope_as = te_cm_switched_result }" % culture)

    out.line()
    out.line("# Country scope. Monthly and on formation, with no rule gate (te_cm_strip_on_action). A formable's definition lists")
    out.line("# the merged cultures beside their parts, so that a country whose parts are gone can still form it, and forming a")
    out.line("# tag adds every culture its definition lists. So a country can be handed a merged culture it has no claim to, and")
    out.line("# it is taken off again here, unless it is the country's only primary culture:")
    out.line("#   - the merge never began (te_cmg_<m>_untouched): the culture has no people anywhere;")
    out.line("#   - or the merge did begin, but this country is not its starter, has never converted for it (te_cm_converted_<m>,")
    out.line("#     set where te_cm_convert_part gives the culture: R34), has no pops of the culture, and has none of the switched")
    out.line("#     cultures that end in it as a primary culture (Romania, formed while France runs the Latin merge and Romanian")
    out.line("#     has not joined: review, 2026-11-09). The last test is the monthly upkeep's own reason to give the culture, so")
    out.line("#     the two never undo each other; once that part has left, a culture with no people here goes too.")
    out.line("# te_cm_chk_strip_verify and te_cm_chk_strip are the TEMPORARY self-check cm_untouched_stripped: the verdict on the")
    out.line("# country's next pass, before anything is taken off again.")
    with out.block("te_cmg_strip_untouched_results"):
        out.line("te_cm_chk_strip_verify = yes")
        for merge in merges:
            if merge.new is None:
                continue
            with out.block("if"):
                with out.block("limit"):
                    out.line(_result_exists(merge))
                    out.line("country_has_primary_culture = cu:%s" % merge.result)
                    with out.block("OR"):
                        out.line("te_cmg_%s_untouched = yes" % merge.key)
                        with out.block("NOR"):
                            out.line("has_variable = te_cm_started_%s" % merge.key)
                            out.line("has_variable = te_cm_converted_%s" % merge.key)
                            out.line("culture_percent_country = { target = cu:%s value > 0 }" % merge.result)
                            for culture in cultures_below(merge.result, merges):
                                with out.block("AND"):
                                    out.line("has_global_variable = te_cm_switched_%s" % culture)
                                    out.line("country_has_primary_culture = cu:%s" % culture)
                    out.line("any_primary_culture = { NOT = { this = cu:%s } }" % merge.result)
                out.line("remove_primary_culture = cu:%s" % merge.result)
                out.line("te_cm_chk_strip = { CULTURE = %s }" % merge.result)

    carried = carried_traditions(vanilla, merges)
    out.line()
    out.line("# Any scope. Once a month, with no rule gate (te_cm_fervor_on_action): a merged culture takes the traditions of the")
    out.line("# core parts that have switched into it (owner, 2026-11-09), so the acceptance a part's tradition gave other")
    out.line("# cultures doesn't end when the part leaves the primary cultures. Not an optional part's, nor the pairs in")
    out.line("# culture_merges_config.TRADITIONS_NOT_CARRIED. A result that is itself a part passes on what it took. Guarded,")
    out.line("# so it adds each tradition once; te_cm_chk_traditions is the TEMPORARY self-check cm_tradition_carried.")
    with out.block("te_cmg_carry_traditions"):
        for (key, part), traditions in carried.items():
            result = merge_by_key_in(merges, key).result
            for tradition in traditions:
                with out.block("if"):
                    with out.block("limit"):
                        out.line("global_var:te_cm_switched_%s ?= cu:%s" % (part, result))
                        out.line("cu:%s = { NOT = { has_discrimination_trait = %s } }" % (result, tradition))
                    out.line("cu:%s = { add_tradition_trait = %s }" % (result, tradition))
                    out.line("set_local_variable = { name = te_cm_trad_added value = 1 }")
        out.line("te_cm_chk_traditions = yes")


def merge_by_key_in(merges: tuple[cfg.Merge, ...], key: str) -> cfg.Merge:
    for merge in merges:
        if merge.key == key:
            return merge
    raise KeyError(key)


def definition_additions(inventory: dict, merges: tuple[cfg.Merge, ...] | None = None) -> dict[str, list[str]]:
    """Vanilla formable tag -> the merged cultures its definition gains, for each tag that owns no state at the 1836
    start and lists a part. A part's new results all the way up its chain (North Italian: cm_italian and cm_latin); an
    absorb merge's result is a vanilla culture with people of its own, never added (forming the tag would hand it out)."""
    merges = cfg.MERGES if merges is None else merges
    new_results = {merge.result for merge in merges if merge.new is not None}
    parts = set(inventory["parts"])
    additions: dict[str, list[str]] = {}
    for tag, formable in inventory["formables"].items():
        if formable["exists_at_start"]:
            continue
        gains: list[str] = []
        for culture in formable["cultures"]:
            if culture not in parts:
                continue
            for successor in sorted(cfg.successors_of(culture)):
                if successor in new_results and successor not in formable["cultures"] and successor not in gains:
                    gains.append(successor)
        if gains:
            additions[tag] = gains
    return additions


MOD_DEFINITIONS = Path("common/country_definitions/te_formable_countries.txt")
MOD_FORMATIONS = Path("common/country_formation/te_formable_countries.txt")


def mod_formable_definitions(root: Path = ROOT) -> dict[str, list[str]]:
    """The mod's own formables (bare entries of its country_formation file) -> their definition's ``cultures`` list.
    The definitions are hand-written; ``mod_definition_gaps`` says what they lack."""
    formables = [
        tag for tag, _tokens in primary_reads._top_blocks((root / MOD_FORMATIONS).read_text(encoding="utf-8-sig"))
        if re.fullmatch(r"[A-Z0-9]{3}", tag)
    ]
    definitions = {
        tag: primary_reads._list_field(tokens, "cultures") or []
        for tag, tokens in primary_reads._top_blocks((root / MOD_DEFINITIONS).read_text(encoding="utf-8-sig"))
    }
    return {tag: definitions[tag] for tag in formables if tag in definitions}


def mod_definition_gaps(root: Path = ROOT, merges: tuple[cfg.Merge, ...] | None = None) -> dict[str, list[str]]:
    """Mod formable tag -> the merged cultures its definition should list and does not: every new result a listed
    part can become, as ``definition_additions`` gives vanilla's tags. Empty when the file is right."""
    merges = cfg.MERGES if merges is None else merges
    new_results = {merge.result for merge in merges if merge.new is not None}
    parts = set(primary_reads.part_cultures(merges))
    gaps: dict[str, list[str]] = {}
    for tag, cultures in mod_formable_definitions(root).items():
        missing: list[str] = []
        for culture in cultures:
            if culture in parts:
                missing.extend(
                    s for s in sorted(cfg.successors_of(culture))
                    if s in new_results and s not in cultures and s not in missing
                )
        if missing:
            gaps[tag] = missing
    return gaps


def render_definitions(inventory: dict | None = None) -> str:
    """``INJECT`` blocks that add the merged cultures to each vanilla formable's ``cultures`` list. The engine appends an
    injected list to vanilla's, so a block lists only the additions: restating vanilla's cultures listed each twice, and
    forming the tag gave the country every copy (Arabia, 2042 in the owner's game, 2026-12-06)."""
    inventory = primary_reads.load() if inventory is None else inventory
    out = _Script()
    out.line(HEADER)
    out.line("#")
    out.line("# Forming a country needs a primary culture from its definition's list, and vanilla's lists name the parts of the")
    out.line("# culture merges. A part that has switched leaves a country's primary cultures (te_cm_monthly_switched_culture), so")
    out.line("# each list gains the merged cultures its parts become (owner, 2026-11-09): a Germany that is only German can still")
    out.line("# form the Holy Roman Empire. Only tags that own no state at the 1836 start, so no country begins with a merged")
    out.line("# culture that has no people; a start tag (RUS, PRU, GBR) is left as vanilla has it, so a country that has only")
    out.line("# the merged culture cannot re-form one. The engine appends an injected `cultures` list to vanilla's, so each block")
    out.line("# lists only the merged cultures: until 2026-12-06 the blocks restated vanilla's list as well, and a country that")
    out.line("# formed the tag got each vanilla culture twice (Arabia's four, Germany's two). The self-check cm_definition_inject")
    out.line("# reads one tag. Forming adds every listed culture, so te_cmg_strip_untouched_results takes a merged culture whose")
    out.line("# merge never began off again.")
    for tag, gains in definition_additions(inventory).items():
        out.line()
        with out.block("INJECT:%s" % tag):
            out.line("cultures = { %s }" % " ".join(gains))
    return out.text()


def trigger_override_additions(inventory: dict, merges: tuple[cfg.Merge, ...] | None = None) -> dict[str, list[str]]:
    """Restated vanilla trigger -> the cultures added to its list: every culture a listed part can become."""
    merges = cfg.MERGES if merges is None else merges
    parts = set(inventory["parts"])
    additions: dict[str, list[str]] = {}
    for name in ledger.TRIGGER_OVERRIDES:
        listed = inventory["trigger_lists"][name]["cultures"]
        left_out = ledger.TRIGGER_OVERRIDE_LEFT_OUT.get(name, ())
        gains: list[str] = []
        for culture in listed:
            if culture in parts:
                gains.extend(c for c in sorted(cfg.successors_of(culture))
                             if c not in listed and c not in gains and c not in left_out)
        additions[name] = gains
    return additions


def render_vanilla_triggers(inventory: dict | None = None) -> str:
    """Bare copies of the vanilla triggers in ``ledger.TRIGGER_OVERRIDES``, the merged cultures added."""
    inventory = primary_reads.load() if inventory is None else inventory
    new_results = {merge.result for merge in cfg.MERGES if merge.new is not None}
    out = _Script()
    out.line(HEADER)
    out.line("#")
    out.line("# VANILLA OVERRIDE. Each trigger here is vanilla's own, restated with the merged cultures beside the parts it")
    out.line("# lists (owner, 2026-11-09: a small helper is worth overriding, a whole journal entry is not), so a country whose")
    out.line("# parts have left its primary cultures still passes. This file sorts before vanilla's, and the first bare")
    out.line("# definition of a scripted trigger wins (scripting_best_practices.md, Load Order, fact 3); the engine logs one")
    out.line("# `Duplicated key` line per trigger at load, naming vanilla's copy. Vanilla's list is read from")
    out.line("# culture_merge_primary_reads.json, whose scan fails if the trigger becomes anything but a plain list.")
    for name, gains in trigger_override_additions(inventory).items():
        entry = inventory["trigger_lists"][name]
        out.line()
        out.line("# vanilla: %s" % entry["file"])
        with out.block(name):
            with out.block("OR"):
                for culture in entry["cultures"]:
                    out.line("country_has_primary_culture = cu:%s" % culture)
                for culture in gains:
                    if culture in new_results:
                        # A game begun before the culture was added has no object for it (te_cmg_<m>_is_candidate).
                        out.line("AND = { exists = cu:%s country_has_primary_culture = cu:%s }" % (culture, culture))
                    else:
                        out.line("country_has_primary_culture = cu:%s" % culture)
    return out.text()


_PRIMARY_LINE = re.compile(r"^(\t+)country_has_primary_culture = cu:(\w+)\s*(?:#.*)?$")


def restate_with_result(name: str, text: str, result: str, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """Vanilla's text of one entity with ``result`` added to every list of primary-culture tests that names the
    merge's core cultures: one line after the list's last, guarded by ``exists`` (in a game begun before the culture
    was added, ``country_has_primary_culture = cu:<it>`` holds for every country). Raises unless each such list sits
    directly in an ``OR`` and names every core slot of the merge: anywhere else the added line would change what the
    block means."""
    merges = cfg.MERGES if merges is None else merges
    merge = next(m for m in merges if m.result == result)
    core = [set(slot.cultures) for slot in merge.core]
    mine = {c for slot in merge.core + merge.optional for c in slot.cultures}
    lines = text.split("\n")
    out: list[str] = []
    added = 0
    index = 0
    while index < len(lines):
        match = _PRIMARY_LINE.match(lines[index])
        if not match:
            out.append(lines[index])
            index += 1
            continue
        end = index
        cultures = []
        while end < len(lines) and _PRIMARY_LINE.match(lines[end]):
            cultures.append(_PRIMARY_LINE.match(lines[end]).group(2))
            end += 1
        out.extend(lines[index:end])
        if mine.intersection(cultures):
            indent = match.group(1)
            opener = next(line for line in reversed(lines[:index]) if line.strip() and not line.startswith(indent))
            if opener.strip() != "OR = {" or not all(slot.intersection(cultures) for slot in core):
                raise ValueError("%s tests %s outside a plain OR of the %s merge's core cultures" % (name, cultures, merge.key))
            out.append("%sAND = { exists = cu:%s country_has_primary_culture = cu:%s }" % (indent, result, result))
            added += 1
        index = end
    if not added:
        raise ValueError("%s names no culture of the %s merge" % (name, merge.key))
    return "\n".join(out)


def restate_for_nation(name: str, text: str, part: str) -> str:
    """Vanilla's text of one entity with each test for ``part`` as a primary culture widened to "or the merged culture,
    with the capital in a homeland of the part" (``ledger.nation_results``). The test becomes an ``OR`` in its place,
    which means the same wherever it stands. The ``exists`` guard is ``restate_with_result``'s. Raises if the entity
    names the part in any other way, or not at all."""
    results = ledger.nation_results(part)
    if not results:
        raise ValueError("%s: no merged culture of %s can be told by its capital" % (name, part))
    out: list[str] = []
    for line in text.split("\n"):
        match = _PRIMARY_LINE.match(line)
        if not match or match.group(2) != part:
            if re.search(r"\bcu:%s\b" % re.escape(part), line):
                raise ValueError("%s names %s outside a plain primary-culture test: %s" % (name, part, line.strip()))
            out.append(line)
            continue
        indent = match.group(1)
        out += [indent + "OR = {", "\t" + line]
        for result, neighbors in results.items():
            shared = ""
            if neighbors:
                shared = " %s = { %s }" % ("NOR" if len(neighbors) > 1 else "NOT", " ".join("is_homeland = cu:%s" % c for c in neighbors))
            out += [
                indent + "\tAND = {",
                indent + "\t\texists = cu:%s" % result,
                indent + "\t\tcountry_has_primary_culture = cu:%s" % result,
                indent + "\t\tcapital ?= { state_region = { is_homeland = cu:%s%s } }" % (part, shared),
                indent + "\t}",
            ]
        out.append(indent + "}")
    if len(out) == len(text.split("\n")):
        raise ValueError("%s does not name %s" % (name, part))
    return "\n".join(out)


def render_government_types(inventory: dict | None = None) -> str:
    """``REPLACE`` copies of the vanilla government types in ``ledger.restated_government_types`` and
    ``ledger.nation_government_types``, in vanilla's order."""
    inventory = primary_reads.load() if inventory is None else inventory
    out = [HEADER, "#"]
    out += [
        "# VANILLA OVERRIDE. A government type carries the ruler's title, and vanilla keys some on a culture: a German",
        "# empire's monarch is a Kaiser because North or South German is a primary culture. Those cultures leave the primary",
        "# cultures once they have switched into the merged one (te_cm_monthly_switched_culture), so each type here is",
        "# vanilla's own, restated with the merged culture beside the parts (owner, 2026-11-09). A type that names every core",
        "# culture of a merge takes the merged culture as it is (culture_merge_primary_ledger.restated_government_types): the",
        "# title belonged to the whole merged people already. A type that names one nation of a merge takes it only with the",
        "# capital in a homeland of that nation, and of no other people of the merge (nation_government_types, #1564): a Latin",
        "# France stays a French Third Republic and a Latin Spain never becomes one. A REPLACE, not a sibling type: the",
        "# engine takes the first type whose `possible` holds, and vanilla lists the dual monarchy and the crown lands before",
        "# gov_kaiser, so a copy in a file of its own would take them. A REPLACE keeps vanilla's place. Vanilla's text is read",
        "# from culture_merge_primary_reads.json; another mod's INJECT into one of these types is lost (every INJECT applies",
        "# before a plain REPLACE).",
    ]
    whole = ledger.restated_government_types(inventory)
    nations = ledger.nation_government_types(inventory)
    for name, entry in inventory["government_types"].items():
        if name not in whole and name not in nations:
            continue
        text = entry["text"]
        if name in nations:
            text = restate_for_nation(name, text, nations[name])
        for result in whole.get(name, ()):
            text = restate_with_result(name, text, result)
        head, rest = text.split("\n", 1)
        if not re.fullmatch(r"%s\s*=\s*\{" % re.escape(name), head.strip()):
            raise ValueError("%s does not open as `%s = {`" % (name, name))
        rest = re.sub(r"(?m)^ +(?=\t)", "", rest)  # vanilla has a stray space before a tab, which the tab check refuses
        out += ["", "# vanilla: %s" % entry["file"], "REPLACE:%s = {" % name, rest]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# Starting a merge: values, bars, buttons, journal entries and their loc
# ---------------------------------------------------------------------------

# The merges' shared icon (icon_prompts.py, category journal_entry_shared, #1508); until then they borrowed
# vanilla's waving flag, the icon of Russification and the cultural renaissances.
JE_ICON = "gfx/interface/icons/event_icons/je_te_culture_merge.dds"
# The journal section (common/journal_entry_groups/00_a_te_journal_entry_groups.txt).
JE_GROUP = "je_group_te_systems"
# The technology that opens each tier (te_cm_tier_tech_<tier> in te_culture_merge_triggers.txt).
TIER_TECH = {1: "pan-nationalism", 2: "mass_media", 3: "television", 4: "universal_translation"}
# The tier whose technology makes a country a candidate, for every merge: the entry shows and the census counts the
# years together from Pan-nationalism, whatever the start tier (cross-family spec section 5). The start tier's own
# technology stays in can_start, can_join and carrying a complete merge on.
CANDIDATE_TIER = 1


def _lines(write) -> list[str]:
    """The lines a writer function produces, relative to a block's indentation."""
    sub = _Script()
    write(sub)
    return sub.lines


def _names(cultures) -> str:
    """Loc splices read as a list: ``$a$``, ``$a$ and $b$``, ``$a$, $b$ and $c$``."""
    names = ["$%s$" % c for c in cultures]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _part_label(part: cfg.Part) -> str:
    """A slot named in a list of parts: its first culture, then any alternatives, ``$yankee$ (or $cm_american$)``."""
    first = "$%s$" % part.cultures[0]
    if len(part.cultures) == 1:
        return first
    return "%s (or %s)" % (first, _either(part.cultures[1:]))


def _part_labels(parts) -> str:
    """Slots read as a list, each with its alternatives: ``$british$ and $yankee$ (or $cm_american$)``."""
    labels = [_part_label(part) for part in parts]
    if len(labels) <= 1:
        return "".join(labels)
    return ", ".join(labels[:-1]) + " and " + labels[-1]


def _either(cultures) -> str:
    """Loc splices as alternatives: ``$a$``, ``$a$ or $b$``, ``$a$, $b$ or $c$``."""
    names = ["$%s$" % c for c in cultures]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " or " + names[-1]


def _joinable_core(merge: cfg.Merge) -> list[str]:
    """The core cultures a starter can bring in: every one except an absorb merge's result."""
    return [c for c in _core_cultures(merge) if not _is_absorb_result(merge, c)]


def _write_lowest(out: "_Script", key: str, name: str, cultures: list[str]) -> None:
    """A script value: the smallest result share among those of ``cultures`` that joined and haven't switched.

    0 until one of them has joined (a merge that has started but brought nothing in has no progress, not
    full progress); 1 when every part that joined has switched; a joined part Task 6's census hasn't
    measured yet counts as 0."""
    with out.block(name):
        out.line("value = 0")
        with out.block("if"):
            with out.block("limit"):
                with out.block("OR"):
                    for culture in cultures:
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
            out.line("value = 1")
            for culture in cultures:
                with out.block("if"):
                    with out.block("limit"):
                        out.line("global_var:te_cm_joined_%s_%s ?= 1" % (key, culture))
                        out.line("NOT = { has_global_variable = te_cm_switched_%s }" % culture)
                    with out.block("if"):
                        out.line("limit = { has_global_variable = te_cm_dom_%s_%s }" % (key, culture))
                        out.line("max = global_var:te_cm_dom_%s_%s" % (key, culture))
                    with out.block("else"):
                        out.line("max = 0")


def render_values(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """Per merge, the progress the entry's bar shows (country scope, the starter), and the counts the
    start conditions show.

    ``lowest_dom``: the smallest result share (te_cm_dom_<m>_<c>, Task 6's) among the core parts
    that joined and haven't switched, which is what completes the merge; ``lowest_dom_all`` the same
    over every part that joined, optional and late ones too, which is what is left once the merge
    is complete and a late part is still converting. ``progress`` is the first while the merge runs
    and the second once it is complete, over te_cm_switch_share, capped at 1; ``bar_pct`` is the
    bar's 0 to 100. ``<c>_years_so_far`` is a core culture's years together (tiers 1b and 2) up to
    what its tier asks for, and ``wait_years_so_far`` the years a merge with a core wait has waited:
    each 0 while the census hasn't set its counter, which a loc ``Var`` read can't guard.
    """
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    for merge in merges:
        key = merge.key
        out.line()
        out.line("# ---- %s ----" % key)
        out.line()
        out.line("# Country scope (the starter). The smallest result share among the core parts of the %s merge that joined and" % key)
        out.line("# haven't switched: 0 until one has joined, 1 once every joined one has switched.")
        # A threshold merge has no core: every culture that joined stands for it.
        _write_lowest(out, key, "te_cmg_%s_lowest_dom" % key,
                      _joinable_slot_cultures(merge) if is_threshold(merge) else _joinable_core(merge))
        out.line()
        out.line("# Country scope (the starter). The same over every part that joined, optional and late ones included.")
        _write_lowest(out, key, "te_cmg_%s_lowest_dom_all" % key, _joinable_slot_cultures(merge))
        out.line()
        out.line("# Country scope. How far the %s merge is from its switch, 0 to 1: the lowest result share over the share at" % key)
        out.line("# which the rest of a part switches. The core's while it runs; once it is complete (state 2) the lowest among")
        out.line("# the parts still converting, which are the late ones.")
        with out.block("te_cmg_%s_progress" % key):
            out.line("value = 0")
            with out.block("if"):
                out.line("limit = { global_var:te_cm_state_%s ?= 2 }" % key)
                out.line("value = te_cmg_%s_lowest_dom_all" % key)
                out.line("divide = te_cm_switch_share")
                out.line("max = 1")
            with out.block("else"):
                out.line("value = te_cmg_%s_lowest_dom" % key)
                out.line("divide = te_cm_switch_share")
                out.line("max = 1")
        out.line()
        out.line("# Country scope. The same, 0 to 100, for the bar.")
        with out.block("te_cmg_%s_bar_pct" % key):
            out.line("value = te_cmg_%s_progress" % key)
            out.line("multiply = 100")
        tiers = {c: cfg.derive_tier(merge, c, vanilla, merges) for c in slot_cultures(merge)}
        for culture in counted_cultures(merge, tiers):
            counter = "te_cm_years_%s_%s" % (key, culture)
            out.line()
            out.line("# Country scope. The years %s pops have been held and accepted together for the %s merge, up to the" % (culture, key))
            out.line("# %s its tier asks for: the figure its start condition shows. 0 before the census sets the counter." % years_for(merge, tiers[culture]))
            with out.block(years_so_far_value(key, culture)):
                out.line("value = 0")
                with out.block("if"):
                    out.line("limit = { has_variable = %s }" % counter)
                    out.line("value = var:%s" % counter)
                    out.line("max = %s" % years_for(merge, tiers[culture]))
        if core_waits(merge):
            counter = "te_cm_wait_years_%s" % key
            out.line()
            out.line("# Country scope. The years the %s merge has waited on a vanilla entry (the census stops at" % key)
            out.line("# te_cm_wait_cap_years), for its wait condition and status row. 0 before the census sets the counter.")
            with out.block(wait_years_so_far_value(key)):
                out.line("value = 0")
                with out.block("if"):
                    out.line("limit = { has_variable = %s }" % counter)
                    out.line("value = var:%s" % counter)
        for culture in optional_cultures(merge):
            # A threshold merge's reference is the qualifying cultures' average (te_cm_sol_ref_<m>), not the best-off core.
            hi = ("te_cm_sol_ref_%s" if is_threshold(merge) else "te_cm_sol_hi_%s") % key
            own = "te_cm_sol_%s_%s" % (key, culture)
            out.line()
            out.line("# Country scope. The standard-of-living gap %s's own gate reads (te_cm_sol_gate_part): how far it lived" % culture)
            out.line("# below the best-off core culture at the last census, 0 at or above it, for the entry's description. 0 without")
            out.line("# the figures.")
            with out.block(optional_sol_gap_value(merge, culture)):
                out.line("value = 0")
                with out.block("if"):
                    with out.block("limit"):
                        out.line("has_variable = %s" % hi)
                        out.line("has_variable = %s" % own)
                    out.line("value = var:%s" % hi)
                    out.line("subtract = var:%s" % own)
                    out.line("min = 0")
    return out.text()


def render_bars(merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """One scripted progress bar per merge, 0 to 100. The entry's monthly pulse sets it."""
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    for merge in merges:
        out.line()
        with out.block("te_cmg_%s_bar" % merge.key):
            out.line('name = "te_cm_bar_name"')
            out.line('desc = "te_cm_bar_desc"')
            out.line("default_green = yes")
            out.line("start_value = 0")
            out.line("min_value = 0")
            out.line("max_value = 100")
    return out.text()


def render_buttons(merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """One start button per merge. Visible while the merge is idle; possible when the country can start
    it (each condition its own custom_tooltip, in te_cmg_<m>_can_start); the AI presses it at once."""
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    out.line()
    out.line("# The AI starts a merge as soon as it qualifies (spec section 4: the merge has no direct cost, so there is")
    out.line("# nothing to weigh). A human sees the same button on the merge's journal entry.")
    for merge in merges:
        key = merge.key
        out.line()
        with out.block("te_cmg_start_%s_button" % key):
            out.line('name = "te_cmg_start_%s_button"' % key)
            out.line('desc = "te_cmg_start_%s_button_desc"' % key)
            with out.block("visible"):
                out.line(_state_idle(key))
            out.line("ai_chance = { value = 100 }")
            with out.block("possible"):
                with out.block("custom_tooltip"):
                    out.line("text = te_cm_tt_rule_on")
                    out.line("te_cm_system_enabled = yes")
                if merge.cross_family:
                    with out.block("custom_tooltip"):
                        out.line("text = te_cm_tt_cross_rule_on")
                        out.line("te_cm_cross_family_on = yes")
                out.line("te_cmg_%s_can_start = yes" % key)
            with out.block("effect"):
                with out.block("custom_tooltip"):
                    out.line("text = te_cmg_start_%s_effect_tt" % key)
                    out.line(start_call(merge, merges))
    return out.text()


@dataclass
class Row:
    """One line of an entry's status text: the loc key, the lines of its trigger, and its text.

    ``text`` is None for a shared phrase (a hand-written ``te_cm_*`` key)."""

    key: str
    lines: list[str]
    text: str | None = None


def _negated(lines: list[str]) -> list[str]:
    return ["NOT = {"] + ["\t" + line for line in lines] + ["}"]


def running_gate_lines(merge: cfg.Merge) -> list[str]:
    """The starter-side conditions a running merge converts under (the whole-merge stall): every core slot met, and the
    standard-of-living gap open; for a threshold merge, its run gate (te_cm_th_run_<m>, which the census shuts below
    te_cm_th_stall_share or a lost pillar and opens again at the start's figures; unset until the first census after
    the start, which counts as open). The yearly conversion and the entry's stalled rows both read these."""
    key = merge.key
    if is_threshold(merge):
        return ["NOT = { var:te_cm_th_run_%s ?= 0 }" % key]
    return ["te_cmg_%s_core_ok = yes" % key, "var:te_cm_sol_ok_%s ?= 1" % key]


def _stalled_rows(merge: cfg.Merge, tiers: dict, not_done: list[str], sv: str) -> list[Row]:
    """A running merge's starter whose conversion has stopped, and why (2026-12-13: Oghuz Turkic showed "The merge is
    running" for forty years while its gap kept every pop where it was). Each reads the variables the yearly conversion
    reads, from the last census: a core culture out of reach, the gap too wide, the gap closed but not yet counted, then
    the shared row for anything else (an absorbed result no longer accepted)."""
    key = merge.key
    base = "je_te_cm_%s_status_stalled_" % key
    stalled = ["te_cmg_%s_is_starter = yes" % key, "global_var:te_cm_state_%s ?= 1" % key] + not_done
    if is_threshold(merge):
        return _threshold_stalled_rows(merge, base, stalled, sv)
    rows = []
    for part in merge.core:
        unmet = _negated(_lines(lambda s, part=part: _write_routes(s, _slot_routes(merge, part, tiers))))
        for culture in part.cultures:
            held = "te_cm_held_%s_%s" % (key, culture)
            free = ["te_cmg_%s_%s_available = yes" % (key, culture), "NOT = { has_global_variable = te_cm_switched_%s }" % culture]
            rows.append(
                Row(
                    base + "hold_%s" % culture,
                    stalled + unmet + free + ["has_variable = %s" % held, "var:%s < te_cm_hold_open" % held],
                    "The merge is stalled: no constituent culture converts while $%s$ pops are out of reach. Our sphere holds "
                    "only [ROOT.GetCountry.MakeScope.Var('%s').GetValue|%%0] of them in their homeland, and %s is needed."
                    % (culture, held, sv.format("te_cm_hold_open", "%0")),
                )
            )
    sol_shut = _negated(["var:te_cm_sol_ok_%s ?= 1" % key])
    var = "[ROOT.GetCountry.MakeScope.Var('te_cm_sol_%s_" + key + "')%s]"
    rows.append(
        Row(
            base + "sol_wide",
            stalled + sol_shut + ["has_variable = te_cm_sol_gap_%s" % key, "var:te_cm_sol_gap_%s >= te_cm_sol_gap_open" % key],
            "The merge is stalled: no constituent culture converts while the core cultures' standards of living in their "
            "homelands are too far apart. %s pops are the best off, at %s, and %s pops the worst off, at %s. Conversion "
            "resumes once a yearly census finds the gap, now %s, under %s. Raising the worst-off culture's standard of "
            "living narrows it."
            % (var % ("best", ".GetCulture.GetName"), var % ("hi", ".GetValue|1"), var % ("worst", ".GetCulture.GetName"),
               var % ("lo", ".GetValue|1"), var % ("gap", ".GetValue|1"), sv.format("te_cm_sol_gap_open", "0")),
        )
    )
    # Under the open value with the gate shut: the next census opens it, as long as every core slot is met (R25).
    rows.append(
        Row(
            base + "sol_close",
            stalled + ["te_cmg_%s_core_ok = yes" % key] + sol_shut + ["has_variable = te_cm_sol_gap_%s" % key],
            "The merge is stalled, but the core cultures' standards of living are close enough now: the gap between the "
            "best and the worst off is %s, under %s. Conversion resumes at the next yearly census."
            % (var % ("gap", ".GetValue|1"), sv.format("te_cm_sol_gap_open", "0")),
        )
    )
    rows.append(Row("te_cm_status_stalled", stalled + ["NOT = {", "\tAND = {"]
                    + ["\t\t" + line for line in running_gate_lines(merge)] + ["\t}", "}"]))
    return rows


def _pillar_name(pillar: str) -> str:
    """A pillar's name for the player: its trait's own name (vanilla's loc for a language, heritage or family), or for a
    capstone's peer merge (``merge:<key>``) its result's."""
    if pillar.startswith("merge:"):
        return "$%s$" % cfg.merge_by_key(pillar.removeprefix("merge:")).result
    return "$%s$" % pillar


def _threshold_stalled_rows(merge: cfg.Merge, base: str, stalled: list[str], sv: str) -> list[Row]:
    """A running threshold merge whose run gate is shut (te_cm_th_run_<m> = 0), and why: the joined cultures' share
    of the roster, or a pillar, from the last census."""
    key = merge.key
    shut = ["var:te_cm_th_run_%s ?= 0" % key]
    var = "[ROOT.GetCountry.MakeScope.Var('{}').GetValue|%0]"
    rows = [
        Row(base + "share",
            stalled + shut + ["has_variable = %s" % run_share_var(key), "var:%s < te_cm_th_start_share" % run_share_var(key)],
            "The merge is stalled: no culture converts while the cultures that joined and are still held make up only %s "
            "of the roster's homeland population. It fell below %s, and conversion resumes at %s with every pillar met."
            % (var.format(run_share_var(key)), sv.format("te_cm_th_stall_share", "%0"), sv.format("te_cm_th_start_share", "%0"))),
    ]
    for index, pillar in enumerate(merge.threshold.pillars, start=1):
        rows.append(
            Row(base + "pillar_%d" % index,
                stalled + shut + ["has_variable = %s" % run_pillar_var(key, index),
                                  "var:%s < %s" % (run_pillar_var(key, index), merge.threshold.pillar_share)],
                "The merge is stalled: no culture converts while the %s cultures that joined and are still held make up only "
                "%s of their homeland population, and %s is needed."
                % (_pillar_name(pillar), var.format(run_pillar_var(key, index)), sv.format(merge.threshold.pillar_share, "%0"))))
    rows.append(Row("te_cm_status_stalled", stalled + shut))
    return rows


def threshold_status_rows(merge: cfg.Merge, base: str, sv: str) -> list[Row]:
    """An idle threshold merge's own rows, after its gate: the share of the roster that qualifies, then each pillar."""
    key = merge.key
    var = "[ROOT.GetCountry.MakeScope.Var('{}').GetValue|%0]"
    met = threshold_met_lines(merge)
    rows = [
        Row(base + "share", _negated(["AND = {"] + ["\t" + line for line in met[0]] + ["}"]),
            "The cultures that qualify hold %s of the roster's homeland population, and %s is needed to begin. A culture "
            "qualifies once our sphere holds most of its homeland, gives it $full_acceptance$ for %s years, and its standard "
            "of living is within %s of the qualifying cultures' average or above it."
            % (var.format(share_var(key)), sv.format("te_cm_th_start_share", "%0"), sv.format(years_for(merge, merge.threshold.tier), "0"),
               sv.format("te_cm_sol_gap_open", "0"))),
    ]
    for index, pillar in enumerate(merge.threshold.pillars, start=1):
        rows.append(
            Row(base + "pillar_%d" % index, _negated(["AND = {"] + ["\t" + line for line in met[index]] + ["}"]),
                "The %s cultures that qualify hold only %s of their homeland population, and every pillar of the merge needs "
                "%s to begin." % (_pillar_name(pillar), var.format(pillar_var(key, index)), sv.format(merge.threshold.pillar_share, "%0"))))
    return rows


def _core_sol_rows(merge: cfg.Merge, base: str, sol_shut: list[str], var: str, sv: str) -> list[Row]:
    """The core cultures' standard-of-living gap, the start's last measured condition: too wide, closed but not yet
    counted, else the shared row."""
    key = merge.key
    rows = []
    rows.append(
        Row(
            base + "sol_wide",
            sol_shut + ["has_variable = te_cm_sol_gap_%s" % key, "var:te_cm_sol_gap_%s >= te_cm_sol_gap_open" % key],
            "The core cultures live at standards of living too far apart: %s pops are the best off, at %s, and %s pops the "
            "worst off, at %s. The gap of %s must be under %s to begin."
            % (var % ("best", ".GetCulture.GetName"), var % ("hi", ".GetValue|1"), var % ("worst", ".GetCulture.GetName"),
               var % ("lo", ".GetValue|1"), var % ("gap", ".GetValue|1"), sv.format("te_cm_sol_gap_open", "0")),
        )
    )
    rows.append(
        Row(
            base + "sol_close",
            sol_shut + ["has_variable = te_cm_sol_gap_%s" % key],
            "The core cultures' standards of living are close enough now: the gap between the best and the worst off is %s, "
            "under %s. The next yearly census will count it." % (var % ("gap", ".GetValue|1"), sv.format("te_cm_sol_gap_open", "0")),
        )
    )
    rows.append(Row("te_cm_status_sol", sol_shut))
    return rows


def status_rows(merge: cfg.Merge, vanilla: dict, merges: tuple[cfg.Merge, ...]) -> list[Row]:
    """The rows of the status text in order; the first whose trigger holds is shown.

    Complete (every part that joined has switched), complete for its core with a late part still
    converting (after a paused row for a standing gate that fails), a running merge whose conversion has stopped (a core
    culture out of reach, the standard-of-living gap, else the shared row), running, then a complete merge carried on (a part
    this country brought in still converting, or one it could bring in), running under another country, then an
    idle merge's first failing condition: no longer a candidate, not yet measured, a component merge, the merge's
    own gate, each core slot (busy in another merge, not
    held, not accepted, not together long enough, a technology of its own tier missing), the
    standard-of-living gap, a vanilla wait, and last that the button is ready. The rule being off comes
    before all of them: is_candidate needs the rule, so a later row would never show, and a starter's
    merge pauses with it (review B, M1).
    """
    key = merge.key
    base = "je_te_cm_%s_status_" % key
    result = "$%s$" % merge.result
    tiers = {c: cfg.derive_tier(merge, c, vanilla, merges) for c in slot_cultures(merge)}
    sv = "[ROOT.GetCountry.MakeScope.ScriptValue('{}')|{}]"
    start = start_tier(merge, vanilla, merges)
    # The figure alone read as arbitrary (2026-11-08): hovering it gives the modifier's breakdown by source and what raises it.
    speed = "#tooltippable;tooltip:[GetPlayer.GetTooltipTag],te_cm_speed_tt $country_culture_merge_speed_mult$: %s#!" % sv.format(
        "te_cm_speed_display", "+%0")  # with its sign: the federal laws take from it
    complete = "The merge is complete: %s is the national culture across the sphere." % result
    # The starter's own rows, until its gold outcome has run (te_cm_done_<m>). After that a starter that carries the merge
    # on reads the carry rows, like any other country (owner, 2026-12-12).
    not_done = ["NOT = { has_variable = te_cm_done_%s }" % key]
    if takes_late_part(merge):
        complete += " Cultures that qualify later can still join."
    rows = [
        Row("te_cm_status_rule_off", _negated(["te_cm_system_enabled = yes"])),
    ]
    if merge.cross_family:
        rows.append(Row("te_cm_status_cross_rule_off", _negated(["te_cm_cross_family_on = yes"])))
    rows += [
        Row(
            base + "complete",
            ["te_cmg_%s_is_starter = yes" % key, "global_var:te_cm_state_%s ?= 2" % key, "te_cmg_%s_all_switched = yes" % key]
            + not_done,
            complete,
        ),
    ]
    # A standing gate that fails pauses a running or complete merge whole (cfg.Gate): before the late and running rows,
    # which would otherwise report a merge that converts nothing as under way.
    if standing_gate(merge):
        rows.append(
            Row(
                base + "paused",
                ["OR = {", "\tte_cmg_%s_is_starter = yes" % key, "\tte_cmg_%s_carries_on = yes" % key, "}"]
                + _negated([_gate_ok(merge)]),
                "The merge is paused: no constituent culture joins or converts until this holds again. %s"
                % _sentence(merge.gate.clause),
            )
        )
    rows += [
        Row(
            base + "late",
            ["te_cmg_%s_is_starter = yes" % key, "global_var:te_cm_state_%s ?= 2" % key] + not_done,
            "The merge is complete for its core cultures, and %s is their national culture. A culture that joined later is still "
            "converting: in its homeland %s holds %s of the pops, and at %s every remaining pop of that culture switches. %s."
            % (result, result, sv.format("te_cmg_%s_lowest_dom_all" % key, "%0"), sv.format("te_cm_switch_share", "%0"), speed),
        ),
    ]
    # A running merge whose conversion has stopped says why, before the running row would report it as under way.
    rows += _stalled_rows(merge, tiers, not_done, sv)
    rows += [
        Row(
            base + "running",
            ["te_cmg_%s_is_starter = yes" % key] + not_done,
            "The merge is running. In the homeland of the least converted constituent culture, %s holds %s of the pops; at %s "
            "every remaining pop of that culture switches. %s."
            % (result, sv.format("te_cmg_%s_lowest_dom" % key, "%0"), sv.format("te_cm_switch_share", "%0"), speed),
        ),
        # A complete merge belongs to no one (owner, 2026-12-12): a country converting a culture it brought in, then one
        # that could bring one in. Before "elsewhere", which a complete merge's other countries also meet.
        Row(
            base + "carry_driving",
            ["te_cmg_%s_drives_any = yes" % key],
            "The merge is complete for its core cultures, and %s is their national culture. A culture that joined under us "
            "is still converting in our sphere; the list below gives its progress. %s." % (result, speed),
        ),
        Row(
            base + "carry_open",
            ["te_cmg_%s_carries_on = yes" % key],
            "The merge is complete, and %s is a national culture. A culture listed below that qualifies here joins under "
            "us at the next yearly census, and our sphere converts it from then on." % result,
        ),
        Row("te_cm_status_elsewhere", ["te_cmg_%s_has_other_starter = yes" % key]),
        Row("te_cm_status_not_candidate", _negated(["te_cmg_%s_is_candidate = yes" % key])),
        Row("te_cm_status_unmeasured", _negated(["has_variable = %s" % (
            share_var(key) if is_threshold(merge) else "te_cm_ok_%s_%s" % (key, _core_cultures(merge)[0]))])),
    ]
    # A component merge that hasn't finished comes before any slot: its result isn't available to join until it has.
    for component in merge.components:
        rows.append(
            Row(
                base + "component_%s" % component,
                _negated(["global_var:te_cm_state_%s ?= 2" % component]),
                "The %s merge has to finish first." % _names([merge_by_key(component).result]),
            )
        )
    # The merge's own precondition comes before the slots: it is the history that keeps these peoples apart, and a slot's
    # hold or acceptance row would hide it (owner, 2026-11-09).
    if merge.gate:
        rows.append(Row(base + "gate", _negated([_gate_ok(merge)]), merge.gate.why))
    for index, part in enumerate(merge.core, start=1):
        unmet = _negated(_lines(lambda s, part=part: _write_routes(s, _slot_routes(merge, part, tiers))))
        # A slot that only another merge's result fills is waiting for that merge, not taken by it (review B, M8).
        if all(any(o is not merge and o.result == c for o in merges) for c in part.cultures):
            busy_text = "%s is still forming in its own merge, which has to finish first." % _either(part.cultures)
        else:
            busy_text = "%s pops are already part of another merge, which has to finish with them first." % _either(part.cultures)
        rows.append(
            Row(
                base + "busy_%d" % index,
                unmet + ["NOR = {"] + ["\tte_cmg_%s_%s_available = yes" % (key, c) for c in part.cultures] + ["}"],
                busy_text,
            )
        )
        for culture in part.cultures:
            tier = tiers[culture]
            free = ["te_cmg_%s_%s_available = yes" % (key, culture), "NOT = { has_global_variable = te_cm_switched_%s }" % culture]
            held = "te_cm_held_%s_%s" % (key, culture)
            ok = "te_cm_ok_%s_%s" % (key, culture)
            rows.append(
                Row(
                    base + "hold_%s" % culture,
                    unmet + free + ["has_variable = %s" % held, "var:%s < te_cm_hold_open" % held],
                    "$%s$ pops are out of reach: our sphere holds only [ROOT.GetCountry.MakeScope.Var('%s').GetValue|%%0] of them "
                    "in their homeland, and %s is needed." % (culture, held, sv.format("te_cm_hold_open", "%0")),
                )
            )
            # Accepted is vanilla's Full Acceptance (R39); the status names are spliced, so the mod's own names for them
            # (replace/ calls acceptance_status_4 Provisional Acceptance) show as the pop panel shows them.
            if tier == 2:
                accept_text = (
                    "$%s$ pops are not accepted highly enough where many of them live: their acceptance in our sphere is "
                    "below %s, beyond the $full_acceptance$ a more closely related culture needs." % (culture, sv.format("te_cm_accept_high_open", "0"))
                )
            else:
                accept_text = (
                    "$%s$ pops are not fully accepted where many of them live: their acceptance in our sphere is below "
                    "$full_acceptance$ (%s), and $second_rate_citizen$ is not enough." % (culture, sv.format("te_cm_accept_open", "0"))
                )
            rows.append(
                Row(
                    base + "accept_%s" % culture,
                    unmet + free + ["has_variable = %s" % ok, "var:%s = 0" % ok],
                    accept_text,
                )
            )
            if tier > 1:
                years = "te_cm_years_%s_%s" % (key, culture)
                needed = "te_cm_years_tier2" if tier == 2 else "te_cm_years_tier3"
                rows.append(
                    Row(
                        base + "years_%s" % culture,
                        unmet + free + ["var:%s ?= 1" % ok, "has_variable = %s" % years,
                                        "NOT = { te_cmg_%s_%s_years_met = yes }" % (key, culture)],
                        "$%s$ pops have not been held and accepted together long enough: [ROOT.GetCountry.MakeScope.Var('%s').GetValue|0] "
                        "of %s years."
                        % (culture, years, sv.format(needed, "0")),
                    )
                )
            if tier != start:
                rows.append(
                    Row(
                        base + "tech_%s" % culture,
                        unmet + free + ["NOT = { te_cm_tier_tech = { TIER = %d } }" % tier],
                        "$%s$ pops need $%s$ as well." % (culture, TIER_TECH[tier]),
                    )
                )
    # The gap's two ends and the gap itself, from the last census (2026-11-09: "too wide" alone left the player to find which
    # cultures). A gap already under the open value with the gate shut means a slot was unmet at that census and is met now;
    # the generic row is left for no figure at all (no core part measured, or a save from before the figures were kept).
    if is_threshold(merge):
        rows += threshold_status_rows(merge, base, sv)
    sol_shut = _negated(["var:te_cm_sol_ok_%s ?= 1" % key])
    var = "[ROOT.GetCountry.MakeScope.Var('te_cm_sol_%s_" + key + "')%s]"
    rows += [] if is_threshold(merge) else _core_sol_rows(merge, base, sol_shut, var, sv)
    # The start tier's technology, once every slot and the gap are met: the entry shows from Pan-nationalism (CANDIDATE_TIER)
    # and the years count from then, so a merge can be ready but for its technology (cross-family spec section 5).
    if start != CANDIDATE_TIER:
        rows.append(
            Row(
                base + "tech",
                ["NOT = { %s }" % tech_line(merge, start)],
                "The merge needs $%s$ before it can begin." % tech_name(merge, start),
            )
        )
    for part in core_waits(merge):
        culture = part.cultures[0]
        rows.append(
            Row(
                base + "wait_%s" % culture,
                ["te_cmg_%s_start_basics = yes" % key, "te_cmg_%s_%s_waiting = yes" % (key, culture)],
                "The merge waits while a country still has %s open. It goes ahead after %s years at most. %s"
                % (_either(part.wait_for), sv.format("te_cm_wait_cap_years", "0"), _wait_so_far_text(key, sv)),
            )
        )
    rows.append(Row("te_cm_status_ready", ["te_cmg_%s_can_start = yes" % key]))
    return rows


# ---------------------------------------------------------------------------
# Where each optional culture stands (the entry's description)
# ---------------------------------------------------------------------------


def optional_cultures(merge: cfg.Merge) -> list[str]:
    """Every culture of the merge's optional slots, each alternative its own, in roster order."""
    return [c for part in merge.optional for c in part.cultures]


def optional_status_name(merge: cfg.Merge, culture: str) -> str:
    """The country custom loc that gives one optional culture's line in the entry's description."""
    return "te_cmg_%s_opt_%s" % (merge.key, culture)


def optional_sol_gap_value(merge: cfg.Merge, culture: str) -> str:
    """The script value of the standard-of-living gap an optional culture's gate reads: its shortfall below the best-off core culture."""
    return "te_cmg_%s_opt_%s_sol_gap" % (merge.key, culture)


def _core_slots_counted(merge: cfg.Merge) -> list[str]:
    """Every core slot is met the way the census's standard-of-living pass counts it (te_cm_sg_all): an alternative
    measured now, or joined and switched. No years: the census counts a slot whose culture is held and accepted, and an
    optional culture's gap is compared from then on."""
    key = merge.key
    lines = []
    for part in merge.core:
        met = ["te_cmg_%s_%s_measured = yes" % (key, c) for c in part.cultures]
        met += ["te_cmg_%s_%s_switched_in = yes" % (key, c) for c in part.cultures if not _is_absorb_result(merge, c)]
        if len(met) == 1:
            lines.append(met[0])
        else:
            lines += ["OR = {"] + ["\t" + m for m in met] + ["}"]
    return lines


def optional_rows(merge: cfg.Merge, culture: str, vanilla: dict, merges: tuple[cfg.Merge, ...]) -> list[Row]:
    """One optional culture's line in the entry's description, as rows: the first whose trigger holds is shown
    (``te_cmg_<m>_opt_<c>``, a country custom loc read on the entry's country), the last, with no trigger, when every
    gate is passed.

    The rows follow the culture through the merge: switched (here, or into another merge's culture), joined (and, while
    it converts nothing, why: its own gate, the hold, the standard-of-living gap), then, not yet joined, the first of
    ``can_join``'s conditions it fails in the order a player can act on (no more joins once the result has gone into a
    wider merge, taken by another merge, its own precondition, its technology, not yet counted, the hold, acceptance,
    the years together, the gap, which the census counts only once every core slot is met), the vanilla wait
    ``join_ready`` adds, and last whether it joins at the next census or when the merge begins. Every figure is the
    census's own (the country's ``te_cm_held_``, ``te_cm_years_`` and ``te_cm_sol_`` variables, the global
    ``te_cm_dom_``), each read behind the ``has_variable`` of its row's trigger.
    """
    key = merge.key
    base = "%s_" % optional_status_name(merge, culture)
    name = "$%s$" % culture
    result = "$%s$" % merge.result
    part = _part_of(merge, culture)
    tier = cfg.derive_tier(merge, culture, vanilla, merges)
    sv = "[ROOT.GetCountry.MakeScope.ScriptValue('{}')|{}]"
    var = "[ROOT.GetCountry.MakeScope.Var('{}').GetValue|{}]"
    held = "te_cm_held_%s_%s" % (key, culture)
    ok = "te_cm_ok_%s_%s" % (key, culture)
    sol = "te_cm_sol_%s_%s" % (key, culture)
    sol_ok = "te_cm_sol_ok_%s_%s" % (key, culture)
    joined = "global_var:te_cm_joined_%s_%s ?= 1" % (key, culture)
    dom = "te_cm_dom_%s_%s" % (key, culture)
    rows = [
        Row(base + "switched", ["te_cmg_%s_%s_switched_in = yes" % (key, culture)],
            "%s pops have all switched to %s." % (name, result)),
        Row(base + "switched_away", ["has_global_variable = te_cm_switched_%s" % culture],
            "%s pops have switched to another merge's culture and can't join this one." % name),
    ]
    # Joined under another country, in a complete merge (owner, 2026-12-12): its driver's sphere converts it, and this
    # country's own figures say nothing about it.
    elsewhere = ["global_var:te_cm_state_%s ?= 2" % key, joined, "NOT = { te_cmg_%s_%s_drives = yes }" % (key, culture)]
    rows += [
        Row(base + "joined_other", elsewhere + ["has_global_variable = %s" % dom],
            "%s pops have joined under another country, whose sphere converts them: in their homeland %s holds "
            "[GetGlobalVariable('%s').GetValue|%%0] of the pops, and at %s every remaining %s pop switches."
            % (name, result, dom, sv.format("te_cm_switch_share", "%0"), name)),
        Row(base + "joined_other_new", elsewhere,
            "%s pops have joined under another country, whose sphere converts them to %s each year." % (name, result)),
    ]
    # Joined: the driver converts it each year while its own gate, its hold and its gap allow (te_cmg_yearly_country).
    # Each row that says why none convert has a twin, first, for a complete merge whose part has converted nothing for a
    # year or more: it gives the count te_cm_release_part keeps and lets the part go at (owner, 2026-12-12).
    idle = "te_cm_idle_%s" % culture
    idle_rows = ["global_var:te_cm_state_%s ?= 2" % key, "has_global_variable = %s" % idle]
    idle_text = (" None have converted for [GetGlobalVariable('%s').GetValue|0] years in a row. After %s years without "
                 "converting they leave the merge, and any country that carries it on can bring them in again."
                 % (idle, sv.format("te_cm_idle_years", "0")))
    stalled = []
    if standing_gate(merge):
        # A complete merge's standing gate: the entry's status line says the merge is paused, and this says what it costs.
        stalled.append(Row(base + "joined_paused_idle", [joined] + idle_rows + _negated([_gate_ok(merge)]),
                           "%s pops have joined, but none convert while the merge is paused.%s" % (name, idle_text)))
    if part.gate:
        stalled.append(Row(base + "joined_gate", [joined] + _negated(["%s = yes" % part.gate.trigger]),
                           "%s pops have joined, but none convert until %s." % (name, part.gate.clause)))
    stalled += [
        Row(base + "joined_hold", [joined, "has_variable = %s" % held] + _negated(["var:%s ?= 1" % ok]),
            "%s pops have joined, but none convert while our sphere holds only %s of their homeland: conversion "
            "resumes at %s." % (name, var.format(held, "%0"), sv.format("te_cm_hold_open", "%0"))),
        Row(base + "joined_sol", [joined] + _negated(["var:%s ?= 1" % sol_ok]),
            "%s pops have joined, but none convert while their standard of living is too far below that of the merge's "
            "other cultures: conversion resumes once the gap is under %s." % (name, sv.format("te_cm_sol_gap_open", "0"))),
    ]
    for row in stalled:
        if not row.key.endswith("_idle"):
            rows.append(Row(row.key + "_idle", row.lines[:1] + idle_rows + row.lines[1:], row.text + idle_text))
        rows.append(row)
    rows += [
        Row(base + "joined", [joined, "has_global_variable = %s" % dom],
            "%s pops have joined: in their homeland %s holds [GetGlobalVariable('%s').GetValue|%%0] of the pops, and at "
            "%s every remaining %s pop switches." % (name, result, dom, sv.format("te_cm_switch_share", "%0"), name)),
        Row(base + "joined_new", [joined],
            "%s pops have joined and convert to %s each year. The next yearly census measures %s's share of their "
            "homeland." % (name, result, result)),
    ]
    # Not joined: can_join's conditions, then join_ready's.
    if result_can_switch(merge, merges):
        rows.append(Row(base + "result_gone", ["OR = {", "\t" + _result_switched(merge), "\t" + _result_joined_higher(merge), "}"],
                        "%s pops can no longer join: %s is merging into a wider culture." % (name, result)))
    if any(other is not merge and other.result == culture for other in merges):
        busy = "%s is still forming in its own merge, which has to finish first." % name
    else:
        busy = "%s pops are already part of another merge, which has to finish with them first." % name
    rows.append(Row(base + "busy", _negated(["te_cmg_%s_%s_available = yes" % (key, culture)]), busy))
    if part.gate:
        rows.append(Row(base + "gate", _negated(["%s = yes" % part.gate.trigger]),
                        "%s pops can join only once %s." % (name, part.gate.clause)))
    rows.append(Row(base + "tech", _negated([tech_line(merge, tier)]),
                    "%s pops can join only once $%s$ is researched." % (name, tech_name(merge, tier))))
    rows.append(Row(base + "unmeasured", _negated(["has_variable = %s" % ok]),
                    "%s pops have not been counted yet: the next yearly census counts them." % name))
    rows.append(Row(base + "hold", _negated(["var:%s ?= 1" % ok]) + ["has_variable = %s" % held, "var:%s < te_cm_hold_open" % held],
                    "%s pops are out of reach: our sphere holds only %s of them in their homeland, and %s is needed."
                    % (name, var.format(held, "%0"), sv.format("te_cm_hold_open", "%0"))))
    if tier == 2:
        accept = ("%s pops are not accepted highly enough where many of them live: their acceptance in our sphere is below "
                  "%s, beyond the $full_acceptance$ a more closely related culture needs." % (name, sv.format("te_cm_accept_high_open", "0")))
    else:
        accept = ("%s pops are not fully accepted where many of them live: their acceptance in our sphere is below "
                  "$full_acceptance$ (%s), and $second_rate_citizen$ is not enough." % (name, sv.format("te_cm_accept_open", "0")))
    rows.append(Row(base + "accept", _negated(["var:%s ?= 1" % ok]), accept))
    if tier > 1:
        years = "te_cm_years_%s_%s" % (key, culture)
        rows.append(Row(base + "years", ["has_variable = %s" % years] + _negated(["te_cmg_%s_%s_years_met = yes" % (key, culture)]),
                        "%s pops have not been held and accepted together long enough: %s of %s years."
                        % (name, var.format(years, "0"), sv.format(years_for(merge, tier), "0"))))
    # The gap: compared only once every core slot is counted, against the best-off core culture while a core culture has a
    # figure (te_cm_sol_hi_<m>, kept by the census with _lo_<m>), else against the result's pops in the core homelands. It
    # counts only a shortfall: a culture better off than the core is never kept out.
    sol_shut = _negated(["var:%s ?= 1" % sol_ok])
    gap = sv.format(optional_sol_gap_value(merge, culture), "1")
    if is_threshold(merge):
        ref = "te_cm_sol_ref_%s" % key
        rows += [
            Row(base + "sol_wide", sol_shut + ["has_variable = %s" % ref, "has_variable = %s" % sol,
                                               "%s >= te_cm_sol_gap_open" % optional_sol_gap_value(merge, culture)],
                "%s pops live too far below the qualifying cultures' average standard of living: theirs is %s and the "
                "average %s, a gap of %s where under %s is needed."
                % (name, var.format(sol, "1"), var.format(ref, "1"), gap, sv.format("te_cm_sol_gap_open", "0"))),
            Row(base + "sol_close", sol_shut + ["has_variable = %s" % ref, "has_variable = %s" % sol],
                "%s pops' standard of living, %s, is close enough to the qualifying cultures' average (%s) now: the next "
                "yearly census counts it." % (name, var.format(sol, "1"), var.format(ref, "1"))),
            Row(base + "sol", sol_shut,
                "%s pops' standard of living is too far below the qualifying cultures' average: the gap must be under %s."
                % (name, sv.format("te_cm_sol_gap_open", "0"))),
        ]
    core_range = "[ROOT.GetCountry.MakeScope.Var('te_cm_sol_lo_%s').GetValue|1] to [ROOT.GetCountry.MakeScope.Var('te_cm_sol_hi_%s').GetValue|1]" % (key, key)
    figures = ["has_variable = te_cm_sol_hi_%s" % key, "has_variable = te_cm_sol_lo_%s" % key, "has_variable = %s" % sol]
    rows += [] if is_threshold(merge) else [
        Row(base + "sol_core", sol_shut + _negated(["AND = {"] + ["\t" + line for line in _core_slots_counted(merge)] + ["}"]),
            "%s pops are held and accepted. Their standard of living is compared with the core cultures' once every core "
            "culture is held and accepted too." % name),
        Row(base + "sol_wide", sol_shut + figures + ["%s >= te_cm_sol_gap_open" % optional_sol_gap_value(merge, culture)],
            "%s pops live too far below the core cultures' standard of living: theirs is %s and the core cultures' runs "
            "from %s, a gap of %s below the best off where under %s is needed."
            % (name, var.format(sol, "1"), core_range, gap, sv.format("te_cm_sol_gap_open", "0"))),
        Row(base + "sol_close", sol_shut + figures,
            "%s pops' standard of living, %s, is close enough to the core cultures' (%s) now: the next yearly census "
            "counts it." % (name, var.format(sol, "1"), core_range)),
        Row(base + "sol_result", sol_shut + ["has_variable = %s" % sol],
            "%s pops' standard of living, %s, is too far below that of %s pops in the core cultures' homelands: the gap "
            "must be under %s." % (name, var.format(sol, "1"), result, sv.format("te_cm_sol_gap_open", "0"))),
        Row(base + "sol", sol_shut,
            "%s pops' standard of living is too far below the core cultures': the gap must be under %s."
            % (name, sv.format("te_cm_sol_gap_open", "0"))),
    ]
    if part.wait_for:
        rows.append(Row(base + "waiting", ["te_cmg_%s_%s_waiting = yes" % (key, culture)],
                        "%s pops wait while a country still has %s open." % (name, _either(part.wait_for))))
    # Who brings a culture in at the census (_write_settle): a running merge's starter, or any country that can carry a
    # complete merge on (owner, 2026-12-12).
    joins_here = ["OR = {", "\tAND = {", "\t\tglobal_var:te_cm_state_%s ?= 1" % key, "\t\tte_cmg_%s_is_starter = yes" % key,
                  "\t}", "\tte_cmg_%s_can_carry_on = yes" % key, "}"]
    if standing_gate(merge):
        rows.append(Row(base + "paused", joins_here + _negated([_gate_ok(merge)]),
                        "%s pops qualify, but no culture joins while the merge is paused." % name))
    rows.append(Row(base + "ready_running", joins_here,
                    "%s pops qualify and join at the next yearly census." % name))
    rows.append(Row(base + "ready", [], "%s pops qualify and join when the merge begins." % name))
    # Each line opens on the culture's name in bold, so the list reads as one entry per culture (owner, 2026-11-20).
    for row in rows:
        assert row.text.startswith(name), row.key
        row.text = "#b %s#!%s" % (name, row.text[len(name):])
    if is_threshold(merge):
        # A threshold merge's list has a line only for a culture whose homeland our sphere holds some of, or that has
        # joined (cross-family spec section 7: European's would run to 67). Each line brings its own blank line, so a
        # culture left out leaves no gap.
        for row in rows:
            row.text = "\\n\\n" + row.text
        rows.insert(0, Row(base + "none", ["NOT = { %s }" % joined, "NOT = { has_global_variable = te_cm_switched_%s }" % culture,
                                           "NOT = { AND = { has_variable = %s var:%s > 0 } }" % (held, held)], ""))
    return rows


def optional_list_text(merge: cfg.Merge) -> str:
    """The description's closing list: a bold heading, then one entry per optional culture, each its custom loc. A
    blank line parts the entries, since each runs to two or three lines in the entry's text box and, one to a line,
    they read as one block (owner, 2026-11-20)."""
    lines = ["[ROOT.GetCountry.GetCustom('%s')]" % optional_status_name(merge, c) for c in optional_cultures(merge)]
    if is_threshold(merge):
        # Each line brings its own blank line, and a culture whose homeland our sphere holds none of has none.
        return "\\n\\n#b Where each culture whose homeland we hold stands:#!" + "".join(lines)
    return "\\n\\n#b Where each optional culture stands:#!\\n\\n" + "\\n\\n".join(lines)


def render_optional_custom_loc(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """Per optional culture of each merge, the country custom loc ``te_cmg_<m>_opt_<c>``: the first row of
    ``optional_rows`` whose trigger holds on the entry's country. The entry's description reads it as
    ``[ROOT.GetCountry.GetCustom(...)]``, the form the global warming entry's description and the nuclear entry's
    status take, so ROOT is the journal entry and its country the one the census measured (the starter, or a candidate
    of an idle merge)."""
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    out.line("# Country scope = the merge entry's country: where one optional culture of the merge stands, for the entry's")
    out.line("# description. The first text whose trigger holds; the last, with none, when the culture passes every gate.")
    out.line("# Each figure its text reads is guarded by its trigger's has_variable (a loc Var read of an unset name logs).")
    for merge in merges:
        for culture in optional_cultures(merge):
            out.line()
            with out.block(optional_status_name(merge, culture)):
                out.line("type = country")
                out.line("random_valid = no")
                for row in optional_rows(merge, culture, vanilla, merges):
                    with out.block("text"):
                        if row.lines:
                            with out.block("trigger"):
                                for line in row.lines:
                                    out.line(line)
                        out.line("localization_key = %s" % row.key)
    return out.text()


def merge_by_key(key: str) -> cfg.Merge:
    return cfg.merge_by_key(key)


def render_journal_entries(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """One journal entry per merge, modelled on je_colonial_empire.

    Inactive (listed for a candidate) until the country can start the merge, then active with the start
    button and the progress bar; it stays (`can_deactivate = no`). The status text says the first thing
    in the way, or the progress of the run. It concludes when the merge is complete and no part that
    joined is left unswitched (R5), and silently when another living country is the starter. A rule switched off pauses everything: `disable_evaluation`
    only prunes other countries' inactive records, and the yearly census re-adds one that is missing.
    """
    merges = cfg.MERGES if merges is None else merges
    out = _Script()
    out.line(HEADER)
    out.line()
    out.line("# Each entry is added two ways: the engine activates a candidate's inactive record once both")
    out.line("# is_shown_when_inactive and possible hold, and the yearly census's settle adds one to a country")
    out.line("# that holds no record, behind the entry's own gate and a skip of any inactive copy")
    out.line("# (test_add_journal_entry_guard.py). Merge mechanics never key on the entry.")
    for merge in merges:
        key = merge.key
        entry = "je_te_cm_%s" % key
        out.line()
        out.line("# ---- %s (%s) ----" % (key, ", ".join("/".join(p.cultures) for p in merge.core)))
        with out.block(entry):
            out.line('icon = "%s"' % JE_ICON)
            out.line("group = %s" % JE_GROUP)
            out.line()
            out.line("# 1.15 asks every entry for this; always = yes is vanilla's own default.")
            with out.block("activation_description"):
                out.line("always = yes")
            out.line()
            out.line("# With the rule off, drop other countries' inactive records for good; the census re-adds one.")
            out.line("# An active merge outlives the rule (no invalid outcome on it): it pauses where it stands")
            out.line("# and resumes when the rule is switched back on (R19), and converted pops keep their culture.")
            with out.block("disable_evaluation", "REVIEWED 2026-11-08 (rule_outlives): R19, a paused merge "
                           "resumes where it stood"):
                out.line("NOT = { %s }" % _on(merge))
            # Shown to a candidate, and to a country that carries a complete merge on (owner, 2026-12-12: once complete,
            # a merge belongs to no one, and the entry stays on offer to whoever could soon bring in another culture).
            with out.block("is_shown_when_inactive"):
                out.line(_on(merge))
                with out.block("OR"):
                    out.line("te_cmg_%s_is_candidate = yes" % key)
                    out.line("te_cmg_%s_on_offer = yes" % key)
            # The starter test in a custom_tooltip: bare, the page printed its script ("They are", "has the variable in
            # question") and logged a nullptr promote for the empty starter on every redraw (2026-11-09, 1,243 a session).
            with out.block("possible"):
                with out.block("OR"):
                    out.line("te_cmg_%s_can_start = yes" % key)
                    with out.block("custom_tooltip"):
                        out.line("text = te_cm_tt_done_starter")
                        out.line("te_cmg_%s_is_starter = yes" % key)
                    with out.block("custom_tooltip"):
                        out.line("text = te_cm_tt_carries_on")
                        out.line("te_cmg_%s_on_offer = yes" % key)
            out.line()
            out.line("should_be_pinned_by_default_uninvolved_or_context = yes")
            out.line("scripted_button = te_cmg_start_%s_button" % key)
            out.line("scripted_progress_bar = te_cmg_%s_bar" % key)
            out.line("progressbar = no")
            out.line()
            out.line("# The first row whose trigger holds. Rows after the run's are an idle merge's first failing condition.")
            with out.block("status_desc"):
                with out.block("first_valid"):
                    for row in status_rows(merge, vanilla, merges):
                        with out.block("triggered_desc"):
                            out.line("desc = %s" % row.key)
                            with out.block("trigger"):
                                for line in row.lines:
                                    out.line(line)
                    out.line("desc = te_cm_status_pending")
            out.line()
            with out.block("outcome"):
                out.line("header = je_standard_completion_header")
                out.line("effect_header = je_standard_on_completion_header")
                out.line('color = "gold_positive"')
                out.line("conclusion_desc = %s_complete_conclusion_desc" % entry)
                # Each condition in its own custom_tooltip: the panel's "Will complete if" list would otherwise
                # spell out the scripted triggers, nested ORs of "has the variable in question" (2026-11-08).
                with out.block("trigger"):
                    for text, condition in (
                        ("te_cm_tt_done_starter", "te_cmg_%s_is_starter = yes" % key),
                        ("te_cmg_%s_done_core_tt" % key, "global_var:te_cm_state_%s ?= 2" % key),
                        ("te_cm_tt_done_all", "te_cmg_%s_all_switched = yes" % key),
                    ):
                        with out.block("custom_tooltip"):
                            out.line("text = %s" % text)
                            out.line(condition)
                    # Once a country: the entry comes back while the starter carries the merge on (the census's net),
                    # and the outcome is not run again. A revolution's winner inherits the mark.
                    out.line("hidden_trigger = { NOT = { has_variable = te_cm_done_%s } }" % key)
                with out.block("effect"):
                    out.line("hidden_effect = { set_variable = { name = te_cm_done_%s value = 1 } }" % key)
            out.line()
            out.line("# Another country started this merge first, or runs it: the entry ends silently. A complete merge belongs")
            out.line("# to no one (owner, 2026-12-12), so there the entry ends once it has nothing to say to the country (on_offer), and for")
            out.line("# the starter only after its gold outcome (te_cm_done_<m>) or with nothing left to carry on.")
            switches = result_can_switch(merge, merges)
            core_left = bool(core_left_slots(merge, merges))
            if switches:
                out.line("# So does a candidate's entry once the merge's result has switched into a wider culture (R36): it can no")
                out.line("# longer start, and only the starter (who has the complete outcome above) keeps the entry.")
            if core_left:
                out.line("# And a candidate's entry once a higher merge has switched one of its core parts (R38): it can never start.")
            with out.block("outcome"):
                out.line("flags = { hidden invalid_outcome }")
                out.line("conclusion_desc = te_cm_je_invalid_conclusion_desc")
                with out.block("trigger"):
                    with out.block("OR"):
                        with out.block("AND"):
                            out.line("te_cmg_%s_has_other_starter = yes" % key)
                            out.line("NOT = { te_cmg_%s_on_offer = yes }" % key)
                        with out.block("AND"):
                            out.line("global_var:te_cm_state_%s ?= 2" % key)
                            out.line("NOT = { te_cmg_%s_on_offer = yes }" % key)
                            with out.block("OR"):
                                out.line("NOT = { te_cmg_%s_is_starter = yes }" % key)
                                out.line("has_variable = te_cm_done_%s" % key)
                        if switches:
                            with out.block("AND"):
                                out.line(_result_switched(merge))
                                out.line("NOT = { te_cmg_%s_is_starter = yes }" % key)
                        if core_left:
                            with out.block("AND"):
                                out.line("NOT = { te_cmg_%s_core_left = yes }" % key)
                                out.line("NOT = { te_cmg_%s_is_starter = yes }" % key)
            out.line()
            out.line("# The bar follows Task 6's dominance figures. Each month the country's variable takes the script")
            out.line("# value and the entry's bar takes the variable (the heir education entry's pattern). A paused system")
            out.line("# leaves the bar where it stood.")
            with out.block("on_monthly_pulse"):
                with out.block("effect"):
                    with out.block("if"):
                        out.line("limit = { %s }" % _on(merge))
                        out.line("set_variable = { name = te_cm_bar_%s value = te_cmg_%s_bar_pct }" % (key, key))
                        with out.block("scope:journal_entry"):
                            out.line("set_bar_progress = { name = te_cmg_%s_bar value = root.var:te_cm_bar_%s }" % (key, key))
            out.line()
            out.line("can_revolution_inherit = yes")
            out.line("can_deactivate = no")
    return out.text()


def entry_loc(vanilla: dict, merges: tuple[cfg.Merge, ...] | None = None) -> dict[str, str]:
    """Every loc key the entries, buttons and their tooltips use, key -> text (without quotes).

    The shared phrases (``te_cm_*``) are hand-written in te_miscellaneous_l_english.yml. Culture and
    vanilla entry names are spliced (``$german$``), never spelled.
    """
    merges = cfg.MERGES if merges is None else merges
    sv = "[GetPlayer.MakeScope.ScriptValue('{}')|{}]"
    out: dict[str, str] = {}
    for merge in merges:
        key = merge.key
        entry = "je_te_cm_%s" % key
        result = "$%s$" % merge.result
        tiers = {c: cfg.derive_tier(merge, c, vanilla, merges) for c in slot_cultures(merge)}
        core = _part_labels(merge.core)
        optional = _part_labels(merge.optional)
        out[entry] = "Cultural Merge: %s" % result
        # A cross-family merge's peoples are not closely related: they share a country and a history, not a language.
        opening = ("Peoples whose languages belong to different families can still come to see themselves as one nation."
                   if merge.cross_family else "Closely related peoples can come to see themselves as one nation.")
        if is_threshold(merge):
            reason = (
                opening + " This merge has no core: it begins once the cultures of its roster that qualify hold %s of the "
                "roster's homeland population, with %s of each of its pillars, %s. Those cultures found it, and over the "
                "decades their pops become %s; once it holds most of a culture's homeland, every remaining pop of that "
                "culture follows. Other cultures of the roster join once they qualify."
                % (sv.format("te_cm_th_start_share", "%0"), sv.format(merge.threshold.pillar_share, "%0"),
                   _names([p.strip("$") for p in map(_pillar_name, merge.threshold.pillars)]), result)
            )
        elif merge.new is not None:
            reason = (
                opening + " The core of this merge is %s. Over the "
                "decades their pops become %s, and once it holds most of a constituent culture's homeland, every remaining pop "
                "of that culture follows." % (core, result)
            )
        else:
            reason = (
                opening + " Here %s pops would become part of the existing "
                "%s culture: over the decades they assimilate into it, and once it holds most of a constituent culture's "
                "homeland, every remaining pop of that culture follows."
                % (_part_labels([p for p in merge.core if p.cultures[0] != merge.result]), result)
            )
        if optional and not is_threshold(merge):
            reason += " %s pops can join once they qualify as well" % optional
            gated = [part for part in merge.optional if part.gate]
            if gated and len(merge.optional) == 1:
                reason += ", and only once %s" % gated[0].gate.clause
            else:
                for part in gated:
                    reason += "; %s pops only once %s" % (_part_label(part), part.gate.clause)
            reason += "."
        if merge.gate:
            reason += " The merge begins only once %s." % merge.gate.clause
            if not merge.gate.milestone:
                reason += " It pauses whenever that stops being true."
            out["te_cmg_%s_gate_tt" % key] = _sentence(merge.gate.clause)
        # Where each optional culture stands, one line each (2026-11-20: nothing showed whether an optional culture
        # qualified, or what it still needed).
        if optional:
            reason += optional_list_text(merge)
            for culture in optional_cultures(merge):
                for row in optional_rows(merge, culture, vanilla, merges):
                    out[row.key] = row.text
        out[entry + "_reason"] = reason
        # The complete outcome's middle condition: the merge's state is 2 once every core slot has switched. An absorb
        # merge's result is one of its core cultures, and it doesn't switch into itself.
        folded = [p for p in merge.core if p.cultures[0] != merge.result]
        if is_threshold(merge):
            # No core: the founders, the cultures that qualified when it began, stand for it.
            out["te_cmg_%s_done_core_tt" % key] = "The cultures that founded the merge have all switched to %s." % result
            out[core_names_key(merge)] = "the cultures of its roster"
            out[core_switched_key(merge)] = "the cultures that founded it have all switched"
        else:
            out["te_cmg_%s_done_core_tt" % key] = "%s pops have all switched to %s." % (_part_labels(folded), result)
            # The cultures the merge folds into its result, for the notices' "to merge <these> into <result>"
            # (te_cm_core_names, the generated custom loc keyed on the result).
            out[core_names_key(merge)] = _part_labels(folded)
            # The same cultures, and the verb their number takes, for the completion's "<these> have all switched to
            # <result>": an absorb merge with one other core culture reads "$occitan$ has switched".
            out[core_switched_key(merge)] = _core_switched_phrase(folded)
        out[entry + "_complete_conclusion_desc"] = (
            "The merge is complete. %s is the national culture across the sphere, and the cultures it brought in are one people." % result
        )
        for row in status_rows(merge, vanilla, merges):
            if row.text is not None:
                out[row.key] = row.text
        button = "te_cmg_start_%s_button" % key
        out[button] = "Begin the %s Merge" % result
        out[button + "_desc"] = (
            "Starts the merge of %s. %s becomes a primary culture here%s. Each constituent culture we hold that qualifies begins "
            "to assimilate into it: a slice of its pops each year, those in subjects and bloc members more slowly. A culture "
            "that qualifies later joins then. Once %s holds %s of a culture's homeland, every remaining pop of that culture "
            "switches at once."
            % ("the qualifying cultures of its roster" if is_threshold(merge) else core, result,
               "" if merge.new is not None else " if it isn't one already", result, sv.format("te_cm_switch_share", "%0"))
        )
        out["te_cmg_start_%s_effect_tt" % key] = (
            "%s becomes a primary culture here%s and the merge begins. Each constituent culture we hold that qualifies starts to "
            "assimilate into it."
            % (result, "" if merge.new is not None else " if it isn't one already")
        )
        if is_threshold(merge):
            out["te_cmg_%s_primary_tt" % key] = "A culture of the merge's roster, or its result %s, is a primary culture here." % result
            var = "[ROOT.GetCountry.MakeScope.Var('{}').GetValue|%0]"
            out["te_cmg_%s_reach_tt" % key] = (
                "Our sphere's population is at least %s of the roster's homeland population, the least a sphere that could "
                "begin the merge holds." % sv.format("te_cm_th_reach_share", "%0"))
            out["te_cmg_%s_share_tt" % key] = (
                "The cultures that qualify hold at least %s of the roster's homeland population: our sphere holds most of each "
                "one's homeland and gives it $full_acceptance$ for %s years, and its standard of living is within %s of the "
                "qualifying cultures' average or above it. At the last census they held %s."
                % (sv.format("te_cm_th_start_share", "%0"), sv.format(years_for(merge, merge.threshold.tier), "0"),
                   sv.format("te_cm_sol_gap_open", "0"), var.format(share_var(key))))
            for index, pillar in enumerate(merge.threshold.pillars, start=1):
                out["te_cmg_%s_pillar_%d_tt" % (key, index)] = (
                    "The %s cultures that qualify hold at least %s of their homeland population. At the last census they "
                    "held %s." % (_pillar_name(pillar), sv.format(merge.threshold.pillar_share, "%0"), var.format(pillar_var(key, index))))
        else:
            out["te_cmg_%s_primary_tt" % key] = "A core culture of the merge, or its result, is a primary culture here: %s." % _either(_primary_cultures(merge))
        start = start_tier(merge, vanilla, merges)
        for index, part in enumerate(merge.core, start=1):
            tier = tiers[part.cultures[0]]
            head = "%s pops are" % _either(part.cultures)
            if tier == 1:
                tail = ("held and accepted: our sphere holds most of their homeland pops, and the countries where many of them "
                        "live give them $full_acceptance$.")
            elif tier == 2:
                tail = ("held and very highly accepted for %s years: our sphere holds most of their homeland pops, and the countries "
                        "where many of them live accept them at %s or more, beyond $full_acceptance$."
                        % (sv.format("te_cm_years_tier2", "0"), sv.format("te_cm_accept_high_open", "0")))
            else:
                tail = ("held and accepted for %s years: our sphere holds most of their homeland pops, and the countries "
                        "where many of them live give them $full_acceptance$." % sv.format("te_cm_years_tier3", "0"))
            if tier != start:
                tail += " They also need $%s$." % TIER_TECH[tier]
            counted = [c for c in part.cultures if c in counted_cultures(merge, tiers)]
            if counted:
                tail += " " + _years_so_far_text(key, counted, tiers, sv)
            out["te_cmg_%s_core_%d_tt" % (key, index)] = "%s %s" % (head, tail)
        var = "[ROOT.GetCountry.MakeScope.Var('te_cm_sol_%s_" + key + "')%s]"
        out["te_cmg_%s_sol_tt" % key] = None if is_threshold(merge) else (
            "The core cultures live at similar standards of living: the gap between the best and the worst off is under %s "
            "to begin, counted once every core culture is held and accepted, and a running merge stalls once it passes %s. "
            "At the last census, %s pops were the best off, at %s, and %s pops the worst off, at %s: a gap of %s."
            % (sv.format("te_cm_sol_gap_open", "0"), sv.format("te_cm_sol_gap_close", "0"),
               var % ("best", ".GetCulture.GetName"), var % ("hi", ".GetValue|1"),
               var % ("worst", ".GetCulture.GetName"), var % ("lo", ".GetValue|1"), var % ("gap", ".GetValue|1"))
        )
        if is_threshold(merge):
            del out["te_cmg_%s_sol_tt" % key]  # no core gap: the threshold's own conditions stand in its place
        for component in merge.components:
            out["te_cmg_%s_comp_%s_tt" % (key, component)] = "The %s merge is complete." % _names([merge_by_key(component).result])
        for part in core_waits(merge):
            out["te_cmg_%s_wait_%s_tt" % (key, part.cultures[0])] = (
                "No country has %s open, or the merge has already waited %s years for it to end. %s Each yearly census "
                "that finds the merge otherwise ready to begin adds one."
                % (_either(part.wait_for), sv.format("te_cm_wait_cap_years", "0"), _wait_so_far_text(key, sv))
            )
    out[CORE_NAMES_FALLBACK] = "its constituent cultures"
    out[CORE_SWITCHED_FALLBACK] = "its constituent cultures have all switched"
    for text_key, text in out.items():
        if '"' in text or "\n" in text:
            raise ValueError("%s: a loc text can't hold a quote mark or a newline" % text_key)
    return out


CORE_NAMES = "te_cm_core_names"
CORE_NAMES_FALLBACK = "te_cmg_core_names_none"
CORE_SWITCHED = "te_cm_core_switched"
CORE_SWITCHED_FALLBACK = "te_cmg_core_switched_none"


def core_names_key(merge: cfg.Merge) -> str:
    return "te_cmg_%s_core_names" % merge.key


def core_switched_key(merge: cfg.Merge) -> str:
    return "te_cmg_%s_core_switched" % merge.key


def _core_switched_phrase(parts) -> str:
    """The cultures a merge folds in, with the verb their number takes: ``$occitan$ has switched``, ``$north_german$ and
    $south_german$ have all switched``. One slot is one culture, whatever alternatives it lists."""
    if not parts:
        raise ValueError("a merge folds no culture into its result")
    names = _part_labels(parts)
    return "%s has switched" % names if len(parts) == 1 else "%s have all switched" % names


def render_custom_loc(merges: tuple[cfg.Merge, ...] | None = None) -> str:
    """Two culture-typed custom locs, called on a merge's result culture. ``te_cm_core_names`` gives the core cultures
    the merge folds into it (``$north_german$ and $south_german$``), so one generic event or notice can say "to merge
    <these> into <result>" for any merge (the notices, events/te_culture_merge_events.txt); ``te_cm_core_switched`` gives
    them with the verb their number takes (``$occitan$ has switched``), for "<these> have all switched to <result>".
    Vanilla calls its demonyms the same way (``[SCOPE.sCulture('x').GetCustom('getPluralDemonym')]``). Every merge's
    result is its own, so the result names the merge; the last text, with no trigger, is the fallback for any other
    culture."""
    merges = cfg.MERGES if merges is None else merges
    results = [m.result for m in merges]
    if len(set(results)) != len(results):
        raise ValueError("two merges share a result, which then can't name its merge")
    out = _Script()
    out.line(HEADER)
    out.line("# Culture scope = a merge's result: the core cultures the merge folds into it, for the culture merge notices;")
    out.line("# te_cm_core_switched gives them with the verb their number takes (one culture \"has switched\").")
    for name, key_of, fallback in ((CORE_NAMES, core_names_key, CORE_NAMES_FALLBACK),
                                   (CORE_SWITCHED, core_switched_key, CORE_SWITCHED_FALLBACK)):
        out.line()
        with out.block(name):
            out.line("type = culture")
            out.line("random_valid = no")
            for merge in merges:
                with out.block("text"):
                    out.line("trigger = { cu:%s ?= this }" % merge.result)
                    out.line("localization_key = %s" % key_of(merge))
            with out.block("text"):
                out.line("localization_key = %s" % fallback)
    return out.text()


def plan_outputs(root: Path = ROOT) -> dict[Path, str]:
    """Relative output path -> its text (without the BOM). Later tasks add outputs here."""
    vanilla = load_vanilla(root)
    plan = build_plan(vanilla)
    return {
        CULTURES_OUT: render_cultures(plan),
        TRAITS_OUT: render_traits(plan),
        TRAIT_GROUPS_OUT: render_trait_groups(plan),
        STATIC_MODIFIERS_OUT: render_static_modifiers(plan),
        MODIFIER_TYPES_OUT: render_modifier_types(plan),
        LOC_OUT: render_loc(plan, {**static_modifier_loc(plan), **entry_loc(vanilla)}),
        TRIGGERS_GEN_OUT: render_triggers(vanilla),
        EFFECTS_GEN_OUT: render_effects(vanilla),
        JE_OUT: render_journal_entries(vanilla),
        BUTTONS_OUT: render_buttons(),
        BARS_OUT: render_bars(),
        VALUES_OUT: render_values(vanilla),
        DEFINITIONS_OUT: render_definitions(),
        VANILLA_TRIGGERS_OUT: render_vanilla_triggers(),
        GOVERNMENT_TYPES_OUT: render_government_types(),
        CUSTOM_LOC_OUT: render_custom_loc(),
        OPTIONAL_CUSTOM_LOC_OUT: render_optional_custom_loc(vanilla),
    }


# ---------------------------------------------------------------------------
# Entry points
# ---------------------------------------------------------------------------


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (mod_state_server.POST_LOAD_REGENERATORS) and CLI body.

    Reads only the vanilla snapshot; ``mod_state`` is unused. Writes a file
    only when its content changed, with one UTF-8 BOM.
    """
    changed = []
    for relative, text in plan_outputs(root).items():
        target = root / relative
        expected = text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    args = parser.parse_args(argv)
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("culture merges: current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    sys.exit(main())
