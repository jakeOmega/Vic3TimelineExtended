"""The Church's popes, cardinals and conclaves (docs/systems/mod_systems/catholic_church.md)."""
import random
import re
import unittest

from test_te_organizations import GUI, LOC, MODIFIERS, block, code

EFFECTS = code("common/scripted_effects/te_io_pope_effects.txt")
VALUES = code("common/script_values/te_io_pope_values.txt")
TRIGGERS = code("common/scripted_triggers/te_io_pope_triggers.txt")
SGUIS = code("common/scripted_guis/te_io_pope_sguis.txt")
CUSTOM = code("common/customizable_localization/te_io_pope_custom_loc.txt")
CHURCH = code("common/scripted_effects/te_io_church_effects.txt")
CHURCH_VALUES = code("common/script_values/te_io_church_values.txt")
HOOKS = code("common/on_actions/te_io_on_actions.txt")
EVENTS = code("events/te_io_pope_events.txt")
TEMPERS = range(1, 12)


def flat(text):
    return " ".join(text.split())


class NamesTest(unittest.TestCase):
    """The number is part of the name, so each name needs a text and a branch for every number it can reach."""

    def first(self, name):
        return int(re.search(rf"name = te_io_po_f{name} value = (\d+)", block(EFFECTS, "te_io_po_start")).group(1))

    def test_every_name_a_pope_can_take_is_written_out(self):
        styled = {int(n) for n in re.findall(r"te_io_po_style_one = \{ N = (\d+) \}", EFFECTS)}
        page = {int(n) for n in re.findall(r"te_io_po_id \?= (\d+)", block(CUSTOM, "te_io_po_name_t"))}
        event = {int(n) for n in re.findall(r"te_io_pe_id \?= (\d+)", block(CUSTOM, "te_io_pe_name_t"))}
        self.assertEqual(styled, page)
        self.assertEqual(styled, event)
        limits = {(int(n), int(top)) for top, n in re.findall(
            r"te_io_po_f\d+ < (\d+)\s*\}\s*te_io_po_take = \{ N = (\d+)", block(EFFECTS, "te_io_po_name"))}
        for name, top in limits:
            for number in range(self.first(name) + 1, top + 1):
                self.assertIn(name * 100 + number, styled)
        for number in styled:
            self.assertIn(f"te_io_pn_{number}", LOC)

    def test_the_first_are_named_too(self):
        for number in re.findall(r"name = te_io_po_id value = (\d+)", block(EFFECTS, "te_io_po_start")):
            self.assertIn(f"te_io_pn_{number}", LOC)
        self.assertEqual(LOC["te_io_pn_209"], "Pius IX")
        self.assertEqual(LOC["te_io_pn_116"], "Gregory XVI")
        self.assertEqual(LOC["te_io_pn_1201"], "Francis")


class TempersTest(unittest.TestCase):
    def test_each_has_its_words_its_ideology_and_its_wishes(self):
        for temper in TEMPERS:
            with self.subTest(temper=temper):
                self.assertIn(f"te_io_pt_{temper}", LOC)
                self.assertIn(f"te_io_pt_{temper}_asks", LOC)
                self.assertRegex(block(EFFECTS, "te_io_po_mind"), rf"T = {temper} I = ideology_\w+")
                self.assertEqual(block(VALUES, "te_io_why_chtemper").count(f"te_io_po_is_a = {{ T = {temper} }}"), 1)

    def test_the_text_says_what_the_values_do(self):
        value = block(VALUES, "te_io_why_chtemper")
        parts = re.split(r"te_io_po_is_a = \{ T = (\d+) \}", value)[1:]
        for temper, body in zip(map(int, parts[::2]), parts[1::2]):
            if temper in (4, 6):  # a quarter of the rest, and literacy
                continue
            earned = {int(n) for n in re.findall(r"add = (-?\d+)", body)}
            told = LOC[f"te_io_pt_{temper}_asks"].split("In every Catholic country")[0]
            said = {int(n) for n in re.findall(r"#positive_value (\d+)#!", told)}
            said |= {-int(n) for n in re.findall(r"#negative_value (\d+)#!", told)}
            with self.subTest(temper=temper):
                self.assertEqual(earned, said)

    def test_ultramontane_counts_every_other_part(self):
        whys = set(re.findall(r"(te_io_why_ch\w+)", block(CHURCH_VALUES, "te_io_ch_target"))) - {"te_io_why_chbase", "te_io_why_chtemper"}
        self.assertEqual(whys, set(re.findall(r"(te_io_why_ch\w+)", block(VALUES, "te_io_why_chtemper"))) - {"te_io_why_chtemper"})

    def test_two_leave_a_mark_on_every_catholic_country(self):
        for part, temper in (("mystic", 8), ("poor", 10)):
            self.assertIn(f"te_io_ch_temper = {{ N = {part} T = {temper} }}", block(CHURCH, "te_io_ch_refresh"))
            self.assertIn(f"N = {part}", block(CHURCH, "te_io_ch_forget"))
            self.assertIn(f"te_io_mult_{part}", CHURCH_VALUES)
            block(MODIFIERS, f"te_io_mod_{part}")


