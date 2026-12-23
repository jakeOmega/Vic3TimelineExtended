"""The custom religion's founding: its pages, its teardown and its one refresh site.

docs/systems/journal_entry_systems.md § "Create New Religion". No game install needed.
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, "common", *parts), encoding="utf-8-sig") as fh:
        return re.sub(r"#[^\n]*", "", fh.read())


def _block(text, name):
    """The top-level definition `name = { ... }`."""
    found = re.search(rf"^{re.escape(name)} = \{{.*?^\}}", text, re.M | re.S)
    if not found:
        raise AssertionError(f"{name} is not defined")
    return found.group(0)


EFFECTS = _read("scripted_effects", "te_custom_religion_effects.txt")
TRIGGERS = _read("scripted_triggers", "te_custom_religion_triggers.txt")
VALUES = _read("script_values", "te_custom_religion_values.txt")
MODIFIERS = _read("static_modifiers", "te_custom_religion_modifiers.txt")
PICKS = _read("scripted_buttons", "timeline_extended_scripted_buttons.txt")
BUTTONS = _read("scripted_buttons", "te_custom_religion_buttons.txt")
ENTRY = _block(_read("journal_entries", "timeline_extended_journal_entries.txt"),
               "je_create_new_religion")
COMMITS = re.findall(
    r"te_cr_commit_doctrine = \{ D = (\w+) LIKE = (\w+) HATE = (\w+) MV = (\w+) "
    r"FAV = (\d) A1 = (\d) A2 = (\d) A3 = (\d) \}", EFFECTS)
RECORDED = set(re.findall(r"te_cr_record_ideology = \{ I = (\w+) \}", EFFECTS))


class DoctrineTests(unittest.TestCase):
    def test_every_doctrine_button_is_committed_once(self):
        offered = set(re.findall(r"^select_ideology_(\w+) = ", PICKS, re.M))
        self.assertEqual(len(offered), 24)
        self.assertEqual(sorted(offered), sorted(c[0] for c in COMMITS))

    def test_the_buttons_preview_the_fit_the_commitment_books(self):
        for d, _like, _hate, _mv, fav, *awkward in COMMITS:
            with self.subTest(doctrine=d):
                button = _block(PICKS, f"select_ideology_{d}")
                self.assertIn(f"TE_CR_DOCTRINE_{d.upper()}_TT", button)
                self.assertEqual("TE_CR_DOCTRINE_FAVORED_TT" in button, fav != "0")
                if fav != "0":
                    self.assertIn(f"te_cr_origin_is = {{ N = {fav} }}", button)
                self.assertEqual("TE_CR_DOCTRINE_AWKWARD_TT" in button, awkward[0] != "0")
                if awkward[0] != "0":
                    self.assertIn("A1 = {} A2 = {} A3 = {}".format(*awkward), button)

    def test_the_tooltip_names_the_groups_the_commitment_books(self):
        loc = {}
        folder = os.path.join(REPO, "localization", "english")
        for name in os.listdir(folder):
            if name.endswith(".yml"):
                with open(os.path.join(folder, name), encoding="utf-8-sig") as fh:
                    loc.update(re.findall(r'^ (TE_CR_DOCTRINE_\w+):\d* "(.*)"$', fh.read(), re.M))
        for d, like, hate, mv, *_ in COMMITS:
            with self.subTest(doctrine=d):
                text = loc[f"TE_CR_DOCTRINE_{d.upper()}_TT"]
                self.assertRegex(text, rf"ig_{like}'.*?#G \+2#!.*ig_{hate}'.*?#R -2#!")
                self.assertIn(f"$movement_{mv}$", text)

    def test_every_awkward_doctrine_can_be_eased_by_a_council(self):
        awkward = {(c[0], c[2]) for c in COMMITS if c[5] != "0"}
        eased = set(re.findall(r"te_cr_ease_doctrine = \{ D = (\w+) HATE = (\w+) \}", EFFECTS))
        self.assertEqual(awkward, eased)

    def test_every_group_and_movement_is_declared_and_cleared(self):
        clear = _block(EFFECTS, "te_cr_clear_commitment")
        groups = {c[1] for c in COMMITS} | {c[2] for c in COMMITS}
        movements = {c[3] for c in COMMITS}
        pairs = [(f"te_cr_view_{g}", f"te_cr_ap_{g}") for g in groups]
        pairs += [(f"te_cr_cause_{m}", f"te_cr_mv_{m}") for m in movements]
        for modifier, var in pairs:
            with self.subTest(modifier=modifier):
                self.assertIn(f"modifier = {modifier}\n", ENTRY)
                self.assertIn(f"add = var:{var}\n", ENTRY)
                self.assertRegex(MODIFIERS, rf"(?m)^{modifier} = ")
                self.assertIn(f"remove_variable = {var}\n", clear)
        for d, *_rest in COMMITS:
            if _rest[4] != "0":
                self.assertIn(f"remove_variable = te_cr_awk_{d}\n", clear)


class PageTests(unittest.TestCase):
    def test_every_page_has_a_status_line(self):
        pages = set(re.findall(r"name = current_stage value = (\d)", EFFECTS + PICKS + BUTTONS + ENTRY))
        self.assertEqual(pages, set("12345678"))
        for page in pages:
            self.assertIn(f"desc = je_create_new_religion_status_{page}\n", ENTRY)

    def test_every_founding_button_is_on_the_entry(self):
        for name in re.findall(r"^(te_cr_\w+) = ", BUTTONS, re.M):
            self.assertIn(f"scripted_button = {name}\n", ENTRY)

    def test_the_founding_clears_what_it_holds_when_it_ends(self):
        outcomes = ENTRY.split("\toutcome = {")[1:]
        self.assertEqual(len(outcomes), 4)
        for outcome in outcomes:
            self.assertIn("te_cr_clear_commitment = yes", outcome)
            self.assertIn("te_cr_refresh_standing = yes", outcome)


class ConversionTests(unittest.TestCase):
    def test_the_ladder_rounds_to_the_nearest_step(self):
        ladder = _block(EFFECTS, "te_cr_settle_month")
        shares = [float(s) for s in re.findall(r"SHARE = ([\d.]+)", ladder)]
        lines = [float(s) for s in re.findall(r"te_cr_step < ([\d.]+)", ladder)]
        self.assertEqual(len(shares), len(lines) + 1)
        month = _block(VALUES, "te_cr_convert_month")
        low, high = (float(re.search(rf"\t{k} = ([\d.]+)", month).group(1)) for k in ("min", "max"))
        self.assertAlmostEqual(shares[0] * 100, low * 3)
        self.assertAlmostEqual(shares[-1] * 100, high * 3)
        for line, below, above in zip(lines, shares, shares[1:]):
            self.assertAlmostEqual(line, (below + above) * 50)


class DevoutTests(unittest.TestCase):
    def test_what_is_recorded_is_restored_kept_and_put_forward(self):
        restored = set(re.findall(r"te_cr_restore_ideology = \{ I = (\w+) \}", EFFECTS))
        kept = set(re.findall(r"te_cr_keep_ideology = \{ I = (\w+) \}", PICKS))
        forward = set(re.findall(r"te_cr_mark_kept = \{ I = (\w+) \}", EFFECTS))
        self.assertTrue(RECORDED)
        self.assertEqual(RECORDED, restored)
        self.assertEqual(RECORDED, kept)
        self.assertEqual(RECORDED, forward)
        for name in RECORDED:
            self.assertIn(f"desc = te_cr_rate_keeps_{name}\n", ENTRY)

    def test_the_ideologies_are_recorded_before_they_go(self):
        button = _block(PICKS, "create_new_religion")
        self.assertLess(button.index("te_cr_record_devout = yes"),
                        button.index("remove_all_ideologies = yes"))
        self.assertLess(button.index("remove_all_ideologies = yes"),
                        button.index("te_cr_keep_ideology = "))


class AbroadTests(unittest.TestCase):
    """The owner's ruling: leaving the tradition offends more than a schism within it."""

    def test_leaving_the_tradition_always_offends_more(self):
        offense = _block(VALUES, "te_cr_offense")
        cut = offense.index("else_if = {\n\t\tlimit = { religion = ")
        same_faith = [int(n) for n in re.findall(r"subtract = (\d+)", offense[:cut])]
        same_tradition = [int(n) for n in re.findall(r"subtract = (\d+)", offense[cut:])]
        self.assertEqual(same_faith, [10, 30, 25, 40])       # conscience, state church; schism then apostasy
        self.assertEqual(same_tradition, [10, 15, 25])       # a schism costs nothing under conscience
        self.assertGreater(same_faith[2], same_faith[0])
        self.assertGreater(same_faith[3], same_faith[1])
        self.assertGreater(same_tradition[2], same_tradition[0])

    def test_the_break_abroad_reads_the_old_faith(self):
        button = _block(PICKS, "create_new_religion")
        change = button.index("set_state_religion = ")
        for call in ("te_cr_break_abroad = yes", "te_cr_settle_property = yes"):
            self.assertLess(button.index(call), change)
        self.assertLess(change, button.index("te_cr_clergy_conform = yes"))

    def test_a_reconciliation_ends_what_the_property_gave(self):
        given = set(re.findall(r"add_modifier = \{ name = (\w+)", _block(EFFECTS, "te_cr_settle_property")))
        back = set(re.findall(r"remove_modifier = (\w+)", _block(EFFECTS, "te_cr_return_property")))
        self.assertEqual(len(given), 4)
        self.assertEqual(given, back)
        self.assertIn("te_cr_return_property = yes", _block(BUTTONS, "te_cr_reconcile"))


