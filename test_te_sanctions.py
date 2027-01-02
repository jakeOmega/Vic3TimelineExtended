"""Sanctions with a cause (docs/systems/mod_systems/sanctions.md): the replaced embargo is vanilla's but for the few places
that ask for a cause, every cause is known everywhere one is read, no rule names a country, and what the system puts on a
country has one place that takes it off again."""
import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent


def code(rel):
    return re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


EFFECTS = code("common/scripted_effects/te_sanctions_effects.txt")
TRIGGERS = code("common/scripted_triggers/te_sanctions_triggers.txt")
VALUES = code("common/script_values/te_sanctions_values.txt")
CUSTOM = code("common/customizable_localization/te_sanctions_custom_loc.txt")
IO_EFFECTS = code("common/scripted_effects/te_io_effects.txt")
FILES = [p for d in ("common", "events") for p in (ROOT / d).rglob("te_sanctions_*.txt")] + [
    ROOT / "common/diplomatic_actions/te_embargo.txt"]


def block(text, name):
    m = re.search(rf"^{name} = \{{(.*?)^\}}", text, re.M | re.S)
    assert m, name
    return m.group(1)


def plain(node):
    """The parser's and the snapshot's nesting as comparable text."""
    return json.loads(json.dumps(node))


def find(node, key):
    if isinstance(node, dict):
        if key in node:
            return node[key]
        for value in node.values():
            hit = find(value, key)
            if hit is not None:
                return hit
    return None


class EmbargoTest(unittest.TestCase):
    def test_the_rest_is_vanillas(self):
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common/diplomatic_actions/te_embargo.txt"))
        ours = next(v for k, v in parser.data.items() if k.endswith("embargo"))
        ours = plain(ours)
        vanilla = find(json.loads((ROOT / "vanilla_parsed/common/diplomatic_actions.json").read_text()), "embargo")
        ours, vanilla = ours[-1], vanilla[-1]
        self.assertEqual(ours["accept_effect"][1].pop("te_sx_accept"), ["=", "yes"])
        pact, theirs = ours["pact"][1], vanilla["pact"][1]
        self.assertIn("te_sx_act_holds", json.dumps(pact.pop("actor_can_break")))
        self.assertIn("te_sx_stands", json.dumps(ours["ai"][1]["will_break"][1].pop("NOT")))
        # What the pact waives for a cause, the AI's everyday proposal still asks: it embargoed a communist ally (2026-12-31).
        propose = ours["ai"][1]["will_propose"][1]
        self.assertEqual(propose.pop("scope:target_country.relations:root"), ["<=", "relations_threshold:poor"])
        self.assertEqual(propose.pop("has_diplomatic_relevance"), ["=", "scope:target_country"])
        # Nor is a fellow member of an organization embargoed for its laws alone.
        reasons = propose["OR"][1]
        for_laws = reasons.pop("AND")[1]
        self.assertEqual(for_laws.pop("NOT"), ["=", {"te_io_fellow": ["=", {"C": ["=", "scope:target_country"]}]}])
        reasons["scope:target_country"] = [reasons["scope:target_country"], for_laws["scope:target_country"]]
        need, need_vanilla = pact.pop("requirement_to_maintain"), theirs["requirement_to_maintain"]
        self.assertEqual(len(need), len(need_vanilla))
        changed = [json.dumps(b) for a, b in zip(need, need_vanilla) if a != b]
        self.assertEqual(len(changed), 3)
        self.assertIn("has_diplomatic_relevance", changed[0])
        self.assertIn("relations_threshold:poor", changed[1])
        self.assertIn("has_treaty_foreign_investment_rights_with", changed[2])
        for a, b in zip(need, need_vanilla):
            self.assertEqual("te_sx_stands" in json.dumps(a), a != b)
        # On record they outlive the two treaties that rule an embargo out.
        possible, theirs_possible = ours.pop("possible")[1], vanilla.pop("possible")[1]
        waived = [one[1] for one in possible["OR"]]
        for one in waived:
            self.assertIn("te_sx_sanctions", one)
        nots = [one["NOT"] for one in waived] + [possible["NOT"]]
        self.assertEqual(nots, theirs_possible["NOT"])
        theirs = {k: v for k, v in theirs.items() if k != "requirement_to_maintain"}
        self.assertEqual(pact, theirs)
        for key in vanilla:
            if key != "pact":
                self.assertEqual(ours[key], vanilla[key], key)

    def test_sorts_before_a_companions_own(self):
        self.assertLess("te_embargo.txt", "te_modern_start_embargo.txt")


class TreatiesTest(unittest.TestCase):
    def test_no_deal_that_rules_an_embargo_out_is_signed_under_sanctions(self):
        text = code("common/treaty_articles/133_members_deals.txt") + code("common/treaty_articles/134_ordinary_deals.txt")
        for name in ("te_favored_nation", "te_freedom_of_establishment", "REPLACE:trade_privilege", "REPLACE:foreign_investment_rights"):
            body = re.search(rf"^{name} = \{{(.*?)^\}}", text, re.M | re.S).group(1)
            self.assertEqual(body.count("te_sx_may_deal = yes"), 1, name)
            self.assertIn("te_sx_may_deal", re.search(r"^\tcan_ratify = \{(.*?)^\t\}", body, re.M | re.S).group(1), name)


