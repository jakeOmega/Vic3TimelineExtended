"""Treaty articles: the AI's score by treaty length (play-test notes T1).

Owner, 2026-12-03: "Vanilla made some treaty articles AI value dependent on
treaty length - we may want to do the same."

Vanilla 1.15 scores a proposal's binding period in the AI's
`contextual_accept_score`, the one AI field with `scope:treaty`, with three
terms: a commitment one side gives (`guarantee_independence`,
`support_independence`, `military_assistance`, `law_commitment`), a mutual tie
(`alliance`, `defensive_pact`) and a sum paid over time (`money_transfer`). The
mod's ongoing articles take the term that fits, and its one-off articles and
concessions take none, as vanilla's transfers, treaty port, investment rights
and trade privilege take none. The terms and their figures:
`common/script_values/te_treaty_length_ai_values.txt`.

PATTERNS below declares every article in `common/treaty_articles/`, so a new
article is a decision rather than an omission: give it a pattern, or "none"
with the reason. The patterns:

  A         the source commits: vanilla's treaty_binding_period_commitment_
            acceptance, reused (the source -2 a year past five, at most -50;
            the target +1, at most +25)
  A_target  the target commits: the mod's copy of A with the sides swapped
  B         mutual: the mod's copy of vanilla's alliance term
  B_long    mutual, a link both sides would rather keep long (Grid
            Interconnection; owner, 2026-12-05): both sides gain past five
            years, as vanilla's A gives its target, at a named rate and cap
  C         a quantity given for the treaty's length: vanilla's money
            transfer factor times a rate per unit
  vanilla   the money transfer, vanilla's own article copied whole
  none      no term

docs/systems/mod_systems/treaties.md § "Treaty Length and the AI";
docs/guides/scripting_best_practices.md § "Treaty Article Scoping".
"""
import json
import os
import re
import tempfile
import unittest

from paradox_file_parser import ParadoxFileParser
from test_treaty_ai_demand_weights import body_span, treaty_articles

ROOT = os.path.dirname(os.path.abspath(__file__))
VALUES = os.path.join(ROOT, "common", "script_values", "te_treaty_length_ai_values.txt")
SEABED_VALUES = os.path.join(ROOT, "common", "script_values", "te_global_commons_seabed_ai_values.txt")
VANILLA = os.path.join(ROOT, "vanilla_parsed", "common")

DESC = '"DIPLOMATIC_ACCEPTANCE_BINDING_PERIOD"'
VANILLA_A = "treaty_binding_period_commitment_acceptance"
TARGET_A = "te_treaty_binding_period_target_commitment_acceptance"
MUTUAL = "te_treaty_binding_period_mutual_acceptance"
LONG = "te_treaty_binding_period_mutual_long_term_acceptance"
LONG_RATE = "te_treaty_length_long_term_per_year"
LONG_MAX = "te_treaty_length_long_term_max"
FACTOR = "te_treaty_binding_period_quantity_factor"
VALUE_OF = {"A": VANILLA_A, "A_target": TARGET_A, "B": MUTUAL, "B_long": LONG}

AID = "the donor (source) commits its aid"
RESTRICTION = "the conceding source is bound while the treaty stands, as in vanilla's law commitment"
ONE_OFF = "one-off: its work is done at entry into force, as vanilla's transfers"
CONCESSION = "a concession, as vanilla's treaty port, investment rights and trade privilege, which take none"
LEASE = "the lessor gives up claims for the treaty's length; the licences built on them stay the lessee's"
# Owner, 2026-12-05: "Grid Interconnection seems odd - ending it can be
# disruptive (e.g. spiking or collapsing power prices in a state), so this one
# I think they should perhaps *prefer* long terms on."
GRID = "mutual, and ending it can spike or collapse power prices, so both sides prefer a long term"