class ConclaveTest(unittest.TestCase):
    def test_a_country_event_never_starts_on_a_container(self):
        for found in re.finditer(r"te_io_pope_events\.(\d+)", EFFECTS + HOOKS):
            self.assertIn(f"te_io_pope_events.{found.group(1)} = {{", EVENTS)

    def test_the_death_the_script_deals_is_not_reported_twice(self):
        dies = block(EFFECTS, "te_io_po_dies")
        self.assertLess(dies.index("te_io_po_v value = 0"), dies.index("kill_character"))
        self.assertLess(dies.index("set_character_immortal = no"), dies.index("kill_character"))
        self.assertIn("te_io_po_vacant = no", block(HOOKS, "te_io_pope_death_on_action"))

    def test_he_is_marked_before_he_is_seated(self):
        """on_new_ruler leaves a marked character alone; the other way round he would be put back for ever."""
        made = block(EFFECTS, "te_io_po_make")
        self.assertLess(made.index("set_variable = te_io_po_is"), made.index("set_character_as_ruler"))
        self.assertIn("NOT = { has_variable = te_io_po_is }", block(HOOKS, "te_io_pope_ruler_on_action"))

    def test_nothing_of_a_conclave_is_left(self):
        shut = block(EFFECTS, "te_io_po_shut") + block(EFFECTS, "te_io_po_shut_one")
        for name in ("x$N$", "n$N$", "xc$N$", "xt$N$", "xa$N$", "v", "need", "l", "out", "door", "roof", "plea", "w", "ct"):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_po_{name} }}", shut)

    def test_the_church_acts_against_nobody_meanwhile(self):
        self.assertIn("te_io_po_vacant = no", block(CHURCH, "te_io_ch_month"))
        self.assertIn("te_io_po_vacant = no", block(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_threat"))

    def test_texts_match_the_chances(self):
        for op, name in ((25, "te_io_po_btn_court_tt"), (75, "te_io_po_back_tt")):
            self.assertIn(f"{op}%#!", LOC[name])
        self.assertIn("CHANCE = 25", block(EFFECTS, "te_io_po_court"))
        self.assertIn("chance = 75", block(EFFECTS, "te_io_po_back"))
        four = block(EVENTS, "te_io_pope_events.4")
        self.assertIn("CHANCE = 10", four)
        self.assertIn("10%#!", LOC["te_io_po_press_tt"])
        self.assertIn("chance = 35", four)
        self.assertIn("35%#!", LOC["te_io_po_note_tt"])
        self.assertIn("multiply = 12", block(VALUES, "te_io_po_plea_chance"))
        self.assertIn("12%#!", LOC["te_io_po_plea_tt"])
        self.assertEqual(re.findall(r"te_io_ch_blame = \{ V = (\d+) \}", EVENTS), ["5", "10", "10"])

    def test_no_weighted_draw_takes_a_script_value(self):
        """The engine refuses `add = <script value>` in random_country's weight (scripting_best_practices.md)."""
        self.assertNotIn("weight = {", EFFECTS)

    def test_few_conclaves_end_at_once_and_few_lock(self):
        """The rules in small, with a College mostly of the last pope's temper and three candidates of three tempers: in the
        game of 2026-12-31 three of four ended on the first ballot; the owner asked that locked ones be not too common."""
        number = lambda pattern, text: int(re.search(pattern, text).group(1))
        pull = number(r"value = (\d+)", block(VALUES, "te_io_po_pull"))
        back = number(r"chance = (\d+)", block(EFFECTS, "te_io_po_sway"))
        same, akin, home = map(int, re.findall(r"add = (\d+)", block(VALUES, "te_io_ca_liking"))[:3])
        chance = [int(n) for n in re.findall(r"add = (\d+)", block(EFFECTS, "te_io_ca_like"))]
        self.assertEqual(len(chance), 5)
        dice = random.Random(1)
        camp = {1: 0, 4: 0, 8: 0, 3: 1, 7: 1}
        lands = [0] * 35 + [1] * 12 + [2] * 10 + [3] * 12 + [4] * 10 + [5] * 8 + [6] * 13
        first = locked = 0
        for _ in range(3000):
            pope = dice.choice([1, 1, 2, 3])
            men = [(dice.choices([pope, dice.choices([1, 2, 3], [40, 30, 30])[0], dice.choice([4, 5, 6, 8])], [50, 33, 17])[0],
                    dice.choice(lands)) for _ in range(20)]
            stand: list = []
            for _ in range(3):
                fresh = [m for m in men if m[0] not in [s[0] for s in stand]]
                stand.append(dice.choice(fresh or men))
            views = {(a, b): dice.randint(-6, 12) for a in range(7) for b in range(7)}
            likes = [[(same if m[0] == s[0] else akin if camp.get(m[0], 2) == camp.get(s[0], 2) else 0)
                      + (home if m[1] == s[1] else views[m[1], s[1]]) + dice.choice(chance) for s in stand] for m in men]
            left = [0, 1, 2]
            votes = [max(left, key=lambda k, i=i: likes[i][k]) for i in range(20)]
            for ballot in range(1, 9):
                if ballot > 1:
                    lead = max(left, key=votes.count)
                    other = next(k for k in left if k != lead)
                    votes = [(lead if dice.random() * 100 < pull else v) if v != lead else (other if dice.random() * 100 < back else v)
                             for v in votes]
                if max(map(votes.count, left)) >= 14:
                    first += ballot == 1
                    break
                if ballot == 1:
                    left.remove(min(left, key=votes.count))
                    votes = [v if v in left else max(left, key=lambda k, i=i: likes[i][k]) for i, v in enumerate(votes)]
            else:
                locked += 1
        self.assertTrue(0.04 < locked / 3000 < 0.12, locked / 3000)
        self.assertLess(first / 3000, 0.25)

    def test_an_answer_after_the_conclave_counts_for_nothing(self):
        """Seen 2026-12-31: a choice left open until after the election marked a candidate of the next conclave as ours."""
        back = block(EFFECTS, "te_io_po_back")
        self.assertLess(back.index("te_io_po_in = {"), back.index("name = te_io_po_w"))
        for number, asks in ((3, 1), (4, 2), (5, 1)):
            self.assertEqual(block(EVENTS, f"te_io_pope_events.{number}").count("te_io_po_still = yes"), asks)
        month = block(EFFECTS, "te_io_po_locked_month")
        self.assertLess(month.rindex("te_io_po_settle"), month.index("te_io_pope_events.5"))


class PageTest(unittest.TestCase):
    def test_no_page_text_asks_a_value_that_needs_a_saved_scope(self):
        """A value a page's text asks sees no saved scope, and an error a frame is 12,000 a second (gui_modding_guide.md)."""
        texts = " ".join(text for key, text in LOC.items() if key.startswith(("te_io_po_", "te_io_ca_", "te_io_pt_"))) + GUI
        asked = set(re.findall(r"ScriptValue\('(te_io_(?:po|ca)_\w+|te_io_why_chtemper)'\)", texts))
        self.assertIn("te_io_ca_age", asked)
        for name in asked:
            if f"{name} = {{" in VALUES:
                self.assertNotIn("scope:", block(VALUES, name), name)

    def test_the_buttons_have_their_numbers(self):
        for number in (1, 2, 3, 4):
            self.assertGreaterEqual(GUI.count(f"'te_io_poo', MakeScopeValue( '(CFixedPoint){number}' )"), 3)
            if number < 4:
                self.assertIn(f"te_io_po_back = {{ N = {number} }}", SGUIS)

    def test_the_rule_switched_off_leaves_nothing(self):
        """Before the Church's container goes: its cardinals are known by its list alone."""
        whole = block(code("common/scripted_effects/te_io_effects.txt"), "te_io_teardown")
        self.assertLess(whole.index("te_io_po_teardown = yes"), whole.index("destroy_container = yes"))
        down = block(EFFECTS, "te_io_po_teardown")
        for part in ("te_io_po_shut = yes", "clear_variable_list = te_io_cas", "destroy_container = yes", "set_character_immortal = no"):
            self.assertIn(part, down)


if __name__ == "__main__":
    unittest.main()