class CausesTest(unittest.TestCase):
    CAUSES = {"te_sx_c1", "te_sx_c2", "te_sx_c3", "te_sx_c4", "te_sx_c5"}

    def test_every_cause_is_read_everywhere(self):
        for text, name in ((TRIGGERS, "te_sx_any_cause"), (TRIGGERS, "te_sx_cause_for"), (CUSTOM, "te_sx_cause_t"),
                           (EFFECTS, "te_sx_causes")):
            self.assertEqual(set(re.findall(r"te_sx_c\d", block(text, name))), self.CAUSES, name)

    def test_seized_property_is_the_claimants(self):
        self.assertRegex(block(TRIGGERS, "te_sx_cause_for"),
                         r"AND = \{\s*has_variable = te_sx_c3\s*var:te_nz_claimant \?= \$S\$")

    def test_only_who_opened_the_war_is_the_aggressor(self):
        body = block(EFFECTS, "te_sx_war_opened")
        self.assertEqual(re.findall(r"(\S+) = \{\s*trigger_event", body), ["scope:initiator"])
        self.assertNotIn("_ally", body)
        excused = block(TRIGGERS, "te_sx_play_aggression").split("NOR = {")[1]
        for name in ("te_io_play_no_attack", "dp_contain_threat", "dp_independence", "te_sx_aw", "te_sx_from"):
            self.assertIn(name, excused)

    def test_a_war_for_claimed_land_is_a_cause_the_ai_heeds_less(self):
        """The owner, 2026-12-31. Both roads, its own sanctions and an organization's, ask the same."""
        self.assertNotIn("te_sx_ac", block(TRIGGERS, "te_sx_any_cause") + block(TRIGGERS, "te_sx_cause_for"))
        for body in (block(EFFECTS, "te_sx_ai_year"), block(IO_EFFECTS, "te_io_ai_move")):
            self.assertRegex(body, r"te_sx_ai_cares_fully = yes[^¤]*chance = te_sx_ai_claim_share")

    def test_a_country_taken_whole_is_minded_by_the_order_that_stands(self):
        """Israel took Palestine and only Iran answered (2026 start, 2027-01-01). Without the UN only friends and quarreling
        neighbors mind; the friends are noted while there is a country to be a friend of."""
        minds, fully = block(TRIGGERS, "te_sx_ai_cares_for_swallowed"), block(TRIGGERS, "te_sx_ai_cares_fully_for_swallowed")
        self.assertIn("te_sx_ai_cares_for_swallowed", block(TRIGGERS, "te_sx_ai_cares"))
        self.assertIn("te_sx_ai_cares_fully_for_swallowed", block(TRIGGERS, "te_sx_ai_cares_fully"))
        for body in (minds, fully):
            self.assertIn("scope:te_sx_t = { has_variable = te_sx_gone }", body)
        self.assertRegex(minds, r'AND = \{\s*is_adjacent_to_country = scope:te_sx_t\s*"relations\(scope:te_sx_t\)" <= relations_threshold:poor')
        self.assertRegex(fully, r"AND = \{\s*te_sx_upholds_order = yes")
        taken = block(EFFECTS, "te_sx_land_taken")
        self.assertLess(taken.index("te_sx_play_swallows"), taken.index("te_sx_mourned_by"))
        self.assertLess(taken.index("te_sx_mourned_by"), taken.index("te_sx_events.3"))

    def test_a_won_civil_war_or_a_unification_swallows_nobody(self):
        excused = block(TRIGGERS, "te_sx_play_swallows")
        for name in ("te_io_play_no_attack", "dp_revolution", "dp_taiping_rebellion", "dp_sepoy_mutiny",
                     "dp_hungarian_revolution", "dp_polish_uprising", "dp_native_uprising"):
            self.assertIn(name, excused)

    def test_a_war_of_aggression_outlasts_the_war_by_a_set_time(self):
        """te_sx_c5 is only ever set for a time, and set anew only while the war is on."""
        for name in ("te_sx_attacked", "te_sx_causes"):
            self.assertEqual(re.findall(r"name = te_sx_c5 (\S+ = \S+)", block(EFFECTS, name)), ["days = te_sx_war_days"])

    def test_a_lawful_nuclear_power_gives_no_cause(self):
        """Cuba and Venezuela sanctioned a player's U.S. in 2026 for building weapons as a party to the treaty. Membership is
        what excuses it, and the mark of an earlier month goes first."""
        lawful = block(TRIGGERS, "te_sx_bomb_lawful")
        for line in ("un_propose_npt_in_force = yes", "has_modifier = nuclear_power",
                     "has_variable = un_nonproliferation_modifier_on", "te_sx_bomb_breach = no"):
            self.assertIn(line, lawful)
        self.assertRegex(block(EFFECTS, "te_sx_causes"),
                         r"if = \{\s*limit = \{ te_sx_bomb_lawful = yes \}\s*te_pa_drop = \{ VAR = te_sx_c2 \}\s*\}\s*else_if")

    def test_nothing_names_a_country(self):
        for path in FILES:
            text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            self.assertIsNone(re.search(r"\bc:[A-Z]{3}\b|\btag = ", text), path.name)

    def test_a_scripted_claim_leaves_the_transfer_mark_alone(self):
        """te_sx_vx is only taken off by te_sx_events.3, which a start's history doesn't fire."""
        self.assertNotIn("te_sx_vx", block(EFFECTS, "te_sx_took_from"))


