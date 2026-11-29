"""Tests for scripts/analysis/pa_save_scan.py (Private Actors balance readings from saves, #2159).

Two halves. The readers are pinned on real bytes: test_fixtures/pa_save_scan/rome1882_cut.bin is a gamestate cut
on 2026-11-29 from the owner's 1882 game (a 1.15.2 binary save, 2026-11-28; 165 MB of gamestate) by a script on
save_country_probe.py's decoder (/mnt/d/vic3te-data/pa-second-pass/r5/scan/cut_fixture.py on the owner's archive
drive). It holds, in this order: the company database's opening bytes (81 5c 01 00 03 00 ab 05 01 00 03 00), its
first two records, ids 0 and 1 (company_john_cockerill and company_dmc), byte for byte except that six large blocks
the reader never reads are left out (keys 0x6097, 0x6098, 0x6099, 0x609a, 0x609c and 0x609d, about 39 KB a record),
two closing braces; then the script-container database's opening bytes (53 65 01 00 03 00 ab 05 01 00 03 00), the
one container the first company's te_pa_row names (id 44, its row on the tab) byte for byte, and two closing
braces. 27 KB, with no country or state records: the tests that need a country add one built by
test_save_country_probe.py's helper. The figures asserted below are the save's own, as the reader reads them.

The table is pinned on a hand-built extract of 25 firms whose every reading is counted by hand.

Run: .venv/bin/python -m pytest test_pa_save_scan.py -q
"""

import contextlib
import csv
import io
import json
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
sys.path.insert(0, str(ROOT))

import pa_save_scan as pss  # noqa: E402
import test_save_country_probe as tscp  # noqa: E402

FIXTURE = ROOT / "test_fixtures" / "pa_save_scan" / "rome1882_cut.bin"
_DIR = tempfile.TemporaryDirectory(prefix="te_test_pa_scan_")


def tearDownModule():
    _DIR.cleanup()


def write_v3(gamestate, date=(1882, 9, 1), name="save.v3"):
    """A binary .v3 around `gamestate`: the 24-byte header, then a zip of it and a meta holding the date."""
    buf = io.BytesIO()
    stamp = b"\x45\x32" + tscp.EQ + tscp.I32 + struct.pack("<i", tscp.hours(*date))
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("gamestate", gamestate)
        archive.writestr("meta", stamp)
    path = Path(_DIR.name) / name
    path.write_bytes(b"SAV01030deadbeef00005ba\n" + buf.getvalue())
    return path


