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

The plain-text reader is pinned on PLAIN_SAVE below, hand-built on 2026-11-29 in the layout of the debug-mode save of
that night's AI game (1.15.2; 205 MB, /mnt/d/vic3te-data/pa-second-pass/run1/save/run1_1882.v3): the records it
must read, the ones it must leave out, and the engine's own quirks (a record at column 0, `} {` between entries, a
zero with no identity, a negative value as its 64-bit two's complement, a brace inside quotes).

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


def text_var(name, kind="value", identity=None, **extra):
    """One entry of a plain-text variables block, as the engine writes it."""
    lines = [f"\t\t\tflag={name}", "\t\t\ttick=0", "\t\t\tdata={", f"\t\t\t\ttype={kind}"]
    lines += [f"\t\t\t\t{k}={v}" for k, v in extra.items()]
    if identity is not None:
        lines.append(f"\t\t\t\tidentity={identity}")
    return "\n".join(lines + ["\t\t\t}"])


def text_vars(*entries, lists=""):
    """A record's `variables={ }`: its entries joined by the engine's `} {`, then any lists."""
    body = "\n\t\t} {\n".join(entries)
    return f"\tvariables={{\n\t\tdata={{ {{\n{body}\n\t\t}} }}\n{lists}\t}}\n"


PLAIN_SAVE = (
    "SAV0100c0103046000007b9\nmeta_data={\n\tgame_date=1882.9.16\n\tname=\"Belgium\"\n}\n"
    "date=1882.9.16\n"
    "variables={\n\tdata={ {\n"
    + "\n\t\t} {\n".join([text_var("te_pa_world_factor", identity=266907),
                            text_var("headlines_tech_acquired", "technology", key='"ironclad_tech"'),
                            text_var("te_pa_sc_hq_done", "boolean", 1)])
    + "\n\t\t} }\n}\n"
    # a section the reader skips, with a record and a te_pa_ variable of the same shape
    "pops={\n\tdatabase={\n0={\n" + text_vars(text_var("te_pa_init", identity=100000)) + "}\n\t}\n}\n"
    "country_manager={\n\tdatabase={\n"
    "26={\n\tdefinition=\"BEL\"\n\tbudget={\n\t\tweekly={ 1 2 }\n\t}\t\tmoney=5\n"
    + text_vars(text_var("te_pa_q_in", identity=200000), text_var("te_other", identity=100000),
                # the actor chassis S4's mirrors: the labor movement's, whose movement is alive, and the liberal
                # movement's, whose is gone (written in month 1882 x 12 + 3, six months before the save)
                text_var("te_pa_mam_month_movement_labor", identity=1882 * 12 * 100000 + 900000),
                text_var("te_pa_mam_month_movement_liberal", identity=1882 * 12 * 100000 + 300000)) + "}\n"
    "27={\n\tdefinition=\"FRA\"\n" + text_vars(text_var("te_other", identity=100000)) + "}\n"
    "28=none\n"
    "\t}\n}\n"
    "states={\n\tdatabase={\n"
    "476={\n\tcountry=26\n" + text_vars(text_var("te_pa_c1_str", identity=10000000),
                                        text_var("te_pa_c1_trouble", identity=4000000),
                                        text_var("te_other", identity=100000))
    + "\tregion=\"STATE_WALLONIA\"\n}\n"
    "477={\n\tcountry=27\n" + text_vars(text_var("te_other", identity=100000)) + "\tregion=\"STATE_ILE\"\n}\n"
    "\t}\n}\n"
    "companies={\n\tdatabase={\n"
    "0={\n\tcountry=26\n\tcompany_type=company_john_cockerill\n\tstate_region=STATE_WALLONIA\n"
    + text_vars(
        text_var("te_pa_init", identity=100000),
        text_var("te_pa_goal", identity=500000),
        text_var("te_pa_funds", identity=954885704),
        text_var("te_pa_case_left"),  # a zero: no identity
        text_var("te_pa_posture", identity=2 ** 64 - 100000),  # -1
        text_var("te_pa_row", "container", 36),
        text_var("te_pa_exec", "com", 134220787),
        text_var("te_pa_seat", "state", 476),
        text_var("te_pa_bet_ig", "ig", 91),
        text_var("te_pa_side_flag", "flag", flag='"industrialists"'),
        text_var("te_pa_off", "boolean"),  # false: no identity
        lists=("\t\tlist={ {\n\t\t\t\tname=\"te_pa_cn_rival_firms\"\n"
               "\t\t\t\titem={\n\t\t\t\t\ttype=company\n\t\t\t\t\tidentity=34\n\t\t\t\t}\n"
               "\t\t\t\titem={\n\t\t\t\t\ttype=company\n\t\t\t\t}\n"
               "\t\t\t\tduration={ 1 0=0 }\n\t\t\t} }\n"))
    + "\tname=\"a {brace} in quotes\"\n\tprosperity=41.14254\n}\n"
    "1={\n\tcountry=27\n\tcompany_type=company_dmc\n" + text_vars(text_var("prestige_good_x", "boolean", 1)) + "}\n"
    "2=none\n"
    "\t}\n}\n"
    # the actor chassis S4: a movement actor (a record on the movement), a movement without one, and one of another
    # country; the identity block holds the type, as the 1900 fixture saves it
    "political_movement_manager={\n\tdatabase={\n"
    "83886080={\n\tcharacters={ 167774453 }\n\tideology=ideology_labor_movement\n\tcountry=26\n"
    "\tidentity={\n\t\ttype=movement_labor\n\t}\n\tstart_date=1880.1.1\n"
    + text_vars(text_var("te_pa_init", identity=100000), text_var("te_pa_kind", identity=200000),
                text_var("te_pa_funds", identity=123456000), text_var("te_pa_turns", identity=300000),
                text_var("te_pa_cond", identity=2 ** 64 - 100000), text_var("te_pa_ma_sup_last", identity=12000),
                text_var("te_pa_inc_dues_y", identity=50000000), text_var("te_pa_exec", "com", 77),
                text_var("te_mvp_serial", identity=400000))
    + "}\n"
    "1={\n\tcountry=26\n\tidentity={\n\t\ttype=movement_royalist_constitutional\n\t}\n"
    + text_vars(text_var("te_mvp_serial", identity=200000)) + "}\n"
    "2={\n\tcountry=27\n\tidentity={\n\t\ttype=movement_liberal\n\t}\n}\n"
    "\t}\n}\n"
    "script_container_manager={\n\tdatabase={\n"
    "36={\n" + text_vars(text_var("te_pa_r_firm", "company"), text_var("te_pa_r_goal", identity=500000))
    + "\tparent={\n\t\ttype=ctry\n\t\tidentity=26\n\t}\n\ttags={ \"te_pa_row\" }\n}\n"
    "37={\n" + text_vars(text_var("te_hist_i", identity=100000))
    + "\tparent={\n\t\ttype=ctry\n\t\tidentity=26\n\t}\n\ttags={ \"te_hist\" }\n}\n"
    "38={\n" + text_vars(text_var("te_pa_l_verb", identity=4400000)) + "\tparent={ type=ctry identity=27 }\n"
    "\ttags={ \"te_pa_ledger\" }\n}\n"
    "\t}\n}\n"
    "ai_regional_objective_manager={\n}\n"
)


