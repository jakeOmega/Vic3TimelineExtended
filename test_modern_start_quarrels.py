"""companions/modern_start_2026: an AI's plan against another country needs a quarrel (te_modern_start_quarrels.txt)."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_2026 import MOD


SAVE = """SAV0meta_data={
}
country_manager={
\tdatabase={
1={
\tis_main_tag=yes
\tdefinition="MOS"
}
2={
\tdefinition="NER"
}
\t}
}
pacts={
\tdatabase={
0={
\ttargets={
\t\tfirst=1
\t\tsecond=2
\t}
\taction=rivalry
\tstart_date=2026.1.9
}
\t}
}
relations={
\tdatabase={
0={
\tfirst={
\t\tcountry=1
\t}
\tsecond={
\t\tcountry=2
\t}
\trelations=80
}
\t}
}
ai={
\tdatabase={
0={
\tcountry=1
\tcountry_goal={
\t\t2={
\t\t\tcountry=1
\t\t\ttarget=2
\t\t\tantagonize={
\t\t\t\treasons={ {
\t\t\t\t\t\treason="AI_REASON_WANTS_TERRITORY"
\t\t\t\t\t} }
\t\t\t}
\t\t\tattitude=belligerent
\t\t\tsecret_goal=conquer
\t\t}
\t}
}
\t}
}
treaty_article_manager={
\tdatabase={
0={
\tarticle=defensive_pact
\ttreaty=5
}
\t}
\tdead={
\t}}
treaty_manager={
\tdatabase={
5={
\tfirst_country=1
\tsecond_country=2
}
\t}
}
"""


def read(path):
    return (MOD / path).read_text(encoding="utf-8-sig")


class ModernStartQuarrelsTest(unittest.TestCase):
    def setUp(self):
        self.effects = read("common/scripted_effects/te_modern_start_quarrels.txt")
        self.triggers = read("common/scripted_triggers/te_modern_start_quarrels_triggers.txt")

    def test_the_rule_names_no_country(self):
        for text in (self.effects, self.triggers):
            self.assertEqual([], re.findall(r"\bc:[A-Z]{3}\b", text))

    def test_players_keep_their_plans_and_quarrels_are_spared(self):
        self.assertIn("is_player = no", self.effects)
        self.assertIn("te_modern_start_has_quarrel_with_planner = no", self.effects)

    def test_it_runs_in_the_first_days_and_monthly(self):
        actions = read("common/on_actions/zz_te_modern_start_quarrels_on_actions.txt")
        self.assertEqual(["1", "10"], re.findall(r"id = te_modern_start_quarrels\.1 days = (\d+)", actions))
        self.assertIn("te_modern_start_drop_unfounded_plans = yes", actions)
        self.assertIn("te_modern_start_drop_unfounded_plans = yes", read("events/te_modern_start_quarrels_events.txt"))

    def test_the_check_reads_the_count_after_a_pass(self):
        actions = read("common/on_actions/zz_te_modern_start_quarrels_on_actions.txt")
        self.assertLess(actions.index("te_modern_start_drop_unfounded_plans = yes"), actions.index("te_modern_start_plans_check = yes"))

    def test_the_save_reader_finds_a_plan_against_an_ally(self):
        spec = importlib.util.spec_from_file_location("read_diplomacy", MOD / "tools" / "read_diplomacy.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        with tempfile.TemporaryDirectory() as folder:
            save = Path(folder) / "save.v3"
            save.write_text(SAVE, encoding="utf-8")
            state = tool.read(save)
        pair = frozenset(("MOS", "NER"))
        self.assertEqual({("MOS", "NER"): ("conquer", "belligerent", ["wants_territory"])}, state["plans"])
        self.assertEqual({pair}, state["allies"])
        self.assertEqual({pair: 80}, state["relations"])
        self.assertEqual([("rivalry", "MOS", "NER", "2026.1.9")], state["pacts"])


class ModernStartWarEndingsTest(unittest.TestCase):
    """The log lines on war support and on how a war ends (zz_te_modern_start_endings_on_actions.txt)."""

    def test_war_support_counts_every_step_to_100(self):
        values = read("common/script_values/te_modern_start_war_endings_values.txt")
        levels = [int(n) for n in re.findall(r"LEVEL = (\d+)", values)]
        self.assertEqual(list(range(5, 101, 5)), levels)
        self.assertEqual(len(levels), values.count("add = 5"))

    def test_the_hooks_only_log(self):
        actions = read("common/on_actions/zz_te_modern_start_endings_on_actions.txt")
        for hook in ("on_peace_agreement_signed_war_leader", "on_capitulation", "on_wargoal_enforced", "on_war_end"):
            self.assertIn(f"\n{hook} = {{", actions)
        self.assertNotRegex(actions, r"\b(set_|add_|remove_|change_|trigger_event)")


if __name__ == "__main__":
    unittest.main()