class FixtureReadTests(unittest.TestCase):
    """The company and container readers on the bytes cut from the 1882 save."""

    @classmethod
    def setUpClass(cls):
        cls.blob = FIXTURE.read_bytes()
        cls.warnings = []
        cls.companies = pss.read_companies(cls.blob, {26: "BEL"}, cls.warnings)
        cls.containers = pss.read_containers(cls.blob, {26: "BEL"}, cls.warnings)

    def test_the_fixture_stays_small(self):
        self.assertLess(FIXTURE.stat().st_size, 50_000)

    def test_both_companies_decode(self):
        self.assertEqual(self.warnings, [])
        self.assertEqual(sorted(self.companies), ["0", "1"])
        first, second = self.companies["0"], self.companies["1"]
        self.assertEqual((first["type"], first["owner"], first["tag"]), ("company_john_cockerill", 26, "BEL"))
        self.assertEqual((second["type"], second["owner"], second["tag"]), ("company_dmc", 5, None))
        self.assertEqual(len(first["vars"]), 165)
        self.assertEqual(len(second["vars"]), 173)

    def test_script_values_keep_five_decimals(self):
        v = self.companies["0"]["vars"]
        self.assertEqual(v["te_pa_funds"], 9548.85704)
        self.assertEqual(v["te_pa_conn"], 11.54101)
        self.assertEqual((v["te_pa_goal"], v["te_pa_reason"], v["te_pa_cartel"]), (5.0, 51.0, 100.0))
        self.assertEqual(v["te_pa_case_left"], 0.0)  # a zero is saved with no value
        self.assertEqual(self.companies["1"]["vars"]["te_pa_press"], 19.0)

    def test_references_read_by_kind(self):
        v = self.companies["0"]["vars"]
        self.assertEqual(v["te_pa_row"], "container#44")
        self.assertEqual(v["te_pa_seat"], "state#476")
        self.assertEqual(v["te_pa_bet_ig"], "interest_group#91")
        self.assertTrue(v["te_pa_exec"].startswith("character#"))
        self.assertEqual(self.companies["0"]["lists"], {"te_pa_cn_rival_firms": ["company#34"]})
        self.assertEqual(self.companies["1"]["lists"], {"te_pa_cn_rival_firms": ["company#26", "company#22"]})

    def test_the_row_container_decodes_and_names_its_firm_back(self):
        self.assertEqual(sorted(self.containers), ["44"])
        row = self.containers["44"]
        self.assertEqual((row["tag"], row["parent"], row["parent_kind"], row["parent_tag"]),
                         ("te_pa_row", 26, 0x333C, "BEL"))
        self.assertEqual(len(row["vars"]), 95)
        # Company id 0 is saved with no value: read as company#0, the firm whose te_pa_row this is.
        self.assertEqual(row["vars"]["te_pa_r_firm"], "company#0")
        self.assertEqual(row["vars"]["te_pa_r_funds"], self.companies["0"]["vars"]["te_pa_funds"])

    def test_a_container_of_another_tag_is_left_out(self):
        self.assertEqual(pss.read_containers(self.blob, {}, [], prefix="te_hist"), {})

    def test_a_gamestate_without_the_databases_warns(self):
        warnings = []
        self.assertEqual(pss.read_companies(b"\x00\x00" * 8, {}, warnings), {})
        self.assertEqual(pss.read_containers(b"\x00\x00" * 8, {}, warnings), {})
        self.assertEqual(len(warnings), 2)
        self.assertIn("no company database", warnings[0])

    def test_extract_of_the_raw_gamestate(self):
        data = pss.load_input(FIXTURE)
        self.assertEqual(sorted(data["companies"]), ["0", "1"])
        self.assertEqual((data["countries"], data["states"], data["date"]), ({}, {}, "?"))
        self.assertTrue(any("no state database" in w for w in data["warnings"]))
        self.assertEqual(len(pss.firms(data)), 2)

    def test_a_v3_save_reads_the_same_with_its_countries_and_date(self):
        country = tscp.country(26, "BEL", variables={"te_pa_q_in": 2, "other_var": 1})
        path = write_v3(country + self.blob)
        data = pss.load_input(path)
        self.assertEqual(data["date"], "1882.9.1")
        self.assertEqual(data["companies"]["0"]["tag"], "BEL")
        self.assertEqual(data["containers"]["44"]["parent_tag"], "BEL")
        self.assertEqual(data["countries"]["BEL"]["vars"], {"te_pa_q_in": 2.0})
        self.assertEqual(data["companies"]["1"]["vars"], pss.load_input(FIXTURE)["companies"]["1"]["vars"])

    def test_json_written_reads_back(self):
        out = Path(_DIR.name) / "extract.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pss.main([str(FIXTURE), "--json", str(out)]), 0)
        again = pss.load_input(out)
        self.assertEqual(again["companies"], json.loads(json.dumps(pss.load_input(FIXTURE)["companies"])))


def firm(cid, tag, goal, **vs):
    """A company record of the extract's shape: te_pa_init, its goal, and `vs` as te_pa_<name>."""
    v = {"te_pa_init": 1.0, "te_pa_goal": float(goal), "te_pa_stand": 50.0, "te_pa_ladder_bold": 50.0}
    v.update({f"te_pa_{k}": x for k, x in vs.items()})
    return {"id": cid, "type": f"company_t{cid}", "owner": {"AAA": 1, "BBB": 2}[tag], "tag": tag, "vars": v,
            "lists": {}}


def ledger(kid, parent, verb, kind=None):
    vs = {"te_pa_l_verb": float(verb), "te_pa_l_known": 1.0}
    if kind is not None:
        vs["te_pa_l_kind"] = float(kind)
    return {"id": kid, "tag": "te_pa_ledger", "parent": parent, "vars": vs, "lists": {}}


