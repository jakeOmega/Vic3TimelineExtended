"""AI law weights (#1877 traps 3 and 4): the laws that raise literacy at the innovation cap, the mod's groups halved.

- Trap 3. common/laws/ai_literacy_law_injections.txt restates vanilla's whole ai_enact_weight_modifier on Public
  Schools, Compulsory Primary School and Restricted Child Labor and adds the mod's weight on one top-level `add`, a
  key vanilla's field lacks there, so the field reads vanilla's terms plus the add whether the engine replaces it,
  merges in new keys or appends steps. The weight is vanilla's own No Schools figure, 500, while research sits at
  the innovation cap (te_ai_research_at_innovation_cap), and for Restricted Child Labor only from Child Labor Allowed.
- Trap 4. Every law in one of the mod's own law groups (derived from common/law_groups, none of them vanilla's) ends
  its ai_enact_weight_modifier with `multiply = te_ai_mod_law_group_factor` and `add = te_ai_mod_law_group_offset`:
  half its own terms and 100 off the engine's base while the country holds No Workers' Rights, Child Labor Allowed
  or No Health System. A law in a vanilla group carries neither.

- Interest groups' bonuses. Every law an AI can pick reads te_ai_ig_bonus_law_weight exactly once: the mod's own groups
  through te_ai_mod_law_group_offset, trap 3's three through their weights, every other law on a line of its field
  (vanilla's in common/laws/ai_ig_bonus_law_injections.txt, which gen_ai_ig_bonus_laws.py writes).

The numbers and why: docs/systems/mod_systems/ai.md § AI Law Weights: Literacy and the Mod's Groups, and
§ AI Law Weights: Interest Groups' Bonuses.
"""

import json
import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/generators"))
import gen_ai_ig_bonus_laws as union_laws  # noqa: E402

LAW_FILES = sorted((ROOT / "common/laws").glob("*.txt"))
LAW_GROUP_FILES = sorted((ROOT / "common/law_groups").glob("*.txt"))
INJECTIONS = ROOT / "common/laws/ai_literacy_law_injections.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_ai_law_weight_triggers.txt"
VALUES = ROOT / "common/script_values/te_ai_law_weight_values.txt"
BUILD_PASS_VALUES = ROOT / "common/script_values/te_ai_build_pass_values.txt"
CONSTRUCTION_VALUES = ROOT / "common/script_values/te_construction_market_ai_values.txt"
VANILLA_LAWS = ROOT / "vanilla_parsed/common/laws.json"
VANILLA_LAW_GROUPS = ROOT / "vanilla_parsed/common/law_groups.json"

HALVING = [("multiply", "te_ai_mod_law_group_factor"), ("add", "te_ai_mod_law_group_offset")]
UNREFORMED = {
    "law_no_workers_rights": "lawgroup_labor_rights",
    "law_child_labor_allowed": "lawgroup_childrens_rights",
    "law_no_health_system": "lawgroup_health_system",
}
# The three laws trap 3 weighs and the mod's add on each.
TARGETS = {
    "law_public_schools": "te_ai_literacy_law_weight",
    "law_compulsory_primary_school": "te_ai_primary_school_law_weight",
    "law_restricted_child_labor": "te_ai_end_child_labor_weight",
}
# Vanilla 1.15.2's add to a schools law while a country has No Schools: the size trap 3 takes.
VANILLA_NO_SCHOOLS_ADD = 500


# ---- parsing --------------------------------------------------------------------------------------------------

def entries(node):
    """(key, op, value) of a parsed block, in source order (a block with a repeated key parses as a list)."""
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def parse_text(text):
    parser = ParadoxFileParser()
    return parser.parse_object(parser.tokenize("{" + text + "}"))[0]


def parse(path):
    return parse_text(path.read_text(encoding="utf-8-sig"))


def field(block, key):
    return next((value for k, _, value in entries(block) if k == key), None)


def plain(node):
    """A parsed block as nested [key, op, value] lists, in source order."""
    if isinstance(node, (dict, list)):
        return [[key, op, plain(value)] for key, op, value in entries(node)]
    return node


def unwrap(node):
    """A vanilla_parsed node without its ["=", value] wrapper."""
    return node[1] if isinstance(node, list) and len(node) == 2 and node[0] in ("=", "?=") else node