# Every article in common/treaty_articles/: (pattern, who commits or why none).
PATTERNS = {
    # A: the source commits.
    "nuclear_guarantee": ("A", "the guarantor (source) commits its umbrella"),
    "nuclear_security_assistance": ("A", "the provider (source) commits its help"),
    "nuclear_basing": ("A", "the guest (source) commits its weapons and pays their upkeep, as a guarantor"),
    "swap_line": ("A", "the provider (source) commits its line"),
    "lender_of_last_resort": ("A", "the guarantor (source) commits to the rescue"),
    "currency_peg": ("A", "the pegger (source) gives up its own rate; the anchor takes on no obligation"),
    "crisis_resolution": ("A", AID),
    "education_aid": ("A", AID),
    "healthcare_aid": ("A", AID),
    "security_aid": ("A", AID),
    "development_assistance": ("A", AID),
    "science_aid": ("A", AID),
    "science_aid_2": ("A", AID),
    "nuclear_program_aid": ("A", AID),
    "te_economic_aid": ("A", AID),
    "te_lend_lease": ("A", "the donor (source) commits its goods"),
    "request_influence": ("A", "the petitioner (source) pays and is leaned on by the bloc leader"),
    "suppress_subject_liberty": ("A", "the subject (source) concedes"),
    "enforce_privatization": ("A", RESTRICTION),
    "demilitarized_zone": ("A", RESTRICTION),
    "forced_disarmament": ("A", RESTRICTION),
    "te_renunciation_of_war": ("A", RESTRICTION),
    "enforce_emissions_reduction": ("A", RESTRICTION),
    "imposed_currency_peg": ("A", RESTRICTION),
    "debt_receivership": ("A", RESTRICTION),
    "nuclear_disarmament": ("A", RESTRICTION),
    "nuclear_program_pause": ("A", RESTRICTION),
    "end_aerosol_injection": ("A", RESTRICTION),
    "consent_aerosol_injection": ("A", "the consenting source gives up its objection"),
    "te_neutrality": ("A", "the source commits its alignment, as in a law commitment"),
    "te_favored_nation": ("none", "vanilla's trade privilege, which has no term"),
    "te_freedom_of_establishment": ("none", "vanilla's investment rights, which have no term"),
    "te_status_of_forces": ("none", "vanilla's military access, which has no term"),
    "te_stationed_forces": ("A", "vanilla's guarantee of independence, whose term it has"),
    "te_support_for_entry": ("A", "the member (source) commits its vote"),
    # A_target: the target commits.
    "extend_influence": ("A_target", "the target is leaned on while the source pays"),
    "join_united_nations": ("A_target", "the target must join the United Nations while the treaty stands"),
    "te_un_mission_support": ("A_target", "the donor (target) commits its money"),
    # B: both sides are bound.
    "intelligence_sharing_pact": ("B", "mutual"),
    "joint_military_exercises": ("B", "mutual"),
    "nuclear_arms_limitation": ("B", "mutual"),
    "cultural_exchange_program": ("B", "mutual"),
    "te_visa_waiver": ("B", "mutual"),
    "te_fai_safety_accord": ("B", "mutual"),
    "te_security_cooperation": ("B", "mutual"),
    # B_long: both sides are bound, and both would rather keep it long.
    "grid_interconnection_agreement": ("B_long", GRID),
    # C: a quantity given for the treaty's length.
    "te_seabed_lease_pacific": ("C", LEASE),
    "te_seabed_lease_atlantic": ("C", LEASE),
    "te_seabed_lease_indian": ("C", LEASE),
    "te_seabed_lease_arctic": ("C", LEASE),
    "te_seabed_lease_southern": ("C", LEASE),
    # vanilla's own term
    "money_transfer": ("vanilla", "vanilla's article, copied whole with its term"),
    "goods_transfer": ("none", "vanilla's article, which takes none, copied whole but for construction"),
    # none
    "te_war_aid": ("A", "the giver (source) commits its money"),
    "te_war_aid_payment": ("none", "the mark beside a payment script makes and ends; no one proposes it"),
    "te_io_canal_passage": ("none", "a joint project's canal: script signs and ends it; no one proposes it"),
    "te_io_canal_free": ("none", "a joint project's canal: script signs and ends it; no one proposes it"),
    "te_arms_shipment": ("none", "the mark beside a shipment script makes and ends; no one proposes it"),
    "disband_company": ("none", ONE_OFF),
    "seize_company": ("none", ONE_OFF),
    "return_cultural_property": ("none", ONE_OFF),
    "surrender_monument": ("none", ONE_OFF),
    "te_cede_colony": ("none", ONE_OFF),
    "population_transfer": ("none", ONE_OFF),
    "te_reparations": ("none", ONE_OFF),
    "te_government_loan": ("none", ONE_OFF),
    "minority_protection": ("none", CONCESSION),
    "free_port_concession": ("none", CONCESSION),
    "corporate_concessions": ("none", CONCESSION),
    "religious_mission_rights": ("none", CONCESSION),
    "archaeological_concession": ("none", CONCESSION),
    "excavation_permit": ("none", CONCESSION),
}
KINDS = {"A": "directed", "A_target": "directed", "B": "mutual", "B_long": "mutual", "C": "directed"}


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def field(text, header):
    """The body of the first `header = { ... }` line, or None."""
    m = re.search(rf"(?m)^\s*{header} = \{{", text)
    if not m:
        return None
    start, end = body_span(text, m)
    return text[start:end]