def hand_built():
    """25 firms of AAA (15) and BBB (10); the readings each test asserts are counted from this by hand."""
    goals = [5] * 10 + [1] * 8 + [8] * 6 + [6]
    fs = [firm(i, "AAA" if i < 15 else "BBB", g) for i, g in enumerate(goals)]
    # Cartels: six, three at 100 (99.96 counts), four at 80 or more; the one at 20 is secret, the one at 80 unpaid.
    for i, s in zip((0, 1, 2, 3, 4, 5), (100.0, 100.0, 50.0, 20.0, 99.96, 80.0)):
        fs[i]["vars"].update({"te_pa_cartel": s, "te_pa_cartel_known": 1.0, "te_pa_cartel_ceil": 60.0,
                              "te_pa_cartel_st": 0.0})
    fs[3]["vars"]["te_pa_cartel_known"] = 0.0
    fs[5]["vars"]["te_pa_cartel_st"] = 1.0
    fs[0]["vars"]["te_pa_cartel_st"] = 2.0
    fs[6]["vars"]["te_pa_reg"] = 10.0  # never exposed: secret
    # Presses: four, two at 100.
    for i, s in zip((10, 11, 12, 13), (100.0, 30.0, 40.0, 100.0)):
        fs[i]["vars"]["te_pa_press"] = s
    fs[14]["vars"]["te_pa_charter"] = 1.0
    for i in (0, 7, 20):
        fs[i]["vars"]["te_pa_ladder_bold"] = 100.0
    for i in range(10, 25):
        fs[i]["vars"]["te_pa_stand"] = 50.0 + i
    fs[9]["vars"]["te_pa_stand"] = 49.99897  # drifted, not at the anchor
    for i, p in zip((0, 1, 2, 3), (0.1, 0.4, 0.5, 0.9)):
        fs[i]["vars"].update({"te_pa_power": p, "te_pa_hold": p, "te_pa_reach": 1.0, "te_pa_hq_state": "state#7",
                              "te_pa_seat_hq": 1.0 if i < 2 else 0.0})
    fs[3]["vars"]["te_pa_reach_local"] = 1.0
    fs[0]["vars"].update({"te_pa_inc_ret_y": 300.0, "te_pa_inc_rent_y": 100.0, "te_pa_out_points_y": 50.0,
                          "te_pa_funds": 2000.0, "te_pa_g_out_good": 2.0, "te_pa_reason": 51.0, "te_pa_cn_n": 1.0})
    for f in fs:
        f["vars"]["te_pa_g_ver"] = 77877.0
    ledgers = [ledger(100 + n, 1, verb, kind) for n, (verb, kind) in
               enumerate([(30, 5), (30, 3), (44, None), (44, None), (44, None), (43, None)])]
    ledgers.append(ledger(200, 2, 44))
    rows = [{"id": 300, "tag": "te_pa_row", "parent": 1, "vars": {"te_pa_r_goal": 5.0}, "lists": {}}]
    states = {
        "7": {"id": 7, "vars": {"te_pa_c1_str": 100.0, "te_pa_c1_trouble": 70.0, "te_pa_c2_str": 30.0,
                                "te_pa_c2_trouble": 10.0, "te_pa_st_seat": 1.0}, "lists": {}},
        "8": {"id": 8, "vars": {"te_pa_c1_firm": "company#3", "te_pa_c1_str": 50.0, "te_pa_c1_trouble": 5.0},
              "lists": {}},
        "9": {"id": 9, "vars": {"te_pa_st_found_str": 40.0}, "lists": {}},
    }
    countries = {"AAA": {"id": 1, "tag": "AAA", "vars": {"te_pa_move_kind": 3.0}, "lists": {}},
                 "BBB": {"id": 2, "tag": "BBB", "vars": {"te_pa_move_kind": 5.0}, "lists": {}}}
    extra = firm(99, "AAA", 5)
    del extra["vars"]["te_pa_init"]  # a company the system has no record for: not a firm
    companies = {str(f["id"]): f for f in fs + [extra]}
    return {"date": "1882.9.1", "companies": companies, "containers": {str(c["id"]): c for c in ledgers + rows},
            "countries": countries, "states": states, "warnings": []}


