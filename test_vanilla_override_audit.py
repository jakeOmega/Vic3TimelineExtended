"""vanilla_override_audit: what the mod's overrides of vanilla entries silently drop."""
import contextlib
import io
import os
import tempfile
import unittest

import vanilla_override_audit as voa
from mod_state import EntityTable, parser_for


def table(kind, text, name="00_vanilla.txt"):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        parser = parser_for(kind)
        parser.parse_file(path)
    return EntityTable(parser.data, {key: name for key in parser.data})


class ScanCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def drops(self, kind, folder, vanilla, **mod):
        for name, text in mod.items():
            self.write(f"common/{folder}/{name.lstrip('_')}.txt", text)
        flags, self.count = voa.scan_entries(
            self.root, {kind: table(kind, vanilla)}, {kind: os.path.join(self.root, "common", folder)})
        return [f"{f.entry}: {f.line}" for f in flags]


class ReplaceTest(ScanCase):
    VANILLA = "tanks = {\n\tcost = 80\n\tcategory = military\n\tconvoy_cost_multiplier = 1.5\n}\n"

    def test_a_line_the_copy_leaves_out(self):
        self.assertEqual(
            self.drops("Goods", "goods", self.VANILLA, te="REPLACE:tanks = {\n\tcost = 120\n\tcategory = military\n}\n"),
            ["goods/tanks: convoy_cost_multiplier = 1.5"])

    def test_a_changed_value_is_no_drop(self):
        self.assertEqual(self.drops(
            "Goods", "goods", self.VANILLA,
            te="REPLACE:tanks = {\n\tcost = 120\n\tcategory = staple\n\tconvoy_cost_multiplier = 9\n}\n"), [])

    def test_the_mods_own_inject_can_put_it_back(self):
        self.assertEqual(self.drops(
            "Goods", "goods", self.VANILLA, te="REPLACE:tanks = {\n\tcost = 120\n\tcategory = military\n}\n",
            te_more="INJECT:tanks = {\n\tconvoy_cost_multiplier = 1.5\n}\n"), [])

    def test_a_lost_block_is_one_line(self):
        vanilla = "law_a = {\n\tpossible = { owner = { a = yes b = yes } }\n\tgroup = g\n}\n"
        self.assertEqual(self.drops("Laws", "laws", vanilla, te="REPLACE:law_a = {\n\tgroup = g\n}\n"),
                         ["laws/law_a: possible (2 lines)"])

    def test_a_list_item_and_a_repeated_key(self):
        vanilla = "law_a = {\n\tunlocking = { x y }\n\tcan = { has = one has = two }\n}\n"
        self.assertEqual(
            self.drops("Laws", "laws", vanilla,
                       te="REPLACE:law_a = {\n\tunlocking = { x }\n\tcan = { has = two }\n}\n"),
            ["laws/law_a: can > has = one", "laws/law_a: unlocking = y"])


class BareCopyTest(ScanCase):
    VANILLA = "law_a = {\n\tgroup = g\n\tcost = 1\n}\nlaw_b = {\n\tgroup = g\n}\n"

    def test_only_a_copy_that_wins_counts(self):
        # Of two bare laws the first file read holds.
        mod = "law_a = {\n\tgroup = g\n}\n"
        self.assertEqual(self.drops("Laws", "laws", self.VANILLA, zz_te=mod), [])
        self.assertEqual(self.drops("Laws", "laws", self.VANILLA, _00_a=mod), ["laws/law_a: cost = 1"])

    def test_a_file_with_vanillas_name_replaces_it_whole(self):
        self.assertEqual(
            self.drops("Laws", "laws", self.VANILLA, _00_vanilla="law_a = {\n\tgroup = g\n\tcost = 1\n}\n"),
            [f"laws/law_b: {voa.WHOLE_ENTRY}"])


