"""save_country_probe.py --movements, --journal and --institutions (#1825; scripts/analysis/save_politics_probe.py).

One small world, written as a binary gamestate and as a plain-text save, so each test reads both and they must agree."""

import json
import struct
import unittest
from pathlib import Path

from test_save_country_probe import (
    _SAVES,
    country, database, hours, modifier_block, run_probe, state, state_db, string, text_variables, tok, var_block,
    write_save,
)

import save_politics_probe as politics  # noqa: E402  (on the path by test_save_country_probe)

EQ, OPEN, CLOSE = tok(0x0001), tok(0x0003), tok(0x0004)
MINERS, FARMERS = 7, 8
LABOR, SIKHS, CALM = 20, 0x01000015, 22
PROGRESS = {"te_term": 1.5}


def field(key, body):
    return tok(key) + EQ + body


def u32(n):
    return struct.pack("<HI", 0x0014, n)


def f64(raw):
    return struct.pack("<Hq", 0x0167, raw)


def flag(on):
    return struct.pack("<HB", 0x000E, on)


def date(*day):
    return struct.pack("<Hi", 0x000C, hours(*day))


def rec(rid, *fields):
    return u32(rid) + EQ + OPEN + b"".join(fields) + CLOSE


def pop(rid, kind, workforce, dependents, sid, backing, strength):
    parts = [field(0x00E1, string(kind))]
    parts += [field(0x2FD5, f64(workforce))] if workforce else []
    parts += [field(0x573A, f64(dependents)), field(0x2819, u32(sid))]
    if backing:
        parts.append(field(0x5F73, OPEN + b"".join(u32(m) + EQ + f64(n) for m, n in backing.items()) + CLOSE))
    parts.append(field(0x5368, f64(strength)))
    return rec(rid, *parts)


def movement(rid, owner, kind, activism, extra=(), identity=b""):
    return rec(rid, field(0x2840, u32(owner)), field(0x00DB, OPEN + field(0x00E1, string(kind)) + identity + CLOSE),
               field(0x0CF8, date(1870, 9, 27)), field(0x2E9E, f64(round(activism * 100000))), *extra)


def entry(rid, owner, kind, active, *extra):
    return rec(rid, field(0x00E1, string(kind)), *([field(0x2840, u32(owner))] if owner is not None else []),
               field(0x2AB2, flag(active)), field(0x4F0A, date(1895, 11, 7)), field(0x4F11, f64(0)),
               field(0x4F15, f64(0)), *extra)


def binary_world(level=3, bar=306.5):
    bars = field(0x5EF9, OPEN + OPEN + field(0x00E1, string("a_bar")) + field(0x02D2, f64(round(bar * 100000)))
                 + CLOSE + CLOSE)
    ended = OPEN + field(0x00E1, string("je_past")) + field(0x06B5, date(1840, 4, 15)) + field(0x6441, u32(1)) \
        + field(0x05E9, string("je_past_failure")) + CLOSE
    journal = database(0x4F0F, entry(1, None, "je_world", 1, var_block(PROGRESS), bars,
                                     field(0x6199, OPEN + u32(6) + u32(5) + CLOSE)),
                       entry(2, 5, "je_home", 1, modifier_block(["te_mod"])), entry(3, 5, "je_never", 0))
    # the endings sit beside the database, inside the manager's own block
    journal = journal[: -len(CLOSE)] + field(0x5517, OPEN + u32(5) + EQ + OPEN + ended + CLOSE + CLOSE) + CLOSE
    blob = b"".join([
        database(0x3160, pop(MINERS, "miners", 100, 300, 1, {LABOR: 40, SIKHS: 10}, 50),
                 pop(FARMERS, "farmers", 300, 900, 2, {}, 150), pop(9, "clerks", 0, 5, 1, {}, 0)),
        country(5, "AAA"), country(6, "BBB"),
        state_db(state(1, "STATE_A", 5), state(2, "STATE_B", 5)),
        database(0x4F43, rec(4, field(0x4F3E, string("institution_schools")), field(0x52D6, u32(level)),
                             field(0x006B, u32(4)), field(0x4F3F, f64(62104)), field(0x2840, u32(5))),
                 rec(5, field(0x4F3E, string("institution_police")), field(0x52D6, u32(1)), field(0x2840, u32(6)))),
        journal,
        database(0x555F, movement(LABOR, 5, "movement_labor", 0.8, [field(0x4EFE, tok(0x4EFD)), field(0x4386, u32(9))]),
                 movement(SIKHS, 5, "movement_religious_minority", 0.5, [field(0x4EFE, tok(0x2FBC))],
                          field(0x27E3, string("sikh"))),
                 movement(CALM, 6, "movement_labor", 0.0)),
    ])
    return Path(write_save([], [blob], date=(1900, 1, 1)))


