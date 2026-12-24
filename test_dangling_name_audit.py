"""dangling_name_audit: which reads of a name nothing defines are flagged, and which look alike and aren't."""
import json
import os
import tempfile
import unittest

import dangling_name_audit as audit
from path_constants import mod_path

VANILLA = {"building": {"building_art_academy"}, "saved scope": {"actor"}, "technology": {"urbanization"},
           "scope variable": {"vanilla_var"}, "company type": {"company_x"}}


def flags(files):
    """(kind, name) of each flag over in-memory script files."""
    scan = audit.Scan()
    script = {rel: text for rel, text in files.items() if rel.endswith(".txt")}
    for rel, text in script.items():
        if rel.startswith("common/scripted_"):
            scan.helpers.update(name for _, name in audit.top_level(text))
    for rel, text in script.items():
        audit.scan_script(text, rel, scan, scan.helpers)
    for rel, text in files.items():
        if rel not in script:
            audit.scan_data(text, rel, scan)
    return [(f.kind, f.name) for f in audit.judge(scan, VANILLA).unreviewed]


def effect(body, more=""):
    return {"common/scripted_effects/a.txt": "e = {\n" + body + "\n}\n" + more}


class Reads(unittest.TestCase):
    def check(self, body, *expected, more=""):
        self.assertEqual(flags(effect(body, more)), list(expected))

    def test_typed_names(self):
        self.check("is_building_type = building_arts_academy",
                   ("no-such-building", "building_arts_academy"))
        self.check("bt:building_art_academy = { } has_technology_researched = urbanization")
        self.check("has_technology_researched = urbanisation", ("no-such-technology", "urbanisation"))
        self.check("add_modifier = { name = gone days = 3 }", ("no-such-static-modifier", "gone"))
        self.check("trigger_event = { id = x.1 days = 2 }", ("no-such-event", "x.1"))

    def test_the_engine_makes_a_companys_headquarters(self):
        self.check("is_building_type = building_company_x")

    def test_the_mods_own_definitions_count(self):
        files = effect("trigger_event = { id = x.1 }\nhas_building = building_new")
        files["events/x.txt"] = "namespace = x\nx.1 = {\n}\n"
        files["common/buildings/x.txt"] = "building_new = {\n}\n"
        self.assertEqual(flags(files), [])

    def test_variables(self):
        self.check("has_variable = nope", ("never-set", "nope"))
        self.check("has_variable = vanilla_var")
        self.check("set_variable = { name = a value = { value = 1 } }\nroot.var:a > 1")
        self.check("set_variable = a\nglobal_var:a > 1", ("never-set", "a"))
        self.check("set_variable = l\nany_in_list = { variable = l }", ("never-set", "l"))
        self.check("add_to_variable_list = { name = l target = root }\nany_in_list = { variable = l }")

    def test_a_link_after_another_is_read(self):
        self.check("scope:actor.var:nope > 1", ("never-set", "nope"))
        self.check("x = scope:gone", ("never-saved", "gone"))
        self.check("save_scope_as = here\nscope:here = { }")

    def test_a_leftover_cleared_is_no_read(self):
        self.check("if = { limit = { has_variable = old } remove_variable = old }")
        self.check("if = { limit = { has_variable = old } remove_variable = other }", ("never-set", "old"))

    def test_a_sentence_in_a_log_line_is_no_read(self):
        self.check('debug_log = "the multiplier var:x_<n> did not resolve"')
        self.check('"scripted_bar_progress(var:nope)" >= 1', ("never-set", "nope"))

    def test_a_comment_is_no_read_and_reviewed_suppresses(self):
        self.check("# var:nope")
        self.check("var:nope > 1 # REVIEWED 2026-12-24: the engine sets it")

    def test_gui_and_loc_reads(self):
        files = effect("set_variable = a")
        files["gui/a.gui"] = "visible = \"[Country.MakeScope.HasVariable('b')]\""
        files["localization/english/a_l_english.yml"] = " k:0 \"[ROOT.Var('a').GetValue] [GetGlobalVariable('a')]\""
        self.assertEqual(flags(files), [("never-set", "b"), ("never-set", "a")])


class Parameters(unittest.TestCase):
    def check(self, body, more, *expected):
        self.assertEqual(flags(effect(body, more)), list(expected))

    def test_a_write_through_two_helpers(self):
        self.check("outer = { K = one }\nvar:t_one > 1\nvar:t_two > 1",
                   "outer = {\n\tinner = { VAR = t_$K$ }\n}\ninner = {\n\tset_variable = { name = $VAR$ value = 1 }\n}\n",
                   ("never-set", "t_two"))

    def test_a_caller_it_cannot_follow_matches_its_shape(self):
        self.check("var:t_two > 1\nvar:u_two > 1",
                   "outer = {\n\tinner = { VAR = t_$K$ }\n}\ninner = {\n\tset_variable = $VAR$\n}\n",
                   ("never-set", "u_two"))

    def test_a_typed_name_is_judged_value_by_value(self):
        self.check("h = { B = art_academy }\nh = { B = arts_academy }",
                   "h = {\n\thas_building = building_$B$\n}\n", ("no-such-building", "building_$B$"))

    def test_a_family_of_variables_needs_one_member(self):
        self.check("h = { K = a }\nh = { K = b }\nset_variable = v_a",
                   "h = {\n\thas_variable = v_$K$\n}\n")

    def test_a_helper_called_by_a_built_name(self):
        self.check("t_$DO$ = { VAR = x }\nvar:x > 1", "t_save = {\n\tset_variable = $VAR$\n}\n")


class Catalog(unittest.TestCase):
    def test_its_version_is_the_snapshots(self):
        with open(os.path.join(mod_path, "vanilla_parsed", "manifest.json"), encoding="utf-8") as fh:
            version = json.load(fh)["game_version"]
        with open(os.path.join(mod_path, audit.CATALOG_REL), encoding="utf-8") as fh:
            head = "".join(next(fh) for _ in range(3))
        self.assertIn(f"Game version {version} ", head,
                      "after a vanilla patch: python3 dangling_name_audit.py --bootstrap")

    def test_bootstrap_reads_indented_definitions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for rel, text in (("game/events/a.txt", " a.1 = { immediate = { save_scope_as = s } }\n"),
                              ("game/common/buildings/a.txt", "building_a = {\n}\n"), ("root/x", "")):
                path = os.path.join(tmp, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            root = os.path.join(tmp, "root")
            os.makedirs(os.path.join(root, "docs", "engine"))
            self.assertEqual(audit.bootstrap(os.path.join(tmp, "game"), root, "1"), 0)
            found = audit.load_catalog(root)
        self.assertEqual((found["event"], found["building"], found["saved scope"]), ({"a.1"}, {"building_a"}, {"s"}))


if __name__ == "__main__":
    unittest.main()
