"""scripts/analysis/event_fire_counter.py: the instrumented copies of a small made-up vanilla and mod, their
removal, and the tables of a synthetic log. Needs no game."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))
import event_fire_counter as C  # noqa: E402
import event_fire_players  # noqa: E402
import event_fire_snapshot  # noqa: E402
import event_fire_trees  # noqa: E402
from paradox_file_parser import ParadoxFileParser  # noqa: E402

BOM = b"\xef\xbb\xbf"
VANILLA = {
    "events/a.txt": (
        "namespace = a\r\n"
        "# a.9 = { immediate = { } } a comment is not an event\r\n"
        "a.1 = { # the opening line's comment\r\n"
        "\ttype = country_event\r\n"
        "\ttitle = \"a } brace in a string\"\r\n"
        "\timmediate = {\r\n"
        "\t\tset_variable = seen\r\n"
        "\t}\r\n"
        "\toption = { name = a.1.a immediate = { } }\r\n"
        "}\r\n"
        "a.2 = { type = country_event hidden = yes immediate = { } }\r\n"
        "a.3 = { title = no_type_and_no_immediate }\r\n"
    ),
    "events/sub/1848.txt": "namespace = 1848\n1848.1 = {\n\ttype = state_event\n\timmediate = { }\n}\n",
    "events/shared.txt": "namespace = s\ns.1 = { type = country_event }\n",
}
MOD = {
    "events/te_x.txt": (
        "namespace = te_x\n"
        "te_x.1 = {\n\ttype = country_event\n\timmediate\n\t=\n\t{\n\t\tadd_treasury = 1\n\t}\n}\n"
        "te_x.2 = {\n\ttype = building_event\n}\n"
        "te_x.3 = {\n\ttype = odd_event\n}\n"
        "te_x.4 = {\n\ttype = country_event\n\thidden = yes\n}\n"
    ),
    # The mod's file of the same path replaces vanilla's, and an id vanilla defines stays vanilla's.
    "events/shared.txt": "namespace = s\ns.1 = { type = country_event }\ns.2 = { type = country_event }\n",
    ".metadata/metadata.json": '{"name": "m", "supported_game_version": "1.15.3"}',
}


def parse(path: Path) -> dict:
    parser = ParadoxFileParser()
    parser.parse_file(str(path), apply_directives=False)
    return parser.data


def build(root: Path, files: dict) -> Path:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((b"" if rel.endswith(".json") else BOM) + text.encode("utf-8"))
    return root


class Trees(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        tmp = Path(self._tmp.name)
        self.vanilla = build(tmp / "game", VANILLA)
        self.mod = build(tmp / "mod", MOD)
        self.out = tmp / "counter"

    def text(self, rel: str) -> str:
        return (self.out / rel).read_bytes().decode("utf-8")


class InstrumentTest(Trees):
    def test_counts_and_files(self):
        manifest = C.instrument(self.vanilla, self.mod, self.out)
        self.assertEqual(sorted(manifest["files"]),
                         ["events/a.txt", "events/shared.txt", "events/sub/1848.txt", "events/te_x.txt"])
        counts = manifest["counts"]
        self.assertEqual((counts["files_v"], counts["files_m"]), (2, 2))
        self.assertEqual((counts["events_v"], counts["events_m"]), (4, 4))   # a.1 a.3 1848.1 s.1; te_x.1-3 s.2
        self.assertEqual(counts["hidden_v"] + counts["hidden_m"], 2)
        self.assertEqual(counts["no_country"], 1)
        self.assertEqual(manifest["files"]["events/shared.txt"]["side"], "m")
        self.assertTrue((self.out / C.METADATA).is_file())
        self.assertEqual(json.loads((self.out / C.METADATA).read_text())["supported_game_version"], "1.15.3")

    def test_one_bom_line_endings_and_line_numbers_kept(self):
        C.instrument(self.vanilla, self.mod, self.out)
        for rel, src_root in (("events/a.txt", self.vanilla), ("events/te_x.txt", self.mod)):
            raw, src = (self.out / rel).read_bytes(), (src_root / rel).read_bytes()
            self.assertTrue(raw.startswith(BOM))
            self.assertFalse(raw[3:].startswith(BOM))
            self.assertEqual(raw.count(b"\n"), src.count(b"\n"))
            self.assertEqual(raw.count(b"\r\n"), src.count(b"\r\n"))

    def test_line_is_first_in_immediate_and_scoped_to_the_country(self):
        C.instrument(self.vanilla, self.mod, self.out)
        a = self.text("events/a.txt")
        line = ('debug_log = "TE_EFC side=v id=a.1 tag=[THIS.GetCountry.GetTagName] '
                'date=[TimeKeeper.GetCurrentDate.GetString]"')
        self.assertIn("\timmediate = { " + line + "\r\n\t\tset_variable = seen", a)
        self.assertIn("a.1 = { # the opening line's comment", a)             # the event's own brace is untouched
        self.assertIn("option = { name = a.1.a immediate = { } }", a)        # a nested immediate is not an event's
        self.assertIn("# a.9 = { immediate = { } } a comment", a)
        self.assertIn("a.2 = { type = country_event hidden = yes immediate = { } }", a)
        self.assertIn('a.3 = { immediate = { debug_log = "TE_EFC side=v id=a.3 tag=', a)
        self.assertEqual(a.count(C.TAG), 2)
        self.assertIn('immediate = { owner = { debug_log = "TE_EFC side=v id=1848.1 tag=[THIS.GetCountry.GetTagName]',
                      self.text("events/sub/1848.txt"))
        x = self.text("events/te_x.txt")
        self.assertIn('\t{ debug_log = "TE_EFC side=m id=te_x.1 ', x)        # `immediate`, `=` and `{` on three lines
        self.assertIn('te_x.2 = { immediate = { owner = { debug_log = "TE_EFC side=m id=te_x.2 tag=[THIS', x)
        self.assertIn('id=te_x.3 tag=? date=[TimeKeeper', x)                 # a type with no known country link
        self.assertNotIn("id=te_x.4", x)
        shared = self.text("events/shared.txt")
        self.assertIn("side=v id=s.1 ", shared)
        self.assertIn("side=m id=s.2 ", shared)

    def test_output_parses_and_strips_back_to_the_source(self):
        C.instrument(self.vanilla, self.mod, self.out)
        for rel, src_root in (("events/a.txt", self.vanilla), ("events/sub/1848.txt", self.vanilla),
                              ("events/te_x.txt", self.mod), ("events/shared.txt", self.mod)):
            parsed, source = parse(self.out / rel), parse(src_root / rel)
            self.assertEqual(sorted(parsed), sorted(source))
            self.assertGreater(len(parsed), 1)
            text, _bom = C.read_text(src_root / rel)
            new, _done, inserted = C.instrument_text(text, "m", side_of=dict.fromkeys(("a.1", "a.3", "1848.1", "s.1"), "v"))
            self.assertEqual(C.strip_instrumentation(new, inserted), text)
        a1 = str(parse(self.out / "events/a.txt")["a.1"])
        self.assertIn("debug_log", a1)
        self.assertIn("set_variable", a1)

    def test_options(self):
        C.instrument(self.vanilla, self.mod, self.out, countries="players")
        self.assertIn('immediate = { if = { limit = { is_player = yes } debug_log = "TE_EFC side=v id=a.3 tag=',
                      self.text("events/a.txt"))
        self.assertIn("owner = { if = { limit = { is_player = yes } debug_log", self.text("events/sub/1848.txt"))
        C.instrument(self.vanilla, self.mod, self.out, countries="ranked", date=False, include_hidden=True)
        a = self.text("events/a.txt")
        self.assertIn("country_rank >= rank_value:major_power", a)
        self.assertNotIn("TimeKeeper", a)
        self.assertIn("id=a.2 ", a)
        C.instrument(self.vanilla, self.mod, self.out, plain=True)      # a second run replaces the first
        self.assertIn('immediate = { debug_log = "TE_EFC side=v id=a.3" }', self.text("events/a.txt"))
        self.assertIn('immediate = { debug_log = "TE_EFC side=m id=te_x.2" }', self.text("events/te_x.txt"))
        self.assertNotIn("[", self.text("events/te_x.txt"))

    def test_remove_and_status(self):
        C.instrument(self.vanilla, self.mod, self.out)
        self.assertFalse(C.status(self.out)["stale"])
        (self.mod / "events/te_x.txt").write_bytes(BOM + b"namespace = te_x\n")
        build(self.mod, {"events/new.txt": "namespace = n\n"})
        (self.vanilla / "events/a.txt").unlink()
        result = C.status(self.out)
        self.assertEqual((result["changed"], result["missing"], result["new"]),
                         (["events/te_x.txt"], ["events/a.txt"], ["events/new.txt"]))
        keep = self.out / "notes.txt"
        keep.write_text("the owner's own file")
        self.assertEqual(C.remove(self.out), 4)
        self.assertEqual([p.name for p in self.out.iterdir()], ["notes.txt"])    # only what instrument wrote goes
        keep.unlink()
        C.instrument(self.vanilla, self.mod, self.out)
        C.remove(self.out)
        self.assertFalse(self.out.exists())

    def test_refusals(self):
        for out in (self.mod / "counter", self.vanilla / "counter", C.REPO_ROOT / "build" / "counter"):
            with self.assertRaises(C.Refused):
                C.instrument(self.vanilla, self.mod, out)
            self.assertFalse(out.exists())
        deployed = build(Path(self._tmp.name) / "deployed", MOD)         # a mod folder that is not the counter's
        with self.assertRaises(C.Refused):
            C.instrument(self.vanilla, self.mod, deployed)
        with self.assertRaises(C.Refused):
            C.remove(deployed)
        self.assertTrue((deployed / "events/te_x.txt").is_file())
        with self.assertRaises(C.Refused):
            C.instrument(self.mod / "nothing_here", self.mod, self.out)
        self.assertEqual(C.main(["remove", "--out", str(deployed)]), 2)

    def test_command_line(self):
        self.assertEqual(C.main(["instrument", "--vanilla", str(self.vanilla), "--mod", str(self.mod),
                                 "--out", str(self.out), "--countries", "players"]), 0)
        self.assertEqual(json.loads((self.out / C.MANIFEST).read_text())["options"]["countries"], "players")
        self.assertEqual(C.main(["status", "--out", str(self.out)]), 0)
        self.assertEqual(C.main(["remove", "--out", str(self.out)]), 0)
        self.assertFalse(self.out.exists())


# A start mod on top: its own event, a stub that retires one of vanilla's, a retired and an injected journal entry.
WORLD = {
    "events/b.txt": ("namespace = b\nb.1 = { type = country_event title = b.1.t desc = { first_valid = { triggered_desc = { "
                     "desc = b.1.d } } } option = { name = b.1.a } trigger = { is_player = yes has_law = x } }\n"
                     "b.2 = { type = country_event trigger = { scope:friend = { } } }\n"
                     "b.3 = { type = country_event trigger = { scope:journal_entry = { x = y } } }\n"
                     "b.4 = { type = country_event title = b.4.t }\nb.5 = { type = country_event }\n"),
    "common/on_actions/c.txt": ("on_yearly_pulse_country = { on_actions = { deep } random_events = { 10 = b.2 0 = 0 } }\n"
                                "deep = { trigger = { is_at_war = no } random_events = { 5 = b.1 } }\n"),
    "common/journal_entries/j.txt": (
        "je_old = { group = g_owned is_shown_when_inactive = { exists = c:GBR } immediate = { set_variable = q } }\n"
        "je_world = { group = g_world }\n"
        "je_quest = { group = g_owned on_monthly_pulse = { random_events = { 1 = b.3 } } }\n"
        "je_gone = { group = g_owned is_shown_when_inactive = { always = yes } }\n"),
    "common/journal_entry_groups/g.txt": "g_owned = { context = country }\ng_world = { context = none }\n",
    "common/decisions/d.txt": "found_club = { is_shown = { is_ai = no } when_taken = { trigger_event = b.4 } }\n",
    "common/scripted_effects/e.txt": ("tell = { if = { limit = { is_ai = yes } add_x = 1 } else = { trigger_event = { "
                                      "id = b.5 } } }\n"),
    "localization/english/l_english.yml": ('l_english:\n b.1.t:0 "The $WHO$ Ball"\n WHO: "Winter"\n b.1.d: "They \\n danced."'
                                           '\n b.1.a: "Fine."\n je_old: "The Old Quest"\n b.4.t: "A Club"\n'),
}
START = {
    "events/00_start.txt": "namespace = a\na.1 = { type = country_event hidden = yes trigger = { always = no } }\n"
                           "st.1 = { type = country_event }\n",
    "common/journal_entries/zz.txt": ("REPLACE:je_gone = { group = g_owned is_shown_when_inactive = { always = no } }\n"
                                      "INJECT:je_old = { immediate = { set_variable = r } }\n"),
    ".metadata/metadata.json": '{"name": "s", "supported_game_version": "1.15.3"}',
}


class StartModTest(Trees):
    def setUp(self):
        super().setUp()
        build(self.vanilla, WORLD)
        self.start = build(self.mod.parent / "mod_1946Start", START)
        self.trees = event_fire_trees.Trees([("v", self.vanilla), ("m", self.mod), ("s", self.start)])

    def run_cli(self, *extra):
        return C.main(["instrument", "--vanilla", str(self.vanilla), "--mod", str(self.mod), "--start", "1946",
                       "--out", str(self.out), *extra])

    def test_a_start_mod_stacks_last(self):
        self.assertEqual(self.run_cli(), 0)
        manifest = C.load_manifest(self.out)
        self.assertEqual(manifest["starts"], [str(self.start)])
        self.assertEqual(manifest["snapshot"]["dates"], ["1946.4.1", "1946.7.1", "1946.10.1", "1946.12.1"])
        stub = self.text("events/00_start.txt")
        self.assertIn("a.1 = { type = country_event hidden = yes trigger", stub)     # a retired event logs nothing
        self.assertIn("TE_EFC side=s id=st.1 tag=", stub)
        self.assertFalse(C.status(self.out)["stale"])
        C.remove(self.out)
        self.assertFalse(self.out.exists())
        self.assertTrue(self.trees.events["a.1"].hidden)            # the file the game reads last holds the id

    def test_the_repo_is_refused(self):
        build(self.mod, {"scripts/flatten_scripted_effects.py": "\n"})
        self.assertEqual(self.run_cli(), 2)
        self.assertFalse(self.out.exists())

    def test_journal_entries_log_as_they_open(self):
        self.run_cli()
        text = self.text("common/journal_entries/j.txt")
        self.assertIn('immediate = { debug_log = "TE_EFJ side=v id=je_old tag=[THIS.GetCountry.GetTagName] date=', text)
        self.assertIn("je_world = { immediate = { debug_log = \"TE_EFJ side=v id=je_world tag=? date=", text)
        self.assertIn("immediate_all_involved = { debug_log = \"TE_EFJ side=v id=je_world tag=[THIS", text)
        replaced = self.text("common/journal_entries/zz.txt")
        self.assertIn('side=s id=je_gone ', replaced)
        self.assertIn("INJECT:je_old = { immediate = { set_variable = r } }", replaced)    # the base entry logs it

    def test_snapshot(self):
        files, summary = event_fire_snapshot.build(self.trees, ["1946.12"])
        text = " ".join(files[event_fire_snapshot.EVENTS_FILE].split())
        self.assertIn("limit = { has_inactive_journal_entry = je_old exists = c:GBR } debug_log = \"TE_EFS kind=listed "
                      "id=je_old tag=[THIS.GetCountry.GetTagName]", text)
        self.assertIn("has_inactive_journal_entry = je_gone always = no", text)            # the start mod's version
        self.assertIn("limit = { is_involved_in_journal_entry = je_world }", text)
        self.assertIn("limit = { always = yes } debug_log = \"TE_EFS kind=decision id=found_club", text)
        # The on-action's own trigger and the event's, with the player test taken as true.
        self.assertIn("limit = { OR = { AND = { is_at_war = no } } always = yes has_law = x } debug_log = \"TE_EFS "
                      "kind=pool id=b.1 ", text)
        self.assertIn("je:je_quest ?= { save_scope_as = journal_entry } if = { limit = { scope:journal_entry = {", text)
        self.assertEqual(summary["left_out"], {"b.2 from a pulse": "reads scope:friend"})
        self.assertIn("game_date >= 1946.12.1 game_date < 1947.1.1",
                      " ".join(files[event_fire_snapshot.ON_ACTIONS_FILE].split()))
        self.run_cli()
        parsed = parse(self.out / event_fire_snapshot.EVENTS_FILE)
        self.assertEqual(sorted(parsed), ["namespace", "te_efc_snapshot.1"])

    def test_a_second_block_closes_a_pool(self):
        # The game joins the blocks of one name: a start's `always = no` holds for the events vanilla's block lists.
        build(self.start, {"common/on_actions/zz.txt": "deep = { trigger = { always = no } }\n"})
        trees = event_fire_trees.Trees(self.trees.trees)
        text = " ".join(event_fire_snapshot.build(trees, [])[0][event_fire_snapshot.EVENTS_FILE].split())
        self.assertIn("OR = { AND = { is_at_war = no always = no } }", text)

    def test_what_only_a_player_gets(self):
        # b.1 by its trigger, b.4 by a decision with no ai_chance, b.5 by the else of an AI test.
        self.assertEqual(event_fire_players.Players(self.trees).events(), ["b.1", "b.4", "b.5"])

    def test_reading(self):
        self.run_cli()
        log = self.mod.parent / "run.log"
        log.write_text("\n".join([
            fire("v", "b.1", "USA", "March 9, 1946"), fire("v", "b.1", "GBR", "January 3, 1946"),
            fire("s", "st.1", "GBR", "January 4, 1946"),
            "x: TE_EFJ side=v id=je_old tag=GBR date=January 2, 1946",
            "x: TE_EFS kind=listed id=je_old tag=FRA date=January 2, 1946",
            "x: TE_EFS kind=pool id=b.3 tag=FRA date=April 2, 1946"]) + "\n")
        out = self.mod.parent / "reading.md"
        self.assertEqual(C.main(["read", str(log), "--counter", str(self.out), "--out", str(out)]), 0)
        text = out.read_text()
        self.assertIn("- **The Winter Ball** `b.1` (vanilla): GBR Jan 3, USA Mar 9\n  - They   danced.\n"
                      "  - Options: Fine.", text)
        self.assertIn("**The Old Quest** `je_old` (vanilla): opened for GBR Jan 2", text)
        self.assertIn("`je_old` (vanilla): FRA (Jan)", text)
        self.assertIn("`b.3` (vanilla): FRA (Apr)", text)
        self.assertIn("**A Club** `b.4` (vanilla): sent by decision found_club", text)
        self.assertIn("- **GBR**: Jan 2 journal: The Old Quest `je_old`; Jan 3 The Winter Ball `b.1`; Jan 4", text)
        report = C.tabulate(C.read_sources([log]))
        self.assertIn("3 event fires: 2 vanilla, 1 mod (mod share 33%), 1 of them a start mod's.", report)


def fire(side, eid, tag, date, where="events/x.txt:12"):
    return "[12:00:01][jomini_effect_impl.cpp:454]: %s: TE_EFC side=%s id=%s tag=%s date=%s" % (
        where, side, eid, tag, date)


LOG = (
    ["[12:00:00][pdx_x.cpp:1]: something else"]
    + [fire("v", "a.1", "GBR", "January 1, 1836")] * 6
    + [fire("m", "te_x.1", "GBR", "March 9, 1837")] * 2
    + [fire("v", "a.3", "FRA", "1840.5.1")]
    + [fire("m", "te_y.7", "FRA", "December 31, 1861")] * 3
    + [fire("m", "te_x.1", "GBR", "July 4, 1862")] * 9
    + [fire("v", "1848.1", "GBR", "July 4, 1862")]
    + ["[12:00:02][pdx_data_localize.cpp:136]: Data error in loc string 'TE_EFC side=m id=te_x.2 tag=[THIS.Oops]'",
       C.GAP_MARKER,
       "[12:00:03][jomini_effect_impl.cpp:454]: events/x.txt:3: TE_EFC side=m id=te_x.3 tag=? date=May 2, 1862",
       "[12:00:03][jomini_effect_impl.cpp:454]: events/x.txt:3: TE_EFC side=v id=a.1"]
)


class TabulateTest(unittest.TestCase):
    def test_parse_line(self):
        f = C.parse_line(fire("m", "te_x.1", "GBR", "January 8, 2069"))
        self.assertEqual((f.side, f.id, f.tag, f.year), ("m", "te_x.1", "GBR", 2069))
        self.assertEqual(C.parse_line(fire("v", "1848.1", "D01", "1900.12.31")).year, 1900)
        plain = C.parse_line("x: TE_EFC side=v id=a.1")
        self.assertEqual((plain.tag, plain.year), ("", None))
        self.assertEqual(C.parse_line("x: TE_EFC side=v id=a.1 tag=?  date=May 2, 1862").tag, "")
        self.assertIsNone(C.parse_line("nothing here"))
        self.assertEqual(C.namespace("te_x.12"), "te_x")

    def test_periods(self):
        self.assertEqual(C.period_edges(1836, 1862), [(1836, 1861), (1861, 1863)])
        self.assertEqual(C.period_edges(1900, 1950, 50), [(1886, 1936), (1936, 1951)])
        self.assertEqual(C.period_edges(1836, 2000, edges=[1936]), [(1836, 1936), (1936, 2001)])
        self.assertEqual(C.period_edges(1950, 2000, edges=[1836, 1936, 2036]), [(1936, 2036)])

    def test_report(self):
        read = C.read_lines(LOG)
        self.assertEqual((len(read.fires), read.data_errors, read.gaps, read.undated, read.untagged), (24, 1, 1, 1, 2))
        report = C.tabulate(read, top=5)
        self.assertIn("24 event fires: 9 vanilla, 15 mod (mod share 62%)", report)
        self.assertIn("**Health: CHECK**", report)
        self.assertIn("1 counter lines failed to render", report)
        self.assertIn("1 gap(s)", report)
        # 1836-1860: GBR 1836, GBR 1837, FRA 1840 = 3 country-years; 7 vanilla and 2 mod fires in 25 years.
        self.assertIn("| 1836-1860 | 25 | 7 | 2 | 22% | 3 | 2.33 | 0.67 | 3.00 |", report)
        # 1861-1862: FRA 1861, GBR 1862 = 2 country-years; the `tag=?` fire counts in the share, not the rate.
        self.assertIn("| 1861-1862 | 2 | 1 | 13 | 93% | 2 | 0.50 | 6.00 | 6.50 |", report)
        self.assertIn("| GBR | 0.24 + 0.08 (25%) | 0.50 + 4.50 (90%) | 0.26 + 0.41 (61%) |", report)
        self.assertIn("| te_x | 2 | 10 | 12 | 80.0% |", report)
        self.assertIn("| a | 7 | 0 | 7 | 87.5% |", report)
        by_tag = C.tabulate(read, tags=["FRA"], edges=[1836, 1850])
        self.assertIn("the countries asked for", by_tag)
        self.assertIn("| FRA | 0.07 + 0.00 (0%) | 0.00 + 0.23 (100%) |", by_tag)
        self.assertNotIn("| GBR |", by_tag)

    def test_health(self):
        self.assertIn("No `TE_EFC` line", C.tabulate(C.read_lines(["[12:00:00][x.cpp:1]: nothing"])))
        only_mod = C.tabulate(C.read_lines([fire("m", "te_x.1", "GBR", "May 1, 1840")]))
        self.assertIn("No vanilla event fired", only_mod)
        clean = C.tabulate(C.read_lines([fire("m", "te_x.1", "GBR", "May 1, 1840"),
                                         fire("v", "a.1", "GBR", "May 1, 1840")]))
        self.assertIn("**Health: OK**", clean)
        undated = C.tabulate(C.read_lines(["x: TE_EFC side=v id=a.1", "x: TE_EFC side=m id=te_x.2"] * 2))
        self.assertIn("No fire carries a date", undated)
        self.assertIn("| te_x | 2 |", undated)

    def test_sources_follow_and_command_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            logs = Path(tmp) / "logs"
            logs.mkdir()
            # The generations of a logs folder are read oldest first: debug.2.log, debug.1.log, debug.log.
            (logs / "debug.2.log").write_text("\n".join(LOG[:8]) + "\n")
            (logs / "debug.1.log").write_text("\n".join(LOG[8:12]) + "\n")
            (logs / "debug.log").write_text("\n".join(LOG[12:]) + "\n")
            (logs / "error.log").write_text(fire("v", "a.1", "GBR", "May 1, 1900") + "\n")
            self.assertEqual([p.name for p in C.log_generations(logs)], ["debug.2.log", "debug.1.log", "debug.log"])
            self.assertEqual(len(C.read_sources([logs]).fires), 24)
            capture = Path(tmp) / "kept" / "capture.log"
            # A follower starts at the live file (older generations may be another game's): start it first.
            copied = C.follow(logs, capture, polls=2, sleep=lambda _s: None)
            kept = capture.read_text().splitlines()
            self.assertEqual(copied, len(kept))
            self.assertTrue(all(C.TAG in line or C.GAP_MARKER in line for line in kept))
            self.assertEqual(len(C.read_sources([capture]).fires), len(C.read_lines(LOG[12:]).fires))
            capture = Path(tmp) / "whole.log"
            capture.write_text("\n".join(LOG) + "\n")
            out = Path(tmp) / "report.md"
            self.assertEqual(C.main(["tabulate", str(capture), "--periods", "1836,1861", "--tags", "GBR,FRA",
                                     "--out", str(out)]), 0)
            self.assertIn("| 1861-1862 | 2 | 1 | 13 | 93% |", out.read_text())
            self.assertEqual(C.main(["tabulate", str(Path(tmp) / "missing.log")]), 2)


if __name__ == "__main__":
    unittest.main()