def without_comments(text):
    return "\n".join(line.split("#", 1)[0] for line in text.split("\n"))


def parsed(path):
    parser = ParadoxFileParser()
    parser.parse_file(path, False)
    return json.loads(json.dumps(parser.data))


def vanilla(kind):
    with open(os.path.join(VANILLA, f"{kind}.json"), encoding="utf-8") as f:
        return json.load(f)


def vanilla_contextual(name):
    return vanilla("treaty_articles")[name][1]["ai"][1]["contextual_accept_score"][1]


def length_term(contextual):
    """The `if` of a vanilla contextual score whose limit reads the binding period."""
    ifs = contextual["if"]
    ifs = ifs if isinstance(ifs[0], list) else [ifs]
    term, = [b for _, b in ifs if "scope:treaty.binding_period" in b["limit"][1]]
    return term


class ArticlePatternTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.articles = treaty_articles()

    def test_every_article_declares_a_pattern(self):
        self.assertEqual(set(self.articles) - set(PATTERNS), set(),
                         "a new treaty article: give it a pattern in PATTERNS, or 'none' with the reason")
        self.assertEqual(set(PATTERNS) - set(self.articles), set(), "PATTERNS names an article that is gone")
        for name, (pattern, why) in PATTERNS.items():
            self.assertIn(pattern, ("A", "A_target", "B", "B_long", "C", "vanilla", "none"), name)
            self.assertTrue(why, name)

    def contextual(self, name):
        return field(without_comments(self.articles[name][2]), r"\t\tcontextual_accept_score")

    def test_each_article_carries_its_term(self):
        for name, (pattern, _) in PATTERNS.items():
            with self.subTest(article=name, pattern=pattern):
                body = self.articles[name][1]
                score = self.contextual(name)
                if pattern == "none":
                    self.assertNotIn("binding_period", without_comments(self.articles[name][2]))
                    continue
                self.assertIsNotNone(score, "no contextual_accept_score")
                if pattern in KINDS:
                    self.assertRegex(body, rf"(?m)^\tkind = {KINDS[pattern]}\b")
                if pattern in VALUE_OF:
                    term = field(score, "add")
                    self.assertIn(f"desc = {DESC}", term)
                    self.assertRegex(term, rf"(?m)^\s*value = {VALUE_OF[pattern]}\s*$")
                    others = set(VALUE_OF.values()) - {VALUE_OF[pattern]}
                    self.assertFalse(any(v in score for v in others), "two patterns")
                elif pattern == "C":
                    self.assertRegex(body, r"required_inputs = \{\s*quantity\s*\}")
                    self.assertIn("exists = scope:article.input_quantity", score)
                    self.assertIn(f"{FACTOR} > 0", score)
                    give = score[score.index("scope:source_country ?= this"):score.index("else = {")]
                    take = score[score.index("else = {"):]
                    self.assertIn("subtract = {", give)
                    self.assertIn(f"desc = {DESC}", give)
                    self.assertIn("multiply = te_seabed_ai_lease_length_give", give)
                    self.assertIn(f"multiply = {FACTOR}", give)
                    self.assertIn(f"desc = {DESC}", take)
                    self.assertIn("multiply = te_seabed_ai_lease_length_take", take)
                    self.assertIn("max = te_seabed_ai_lease_length_take_max", take)
                    self.assertIn(f"multiply = {FACTOR}", take)

    def test_the_length_is_read_only_in_contextual_accept_score(self):
        """`inherent_accept_score` has no treaty (treaty_evaluation_scope_audit,
        check 3), and proposal or war goal weights are no place for it."""
        for name in PATTERNS:
            with self.subTest(article=name):
                ai = without_comments(self.articles[name][2])
                score = self.contextual(name) or ""
                self.assertEqual(ai.count("binding_period"), score.count("binding_period"))

    def test_one_offs_take_none(self):
        """An article that acts once binds nobody for the treaty's length."""
        for name, (pattern, why) in PATTERNS.items():
            with self.subTest(article=name):
                one_time = re.search(r"(?m)^\tflags = \{[^}]*\bis_one_time\b", self.articles[name][1])
                self.assertEqual(bool(one_time), why == ONE_OFF)

    def test_the_goods_transfer_is_vanillas_without_construction(self):
        with open(os.path.join(ROOT, "common", "treaty_articles", "13_goods_transfer.txt"), encoding="utf-8-sig") as f:
            text = f.read()
        ban = "NOT = { this = g:construction }"
        guard = "is_country_alive = yes"
        self.assertEqual(text.count(ban), 2)
        self.assertEqual(text.count(guard), 2)
        mine = ParadoxFileParser()
        path = os.path.join(tempfile.mkdtemp(), "article.txt")
        with open(path, "w", encoding="utf-8-sig") as f:
            reach = "is_market_reachable_for_trade = scope:article.target_country.market"
            text = text.replace(f"AND = {{ {guard} {reach} }}", reach)
            f.write(text.replace(ban, "").replace(guard, ""))
        mine.parse_file(path)
        with open(os.path.join(VANILLA, "treaty_articles.json"), encoding="utf-8") as f:
            vanilla = json.load(f)
        self.assertEqual(json.loads(json.dumps(mine.data))["goods_transfer"][-1], vanilla["goods_transfer"][-1])

    def test_the_money_transfer_is_vanillas(self):
        mine = parsed(os.path.join(ROOT, "common", "treaty_articles", "05_transfer_money.txt"))
        self.assertEqual(mine["money_transfer"][1]["ai"][1]["contextual_accept_score"][1],
                         vanilla_contextual("money_transfer"))


