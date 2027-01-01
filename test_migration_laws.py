"""The migration laws restrict in a fixed ladder (owner, 2026-12-22), and no institution moves it: how open the border is
takes a law."""
import json
import re
import unittest
from pathlib import Path

import vanilla_parsed
from mod_state import parser_for

ROOT = Path(__file__).resolve().parent


def _law(rel: str, name: str) -> str:
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.search(rf"^(?:\w+:)?{name} = \{{\n(.*?)^\}}", text, re.M | re.S).group(1)


def _sum(body: str, prefix: str) -> int:
    return sum(int(v) for v in re.findall(rf"^\s*{prefix}_add = (-?\d+)", body, re.M))


FILE = "common/laws/02_migration.txt"  # the base game's file name: it replaces that file
VANILLA = ("law_no_migration_controls", "law_migration_controls", "law_closed_borders")
LADDER = {"law_no_migration_controls": 0, "law_border_inspection": 40, "law_guest_workers": 40,
          "law_selective_immigration": 50, "law_migration_controls": 60, "law_national_quotas": 80,
          "law_closed_borders": 101}


class MigrationLawTests(unittest.TestCase):
    def test_the_ladder(self):
        """Every line on them, in any law file; the base game's own three laws are restated in FILE."""
        got = {law: 0 for law in LADDER}
        for path in sorted((ROOT / "common/laws").glob("*.txt")):
            law = None
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                top = re.match(r"(?:\w+:)?(\w+) = \{", line)
                law = top.group(1) if top else law
                m = re.match(r"\s+country_migration_restrictiveness_add = (-?\d+)", line)
                if m:
                    got[law] = got.get(law, 0) + int(m.group(1))
        self.assertEqual(got, LADDER)

    def test_listed_from_open_to_closed(self):
        """File order is the law panel's order, and the first law is the one a country without history's gets."""
        text = (ROOT / FILE).read_text(encoding="utf-8-sig")
        self.assertEqual(re.findall(r"^(\w+) = \{", text, re.M), list(LADDER))
        self.assertEqual(list(LADDER.values()), sorted(LADDER.values()))
        # A second file with a law of the group would put it outside this order.
        for path in (ROOT / "common/laws").glob("*.txt"):
            if path.name != Path(FILE).name:
                self.assertNotIn("group = lawgroup_migration", path.read_text(encoding="utf-8-sig"), path.name)

    def test_the_base_games_laws_are_unchanged(self):
        """FILE replaces the base game's: port what a patch changes in these three, or adds to the group. Ours add one
        line, the interest groups' bonuses in the AI's weight (test_ai_law_weights.py)."""
        snapshot = vanilla_parsed.decode(json.loads((ROOT / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8")))
        ours = parser_for("laws")
        ours.parse_file(str(ROOT / FILE), apply_directives=False)
        for law in VANILLA:
            weight = ours.data[law][1]["ai_enact_weight_modifier"][1]
            self.assertEqual(weight.pop("add"), ("=", "te_ai_ig_bonus_law_weight"), law)
            self.assertEqual(ours.data[law], snapshot[law], law)
        self.assertEqual([law for law, body in snapshot.items() if "'lawgroup_migration'" in str(body)], list(VANILLA))

    def test_no_institution_moves_it(self):
        for path in (ROOT / "common/institutions").glob("*.txt"):
            self.assertNotIn("country_migration_restrictiveness_add", path.read_text(encoding="utf-8-sig"), path.name)

    def test_each_step_bars_strangers_under_one_more_citizenship_law(self):
        """The acceptance of a culture that shares no language, heritage or tradition; at the threshold it may move."""
        supremacy, exclusion, multicultural = (
            _sum(_law("common/laws/modified.txt", law), r"country_acceptance_no_shared_\w+")
            for law in ("law_national_supremacy", "law_cultural_exclusion", "law_multicultural"))
        self.assertLess(supremacy, LADDER["law_border_inspection"])
        self.assertLessEqual(LADDER["law_guest_workers"], exclusion)
        self.assertLess(exclusion, LADDER["law_selective_immigration"])
        self.assertLessEqual(LADDER["law_migration_controls"], multicultural)
        self.assertLess(multicultural, LADDER["law_national_quotas"])

    def test_someone_prefers_each_step_between(self):
        """A step its backers rate level with the next one is never asked for: no AI country had quotas by 1900."""
        text = (ROOT / "common/ideologies/modified.txt").read_text(encoding="utf-8-sig")
        scale = ("strongly_disapprove", "disapprove", "neutral", "approve", "strongly_approve")

        def stance(ideology: str, law: str) -> int:
            body = re.search(rf"^(?:\w+:)?{ideology} = \{{\n(.*?)^\}}", text, re.M | re.S).group(1)
            return scale.index(re.search(rf"\b{law} = (\w+)", body).group(1))

        for ideology in ("ideology_reactionary", "ideology_reactionary_movement", "ideology_ethno_nationalist",
                         "ideology_ethno_nationalist_movement", "ideology_sovereignist", "ideology_sovereignist_leader",
                         "ideology_sovereignist_movement"):
            for other in ("law_migration_controls", "law_closed_borders"):
                self.assertGreater(stance(ideology, "law_national_quotas"), stance(ideology, other), (ideology, other))
        for other in ("law_no_migration_controls", "law_migration_controls", "law_closed_borders"):
            self.assertGreater(stance("ideology_plutocratic", "law_border_inspection"),
                               stance("ideology_plutocratic", other), other)


if __name__ == "__main__":
    unittest.main()
