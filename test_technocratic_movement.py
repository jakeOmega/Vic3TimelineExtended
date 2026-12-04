"""The Technocratic Movement (2026-12-04): a movement for Technocracy that a technocratic cultural power makes likely.

The owner's play-test note: "We might want to make a Technocracy movement that is likely to spawn if there are cultural
hegemons with that model - else not much can push it". docs/systems/mod_systems/cultural_hegemony.md § The Technocratic
Movement has the design.

- its ideology names every law of Distribution of Power, strongly approves of Technocracy and approves of nothing but
  Technocracy and Algorithmic Governance;
- the movement forms with Central Archives and not under either law, disbands under either, and reads its creation
  weight from one script value; nothing in it reads is_ai;
- the creation weight's steps, and the PR's worked cases: a twentieth of a peer's (100) with no technocratic power,
  several peers' under a leader running the model; the pop-support multiplier, below 1 with no technocratic share;
- vanilla's post-defeat damping, at movement scope;
- the cultural hegemony's Technocratic model pushes on it first;
- its localization, the shared icon's allowlist entry, and the docs that describe it.
"""
import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
IDEOLOGIES = ROOT / "common/ideologies/extra_ideologies.txt"
MOVEMENTS = ROOT / "common/political_movements/new_ideological_movements.txt"
VALUES = ROOT / "common/script_values/te_technocratic_movement_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_technocratic_movement_triggers.txt"
CH_EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
LAWS_DIR = ROOT / "common/laws"
VANILLA_LAWS = ROOT / "vanilla_parsed/common/laws.json"
LOC_DIR = ROOT / "localization/english"
ALLOWLIST = ROOT / "common/_meta/duplicate_image_allowlist.yml"
CH_DOC = ROOT / "docs/systems/mod_systems/cultural_hegemony.md"
GUIDE = ROOT / "docs/player_guide/06-politics.md"
PLAYTEST = ROOT / "docs/testing/cultural-hegemony-playtest.md"

GROUP = "lawgroup_distribution_of_power"
PEER_WEIGHT = 100  # most of vanilla's ideological movements and the mod's other four


def entries(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def parse(path):
    parser = ParadoxFileParser()
    return parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]


def field(block, key):
    return next((value for k, _, value in entries(block) if k == key), None)


def top(path, name):
    return next(value for key, _, value in entries(parse(path)) if key == name)


def flat(node):
    """Every key and scalar value in a block, as one string, for 'mentions' checks."""
    out = []
    for key, _, value in entries(node):
        out.append(str(key))
        out.append(flat(value) if isinstance(value, (dict, list)) else str(value))
    return " ".join(out)


def dop_laws():
    """The group's laws that take a stance of their own: vanilla's and the mod's, less variants (a law with a parent
    inherits its parent's stance)."""
    out = set()
    for name, body in json.loads(VANILLA_LAWS.read_text(encoding="utf-8")).items():
        block = body[1] if isinstance(body, list) else body
        if block.get("group", [None, None])[1] == GROUP and "parent" not in block:
            out.add(name)
    for path in LAWS_DIR.glob("*.txt"):
        for name, _, block in entries(parse(path)):
            if ":" in str(name) or not isinstance(block, (dict, list)):
                continue
            if field(block, "group") == GROUP and field(block, "parent") is None:
                out.add(name)
    return out


def shape(node):
    """A block as nested (key, operator, value) tuples in file order, for checking a script value's steps."""
    return tuple((k, op, shape(v) if isinstance(v, (dict, list)) else v) for k, op, v in entries(node))


def number(name):
    parser = ParadoxFileParser()
    parser.parse_file(str(VALUES), apply_directives=False)
    return float(parser.data[name][1])