class VanillaFiguresTest(unittest.TestCase):
    """The mod's values hold vanilla's figures, so a vanilla patch that
    changes them fails here rather than leaving the mod's articles behind."""

    @classmethod
    def setUpClass(cls):
        cls.values = parsed(VALUES)
        cls.text = without_comments(read(VALUES))

    def test_a_is_vanillas_own_value(self):
        self.assertIn(VANILLA_A, vanilla("script_values"))
        self.assertNotIn(VANILLA_A, self.values)
        for dirpath, _, files in os.walk(os.path.join(ROOT, "common", "script_values")):
            for fname in files:
                if fname.endswith(".txt"):
                    self.assertNotRegex(read(os.path.join(dirpath, fname)), rf"(?m)^{VANILLA_A} = ",
                                        f"{fname} overrides vanilla's {VANILLA_A}")

    def test_a_target_is_vanillas_a_with_the_sides_swapped(self):
        expected = json.loads(json.dumps(vanilla("script_values")[VANILLA_A])
                              .replace("scope:source_country", "scope:target_country"))
        self.assertEqual(self.values[TARGET_A], expected)

    def test_b_is_vanillas_alliance_term(self):
        for article in ("alliance", "defensive_pact"):
            with self.subTest(article=article):
                term = length_term(vanilla_contextual(article))
                mine = self.values[MUTUAL][1]["if"][1]
                self.assertEqual(mine["limit"], term["limit"])
                charge = term["subtract"][1]
                self.assertEqual(charge["desc"][1], DESC)
                for op in ("value", "divide", "subtract", "max"):
                    self.assertEqual(mine[op], charge[op], op)
                self.assertEqual(mine["multiply"], [charge["multiply"], ["=", "-1"]])
        # In this order: the cap before the sign.
        ops = re.findall(r"(?m)^\t\t(\w+) = ([^\s{]+)$", field(self.text, MUTUAL))
        self.assertEqual([op for op, _ in ops], ["value", "divide", "multiply", "subtract", "max", "multiply"])
        self.assertEqual(ops[-1], ("multiply", "-1"))

    def test_b_long_is_vanillas_target_gain_on_both_sides(self):
        """B_long gives both sides the gain vanilla's A gives its target, at a
        named rate and cap: no side test, no sign flip."""
        gain = vanilla("script_values")[VANILLA_A][1]["if"][1]
        mine = self.values[LONG][1]["if"][1]
        self.assertEqual(mine["limit"], gain["limit"])
        for op in ("value", "subtract", "divide"):
            self.assertEqual(mine[op], gain["else"][1][op], op)
        self.assertEqual(mine["multiply"], ["=", LONG_RATE])
        self.assertEqual(mine["max"], ["=", LONG_MAX])
        ops = re.findall(r"(?m)^\t\t(\w+) = ([^\s{]+)$", field(self.text, LONG))
        self.assertEqual([op for op, _ in ops], ["value", "subtract", "divide", "multiply", "max"])
        for name in (LONG_RATE, LONG_MAX):
            with self.subTest(value=name):
                self.assertGreater(float(self.values[name][1]), 0, "B_long must gain, not cost")

    def test_c_is_vanillas_money_transfer_factor(self):
        term = length_term(vanilla_contextual("money_transfer"))
        mine = self.values[FACTOR][1]["if"][1]
        limit = dict(term["limit"][1])
        del limit["exists"]  # the article's own guard: exists = scope:article.input_quantity
        self.assertEqual(mine["limit"][1], limit)
        factor = term["if"][1]["subtract"][1]["multiply"][1]
        self.assertEqual({op: mine[op] for op in ("value", "subtract", "divide", "max")}, factor)

    def test_each_value_weighs_only_a_proposal(self):
        for name in (TARGET_A, MUTUAL, LONG, FACTOR):
            with self.subTest(value=name):
                self.assertEqual(self.values[name][1]["value"], ["=", "0"])
                self.assertEqual(self.values[name][1]["if"][1]["limit"][1]["NOT"],
                                 ["=", {"exists": ["=", "scope:is_treaty_active"]}])

    def test_the_lease_rates_are_named(self):
        text = without_comments(read(SEABED_VALUES))
        rates = {k: float(v) for k, v in
                 re.findall(r"(?m)^(te_seabed_ai_lease_length_\w+) = ([\d.]+)\s*$", text)}
        self.assertEqual(set(rates), {"te_seabed_ai_lease_length_give", "te_seabed_ai_lease_length_take",
                                      "te_seabed_ai_lease_length_take_max"})
        # The lessor's cost outweighs the lessee's gain, as vanilla's payer's does its receiver's.
        self.assertGreater(rates["te_seabed_ai_lease_length_give"], rates["te_seabed_ai_lease_length_take"])
        self.assertGreater(rates["te_seabed_ai_lease_length_take_max"], 0)


if __name__ == "__main__":
    unittest.main()