def vanilla_decoded():
    """The snapshot's laws in the parser's own form (what ModState starts from)."""
    import vanilla_parsed
    return vanilla_parsed.decode(json.loads(VANILLA_LAWS.read_text()))


def injected():
    """{law: the INJECT's normalized block} of ai_literacy_law_injections.txt."""
    parser = ParadoxFileParser()
    parser.parse_file(str(INJECTIONS), apply_directives=False)
    return {name.split(":", 1)[1]: value[1] for name, value in parser.data.items()}


def mod_law_groups():
    groups = set()
    for path in LAW_GROUP_FILES:
        for name, _, _ in entries(parse(path)):
            groups.add(name.split(":")[-1])
    return groups


def law_entries():
    """(written key, file name, block) of every law entry in the mod's law files."""
    for path in LAW_FILES:
        for name, _, block in entries(parse(path)):
            if isinstance(block, (dict, list)):
                yield name, path.name, block


def vanilla_laws():
    return {name: unwrap(entry) for name, entry in json.loads(VANILLA_LAWS.read_text()).items()}


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def block_text(text, name):
    """The body of the first `name = { ... }` in comment-stripped text (a directive prefix allowed)."""
    m = re.search(r"(?:^|\s)(?:[A-Z_]+:)?" + re.escape(name) + r"\s*=\s*\{", text)
    if m is None:
        return None
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def norm(text):
    return " ".join(text.replace("{", " { ").replace("}", " } ").split())


# ---- trap 4: the mod's own law groups ---------------------------------------------------------------------------

