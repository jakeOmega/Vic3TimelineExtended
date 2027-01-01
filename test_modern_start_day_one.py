"""companions/modern_start_2026: the main mod's systems that are set up as the campaign opens (docs/day_one_method.md)."""
import csv
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def read(path):
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def block(text, name):
    start = re.search(rf"^{re.escape(name)} = \{{", text, re.M).start()
    return text[start:text.index("\n}", start)]


class ModernStartDayOneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read(MOD / "common/scripted_effects/te_modern_start_day_one.txt")
        cls.events = read(MOD / "events/te_modern_start_day_one_events.txt")
        cls.actions = read(MOD / "common/on_actions/zz_te_modern_start_day_one_on_actions.txt")

    def test_every_owner_of_a_monument_or_trophy_is_marked_and_unmarked(self):
        table = block(read(MOD / "common/scripted_effects/te_modern_start_landmarks_table.txt"), "te_modern_start_mark_monument_owners")
        marked = re.findall(r"c:(\w+) \?= \{ set_variable = te_modern_start_monument_mark set_variable = gm_com_offered \}", table)
        with open(MOD / "data/landmarks/trophies.csv", encoding="utf-8") as f:
            trophies = {tag for row in csv.DictReader(f) for tag in (row["origin_tag"], row["site_tag"])}
        self.assertLessEqual(trophies | {"USA", "FRA", "CHI"}, set(marked))
        self.assertEqual(sorted(set(marked)), marked)
        opening = block(self.actions, "te_modern_start_day_one_opening")
        for name in ("te_modern_start_monument_mark", "gm_com_offered"):
            self.assertIn(f"remove_variable = {name}", opening)

    def test_grand_monuments_opens_on_the_mark(self):
        entry = read(REPO / "common/journal_entries/je_grand_monuments.txt")
        for part in ("is_shown_when_inactive", "possible"):
            found = re.search(rf"^\t{part} = \{{(.*?)^\t\}}", entry, re.M | re.S)
            self.assertIn("has_variable = gm_com_offered", found.group(1), part)

    def test_the_setup_runs_in_history_after_the_forces_and_the_un(self):
        history = read(MOD / "common/history/extra_history.txt")
        order = [history.index(f"te_modern_start_{part}_setup = yes") for part in ("forces", "systems", "day_one")]
        self.assertEqual(sorted(order), order)

    def test_the_taboo_is_founded_again_before_1945_is_remembered(self):
        month = block(self.actions, "te_modern_start_day_one_month")
        self.assertLess(month.index("remove_global_variable = nd_taboo"), month.index("nd_taboo_monthly_update = yes"))
        self.assertLess("zz_te_modern_start_day_one_on_actions.txt", "zz_te_modern_start_luminaries_on_actions.txt")
        self.assertIn("te_modern_start_remember_1945", read(MOD / "common/on_actions/zz_te_modern_start_luminaries_on_actions.txt"))

    def test_the_order_of_the_openings(self):
        names = [f"zz_te_modern_start_{part}_on_actions.txt" for part in ("air", "day_one", "landmarks")]
        self.assertEqual(sorted(names), names)

    def test_only_players_are_set_up_and_no_month_is_run_early(self):
        self.assertRegex(self.actions, r"limit = \{ is_player = yes \}\s*trigger_event = \{ id = te_modern_start_day_one\.1 \}")
        for early in ("te_aw_month", "te_aw_raid", "te_pa_monthly", "te_pa_turn"):
            self.assertNotRegex(self.effects + self.events, rf"\b{early} = yes", early)

    def test_the_air_war_opens_with_the_first_months_orders(self):
        month = block(read(REPO / "common/scripted_effects/te_air_war_effects.txt"), "te_aw_month")
        orders = re.search(r"te_aw_set_split = \{ ALL = 1 [^}]*\}", month).group(0)
        self.assertIn(orders, block(self.effects, "te_modern_start_day_one_air"))

    def test_companies_are_recorded_as_the_month_would(self):
        month = block(read(REPO / "common/scripted_effects/te_pa_core_effects.txt"), "te_pa_monthly")
        loop = r"every_company = \{\s*limit = \{\s*NOT = \{ has_variable = te_pa_init \}\s*te_pa_gen_excluded_type = no\s*\}\s*te_pa_make_record = yes"
        self.assertRegex(month, loop)
        self.assertRegex(self.effects, loop)


if __name__ == "__main__":
    unittest.main()