class StoryTests(unittest.TestCase):
    """The origins' stories, te_custom_religion_origins."""

    with open(os.path.join(REPO, "events", "te_custom_religion_origins_events.txt"),
              encoding="utf-8-sig") as _fh:
        STORIES = re.sub(r"#[^\n]*", "", _fh.read())

    def test_every_origin_has_a_story_and_every_story_is_told(self):
        written = set(re.findall(r"^te_custom_religion_origins\.(\d+) = ", self.STORIES, re.M))
        fired = set(re.findall(r"id = te_custom_religion_origins\.(\d+) ", EFFECTS))
        self.assertEqual(written, fired)
        self.assertEqual({n[0] for n in written}, set("12345"))

    def test_what_a_story_sets_ends_with_the_founding(self):
        clear = _block(EFFECTS, "te_cr_clear_commitment")
        outlives = {"te_cr_compromised"}      # once a game
        held = set(re.findall(r"set_variable = (?:\{ name = )?(te_cr_\w+)", self.STORIES))
        self.assertTrue(held > outlives)
        for var in held - outlives:
            with self.subTest(variable=var):
                self.assertIn(f"remove_variable = {var}\n", clear)

    def test_no_story_modifier_can_stack(self):
        added = re.findall(r"add_modifier = \{ name = (\w+)", self.STORIES)
        twice = {m for m in added if added.count(m) > 1}
        self.assertEqual(twice, {"te_cr_lecturers_heeded"})      # .50.c leaves no te_cr_spread, which .51 needs