def loc_keys():
    keys = {}
    for path in LOC_DIR.glob("*_l_english.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'^ ([A-Za-z0-9_.]+):\d* "(.*)"$', line)
            if m:
                keys[m.group(1)] = m.group(2)
    return keys


class IdeologyTests(unittest.TestCase):
    def setUp(self):
        self.stances = {k: v for k, _, v in entries(field(top(IDEOLOGIES, "ideology_technocratic_movement"), GROUP))}

    def test_every_law_of_the_group_is_named(self):
        laws = dop_laws()
        self.assertIn("law_technocracy", laws)
        self.assertIn("law_algorithmic_governance", laws)
        self.assertEqual(set(self.stances), laws, "an unnamed law is neutral; a named stranger is ignored")

    def test_it_wants_technocracy_and_approves_of_nothing_else_but_algorithmic_rule(self):
        self.assertEqual(self.stances["law_technocracy"], "strongly_approve")
        self.assertEqual(self.stances["law_algorithmic_governance"], "approve")
        approving = {law for law, stance in self.stances.items() if stance.endswith("approve")
                     and not stance.endswith("disapprove")}
        self.assertEqual(approving, {"law_technocracy", "law_algorithmic_governance"})

    def test_only_the_group_it_cares_about(self):
        block = top(IDEOLOGIES, "ideology_technocratic_movement")
        self.assertEqual({k for k, _, _ in entries(block)}, {"icon", GROUP})


class MovementTests(unittest.TestCase):
    def setUp(self):
        self.block = top(MOVEMENTS, "movement_technocratic")

    def test_its_ideology_and_category(self):
        self.assertEqual(field(self.block, "category"), "movement_category_ideological")
        self.assertEqual(field(self.block, "ideology"), "ideology_technocratic_movement")

    def test_forms_with_central_archives_until_its_demand_is_met(self):
        creation = field(self.block, "creation_trigger")
        self.assertEqual(field(creation, "has_technology_researched"), "central_archives")
        self.assertEqual(field(field(creation, "NOT"), "te_tcm_demand_met"), "yes")
        self.assertEqual(field(field(self.block, "disband_trigger"), "te_tcm_demand_met"), "yes")
        demand = flat(top(TRIGGERS, "te_tcm_demand_met"))
        self.assertIn("law_type:law_technocracy", demand)
        self.assertIn("law_type:law_algorithmic_governance", demand)

    def test_the_weight_is_one_script_value(self):
        self.assertEqual(field(field(self.block, "creation_weight"), "value"), "te_tcm_creation_weight")

    def test_no_is_ai_anywhere(self):
        # Asymmetric outcomes go through shared mechanics (a soft cap), never through is_ai
        for path in (MOVEMENTS, VALUES, TRIGGERS):
            text = path.read_text(encoding="utf-8-sig")
            if path == MOVEMENTS:
                start = text.index("movement_technocratic = {")
                text = text[start:]
            self.assertNotIn("is_ai", re.sub(r"#.*", "", text), path.name)

    def test_pop_support_is_suppressible_and_shows_the_example_abroad(self):
        weight = flat(field(self.block, "pop_support_weight"))
        for desc in ("concept_suppressed", "concept_bolstered", "POP_ENGINEERS", "POP_ACADEMICS", "POP_BUREAUCRATS",
                     "POP_CLERKS", "POP_LITERACY", "TE_TECHNOCRATIC_MODEL_ABROAD"):
            self.assertIn(desc, weight)
        self.assertIn("owner.te_tcm_pop_example_mult", weight)

    def test_post_defeat_damping_at_movement_scope(self):
        # Vanilla's 19 ideological movements end additional_radicalism_factors with this line. It reads
        # this.days_since_movement_defeated, so it must sit at movement scope, not inside owner = { }.
        factors = list(entries(field(self.block, "additional_radicalism_factors")))
        self.assertEqual(factors[-1], ("add", "=", "movement_radicalism_suppressed_after_civil_war"))
        for key, _, value in factors:
            if isinstance(value, (dict, list)):
                self.assertNotIn("movement_radicalism_suppressed_after_civil_war", flat(value), key)

    def test_the_pop_support_cap_applies_everywhere(self):
        # The multiplier is read for every pop with an owner, not only where the model counts: with no
        # technocratic share it is te_tcm_pop_floor, below 1, which is the soft cap on forming.
        weight = list(entries(field(self.block, "pop_support_weight")))
        key, _, last = weight[-1]
        self.assertEqual(key, "if")
        self.assertEqual(shape(last), (
            ("limit", "=", (("exists", "=", "owner"),)),
            ("multiply", "=", (("value", "=", "owner.te_tcm_pop_example_mult"),
                               ("desc", "=", '"TE_TECHNOCRATIC_MODEL_ABROAD"'))),
        ))

    def test_never_secedes(self):
        self.assertEqual(field(field(field(self.block, "secession"), "possible"), "always"), "no")


class CreationWeightTests(unittest.TestCase):
    """The weight's figures, the steps of the script value, and the cases the PR and cultural_hegemony.md give."""

    @classmethod
    def setUpClass(cls):
        cls.base = number("te_tcm_base_weight")
        cls.min_share = number("te_tcm_min_share")
        cls.max_share = number("te_tcm_max_share")
        cls.per_point = number("te_tcm_weight_per_share_point")
        cls.per_benchmark = number("te_tcm_weight_per_benchmark")
        cls.step = number("te_tcm_tech_step")
        cls.pop_floor = number("te_tcm_pop_floor")
        cls.pop_per_point = number("te_tcm_pop_per_share_point")

    def weight(self, share, benchmark, techs):
        # te_tcm_creation_weight's steps, in its order (test_the_script_values_steps holds the order)
        w = self.base
        if share >= self.min_share:
            w += (min(share, self.max_share) - self.min_share) * self.per_point
        w += benchmark * self.per_benchmark
        return w * (1 + self.step * techs)

    def pop_mult(self, share):
        m = self.pop_floor
        if share >= self.min_share:
            m += (min(share, self.max_share) - self.min_share) * self.pop_per_point
        return m

    def test_no_technocratic_power(self):
        self.assertEqual(self.weight(share=4, benchmark=0, techs=0), 5)
        self.assertAlmostEqual(self.weight(share=4, benchmark=0, techs=3), 8.75)
        self.assertLess(self.weight(share=4, benchmark=0, techs=3), PEER_WEIGHT / 10)

    def test_the_share_ramps_without_a_step(self):
        self.assertEqual(self.weight(share=5, benchmark=0, techs=0), self.weight(share=4.9, benchmark=0, techs=0))
        self.assertAlmostEqual(self.weight(share=6, benchmark=0, techs=0), 10)
        self.assertAlmostEqual(self.pop_mult(5), self.pop_mult(4.9))

    def test_one_strong_technocratic_leader(self):
        benchmark = (30 - 1) / 100 * 3
        self.assertAlmostEqual(benchmark, 0.87)
        self.assertAlmostEqual(self.weight(share=30, benchmark=benchmark, techs=2), 325.5)
        self.assertGreater(self.weight(share=30, benchmark=benchmark, techs=2), 3 * PEER_WEIGHT)

    def test_a_technocratic_runner_up(self):
        self.assertAlmostEqual(self.weight(share=20, benchmark=0, techs=2), 120)

    def test_the_pop_support_multiplier(self):
        self.assertAlmostEqual(self.pop_mult(0), 0.6)
        self.assertLess(self.pop_mult(0), 1)
        self.assertAlmostEqual(self.pop_mult(25), 1)
        self.assertAlmostEqual(self.pop_mult(30), 1.1)
        self.assertAlmostEqual(self.pop_mult(90), 1.7)

    def test_the_script_values_steps(self):
        # The Python formula above is only as good as this: the script value's own steps, in order
        self.assertEqual(shape(top(VALUES, "te_tcm_creation_weight")), (
            ("value", "=", "te_tcm_base_weight"),
            ("if", "=", (
                ("limit", "=", (("te_tcm_model_counts", "=", "yes"),)),
                ("add", "=", (("value", "=", "global_var:ch_ideology_technocratic_share"),
                              ("max", "=", "te_tcm_max_share"),
                              ("subtract", "=", "te_tcm_min_share"),
                              ("multiply", "=", "te_tcm_weight_per_share_point"))),
            )),
            ("if", "=", (
                ("limit", "=", (("te_tcm_leader_pull_counts", "=", "yes"),)),
                ("add", "=", (("value", "=", "var:ch_benchmark_applied"),
                              ("multiply", "=", "te_tcm_weight_per_benchmark"))),
            )),
            ("multiply", "=", "te_tcm_tech_mult"),
        ))
        self.assertEqual(shape(top(VALUES, "te_tcm_pop_example_mult")), (
            ("value", "=", "te_tcm_pop_floor"),
            ("if", "=", (
                ("limit", "=", (("te_tcm_model_counts", "=", "yes"),)),
                ("add", "=", (("value", "=", "global_var:ch_ideology_technocratic_share"),
                              ("max", "=", "te_tcm_max_share"),
                              ("subtract", "=", "te_tcm_min_share"),
                              ("multiply", "=", "te_tcm_pop_per_share_point"))),
            )),
        ))

    def test_the_script_value_has_the_formulas_terms(self):
        text = flat(top(VALUES, "te_tcm_creation_weight"))
        for term in ("te_tcm_base_weight", "te_tcm_model_counts", "global_var:ch_ideology_technocratic_share",
                     "te_tcm_max_share", "te_tcm_weight_per_share_point", "te_tcm_leader_pull_counts",
                     "var:ch_benchmark_applied", "te_tcm_weight_per_benchmark", "te_tcm_tech_mult"):
            self.assertIn(term, text)
        tech = flat(top(VALUES, "te_tcm_tech_mult"))
        for t in ("philosophical_pragmatism", "modern_management_techniques", "computing_machines"):
            self.assertIn(t, tech)
        self.assertEqual(tech.count("te_tcm_tech_step"), 3)

    def test_the_counting_triggers(self):
        counts = flat(top(TRIGGERS, "te_tcm_model_counts"))
        self.assertIn("je_cultural_hegemony", counts)
        self.assertIn("te_tcm_min_share", counts)
        # 13 is ch_set_political_model's code for the Technocratic model
        self.assertEqual(shape(top(TRIGGERS, "te_tcm_leader_pull_counts")), (
            ("global_var:ch_rank_1_ideology", "?=", "13"),
            ("ch_trails_hegemon", "=", "yes"),
        ))


class HegemonyTests(unittest.TestCase):
    def test_the_technocratic_model_pushes_on_it_first(self):
        text = CH_EFFECTS.read_text(encoding="utf-8-sig")
        branch = re.search(r"scope:cultural_hegemon = \{ var:ch_model = 13 \} \}\s*"
                           r"ch_apply_primary_or_fallback_movement_pressure = \{(.*?)\}", text, re.S)
        self.assertIsNotNone(branch)
        body = branch.group(1)
        self.assertIn("PRIMARY = movement_technocratic", body)
        self.assertIn("FALLBACK_1 = movement_positivist", body)
        self.assertIn("FALLBACK_2 = movement_transhumanist", body)


class TextAndDocsTests(unittest.TestCase):
    def test_loc_keys(self):
        keys = loc_keys()
        for key in ("movement_technocratic", "movement_technocratic_name", "movement_technocratic_short",
                    "ideology_technocratic_movement", "ideology_technocratic_movement_desc",
                    "TE_TECHNOCRATIC_MODEL_ABROAD", "LAW_HEREDITARY_BUREAUCRATS"):
            with self.subTest(key=key):
                self.assertIn(key, keys)
                self.assertTrue(keys[key])

    def test_the_shared_icon_is_allowed(self):
        icon = field(top(IDEOLOGIES, "ideology_technocratic_movement"), "icon").strip('"')
        self.assertEqual(icon, "gfx/interface/icons/ideology_icons/technocratic.dds")
        self.assertIn("  - ideology_technocratic_movement\n", ALLOWLIST.read_text(encoding="utf-8"))

    def test_the_docs_describe_it(self):
        self.assertIn("## The Technocratic Movement", CH_DOC.read_text(encoding="utf-8"))
        self.assertIn("| Technocratic Movement |", GUIDE.read_text(encoding="utf-8"))
        self.assertIn("## The Technocratic Movement", PLAYTEST.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
