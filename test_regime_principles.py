"""The regime principle groups (owner request, 2026-12-18).

docs/systems/mod_systems/power_blocs.md § Regime principles. Nine principle groups, one
per family of political model, primary for the Ideological Union and open to every
identity. A group is adopted only while the bloc's leader counts as its family, and the
monthly pulse swaps a held principle for the new family's when the leader's model changes.
The engine checks none of the wiring between the six files, so these tests do.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAMILIES = ["communist", "socialist", "fascist", "technocratic", "theocratic", "monarchist", "liberal",
            "authoritarian", "corpocratic"]
# Rare forms of a family's own group (2026-12-24): variant -> the family it takes the place of.
VARIANTS = {"universal_see": "theocratic", "mandate_of_heaven": "monarchist", "house_of_wisdom": "technocratic"}
GROUPS = FAMILIES + list(VARIANTS)
# The classifier's codes (ch_set_political_model's table); 12, Mixed / Other, is in no family.
MODEL_CODES = set(range(1, 17)) - {12}


def read(rel):
    return re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def entry(text, name):
    """The top-level `name = { ... }` entry's body, by brace depth."""
    start = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert start, name
    depth, i = 1, start.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[start.end():i - 1]


class RegimePrincipleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.principles = read("common/power_bloc_principles/te_regime_principles.txt")
        cls.groups = read("common/power_bloc_principle_groups/te_regime_principle_groups.txt")
        cls.triggers = read("common/scripted_triggers/te_regime_principle_triggers.txt")
        cls.effects = read("common/scripted_effects/te_regime_principle_effects.txt")
        cls.on_actions = read("common/on_actions/te_regime_principle_on_actions.txt")

    def test_groups_are_primary_for_the_ideological_union_and_open_to_all(self):
        for family in GROUPS:
            body = entry(self.groups, f"principle_group_regime_{family}")
            self.assertIn("primary_for_identity = identity_ideological_union", body)
            self.assertNotIn("unlocking_identity", body, family)
            self.assertNotIn("blocking_identity", body, family)
            self.assertEqual(re.findall(r"principle_regime_\w+", body),
                             [f"principle_regime_{family}_{t}" for t in range(1, 6)])

    def test_every_tier_is_gated_on_its_own_family(self):
        for family in GROUPS:
            for tier in range(1, 6):
                body = entry(self.principles, f"principle_regime_{family}_{tier}")
                self.assertIn(f"te_pb_regime_open_{family} = yes", body)
                self.assertIn(f"GROUP = principle_group_regime_{family} }}", body)

    def test_each_model_but_mixed_is_in_exactly_one_family(self):
        seen = []
        for family in FAMILIES:
            body = entry(self.triggers, f"te_pb_regime_is_{family}")
            codes = [int(c) for c in re.findall(r"var:ch_model \?= (\d+)", body)]
            self.assertTrue(codes, family)
            seen += codes
        self.assertEqual(sorted(seen), sorted(MODEL_CODES))

    def test_a_leader_is_in_a_variant_or_its_family_never_both(self):
        for variant, family in VARIANTS.items():
            own = entry(self.triggers, f"te_pb_regime_is_{variant}")
            base = entry(self.triggers, f"te_pb_regime_is_{family}")
            codes = [set(re.findall(r"var:ch_model \?= (\d+)", b)) for b in (own, base)]
            self.assertEqual(codes[0], codes[1], variant)
            self.assertIn(f"NOT = {{ te_pb_regime_is_{variant} = yes }}", base)
            self.assertRegex(own, r"country_has_state_religion = rel:\w+")

    def test_tianxia_is_an_extra_group_the_leader_picks(self):
        text = read("common/power_bloc_principles/te_tianxia_principles.txt")
        for tier in range(1, 6):
            body = entry(text, f"principle_tianxia_{tier}")
            self.assertIn("te_pb_tianxia_open = yes", body)
            self.assertNotIn("member_modifier", body)
        self.assertNotIn("tianxia", self.on_actions + self.effects)
        self.assertRegex(entry(self.triggers, "te_pb_tianxia_open"), r"count >= 3\s+is_subject_type = subject_type_protectorate")

    def test_one_switch_hides_the_corpocratic_group(self):
        first = entry(self.principles, "principle_regime_corpocratic_1")
        visible = re.search(r"visible = \{(.*?)\}", first, re.S).group(1)
        self.assertIn("te_corpocratic_model_on = yes", visible)

    def test_the_corpocratic_values_the_owner_settled(self):
        # The owner, 2026-12-24: +15 points on capitalists' 30% base was "huge", and a private construction
        # share "would break the construction market system".
        body = entry(self.principles, "principle_regime_corpocratic_5")
        self.assertIn("state_capitalists_investment_pool_contribution_add = 0.05", body)
        for tier in range(1, 6):
            self.assertNotIn("private_construction_allocation",
                             entry(self.principles, f"principle_regime_corpocratic_{tier}"))

    def test_open_trigger_reads_its_family_and_its_group(self):
        for family in GROUPS:
            body = entry(self.triggers, f"te_pb_regime_open_{family}")
            self.assertIn(f"te_pb_regime_is_{family} = yes", body)
            self.assertIn(f"principle_group:principle_group_regime_{family} ", body)
            self.assertIn(f"text = te_pb_regime_open_{family}_tt", body)

    def test_each_tier_restates_and_grows_the_one_below(self):
        # Tiers replace each other, so a line a tier carries must be in every tier above it,
        # at least as large in size and with the same sign (owner's rebalance, 2026-12-19).
        def lines(body):
            out = {}
            for block in ("member_modifier", "leader_modifier", "power_bloc_modifier"):
                m = re.search(rf"{block} = \{{(.*?)\}}", body, re.S)
                for k, v in re.findall(r"(\w+) = (\S+)", m.group(1) if m else ""):
                    out[(block, k)] = v
            return out
        for fam in GROUPS:
            below = {}
            for tier in range(1, 6):
                here = lines(entry(self.principles, f"principle_regime_{fam}_{tier}"))
                for key, v in below.items():
                    self.assertIn(key, here, f"{fam} {tier}: {key} dropped")
                    if v != "yes":
                        lo, hi = float(v), float(here[key])
                        self.assertTrue(lo * hi > 0 and abs(hi) >= abs(lo), f"{fam} {tier}: {key} {v} -> {here[key]}")
                below = here
            self.assertIn(("power_bloc_modifier", "power_bloc_cohesion_add"), below, fam)

    def test_swap_keeps_the_tier(self):
        body = entry(self.effects, "te_pb_regime_swap")
        for tier in range(1, 6):
            self.assertRegex(body, rf"has_principle = principle:principle_regime_\$OLD\$_{tier} \}}\s*"
                                   rf"remove_principle = principle_regime_\$OLD\$_{tier}\s*if = \{{\s*limit = \{{ NOT = "
                                   rf"\{{ has_principle_group = principle_group:principle_group_regime_\$NEW\$ \}} \}}\s*"
                                   rf"add_principle = principle_regime_\$NEW\$_{tier}\s")

    def test_pulse_swaps_every_other_family_into_the_leaders(self):
        body = entry(self.on_actions, "te_pb_regime_monthly")
        self.assertLess(body.index("ch_set_political_model = yes"), body.index("te_pb_regime_swap ="))
        calls = set(re.findall(r"te_pb_regime_swap = \{ OLD = (\w+) NEW = (\w+) \}", body))
        self.assertEqual(calls, {(old, new) for old in GROUPS for new in GROUPS if old != new})
        for new in GROUPS:
            block = body[body.index(f"te_pb_regime_is_{new} = yes"):]
            block = block[:block.index("\t\t\t}")]
            self.assertEqual(set(re.findall(r"NEW = (\w+)", block)), {new})

    def test_self_check_is_on_the_playtest_list(self):
        self.assertIn("TE_SELF_CHECK OK regime_principle_swap", self.on_actions)
        self.assertIn("TE_SELF_CHECK BROKEN regime_principle_swap", self.on_actions)
        playtest = (ROOT / "docs/testing/power-bloc-identities-playtest.md").read_text(encoding="utf-8")
        self.assertIn("regime_principle_swap", playtest)


if __name__ == "__main__":
    unittest.main()
