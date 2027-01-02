"""Tests for the UI icon pipeline (scripts/image_pipeline/generate_icons.py).

The registry (icon_prompts.py) must name real mod entities, and an accepted
icon must be committed; `wire` must change only the icon line of the entities
it is told about; the DDS writer must produce vanilla's layout (checked
byte-for-byte against invention_icons/mass_communication.dds's header). The
rendering itself needs a GPU and is not tested here.
"""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

MOD_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MOD_ROOT, "scripts", "image_pipeline"))

import generate_icons as gi  # noqa: E402
import icon_prompts as ip  # noqa: E402

try:
    import numpy as np
    from PIL import Image

    import icon_dds
except ImportError:  # CI installs numpy but not Pillow
    icon_dds = None


class RegistryTests(unittest.TestCase):
    def test_a_picked_cutout_serves_as_a_part(self):
        """A mark's part is an entry of a part category or a picked icon of a cutout category (the two petition
        alerts of the organizations are built so); a backed icon, an unpicked one or an unknown one is not."""
        self.assertTrue(ip._part_ok("pa/petition"))                      # cutout, picked
        self.assertTrue(ip._marks_ok(ip.ICONS["pa"]["org_pt_pending"]["marks"]))
        self.assertTrue(ip._marks_ok(ip.ICONS["pa"]["org_pt_due"]["marks"]))
        self.assertFalse(ip._part_ok("pa/org_pt_pending"))               # derived: no pick of its own
        self.assertFalse(ip._part_ok("pa/no_such_icon"))
        self.assertFalse(ip._part_ok("no_such_category/x"))
        backed = next(c for c, s in ip.CATEGORIES.items() if s.get("mode") == "backed" and ip.ICONS.get(c))
        self.assertFalse(ip._part_ok(f"{backed}/{next(iter(ip.ICONS[backed]))}"))

    def test_registry_matches_the_mod(self):
        try:
            report = ip.check()
        except (OSError, Exception) as e:  # git unavailable
            raise unittest.SkipTest(f"git unavailable: {e}")
        self.assertEqual(report["unknown"], [], "keys with no top-level definition in entity_dir")
        self.assertEqual(report["bad_entry"], [], "empty subject, or seed not None/int/'keep'")
        self.assertEqual(report["missing_dds"], [],
                         "accepted icons whose DDS is not committed: run generate_icons.py --stage write")
        self.assertEqual(report["byte_copy"], [],
                         "accepted icons whose DDS is a copy of another entry's: set the seed to None, remove it")

    def test_every_generated_category_names_its_entities(self):
        for cat in ip.ICONS:
            if "gui" in ip.CATEGORIES[cat]:
                continue                                    # GUI-hosted: entries name their placeholder
            self.assertIn("entity_dir", ip.CATEGORIES[cat])
            self.assertIn("field", ip.CATEGORIES[cat])

    def test_check_gui_hosted_parts_and_derived_entries(self):
        gi_ = "gfx/interface/icons/generic_icons"
        saved = ip.ICONS
        try:
            ip.ICONS = {
                "un_part": {"emblem": {"subject": "a laurel", "seed": 0},       # accepted part: no DDS needed
                            "badge": {"subject": "a scroll", "seed": None}},
                "un_disc": {
                    "agency_a": {"subject": "an anchor", "seed": 1, "now": f"{gi_}/x.dds"},
                    "no_now": {"subject": "an anchor", "seed": None},
                    "topic_a": {"from": "un_disc/agency_a", "marks": [{"part": "un_part/badge"}],
                                "now": f"{gi_}/x.dds"},                      # badge unpicked: not yet due
                    "bad_from": {"from": "un_disc/nowhere", "now": f"{gi_}/x.dds"},
                    "from_derived": {"from": "un_disc/topic_a", "now": f"{gi_}/x.dds"},
                    "bad_mark": {"subject": "a sword", "seed": None, "now": f"{gi_}/x.dds",
                                 "marks": [{"icon": f"{gi_}/red_cross.dds", "draw": "star"}]},
                    "part_not_a_part": {"from": "un_disc/agency_a", "now": f"{gi_}/x.dds",
                                        "marks": [{"part": "un_disc/agency_a"}]},
                },
                "un_member": {
                    "member": {"from": "un_part/emblem", "marks": [{"draw": "star", "at": (0.2, 0.2)}],
                               "now": f"{gi_}/x.dds"},                       # due: emblem accepted
                    "bad_tint": {"from": "un_part/emblem", "tint": "sepia", "now": f"{gi_}/x.dds"},
                    "flag_no_size": {"from": "un_part/emblem", "layout": "flag", "now": f"{gi_}/x.dds"},
                    # Drawn outright: due at once, since it depends on nothing.
                    "drawn": {"drawn": True, "marks": [{"draw": "trend", "dir": "up", "count": 3}],
                              "now": f"{gi_}/x.dds"},
                    "drawn_no_marks": {"drawn": True, "now": f"{gi_}/x.dds"},
                    "drawn_from": {"drawn": True, "from": "un_part/emblem", "now": f"{gi_}/x.dds",
                                   "marks": [{"draw": "star"}]},
                    # A vanilla icon may be a drawn entry's mark (a button glyph made of vanilla's
                    # own); a part may not, since it waits on a pick.
                    "drawn_icon_mark": {"drawn": True, "now": f"{gi_}/x.dds",
                                        "marks": [{"icon": f"{gi_}/red_cross.dds"}]},
                    "drawn_part_mark": {"drawn": True, "now": f"{gi_}/x.dds",
                                        "marks": [{"part": "un_part/emblem"}]},
                },
            }
            r = ip.check(tempfile.mkdtemp(), on_disk=set())
        finally:
            ip.ICONS = saved
        self.assertEqual(r["unknown"], [])                                   # no entity files to miss
        self.assertEqual(sorted(r["bad_entry"]), [
            ("un_disc", "bad_from"), ("un_disc", "bad_mark"), ("un_disc", "from_derived"),
            ("un_disc", "no_now"), ("un_disc", "part_not_a_part"),
            ("un_member", "bad_tint"), ("un_member", "drawn_from"), ("un_member", "drawn_no_marks"),
            ("un_member", "drawn_part_mark"), ("un_member", "flag_no_size")])
        self.assertEqual(sorted(r["missing_dds"]), [("un_disc", "agency_a"), ("un_member", "drawn"),
                                                    ("un_member", "drawn_icon_mark"), ("un_member", "member")])
        self.assertEqual(r["states"]["un_disc"]["derived"], 1)

    def test_check_flags_bad_entries(self):
        saved = ip.ICONS
        try:
            ip.ICONS = {"technology": {
                "ok": {"subject": "a brass gear", "seed": None},
                "kept": {"subject": "a brass gear", "seed": ip.KEEP},
                "accepted": {"subject": "a brass gear", "seed": 1},
                "no_subject": {"subject": "", "seed": None},
                "bad_seed": {"subject": "a brass gear", "seed": "1"},
                "nowhere": {"subject": "a brass gear", "seed": None},
                "reuses": {"use": "gfx/interface/icons/invention_icons/radio.dds"},
                "bad_use": {"use": "radio.dds"},
            }}
            d = tempfile.mkdtemp()
            tech_dir = Path(d) / "common" / "technology" / "technologies"
            tech_dir.mkdir(parents=True)
            (tech_dir / "t.txt").write_text(
                "".join(f"{k} = {{\n\tera = era_6\n}}\n"
                        for k in ("ok", "kept", "accepted", "no_subject", "bad_seed", "reuses", "bad_use")),
                encoding="utf-8-sig")
            r = ip.check(d, on_disk=set())
        finally:
            ip.ICONS = saved
        self.assertEqual(r["unknown"], [("technology", "nowhere")])
        self.assertEqual(sorted(r["bad_entry"]), [("technology", "bad_seed"), ("technology", "bad_use"),
                                                  ("technology", "no_subject")])
        self.assertEqual(r["missing_dds"], [("technology", "accepted")])
        self.assertEqual(r["states"]["technology"],
                         {"unreviewed": 2, "accepted": 1, "kept": 1, "reused": 1, "derived": 0})

    def test_check_finds_an_accepted_seed_on_a_copied_dds(self):
        # #2590: Fund Organization's DDS was Financial Subversion's, byte for byte, under an accepted seed
        saved = ip.ICONS
        try:
            ip.ICONS = {"technology": {
                "picked": {"subject": "a lamp", "seed": 1},
                "copy": {"subject": "a quill", "seed": 2},
                "twin_a": {"subject": "a key", "seed": 3},
                "twin_b": {"subject": "a key", "seed": 3},
                "unreviewed": {"subject": "a bell", "seed": None},
                "reuses": {"use": "gfx/interface/icons/x.dds"},
            }}
            d = tempfile.mkdtemp()
            on_disk = set()
            for key, data in (("picked", b"A"), ("copy", b"A"), ("twin_a", b"K"), ("twin_b", b"K"),
                              ("unreviewed", b"K")):
                path = ip.icon_path("technology", key)
                Path(d, path).parent.mkdir(parents=True, exist_ok=True)
                Path(d, path).write_bytes(data)
                on_disk.add(path)
            r = ip.check(d, on_disk=on_disk)
        finally:
            ip.ICONS = saved
        # Both sides of a copy are named: the registry cannot say which was rendered. Same prompt and seed may
        # match (one picture for five seabed basins); a match with an unreviewed entry's file still counts.
        self.assertEqual(sorted(r["byte_copy"]), [("technology", "copy"), ("technology", "picked"),
                                                  ("technology", "twin_a"), ("technology", "twin_b")])

    def test_check_knows_replace_or_create_definitions(self):
        saved = ip.ICONS
        try:
            ip.ICONS = {"building": {k: {"subject": "a mine", "seed": None} for k in
                                     ("building_lithium_mine", "building_iron_mine")}}
            d = tempfile.mkdtemp()
            bdir = Path(d) / "common" / "buildings"
            bdir.mkdir(parents=True)
            (bdir / "b.txt").write_text(
                "REPLACE_OR_CREATE:building_lithium_mine = {\n}\nREPLACE:building_iron_mine = {\n}\n",
                encoding="utf-8-sig")
            r = ip.check(d, on_disk=set())
        finally:
            ip.ICONS = saved
        self.assertEqual(r["unknown"], [("building", "building_iron_mine")])

    def test_only_generated_entries_render(self):
        saved = ip.ICONS
        try:
            ip.ICONS = gi.ICONS = {"technology": {
                "new": {"subject": "a brass gear", "seed": None},
                "chosen": {"subject": "a brass gear", "seed": 1},
                "kept": {"subject": "a brass gear", "seed": ip.KEEP},
                "reuses": {"use": "gfx/interface/icons/invention_icons/radio.dds"},
            }}
            self.assertEqual(sorted(gi.generated("technology", set())), ["chosen", "new"])
            self.assertEqual([k for k, e in ip.ICONS["technology"].items()
                              if "use" not in e and gi.accepted(e)], ["chosen"])
            ip.ICONS = gi.ICONS = {"un_disc": {
                "agency": {"subject": "an anchor", "seed": 0, "now": "gfx/x.dds"},
                "topic": {"from": "un_disc/agency", "now": "gfx/x.dds"},
            }}
            self.assertEqual(list(gi.generated("un_disc", set())), ["agency"])   # derived: never rendered
            self.assertEqual(list(gi.derived("un_disc", set())), ["topic"])
            self.assertFalse(gi.accepted(ip.ICONS["un_disc"]["topic"]))
            self.assertTrue(gi.derived_ready(ip.ICONS["un_disc"]["topic"]))
        finally:
            ip.ICONS = gi.ICONS = saved


    def test_check_flags_a_bad_backdrop(self):
        saved_icons, saved_bd = ip.ICONS, ip.CATEGORIES["journal_entry_space"]["backdrop"]
        d = tempfile.mkdtemp()
        jdir = Path(d) / "common" / "journal_entries"
        jdir.mkdir(parents=True)
        (jdir / "j.txt").write_text("je_a = {\n}\n", encoding="utf-8-sig")

        def flagged(backdrop, seed):
            ip.ICONS = {"journal_entry_space": {"je_a": {"subject": "a silver sphere", "seed": seed}}}
            ip.CATEGORIES["journal_entry_space"]["backdrop"] = backdrop
            return ip.check(d, on_disk={ip.icon_path("journal_entry_space", "je_a")})["bad_backdrop"]

        try:
            ok = dict(seed=None, seeds=4, prompt="a night sky")
            self.assertEqual(flagged(ok, None), [])                          # still under review
            self.assertEqual(flagged(dict(ok, seed=2), 1), [])               # picked, icon accepted
            self.assertEqual(flagged(dict(ok, prompt=""), None), [("journal_entry_space", "_backdrop")])
            self.assertEqual(flagged(dict(ok, seed="2"), None), [("journal_entry_space", "_backdrop")])
            self.assertEqual(flagged(ok, 1), [("journal_entry_space", "_backdrop")])  # icon over an unpicked backdrop
        finally:
            ip.ICONS = saved_icons
            ip.CATEGORIES["journal_entry_space"]["backdrop"] = saved_bd

    def test_journal_categories_cover_every_mod_entry_but_the_nuclear_one(self):
        """Every mod-defined journal entry is in the registry, except the nuclear one (own art).
        The World Climate
        entry (je_world_climate.txt, #1448) shares Global Warming's icon, as the same climate seen from the world.
        The Private Actors' law pledges (je_te_pa_pledges.txt) use vanilla's promise icon, event_scales.dds.
        The borrowed icons of the systems switched off, the map room and frontier AI have subjects waiting (seed None).
        The culture merge entries (te_culture_merges_generated.txt, one per merge) share one picture, the
        journal_entry_shared entry the generator points them all at (#1508): checked here by its path, since the
        registry does not wire a generated file.
        REPLACE:-ed vanilla entries do not match the pattern, and the registry cannot wire them."""
        import re
        defined = set()
        for path in Path(MOD_ROOT, "common", "journal_entries").glob("*.txt"):
            defined |= set(re.findall(r"^([A-Za-z0-9_]+)\s*=\s*\{", path.read_text(encoding="utf-8-sig"), re.M))
        registered = set(ip.ICONS["journal_entry"]) | set(ip.ICONS["journal_entry_space"])
        sys.path.insert(0, str(Path(MOD_ROOT, "scripts", "generators")))
        import culture_merges_config as cfg
        merges = {"je_te_cm_%s" % m.key for m in cfg.MERGES}  # exactly the roster's, not whatever carries the prefix
        self.assertEqual({name for name in defined if name.startswith("je_te_cm_")}, merges)
        import gen_culture_merges as gcm
        from private_actors_config import PLEDGE_JE_SLOTS
        self.assertEqual(gcm.JE_ICON, ip.icon_path("journal_entry_shared", "je_te_culture_merge"))
        self.assertIn("je_te_culture_merge", ip.ICONS["journal_entry_shared"])
        generated = Path(MOD_ROOT, "common", "journal_entries", "te_culture_merges_generated.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(len(re.findall(r'^\ticon = "%s"$' % re.escape(gcm.JE_ICON), generated, re.M)), len(merges))
        # The Private Actors' law pledges use vanilla's promise icon (event_scales.dds), as vanilla's petitions do.
        self.assertEqual(defined - registered - merges,
                         {"je_nuclear_program", "je_world_climate"}
                         | {"je_te_pa_pledge_%d" % n for n in range(1, PLEDGE_JE_SLOTS + 1)})
        self.assertEqual(registered - defined, set())


class OrganizationEmblemTests(unittest.TestCase):
    """The organizations' emblems (docs/systems/organizations_gui_icons.md): one folder, a disc color a purpose."""

    def test_keys_are_unique_across_the_shared_folder_and_discs_differ(self):
        cats = [c for c, s in ip.CATEGORIES.items() if s["folder"] == "organization_icons"]
        keys = [k for c in cats for k in ip.ICONS[c]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue(all(k.startswith(c.removeprefix("org_") + "_") for c in cats for k in ip.ICONS[c]))
        discs = {ip.CATEGORIES[c]["backdrop"]["drawn"]["centre"] for c in cats}
        self.assertEqual(len(discs), len(cats))


class WriteDecisionTests(unittest.TestCase):
    def test_changed_pick_is_rewritten_unknown_history_is_trusted(self):
        want = [1, "prompt b"]
        self.assertTrue(gi.needs_write(False, None, want))            # no DDS yet
        self.assertFalse(gi.needs_write(True, None, want))            # no record: trust it
        self.assertFalse(gi.needs_write(True, [1, "prompt b"], want))  # same pick
        self.assertTrue(gi.needs_write(True, [0, "prompt b"], want))   # seed changed
        self.assertTrue(gi.needs_write(True, [1, "prompt a"], want))   # subject changed


class LensCopyTests(unittest.TestCase):
    def test_shown_actions_get_a_byte_copy_hidden_ones_do_not(self):
        root = Path(tempfile.mkdtemp())
        d = root / "common" / "diplomatic_actions"
        d.mkdir(parents=True)
        (d / "a.txt").write_bytes(b"\xef\xbb\xbf" + (
            "shown = {\n\tgroups = { general }\n}\n"
            "hidden = {\n\tshow_in_lens = no # comment\n\tpact = { show_in_lens = no }\n}\n"
            "asks = {\n\trequires_approval = yes\n\tshow_in_lens = no\n}\n"
            "nested_only = {\n\tpact = {\n\t\tshow_in_lens = no\n\t}\n}\n").encode("utf-8"))
        icons = root / "gfx" / "interface" / "icons" / "diplomatic_action_icons"
        icons.mkdir(parents=True)
        for k in ("shown", "hidden", "nested_only"):
            (icons / f"{k}.dds").write_bytes(f"DDS {k}".encode())
        lens = root / "gfx" / "interface" / "icons" / "lens_toolbar_icons"
        lens.mkdir(parents=True)
        (lens / "shown.dds").write_bytes(b"placeholder")
        saved = ip.ICONS
        try:
            ip.ICONS = gi.ICONS = {"diplomatic_action": {
                k: {"subject": "x", "seed": 0} for k in ("shown", "hidden", "nested_only")}}
            self.assertEqual(gi.hidden_from_lens("diplomatic_action", root), {"hidden"})
            self.assertEqual(sorted(gi.sync_lens_copies("diplomatic_action", set(), root)),
                             ["nested_only", "shown"])
            self.assertEqual((lens / "shown.dds").read_bytes(), b"DDS shown")
            self.assertFalse((lens / "hidden.dds").exists())
            self.assertEqual(gi.sync_lens_copies("diplomatic_action", set(), root), [])
        finally:
            ip.ICONS = gi.ICONS = saved


FIXTURE = (
    "# techs\n"
    "alpha = {\n"
    "\tera = era_6\n"
    '\ttexture = "gfx/interface/icons/invention_icons/mass_communication.dds" # kept comment\n'
    "\tmodifier = {\n"
    '\t\ttexture = "not/the/icon.dds"\n'
    "\t}\n"
    "}\n"
    "beta = {\n"
    '\ttexture = "gfx/interface/icons/invention_icons/mass_communication.dds" # Placeholder Icon\n'
    "}\n"
    "gamma = { # braces in a comment { }\n"
    '\tdesc = "a { brace in a string"\n'
    '\ttexture = "gfx/interface/icons/invention_icons/radio.dds"\n'
    "}\n"
)


class RewriteTests(unittest.TestCase):
    def _file(self, text: str = FIXTURE) -> Path:
        p = Path(tempfile.mkdtemp()) / "techs.txt"
        p.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
        return p

    def test_only_the_named_icon_line_changes(self):
        p = self._file()
        changed = gi.rewrite_icon_refs(p, "texture", {"alpha": "gfx/new/alpha.dds",
                                                      "gamma": "gfx/new/gamma.dds"})
        self.assertEqual(changed, ["alpha", "gamma"])
        raw = p.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        # alpha's depth-1 line keeps its comment; its nested texture, beta and
        # everything else stay as they were.
        expected = (FIXTURE
                    .replace('\ttexture = "gfx/interface/icons/invention_icons/mass_communication.dds"'
                             ' # kept comment\n', '\ttexture = "gfx/new/alpha.dds" # kept comment\n')
                    .replace('"gfx/interface/icons/invention_icons/radio.dds"', '"gfx/new/gamma.dds"'))
        self.assertEqual(raw[3:].decode("utf-8"), expected)

    def test_placeholder_comment_is_dropped(self):
        p = self._file()
        gi.rewrite_icon_refs(p, "texture", {"beta": "gfx/new/beta.dds"})
        self.assertIn(b'beta = {\n\ttexture = "gfx/new/beta.dds"\n}', p.read_bytes())

    def test_missing_icon_line_is_inserted_first_in_the_block(self):
        text = ("acted = {\n\tgroups = { general }\n\tpact = {\n\t\ttexture = \"not/this.dds\"\n\t}\n}\n"
                "other = {\n\tgroups = { general }\n}\n")
        p = self._file(text)
        self.assertEqual(gi.rewrite_icon_refs(p, "texture", {"acted": "gfx/a.dds"}), ["acted"])
        self.assertEqual(p.read_bytes()[3:].decode("utf-8"),
                         text.replace("acted = {\n", 'acted = {\n\ttexture = "gfx/a.dds"\n'))
        self.assertEqual(gi.rewrite_icon_refs(p, "texture", {"acted": "gfx/a.dds"}), [])

    def test_replace_or_create_is_matched_by_its_bare_key(self):
        # Mod-added buildings are often REPLACE_OR_CREATE:; REPLACE: and INJECT:
        # change a vanilla entity, whose own art stays.
        text = ('REPLACE_OR_CREATE:building_lithium_mine = {\n\ticon = "gfx/old/gold_mine.dds"\n}\n'
                'REPLACE:building_iron_mine = {\n\ticon = "gfx/old/iron_mine.dds"\n}\n'
                'INJECT:building_gold_mine = {\n\ticon = "gfx/old/gold_mine.dds"\n}\n')
        p = self._file(text)
        targets = {k: f"gfx/new/{k}.dds" for k in
                   ("building_lithium_mine", "building_iron_mine", "building_gold_mine")}
        self.assertEqual(gi.rewrite_icon_refs(p, "icon", targets), ["building_lithium_mine"])
        self.assertEqual(p.read_bytes()[3:].decode("utf-8"),
                         text.replace("gfx/old/gold_mine.dds", "gfx/new/building_lithium_mine.dds", 1))

    def test_rewrite_is_idempotent(self):
        p = self._file()
        gi.rewrite_icon_refs(p, "texture", {"beta": "gfx/new/beta.dds"})
        after = p.read_bytes()
        self.assertEqual(gi.rewrite_icon_refs(p, "texture", {"beta": "gfx/new/beta.dds"}), [])
        self.assertEqual(p.read_bytes(), after)

    def test_dry_run_writes_nothing(self):
        p = self._file()
        before = p.read_bytes()
        self.assertEqual(gi.rewrite_icon_refs(p, "texture", {"beta": "x.dds"}, dry_run=True), ["beta"])
        self.assertEqual(p.read_bytes(), before)

    def test_current_icons_reads_depth_one_only(self):
        root = Path(tempfile.mkdtemp())
        d = root / "common" / "technology" / "technologies"
        d.mkdir(parents=True)
        (d / "t.txt").write_bytes(b"\xef\xbb\xbf" + FIXTURE.encode("utf-8"))
        self.assertEqual(gi.current_icons("technology", root), {
            "alpha": "gfx/interface/icons/invention_icons/mass_communication.dds",
            "beta": "gfx/interface/icons/invention_icons/mass_communication.dds",
            "gamma": "gfx/interface/icons/invention_icons/radio.dds",
        })


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class DdsWriterTests(unittest.TestCase):
    def test_header_matches_vanilla_invention_icon(self):
        # mass_communication.dds's header with its NVTT signature (reserved
        # words 9 and 10) zeroed.
        vanilla = struct.pack(
            "<4s7I11I2I4s5I4I I",
            b"DDS ", 124, 0x2100F, 256, 256, 1024, 0, 9, *([0] * 11),
            32, 0x41, b"\0\0\0\0", 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000,
            0x401008, 0, 0, 0, 0)
        self.assertEqual(icon_dds.header(256, 256, 9), vanilla)

    def test_file_layout_and_round_trip(self):
        rng = np.random.default_rng(0)
        src = Image.fromarray(rng.integers(0, 256, (100, 100, 4), dtype=np.uint8), "RGBA")
        p = Path(tempfile.mkdtemp()) / "x.dds"
        icon_dds.write_dds(src, p)
        data = p.read_bytes()
        sizes = icon_dds.mip_sizes(100, 100)
        self.assertEqual(len(sizes), 7)  # vanilla's 100² icons carry 7 levels
        self.assertEqual(len(data), 128 + sum(w * h * 4 for w, h in sizes))
        back = Image.open(p)
        back.load()
        self.assertEqual(np.asarray(back.convert("RGBA")).tolist(), np.asarray(src).tolist())

    def test_mip_counts_match_vanilla_folders(self):
        self.assertEqual([len(icon_dds.mip_sizes(n, n)) for n in (256, 220, 208, 158, 100)],
                         [9, 8, 8, 8, 7])


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class EmbossGradientTests(unittest.TestCase):
    """`color_bottom` shades the emboss from `color` at the shape's top to it at its bottom."""

    def setUp(self):
        try:
            import scipy  # noqa: F401  (gen_pm_icons' outline)
        except ImportError:
            self.skipTest("scipy is not installed")
        import icon_render
        self.embossed = icon_render.embossed
        raw = np.full((256, 256, 3), 255, np.uint8)
        raw[40:216, 70:186] = 0  # a black upright bar on white
        self.raw = Image.fromarray(raw)
        self.spec = {"fill": 0.86, "color": (200, 120, 80)}

    def test_one_colour_is_unchanged(self):
        plain = np.asarray(self.embossed(self.raw, self.spec, 64))
        same = np.asarray(self.embossed(self.raw, dict(self.spec, color_bottom=self.spec["color"]), 64))
        self.assertLessEqual(np.abs(plain.astype(int) - same).max(), 1)

    def test_top_takes_color_bottom_takes_color_bottom(self):
        a = np.asarray(self.embossed(self.raw, dict(self.spec, color=(200, 200, 200), color_bottom=(200, 50, 50)), 64))
        rows = np.nonzero((a[..., 3] > 200).any(axis=1))[0]
        cols = slice(28, 36)  # the middle of the bar, clear of the bevel
        top, bottom = a[rows[0] + 6, cols, :3].mean(0), a[rows[-1] - 6, cols, :3].mean(0)
        self.assertGreater(top[1] / top[0], 0.8)     # grey at the top
        self.assertLess(bottom[1] / bottom[0], 0.4)  # red at the bottom
        self.assertTrue((a[..., 3] == np.asarray(self.embossed(self.raw, self.spec, 64))[..., 3]).all())

    def test_outline_rims_the_shape_in_dark_and_keeps_its_middle(self):
        plain = np.asarray(self.embossed(self.raw, self.spec, 64))
        rim = np.asarray(self.embossed(self.raw, dict(self.spec, outline=3), 64))
        grown = (rim[..., 3] > 200) & (plain[..., 3] < 20)
        self.assertGreater(grown.sum(), 0)
        self.assertLess(rim[grown][:, :3].max(), 40, "the rim is dark")
        self.assertLessEqual(np.abs(rim[32, 32].astype(int) - plain[32, 32]).max(), 1)


class EntrySpecTests(unittest.TestCase):
    """An entry's own compose settings override its category's."""

    def test_an_entrys_own_colours_reach_the_emboss(self):
        import generate_icons as g
        cat = next(c for c, s in g.CATEGORIES.items() if s["mode"] == "emboss")
        spec = g.entry_spec(cat, {"subject": "x", "seed": None, "color": (1, 2, 3), "color_bottom": (4, 5, 6)})
        self.assertEqual((spec["color"], spec["color_bottom"]), ((1, 2, 3), (4, 5, 6)))
        self.assertEqual(spec["mode"], "emboss")


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class SpreadGradeAndRecolorTests(unittest.TestCase):
    """`grade_spread` moves two percentiles; `recolor_card`/`recolor_rgb` turn a card's hue."""

    NO_DISC = ((-1000, -1000, -1000),)  # every opaque pixel counts as object

    def setUp(self):
        import icon_render
        self.r = icon_render

    def _hsv_image(self, h, s, v):
        hsv = np.stack(np.broadcast_arrays(h, s, v), axis=-1) * 255
        im = Image.fromarray(np.clip(hsv + 0.5, 0, 255).astype(np.uint8), "HSV").convert("RGBA")
        return im

    def _pct(self, im, ch):
        hsv = np.asarray(im.convert("RGB").convert("HSV"), dtype=np.float32) / 255
        return np.percentile(hsv[..., ch], (50, 90))

    def test_moves_both_percentiles_and_keeps_order(self):
        v = np.linspace(0.9, 1.0, 64 * 64).reshape(64, 64)  # bright and flat
        im = self._hsv_image(30 / 360, 0.5, v)
        out = self.r.grade_spread(im, {2: np.array([0.6, 0.8])}, self.NO_DISC, strength=1.0)
        np.testing.assert_allclose(self._pct(out, 2), [0.6, 0.8], atol=0.03)
        before = np.asarray(im.convert("RGB").convert("HSV"))[..., 2].ravel()
        after = np.asarray(out.convert("RGB").convert("HSV"))[..., 2].ravel()
        self.assertTrue((np.diff(after[np.argsort(before, kind="stable")].astype(int)) >= 0).all())
        self.assertTrue((np.asarray(out)[..., 3] == 255).all())

    def test_saturation_gain_is_capped(self):
        s = np.linspace(0.01, 0.04, 64 * 64).reshape(64, 64)  # near grey
        im = self._hsv_image(200 / 360, s, 0.6)
        out = self.r.grade_spread(im, {1: np.array([0.4, 0.6])}, self.NO_DISC, strength=1.0, max_gain=1.6)
        self.assertLess(self._pct(out, 1)[0], self._pct(im, 1)[0] * 1.6 + 0.01)

    def test_recolor_turns_hue_and_keeps_value(self):
        pink = (184, 129, 128)
        gold = self.r.recolor_rgb(pink, 45, 1.0)
        import colorsys
        h0, s0, v0 = colorsys.rgb_to_hsv(*(c / 255 for c in pink))
        h1, s1, v1 = colorsys.rgb_to_hsv(*(c / 255 for c in gold))
        self.assertAlmostEqual((h1 - h0) % 1, 45 / 360, places=3)
        self.assertAlmostEqual(v1, v0, places=3)
        card = np.zeros((8, 8, 4), np.float32)
        card[..., :3] = pink
        card[..., 3] = 200
        turned = self.r.recolor_card(card, 45, 1.0)
        self.assertLess(np.abs(turned[0, 0, :3] - gold).max(), 4)  # PIL's 8-bit hue
        self.assertTrue((turned[..., 3] == 200).all())


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class StripTests(unittest.TestCase):
    """compose_strip centres the scene on a 3500x220 strip; icon_path honours `root`."""

    def setUp(self):
        try:
            import scipy  # noqa: F401  (the sides' blur)
        except ImportError:
            self.skipTest("scipy is not installed")
        import icon_render
        self.r = icon_render

    def test_scene_sits_sharp_in_the_middle(self):
        rng = np.random.default_rng(0)
        raw = Image.fromarray(rng.integers(40, 200, (448, 1792, 3), dtype=np.uint8))
        target = {1: np.array([0.4, 0.6]), 2: np.array([0.5, 0.7])}
        strip = np.asarray(self.r.compose_strip(raw, {"size": (3500, 220)}, target)).astype(float)
        self.assertEqual(strip.shape, (220, 3500, 4))
        self.assertTrue((strip[..., 3] == 255).all())
        detail = np.abs(np.diff(strip[..., :3].mean(-1), axis=1)).mean(0)  # horizontal texture per column
        x0 = self.r.STRIP_CENTRE - 440
        self.assertGreater(detail[x0 + 100:x0 + 780].mean(), 5 * detail[:600].mean())  # sides blurred
        self.assertLess(strip[:, :300, :3].mean(), strip[:, x0:x0 + 880, :3].mean())  # and dimmed

    def test_icon_path_takes_the_category_root(self):
        self.assertEqual(ip.icon_path("institution_strip", "institution_ministry_of_war"),
                         "gfx/interface/illustrations/institutions/institution_ministry_of_war.dds")
        self.assertEqual(ip.icon_path("institution", "institution_ministry_of_war"),
                         "gfx/interface/icons/institution_icons/institution_ministry_of_war.dds")


class BannerTests(unittest.TestCase):
    """compose_banner fits a wide render to the banner's own size; the category is written where the GUI reads it."""

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_the_render_covers_the_banner_and_is_cropped_about_its_centre(self):
        import icon_render
        self.r = icon_render
        spec = ip.CATEGORIES["space_banner"]
        w, h = spec["gen_size"]
        raw = np.zeros((h, w, 3), dtype=np.uint8)
        raw[:, :, 0] = np.linspace(0, 255, w).astype(np.uint8)[None, :]    # red runs left to right
        raw[h // 2 - 8:h // 2 + 8, :, 1] = 255                            # a green band across the middle
        out = np.asarray(self.r.compose_banner(Image.fromarray(raw), spec))
        self.assertEqual(out.shape, (spec["size"][1], spec["size"][0], 4))
        self.assertTrue((out[..., 3] == 255).all())
        self.assertLess(out[:, :8, 0].mean(), 8)                           # the full width is kept
        self.assertGreater(out[:, -8:, 0].mean(), 247)
        rows = np.where(out[:, out.shape[1] // 2, 1] > 128)[0]
        self.assertAlmostEqual(rows.mean(), (spec["size"][1] - 1) / 2, delta=1)   # the middle stays in the middle

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_a_mask_gives_the_banner_vanilla_s_fade(self):
        import icon_render
        spec = ip.CATEGORIES["mobilization_group"]
        W, H = spec["size"]
        mask = np.zeros((H, W, 4), dtype=np.uint8)
        mask[:, W // 2:, 3] = 255                                          # clear left, opaque right
        path = Path(tempfile.mkdtemp()) / "mask.png"
        Image.fromarray(mask, "RGBA").save(path)
        gw, gh = spec["gen_size"]
        out = np.asarray(icon_render.compose_banner(Image.new("RGB", (gw, gh), (200, 100, 50)),
                                                    dict(spec, mask=str(path), alpha=1.0)))   # the mask alone
        self.assertEqual(out.shape, (H, W, 4))
        self.assertTrue((out[:, :W // 2 - 2, 3] == 0).all())               # the left fades out
        self.assertTrue((out[:, W // 2 + 2:, 3] == 255).all())
        self.assertEqual(tuple(out[H // 2, W - 5, :3]), (200, 100, 50))      # the picture itself is untouched

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_a_banner_s_alpha_scales_its_opacity_and_keeps_its_fade(self):
        import icon_render
        spec = ip.CATEGORIES["mobilization_group"]
        W, H = spec["size"]
        mask = np.zeros((H, W, 4), dtype=np.uint8)
        mask[:, W // 2:, 3] = 255                                          # clear left, opaque right
        path = Path(tempfile.mkdtemp()) / "mask.png"
        Image.fromarray(mask, "RGBA").save(path)
        raw = Image.new("RGB", spec["gen_size"], (200, 100, 50))
        plain = dict(spec, mask=str(path))
        plain.pop("alpha", None)
        faded = np.asarray(icon_render.compose_banner(raw, dict(plain, alpha=0.4)))
        self.assertTrue((faded[:, :W // 2 - 2, 3] == 0).all())             # the fade's clear part stays clear
        self.assertTrue((faded[:, W // 2 + 2:, 3] == 102).all())           # 0.4 of the opaque part
        self.assertEqual(tuple(faded[H // 2, W - 5, :3]), (200, 100, 50))  # the colour is untouched
        same = np.asarray(icon_render.compose_banner(raw, plain))
        self.assertTrue((same[:, W // 2 + 2:, 3] == 255).all())            # no alpha, no change

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_the_training_background_is_drawn_at_the_specs_alpha(self):
        """The raw render is not in the repo, so the committed DDS had its alpha scaled in place (2026-11-26);
        this holds the file to the spec's `alpha`, so a re-render and the file agree."""
        spec = ip.CATEGORIES["mobilization_group"]
        path = Path(MOD_ROOT, ip.icon_path("mobilization_group", "training"))
        if not path.is_file():
            self.skipTest("gfx/ is not checked out")
        alpha = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
        self.assertAlmostEqual(alpha.max() / 255, spec["alpha"], delta=0.01)

    def test_the_mobilization_groups_shape(self):
        spec = ip.CATEGORIES["mobilization_group"]
        (w, h), (gw, gh) = spec["size"], spec["gen_size"]
        self.assertEqual((w, h), (780, 224))                # 1.15's required background size
        self.assertEqual((gw % 16, gh % 16), (0, 0))
        self.assertLess(abs(gw / gh - w / h), 0.1)
        self.assertEqual(ip.icon_path("mobilization_group", "training"),
                         "gfx/interface/illustrations/mobilization_options/training.dds")

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_the_paint_filter_flattens_texture_and_keeps_edges(self):
        import icon_render
        rng = np.random.default_rng(0)
        a = np.zeros((40, 40, 3), dtype=np.uint8)
        a[:, 20:] = 200                                                    # a hard edge down the middle
        noisy = np.clip(a.astype(int) + rng.integers(-30, 31, a.shape), 0, 255).astype(np.uint8)
        out = np.asarray(icon_render.kuwahara(Image.fromarray(noisy), 4)).astype(int)
        self.assertEqual(out.shape, noisy.shape)
        self.assertLess(out[5:35, 5:15].std(), noisy[5:35, 5:15].std() / 2)   # dabs of flat colour
        self.assertLess(out[5:35, 5:18].mean(), 40)                        # the dark side stays dark
        self.assertGreater(out[5:35, 22:35].mean(), 160)                   # up to the edge, not blurred over it
        flat = Image.new("RGB", (12, 12), (90, 120, 30))
        self.assertTrue((np.asarray(icon_render.kuwahara(flat, 3)) == (90, 120, 30)).all())

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_a_painted_banner_keeps_its_size(self):
        import icon_render
        spec = ip.CATEGORIES["je_group"]
        self.assertEqual(spec["paint"], 4)
        out = icon_render.compose_banner(Image.new("RGB", spec["gen_size"], (120, 80, 40)),
                                         {"size": spec["size"], "paint": spec["paint"]})
        self.assertEqual(out.size, spec["size"])

    def test_the_journal_sections_shape(self):
        spec = ip.CATEGORIES["je_group"]
        (w, h), (gw, gh) = spec["size"], spec["gen_size"]
        self.assertEqual((w, h), (1108, 200))               # 1.15's required illustration size
        self.assertEqual((w % 4, h % 4), (0, 0))            # block compression
        self.assertEqual((gw % 16, gh % 16), (0, 0))
        self.assertLess(abs(gw / gh - w / h), 0.1)
        self.assertEqual(ip.icon_path("je_group", "je_group_te_systems"),
                         "gfx/interface/illustrations/journal/je_group_te_systems.dds")

    def test_a_pop_type_s_small_copy_sits_beside_its_icon(self):
        self.assertEqual(ip.small_path("pop_type", "spacers"), "gfx/interface/icons/pops_icons/spacers_15.dds")
        saved = ip.ICONS
        try:
            ip.ICONS = {"pop_type": {"spacers": {"subject": "a helmet", "seed": 0}}}
            both = {ip.icon_path("pop_type", "spacers"), ip.small_path("pop_type", "spacers")}
            root = tempfile.mkdtemp()
            os.makedirs(os.path.join(root, "common", "pop_types"))
            with open(os.path.join(root, "common", "pop_types", "x.txt"), "w") as f:
                f.write("spacers = {\n}\n")
            self.assertEqual(ip.check(root, on_disk=both)["missing_dds"], [])
            self.assertEqual(ip.check(root, on_disk={ip.icon_path("pop_type", "spacers")})["missing_dds"],
                             [("pop_type", "spacers")])                     # the small copy is due too
        finally:
            ip.ICONS = saved

    def test_the_shape_is_the_render_s_and_block_compression_s(self):
        spec = ip.CATEGORIES["space_banner"]
        (w, h), (gw, gh) = spec["size"], spec["gen_size"]
        self.assertEqual((w % 4, h % 4), (0, 0))            # BC7 works in 4 x 4 blocks
        self.assertEqual((gw % 16, gh % 16), (0, 0))        # FLUX renders in 16 px patches
        self.assertLess(abs(gw / gh - w / h), 0.1)          # so the crop takes a few rows at most
        self.assertEqual(ip.icon_path("space_banner", "fleet_banner_chemical"),
                         "gfx/interface/illustrations/space_race/fleet_banner_chemical.dds")


class BackdropPlumbingTests(unittest.TestCase):
    """The backed category's shared backdrop: which jobs render, where finals go, when writing is refused."""

    def setUp(self):
        self.cat = "journal_entry_space"
        self.spec = ip.CATEGORIES[self.cat]
        self.saved_seed = self.spec["backdrop"]["seed"]

    def tearDown(self):
        self.spec["backdrop"]["seed"] = self.saved_seed

    def test_backdrop_seed_and_final_dir_follow_the_pick(self):
        work = Path("/w")
        self.spec["backdrop"]["seed"] = None
        self.assertEqual(gi.backdrop_seed(self.cat), 0)               # candidates go over s0 in review
        self.assertEqual(gi.final_dir(self.cat, work), work / "final" / f"{self.cat}_bd0")
        self.spec["backdrop"]["seed"] = 3
        self.assertEqual(gi.final_dir(self.cat, work), work / "final" / f"{self.cat}_bd3")
        self.assertEqual(gi.final_dir("technology", work), work / "final")  # no backdrop, no subfolder

    def test_write_is_refused_until_the_backdrop_is_picked(self):
        saved = ip.ICONS
        try:
            ip.ICONS = gi.ICONS = {self.cat: {"je_x": {"subject": "a silver sphere", "seed": 0}}}
            self.spec["backdrop"]["seed"] = None
            with self.assertRaisesRegex(SystemExit, "pick the backdrop"):
                gi.stage_write(self.cat, set(), Path(tempfile.mkdtemp()))
        finally:
            ip.ICONS = gi.ICONS = saved

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_render_jobs_include_the_backdrop_only_when_asked_for(self):
        import icon_render
        saved, saved_embed, saved_render = ip.ICONS, icon_render.embed, icon_render.render
        jobs_seen = []
        try:
            ip.ICONS = gi.ICONS = {self.cat: {"je_a": {"subject": "a silver sphere", "seed": None},
                                              "je_b": {"subject": "a gold lander", "seed": None}}}
            icon_render.embed = lambda prompts, emb_dir: None
            icon_render.render = lambda jobs, *a, **k: jobs_seen.append(list(jobs))

            def names(only):
                jobs_seen.clear()
                gi.stage_render(self.cat, only, Path("/w"), 2, "sequential")
                return [(n.split("__", 1)[1], s) for n, _, s in jobs_seen[0]]

            self.spec["backdrop"]["seed"] = None
            everything = names(set())
            self.assertEqual([j for j in everything if j[0] == gi.BACKDROP],
                             [(gi.BACKDROP, s) for s in range(self.spec["backdrop"]["seeds"])])
            self.assertEqual(len([j for j in everything if j[0] != gi.BACKDROP]), 4)  # 2 subjects x 2 seeds
            self.assertEqual({j[0] for j in names({"je_a"})}, {"je_a"})               # not for a subject rerun
            self.assertEqual({j[0] for j in names({gi.BACKDROP})}, {gi.BACKDROP})     # alone, picked first
            self.spec["backdrop"]["seed"] = 2
            self.assertEqual(names({gi.BACKDROP}), [(gi.BACKDROP, 2)])               # picked: its seed only
        finally:
            ip.ICONS = gi.ICONS = saved
            icon_render.embed, icon_render.render = saved_embed, saved_render


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class BackedComposeTests(unittest.TestCase):
    """compose_backdrop makes a soft-edged, vignetted disc; compose_backed lays a subject over it."""

    SIZE = 150

    def setUp(self):
        import icon_render
        self.r = icon_render
        self.spec = dict(size=self.SIZE, fill=0.5, disc_fill=0.86)
        self.flat = Image.new("RGB", (256, 256), (60, 80, 140))

    def test_backdrop_is_a_disc_inside_the_frames_ring(self):
        disc = np.asarray(self.r.compose_backdrop(self.flat, self.spec)).astype(float)
        c = self.SIZE // 2
        self.assertEqual(disc[c, c, 3], 255)
        self.assertEqual(disc[0, 0, 3], 0)                            # corners stay clear of the round frame
        edge = int(c + self.SIZE * 0.86 / 2)
        self.assertGreater(disc[c, edge - 3, 3], 200)
        self.assertLess(disc[c, min(edge + 3, self.SIZE - 1), 3], 40)

    def test_vignette_darkens_the_rim_only(self):
        disc = np.asarray(self.r.compose_backdrop(self.flat, dict(self.spec, rim=0))).astype(float)
        c = self.SIZE // 2
        centre = disc[c, c, :3].sum()
        self.assertAlmostEqual(disc[c, c + 20, :3].sum(), centre, delta=2)   # inside 0.55 of the radius
        self.assertLess(disc[c, c + 60, :3].sum(), centre * 0.85)

    def test_subject_sits_over_the_disc_and_the_disc_survives_around_it(self):
        raw = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        raw.paste((200, 30, 30, 255), (16, 16, 48, 48))
        saved = self.r.cut_out
        self.r.cut_out = lambda im: im                                  # rembg is a GPU-venv dependency
        try:
            disc = self.r.compose_backdrop(self.flat, self.spec)
            icon = self.r.compose_backed(raw, self.spec, (0.45, 0.57), disc)
        finally:
            self.r.cut_out = saved
        a, b = np.asarray(icon).astype(int), np.asarray(disc).astype(int)
        c = self.SIZE // 2
        self.assertEqual(icon.size, (self.SIZE, self.SIZE))
        self.assertGreater(a[c, c, 0], a[c, c, 2] + 60)                 # the red subject is on top
        self.assertTrue((a[..., 3] == b[..., 3]).all())                # the disc's outline is unchanged
        far = (c, int(self.SIZE * 0.2))
        self.assertTrue((a[far] == b[far]).all())                       # away from the subject: bare disc

    def test_subject_tint_recasts_the_subject_and_leaves_the_disc(self):
        """The organizations' gold-relief look: the same render, its subject in one metal."""
        from PIL import Image
        disc = Image.new("RGBA", (150, 150), (40, 60, 120, 255))
        green = Image.new("RGBA", (64, 64), (40, 160, 60, 255))
        spec = {"size": 150, "fill": 0.5, "mode": "backed"}
        saved = self.r.cut
        self.r.cut = lambda raw, spec: raw
        try:
            plain = self.r.compose_backed(green, spec, (0.45, 0.57), disc).getpixel((75, 75))
            gold = self.r.compose_backed(green, dict(spec, subject_tint="gold"), (0.45, 0.57), disc)
        finally:
            self.r.cut = saved
        self.assertGreater(plain[1], plain[0])
        r, _g, b, _a = gold.getpixel((75, 75))
        self.assertGreater(r, b + 30)
        self.assertEqual(gold.getpixel((5, 5)), (40, 60, 120, 255))

    def test_backed_needs_its_backdrop(self):
        composer = self.r.Composer()
        composer._target["journal_entry_space"] = (0.45, 0.57)          # skip reading vanilla's icons
        with self.assertRaises(ValueError):
            composer.compose(Image.new("RGB", (8, 8)), "journal_entry_space", ip.CATEGORIES["journal_entry_space"])


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class DerivedIconTests(unittest.TestCase):
    """The UN's derived icons: a drawn disc, tints, marks over an icon, the flag layout, and writing them."""

    def setUp(self):
        import icon_render
        self.r = icon_render

    def test_drawn_disc_is_blue_enamel_under_a_gold_rim(self):
        drawn = ip.CATEGORIES["un_disc"]["backdrop"]["drawn"]
        disc = np.asarray(self.r.draw_disc(150, drawn)).astype(int)
        self.assertEqual(disc[0, 0, 3], 0)                                    # round, not square
        self.assertEqual(disc[75, 75, 3], 255)
        r, g, b = disc[75, 75, :3]
        self.assertGreater(b, r + 40)                                         # enamel: blue
        r, g, b = disc[8, 75, :3]                                             # top of the rim
        self.assertGreater(r, b + 40)                                         # rim: gold

    def test_tints(self):
        im = Image.new("RGBA", (8, 8), (200, 40, 40, 255))
        grey = np.asarray(self.r.tint(im, "grey")).astype(int)
        self.assertLess(np.ptp(grey[0, 0, :3]), 20)                           # colour gone
        self.assertEqual(grey[0, 0, 3], 255)
        self.assertLess(np.asarray(self.r.tint(im, "faint"))[0, 0, 3], 128)   # faded as well
        self.assertIs(self.r.tint(im, None), im)
        with self.assertRaises(ValueError):
            self.r.tint(im, "sepia")

    def test_marks_land_where_they_are_placed(self):
        base = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
        green = Image.new("RGBA", (40, 40), (20, 200, 20, 255))
        out = np.asarray(self.r.apply_marks(base, [{"icon": "x"}, {"draw": "star", "at": (0.24, 0.24), "scale": 0.4}],
                                            lambda m: green)).astype(int)
        self.assertGreater(out[108, 108, 1], 150)                             # default: lower right
        self.assertEqual(out[140, 20, 3], 0)                                  # lower left untouched
        self.assertGreater(out[36, 36, 0], 150)                               # the star, gold, top left
        self.assertEqual(np.asarray(base)[108, 108, 3], 0)                    # the input is not changed

    def test_solid_fills_the_holes_the_cut_out_left_inside_an_object(self):
        # A ring the cut-out left hollow: `solid` fills its middle from the raw render.
        try:
            import scipy  # noqa: F401  (icon_render.cut's binary_fill_holes)
        except ImportError:
            self.skipTest("scipy is not installed")
        raw = Image.new("RGB", (60, 60), (120, 80, 40))
        ring = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
        ring.paste((120, 80, 40, 255), (10, 10, 50, 50))
        ring.paste((0, 0, 0, 0), (20, 20, 40, 40))
        saved = self.r.cut_out
        self.r.cut_out = lambda im: ring                                  # rembg is a GPU-venv dependency
        try:
            hollow = np.asarray(self.r.cut(raw, {}))
            solid = np.asarray(self.r.cut(raw, {"solid": True}))
        finally:
            self.r.cut_out = saved
        self.assertEqual(hollow[30, 30, 3], 0)
        self.assertEqual(solid[30, 30, 3], 255)
        self.assertEqual(tuple(solid[30, 30, :3]), (120, 80, 40))         # the raw's colours
        self.assertEqual(solid[5, 5, 3], 0)                               # outside stays clear

    def test_solid_fills_a_holes_soft_rim_but_keeps_the_outer_edge_soft(self):
        # Liberal Order's column (2026-12-20): a slit's half-transparent rim showed as a dark streak.
        try:
            import scipy  # noqa: F401
        except ImportError:
            self.skipTest("scipy is not installed")
        raw = Image.new("RGB", (60, 60), (200, 200, 190))
        col = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
        col.paste((200, 200, 190, 160), (9, 9, 51, 51))                   # the soft outer edge
        col.paste((200, 200, 190, 255), (10, 10, 50, 50))
        col.paste((200, 200, 190, 200), (27, 15, 33, 45))                 # the slit's rim
        col.paste((0, 0, 0, 0), (29, 17, 31, 43))                         # the slit
        saved = self.r.cut_out
        self.r.cut_out = lambda im: col
        try:
            solid = np.asarray(self.r.cut(raw, {"solid": True}))
        finally:
            self.r.cut_out = saved
        self.assertEqual(solid[30, 30, 3], 255)                           # the slit
        self.assertEqual(solid[30, 28, 3], 255)                           # its rim
        self.assertEqual(solid[30, 9, 3], 160)                            # the outer edge stays soft

    def test_foot_trims_the_shadow_round_a_base_along_its_curve(self):
        # Liberal Order's column (2026-12-20): the cut-out kept its pale shadow on the ground.
        raw = Image.new("RGB", (100, 100), (255, 255, 255))
        kept = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        kept.paste((230, 230, 235, 255), (10, 75, 90, 95))                # the pale slab
        kept.paste((180, 170, 160, 255), (30, 10, 70, 90))                # the column
        kept.paste((200, 150, 80, 255), (70, 40, 85, 70))                 # a scroll beside it
        saved = self.r.cut_out
        self.r.cut_out = lambda im: kept
        try:
            out = np.asarray(self.r.cut(raw, {"foot": (0.5, 0.8, 0.2, 0.1, 0.72)}))
        finally:
            self.r.cut_out = saved
        self.assertEqual(out[78, 15, 3], 0)                               # the slab, left
        self.assertEqual(out[78, 85, 3], 0)                               # and right
        self.assertEqual(out[93, 50, 3], 0)                               # and under the base
        self.assertEqual(out[88, 33, 3], 0)                               # and in the curve's corner
        self.assertEqual(out[85, 50, 3], 255)                             # the base stays
        self.assertTrue((out[:73] == np.asarray(kept)[:73]).all())        # nothing above `top` changes
        self.assertTrue(((out[..., 3] > 0) & (out[..., 3] < 255)).any())  # the new edge is soft

    def test_see_through_clears_the_backdrop_inside_its_box_only(self):
        try:
            import scipy  # noqa: F401  (icon_render.see_through's binary_dilation)
        except ImportError:
            self.skipTest("scipy is not installed")
        raw = Image.new("RGB", (100, 100), (255, 255, 255))               # the white backdrop
        raw.paste((180, 90, 60), (10, 10, 90, 90))                        # a brick wall
        raw.paste((250, 250, 250), (35, 20, 65, 90))                      # its opening, white
        raw.paste((60, 60, 60), (48, 20, 52, 90))                         # one iron bar across it
        raw.paste((200, 160, 140), (36, 80, 47, 90))                      # brown glow at the foot
        kept = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        kept.paste((0, 0, 0, 255), (10, 10, 90, 90))                      # rembg kept the opening
        saved = self.r.cut_out
        self.r.cut_out = lambda im: kept
        try:
            out = np.asarray(self.r.cut(raw, {"see_through": (0.3, 0.15, 0.7, 0.95)}))
        finally:
            self.r.cut_out = saved
        self.assertEqual(out[50, 40, 3], 0)                               # the opening clears
        self.assertEqual(out[85, 40, 3], 0)                               # so does the glow
        self.assertEqual(out[50, 50, 3], 255)                             # the bar stays
        self.assertEqual(out[50, 25, 3], 255)                             # brick outside the box
        self.assertEqual(out[50, 32, 3], 255)                             # brick inside the box

    def test_flag_layout(self):
        emblem = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        emblem.paste((200, 160, 60, 255), (30, 30, 70, 70))
        flag = np.asarray(self.r.flag_layout(emblem, (132, 88))).astype(int)
        self.assertEqual(flag.shape, (88, 132, 4))
        self.assertTrue((flag[..., 3] == 255).all())                          # opaque cloth
        self.assertGreater(flag[44, 66, :3].sum(), flag[44, 10, :3].sum())    # the watermark is lighter
        self.assertLess(flag[0, 66, :3].sum(), flag[44, 10, :3].sum())        # a dark border

    def test_derived_icons_are_written_once_their_source_is_picked(self):
        import icon_render
        root, work = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        (root / "gfx" / "interface").mkdir(parents=True)
        saved = (ip.ICONS, gi.MOD_ROOT, icon_render.vanilla_icons_dir)
        emblem = {"subject": "a laurel", "seed": None}
        try:
            ip.ICONS = gi.ICONS = {"un_part": {"emblem": emblem},
                                   "un_member": {"member": {"from": "un_part/emblem", "tint": "grey",
                                                            "marks": [{"draw": "star"}], "now": "gfx/x.dds"}}}
            gi.MOD_ROOT = root
            icon_render.vanilla_icons_dir = lambda: root / "game" / "gfx" / "interface" / "icons"
            # A raw render and its composed final, newer than it, so nothing is recomposed.
            (work / "raw").mkdir()
            (work / "final").mkdir()
            Image.new("RGB", (64, 64), "white").save(work / "raw" / "un_part__emblem__s1.png")
            final = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
            final.paste((40, 90, 200, 255), (30, 30, 120, 120))
            final.save(work / "final" / "un_part__emblem__s1.png")
            dest = root / ip.icon_path("un_member", "member")
            gi.stage_write("un_member", set(), work)
            self.assertFalse(dest.exists())                                   # emblem not picked yet
            emblem["seed"] = 1
            gi.stage_write("un_part", set(), work)                            # parts are never written
            self.assertFalse((root / ip.icon_path("un_part", "emblem")).exists())
            gi.stage_write("un_member", set(), work)
            self.assertTrue(dest.exists())
            mtime = dest.stat().st_mtime_ns
            gi.stage_write("un_member", set(), work)
            self.assertEqual(dest.stat().st_mtime_ns, mtime)                  # unchanged: left alone
            ip.ICONS["un_member"]["member"]["tint"] = None
            gi.stage_write("un_member", set(), work)
            self.assertNotEqual(dest.stat().st_mtime_ns, mtime)               # recipe changed: rewritten
        finally:
            ip.ICONS, gi.MOD_ROOT, icon_render.vanilla_icons_dir = saved
            gi.ICONS = ip.ICONS


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class PanelStateTests(unittest.TestCase):
    """The system panels' states: metal tints, drawn marks, breaks, placement, drawn entries."""

    def setUp(self):
        import icon_render
        self.r = icon_render

    def _stone(self):
        im = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
        im.paste((90, 88, 84, 255), (10, 10, 50, 30))
        im.paste((190, 186, 180, 255), (10, 30, 50, 50))
        return im

    def test_metal_tints_keep_the_shape_and_change_the_metal(self):
        stone = self._stone()
        gold = np.asarray(self.r.tint(stone, "gold")).astype(int)
        silver = np.asarray(self.r.tint(stone, "silver")).astype(int)
        iron = np.asarray(self.r.tint(stone, "iron")).astype(int)
        self.assertTrue((gold[..., 3] == np.asarray(stone)[..., 3]).all())     # same silhouette
        self.assertGreater(gold[40, 30, 0], gold[40, 30, 2] + 60)              # gold: warm
        self.assertLess(np.ptp(silver[40, 30, :3]), 25)                        # silver: near neutral, a little cool
        self.assertLess(iron[40, 30, :3].sum(), silver[40, 30, :3].sum())      # iron: darker than silver
        self.assertGreater(gold[40, 30, :3].sum(), gold[20, 30, :3].sum())     # light and shade kept
        moss = np.asarray(self.r.tint(stone, "moss")).astype(int)
        self.assertGreater(moss[20, 30, 1], moss[20, 30, 2])                   # shadows go green

    def test_arrows_point_the_way_they_are_told(self):
        up = np.asarray(self.r.arrow(60, "up", "green")).astype(int)
        down = np.asarray(self.r.arrow(60, "down", "red")).astype(int)
        # The tip is narrow and the tail is the shaft's width: up, the narrow end is on top.
        rows = lambda a: [w for w in (a[..., 3] > 128).sum(axis=1) if w]  # noqa: E731
        self.assertLess(rows(up)[0], rows(up)[-1])
        self.assertGreater(rows(down)[0], rows(down)[-1])
        self.assertGreater(up[40, 30, 1], up[40, 30, 0])                       # green
        self.assertGreater(down[20, 30, 0], down[20, 30, 1])                   # red

    def test_chevrons_count(self):
        for n in (1, 2, 4):
            col = np.asarray(self.r.chevrons(120, n))[:, 60].astype(int)       # the middle column
            a = np.concatenate([[False], (col[:, 3] > 128) & (col[:, 0] > 120)])   # gold, not the dark outline
            bands = int(np.sum(a[1:] & ~a[:-1]))
            self.assertEqual(bands, n)

    def test_bubble_rim_and_thermometer_level(self):
        rim = np.asarray(self.r.bubble(100, "green")).astype(int)
        self.assertGreater(rim[50, 5, 1], rim[50, 5, 0] + 40)                  # the rim carries the colour
        self.assertLess(rim[50, 50, 3], 128)                                   # the film is clear
        def column_top(level):
            a = np.asarray(self.r.thermometer(120, level)).astype(int)
            red = (a[..., 0] > 180) & (a[..., 1] < 90) & (a[:, :, 3] > 200)
            return int(np.argmax(red[:, 60]))
        self.assertLess(column_top(0.8), column_top(0.2))                      # higher column, higher top

    def test_disc_shield_dome_and_link(self):
        d = np.asarray(self.r.disc(60, "green")).astype(int)
        self.assertEqual(d[0, 0, 3], 0)                                        # round
        self.assertGreater(d[40, 30, 1], d[40, 30, 0] + 40)                    # green enamel
        sh = np.asarray(self.r.shield_outline(60, "blue"))
        self.assertLess(sh[26, 30, 3], 30)                                     # open inside
        self.assertGreater(sh[5, 30, 3], 200)                                  # the rim at the top
        dm = np.asarray(self.r.dome(60))
        self.assertLess(dm[40, 30, 3], 128)                                    # clear, so the rocket shows
        whole = np.asarray(self.r.link(100, "gold", 0.1))
        broken = np.asarray(self.r.link(100, "gold", 0.1, "broken"))
        self.assertGreater((whole[..., 3] > 128).sum(), (broken[..., 3] > 128).sum())   # a gap in the broken tie
        right = np.asarray(self.r.arrow(60, "right", "red"))
        widths = [w for w in (right[..., 3] > 128).sum(axis=0) if w]
        self.assertLess(widths[-1], widths[0])                                 # the tip on the right

    def test_eyelid_shuts_or_half_opens(self):
        shut = np.asarray(self.r.eyelid(100)).astype(int)
        half = np.asarray(self.r.eyelid(100, 0.5)).astype(int)
        self.assertGreater(shut[62, 50, 3], 200)                               # the lid covers the lower eye
        self.assertLess(half[64, 50, 3], 60)                                   # half open: the lower eye shows
        self.assertGreater(half[34, 50, 3], 200)                               # while the lid covers the top
        self.assertEqual(shut[5, 50, 3], 0)                                    # nothing outside the eye

    def test_pre_marks_are_part_of_the_emblem(self):
        # A `pre` mark is drawn before the tint, so it takes the emblem's metal.
        finals = gi.Finals.__new__(gi.Finals)
        finals.load_mark = lambda m: None
        base = Image.new("RGBA", (100, 100), (150, 150, 150, 255))
        finals.get = lambda cat, key, seed: base
        e = {"from": "covert_part/shield", "tint": "gold",
             "marks": [{"draw": "bar", "colour": "white", "at": (0.5, 0.5), "scale": 0.8, "pre": True}]}
        out = np.asarray(finals.derived(e, 0)).astype(int)
        self.assertGreater(out[50, 50, 0], out[50, 50, 2] + 40)               # the white bar turned gold

    def test_turn_and_rotated_marks(self):
        tall = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        tall.paste((200, 200, 200, 255), (45, 5, 55, 95))
        lying = np.asarray(self.r.turn(tall, -90))
        self.assertEqual(lying.shape, (100, 100, 4))
        self.assertTrue((lying[50, 10:90, 3] > 128).all())                     # now across, not up
        self.assertTrue((lying[10, 45:55, 3] < 128).all())
        bar = Image.new("RGBA", (40, 8), (220, 20, 20, 255))
        out = np.asarray(self.r.apply_marks(Image.new("RGBA", (100, 100), (0, 0, 0, 0)),
                                            [{"icon": "x", "at": (0.5, 0.5), "scale": 0.6, "rotate": 90,
                                              "outline": False}], lambda m: bar))
        self.assertGreater(out[30, 50, 3], 128)                                # the bar stands upright
        self.assertEqual(out[50, 25, 3], 0)

    def test_damage_and_tilt(self):
        solid = Image.new("RGBA", (80, 80), (160, 160, 160, 255))
        crack = np.asarray(self.r.damage(solid, "crack")).astype(int)
        self.assertTrue((crack[..., 3] == 255).all())                          # a crack keeps the shape
        self.assertLess(crack[..., :3].sum(axis=2).min(), 200)                 # and draws a dark line
        split = np.asarray(self.r.damage(solid, "split"))
        self.assertTrue((split[5:75, 40:50, 3] < 128).any())                   # a gap opens down the middle
        self.assertTrue((split[20:70, 10:26, 3] > 128).all() and (split[20:70, 55:68, 3] > 128).all())   # both halves
        tilted = np.asarray(self.r.damage(Image.new("RGBA", (80, 80), (0, 0, 0, 0)).crop((0, 0, 80, 80)), None, 9))
        self.assertEqual(tilted.shape, (80, 80, 4))
        with self.assertRaises(ValueError):
            self.r.damage(solid, "shatter")

    def test_place_and_marks_under(self):
        big = Image.new("RGBA", (100, 100), (200, 30, 30, 255))
        placed = np.asarray(self.r.place(big, 0.4, (0.5, 0.8)))
        self.assertEqual(placed[80, 50, 3], 255)
        self.assertEqual(placed[30, 50, 3], 0)
        blue = Image.new("RGBA", (40, 40), (20, 20, 220, 255))
        over = np.asarray(self.r.apply_marks(big, [{"icon": "x", "at": (0.5, 0.5)}], lambda m: blue))
        under = np.asarray(self.r.apply_marks(big, [{"icon": "x", "at": (0.5, 0.5), "under": True}], lambda m: blue))
        self.assertGreater(over[50, 50, 2], 150)
        self.assertGreater(under[50, 50, 0], 150)                              # hidden beneath the icon
        edge = self.r.apply_marks(big, [{"draw": "bar", "at": (0.98, 0.98)}], None)   # clipped, not refused
        self.assertEqual(edge.size, (100, 100))

    def test_check_takes_drawn_entries_and_the_new_settings(self):
        disc = {"centre": (1, 2, 3), "edge": (1, 2, 3), "rim_light": (1, 2, 3), "rim_dark": (1, 2, 3)}
        now = "gfx/interface/icons/x.dds"
        saved = ip.ICONS
        try:
            ip.ICONS = {
                "gw_part": {"crate": {"subject": "a crate", "seed": 1}},
                "gw_state": {
                    "tier": {"disc": disc, "marks": [{"draw": "thermometer", "level": 0.4}], "now": now},
                    "member": {"from": "gw_part/crate", "tint": "iron", "damage": "split", "tilt": 5,
                               "base": {"scale": 0.8, "at": (0.5, 0.6)},
                               "marks": [{"draw": "arrow", "dir": "up", "colour": "green", "under": True}],
                               "now": now},
                    "bad_damage": {"from": "gw_part/crate", "damage": "shatter", "now": now},
                    "bad_colour": {"from": "gw_part/crate", "marks": [{"draw": "arrow", "colour": "mauve"}],
                                   "now": now},
                    "bad_disc": {"disc": {"centre": (1, 2, 3)}, "now": now},
                    "bad_base": {"from": "gw_part/crate", "base": {"scale": 1.5}, "now": now},
                },
            }
            r = ip.check(on_disk={ip.icon_path("gw_state", "tier"), ip.icon_path("gw_state", "member")})
        finally:
            ip.ICONS = saved
        self.assertEqual(sorted(r["bad_entry"]), [("gw_state", "bad_base"), ("gw_state", "bad_colour"),
                                                  ("gw_state", "bad_damage"), ("gw_state", "bad_disc")])
        self.assertEqual(r["missing_dds"], [])
        self.assertEqual(r["states"]["gw_state"]["derived"], 2)
        self.assertEqual(gi.depends_on({"disc": disc}), [])                    # a drawn entry waits on nothing

    def test_drawn_entry_is_written_at_once(self):
        import icon_render
        root, work = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        (root / "gfx" / "interface").mkdir(parents=True)
        disc = {"centre": (150, 205, 195), "edge": (60, 120, 115), "rim_light": (240, 225, 190),
                "rim_dark": (120, 95, 60)}
        saved = (ip.ICONS, gi.MOD_ROOT, icon_render.vanilla_icons_dir)
        try:
            ip.ICONS = gi.ICONS = {"gw_state": {"tier": {"disc": disc, "now": "gfx/x.dds",
                                                         "marks": [{"draw": "thermometer", "level": 0.2}]}}}
            gi.MOD_ROOT = root
            icon_render.vanilla_icons_dir = lambda: root / "game" / "gfx" / "interface" / "icons"
            gi.stage_write("gw_state", set(), work)
            self.assertTrue((root / ip.icon_path("gw_state", "tier")).exists())
        finally:
            ip.ICONS, gi.MOD_ROOT, icon_render.vanilla_icons_dir = saved
            gi.ICONS = ip.ICONS

    def test_bare_drawn_entry_is_its_marks_alone(self):
        e = {"drawn": True, "now": "gfx/x.dds",
             "marks": [{"draw": "trend", "dir": "down", "count": 3, "at": (0.5, 0.5), "scale": 1.0}]}
        self.assertTrue(gi.is_derived(e))
        self.assertEqual(gi.depends_on(e), [])                                # waits on nothing
        im = np.asarray(gi.Finals(Path(tempfile.mkdtemp())).derived(e, 0)).astype(int)
        self.assertEqual(im[0, 0, 3], 0)                                      # no disc behind it
        r, g, b, a = im[75, 60]
        self.assertEqual(a, 255)
        self.assertGreater(r, g + 60)                                         # red

    def test_entity_category_derived_entry_is_checked_and_wired(self):
        """A "no X" law: X's icon under the prohibition ring, wired like a render."""
        root = Path(tempfile.mkdtemp())
        (root / "common" / "laws").mkdir(parents=True)
        (root / "common" / "laws" / "x.txt").write_text(
            'law_x = {\n\ticon = "gfx/old.dds"\n}\nlaw_no_x = {\n\ticon = "gfx/old.dds"\n}\n')
        ring = [{"draw": "prohibition", "at": (0.5, 0.5), "scale": 1.0}]
        saved = (ip.ICONS, gi.MOD_ROOT)
        try:
            ip.ICONS = gi.ICONS = {"law": {"law_x": {"subject": "a bell", "seed": 0},
                                           "law_no_x": {"from": "law/law_x", "base": {"scale": 0.72}, "marks": ring},
                                           "law_no_y": {"from": "law/law_x", "marks": [{"draw": "spiral"}]}}}
            r = ip.check(str(root), on_disk=set())
            self.assertEqual(r["bad_entry"], [("law", "law_no_y")])          # an unknown drawn mark
            self.assertEqual(r["unknown"], [("law", "law_no_y")])
            del ip.ICONS["law"]["law_no_y"]
            gi.MOD_ROOT = root
            for key in ("law_x", "law_no_x"):
                (root / ip.icon_path("law", key)).parent.mkdir(parents=True, exist_ok=True)
                (root / ip.icon_path("law", key)).write_bytes(b"DDS ")
            gi.stage_wire("law", set(), dry_run=False)
            text = (root / "common" / "laws" / "x.txt").read_text()
            self.assertIn(f'icon = "{ip.icon_path("law", "law_no_x")}"', text)
        finally:
            ip.ICONS, gi.MOD_ROOT = saved
            gi.ICONS = ip.ICONS

    def test_use_of_an_unwritten_sibling_waits(self):
        """Tiers 2-5 of a principle use tier 1's icon: not wired before it is written."""
        root = Path(tempfile.mkdtemp())
        (root / "common" / "power_bloc_principles").mkdir(parents=True)
        f = root / "common" / "power_bloc_principles" / "p.txt"
        f.write_text('principle_a_1 = {\n\ticon = "gfx/old.dds"\n}\nprinciple_a_2 = {\n\ticon = "gfx/old.dds"\n}\n')
        saved = (ip.ICONS, gi.MOD_ROOT)
        try:
            tier1 = ip.icon_path("principle", "principle_a_1")
            ip.ICONS = gi.ICONS = {"principle": {"principle_a_1": {"subject": "a cart", "seed": None},
                                                 "principle_a_2": {"use": tier1}}}
            gi.MOD_ROOT = root
            gi.stage_wire("principle", set(), dry_run=False)
            self.assertNotIn(tier1, f.read_text())
            (root / tier1).parent.mkdir(parents=True)
            (root / tier1).write_bytes(b"DDS ")
            gi.stage_wire("principle", set(), dry_run=False)
            self.assertIn(f'principle_a_2 = {{\n\ticon = "{tier1}"', f.read_text())
        finally:
            ip.ICONS, gi.MOD_ROOT = saved
            gi.ICONS = ip.ICONS

    def test_trend_arrow_stacks_its_heads(self):
        import icon_render
        down = np.asarray(icon_render.trend_arrow(150, "down", "red", 3))[..., 3]
        up = np.asarray(icon_render.trend_arrow(150, "up", "red", 3))[..., 3]
        rows = np.flatnonzero(down.max(axis=1) > 128)
        self.assertGreater(down[rows[0] + 2, 20], 128)                        # down: wide at the top
        self.assertEqual(down[rows[-1] - 2, 20], 0)                           # narrow at the bottom
        self.assertLess(np.abs(up.astype(int) - down[::-1].astype(int)).max(), 40)  # up mirrors down
        # Three heads: the centre column crosses three dark rims between the lit faces.
        col = np.asarray(icon_render.trend_arrow(150, "down", "red", 3))[rows[0]:rows[-1], 60, 0] > 120
        self.assertEqual(int(np.sum(col[1:] & ~col[:-1])) + int(col[0]), 3)


class RestyleTests(unittest.TestCase):
    """A restyle entry refits an existing icon: validation, candidates, source lookup and preparation."""

    def test_check_validates_restyle_entries(self):
        src = "gfx/interface/icons/building_icons/old.dds"
        saved = ip.ICONS
        try:
            ip.ICONS = {"building": {
                "building_ok": {"restyle": src, "subject": "an airport", "seed": None},
                "building_picked": {"restyle": src, "subject": "an airport", "seed": 2, "crop": 0.15},
                "building_own_strengths": {"restyle": src, "subject": "an airport", "seed": 3,
                                           "strengths": [0.0, 0.375, 0.5, 0.5]},
                "building_bad_path": {"restyle": "old.dds", "subject": "an airport", "seed": None},
                "building_bad_crop": {"restyle": src, "subject": "an airport", "seed": None, "crop": 0.4},
                "building_past_last": {"restyle": src, "subject": "an airport", "seed": 9},
                "building_bad_strength": {"restyle": src, "subject": "an airport", "seed": None, "strengths": [1.0]},
            }}
            d = tempfile.mkdtemp()
            bdir = Path(d) / "common" / "buildings"
            bdir.mkdir(parents=True)
            (bdir / "b.txt").write_text("".join(f"{k} = {{\n}}\n" for k in ip.ICONS["building"]),
                                        encoding="utf-8-sig")
            r = ip.check(d, on_disk={ip.icon_path("building", "building_picked"),
                                     ip.icon_path("building", "building_own_strengths")})
        finally:
            ip.ICONS = saved
        self.assertEqual(sorted(k for _, k in r["bad_entry"]),
                         ["building_bad_crop", "building_bad_path", "building_bad_strength", "building_past_last"])
        self.assertEqual(r["missing_dds"], [])

    def test_candidates_are_the_strengths(self):
        bare = {"restyle": "gfx/interface/icons/building_icons/old.dds", "subject": "an airport", "seed": None}
        self.assertEqual(ip.restyle_strengths("building", bare), ip.CATEGORIES["building"]["restyle_strengths"])
        e = dict(bare, strengths=[0.0, 0.375, 0.5])                # an entry's own list wins
        self.assertEqual(ip.restyle_strengths("building", e), (0.0, 0.375, 0.5))
        self.assertEqual(gi.caption("building", e, 0), "s0 as is")
        self.assertEqual(gi.caption("building", e, 2), "s2 repaint 0.5")
        self.assertEqual(gi.caption("building", {"subject": "a mine", "seed": None}, 1), "s1")
        self.assertEqual(gi.restyle_settings("building", dict(e, crop=0.15), 1),
                         {"restyle": e["restyle"], "crop": 0.15, "strength": 0.375})
        self.assertEqual(gi.restyle_settings("building", bare, 0)["crop"], ip.RESTYLE_CROP)

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_prepare_crops_the_border_and_fills_transparent_corners(self):
        import icon_render
        from PIL import ImageDraw
        im = Image.new("RGBA", (200, 200), (0, 0, 0, 0))                         # a circular badge:
        ImageDraw.Draw(im).ellipse((0, 0, 199, 199), fill=(200, 40, 40, 255),    # red picture,
                                   outline=(0, 0, 255, 255), width=4)            # blue rim of its own
        out = np.asarray(icon_render.prepare_restyle(im, 0.05, size=64))
        self.assertEqual(out.shape, (64, 64, 3))
        corner = out[:4, -4:].reshape(-1, 3).mean(0)
        self.assertGreater(corner[0], 150)          # the empty corner takes the picture's red, not black
        self.assertLess(out[:, :, 2].max(), 60)     # the rim is gone

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_strength_zero_keeps_the_source_without_the_model(self):
        import icon_render
        raw_dir = Path(tempfile.mkdtemp())
        source = Image.new("RGB", (32, 32), (10, 120, 30))
        icon_render.restyle([("building__x", "p", 0, source, 0.0, "note")], raw_dir / "e", raw_dir)
        out = raw_dir / "building__x__s0.png"
        self.assertEqual(Image.open(out).getpixel((5, 5)), (10, 120, 30))
        self.assertEqual(out.with_suffix(".prompt.txt").read_text(encoding="utf-8"), "note")

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_source_is_read_from_disk_head_or_before_its_deletion(self):
        import subprocess
        root = Path(tempfile.mkdtemp())

        def git(*args):
            subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

        git("init", "-q")
        git("config", "user.email", "t@t")
        git("config", "user.name", "t")
        rel = "gfx/old.png"
        (root / "gfx").mkdir()
        Image.new("RGB", (8, 8), (1, 2, 3)).save(root / rel)
        git("add", rel)
        git("commit", "-qm", "add")
        self.assertEqual(gi.restyle_source(rel, root).convert("RGB").getpixel((0, 0)), (1, 2, 3))   # on disk
        (root / rel).unlink()
        self.assertEqual(gi.restyle_source(rel, root).convert("RGB").getpixel((0, 0)), (1, 2, 3))   # HEAD
        git("rm", "-q", "--cached", rel)
        git("commit", "-qm", "delete")
        self.assertEqual(gi.restyle_source(rel, root).convert("RGB").getpixel((0, 0)), (1, 2, 3))   # history
        with self.assertRaisesRegex(SystemExit, "neither on disk nor in git"):
            gi.restyle_source("gfx/never.png", root)

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_render_sends_restyle_entries_to_img2img(self):
        import icon_render
        saved = (ip.ICONS, icon_render.embed, icon_render.render, getattr(icon_render, "restyle"), gi.restyle_jobs)
        seen = {}
        try:
            ip.ICONS = gi.ICONS = {"building": {
                "building_new": {"subject": "a mine", "seed": None},
                "building_old": {"restyle": "gfx/interface/icons/building_icons/old.dds", "subject": "an airport",
                                 "seed": None, "strengths": [0.0, 0.375, 0.5]},
            }}
            icon_render.embed = lambda prompts, emb_dir: seen.setdefault("embedded", sorted(prompts))
            icon_render.render = lambda jobs, *a, **k: seen.setdefault("render", [(n, s) for n, _, s in jobs])
            gi.restyle_jobs = lambda cat, items: [(gi.name(cat, k), p, i, None, x, "")
                                                  for k, e, p in items
                                                  for i, x in enumerate(ip.restyle_strengths(cat, e))]
            icon_render.restyle = lambda jobs, *a, **k: seen.setdefault("restyle", [(n, s, x) for n, _, s, _, x, _ in jobs])
            gi.stage_render("building", set(), Path("/w"), 2, "sequential")
        finally:
            ip.ICONS, icon_render.embed, icon_render.render, icon_render.restyle, gi.restyle_jobs = saved
            gi.ICONS = ip.ICONS
        self.assertEqual(seen["embedded"], ["building__building_new", "building__building_old"])
        self.assertEqual(seen["render"], [("building__building_new", 0), ("building__building_new", 1)])
        self.assertEqual(seen["restyle"], [("building__building_old", 0, 0.0), ("building__building_old", 1, 0.375),
                                           ("building__building_old", 2, 0.5)])


    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_categories_rendered_together_share_one_model_load(self):
        import icon_render
        saved = (ip.ICONS, icon_render.embed, icon_render.render)
        embeds, renders = [], []
        try:
            ip.ICONS = gi.ICONS = {
                "law": {"law_a": {"subject": "a ledger", "seed": None}},
                "religion": {"faith_a": {"subject": "a lantern", "seed": None}},
                "institution_strip": {"strip_a": {"subject": "clerks", "seed": None}},
            }
            icon_render.embed = lambda prompts, emb_dir: embeds.append(sorted(prompts))
            icon_render.render = lambda jobs, *a, **k: renders.append(([n for n, _, _ in jobs], k.get("size")))
            gi.stage_render(["law", "religion", "institution_strip"], set(), Path("/w"), 1, "sequential")
        finally:
            ip.ICONS, icon_render.embed, icon_render.render = saved
            gi.ICONS = ip.ICONS
        self.assertEqual(embeds, [["institution_strip__strip_a", "law__law_a", "religion__faith_a"]])
        self.assertEqual(renders, [(["law__law_a", "religion__faith_a"], None),
                                   (["institution_strip__strip_a"], ip.CATEGORIES["institution_strip"]["gen_size"])])


class StyleOverrideTests(unittest.TestCase):
    """An entry's own "style" replaces its category's in the prompt it renders and is written from."""

    def test_entry_style_replaces_the_category_style(self):
        plain = {"subject": "a station", "seed": None}
        own = dict(plain, style="{subject} in orbit")
        self.assertEqual(ip.entry_prompt("building", plain), ip.prompt_for("building", "a station"))
        self.assertTrue(ip.entry_prompt("building", own).startswith("a station in orbit, no text"))

    def test_check_rejects_a_style_without_its_subject(self):
        saved = ip.ICONS
        try:
            ip.ICONS = {"building": {
                "building_ok": {"subject": "a station", "seed": None, "style": ip.ORBIT},
                "building_no_subject": {"subject": "a station", "seed": None, "style": "a painting"},
                "building_stray_field": {"subject": "a station", "seed": None, "style": "{subject} at {time}"},
                "building_not_text": {"subject": "a station", "seed": None, "style": 3},
            }}
            d = tempfile.mkdtemp()
            bdir = Path(d) / "common" / "buildings"
            bdir.mkdir(parents=True)
            (bdir / "b.txt").write_text("".join(f"{k} = {{\n}}\n" for k in ip.ICONS["building"]),
                                        encoding="utf-8-sig")
            r = ip.check(d, on_disk=set())
        finally:
            ip.ICONS = saved
        self.assertEqual(sorted(k for _, k in r["bad_entry"]),
                         ["building_no_subject", "building_not_text", "building_stray_field"])

    @unittest.skipIf(icon_dds is None, "Pillow is not installed")
    def test_render_uses_the_entry_style(self):
        import icon_render
        saved = (ip.ICONS, icon_render.embed, icon_render.render)
        seen = {}
        try:
            ip.ICONS = gi.ICONS = {"building": {"building_station": {"subject": "a station", "seed": None,
                                                                      "style": "{subject} in orbit"}}}
            icon_render.embed = lambda prompts, emb_dir: seen.setdefault("prompts", prompts)
            icon_render.render = lambda jobs, *a, **k: seen.setdefault("jobs", jobs)
            gi.stage_render("building", set(), Path("/w"), 1, "sequential")
        finally:
            ip.ICONS, icon_render.embed, icon_render.render = saved
            gi.ICONS = ip.ICONS
        want = ip.prompt_for("building", "a station", "{subject} in orbit")
        self.assertEqual(seen["prompts"], {"building__building_station": want})
        self.assertEqual(seen["jobs"], [("building__building_station", want, 0)])


class TemplateFolderTests(unittest.TestCase):
    """A framed category with no vanilla folder of its own borrows another's frame."""

    def test_framed_template_comes_from_template_folder(self):
        try:
            import icon_render
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow/numpy are not installed")
        seen = []
        saved = icon_render.vanilla_template
        icon_render.vanilla_template = lambda folder, size: seen.append((folder, size)) or ("t", "s")
        saved_framed = icon_render.compose_framed
        icon_render.compose_framed = lambda raw, spec, tmpl: tmpl
        try:
            c = icon_render.Composer()
            out = c.compose(Image.new("RGB", (8, 8)), "gm_picture",
                            {"mode": "framed", "folder": "gm_pictures", "template_folder": "building_icons",
                             "size": 256})
        finally:
            icon_render.vanilla_template = saved
            icon_render.compose_framed = saved_framed
        self.assertEqual(seen, [("building_icons", 256)])
        self.assertEqual(out, ("t", "s"))

    def test_gm_picture_category(self):
        spec = ip.CATEGORIES["gm_picture"]
        self.assertEqual((spec["folder"], spec["size"], spec["mode"]), ("gm_pictures", 256, "framed"))
        self.assertEqual(spec["template_folder"], "building_icons")
        self.assertEqual(spec["style"], ip.CATEGORIES["building"]["style"])
        self.assertIn("gui/journal_entry_widgets/grand_monuments_widget.gui", spec["gui"])


class ProductionBuildingRegistryTests(unittest.TestCase):
    """The production buildings in vanilla's two-layer look (spec 2026-11-27): their category, goods and ores."""

    def test_categories(self):
        spec = ip.CATEGORIES["production_building"]
        self.assertEqual((spec["folder"], spec["size"], spec["mode"], spec["field"]),
                         ("building_icons", 256, "framed_good", "icon"))
        self.assertTrue(spec["style"].startswith("high-angle oblique close-up looking down onto {subject}"))
        self.assertTrue(ip.CATEGORIES["building_foreground"]["part"])
        self.assertEqual(ip.CATEGORIES["building"]["style"], ip.BUILDING_STYLE)   # untouched

    def test_good_texture_mod_first_then_vanilla(self):
        self.assertEqual(ip.good_texture("digital_assets"), "gfx/interface/icons/goods_icons/software.dds")  # mod good
        self.assertEqual(ip.good_texture("radios"), "gfx/interface/icons/goods_icons/radios.dds")            # vanilla
        self.assertIsNone(ip.good_texture("no_such_good"))

    def test_scope(self):
        pb = ip.ICONS["production_building"]
        self.assertEqual(len(pb), 39)
        self.assertFalse(set(pb) & set(ip.ICONS["building"]))
        self.assertIn("building_synthetics_plant_silk", pb)
        self.assertNotIn("building_solar_receiver", pb)
        for key, e in pb.items():
            self.assertTrue(e["foreground"], key)

    def test_check_flags_bad_foregrounds_and_duplicates(self):
        saved = ip.ICONS
        try:
            ip.ICONS = {
                "building": {"building_twice": {"subject": "a hall", "seed": None}},
                "building_foreground": {"ore_ok": {"subject": "a heap of red ore", "seed": None}},
                "production_building": {
                    "building_ok": {"subject": "roofs", "seed": None, "foreground": [{"good": "radios"}]},
                    "building_part_ok": {"subject": "a pit", "seed": None,
                                         "foreground": [{"part": "building_foreground/ore_ok"}]},
                    "building_no_good": {"subject": "roofs", "seed": None, "foreground": [{"good": "no_such_good"}]},
                    "building_no_part": {"subject": "roofs", "seed": None,
                                         "foreground": [{"part": "building_foreground/gone"}]},
                    "building_empty": {"subject": "roofs", "seed": None, "foreground": []},
                    "building_twice": {"subject": "roofs", "seed": None, "foreground": [{"good": "radios"}]},
                }}
            d = tempfile.mkdtemp()
            bdir = Path(d) / "common" / "buildings"
            bdir.mkdir(parents=True)
            keys = set(ip.ICONS["production_building"]) | set(ip.ICONS["building"])
            (bdir / "b.txt").write_text("".join(f"{k} = {{\n}}\n" for k in keys), encoding="utf-8-sig")
            r = ip.check(d, on_disk=set())
        finally:
            ip.ICONS = saved
        self.assertEqual(sorted(k for c, k in r["bad_entry"] if c == "production_building"),
                         ["building_empty", "building_no_good", "building_no_part", "building_twice"])


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class BackdropRegradeTests(unittest.TestCase):
    """A production building's backdrop pulled to vanilla's measured grade: CIELAB, the transfer, the falloff."""

    STATS = {"mean": np.array([34.6, 3.6, 10.5]), "std": np.array([20.0, 7.2, 10.3]), "profile": np.ones(14)} \
        if icon_dds is not None else None

    def setUp(self):
        import icon_render
        self.r = icon_render

    def test_lab_round_trip_and_anchors(self):
        rgb = np.random.default_rng(0).random((8, 8, 3))
        self.assertLess(np.abs(self.r.lab_to_rgb(self.r.rgb_to_lab(rgb)) - rgb).max(), 1e-4)
        white = self.r.rgb_to_lab(np.ones((1, 1, 3)))[0, 0]
        np.testing.assert_allclose(white, (100, 0, 0), atol=0.05)
        self.assertAlmostEqual(self.r.rgb_to_lab(np.full((1, 1, 3), 119 / 255))[0, 0, 0], 50.0, delta=0.5)

    def test_regrade_matches_the_target_mean(self):
        interior = np.ones((256, 256), bool)
        raw = Image.fromarray(np.random.default_rng(1).integers(120, 255, (512, 512, 3), dtype=np.uint8))
        out = np.asarray(self.r.regrade_backdrop(raw, self.STATS, interior, 256, blur=0)) / 255
        lab = self.r.rgb_to_lab(out)
        np.testing.assert_allclose(lab.reshape(-1, 3).mean(0), self.STATS["mean"], atol=2.0)

    def test_falloff_darkens_corners(self):
        interior = np.ones((256, 256), bool)
        prof = np.r_[np.ones(7), np.linspace(0.95, 0.7, 7)]
        stats = {"mean": np.array([40.0, 0, 0]), "std": np.array([10.0, 2, 2]), "profile": prof}
        raw = Image.fromarray(np.random.default_rng(2).integers(80, 160, (256, 256, 3), dtype=np.uint8))
        out = np.asarray(self.r.regrade_backdrop(raw, stats, interior, 256, blur=0)).astype(float)
        self.assertLess(out[:24, :24].mean(), 0.85 * out[116:140, 116:140].mean())

    def test_black_render_stays_finite(self):
        interior = np.ones((64, 64), bool)
        with np.errstate(invalid="raise", divide="raise"):              # a NaN or a divide by zero raises
            out = np.asarray(self.r.regrade_backdrop(Image.new("RGB", (64, 64)), self.STATS, interior, 64))
        self.assertEqual(out.shape, (64, 64, 3))

    def test_stats_from_ignore_the_good(self):
        rgb = np.full((64, 64, 3), 0.2)
        rgb[32:, 32:] = 1.0                                              # a bright "good" in the lower right
        mask = np.zeros((64, 64), bool)
        mask[32:, 32:] = True
        s = self.r.backdrop_stats_from([(rgb, mask)], np.ones((64, 64), bool))
        self.assertAlmostEqual(s["mean"][0], self.r.rgb_to_lab(np.full((1, 1, 3), 0.2))[0, 0, 0], delta=0.1)
        self.assertEqual(s["profile"].shape, (14,))


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class FramedGoodTests(unittest.TestCase):
    """The framed_good layout: a regraded backdrop, the good or part where vanilla puts its good, vanilla's frame."""

    def setUp(self):
        import icon_render
        self.r = icon_render
        a = np.zeros((256, 256, 4), np.float32)
        a[8:248, 8:248] = (60, 50, 40, 255)                                  # a stand-in frame
        self.tmpl = (a, np.zeros_like(a))
        self.stats = {"mean": np.array([34.6, 3.6, 10.5]), "std": np.array([20.0, 7.2, 10.3]), "profile": np.ones(14)}
        self.raw = Image.fromarray(np.random.default_rng(3).integers(60, 200, (512, 512, 3), dtype=np.uint8))
        g = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        g.paste((220, 30, 30, 255), (40, 40, 216, 216))
        self.good = g

    def compose(self, **spec):
        return np.asarray(self.r.compose_framed_good(self.raw, dict({"size": 256}, **spec), self.tmpl, self.stats,
                                                     [(self.good, {"kind": "good"})])).astype(int)

    def test_good_sits_at_vanillas_place(self):
        out = self.compose()
        cx, cy = int(0.67 * 256), int(0.67 * 256)
        self.assertGreater(out[cy, cx, 0], out[cy, cx, 2] + 100)                # red good at (0.67, 0.67)
        self.assertGreater(np.abs(out[40, 40, :3] - (220, 30, 30)).sum(), 100)  # upper left is backdrop, not good
        self.assertTrue((out[..., 3] == self.tmpl[0][..., 3]).all())            # frame alpha unchanged

    def test_good_canvas_scale(self):
        canvas = np.asarray(self.r.foreground_layer(self.good, 256, "good"))
        xs = np.where(canvas[..., 0].max(0) > 200)[0]
        # the red square is 176/256 of its canvas; the canvas is 0.62 of the icon
        self.assertAlmostEqual((xs.max() - xs.min() + 1) / 256, 176 / 256 * 0.62, delta=0.02)

    def test_part_scaled_by_its_bbox(self):
        canvas = np.asarray(self.r.foreground_layer(self.good, 256, "part"))
        xs = np.where(canvas[..., 0].max(0) > 200)[0]
        self.assertAlmostEqual((xs.max() - xs.min() + 1) / 256, 0.56, delta=0.02)

    def test_patch_darkens_around_the_good_only(self):
        plain, patched = self.compose(), self.compose(patch=0.4)
        ring = (int(0.67 * 256), int(0.67 * 256) - 62)                          # just outside the good's left edge
        self.assertLess(patched[ring][:3].sum(), plain[ring][:3].sum())
        self.assertEqual(patched[30, 30][:3].tolist(), plain[30, 30][:3].tolist())

    def test_grit_is_deterministic_and_adds_texture(self):
        a, b, plain = self.compose(grit=6.0), self.compose(grit=6.0), self.compose()
        self.assertTrue((a == b).all())
        self.assertGreater(np.abs(np.diff(a[20:80, 20:80, 1], axis=1)).mean(),
                           np.abs(np.diff(plain[20:80, 20:80, 1], axis=1)).mean())

    def test_composer_needs_layers(self):
        c = self.r.Composer()
        c._tmpl["production_building"], c._stats["production_building"] = self.tmpl, self.stats
        with self.assertRaises(ValueError):
            c.compose(self.raw, "production_building", ip.CATEGORIES["production_building"])


@unittest.skipIf(icon_dds is None, "Pillow is not installed")
class ForegroundDriverTests(unittest.TestCase):
    """A production building's good or part is an input: a change to it recomposes and rewrites the building."""

    def test_fingerprint_follows_the_goods_file(self):
        d = Path(tempfile.mkdtemp())
        f = d / "gfx/interface/icons/goods_icons/radios.dds"
        f.parent.mkdir(parents=True)
        f.write_bytes(b"one")
        saved = gi.MOD_ROOT
        try:
            gi.MOD_ROOT = d                                                  # the mod's copy wins
            e = {"subject": "roofs", "seed": 0, "foreground": [{"good": "radios"}]}
            self.assertEqual(gi.good_icon_file("radios", Path("/nonexistent")), f)
            before = gi.foreground_fingerprint(e, Path("/nonexistent"))
            f.write_bytes(b"two")
            self.assertNotEqual(before, gi.foreground_fingerprint(e, Path("/nonexistent")))
        finally:
            gi.MOD_ROOT = saved

    def test_fingerprint_follows_the_parts_pick(self):
        parts = ip.ICONS["building_foreground"]
        try:
            parts["_t"] = {"subject": "a heap of red ore", "seed": 0}
            e = {"subject": "a pit", "seed": 0, "foreground": [{"part": "building_foreground/_t"}]}
            a = gi.foreground_fingerprint(e, Path("/nonexistent"))
            parts["_t"]["seed"] = 1
            self.assertNotEqual(a, gi.foreground_fingerprint(e, Path("/nonexistent")))
        finally:
            parts.pop("_t")

    def test_compose_one_recomposes_when_a_dep_is_newer(self):
        d = Path(tempfile.mkdtemp())
        raw, final, dep = d / "r.png", d / "f.png", d / "g.dds"
        Image.new("RGB", (4, 4)).save(raw)
        Image.new("RGBA", (4, 4)).save(final)
        dep.write_bytes(b"x")
        os.utime(raw, (1, 1))
        os.utime(final, (2, 2))
        os.utime(dep, (3, 3))
        calls = []

        class C:
            def compose(self, *a, **k):
                calls.append(k.get("layers"))
                return Image.new("RGBA", (4, 4))
        gi._compose_one(C(), "production_building", raw, final, deps=(dep,), layers=[])
        self.assertEqual(calls, [[]])                                       # recomposed, layers passed through
        gi._compose_one(C(), "production_building", raw, final, deps=(dep,), layers=[])
        self.assertEqual(calls, [[]])                                       # now the final is newest: kept

    def test_write_waits_for_the_foreground_parts(self):
        parts = ip.ICONS["building_foreground"]
        try:
            parts["_t"] = {"subject": "a heap of red ore", "seed": None}
            e = {"subject": "a pit", "seed": 0, "foreground": [{"part": "building_foreground/_t"}]}
            self.assertEqual(gi.foreground_part_seeds(e), [None])
            parts["_t"]["seed"] = 2
            self.assertEqual(gi.foreground_part_seeds(e), [2])
        finally:
            parts.pop("_t")

    def test_finals_hand_the_composer_the_goods_icon(self):
        work, mod = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        good = mod / "gfx/interface/icons/goods_icons/radios.dds"
        good.parent.mkdir(parents=True)
        Image.new("RGBA", (16, 16), (200, 0, 0, 255)).save(good, format="PNG")  # PIL reads it whatever the suffix
        (work / "raw").mkdir()
        Image.new("RGB", (8, 8)).save(work / "raw" / "production_building___t__s0.png")
        pb, saved_root = ip.ICONS["production_building"], gi.MOD_ROOT
        seen = []

        class C:
            def compose(self, raw, cat, spec, backdrop=None, layers=None):
                seen.append(layers)
                return Image.new("RGBA", (4, 4))
        try:
            pb["_t"] = {"subject": "roofs", "seed": 0, "foreground": [{"good": "radios", "scale": 0.5}]}
            gi.MOD_ROOT = mod
            finals = gi.Finals.__new__(gi.Finals)
            finals.work, finals.composer, finals._backdrops, finals.game = work, C(), {}, Path("/nonexistent")
            finals.get("production_building", "_t", 0)
        finally:
            pb.pop("_t")
            gi.MOD_ROOT = saved_root
        (im, opts), = seen[0]
        self.assertEqual(im.size, (16, 16))
        self.assertEqual(opts, {"kind": "good", "scale": 0.5, "at": None})

    def test_fingerprint_follows_a_parts_placement(self):
        parts = ip.ICONS["building_foreground"]
        try:
            parts["_t"] = {"subject": "a heap of red ore", "seed": 0}
            e = {"subject": "a pit", "seed": 0, "foreground": [{"part": "building_foreground/_t", "scale": 0.4}]}
            a = gi.foreground_fingerprint(e, Path("/nonexistent"))
            e["foreground"][0]["scale"] = 0.5
            self.assertNotEqual(a, gi.foreground_fingerprint(e, Path("/nonexistent")))
        finally:
            parts.pop("_t")

    def test_finals_recompose_a_building_when_its_part_is_repicked(self):
        # Every candidate of a part is composed for its review sheet before the buildings are, so the newly
        # picked part's final is older than the building's: file times alone would keep the old ore (#2143 review).
        work = Path(tempfile.mkdtemp())
        (work / "raw").mkdir()
        Image.new("RGB", (8, 8)).save(work / "raw" / "production_building___b__s0.png")
        for s, colour in ((0, (255, 0, 0)), (1, (0, 0, 255))):
            Image.new("RGB", (8, 8), colour).save(work / "raw" / f"building_foreground___t__s{s}.png")
        parts, pb = ip.ICONS["building_foreground"], ip.ICONS["production_building"]
        seen = []

        class C:
            def compose(self, raw, cat, spec, backdrop=None, layers=None):
                if layers is not None:
                    seen.append(layers[0][0].convert("RGB").getpixel((0, 0)))
                return raw.convert("RGBA")
        try:
            parts["_t"] = {"subject": "a heap of ore", "seed": 0}
            pb["_b"] = {"subject": "a pit", "seed": 0, "foreground": [{"part": "building_foreground/_t"}]}
            finals = gi.Finals.__new__(gi.Finals)
            finals.work, finals.composer, finals._backdrops, finals.game = work, C(), {}, Path("/nonexistent")
            for s in (0, 1):                                        # the part's review sheet
                finals.get("building_foreground", "_t", s)
            finals.get("production_building", "_b", 0)
            for p in list((work / "raw").glob("*.png")) + list(gi.final_dir("building_foreground", work).glob("*.png")):
                os.utime(p, (1, 1))
            for p in gi.final_dir("production_building", work).glob("*.png"):
                os.utime(p, (5, 5))                                 # the building is newer than every input
            parts["_t"]["seed"] = 1                                 # the owner re-picks the ore
            finals.get("production_building", "_b", 0)
        finally:
            parts.pop("_t")
            pb.pop("_b")
        self.assertEqual(seen, [(255, 0, 0), (0, 0, 255)])


if __name__ == "__main__":
    unittest.main()
