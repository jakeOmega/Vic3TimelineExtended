"""game_qa/effects.py: the scripted effects a run loads, counted as the measurements counted them (#2193 part 1, and
#2237's re-measure on 1.15.3)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from game_qa import effects, overlay


def effects_file(root: Path, name: str, names) -> None:
    folder = root / "common" / "scripted_effects"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text("".join("%s = { }\n" % n for n in names), encoding="utf-8-sig")


class CountTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.budget = effects.budget()

    def mod(self, name: str) -> Path:
        root = self.base / name
        root.mkdir()
        return root

    def test_vanilla_is_the_budgets_figure_and_each_mod_adds_its_names(self):
        deployed, variant = self.mod("deployed"), self.mod("variant")
        effects_file(deployed, "a.txt", ["te_a", "te_b"])
        effects_file(variant, "v.txt", ["te_v"])
        counted = effects.count([("deployed", deployed), ("variant", variant)])
        self.assertEqual(counted["total"], self.budget.VANILLA_EFFECTS + 3)
        self.assertEqual(counted["by_source"], {"vanilla": self.budget.VANILLA_EFFECTS, "deployed": 2, "variant": 1})
        self.assertEqual((counted["over"], counted["not_counted"]), (0, []))
        self.assertEqual(counted["loads_at_most"], self.budget.MEASURED_LOADS)

    def test_the_overlay_as_written_counts_as_the_budget_says(self):
        built = overlay.build(self.base / "te_qa_overlay", {"one": "always = yes"}, "1.15.3")
        counted = effects.count([("overlay", built.dir)])
        self.assertEqual(counted["by_source"]["overlay"], self.budget.HARNESS_SLOTS_AND_FIXED + 1)

    def test_a_later_mods_file_of_the_same_name_replaces_the_earlier_ones(self):
        first, second = self.mod("first"), self.mod("second")
        effects_file(first, "same.txt", ["x1", "x2", "x3"])
        effects_file(second, "same.txt", ["y1"])
        self.assertEqual(effects.count([("first", first), ("second", second)])["total"],
                         self.budget.VANILLA_EFFECTS + 1)

    def test_a_name_defined_twice_counts_once(self):
        first, second = self.mod("first"), self.mod("second")
        effects_file(first, "a.txt", ["x1", "x2"])
        effects_file(second, "b.txt", ["x2", "x3"])
        self.assertEqual(effects.count([("first", first), ("second", second)])["total"],
                         self.budget.VANILLA_EFFECTS + 3)

    def test_replace_paths_drops_vanilla_and_the_earlier_mods(self):
        first, replacing = self.mod("first"), self.mod("replacing")
        effects_file(first, "a.txt", ["x1", "x2"])
        effects_file(replacing, "r.txt", ["r1"])
        (replacing / ".metadata").mkdir()
        (replacing / ".metadata" / "metadata.json").write_text(json.dumps(
            {"game_custom_data": {"replace_paths": ["common/scripted_effects"]}}), encoding="utf-8")
        counted = effects.count([("first", first), ("replacing", replacing)])
        self.assertEqual(counted["total"], 1)
        self.assertIn("replaced by replacing", counted["vanilla"])

    def test_past_the_measured_load_it_is_over_by_the_difference(self):
        mod = self.mod("big")
        room = self.budget.MEASURED_LOADS - self.budget.VANILLA_EFFECTS
        effects_file(mod, "big.txt", ["e%05d" % n for n in range(room)])
        at = effects.count([("big", mod)])
        self.assertEqual((at["total"], at["over"], at["spare"]), (self.budget.MEASURED_LOADS, 0, 0))
        effects_file(mod, "one_more.txt", ["e_extra"])
        over = effects.count([("big", mod)])
        self.assertEqual((over["over"], over["spare"]), (1, 0))
        self.assertIn("1 more than the %d" % self.budget.MEASURED_LOADS, effects.detail(over))
        self.assertIn("Nothing was launched", effects.detail(over))

    def test_no_hang_measured_reads_as_none_and_the_texts_say_so(self):
        """MEASURED_HANGS is None on 1.15.3 (no total past which a harness launch always hangs is known): the reply
        carries None, and neither the refusal's text nor the summary prints it."""
        mod = self.mod("ours")
        effects_file(mod, "a.txt", ["x1"])
        with mock.patch.object(self.budget, "MEASURED_HANGS", None):
            counted = effects.count([("ours", mod)])
        self.assertIsNone(counted["hangs_at"])
        self.assertEqual(counted["measured_on"], self.budget.MEASURED_ON)
        over = dict(counted, total=counted["loads_at_most"] + 5, over=5, spare=0)
        text = effects.detail(over)
        self.assertNotIn("None", text)
        self.assertIn("no total was seen to hang", text)
        self.assertIn("on vanilla %s" % self.budget.MEASURED_ON, text)
        self.assertNotIn("None", json.dumps(effects.summary(over)))
        json.dumps(counted)                     # the session's record and the CLI write it as JSON

    def test_a_measured_hang_is_named_in_the_refusal(self):
        mod = self.mod("ours")
        effects_file(mod, "a.txt", ["x1"])
        with mock.patch.object(self.budget, "MEASURED_HANGS", self.budget.MEASURED_LOADS + 1):
            counted = effects.count([("ours", mod)])
        over = dict(counted, total=counted["loads_at_most"] + 5, over=5, spare=0)
        self.assertIn("hangs while loading at %d" % (self.budget.MEASURED_LOADS + 1), effects.detail(over))
        self.assertNotIn("no total was seen to hang", effects.detail(over))

    def test_the_hint_says_what_is_likelier_and_how_to_measure(self):
        self.assertIn("--families", effects.NEXT)
        self.assertIn("effect_ceiling_probe.py", effects.NEXT)

    def test_a_folder_that_cannot_be_found_or_read_is_listed_and_the_count_is_a_floor(self):
        mod = self.mod("ours")
        effects_file(mod, "a.txt", ["x1"])
        counted = effects.count([("ours", mod), ("C:\\elsewhere", None), ("D:\\gone", self.base / "missing")])
        self.assertEqual(counted["total"], self.budget.VANILLA_EFFECTS + 1)
        self.assertEqual([n["source"] for n in counted["not_counted"]], ["C:\\elsewhere", "D:\\gone"])
        summary = effects.summary(counted)
        self.assertIn("could not be counted", summary["detail"])
        self.assertEqual(len(summary["not_counted"]), 2)

    def test_replacing_and_extending_blocks_add_nothing(self):
        mod = self.mod("ours")
        folder = mod / "common" / "scripted_effects"
        folder.mkdir(parents=True)
        (folder / "a.txt").write_text("REPLACE:x = { }\nINJECT:y = { }\nz = { }\n", encoding="utf-8")
        self.assertEqual(effects.count([("ours", mod)])["by_source"]["ours"], 1)


if __name__ == "__main__":
    unittest.main()