class StandingTests(unittest.TestCase):
    def test_the_lasting_modifiers_have_one_refresh_site(self):
        refresh = _block(EFFECTS, "te_cr_refresh_standing")
        for name in ("te_cr_revelation", "te_cr_national_church",
                     "te_cr_plural_settlement", "te_cr_peoples_church",
                     "te_cr_royal_supremacy", "te_cr_hallowed_ground"):
            with self.subTest(modifier=name):
                self.assertEqual(refresh.count(f"add_modifier = {{ name = {name} }}"), 1)
                self.assertEqual(refresh.count(f"remove_modifier = {name}\n"), 1)
                elsewhere = EFFECTS.replace(refresh, "")
                self.assertNotIn(f"name = {name} }}", elsewhere)

    def test_a_variant_and_what_it_replaces_never_stand_together(self):
        refresh = " ".join(_block(EFFECTS, "te_cr_refresh_standing").split())
        for standing, variant in (("te_cr_founder_reigns = yes", "te_cr_supremacy_stands"),
                                  ("te_cr_stands_settled = { RESULT = 1 }", "te_cr_on_hallowed_ground")):
            with self.subTest(variant=variant):
                self.assertIn(f"limit = {{ {standing} {variant} = no }}", refresh)
                self.assertRegex(refresh, rf"{variant} = yes }}")

    def test_what_the_supremacy_reads_outlives_the_founding(self):
        stands = _block(TRIGGERS, "te_cr_supremacy_stands")
        self.assertIn("has_variable = te_cr_supremacy", stands)
        clear = _block(EFFECTS, "te_cr_clear_commitment")
        for var in ("te_cr_origin", "te_cr_supremacy", "te_cr_broke"):
            self.assertNotIn(f"remove_variable = {var}\n", clear)

    def test_a_civil_wars_winner_gets_them_back(self):
        won = _read("on_actions", "te_civil_war_on_actions.txt")
        self.assertIn("te_cr_refresh_standing = yes", _block(won, "te_civil_war_on_won"))


if __name__ == "__main__":
    unittest.main()