class UpkeepTest(unittest.TestCase):
    def test_one_place_for_each_modifier(self):
        for name, home in (("te_sx_upkeep", "te_sx_refund"), ("te_sx_bite", "te_sx_target_month")):
            everywhere = "".join(p.read_text(encoding="utf-8-sig") for p in FILES)
            self.assertEqual(len(re.findall(rf"name = {name} multiplier", everywhere)), 1)
            body = block(EFFECTS, home)
            self.assertLess(body.index(f"remove_modifier = {name}"), body.index(f"name = {name} multiplier"))

    def test_the_refund_runs_once_in_an_effect(self):
        """Two in one effect leave two copies, since has_modifier doesn't see the first."""
        calls = {name for name in re.findall(r"(?m)^(te_sx_\w+) = \{", EFFECTS) if "te_sx_refund = yes" in block(EFFECTS, name)}
        self.assertEqual(calls, {"te_sx_maker_month"})
        self.assertEqual(block(EFFECTS, "te_sx_maker_month").count("te_sx_refund = yes"), 1)
        self.assertIn("id = te_sx_events.5 days = 1", block(EFFECTS, "te_sx_record"))

    def test_a_quarter_is_left_to_pay(self):
        """The pact costs twice te_io_joint_cover (JointEmbargoTest)."""
        shares = [float(x) for x in re.findall(r"multiply = ([\d.]+)", block(VALUES, "te_sx_back_one"))]
        self.assertEqual(shares, [1.5, 0.5])
        self.assertIn("subtract = te_io_joint_cover", block(VALUES, "te_sx_back_one"))

    def test_the_act_keeps_what_others_lay(self):
        for text, name in ((IO_EFFECTS, "te_io_joint_unlay"),
                           (code("common/scripted_effects/un_teeth_effects.txt"), "un_teeth_lift_embargoes")):
            self.assertIn("te_sx_act_holds", block(text, name))

    def test_a_joint_embargo_ends_with_its_cause(self):
        self.assertIn("has_variable = te_io_jc", block(IO_EFFECTS, "te_io_joint_month"))
        self.assertIn("te_io_jc", block(IO_EFFECTS, "te_io_joint_end"))


class CustomsUnionTest(unittest.TestCase):
    """A junior in a customs union can hold no embargo. Britain's ended as it joined the EU in the long 2026 game."""

    def test_what_is_lost_with_its_cause_standing_is_wished_for(self):
        body = block(EFFECTS, "te_sx_maker_month")
        self.assertRegex(body, r"WHAT = lost \}[^¤]*lost_why[^¤]*te_sx_wish = yes")
        self.assertLess(body.index("te_sx_wish_month = yes"), body.index("te_sx_refund = yes"))

    def test_a_lifting_by_others_is_not_read_as_lost(self):
        for text, name in ((IO_EFFECTS, "te_io_joint_unlay"),
                           (code("common/scripted_effects/un_teeth_effects.txt"), "un_teeth_lift_embargoes")):
            body = block(text, name)
            self.assertLess(body.index("te_sx_release"), body.index("remove_diplomatic_pact"), name)

    def test_the_leader_acts_for_half_the_union(self):
        self.assertIn("te_sx_wanted_by_members >= te_sx_union_half", block(EFFECTS, "te_sx_wish_month"))
        self.assertRegex(block(VALUES, "te_sx_union_half"), r"^\s*value = gdp[^¤]*multiply = 0\.5\s*$")

    def test_leader_and_members_split_one_price(self):
        """The leader's extra refund and the members' dues are parts of the same sum over the same payers."""
        pay, due = block(VALUES, "te_sx_members_pay"), block(VALUES, "te_sx_due_one")
        for body in (pay, due):
            self.assertRegex(body, r"divide = (scope:te_sx_l\.)?te_sx_payers_gdp\s*multiply = (scope:te_sx_l\.)?te_sx_net_one")
        self.assertIn("add = te_sx_members_pay", block(EFFECTS, "te_sx_refund"))
        self.assertIn("add = te_sx_due_one", block(EFFECTS, "te_sx_wish_month"))

    def test_the_ai_pays_the_real_price(self):
        self.assertIn("influence >= te_sx_net_one", block(TRIGGERS, "te_sx_ai_can"))
        self.assertIn("influence >= te_sx_leader_net", block(TRIGGERS, "te_sx_ai_leader_can"))
        self.assertRegex(block(VALUES, "te_sx_net_one"), r"value = te_io_joint_cover\s*multiply = 0\.5")


if __name__ == "__main__":
    unittest.main()
