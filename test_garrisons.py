"""Garrisons (docs/systems/mod_systems/garrisons.md).

Holds what a mistake would hide: a reason is read, faded and dropped wherever another is, a state's record goes whole,
the order takes down only what it built, land taken in a civil war asks for nothing, and the text's figures are the
script's.
"""
import collections
import json
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
TRIGGERS = _read("common/scripted_triggers/te_garrison_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_garrison_effects.txt")
VALUES = _read("common/script_values/te_garrison_values.txt")
REB_EFFECTS = _read("common/scripted_effects/te_rebellion_effects.txt")
REB_VALUES = _read("common/script_values/te_rebellion_values.txt")
PMS = _read("common/production_methods/te_garrison_pms.txt")
PULSE = _read("common/on_actions/te_rebellion_on_actions.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
REASONS = ("war", "rose")


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class ReasonTests(unittest.TestCase):
    def test_every_reason_asked_is_known(self):
        asked = set(re.findall(r"te_gar_ask = \{ WHY = (\w+)", EFFECTS + REB_EFFECTS))
        self.assertEqual(asked, set(REASONS))

    def test_each_reason_is_read_faded_shown_and_dropped(self):
        for why in REASONS:
            with self.subTest(reason=why):
                self.assertIn(f"has_variable = te_gar_r_{why}", _block(TRIGGERS, "te_gar_asked"))
                share = _block(VALUES, "te_gar_share") + _block(VALUES, "te_gar_war_share")
                self.assertRegex(share, rf"(min|value) = var:te_gar_r_{why}")
                self.assertIn(f"WHY = {why} ", _block(EFFECTS, "te_gar_fade_all"))
                self.assertIn(f"remove_variable = te_gar_r_{why}\n", _block(EFFECTS, "te_gar_drop"))
                # a line of its own, shown only while the reason stands
                self.assertIn(f"te_gar_shown_{why}'", _text("te_gar_row_tt"))
                self.assertIn(f"'te_gar_row_{why}')", _text("te_gar_row_tt"))
                self.assertIn(f"te_gar_shown_{why}'", _text(f"te_gar_row_{why}"))

    def test_the_need_ends_with_acceptance(self):
        """Radicals count only in a state that rebelled, and only for its twenty years: a large state
        always has 10,000 of them, which kept the need after everyone there was accepted."""
        unwilling = _block(VALUES, "te_gar_unwilling")
        self.assertRegex(unwilling, r"has_variable = te_gar_r_rose\s+var:te_gar_r_rose > te_gar_fade_floor\s+\}\s+"
                                    r"min = te_gar_angry")
        self.assertEqual(unwilling.count("te_gar_angry"), 1)
        self.assertIn(f"fewer than {_value('te_gar_people_min'):,.0f} people", _text("te_gar_row_tt"))

    def test_a_live_reason_counts_as_asked(self):
        self.assertIn("te_gar_live_share > 0", _block(TRIGGERS, "te_gar_asked"))
        self.assertIn("value = te_gar_live_share", _block(VALUES, "te_gar_share"))

    def test_the_record_goes_whole(self):
        kept = set(re.findall(r"set_variable = \{ name = (te_gar_(?:holder|people|need)) value", EFFECTS))
        self.assertEqual(kept, {"te_gar_holder", "te_gar_people", "te_gar_need"})
        for name in kept:
            self.assertIn(f"remove_variable = {name}\n", _block(EFFECTS, "te_gar_drop"))

    def test_civil_wars_ask_for_nothing(self):
        war = _block(TRIGGERS, "te_gar_at_foreign_war")
        self.assertEqual(war.count("is_revolutionary = no") + war.count("is_revolutionary = yes"), 2)
        self.assertEqual(war.count("is_secessionist = no") + war.count("is_secessionist = yes"), 2)
        month = _block(EFFECTS, "te_gar_month")
        self.assertLess(month.index("te_gar_take_note"), month.index("te_gar_watch_land"),
                        "a conqueror would write its own name over the loser's before it looked")

    def test_a_revolution_s_winner_keeps_its_garrisons(self):
        self.assertIn("te_gar_take_over = yes", _block(REB_EFFECTS, "te_reb_repair_after_civil_war"))


class OrderTests(unittest.TestCase):
    def test_takes_down_only_what_it_built(self):
        body = _block(EFFECTS, "te_gar_follow_order")
        takes = body.split("name = te_gar_had")[0].split("else_if")[1:]
        self.assertEqual(len(takes), 2)
        for part in takes:
            self.assertIn("has_variable = te_gar_built", part)

    def test_pays_for_what_it_adds_and_only_then(self):
        body = _block(EFFECTS, "te_gar_follow_order").split("else_if")[0]
        self.assertIn("te_gar_can_pay = yes", body)
        self.assertLess(body.index("te_gar_adds_price"), body.index("name = te_gar_set_to"))
        self.assertLess(body.index("name = te_gar_set_to"), body.index("te_gar_set_levels = yes"),
                        "the price is read before the levels change")

    def test_it_waits_for_no_construction(self):
        """Nothing came of the queue in the first test game (garrisons.md)."""
        self.assertNotRegex(EFFECTS, r"start_building_construction\s*=")

    def test_most_of_the_cost_is_upkeep(self):
        """Owner, 2026-12-28. A year of supplies at base prices against a level's points at
        £1,700, the dearest seen in the second test game."""
        base = {"small_arms": 60, "grain": 20, "clothes": 30}
        goods = re.findall(r"goods_input_(\w+)_add = (\d+)", _block(PMS, "pm_garrison"))
        year = 52 * sum(base[good] * int(n) for good, n in goods)
        self.assertGreater(year, 1.5 * _value("te_gar_build_points") * 1700)
        self.assertIn("required_construction = te_gar_build_points",
                      _read("common/buildings/05_zz_te_garrison.txt"))

    def test_the_ai_keeps_what_it_needs(self):
        """AI Britain shed its garrisons and the order bought them back, twice (garrisons.md).
        What it may let go for its debts must be past what the order buys on credit."""
        building = _block(_read("common/buildings/05_zz_te_garrison.txt"), "building_garrison")
        gate = building[building.index("can_downsize"):building.index("ai_value")]
        for part in ("is_player = yes", "te_gar_cannot_afford = yes", "te_gar_counted = no", "te_ins_mp_built"):
            self.assertIn(part, gate)
        shed = float(re.search(r"scaled_debt >= ([\d.]+)", _block(TRIGGERS, "te_gar_cannot_afford")).group(1))
        buys = float(re.search(r"scaled_debt < ([\d.]+)", _block(TRIGGERS, "te_gar_can_pay")).group(1))
        self.assertGreater(shed, buys)

    def test_equipment_is_the_newest_infantry_s(self):
        """Owner, 2026-12-28: one unit's goods, unmobilized. Food and clothes stay."""
        ours = _read("common/combat_unit_types/extra_combat_units.txt")
        vanilla = json.loads((ROOT / "vanilla_parsed/common/combat_unit_types.json").read_text(encoding="utf-8"))
        chain = ("line_infantry", "skirmish_infantry", "trench_infantry", "squad_infantry", "mechanized_infantry",
                 "armored_infantry", "robotic_soldiers")
        names = ["pm_garrison"] + ["pm_garrison_" + c.split("_")[0] for c in chain]
        self.assertEqual(re.findall(r"^(pm_\w+) = \{", PMS, re.M), names)
        group = _read("common/production_method_groups/te_garrison_pmgs.txt")
        self.assertEqual(re.findall(r"^\t\t(pm_\w+)$", group, re.M), names)
        food = {"grain": 12.0, "clothes": 5.0}
        self.assertEqual(self._goods(_block(PMS, "pm_garrison")), food)
        # script picks the method (te_gar_equip), so each unlocks only itself and the panel shows one
        self.assertNotIn("\treplacement_if_valid", PMS)
        for name in names:
            body = _block(PMS, name)
            self.assertIn("is_hidden_when_unavailable = yes", body)
            self.assertRegex(body, rf"unlocking_production_methods = \{{\s+{name}\s+\}}")
        for name, unit in zip(names[1:], chain):
            with self.subTest(method=name):
                key = f"combat_unit_type_{unit}"
                want = collections.Counter(self._goods(_block(ours, ("INJECT:" if key in vanilla else "") + key)))
                body = vanilla.get(key, ["=", {}])[1]
                for field, (_, n) in body.get("upkeep_modifier", ["=", {}])[1].items():
                    want[field[len("goods_input_"):-len("_add")]] += float(n)
                have = self._goods(_block(PMS, name))
                self.assertEqual({k: v for k, v in have.items() if k not in food}, dict(want))
                self.assertEqual({k: have[k] for k in food}, food)

    def test_better_weapons_hold_more(self):
        """Owner, 2026-12-29: a better-armed soldier holds more people, and people with better weapons of their own
        are harder to hold at the same rate, so equals need the same share at any date."""
        order = list(reversed(re.findall(r"has_technology_researched = (\w+) \}\s+value = ([\d.]+)",
                                         _block(VALUES, "te_gar_arms"))))
        ladder = [("pm_garrison", 1.0)]
        for name in re.findall(r"^(pm_garrison_\w+) = \{", PMS, re.M):
            tech = re.search(r"unlocking_technologies = \{\s+(\w+)", _block(PMS, name)).group(1)
            ladder.append((name, float(dict(order)[tech])))
        self.assertEqual([v for _, v in ladder[1:]], [float(v) for _, v in order])
        figures = [v for _, v in ladder]
        self.assertEqual(figures, sorted(set(figures)))
        self.assertIn("divide = owner.te_gar_arms", _block(VALUES, "te_gar_arms_ratio"))
        self.assertIn("multiply = te_gar_arms_ratio", _block(VALUES, "te_gar_need_soldiers"))
        # the trigger and the switch walk the same ladder
        newest = re.findall(r"has_active_production_method = (\w+)\s+owner = \{ te_gar_arms = ([\d.]+) \}",
                            _block(TRIGGERS, "te_gar_newest"))
        self.assertEqual([(n, float(v)) for n, v in newest], ladder)
        arm = re.findall(r"te_gar_arms = ([\d.]+) \} \}\s+te_activate_production_method = "
                         r"\{ BUILDING = building_garrison PM = (\w+) \}", _block(EFFECTS, "te_gar_arm"))
        self.assertEqual([(n, float(v)) for v, n in reversed(arm)], ladder)
        known, concept = dict(ladder), _text("concept_te_reb_garrison_desc")
        self.assertEqual([known["pm_garrison_" + k] for k in ("squad", "armored", "robotic")], [1.5, 2, 4])
        self.assertIn("1.5 times as many with Squad Infantry's, twice with Armored Infantry's and four times with "
                      "Robotic Soldiers'", concept)

    def test_whose_weapons_the_people_have(self):
        """The old owner's on the day it was taken, kept through a later rebellion."""
        ask = _block(EFFECTS, "te_gar_ask")
        self.assertRegex(ask, r"NOT = \{ has_variable = te_gar_r_war \} \}\s+"
                              r"set_variable = \{ name = te_gar_theirs value = owner.te_gar_arms \}")
        self.assertLess(ask.index("te_gar_theirs"), ask.index("te_gar_r_$WHY$"))
        note = _block(EFFECTS, "te_gar_take_note")
        self.assertLess(note.index("te_gar_ask"), note.index("te_gar_theirs value = var:te_gar_was_arms"))
        self.assertIn("te_gar_was_arms value = local_var:te_gar_arms_now days = 90", _block(EFFECTS, "te_gar_watch_land"))
        self.assertIn("remove_variable = te_gar_theirs\n", _block(EFFECTS, "te_gar_drop"))

    def test_the_unwilling_people_concept(self):
        text = _text("concept_te_unwilling_people_desc")
        self.assertIn(f"at {_value('te_gar_accepted_at'):.0f} or more not at all", text)
        self.assertIn(f"fewer than {_value('te_gar_people_min'):,.0f}", text)
        for key in ("te_gar_row_tt", "concept_te_reb_garrison_desc"):
            self.assertIn("[concept_te_unwilling_people]", _text(key))

    @staticmethod
    def _goods(text):
        return {k: float(n) for k, n in re.findall(r"goods_input_(\w+)_add = (-?[\d.]+)", text)}

    def test_the_most_is_the_ladder_s_last_rung(self):
        ladder = _read("common/scripted_effects/build_effects.txt")
        self.assertEqual(max(int(n) for n in re.findall(r"levels = (\d+)\}", ladder)), _value("te_gar_most"))


class RebellionTests(unittest.TestCase):
    def test_the_month_comes_first(self):
        pulse = _block(PULSE, "te_reb_monthly_country")
        self.assertLess(pulse.index("te_gar_month = yes"), pulse.index("te_reb_month = yes"))
        self.assertLess(pulse.index("te_gar_read_movements = yes"), pulse.index("te_reb_look_over = yes"))
        self.assertLess(pulse.index("te_gar_close = yes"), pulse.index("te_reb_country = yes"))

    def test_the_entry_stays_for_garrisons(self):
        self.assertIn("te_gar_any = no", _block(REB_EFFECTS, "te_reb_month"))

    def test_reach_counts_a_garrison_whole(self):
        """The army counts half against 20 soldiers for every 1,000 people; a garrison all of it."""
        reach = _block(REB_VALUES, "te_reb_reach_now")
        self.assertIn("multiply = 25000", reach)
        self.assertIn("multiply = 50\n", reach)


class TextTests(unittest.TestCase):
    def test_figures(self):
        staff = sum(int(n) for n in re.findall(r"building_employment_\w+_add = (\d+)",
                                               _block(PMS, "pm_garrison")))
        self.assertEqual(staff, _value("te_gar_per_level"))
        self.assertIn(f"holds #v {staff:,}#! soldiers", _text("building_garrison_desc"))
        concept = _text("concept_te_reb_garrison_desc")
        self.assertIn(f"{_value('te_gar_full') * 1000:.0f} soldiers for every 1,000", concept)
        self.assertAlmostEqual((1 - _value("te_gar_fade_floor")) / _value("te_gar_fade_monthly") / 12, 20, delta=0.5)
        self.assertEqual(_value("te_gar_fade_floor"), 0.2)
        self.assertIn("falling to #v 20%#!", _text("te_gar_row_rose"))
        mult = _block(VALUES, "te_gar_chance_mult")
        self.assertIn("multiply = 0.6", mult)  # up to 60% more likely
        self.assertIn("multiply = 0.7", mult)  # 70% less likely


if __name__ == "__main__":
    unittest.main()