def write_plain(text=PLAIN_SAVE, name="plain.v3"):
    path = Path(_DIR.name) / name
    path.write_bytes(text.encode("utf-8"))
    return path


class PlainTextTests(unittest.TestCase):
    """The plain-text reader on PLAIN_SAVE."""

    @classmethod
    def setUpClass(cls):
        cls.data = pss.load_input(write_plain())

    def test_a_plain_text_save_is_told_from_a_binary_one(self):
        self.assertTrue(pss.is_text_save(PLAIN_SAVE.encode()[:4096]))
        self.assertFalse(pss.is_text_save(write_v3(b"").read_bytes()[:4096]))
        self.assertFalse(pss.is_text_save(b"meta_data={\n}\n"))  # no SAV0 line: not a save's head

    def test_the_date_and_the_globals(self):
        self.assertEqual(self.data["date"], "1882.9.16")
        self.assertEqual(self.data["globals"], {"te_pa_world_factor": 2.66907, "te_pa_sc_hq_done": "yes"})
        self.assertEqual(self.data["warnings"], [])

    def test_a_company_reads_as_its_binary_twin(self):
        self.assertEqual(sorted(self.data["companies"]), ["0", "1"])
        first = self.data["companies"]["0"]
        self.assertEqual((first["type"], first["owner"], first["tag"]), ("company_john_cockerill", 26, "BEL"))
        v = first["vars"]
        self.assertEqual((v["te_pa_init"], v["te_pa_goal"], v["te_pa_funds"]), (1.0, 5.0, 9548.85704))
        self.assertEqual((v["te_pa_case_left"], v["te_pa_posture"]), (0.0, -1.0))
        self.assertEqual((v["te_pa_row"], v["te_pa_exec"], v["te_pa_seat"], v["te_pa_bet_ig"]),
                         ("container#36", "character#134220787", "state#476", "interest_group#91"))
        self.assertEqual((v["te_pa_side_flag"], v["te_pa_off"]), ("flag:industrialists", "no"))
        self.assertEqual(first["lists"], {"te_pa_cn_rival_firms": ["company#34", "company#0"]})
        self.assertEqual(self.data["companies"]["1"]["tag"], "FRA")

    def test_containers_countries_and_states_keep_only_the_system_s(self):
        self.assertEqual(sorted(self.data["containers"]), ["36", "38"])
        row = self.data["containers"]["36"]
        self.assertEqual((row["tag"], row["parent"], row["parent_kind"], row["parent_tag"]),
                         ("te_pa_row", 26, 0x333C, "BEL"))
        self.assertEqual(row["vars"], {"te_pa_r_firm": "company#0", "te_pa_r_goal": 5.0})
        self.assertEqual(self.data["containers"]["38"]["parent_tag"], "FRA")  # a parent block on one line
        self.assertEqual(self.data["countries"]["BEL"]["vars"]["te_pa_q_in"], 2.0)
        self.assertEqual(sorted(self.data["countries"]), ["BEL"])
        self.assertEqual(self.data["states"], {"476": {
            "id": 476, "region": "STATE_WALLONIA", "owner": 26, "tag": "BEL",
            "vars": {"te_pa_c1_str": 100.0, "te_pa_c1_trouble": 40.0}, "lists": {}}})
        self.assertEqual(self.data["n_country_blocks"], 2)

    def test_movements_read_with_their_type_owner_and_record(self):
        """The actor chassis S4: every political movement, its type from the identity block, te_pa_ variables only."""
        m = self.data["movements"]
        self.assertEqual(sorted(m), ["1", "2", "83886080"])
        labor = m["83886080"]
        self.assertEqual((labor["type"], labor["owner"], labor["tag"]), ("movement_labor", 26, "BEL"))
        self.assertEqual((labor["vars"]["te_pa_init"], labor["vars"]["te_pa_kind"], labor["vars"]["te_pa_funds"]),
                         (1.0, 2.0, 1234.56))
        self.assertEqual(labor["vars"]["te_pa_exec"], "character#77")
        self.assertNotIn("te_mvp_serial", labor["vars"])
        self.assertEqual((m["1"]["vars"], m["2"]["type"], m["2"]["tag"]), ({}, "movement_liberal", "FRA"))
        self.assertEqual([a["id"] for a, _ in pss.movement_actors(self.data)], [83886080])

    def test_a_mirror_whose_movement_is_gone_waits(self):
        # the labor mirror's movement is an actor; the liberal mirror's is gone (France's liberal movement is not
        # Belgium's), written six months before the save's month
        self.assertEqual(pss.month_index("1882.9.16"), 1882 * 12 + 9)
        self.assertEqual(pss.waiting_mirrors(self.data), [("BEL", "movement_liberal", 6)])

    def test_the_movement_table_reads_it(self):
        r = dict(pss.movement_readings(self.data))
        self.assertEqual(r["Political movements (with a record)"], "3 (1)")
        self.assertEqual((r["By type"], r["Most in one country"]), ("labor 1", "1 (BEL)"))
        self.assertEqual(r["Condition at the last turn (growing / steady / weakening)"], "0 / 0 / 1")
        self.assertEqual(r["With a voice (te_pa_exec)"], "1 (100%)")
        self.assertEqual((r["Funds"], r["Dues, the year to the last turn (te_pa_inc_dues_y)"]),
                         ("1,235 / 1,235 / 1,235 / 1,235 / 1,235", "500 / 500 / 500 / 500 / 500"))
        self.assertEqual((r["Records waiting (a mirror, no movement of its type)"], r["Months waited"]),
                         ("1", "6 / 6 / 6 / 6 / 6"))
        rows = pss.movement_rows(self.data, "BEL")
        self.assertEqual(rows[0][:7], ["labor", 83886080, "3", "0.1200", "weakening", "Tolerated", "yes"])
        # Organizations A1a: a movement actor with no stage is no organization; one with a stage reads its stage and
        # militancy
        self.assertEqual((r["Organizations (a stage)"], r["Stage (Moderate / Militant / Underground / Armed)"]),
                         ("0", "0 / 0 / 0 / 0"))
        self.assertEqual(rows[0][-2:], ["-", "-"])
        data = dict(self.data, movements={k: dict(m, vars=dict(m["vars"])) for k, m in self.data["movements"].items()})
        data["movements"]["83886080"]["vars"].update({"te_pa_stage": 3, "te_pa_mil": 56.25, "te_pa_org_cw": 1})
        r2 = dict(pss.movement_readings(data))
        self.assertEqual((r2["Organizations (a stage)"], r2["Stage (Moderate / Militant / Underground / Armed)"],
                          r2["In their movement's uprising"]), ("1", "0 / 0 / 1 / 0", "1"))
        self.assertEqual(pss.movement_rows(data, "BEL")[0][-2:], ["Underground", "56.2"])
        header, csv_rows = pss.movement_csv_rows([("p", self.data)])
        self.assertEqual(header[:4], ["save", "id", "tag", "type"])
        self.assertEqual(csv_rows[0][:4], ["p", 83886080, "BEL", "movement_labor"])

    def test_a_type_held_twice_in_a_country_is_named_hostable_apart_from_keyed(self):
        """The actor chassis S4's review: the mirror is keyed by type, so a type a country holds two movements of must
        never be hosted. The fixture holds one of each type in a country; a second labor movement in Belgium (a
        hostable type) and two religious minorities in France (excluded) are added to it."""
        hostable = pss.hostable_types()
        self.assertIn("movement_labor", hostable)
        for mtype in ("movement_religious_minority", "movement_cultural_minority", "movement_slave_revolt",
                      "movement_muslim_nationalist", "movement_hindu_nationalist"):
            self.assertNotIn(mtype, hostable)
        none = {"hostable": [], "keyed_or_excluded": []}
        self.assertEqual(pss.types_held_twice(self.data, hostable), none)
        self.assertEqual(dict(pss.movement_readings(self.data, hostable))[
            "Types held twice in a country (hostable / keyed or excluded)"], "0 / 0")
        data = dict(self.data, movements=dict(self.data["movements"]))
        for mid, owner, tag, mtype in ((5, 26, "BEL", "movement_labor"), (6, 27, "FRA", "movement_religious_minority"),
                                       (7, 27, "FRA", "movement_religious_minority")):
            data["movements"][str(mid)] = {"id": mid, "type": mtype, "owner": owner, "tag": tag, "vars": {}}
        # and a liberal movement of a second country tagged FRA (the fixture's France holds one): a country is its
        # id, not its tag
        data["movements"]["8"] = {"id": 8, "type": "movement_liberal", "owner": 99, "tag": "FRA", "vars": {}}
        twice = pss.types_held_twice(data, hostable)
        self.assertEqual(twice, {"hostable": [{"tag": "BEL", "owner": 26, "type": "movement_labor",
                                               "ids": [5, 83886080]}],
                                 "keyed_or_excluded": [{"tag": "FRA", "owner": 27, "type": "movement_religious_minority",
                                                        "ids": [6, 7]}]})
        self.assertEqual(dict(pss.movement_readings(data, hostable))[
            "Types held twice in a country (hostable / keyed or excluded)"], "1 / 1")
        self.assertEqual(pss.held_twice_lines(data, hostable), [
            "Types held twice in a country, hostable (expect none): 1", "  BEL (26) labor x2 (5, 83886080)",
            "Types held twice in a country, keyed or excluded: 1", "  FRA (27) religious_minority x2 (6, 7)"])
        # the command prints the lines under the table, and --json writes the field
        out, extract = io.StringIO(), Path(_DIR.name) / "twice.json"
        with contextlib.redirect_stdout(out):
            self.assertEqual(pss.main([str(write_plain()), "--movements", "--json", str(extract)]), 0)
        self.assertIn("Types held twice in a country, hostable (expect none): 0", out.getvalue())
        self.assertEqual(json.loads(extract.read_text(encoding="utf-8"))["movement_types_held_twice"], none)

    def test_an_extract_from_before_the_movements_reads_none(self):
        old = {k: v for k, v in self.data.items() if k != "movements"}
        self.assertEqual((pss.movement_actors(old), pss.waiting_mirrors(old)), ([], [("BEL", "movement_labor", 0),
                                                                                  ("BEL", "movement_liberal", 6)]))
        self.assertEqual(dict(pss.movement_readings(old))["Political movements (with a record)"], "0 (0)")

    def test_the_table_reads_it(self):
        r = dict(pss.readings(self.data, 77877))
        self.assertEqual((r["Date"], r["World factor (global te_pa_world_factor)"]), ("1882.9.16", "2.67"))
        self.assertEqual(r["Firms (countries with firms)"], "1 (1)")
        self.assertEqual(r["§ 9: firms seeking Dominance"], "1 (100%)")
        self.assertEqual(r["Concessions (at 100)"], "1 (1)")
        self.assertEqual(r["Ledger lines (patronage 44 / campaign 43)"], "1 (1 / 0)")

    def test_a_save_without_the_databases_warns_and_reads_empty(self):
        data = pss.load_input(write_plain("SAV0100c0103046000007b9\nmeta_data={\n}\ndate=1836.1.1\n", "bare.v3"))
        self.assertEqual((data["date"], data["companies"], data["globals"]), ("1836.1.1", {}, {}))
        self.assertEqual(len(data["warnings"]), 5)
        self.assertIn("no company database", " ".join(data["warnings"]))

    def test_the_command_takes_one(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(pss.main([str(write_plain())]), 0)
        self.assertRegex(out.getvalue(), r"World factor \(global te_pa_world_factor\) +\| 2\.67")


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

    def test_globals_are_read_only_at_depth_0(self):
        self.assertEqual(pss.read_globals(self.blob), {})  # the cut's first variables block is a company's
        head = tscp.variable_block({"te_pa_world_factor": 2.66907, "te_other": 1})
        path = write_v3(head + self.blob, name="globals.v3")
        self.assertEqual(pss.load_input(path)["globals"], {"te_pa_world_factor": 2.66907})

    def test_a_v3_save_reads_the_same_with_its_countries_and_date(self):
        country = tscp.country(26, "BEL", variables={"te_pa_q_in": 2, "other_var": 1})
        path = write_v3(country + self.blob)
        data = pss.load_input(path)
        self.assertEqual(data["date"], "1882.9.1")
        self.assertEqual(data["companies"]["0"]["tag"], "BEL")
        self.assertEqual(data["containers"]["44"]["parent_tag"], "BEL")
        self.assertEqual(data["countries"]["BEL"]["vars"], {"te_pa_q_in": 2.0})
        self.assertEqual(data["companies"]["1"]["vars"], pss.load_input(FIXTURE)["companies"]["1"]["vars"])

    def test_movements_decode_from_a_binary_gamestate(self):
        """The actor chassis S4: 0x555f's records as the 1.15.3 autosave of 2026-12-01 lays them out (owner 0x2840,
        identity 0x00db = { 0x00e1 = "<type>" }, variables 0x0555), each read as the plain-text twin reads it."""
        def movement(mid, owner, mtype, variables):
            body = tscp.tok(0x2A0E) + tscp.EQ + tscp.string("ideology_labor_movement")
            body += tscp.tok(pss.KEY_OWNER) + tscp.EQ + tscp.U32 + struct.pack("<I", owner)
            body += (tscp.tok(pss.KEY_VAL) + tscp.EQ + tscp.OPEN + tscp.tok(pss.KEY_KIND) + tscp.EQ
                     + tscp.string(mtype) + tscp.CLOSE)
            body += tscp.var_block(variables)
            return tscp.U32 + struct.pack("<I", mid) + tscp.EQ + tscp.OPEN + body + tscp.CLOSE

        blob = tscp.database(0x555F, movement(83886080, 26, "movement_labor", {"te_pa_init": 1, "te_pa_funds": 1234.56,
                                                                                "te_mvp_serial": 4}),
                             movement(1, 27, "movement_liberal", {"te_mvp_serial": 2}))
        warnings = []
        got = pss.read_movements(blob, {26: "BEL", 27: "FRA"}, warnings)
        self.assertEqual(warnings, [])
        self.assertEqual(got["83886080"], {"id": 83886080, "type": "movement_labor", "owner": 26, "tag": "BEL",
                                           "vars": {"te_pa_init": 1.0, "te_pa_funds": 1234.56}})
        self.assertEqual((got["1"]["type"], got["1"]["tag"], got["1"]["vars"]), ("movement_liberal", "FRA", {}))
        self.assertEqual(pss.read_movements(b"\x00\x00" * 8, {}, warnings), {})
        self.assertIn("no political-movement database", warnings[0])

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
    # Cartels: six, three at 100 (99.96 counts), four at 80 or more; the one at 20 unproven, the one at 80 unpaid.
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
    fs[16]["vars"]["te_pa_pr_again"] = 1150.0  # answered on protection (#2741)
    fs[17]["vars"].update({"te_pa_pr_again": 1160.0, "te_pa_gp_until": 1250.0})  # backed: a pledge runs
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
        self.assertEqual(self.r["§ 9: firms answered on protection (te_pa_pr_again) / pledges running "
                                "(te_pa_gp_until)"], "2 (8%) / 1 (4%)")
        self.assertEqual(self.r["§ 9: petitions for protection seen (any of the four above 0)"], "yes")

    def test_petitions_seen_by_the_answer_mark_alone(self):
        """#2741: the AI's petitions roll out of the ledgers; a firm's te_pa_pr_again still shows one was answered."""
        data = hand_built()
        for c in data["containers"].values():
            c["vars"].pop("te_pa_l_kind", None)
        for c in data["countries"].values():
            c["vars"].pop("te_pa_move_kind", None)
        r = dict(pss.readings(data, 77877))
        self.assertEqual(r["§ 9: petitions for protection (in ledgers / under way)"], "0 / 0")
        self.assertEqual(r["§ 9: petitions for protection seen (any of the four above 0)"], "yes")
        for f in data["companies"].values():
            f["vars"].pop("te_pa_pr_again", None)
            f["vars"].pop("te_pa_gp_until", None)
        r = dict(pss.readings(data, 77877))
        self.assertEqual(r["§ 9: firms answered on protection (te_pa_pr_again) / pledges running "
                           "(te_pa_gp_until)"], "0 (0%) / 0 (0%)")
        self.assertEqual(r["§ 9: petitions for protection seen (any of the four above 0)"], "no")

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
        # pa7: an unproven cartel (the fixture's te_pa_cartel_known 0, a save from before pa7, read in its place) and a
        # secret regulator, counted apart
        self.assertEqual(self.r["Unproven cartels (no suit can be brought yet)"], "1")
        self.assertEqual(self.r["Secret regulators (captured, the state doesn't know)"], "1")

    def test_market_power_and_money(self):
        self.assertEqual(self.r["Market Power: read on"], "4 firms")
        self.assertEqual(self.r["Market Power"], "0.1 / 0.4 / 0.5 / 0.5 / 0.9")
        self.assertEqual(self.r["Market Power 0.5 or more / 0.4 or more"], "2 (50%) / 3 (75%)")
        self.assertEqual(self.r["  untradeable output (Reach 1)"], "1")
        self.assertEqual(self.r["Headquarters found / its state is the seat"], "4 / 2")
        self.assertEqual(self.r["Income over the last turn-year, of firms with any"], "400 / 400 / 400 / 400 / 400")
        self.assertEqual(self.r["Firms that bought points over the last turn-year"], "1 (4%)")

    def test_the_raw_readings_show_only_where_a_save_holds_them(self):
        # the hand-built save predates them: neither line
        self.assertFalse([k for k in self.r if "raw" in k])
        data = hand_built()
        companies = sorted(data["companies"].values(), key=lambda c: c["id"])
        advs = (-0.58, -0.3, -0.1, -0.05, 0.0, 0.05, 0.1, 0.19, 0.2, 0.25)
        for c, x in zip(companies, advs):
            c["vars"]["te_pa_export_adv"] = x
            c["vars"]["te_pa_world_share"] = abs(x) / 2
        r = dict(pss.readings(data, 77877, ends=(-0.1, 0.2)))
        adv = r["  trade advantage, raw: min / p10 / p25 / p50 / p75 / p90 / p95 / max; full / nothing"]
        self.assertEqual(adv, "-0.58 / -0.3 / -0.1 / 0.05 / 0.19 / 0.2 / 0.25 / 0.25; "
                              "2 (20%) at +0.2 or more / 3 (30%) at -0.1 or less")
        self.assertTrue(r["  world share, raw: min / p10 / p25 / p50 / p75 / p90 / p95 / max"].startswith("0 / "))
        # beside a save without them, the line still shows, in its place, '-' where it is missing
        text = pss.readings_table([("old", self.data), ("new", data)], 77877)
        labels = [line.split("|")[0].strip() for line in text.splitlines()]
        row = next(line for line in text.splitlines() if "trade advantage, raw" in line)
        self.assertEqual([c.strip() for c in row.split("|")][1], "-")
        self.assertEqual(labels.index("untradeable output (Reach 1)") + 1, labels.index(
            "trade advantage, raw: min / p10 / p25 / p50 / p75 / p90 / p95 / max; full / nothing"))

    def test_the_checkout_gives_the_trade_advantage_ends(self):
        self.assertEqual(pss.adv_ends(), (-0.1, 0.3))
        self.assertEqual(pss.adv_ends(Path("/nonexistent")), pss.ADV_ENDS_DEFAULT)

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

    def test_the_power_table(self):
        """P1 of the 2026-12-03 play-test notes: a firm's Market Power parts and its eight goals' pressure x weight."""
        data = hand_built()
        data["companies"]["0"]["vars"].update({
            "te_pa_own_levels": 150.0, "te_pa_in_levels": 120.0, "te_pa_held_levels": 100.0, "te_pa_mkt_levels": 200.0,
            "te_pa_hold_capped": 1.0,
            "te_pa_hold_shared": 0.0, "te_pa_imp_share": 0.0, "te_pa_reach_world": 0.5, "te_pa_world_share": 0.25,
            "te_pa_p_dominance": 50.0, "te_pa_w_dominance": 1.15, "te_pa_s_dominance": 72.5,
            "te_pa_p_law": 60.0, "te_pa_w_law": 1.2, "te_pa_s_law": 72.0})
        rows = pss.power_rows(data, "AAA")
        self.assertEqual(len(rows), 15)
        self.assertEqual(len(rows[0]), len(pss.POWER_HEADER))
        first = dict(zip(pss.POWER_HEADER, rows[0]))
        self.assertEqual((first["firm"], first["goal"]), ("t0", "Dominance"))
        self.assertEqual((first["own"], first["in"], first["held"], first["mkt"], first["capped"]),
                         ("150", "120", "100", "200", "1"))
        self.assertEqual(first["cartel/ceil"], "100/60")
        self.assertEqual((first["hold"], first["power"], first["reach"]), ("0.10", "0.10", "1.00"))
        self.assertEqual(first["world (share)"], "0.50 (0.250)")
        self.assertEqual(first["adv (raw)"], "- (-)")
        self.assertEqual(first["dom"], "50x1.15=72")
        self.assertEqual(first["law"], "60x1.20=72")
        self.assertEqual(first["inp"], "-")
        # a save from before P1 holds no held levels, nor a count in the market; t6 holds no cartel
        second = dict(zip(pss.POWER_HEADER, rows[1]))
        self.assertEqual((second["held"], second["in"]), ("-", "-"))
        self.assertEqual(dict(zip(pss.POWER_HEADER, next(r for r in rows if r[0] == "t6")))["cartel/ceil"], "-")
        self.assertEqual(pss.power_rows(data, "CCC"), [])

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

    def test_power_needs_a_tag(self):
        code, text = self.run_main(self.path, "--tag", "AAA", "--power")
        self.assertEqual(code, 0)
        self.assertIn("AAA's Market Power and goals in hand", text)
        self.assertIn("held", text)
        code, text = self.run_main(self.path, "--power")
        self.assertEqual(code, 0)
        self.assertNotIn("Market Power and goals", text)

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
