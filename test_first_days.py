"""A game's first days (docs/systems/mod_systems/first_days.md): systems show their figures on the first day rather than
after a first monthly pulse.

What the engine would never report:

- An owner of one of 1836's monuments left out of history's mark: its Grand Monuments opens up to two weeks late.
- The opening's copy of a month's step drifting from the month's own.
- A step that only a month should take (a raid, Soft Power's income, the UN's authority) run on the first day.

No game install needed.
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMPANION = ROOT / "companions/late_start_1946"
EFFECTS = ROOT / "common/scripted_effects"


def read(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.sub(r"(?m)#.*$", "", text)


def block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{\n(.*?)^\}}", text, re.S)
    assert m, name
    return m.group(1)


def squash(text):
    return " ".join(text.split())


FIRST = read("common/scripted_effects/te_first_days_effects.txt")
EVENTS = read("events/te_first_days_events.txt")


def marked(text):
    """The tags of the block that sets gm_opens_with_monuments."""
    before = text.split("set_variable = gm_opens_with_monuments", 1)[0]
    return re.findall(r"c:(\w+) \?= this", before[before.rindex("every_country = {"):])


def owners(*texts):
    """Whom the landmarks and trophies in these texts give something."""
    tags = set()
    for text in texts:
        for call in re.findall(r"gm_seed_landmark = \{([^}]*)\}", text):
            tags.update(re.findall(r"\bTAG = (\w{3})\b", call))
        for call in re.findall(r"gm_seed_trophy = \{([^}]*)\}", text):
            tags.update(re.findall(r"\b(?:ORIGIN|SITE)_TAG = (\w{3})\b", call))
    return tags


class TestMonumentOwners(unittest.TestCase):
    def test_every_owner_of_1836_is_marked(self):
        tags = marked(read("common/history/extra_history.txt"))
        want = owners(block(read("common/scripted_effects/gm_landmark_effects.txt"), "gm_seed_landmarks"),
                      block(read("common/scripted_effects/gm_trophy_effects.txt"), "gm_seed_trophies"))
        self.assertGreater(len(want), 40)
        self.assertEqual(tags, sorted(want))

    def test_every_owner_of_1946_is_marked(self):
        tables = read(COMPANION / "common/scripted_effects/te_late_start_culture_tables.txt")
        want = owners(block(tables, "te_late_start_landmarks"), block(tables, "te_late_start_trophies"))
        self.assertGreater(len(want), 30)
        self.assertEqual(marked(block(tables, "te_late_start_mark_monument_owners")), sorted(want))
        self.assertIn("te_late_start_mark_monument_owners = yes", read(COMPANION / "common/history/extra_history.txt"))

    def test_the_mark_opens_the_entry_and_keeps_it_open(self):
        entry = read("common/journal_entries/je_grand_monuments.txt")
        self.assertEqual(len(re.findall(r"has_variable = gm_opens_with_monuments", entry)), 3)
        self.assertEqual(entry.count("NOT = { has_variable = gm_opens_with_monuments }"), 1)
        self.assertIn("remove_variable = gm_opens_with_monuments", block(FIRST, "te_first_days_country"))

    def test_the_check_reads_before_the_mark_goes(self):
        two = EVENTS.split("te_first_days.2 = {", 1)[1].split("te_first_days.3 = {", 1)[0]
        self.assertLess(two.index("te_first_days_world = yes"), two.index("te_first_days_country = yes"))
        self.assertIn("te_first_days_opening_checks = yes", block(FIRST, "te_first_days_world"))


class TestSameAsTheMonth(unittest.TestCase):
    def test_firms_records(self):
        month = squash(block(read("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_monthly"))
        loop = re.search(r"every_company = \{ limit = \{ NOT = \{ has_variable = te_pa_init \}.*?te_pa_make_record = yes \}", month)
        self.assertIn(loop.group(0), squash(block(FIRST, "te_first_days_player")))

    def test_starting_funds_are_topped_up_not_paid_twice(self):
        funds = block(FIRST, "te_first_days_funds")
        # A firm whose first turn came before day ten was recorded short too.
        self.assertNotIn("te_pa_turns", funds)
        self.assertLess(funds.index("name = te_pa_levels"), funds.index("AMOUNT = te_pa_funds_starting_short"))
        short = squash(block(read("common/script_values/te_pa_core_values.txt"), "te_pa_funds_starting_short"))
        self.assertEqual(short, "value = te_pa_funds_starting subtract = te_pa_v_funds min = 0")

    def test_air_orders(self):
        month = block(read("common/scripted_effects/te_air_war_effects.txt"), "te_aw_month")
        call = re.search(r"te_aw_set_split = \{ ALL = 1 IND = \d+[^}]*\}", month).group(0)
        self.assertIn(call, block(FIRST, "te_first_days_player"))

    def test_the_maps_viewer(self):
        month = squash(block(read("common/on_actions/te_journal_map_on_actions.txt"), "te_jmap_monthly_viewer"))
        cond = re.search(r"OR = \{ NOT = \{ global_var:te_jmap_viewer.*?\?= this \}", month).group(0)
        self.assertIn(cond, squash(block(FIRST, "te_first_days_player")))


class TestNoMonthRuns(unittest.TestCase):
    def test_no_months_step(self):
        for call in ("te_pa_monthly", "te_pa_quarter", "te_pa_turn", "te_aw_month", "te_aw_war_month", "te_aw_form_wings",
                     "ch_soft_power_monthly", "te_lum_world_month", "te_lum_country_month", "te_lum_stand", "te_jud_monthly",
                     "un_standing_country_pulse", "un_ladder_monthly_update"):
            self.assertNotIn(f"{call} = yes", FIRST, call)

    def test_first_figures_skip_the_months_steps(self):
        ch = squash(block(read("common/scripted_effects/cultural_hegemony_effects.txt"), "ch_monthly_country_update"))
        self.assertIn("limit = { NOT = { has_variable = ch_first_figures } } ch_soft_power_monthly = yes", ch)
        un = squash(block(read("common/scripted_effects/un_authority_effects.txt"), "un_authority_monthly_update"))
        self.assertIn("limit = { NOT = { has_global_variable = un_first_figures } } set_global_variable = { name = un_authority_step", un)
        for flag in ("ch_first_figures", "un_first_figures"):
            self.assertRegex(FIRST, rf"remove_(global_)?variable = {flag}\b")

    def test_each_world_step_is_still_wanted(self):
        world = squash(block(FIRST, "te_first_days_world"))
        for guard, call in (("NOT = { has_global_variable = nd_taboo }", "nd_taboo_monthly_update"),
                            ("NOT = { has_global_variable = un_authority_target }", "un_authority_monthly_update"),
                            ("NOT = { has_global_variable = ch_ldr_lock }", "ch_yearly_global_update")):
            self.assertLess(world.index(guard), world.index(f"{call} = yes"))

    def test_the_un_pages_count_afresh(self):
        world = squash(block(FIRST, "te_first_days_world"))
        for call in ("un_dev_fund_monthly_update", "un_food_reserve_figures", "un_hq_refresh_state", "un_p5_display_refresh"):
            self.assertIn(f"{call} = yes", world)
        # The grants are paid from the budget, so it goes first.
        self.assertLess(world.index("name = un_budget_weekly"), world.index("un_dev_fund_monthly_update = yes"))
        economy = read("common/scripted_effects/un_economy_effects.txt")
        self.assertNotIn("change_", block(economy, "un_dev_fund_monthly_update"))
        reserve = block(economy, "un_food_reserve_figures")
        for name in re.findall(r"change_global_variable = \{ name = (\w+)", reserve):
            self.assertLess(reserve.index(f"set_global_variable = {{ name = {name} value = 0 }}"),
                            reserve.index(f"change_global_variable = {{ name = {name} "))

    def test_the_census_waits_for_living_standards(self):
        census = block(read("common/scripted_effects/cultural_hegemony_effects.txt"), "ch_yearly_global_update")
        self.assertIn("global_average_sol > 0", census.split("set_global_variable = { name = ch_ldr_lock", 1)[0])


class TestNuclearEntry(unittest.TestCase):
    def test_a_start_after_the_bomb_opens_it_at_once(self):
        gate = squash(block(read("common/scripted_triggers/nuke_triggers.txt"), "nuclear_program_entry_applies"))
        self.assertIn("OR = { has_global_variable = nd_taboo has_global_variable = world_first_nuclear_weapon } "
                      "NOT = { is_country_type = decentralized }", gate)


if __name__ == "__main__":
    sys.exit(unittest.main())