class InjectTest(ScanCase):
    def test_a_script_value_is_replaced_whole(self):
        # PR 2894: the AI's army target.
        self.assertEqual(
            self.drops("Script Values", "script_values", "army = {\n\tvalue = 5\n\tadd = 2\n}\n",
                       te="INJECT:army = {\n\tif = { limit = { a = yes } max = 1 }\n}\n"),
            ["script_values/army: add = 2", "script_values/army: value = 5"])

    def test_only_the_fields_the_engine_replaces(self):
        vanilla = ("building_a = {\n\tbuilding_group = bg_a\n\tproduction_method_groups = { pmg_a pmg_b }\n"
                   "\tai_value = { value = 5 add = 2 }\n}\n")
        self.assertEqual(
            self.drops("Buildings", "buildings", vanilla,
                       te="INJECT:building_a = {\n\tproduction_method_groups = { pmg_te }\n\tai_value = { value = 9 }\n}\n"),
            ["buildings/building_a: ai_value > add = 2"])
        self.assertEqual(self.count, 1)

    def test_an_inject_replaces_a_bare_copys_field_too(self):
        # gen_party_names.py's copies of vanilla's parties, under gen_party_join_weights.py's INJECTs.
        vanilla = "building_a = {\n\tbuilding_group = bg_a\n\tai_value = { value = 5 add = 2 }\n}\n"
        self.assertEqual(
            self.drops("Buildings", "buildings", vanilla, _00_vanilla=vanilla,
                       zz_te="INJECT:building_a = {\n\tai_value = { value = 9 }\n}\n"),
            ["buildings/building_a: ai_value > add = 2"])

    def test_a_modifier_block_sums(self):
        self.assertEqual(
            self.drops("Laws", "laws", "law_a = {\n\tmodifier = { x_add = 1 }\n}\n",
                       te="INJECT:law_a = {\n\tmodifier = { y_add = 1 }\n}\n"), [])


class EventTest(ScanCase):
    def losing(self, rel):
        self.write(rel, "formation.17 = {\n\ttype = country_event\n}\nte_x.1 = {\n}\n")
        return [f.entry for f in voa.scan_events(self.root, {"formation.17"}, {"formation": ["misc_unifications.txt"]})]

    def test_the_first_file_wins(self):
        self.assertEqual(self.losing("events/te_formation.txt"), ["formation.17"])

    def test_a_file_that_sorts_first_is_fine(self):
        self.assertEqual(self.losing("events/00_te_formation.txt"), [])

    def test_folders_come_after_the_files(self):
        self.assertEqual(self.losing("events/a/00_te.txt"), ["formation.17"])


class ReviewedListTest(ScanCase):
    def test_accept_keeps_notes_and_drops_stale_lines(self):
        flags = [voa.Flag("dropped", "laws/law_a", "cost = 1", "f"), voa.Flag("losing-event", "x.1", "why", "f")]
        self.write(voa.REVIEWED_REL, "# head\nlaws/law_a: cost = 1  # on purpose\nlaws/law_b: gone = 1\n")
        voa.write_reviewed(self.root, voa.Result(flags))
        self.assertEqual(voa.read_reviewed(self.root), {"laws/law_a: cost = 1": "on purpose"})

    def test_a_stale_line_or_a_new_drop_fails(self):
        flag = voa.Flag("dropped", "laws/law_a", "cost = 1", "f")
        self.assertTrue(voa.Result([flag]).failed)
        self.assertTrue(voa.Result(gone_stale=["laws/law_b: gone = 1"]).failed)
        self.assertFalse(voa.Result([voa.replace(flag, exemption={"rationale": ""})]).failed)


class RepositoryTest(unittest.TestCase):
    def test_the_mod_drops_only_what_is_on_the_list(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = voa.main(["--strict"])
        self.assertEqual(code, 0, out.getvalue()[-3000:])

    def test_the_catalog_names_the_file_of_every_shared_event(self):
        from dangling_name_audit import load_catalog
        catalog = load_catalog(voa.MOD_PATH)
        self.assertIn("formation:misc_unifications.txt", catalog["event file"])
        namespaces = {row.split(":")[0] for row in catalog["event file"]}
        self.assertEqual({e.split(".")[0] for e in catalog["event"] if "." in e} - namespaces, set())


if __name__ == "__main__":
    unittest.main()