def text_world(level=3):
    def block(name, records, after=""):
        body = "".join(f"{rid}={{\n{text}}}\n" for rid, text in records)
        return f"{name}={{\n\tdatabase={{\n{body}2000=none\n\t}}\n{after}}}\n"

    ended = ('\tconcluded_journal_entries={\n\t\t5={ {\n\t\t\t\ttype=je_past\n\t\t\t\tdate=1840.4.15\n\t\t\t\toutcome=1\n'
             '\t\t\t\tdesc="je_past_failure"\n\t\t\t} }\n\t}\n')
    support = f"\tpolitical_movement_support={{\n\t\t{LABOR}=40\n\t\t{SIKHS}=10\n\t}}\n"
    text = "SAV0100politics\nmeta_data={\n\tversion=\"1.15.3\"\n}\ndate=1900.1.1\n"
    text += block("pops", [
        (MINERS, f"\ttype=miners\n\tworkforce=100\n\tdependents=300\n\tlocation=1\n{support}\tpolitical_strength=50\n"),
        (FARMERS, "\ttype=farmers\n\tworkforce=300\n\tdependents=900\n\tlocation=2\n\tpolitical_strength=150\n"),
        (9, "\ttype=clerks\n\tdependents=5\n\tlocation=1\n")])
    text += block("country_manager", [(5, '\tdefinition="AAA"\n'), (6, '\tdefinition="BBB"\n')])
    text += block("states", [(1, "\tcountry=5\n"), (2, "\tcountry=5\n")])
    text += block("institutions", [
        (4, f"\tinstitution=institution_schools\n\tinvestment={level}\n\ttarget=4\n\tgrowth=0.62104\n\tcountry=5\n"),
        (5, "\tinstitution=institution_police\n\tinvestment=1\n\tcountry=6\n")])
    common = "\tdate_added=1895.11.7\n\tbaseline_value=0\n\tgoal_value=0\n"
    timed = "\ttimed_modifiers={\n\t\tmodifiers={ {\n\t\t\t\tid=0\n\t\t\t\tmodifier=te_mod\n\t\t\t} }\n\t}\n"
    text += block("journal_entry_manager", [
        (1, f"\ttype=je_world\n\tactive=yes\n{common}{text_variables(PROGRESS)}\tinvolved_countries={{ 6 5 }}\n"
            "\tprogress_bars={ {\n\t\t\ttype=a_bar\n\t\t\tvalue=306.5\n\t\t} }\n"),
        (2, f"\ttype=je_home\n\tcountry=5\n\tactive=yes\n{common}{timed}"),
        (3, f"\ttype=je_never\n\tcountry=5\n\tactive=no\n{common}")], ended)

    def move(owner, kind, activism, extra="", people=""):
        return (f"\tcountry={owner}\n\tidentity={{\n\t\ttype={kind}\n{people}\t}}\n\tstart_date=1870.9.27\n"
                f"\tradicalism={activism}\n{extra}")

    text += block("political_movement_manager", [
        (LABOR, move(5, "movement_labor", 0.8, "\tmanaged_status=suppressed\n\tcivil_war=9\n")),
        (SIKHS, move(5, "movement_religious_minority", 0.5, "\tmanaged_status=promoted\n", "\t\treligion=sikh\n")),
        (CALM, move(6, "movement_labor", 0))])
    path = Path(_SAVES.name) / "politics_text.v3"
    path.write_text(text, encoding="utf-8")
    return path


class PoliticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.worlds = {"binary": binary_world(), "text": text_world()}

    def each(self, kind, **filters):
        """(format, save, records shown, inactive ones left out) for both formats."""
        for name, path in self.worlds.items():
            save = politics.PoliticsSave(path, kind)
            with self.subTest(name):
                self.assertEqual(save.warnings, [])
                self.assertEqual(save.format, name)
                self.assertEqual(save.date, "1900.1.1")
                yield (save, *politics.select(save, politics.PoliticsFilters(**filters)))

    def test_both_formats_read_the_same(self):
        for kind in politics.KINDS:
            with self.subTest(kind):
                a, b = (politics.PoliticsSave(p, kind) for p in self.worlds.values())
                self.assertEqual(a.rows, b.rows)
                self.assertEqual(a.concluded, b.concluded)

    def test_a_movement_s_backers_are_summed_from_the_pops(self):
        for _save, recs, _ in self.each("movements", owners=["AAA"]):
            labor, sikhs = recs   # most active first
            self.assertEqual((labor["type"], labor["activism"], labor["stage"]), ("movement_labor", 0.8, "militant"))
            self.assertEqual((labor["backers"], labor["backers_share"]), (40, 0.1))   # of 400 at work in both states
            self.assertEqual((labor["strength"], labor["strength_share"]), (20.0, 0.1))   # 40 of the 100 miners' 50
            self.assertEqual((labor["managed"], labor["civil_war"], labor["since"]), ("suppressed", 9, "1870.9.27"))
            self.assertEqual((sikhs["of"], sikhs["managed"], sikhs["stage"]), ("sikh", "promoted", "protesting"))
            self.assertIsNone(sikhs["civil_war"])

    def test_a_movement_with_no_backers_is_still_a_row(self):
        for _save, recs, _ in self.each("movements", owners=["BBB"], type_re="labor"):
            self.assertEqual([(r["backers"], r["backers_share"], r["stage"]) for r in recs], [(0, 0.0, "passive")])

    def test_institutions_have_their_level_and_where_it_is_going(self):
        for _save, recs, _ in self.each("institutions"):
            self.assertEqual([(r["tag"], r["type"], r["level"], r["target"], r["progress"]) for r in recs],
                             [("AAA", "institution_schools", 3, 4, 0.621), ("BBB", "institution_police", 1, None, None)])

    def test_an_entry_of_no_country_is_read_with_its_variables(self):
        for _save, recs, _ in self.each("journal", owners=["none"]):
            self.assertEqual([r["type"] for r in recs], ["je_world"])
            self.assertEqual(recs[0]["vars"], PROGRESS)
            self.assertEqual(recs[0]["bars"], {"a_bar": 306.5})
            self.assertEqual(recs[0]["involved"], ["AAA", "BBB"])

    def test_inactive_entries_are_counted_and_endings_kept(self):
        for save, recs, quiet in self.each("journal", owners=["AAA"]):
            self.assertEqual([(r["type"], r["modifiers"]) for r in recs], [("je_home", ["te_mod"])])
            self.assertEqual(quiet, 1)
            self.assertEqual(save.concluded, [{"owner": 5, "tag": "AAA", "type": "je_past", "date": "1840.4.15",
                                               "outcome": 1, "desc": "je_past_failure"}])


class PoliticsCommandTests(unittest.TestCase):
    def run_ok(self, *argv):
        got = run_probe(*argv)
        return got[1] if isinstance(got, tuple) else got

    def test_the_flags_print_and_write_json(self):
        path = text_world()
        self.assertIn("80.0%", self.run_ok(path, "--movements"))
        self.assertIn("institution_schools", self.run_ok(path, "--institutions", "--type", "schools"))
        out = self.run_ok(path, "--journal", "^je_(world|past)$")
        self.assertIn("no country je_world #1", out)
        self.assertIn("te_term = 1.5", out)
        self.assertIn("je_past_failure", out)
        self.assertNotIn("te_term", self.run_ok(path, "--journal", "je_world", "--var", "other"))
        data = json.loads(self.run_ok(path, "--institutions", "--json"))
        self.assertEqual([r["level"] for r in data["institutions"]], [3, 1])

    def test_diff_names_what_changed(self):
        out = self.run_ok("--diff", binary_world(), binary_world(level=4), "--institutions")
        self.assertIn("AAA institution_schools\n     level: 3 -> 4", out)
        self.assertIn("2 institutions compared: 1 changed, 0 gone, 0 new", out)
        out = self.run_ok("--diff", binary_world(), binary_world(bar=310), "--journal", "je_world")
        self.assertIn("bar a_bar: 306.5 -> 310", out)

    def test_one_kind_at_a_time_and_only_its_own_flags(self):
        for argv in (("--movements", "--institutions"), ("--movements", "--var", "x"), ("--journal", "x", "--type", "y"),
                     ("--institutions", "--tag", "AAA"), ("--diff", "a.v3", "--movements")):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                self.run_ok(*argv)


if __name__ == "__main__":
    unittest.main()