class ReadingsTests(unittest.TestCase):
    """The table on the hand-built extract."""

    @classmethod
    def setUpClass(cls):
        cls.data = hand_built()
        cls.r = dict(pss.readings(cls.data, 77877))

    def test_firms_and_goals(self):
        self.assertEqual(self.r["Firms (countries with firms)"], "25 (2)")
        self.assertEqual(self.r["§ 9: firms seeking Dominance"], "10 (40%)")
        # 5% of 25 is 1.25: Labor Peace's one firm is under it.
        self.assertEqual(self.r["§ 9: goals held by at least 5% of firms"],
                         "3: Dominance 10, Cheaper Inputs 8, Survival 6")
        self.assertEqual(self.r["All goals"], "Dominance 10, Cheaper Inputs 8, Survival 6, Labor Peace 1")

    def test_the_section_9_readings(self):
        self.assertEqual(self.r["§ 9: firms with a cartel"], "6 (24%)")
        self.assertEqual(self.r["§ 9: presses at 100, of all presses"], "2 (50%)")
        self.assertEqual(self.r["§ 9: firms with Boldness 100"], "3 (12%) of 25 read")
        self.assertEqual(self.r["§ 9: firms with Standing exactly 50"], "9 (36%)")
        self.assertEqual(self.r["§ 9: petitions for protection (in ledgers / under way)"], "1 / 1")

    def test_by_holding(self):
        self.assertEqual(self.r["Cartel: holders"], "6 (24%)")
        self.assertEqual(self.r["Cartel: at 100 / 80 or more, of holders"], "3 (50%) / 4 (67%)")
        self.assertEqual(self.r["Cartel: strength"], "20 / 50 / 100 / 100 / 100")
        self.assertEqual(self.r["Cartel: ceiling"], "60 / 60 / 60 / 60 / 60")
        self.assertEqual(self.r["Cartel: unpaid / above its ceiling, last quarter"], "1 / 1")
        self.assertEqual(self.r["Press: holders"], "4 (16%)")
        self.assertEqual(self.r["Captured regulator: holders"], "1 (4%)")
        self.assertEqual(self.r["Laboratory: holders"], "0 (0%)")
        self.assertEqual(self.r["Laboratory: strength"], "-")
        self.assertEqual(self.r["Monopoly charters"], "1 (4%)")
        self.assertEqual(self.r["Secret holdings (cartel or regulator the state doesn't know of)"], "2")

    def test_market_power_and_money(self):
        self.assertEqual(self.r["Market Power: read on"], "4 firms")
        self.assertEqual(self.r["Market Power"], "0.1 / 0.4 / 0.5 / 0.5 / 0.9")
        self.assertEqual(self.r["Market Power 0.5 or more / 0.4 or more"], "2 (50%) / 3 (75%)")
        self.assertEqual(self.r["  untradeable output (Reach 1)"], "1")
        self.assertEqual(self.r["Headquarters found / its state is the seat"], "4 / 2")
        self.assertEqual(self.r["Income over the last turn-year, of firms with any"], "400 / 400 / 400 / 400 / 400")
        self.assertEqual(self.r["Firms that bought points over the last turn-year"], "1 (4%)")

    def test_concessions_and_the_ledger(self):
        self.assertEqual(self.r["Concessions (at 100)"], "3 (1)")
        self.assertEqual(self.r["Concessions at Trouble 60 or more"], "1")
        self.assertEqual(self.r["Ledger lines (patronage 44 / campaign 43)"], "7 (4 / 1)")
        self.assertEqual(self.r["Most patronage lines in one ledger"], "3 of 6")

    def test_generator_versions(self):
        self.assertEqual(self.r["Generator version (the firms' / this checkout's)"], "77877 / 77877")
        self.assertEqual(pss.version_warnings(self.data, 77877), [])
        self.assertIn("77877", pss.version_warnings(self.data, 12345)[0])

    def test_two_inputs_side_by_side(self):
        other = hand_built()
        for f in other["companies"].values():
            f["vars"]["te_pa_goal"] = 1.0
        text = pss.readings_table([("first", self.data), ("second", other)], 77877)
        header, row = text.splitlines()[0], next(line for line in text.splitlines() if "seeking Dominance" in line)
        self.assertEqual([c.strip() for c in header.split("|")], ["Reading", "first", "second"])
        self.assertEqual([c.strip() for c in row.split("|")][1:], ["10 (40%)", "0 (0%)"])

    def test_the_tag_table(self):
        rows = pss.firm_rows(self.data, "AAA", {2: "grain"})
        self.assertEqual(len(rows), 15)
        first = dict(zip(pss.FIRM_HEADER, rows[0]))
        self.assertEqual((first["firm"], first["goal"], first["why"], first["good"]), ("t0", "Dominance", "51", "grain"))
        self.assertEqual((first["power"], first["funds"], first["income"], first["conc"]), ("0.10", "2,000", "400", "1"))
        self.assertEqual(first["cartel"], "100/60")
        secret = dict(zip(pss.FIRM_HEADER, next(r for r in rows if r[0] == "t3")))
        self.assertEqual(secret["cartel"], "20/60*")
        self.assertEqual(dict(zip(pss.FIRM_HEADER, next(r for r in rows if r[0] == "t6")))["reg"], "10*")
        self.assertEqual(pss.firm_rows(self.data, "CCC", {}), [])

    def test_csv_rows(self):
        header, rows = pss.csv_rows([("a", self.data), ("b", self.data)])
        self.assertEqual(header[:4], ["save", "id", "tag", "type"])
        self.assertIn("te_pa_cartel_ceil", header)
        self.assertEqual(len(rows), 50)
        first = dict(zip(header, rows[0]))
        self.assertEqual((first["save"], first["id"], first["te_pa_cartel"], first["te_pa_press"]), ("a", 0, 100.0, ""))


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(_DIR.name) / "hand.json"
        self.path.write_text(json.dumps(hand_built()), encoding="utf-8")

    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pss.main([str(a) for a in argv])
        return code, out.getvalue()

    def test_labels_tag_and_csv(self):
        out_csv = Path(_DIR.name) / "firms.csv"
        code, text = self.run_main(f"before={self.path}", f"after={self.path}", "--tag", "BBB", "--csv", out_csv)
        self.assertEqual(code, 0)
        self.assertRegex(text.splitlines()[0], r"^Reading\s+\| before\s+\| after$")
        self.assertIn("BBB in before (1882.9.1)", text)
        with open(out_csv, newline="", encoding="utf-8") as handle:
            self.assertEqual(len(list(csv.reader(handle))), 51)

    def test_json_takes_one_input(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            pss.main([str(self.path), str(self.path), "--json", str(Path(_DIR.name) / "x.json")])

    def test_a_plain_text_save_says_so(self):
        path = Path(_DIR.name) / "plain.v3"
        path.write_bytes(b"SAV0100\nmeta_data={\n}\n")
        code, text = self.run_main(path)
        self.assertEqual(code, 1)
        self.assertIn("plain-text save", text)

    def test_split_label(self):
        self.assertEqual(pss.split_label("run1=/x/autosave.v3"), ("run1", Path("/x/autosave.v3")))
        self.assertEqual(pss.split_label("/x/rome1882.gamestate.bin"), ("rome1882", Path("/x/rome1882.gamestate.bin")))


class CheckoutTablesTests(unittest.TestCase):
    def test_the_checkout_names_goods_and_its_version(self):
        goods, version = pss.checkout_tables()
        self.assertTrue(goods)
        self.assertTrue(all(isinstance(n, int) and isinstance(k, str) for n, k in goods.items()))
        self.assertIsInstance(version, int)

    def test_custom_loc_table(self):
        text = ("\nte_pa_ledger_good = {\n\ttype = container\n\ttext = {\n\t\ttrigger = { var:te_pa_l_good ?= 1 }\n"
                "\t\tlocalization_key = grain\n\t}\n\ttext = {\n\t\ttrigger = { var:te_pa_l_good ?= 12 }\n"
                "\t\tlocalization_key = iron\n\t}\n}\n")
        self.assertEqual(pss.custom_loc_table(text, "te_pa_ledger_good", "te_pa_l_good"), {1: "grain", 12: "iron"})
        self.assertEqual(pss.custom_loc_table(text, "te_pa_ledger_law", "te_pa_l_law"), {})


if __name__ == "__main__":
    unittest.main()
