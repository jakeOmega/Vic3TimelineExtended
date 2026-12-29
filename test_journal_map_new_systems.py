"""Maps 116 to 119 (2026-12-28): Bomber Range, Rebellions, Garrisons and one organization (journal_map_modes.md, The
Systems' Maps). What the shared map tests can't see: the range is the air war's own rule, the rebels' covert help stays
secret, and the organization's map lets go of one that has ended.
"""
import re
import unittest

import test_journal_map_modes as jm
from test_proxy_war import _block, _read

AIR_EFFECTS = _read("common/scripted_effects/te_air_war_effects.txt")
AIR_TRIGGERS = _read("common/scripted_triggers/te_air_war_triggers.txt")


def flat(rel, key):
    text = jm.code(rel)
    return " ".join(jm.block(text[re.search(rf"^{key}\s*=", text, re.M).start():], key).split())


class BomberRangeTest(unittest.TestCase):
    def test_range_counts_from_air_bases(self):
        side = _block(AIR_EFFECTS, "te_aw_mark_side")
        self.assertNotIn("strategic_region", side, "land without a base extends no range")
        bases = _block(AIR_EFFECTS, "te_aw_mark_bases")
        self.assertIn("limit = { te_aw_can_launch = yes }", bases)
        self.assertIn("building_air_base.level >= 1", _block(AIR_TRIGGERS, "te_aw_can_launch"))

    def test_the_map_and_the_raids_share_one_rule(self):
        store = flat(jm.EFFECTS, "te_jmap_store_bomber_range")
        self.assertIn("te_aw_mark_side = yes", store)
        self.assertIn("every_state = { te_aw_rate_reach = { NAME = te_jmap_aw_rng DAYS = 62 } }", store)
        self.assertIn("te_aw_mark_side_against = yes", _block(AIR_EFFECTS, "te_aw_mark_reach"))
        self.assertIn("te_aw_rate_reach = { NAME = te_aw_rng", _block(AIR_EFFECTS, "te_aw_mark_reach"))

    def test_only_a_click_or_the_viewers_month_stores(self):
        store = flat(jm.EFFECTS, "te_jmap_store_bomber_range")
        self.assertTrue(store.startswith("set_variable = te_jmap_aw_running if = { limit = { has_variable = "
                                         "te_jmap_aw_running te_air_war_on = yes }"), store[:140])
        self.assertIn("if = { limit = { OR = { global_var:te_jmap_sel ?= 116 root = { has_journal_entry = je_te_air_war } } } "
                      "root = { te_jmap_store_bomber_range = yes } }", flat(jm.EFFECTS, "te_jmap_note_viewer"))

    def test_the_entry_has_its_map_the_month_it_opens(self):
        month = " ".join(_block(AIR_EFFECTS, "te_aw_month").split())
        self.assertRegex(month, r"add_journal_entry = \{ type = je_te_air_war \}[^}]*limit = \{ global_var:te_jmap_viewer "
                                r"\?= this \} te_jmap_store_bomber_range = yes")

    def test_every_mark_is_timed(self):
        for name in ("te_jmap_store_bomber_range", "te_jmap_mark_air_bases"):
            for mark in re.findall(r"set_variable = \{[^}]*\}", flat(jm.EFFECTS, name)):
                self.assertIn("days = 62", mark)


class RebellionsTest(unittest.TestCase):
    def test_covert_help_shows_only_to_the_country_it_is_used_against(self):
        for name in re.findall(r"^(te_jmap_reb_\w+)", jm.code(jm.TRIGGERS), re.M):
            if "te_reb_abroad" in flat(jm.TRIGGERS, name):
                self.assertIn("te_jmap_owner_is_viewer = yes", flat(jm.TRIGGERS, name), name)

    def test_no_text_says_who(self):
        for key, text in jm.loc_values().items():
            if key.startswith("te_jmap_tt_reb"):
                self.assertNotIn("te_reb_unknown", text)
                self.assertNotIn("te_reb_abroad", text)


class OrganizationsTest(unittest.TestCase):
    def test_the_button_chooses_then_opens_and_closes_the_window_last(self):
        body = jm.block(jm.code(jm.WIDGETS), "te_jmap_io_map_button")
        clicks = re.findall(r'onclick = "\[(.*?)\]"', body)
        self.assertEqual(len(clicks), 4)
        self.assertIn("te_jmap_io_choose_sgui", clicks[1])
        self.assertIn("OpenJournalEntryPanel", clicks[2])
        self.assertEqual(clicks[3], "GetVariableSystem.Clear('te_popup')")
        self.assertIn("te_jmap_io_map_button = {", jm.block(jm.code("gui/te_organizations.gui"), "te_io_org_page"))
        sgui = flat(jm.SGUIS, "te_jmap_io_choose_sgui")
        self.assertLess(sgui.index("te_jmap_io_choose = yes"), sgui.index("te_jmap_set_selector = { SEL = 119 }"))

    def test_an_organization_that_ends_leaves_the_map(self):
        io = "common/scripted_effects/te_io_effects.txt"
        self.assertTrue(flat(io, "te_io_dissolve").startswith("te_jmap_io_drop = yes"))
        self.assertIn("remove_global_variable = te_jmap_io_org", flat(io, "te_io_teardown"))
        self.assertIn("remove_global_variable = te_jmap_io_org", flat(jm.EFFECTS, "te_jmap_io_drop"))

    def test_the_motions_are_the_organizations_codes(self):
        io = jm.read("common/scripted_effects/te_io_effects.txt")
        self.assertRegex(io, r"0 none, 1 admit, 2 and 3 no more \(the charter\), 4\n#\s+expel, 5 act against")


if __name__ == "__main__":
    unittest.main()
