"""The General diplomatic actions are split into groups (gui/00_te_diplomatic_actions.gui; owner, 2026-12-28).

The engine's General list can't be filtered in script, so each group names its actions' keys in a `te_da_in_*`
template and General names every key the others take. These tests hold the templates to each other and to
common/diplomatic_actions, both menus to the same groups, and the redefined country panel type to vanilla's.
"""
import os
import re
import unittest
from pathlib import Path

from gui_test_helpers import _read, _type_body
from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "gui" / "00_te_diplomatic_actions.gui"
RIGHT_CLICK = ROOT / "gui" / "right_click_menu.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "country_interactions_panel.gui"
ACTIONS = ROOT / "common" / "diplomatic_actions"

GROUPS = ("covert", "soft_power", "nuclear", "un")
MOD_BLOCK = re.compile(r"[ \t]*### MOD: Diplomatic action groups\n(.*?)[ \t]*### END MOD ###\n", re.S)
ORGANIZATIONS = "\t\t### MOD: International organizations\n\t\tte_io_country_list = {}\n\t\t### END MOD ###\n\n"
VANILLA_GENERAL = re.compile(r"\t{4}### GENERAL DIPLOMATIC ACTIONS\n.*?\n\t{4}\}\n", re.S)
TEMPLATE = re.compile(r'^template te_da_in_(\w+) \{\n\tvisible = "\[(.*)\]"\n\}', re.M)
KEY = re.compile(r"EqualTo_string\( DiplomaticAction\.GetType\.GetKey, '(\w+)' \)")

# The mod's General actions that stay in General. A new action goes here, or into a group's template and
# te_da_in_general.
STAYS_GENERAL = {
    "decolonize_diplo_action", "diplomatic_alignment", "embargo",
    "humanitarian_aid", "irr_seek_war_blessing",
    "da_stake_colonial_claim", "te_io_ask_vote_against_action", "te_io_ask_vote_for_action",
    "te_cfl_armistice_action", "te_df_back_action", "te_df_oppose_action", "te_px_arms_action", "te_px_offer_action",
    "te_px_rebels_action", "te_rc_technology_embargo", "te_rec_ask_action", "te_rec_refuse_action",
    "voluntary_union", "voluntary_union_decentralized",
}


# Vanilla's own, which the mod only copies (te_diplomatic_framework_entry.txt): they sit where the game puts them.
VANILLA_COPIES = {"invite_to_power_bloc", "join_power_bloc"}


def general_actions() -> set:
    found = set()
    for path in sorted(ACTIONS.glob("*.txt")):
        parser = ParadoxFileParser()
        entries = parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]
        for name, (_op, body) in entries.items():
            if "general" in body["groups"][1]:
                found.add(name.split(":")[-1])
    return found - VANILLA_COPIES


class DiplomaticActionGroupsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(OURS)
        cls.exprs = dict(TEMPLATE.findall(cls.text))
        cls.keys = {group: KEY.findall(expr) for group, expr in cls.exprs.items()}

    def test_no_action_is_in_two_groups_and_general_leaves_out_every_grouped_one(self):
        self.assertEqual(set(self.exprs), {*GROUPS, "general"})
        grouped = [key for group in GROUPS for key in self.keys[group]]
        self.assertEqual(len(grouped), len(set(grouped)))
        self.assertEqual(sorted(self.keys["general"]), sorted(grouped))
        self.assertTrue(self.exprs["general"].startswith("Not( Or"))
        self.assertTrue(self.exprs["general"].endswith(" )"))

    def test_every_filter_is_nothing_but_ors_of_the_right_size(self):
        for group, expr in self.exprs.items():
            with self.subTest(group=group):
                rest = re.sub(r"\s", "", KEY.sub("k", expr))
                if group == "general":
                    rest = re.fullmatch(r"Not\((.*)\)", rest).group(1)
                while rest != "k":
                    match = re.search(r"Or(\d?)\((k(?:,k)*)\)", rest)
                    self.assertIsNotNone(match, rest)
                    self.assertEqual(match.group(2).count("k"), int(match.group(1) or 2))
                    rest = rest[:match.start()] + "k" + rest[match.end():]

    def test_every_general_action_of_the_mod_is_sorted(self):
        grouped = {key for group in GROUPS for key in self.keys[group]}
        self.assertFalse(grouped & STAYS_GENERAL)
        self.assertEqual(general_actions(), grouped | STAYS_GENERAL,
                         "sort each new General action: a te_da_in_* template and te_da_in_general in "
                         "gui/00_te_diplomatic_actions.gui, or STAYS_GENERAL here")

    def test_a_covert_operation_is_hidden_until_the_agency_opens(self):
        parser = ParadoxFileParser()
        text = (ACTIONS / "covert_operations.txt").read_text(encoding="utf-8-sig")
        entries = parser.parse_object(parser.tokenize("{" + text + "}"))[0]
        self.assertEqual(set(entries), set(self.keys["covert"]))
        for name, (_op, body) in entries.items():
            with self.subTest(action=name):
                self.assertEqual(body["potential"][1].get("has_journal_entry"), ("=", "je_covert_warfare"))

    def test_both_menus_draw_every_group_once_general_last(self):
        for path in (OURS, RIGHT_CLICK):
            with self.subTest(file=path.name):
                blocks = MOD_BLOCK.findall(_read(path))
                self.assertEqual(len(blocks), 1)
                self.assertEqual(re.findall(r"using = te_da_in_(\w+)", blocks[0]), [*GROUPS, "general"])
                # each group opens and closes on one variable of its own
                names = re.findall(r"GetVariableSystem\.(?:Toggle|Exists)\('(\w+)'\)", blocks[0])
                self.assertEqual(len(names), 3 * 5)
                for i in range(0, 15, 3):
                    self.assertEqual(len(set(names[i:i + 3])), 1)
                self.assertEqual(len(set(names)), 5)

    def test_the_country_panel_type_is_vanillas_but_for_the_blocks(self):
        name = "country_panel_interactions_content"
        ours, vanilla = _type_body(self.text, name), _type_body(_read(VANILLA), name)
        self.assertEqual(len(VANILLA_GENERAL.findall(vanilla)), 1)
        self.assertEqual(ours.count(ORGANIZATIONS), 1)
        self.assertEqual(MOD_BLOCK.sub("@", ours.replace(ORGANIZATIONS, "")), VANILLA_GENERAL.sub("@", vanilla))

    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if base is None:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = None
        game = Path(base) / "game" / "gui" / VANILLA.name if base else None
        if game is None or not game.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), game.read_bytes(),
                         "vanilla changed country_interactions_panel.gui: copy its type into "
                         "gui/00_te_diplomatic_actions.gui, keep the marked block, and replace the fixture")


if __name__ == "__main__":
    unittest.main()