class ModLawGroupHalving(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = mod_law_groups()
        cls.laws = list(law_entries())

    def test_the_groups_are_the_mods_own(self):
        vanilla = set(json.loads(VANILLA_LAW_GROUPS.read_text()))
        self.assertGreaterEqual(len(self.groups), 30)
        self.assertFalse(self.groups & vanilla, "a vanilla group in common/law_groups")
        self.assertTrue(set(UNREFORMED.values()) <= vanilla)

    def test_every_law_in_a_mod_group_ends_its_weight_with_the_halving(self):
        found = 0
        for name, file, block in self.laws:
            group = field(block, "group")
            if group not in self.groups:
                continue
            found += 1
            with self.subTest(law=name, file=file):
                self.assertNotIn(":", name, "a mod group's law is the mod's own definition")
                weight = field(block, "ai_enact_weight_modifier")
                self.assertIsNotNone(weight, "no ai_enact_weight_modifier")
                top = [(k, v) for k, _, v in entries(weight)]
                self.assertEqual(top[-2:], HALVING, "the field's last two lines")
                for key, value in HALVING:
                    self.assertEqual(top.count((key, value)), 1)
        self.assertGreaterEqual(found, 150)

    def test_every_group_has_a_law(self):
        held = {field(block, "group") for _, _, block in self.laws}
        self.assertEqual(self.groups - held, set())

    def test_no_law_outside_a_mod_group_carries_it(self):
        for path in LAW_FILES:
            text = strip_comments(path.read_text(encoding="utf-8-sig"))
            for name, _, block in entries(parse(path)):
                if not isinstance(block, (dict, list)) or field(block, "group") in self.groups:
                    continue
                with self.subTest(law=name):
                    weight = field(block, "ai_enact_weight_modifier")
                    self.assertFalse(weight and any((k, v) in HALVING for k, _, v in entries(weight)))
            for key in ("te_ai_mod_law_group_factor", "te_ai_mod_law_group_offset"):
                self.assertEqual(text.count(key), sum(
                    1 for _, _, block in entries(parse(path))
                    if isinstance(block, (dict, list)) and field(block, "group") in self.groups), (path.name, key))

    def test_the_values(self):
        text = strip_comments(VALUES.read_text(encoding="utf-8-sig"))
        self.assertRegex(text, r"(?m)^TE_AI_MOD_LAW_GROUP_FACTOR = 0\.5$")
        self.assertRegex(text, r"(?m)^TE_AI_MOD_LAW_GROUP_CUT = -100$")
        self.assertEqual(norm(block_text(text, "te_ai_mod_law_group_factor")),
                         "value = 1 if = { limit = { te_ai_social_laws_unreformed = yes } "
                         "value = TE_AI_MOD_LAW_GROUP_FACTOR }")
        self.assertEqual(norm(block_text(text, "te_ai_mod_law_group_offset")),
                         "value = 0 if = { limit = { te_ai_social_laws_unreformed = yes } "
                         "value = TE_AI_MOD_LAW_GROUP_CUT } add = te_ai_ig_bonus_law_weight")

    def test_the_trigger_names_the_three_unreformed_laws(self):
        text = strip_comments(TRIGGERS.read_text(encoding="utf-8-sig"))
        body = norm(block_text(text, "te_ai_social_laws_unreformed"))
        self.assertEqual(body, "OR = { " + " ".join(
            f"has_law_or_variant = law_type:{law}" for law in UNREFORMED) + " }")
        vanilla = vanilla_laws()
        for law, group in UNREFORMED.items():
            with self.subTest(law=law):
                self.assertEqual(unwrap(vanilla[law]["group"]), group)


# ---- trap 3: the laws that raise literacy -----------------------------------------------------------------------

class LiteracyLawWeights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vanilla = vanilla_laws()
        cls.injects = {name.split(":", 1)[1]: block for name, _, block in entries(parse(INJECTIONS))}
        cls.values = strip_comments(VALUES.read_text(encoding="utf-8-sig"))

    def test_the_file_injects_the_three_laws_and_only_their_weight(self):
        raw = [name for name, _, _ in entries(parse(INJECTIONS))]
        self.assertEqual(raw, [f"INJECT:{law}" for law in TARGETS])
        for law, block in self.injects.items():
            with self.subTest(law=law):
                self.assertEqual([k for k, _, _ in entries(block)], ["ai_enact_weight_modifier"])

    def test_each_restates_vanillas_field_and_adds_one_line(self):
        decoded, normalized = vanilla_decoded(), injected()
        for law, add in TARGETS.items():
            with self.subTest(law=law):
                written = [(k, v) for k, _, v in entries(field(self.injects[law], "ai_enact_weight_modifier"))]
                self.assertEqual(written[0], ("value", "0"))
                self.assertEqual(written[-1], ("add", add), "the add is the field's last line")
                vanilla = decoded[law][1]["ai_enact_weight_modifier"][1]
                self.assertNotIn("add", vanilla, "vanilla's field has a top-level add: it no longer stays single")
                restated = dict(normalized[law]["ai_enact_weight_modifier"][1])
                self.assertEqual(restated.pop("add"), ("=", add))
                self.assertEqual(restated, vanilla, "the restated lines are vanilla's")

    def test_no_other_file_sets_their_weight(self):
        # A later INJECT or a REPLACE of the field would take this one's place.
        for name, file, block in law_entries():
            law = name.split(":")[-1]
            if law in TARGETS and file != INJECTIONS.name:
                with self.subTest(law=name, file=file):
                    self.assertIsNone(field(block, "ai_enact_weight_modifier"))
                    self.assertFalse(name.startswith("REPLACE"), "a REPLACE would drop the INJECT")

    def test_sorts_before_the_other_ai_mods_file(self):
        # Kuromi's AI (Workshop) INJECTs Public Schools' field from kai_education_system.txt; the later INJECT
        # replaces the field, so its weight stands with both mods loaded (ai.md).
        self.assertLess(INJECTIONS.name, "kai_education_system.txt")

    def test_the_weight_is_vanillas_no_schools_figure(self):
        branches = vanilla_decoded()["law_public_schools"][1]["ai_enact_weight_modifier"][1]["if"]
        no_schools = [b[1] for b in branches if "law_type:law_no_schools" in repr(b[1]["limit"])]
        self.assertEqual(len(no_schools), 1)
        self.assertEqual(no_schools[0]["add"], ("=", str(VANILLA_NO_SCHOOLS_ADD)))
        self.assertRegex(self.values, r"(?m)^TE_AI_LITERACY_LAW_WEIGHT = %d$" % VANILLA_NO_SCHOOLS_ADD)

    def test_schools_at_the_cap_child_labour_only_from_child_labor_allowed(self):
        self.assertEqual(norm(block_text(self.values, "te_ai_literacy_law_weight")),
                         "value = 0 if = { limit = { te_ai_research_at_innovation_cap = yes } "
                         "value = TE_AI_LITERACY_LAW_WEIGHT } add = te_ai_ig_bonus_law_weight")
        # never from Compulsory Secondary Education, a step back (#629)
        self.assertEqual(norm(block_text(self.values, "te_ai_primary_school_law_weight")),
                         "value = 0 if = { limit = { te_ai_research_at_innovation_cap = yes "
                         "NOT = { has_law_or_variant = law_type:law_compulsory_secondary_education } } "
                         "value = TE_AI_LITERACY_LAW_WEIGHT } add = te_ai_ig_bonus_law_weight")
        self.assertEqual(norm(block_text(self.values, "te_ai_end_child_labor_weight")),
                         "value = 0 if = { limit = { te_ai_research_at_innovation_cap = yes "
                         "has_law_or_variant = law_type:law_child_labor_allowed } value = TE_AI_LITERACY_LAW_WEIGHT } "
                         "add = te_ai_ig_bonus_law_weight")

    def test_the_cap_is_the_build_passs_share_with_a_cap_read(self):
        triggers = strip_comments(TRIGGERS.read_text(encoding="utf-8-sig"))
        self.assertEqual(norm(block_text(triggers, "te_ai_research_at_innovation_cap")),
                         "te_ai_build_pass_innovation_cap > 0 "
                         "te_ai_build_pass_innovation_share >= TE_AI_BUILD_PASS_INNOVATION_SHARE")
        build = strip_comments(BUILD_PASS_VALUES.read_text(encoding="utf-8-sig"))
        self.assertIn("te_ai_build_pass_innovation_cap = { value = modifier:country_weekly_innovation_max_add }", build)
        self.assertIn("value = country_innovation divide = te_ai_build_pass_innovation_cap",
                      norm(block_text(build, "te_ai_build_pass_innovation_share")))
        self.assertRegex(CONSTRUCTION_VALUES.read_text(encoding="utf-8-sig"),
                         r"(?m)^TE_AI_BUILD_PASS_INNOVATION_SHARE = 0\.9$")

    def test_the_parser_reads_vanillas_terms_plus_the_add(self):
        # paradox_file_parser replaces an INJECTed field that has a `value =` line, as the engine did for an interest
        # group's script-value field and a party's join_weight (scripting_best_practices.md), so the mod-state server
        # shows each law's field as vanilla's lines plus the add, and the rest of the law as vanilla's.
        decoded, normalized = vanilla_decoded(), injected()
        parser = ParadoxFileParser()
        parser.data = vanilla_decoded()
        parser.parse_file(str(INJECTIONS))
        for law in TARGETS:
            with self.subTest(law=law):
                merged = parser.data[law][1]
                self.assertEqual(merged["ai_enact_weight_modifier"], normalized[law]["ai_enact_weight_modifier"])
                rest = {k: v for k, v in merged.items() if k != "ai_enact_weight_modifier"}
                self.assertEqual(rest, {k: v for k, v in decoded[law][1].items() if k != "ai_enact_weight_modifier"})


# ---- interest groups' bonuses ------------------------------------------------------------------------------------------

class GroupBonusWeights(unittest.TestCase):
    LINE = ("add", "te_ai_ig_bonus_law_weight")
    # Vanilla's two laws without the field, and the two carriers no AI can enact.
    WITHOUT = {"law_subjecthood", "law_colonial_administration", "law_te_tax_code", "law_te_probe_carrier"}

    def test_the_generated_file_is_current(self):
        self.assertEqual(union_laws.build(), union_laws.OUT.read_text(encoding="utf-8-sig"),
                         "run scripts/generators/gen_ai_ig_bonus_laws.py")
        self.assertLess(union_laws.OUT.name, "kai_")

    def test_every_law_reads_it_once(self):
        groups, reads, laws = mod_law_groups(), {}, set(vanilla_laws())
        for name, _, block in law_entries():
            law = name.split(":")[-1]
            laws.add(law)
            weight = field(block, "ai_enact_weight_modifier")
            for line in [(k, v) for k, _, v in entries(weight)] if isinstance(weight, (dict, list)) else []:
                if line in (self.LINE, HALVING[1], ("add", TARGETS.get(law))):
                    reads[law] = reads.get(law, 0) + 1
            if field(block, "group") in groups:
                self.assertNotIn(self.LINE, [(k, v) for k, _, v in entries(weight)], f"{law}: twice, with the offset")
        self.assertEqual(reads, dict.fromkeys(laws - self.WITHOUT, 1))

    def test_each_inject_restates_vanillas_field_and_adds_the_line(self):
        parser = ParadoxFileParser()
        parser.parse_file(str(union_laws.OUT), apply_directives=False)
        decoded = vanilla_decoded()
        self.assertGreater(len(parser.data), 120)
        for name, entry in parser.data.items():
            with self.subTest(law=name):
                self.assertEqual(list(entry[1]), ["ai_enact_weight_modifier"])
                restated = dict(entry[1]["ai_enact_weight_modifier"][1])
                self.assertEqual(restated.pop("add"), ("=", self.LINE[1]))
                self.assertEqual(restated, decoded[name.split(":")[1]][1]["ai_enact_weight_modifier"][1])

    def test_no_later_file_sets_an_injected_law(self):
        injected = {name.split(":")[1] for name, _, _ in entries(parse(union_laws.OUT))}
        for name, file, block in law_entries():
            if file != union_laws.OUT.name and name.split(":")[-1] in injected:
                with self.subTest(law=name, file=file):
                    self.assertTrue(name.startswith("INJECT:"))
                    self.assertIsNone(field(block, "ai_enact_weight_modifier"))

    def test_the_size_and_the_trigger(self):
        values = strip_comments(VALUES.read_text(encoding="utf-8-sig"))
        for name, value in (("UNION_BONUS_LAW_CUT", -40), ("IG_BONUS_LAW_CUT", -20), ("IG_BONUS_LAW_FLOOR", -80),
                            ("IG_BONUS_SAFE_APPROVAL", 11), ("IG_BONUS_SAFE_APPROVAL_STRONG", 17)):
            self.assertRegex(values, rf"(?m)^TE_AI_{name} = {value}$")
        self.assertEqual(norm(block_text(values, "te_ai_ig_bonus_law_weight")), norm("""
            value = 0 every_interest_group = { limit = { te_ai_law_costs_ig_bonus = yes }
            add = te_ai_ig_bonus_law_cut } min = TE_AI_IG_BONUS_LAW_FLOOR"""))
        self.assertEqual(norm(block_text(values, "te_ai_ig_bonus_law_cut")), norm("""
            value = TE_AI_IG_BONUS_LAW_CUT
            if = { limit = { is_interest_group_type = ig_trade_unions } value = TE_AI_UNION_BONUS_LAW_CUT }
            if = { limit = { is_powerful = yes } multiply = 2 }
            else_if = { limit = { ig_counts_as_marginal = yes } multiply = 0.5 }"""))
        trigger = norm(block_text(strip_comments(TRIGGERS.read_text(encoding="utf-8-sig")), "te_ai_law_costs_ig_bonus"))
        self.assertEqual(trigger.count("law = scope:law.type"), 2)      # scope:law is a law, the stance takes its type
        self.assertIn("ig_approval < TE_AI_IG_BONUS_SAFE_APPROVAL law_enactment_stance", trigger)
        self.assertIn("ig_approval < TE_AI_IG_BONUS_SAFE_APPROVAL_STRONG law_enactment_stance", trigger)

    def test_vanilla_still_gives_the_bonus_and_forecasts_the_loss_this_way(self):
        common = ROOT / "vanilla_parsed/common"
        traits = json.loads((common / "interest_group_traits.json").read_text())
        for group, entry in json.loads((common / "interest_groups.json").read_text()).items():      # one happy bonus each
            happy = [t for t in unwrap(unwrap(entry)["traits"]) if unwrap(unwrap(traits[t]).get("min_approval", "")) == "happy"]
            self.assertEqual(len(happy), 1, group)
        trait = unwrap(traits["ig_trait_industrial_organizers"])
        self.assertEqual(unwrap(trait["min_approval"]), "happy")
        self.assertIn("building_group_bg_manufacturing_throughput_add", unwrap(trait["modifier"]))
        forecast = repr(json.loads((common / "script_values.json").read_text())["law_approval_including_negative_hit"])
        self.assertIn("'add': ['=', '-5']", forecast)
        self.assertIn("'add': ['=', '-10']", forecast)


if __name__ == "__main__":
    unittest.main()
