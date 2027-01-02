"""Neutrality, and fellow members' cheaper versions of four vanilla articles (the owner, 2026-12-28)."""
import json
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARTICLES = ROOT / "common" / "treaty_articles"
VANILLA = json.loads((ROOT / "vanilla_parsed/common/treaty_articles.json").read_text(encoding="utf-8"))
LOOKUP = json.loads((ROOT / "vanilla_parsed/lookup/scripted_triggers.json").read_text(encoding="utf-8"))
DEALS = {"te_favored_nation": "trade_privilege", "te_freedom_of_establishment": "foreign_investment_rights",
         "te_status_of_forces": "military_access", "te_stationed_forces": "guarantee_independence"}


def code(path):
    return re.sub(r"#[^\n]*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(text, name):
    start = re.search(rf"(?m)^\t*{re.escape(name)} = \{{", text).end()
    depth, at = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(text[at], 0)
        at += 1
    return text[start:at - 1]


REQUIRED = code("common/treaty_articles/132_vanilla_requirements.txt")
ORDINARY = code("common/treaty_articles/134_ordinary_deals.txt")
MEMBERS = code("common/treaty_articles/133_members_deals.txt")
NEUTRAL = code("common/treaty_articles/131_neutrality.txt")
TRIGGERS = code("common/scripted_triggers/te_members_deals_triggers.txt")


class MembersDealsTest(unittest.TestCase):
    def test_each_costs_no_more_than_half(self):
        for name, old in DEALS.items():
            with self.subTest(name):
                cost = int(re.search(r"(?m)^\tcost = (\d+)", block(MEMBERS, name)).group(1))
                self.assertLessEqual(cost, float(VANILLA[old][1]["cost"][1]) / 2)

    def test_each_does_what_vanillas_does(self):
        """The engine's flag is what makes it one; the leverage and the freeze are vanilla's too."""
        for name, old in DEALS.items():
            with self.subTest(name):
                body, was = block(MEMBERS, name), VANILLA[old][1]
                flags = set(block(body, "flags").split())
                self.assertEqual(flags, set(was["flags"][1]) - {"can_be_enforced"})
                for field in ("relations_improvement_max", "max_target_involvement", "relations_progress_per_day"):
                    self.assertEqual(re.search(rf"(?m)^\t{field} = (\S+)", body).group(1), str(was[field][1]))
                for field in ("source_modifier", "target_modifier", "non_fulfillment"):
                    self.assertEqual(f"\t{field} = {{" in body, field in was, field)

    def test_only_fellow_members_and_only_while_they_are(self):
        for name in DEALS:
            with self.subTest(name):
                body = block(MEMBERS, name)
                self.assertIn("te_md_fellows", block(body, "visible"))
                self.assertRegex(body, r"requirement_to_maintain = \{\s*trigger = \{\s*custom_tooltip = \{\s*text = \w+\s*"
                                       r"scope:source_country = \{ te_md_fellows")

    def test_the_two_versions_never_stand_together(self):
        for name, old in DEALS.items():
            with self.subTest(name):
                self.assertIn(f"NOT = {{ te_md_granted = {{ TYPE = {name} }} }}", block(ORDINARY, f"REPLACE:{old}"))
                body = block(MEMBERS, name)
                self.assertIn(old, block(body, "mutual_exclusions").split())
                self.assertIn(f"te_md_ordinary_elsewhere = {{ TYPE = {old} }}", block(body, "can_ratify"))

    def test_neither_is_offered_while_the_other_stands(self):
        """The owner, 2026-12-29. visible knows the two countries alone, so it asks their treaties."""
        for name, old in DEALS.items():
            with self.subTest(name):
                self.assertIn(f"NOT = {{ te_md_has = {{ TYPE = {old} WITH = other_country }} }}",
                              block(block(MEMBERS, name), "visible"))
                self.assertIn(f"NOT = {{ te_md_has = {{ TYPE = {name} WITH = other_country }} }}",
                              block(block(ORDINARY, f"REPLACE:{old}"), "visible"))

    def test_the_ordinary_ones_are_vanillas_but_for_those_two_lines(self):
        from paradox_file_parser import ParadoxFileParser
        parser = ParadoxFileParser()
        for name, old in DEALS.items():
            with self.subTest(old):
                text = f"{old} = {{" + block(ORDINARY, f"REPLACE:{old}") + "}\n"
                text, seen = re.subn(rf"NOT = \{{ te_md_has = \{{ TYPE = {name} WITH = other_country \}} \}}", "", text)
                text, ends = re.subn(r"\n\trequirement_to_maintain = \{\s*trigger = \{\s*custom_tooltip = \{\s*text = te_md_have_\w+\s*"
                                     rf"scope:source_country = \{{ NOT = \{{ te_md_granted = \{{ TYPE = {name} \}} \}} \}}\s*\}}\s*\}}\s*\}}", "", text)
                self.assertEqual((seen, ends), (1, 1))
                text, named = re.subn(rf"\n\tmutual_exclusions = \{{\s*{name}\s*\}}|\t\t{name}\n", "", text)
                self.assertEqual(named, 1)
                # Two of them rule an embargo out, so neither is signed under sanctions (te_sx_may_deal).
                text = re.sub(r"\n\t\tcustom_tooltip = \{\s*text = te_sx_no_deal_tt\s*te_sx_may_deal = yes\s*\}", "", text)
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "a.txt"
                    path.write_text(text, encoding="utf-8")
                    parser.parse_file(str(path))
                self.assertEqual(json.loads(json.dumps(parser.data[old])), VANILLA[old])

    def test_every_exclusion_holds_whichever_is_added_first(self):
        """The game asks mutual_exclusions only of the article being added (seen in game, 2026-12-29)."""
        names = {k: set(v[1]["mutual_exclusions"][1]) if "mutual_exclusions" in v[1] else set() for k, v in VANILLA.items()}
        vanillas = set(names)
        for path in ARTICLES.glob("*.txt"):
            text = code(path.relative_to(ROOT))
            for name in re.findall(r"(?m)^(?:REPLACE:)?(\w+) = \{", text):
                body = block(text, f"REPLACE:{name}" if f"REPLACE:{name} = {{" in text else name)
                found = re.search(r"(?m)^\tmutual_exclusions = \{([^}]*)\}", body)
                names[name] = set(found.group(1).split()) if found else set()
        # Vanilla's own that the mod doesn't copy: the mod article asks the draft in can_ratify.
        asked = {("te_neutrality", "alliance")} | {("te_stationed_forces", x) for x in (
            "alliance", "defensive_pact", "establish_protectorate", "establish_tributary")}
        one_sided = {(a, b) for a, others in names.items() for b in others
                     if a != b and a not in names[b] and not {a, b} <= vanillas}
        self.assertEqual(one_sided, asked)
        drafted = block(TRIGGERS, "te_md_pact_drafted")
        for _, other in asked:
            self.assertIn(f"has_type = {other}", drafted)
        self.assertIn("any_scope_article_option = { has_type = alliance }", block(NEUTRAL, "can_ratify"))
        self.assertIn("te_md_pact_drafted = yes", block(block(MEMBERS, "te_stationed_forces"), "can_ratify"))
        for name, old in DEALS.items():
            self.assertIn(f"te_md_drafted = {{ TYPE = {old} }}", block(block(MEMBERS, name), "can_ratify"))

    def test_whatever_asks_for_one_asks_for_both(self):
        for trigger, old in (("te_md_is_trade_privilege", "trade_privilege"),
                             ("te_md_is_investment_rights", "foreign_investment_rights"),
                             ("te_md_is_guarantee", "guarantee_independence")):
            self.assertIn(f"has_type = {old}", block(TRIGGERS, trigger))
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                # The fund withdraws the very treaty it made, and no members' deal.
                if path.name in ("te_members_deals_triggers.txt", "134_ordinary_deals.txt", "te_io_fund_effects.txt"):
                    continue
                found = re.search(r"has_type = (trade_privilege|foreign_investment_rights|guarantee_independence)\b",
                                  re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig")))
                self.assertIsNone(found, f"{path.name}: ask the te_md_is_ trigger")

    def test_the_restated_triggers_are_vanillas_but_for_the_type(self):
        path = "common/scripted_triggers/00_a_te_members_deals_vanilla_triggers.txt"
        text = code(path)
        for name, ours, old in (("has_treaty_trade_privilege_with", "te_md_is_trade_privilege", "trade_privilege"),
                                ("has_treaty_foreign_investment_rights_with", "te_md_is_investment_rights",
                                 "foreign_investment_rights"),
                                ("has_treaty_guarantee_independence_with", "te_md_is_guarantee", "guarantee_independence")):
            with self.subTest(name):
                self.assertLess(Path(path).name, LOOKUP[name]["file"], "the first definition wins")
                was = re.sub(r'[\[\]{}",:=]', " ", json.dumps(LOOKUP[name]["body"])).split()
                now = re.sub(r"[{}=]", " ", block(text, name).replace(f"{ours} = yes", f"has_type = {old}")).split()
                self.assertEqual(now, was)


class NeutralityTest(unittest.TestCase):
    def test_what_it_rules_out(self):
        """Alliances with anyone; defensive pacts but with the country it was promised to."""
        alliance, pact = block(REQUIRED, "INJECT:alliance"), block(REQUIRED, "INJECT:defensive_pact")
        for side, other in (("first", "second"), ("second", "first")):
            self.assertIn(f"scope:{side}_country = {{ te_neutral_country = no }}", alliance)
            self.assertIn(f"te_neutral_toward_others = {{ WITH = {other}_country }}", block(pact, f"scope:{side}_country"))
        self.assertNotIn("guarantee_independence", REQUIRED)
        self.assertNotIn("te_neutral", ORDINARY)

    def test_the_mark(self):
        self.assertIn("country_te_neutral_bool = yes", block(NEUTRAL, "source_modifier"))
        types = code("common/modifier_type_definitions/te_neutrality_modifier_types.txt")
        self.assertIn("script_only = yes", block(types, "country_te_neutral_bool"))

    def test_no_seat_in_a_defense_organization(self):
        self.assertIn("te_neutral_country = yes", block(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_unbound"))
        self.assertIn("te_neutral_leave_defense = yes", block(NEUTRAL, "on_entry_into_force"))

    def test_no_way_out_of_an_alliance_by_agreement(self):
        """A war goal asks possible and not can_ratify, so only a war ends alliances for free."""
        self.assertIn("te_neutral_unallied", block(NEUTRAL, "can_ratify"))
        self.assertNotIn("te_neutral_unallied", block(NEUTRAL, "possible"))


if __name__ == "__main__":
    unittest.main()
