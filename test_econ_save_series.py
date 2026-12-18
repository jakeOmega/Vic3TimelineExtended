"""Tests for scripts/analysis/econ_save_series.py (the economy growth sim's save reader, issue #1034).

The reader decodes 1.14.5 and 1.15 binary saves from token numbers worked out by hand. A
wrong number doesn't crash anything: a field just stops resolving and reads as
absent, or a fixed-point value reads as a float and comes out as garbage. These
tests build the binary layout byte by byte and check the values come back out.
They need neither Victoria 3 nor a save.

Run: .venv/bin/python -m unittest test_econ_save_series -v
"""

import io
import json
import struct
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

from scripts.analysis import econ_save_series as S

EQ, OPEN, CLOSE = b"\x01\x00", b"\x03\x00", b"\x04\x00"
FX = S.FX_SCALE
_TMP = tempfile.TemporaryDirectory()


def tearDownModule():
    _TMP.cleanup()


# ---------------------------------------------------------------- binary tokens
def _tok(t):
    return struct.pack("<H", t)


def _fx(v):
    """A fixed-point value: token 0x0167 and the raw i64 (the value x 1e5)."""
    return _tok(0x0167) + struct.pack("<q", v)


def _u32(v):
    return _tok(0x0014) + struct.pack("<I", v)


def _i32(v):
    return _tok(0x000C) + struct.pack("<i", v)


def _i64(v):
    return _tok(0x029C) + struct.pack("<q", v)


def _str(text):
    raw = text.encode("latin1")
    return _tok(0x000F) + struct.pack("<H", len(raw)) + raw


def _kv(key, value):
    """`key = value`, or `key = { ... }` when value is a list of encoded items."""
    if isinstance(value, list):
        return _tok(key) + EQ + OPEN + b"".join(value) + CLOSE
    return _tok(key) + EQ + value


def _obj(items):
    """A bare `{ ... }` block (a queue element, a variable entry)."""
    return OPEN + b"".join(items) + CLOSE


def _block(country_id, items, tag=None):
    """`<u32 id> = { ... }` at offset 0; with a tag, the definition comes first, as in real saves."""
    head = [_kv(0x07DD, _str(tag))] if tag else []
    return _u32(country_id) + EQ + OPEN + b"".join(head + items) + CLOSE


def _variable(name, value):
    wrap = _kv(0x00E1, _tok(0x02D2)) + _kv(0x00DB, _i64(round(value * FX)))
    return _obj([_kv(0x0384, _str(name)), _kv(0x00F0, [wrap])])


def _ring(values, index, count, hours=60599496, rate=28):
    channel = _obj([_kv(0x06B5, _i32(hours)), _kv(0x020C, _i32(index)), _kv(0x06EE, [_fx(v) for v in values])])
    return _kv(0x3F16, [_kv(0x3F14, _i32(rate)), _kv(0x045A, _i32(count)), _kv(0x3F15, [_i32(0) + EQ + channel])])


def _element(state, speed=None, base=None):
    items = [_kv(0x00E1, _str("building_food_industry")), _kv(0x01B7, _u32(state)), _kv(0x2D93, _fx(100 * FX))]
    if speed is not None:
        items += [_kv(0x2E77, _fx(round(speed * FX))), _kv(0x59A1, _fx(round(base * FX)))]
    return _obj(items)


WORKFORCE = {"clerks": 300, "laborers": 500, "peasants": 1000}


def _country_items(ring=((100, 110, 120), 3, 5214), states=(7, 8), rate=28):
    """pop_statistics, budget, a gdp ring, two queues, states and two variables."""
    prof = [_i32(15)] + [_i32(S.PROFESSIONS.index(n)) + EQ + _fx(v) for n, v in WORKFORCE.items()]
    pop_stats = _kv(0x330D, [
        _kv(0x573C, _fx(3000)), _kv(0x573D, _fx(800)), _kv(0x573E, _fx(20)),
        _kv(0x5743, _fx(600)), _kv(0x5744, _fx(1000)), _kv(0x5745, _fx(200)),
        _kv(0x574C, prof),
    ])
    budget = _kv(0x3171, [
        _kv(0x3776, _fx(52940356)), _kv(0x5B51, _fx(1913236)), _kv(0x56C3, _fx(4148939733557)),
        _kv(0x33C7, _fx(-168782502625)),
        _kv(0x52D6, [_str("building_food_industry") + EQ + _fx(1142632009),
                     _str("building_textile_mill") + EQ + _fx(4628114067)]),
    ])
    values, index, count = ring
    gov = _kv(0x5720, [_kv(0x567F, [_element(7, 40, 40), _element(8)])])
    private = _kv(0x5721, [_kv(0x567F, [_element(7, 35, 30)])])
    variables = _kv(0x0555, [_kv(0x00F0, [_variable("prior_construction_scaling", 0.666),
                                          _variable("unrelated", 2.0)])])
    return [budget, _ring([v * FX for v in values], index, count, rate=rate), variables, pop_stats,
            _kv(0x09CD, [_u32(s) for s in states]), gov, private]


def _synthetic_country(cid=4, tag="FRA", **kw):
    return _block(cid, _country_items(**kw), tag=tag)


# ---------------------------------------------------------------- save files
def _tmp_file(data, name="save.v3"):
    path = Path(tempfile.mkdtemp(dir=_TMP.name)) / name
    path.write_bytes(data)
    return path


def _zip(entries):
    """Deflated, as the game writes them: a stored text meta would show `meta_data={` to is_text_save's sniff."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
    return buf.getvalue()


def _tmp_binary_save(version="1.14.5", gamestate=b""):
    """A 24-byte SAV0105 header, then a zip holding a text `meta` and the gamestate."""
    meta = ('meta_data={\n\tversion="%s"\n}\n' % version).encode()
    return _tmp_file(b"SAV0105" + b"0" * 16 + b"\n" + _zip({"gamestate": gamestate, "meta": meta}))


def _tmp_sav0103(meta, gamestate=b""):
    """An autosave layout: the meta sits between the header and the zip, its length in header chars 15..23."""
    head = b"SAV0103" + b"0" * 8 + b"%08x" % len(meta) + b"\n"
    return _tmp_file(head + meta + _zip({"gamestate": gamestate}))


def _binary_meta(version):
    raw = version.encode()
    return _kv(0x55AD, [_kv(0x058F, _i32(1))]) + _tok(0x00EE) + EQ + _tok(0x000F) + struct.pack("<H", len(raw)) + raw


# ---------------------------------------------------------------- Task 1
class TestTokens(unittest.TestCase):
    def test_fx_value_is_fixed_point(self):
        blob = _block(4, [_kv(0x3171, [_kv(0x56C3, _fx(123456789))])])
        rec = S.country_record(blob, 0)
        self.assertAlmostEqual(rec["investment_pool"], 1234.56789)

    def test_ring_unwrapped(self):
        self.assertEqual(S.unwrap_ring([5, 6, 3, 4], index=6, count=4), [3, 4, 5, 6])

    def test_ring_not_wrapped(self):
        self.assertEqual(S.unwrap_ring([1, 2, 3], index=3, count=5214), [1, 2, 3])

    def test_ring_exactly_full(self):
        self.assertEqual(S.unwrap_ring([1, 2, 3, 4], index=4, count=4), [1, 2, 3, 4])

    def test_rebuilt_prefix(self):
        """1.15 (#2361): at every load the player's weekly ring is rebuilt as a monthly history written four times
        over, then real weekly samples follow."""
        months = [m for month in (10, 20, 30, 40) for m in [month] * 4]
        self.assertEqual(S.rebuilt_prefix(months + [41, 42, 43]), 16)
        self.assertEqual(S.rebuilt_prefix(months), 16)
        self.assertEqual(S.rebuilt_prefix(months[2:] + [41, 42]), 14)       # a wrapped ring cut the first run short
        self.assertEqual(S.rebuilt_prefix(months[4:] + [41, 42]), 0)        # three runs, two changes: no proof
        # A GDP that stood still is no history: 1.14.5 rings open with 12 to 16 equal weeks, and a
        # one-province country's can hold hundreds (LAH 428 and SAF 884 in the owner's 1.14.5 saves).
        self.assertEqual(S.rebuilt_prefix([7] * 12 + [8, 9, 10]), 0)
        self.assertEqual(S.rebuilt_prefix([7] * 15 + [8, 9, 10]), 0)
        self.assertEqual(S.rebuilt_prefix([7] * 428 + [8] * 8 + [9, 10]), 0)
        self.assertEqual(S.rebuilt_prefix([7] * 8 + months[4:] + [41]), 20)   # two months alike, inside a history
        self.assertEqual(S.rebuilt_prefix([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]), 0)  # a 1.14.5 ring
        self.assertEqual(S.rebuilt_prefix([]), 0)
        self.assertEqual(S.rebuilt_prefix([5, 5]), 0)

    def test_rebuilt_history_in_record(self):
        ring = [m for month in (10, 20, 30, 40) for m in [month] * 4] + [41, 42]
        rec = S.country_record(_synthetic_country(ring=(ring, 18, 5214)), 0)
        self.assertEqual((rec["gdp_rebuilt_samples"], rec["gdp"]), (16, 42.0))
        monthly = S.country_record(_synthetic_country(ring=(ring, 18, 1216), rate=120), 0)
        self.assertEqual(monthly["gdp_rebuilt_samples"], 0)    # only the player's weekly ring is rebuilt
        self.assertEqual(S.country_record(_synthetic_country(), 0)["gdp_rebuilt_samples"], 0)
        old = S.country_record(_synthetic_country(ring=(ring, 18, 5214)), 0, rebuilt_history=False)
        self.assertEqual(old["gdp_rebuilt_samples"], 0)        # a 1.14.5 ring is never rebuilt, whatever it holds

    def test_country_record_fields(self):
        blob = _synthetic_country()   # pop_statistics, budget, a 3-sample gdp ring, two queues
        rec = S.country_record(blob, 0)
        self.assertEqual(rec["workforce"], rec["salaried"] + rec["subsisting"] + rec["unemployed"])
        self.assertEqual(rec["points_weekly"], {"government": 40.0, "private": 35.0})
        self.assertEqual(rec["active_projects"], {"government": 1, "private": 1})
        self.assertEqual(rec["queued_projects"], {"government": 2, "private": 1})
        self.assertEqual(rec["per_project_cap"], 40.0)
        self.assertEqual(rec["gdp_weekly"][-1], rec["gdp"])

    def test_country_record_values(self):
        rec = S.country_record(_synthetic_country(), 0)
        self.assertEqual(rec["tag"], "FRA")
        self.assertEqual(rec["population"], 3820)
        self.assertEqual(rec["workforce"], 1800)
        self.assertEqual((rec["salaried"], rec["subsisting"], rec["unemployed"]), (600, 1000, 200))
        self.assertEqual(list(rec["workforce_by_profession"]), list(S.PROFESSIONS))
        self.assertEqual(rec["workforce_by_profession"]["peasants"], 1000)
        self.assertEqual(rec["workforce_by_profession"]["slaves"], 0)
        self.assertEqual(rec["gdp_weekly"], [100.0, 110.0, 120.0])
        self.assertEqual(rec["gdp_week_index"], 3)
        self.assertAlmostEqual(rec["base_wage"], 529.40356)
        self.assertAlmostEqual(rec["average_productivity"], 19.13236)
        self.assertAlmostEqual(rec["investment_pool"], 41489397.33557)
        self.assertAlmostEqual(rec["pool_spend_weekly"], 1687825.02625)   # stored as the pool's (negative) change
        self.assertEqual(rec["investment_by_type"],
                         {"building_food_industry": 11426.32009, "building_textile_mill": 46281.14067})
        self.assertEqual(rec["states"], [7, 8])
        self.assertEqual(rec["variables"], {"prior_construction_scaling": 0.666, "te_mon_gdp_last_year": None})

    def test_wrapped_ring_in_record(self):          # Review Focus 3: an early save and a wrapped one
        rec = S.country_record(_synthetic_country(ring=((5, 6, 3, 4), 6, 4)), 0)
        self.assertEqual(rec["gdp_weekly"], [3.0, 4.0, 5.0, 6.0])
        self.assertEqual(rec["gdp"], 6.0)

    def test_ring_rate_reported(self):
        """1.15 (#2361): only the player's ring is weekly (28 ticks); every other country's is monthly (120)."""
        self.assertEqual(S.country_record(_synthetic_country(), 0)["gdp_sample_ticks"], 28)
        rec = S.country_record(_synthetic_country(ring=((5, 6, 7), 3, 1216), rate=120), 0)
        self.assertEqual((rec["gdp_sample_ticks"], rec["gdp_weekly"], rec["gdp"]), (120, [5.0, 6.0, 7.0], 7.0))

    def test_partial_block_has_absent_sections(self):   # R8: a budget-only block
        rec = S.country_record(_block(4, [_kv(0x3171, [_kv(0x56C3, _fx(1))])]), 0)
        self.assertIsNone(rec["tag"])
        for key in ("population", "workforce", "salaried", "subsisting", "unemployed", "gdp", "gdp_week_index",
                    "base_wage", "per_project_cap"):
            self.assertIsNone(rec[key], key)
        for key in ("workforce_by_profession", "points_weekly", "active_projects", "queued_projects"):
            self.assertEqual(rec[key], {}, key)
        self.assertEqual(rec["gdp_weekly"], [])
        self.assertEqual(rec["states"], [])
        self.assertEqual(rec["variables"], {"prior_construction_scaling": None, "te_mon_gdp_last_year": None})
        self.assertEqual(rec["investment_by_type"], {})

    def test_empty_block(self):
        rec = S.country_record(_block(4, []), 0)
        self.assertIsNone(rec["investment_pool"])
        self.assertEqual(rec["investment_by_type"], {})


class TestSupported(unittest.TestCase):
    def test_text_save_unsupported(self):
        p = _tmp_file(b"SAV0100" + b"0" * 17 + b"meta_data={")
        with self.assertRaises(S.UnsupportedSave):
            S.check_supported(p)

    def test_old_version_unsupported(self):
        p = _tmp_binary_save(version="1.13.9")
        with self.assertRaises(S.UnsupportedSave):
            S.check_supported(p)

    def test_supported_version_passes(self):
        p = _tmp_binary_save(version="1.14.5")
        S.check_supported(p)
        self.assertEqual(S.save_version(p), "1.14.5")

    def test_1_15_passes(self):
        """#2361: the token map was checked on 1.15.3 saves, so the 1.15 line is read."""
        for version in ("1.15.3", "1.15.1", "1.15.0"):
            S.check_supported(_tmp_binary_save(version=version))
        p = _tmp_sav0103(_binary_meta("1.15.3"))            # an autosave: binary meta before the zip
        self.assertEqual(S.save_version(p), "1.15.3")
        S.check_supported(p)

    def test_unvalidated_versions_refused(self):
        """A later release line is refused until someone checks it, and 1.14 is 1.14.5 alone."""
        for version in ("1.16.0", "1.150.1", "1.14.50", "1.14.6", "2.1.15."):
            with self.assertRaises(S.UnsupportedSave, msg=version) as caught:
                S.check_supported(_tmp_binary_save(version=version))
            self.assertIn("validated on 1.14.5 and 1.15 only", str(caught.exception))

    def test_binary_meta_version_token(self):
        """Real binary meta has no ASCII `version`: the string sits under token 0x00ee."""
        p = _tmp_sav0103(_binary_meta("1.14.5"))
        self.assertEqual(S.save_version(p), "1.14.5")
        S.check_supported(p)

    def test_sav0103_meta_before_zip(self):
        p = _tmp_sav0103(b'meta_data={ version="1.14.4" }')
        self.assertEqual(S.save_version(p), "1.14.4")
        with self.assertRaises(S.UnsupportedSave):
            S.check_supported(p)

    def test_no_zip_unsupported(self):
        p = _tmp_file(b"SAV0105" + b"0" * 16 + b"\n" + b"not a zip at all")
        with self.assertRaises(S.UnsupportedSave):
            S.check_supported(p)

    def test_zip_without_gamestate_unsupported(self):
        meta = b'meta_data={ version="1.14.5" }'
        p = _tmp_file(b"SAV0105" + b"0" * 16 + b"\n" + _zip({"meta": meta}))
        with self.assertRaises(S.UnsupportedSave):
            S.check_supported(p)


# ---------------------------------------------------------------- Task 2 helpers
def _pop(pid, ptype, wf, state, workplace=None, dep=0, wages=0, welfare=0, location_first=True):
    """One pop record. Real saves write workforce and dependents before the location, and the
    workplace (a building id) after it; with location_first=False the location comes after the
    workplace, which only a full parse finds. 0x573b, which is not employment, is written as
    the whole workforce to show it is ignored."""
    budget = _kv(0x4EED, [_fx(round(wages * FX)), _fx(0), _fx(0), _fx(round(welfare * FX))] + [_fx(0)] * 9)
    loc = _kv(0x2819, _u32(state))
    counts = [_kv(0x2FD5, _fx(wf))] if wf else []
    counts += [_kv(0x573A, _fx(dep))] if dep else []
    place = [_kv(0x27DD, _i32(1))] + ([_kv(0x330B, _u32(workplace))] if workplace is not None else [])
    place += [_kv(0x573B, _fx(wf))]
    items = [_kv(0x00E1, _str(ptype))] + counts + ([loc] + place if location_first else place + [loc])
    return _block(pid, items + [budget])


def _pops(rows):
    """rows: (type, workforce, employed, state[, keywords for _pop]).

    The game keeps a pop's employed and unemployed workers in two pops: the employed
    one has a workplace (and takes the wages and dependents), the other has none (and
    takes the welfare). Peasants are one pop with a workplace (a subsistence farm).
    """
    out, pid = [], 1000
    for row in rows:
        ptype, wf, emp, state = row[:4]
        kw = dict(row[4]) if len(row) > 4 else {}
        welfare = kw.pop("welfare", 0)
        parts = [(wf, 1, kw)] if ptype == "peasants" else [(emp, 1, kw), (wf - emp, None, {"welfare": welfare})]
        for size, workplace, extra in parts:
            if size:
                out.append(_pop(pid, ptype, size, state, workplace=workplace, **extra))
                pid += 1
    return b"".join(out)


def _building(bid, btype, levels, state, staffing, employees, sales, cost, pms):
    items = [_kv(0x27F8, _str(btype)), _kv(0x3A52, _i32(levels)), _kv(0x01B7, _u32(state)),
             _kv(0x32ED, _fx(round(staffing * FX))), _kv(0x5607, _fx(employees)),
             _kv(0x2D15, _fx(round(cost * FX))), _kv(0x5606, _fx(round(sales * FX))),
             _kv(0x5925, [_str(pm) for pm in pms])]
    return _block(bid, items)


def _blob_with_countries(ids, extra=b""):
    """A country block per id (tags A00, A01, ...; country 4 is FRA), then pops and buildings for states 7-9."""
    tags = {cid: "FRA" if cid == 4 else "A%02d" % i for i, cid in enumerate(ids)}
    blocks = b"".join(_synthetic_country(cid, tags[cid], states=(7, 8) if cid == 4 else (20 + cid,)) for cid in ids)
    pops = _pops([("peasants", 1000, 0, 7, {"dep": 500}), ("laborers", 500, 300, 7, {"wages": 30.0}),
                  ("clerks", 100, 100, 8, {"wages": 20.0, "location_first": False}),
                  ("laborers", 200, 0, 9, {"welfare": 4.0})])
    buildings = (_building(5001, "building_textile_mill", 3, 7, 2.5, 300, 900.0, 400.0, ["pm_a", "pm_b"])
                 + _building(5002, "building_textile_mill", 2, 8, 2.0, 100, 500.0, 200.0, ["pm_a", "pm_c"])
                 + _building(5003, "building_food_industry", 1, 9, 1.0, 0, 0.0, 0.0, ["pm_d"]))
    return blocks + pops + buildings + extra


def _run_cli(paths, *args):
    out = io.StringIO()
    with redirect_stdout(out):
        rc = S.main([str(p) for p in paths] + list(args))
    return rc, out.getvalue()


def _owner(tag, population, gdp_values, index, points=(30.0, 10.0), pool=8.0):
    """An owner's country record, with the fields build_dataset reads, as a JSON-loaded extract holds it."""
    return {"tag": tag, "population": population, "gdp_weekly": list(gdp_values), "gdp": gdp_values[-1],
            "gdp_week_index": index, "states": [], "points_weekly": {"government": points[0], "private": points[1]},
            "pool_spend_weekly": pool, "investment_by_type": {"building_textile_mill": 5.0}, "per_project_cap": 40.0,
            "variables": {"prior_construction_scaling": 0.5, "te_mon_gdp_last_year": None},
            "acquired_techs": ["t1", "t2"], "land_law": "law_serfdom", "base_wage": 1.0}


def _mill(levels, state, pms, employees=100, sales=500.0, cost=200.0):
    return {"type": "building_textile_mill", "levels": levels, "state": state, "staffing": float(levels),
            "employees": employees, "goods_sales": sales, "goods_cost": cost, "pms": list(pms)}


def _part(population=2000, state=7, extra_state=None):
    """A slice part: one state's pops and two textile mills in it (and an empty second state if asked)."""
    pops = {str(state): {"population": population, "workforce": 1500, "peasants": 1000, "employed": 300,
                         "unemployed": 200, "wages_weekly": 30.0, "welfare_weekly": 0.0}}
    if extra_state is not None:
        pops[str(extra_state)] = {"population": 100, "workforce": 60, "peasants": 0, "employed": 50, "unemployed": 10,
                                  "wages_weekly": 5.0, "welfare_weekly": 1.0}
    return {"states": pops, "buildings": [_mill(3, state, ["pm_a", "pm_b"], 300, 900.0, 400.0),
                                         _mill(2, state, ["pm_a", "pm_c"])]}


def _extract(date, owners, cores, whole=None, playthrough="c480d386-0000-0000-0000-000000000000"):
    """A per-save extract as extract() writes it, JSON-loaded (string keys).

    owners: {id: country record}; cores: {core id: (name, owner id, owner share, part)}; whole: country 4's part.
    """
    out = {"save": f"s_{date}.v3", "date": date, "version": "1.14.5", "playthrough": playthrough,
           "countries": {str(c): r for c, r in owners.items()}, "whole": {}, "core": {},
           "world": {"gdp": 1000.0, "population": 99999}, "warnings": []}
    for cid, (name, owner_id, share, part) in cores.items():
        out["core"][str(cid)] = {"name": name, "state_ids": sorted(int(s) for s in part["states"]),
                                 "owner_id": owner_id, "owner_share": share, **part}
    if whole is not None:
        out["whole"]["4"] = whole
    return out


# ---------------------------------------------------------------- Task 2
class TestExtract(unittest.TestCase):
    def test_missing_country_is_absent(self):          # Review Focus 2
        out = S.extract_from_blob(_blob_with_countries([4]), "1900.1.1", country_ids=[4, 99])
        self.assertIn(4, out["countries"])
        self.assertNotIn(99, out["countries"])
        self.assertNotIn(99, out["whole"])

    def test_explicit_headers(self):                    # R1: [(offset, id, tag)]
        blob = _block(4, _country_items())
        out = S.extract_from_blob(blob, "1900.1.1", country_ids=[4], headers=[(0, 4, "FRA")])
        self.assertEqual(out["countries"][4]["population"], 3820)
        self.assertEqual(out["countries"][4]["acquired_techs"], [])
        self.assertIsNone(out["countries"][4]["land_law"])

    def test_world_sums_every_block(self):
        out = S.extract_from_blob(_blob_with_countries([4, 5]), "1900.1.1", country_ids=[4])
        self.assertEqual(out["world"], {"gdp": 240.0, "population": 7640})
        self.assertEqual(list(out["countries"]), [4])

    def test_whole_and_core_slices(self):               # R2
        out = S.extract_from_blob(_blob_with_countries([4]), "1900.1.1", country_ids=[4], core={4: {7, 9}})
        whole, core = out["whole"][4], out["core"][4]
        self.assertEqual(sorted(whole["states"]), [7, 8])
        self.assertEqual(sorted(b["state"] for b in whole["buildings"]), [7, 8])
        self.assertEqual(core["state_ids"], [7, 9])
        self.assertEqual(sorted(core["states"]), [7, 9])
        self.assertEqual(sorted(b["state"] for b in core["buildings"]), [7, 9])
        self.assertEqual(whole["states"][8]["employed"], 100)   # found by the full parse (location after employed)

    def test_no_core_without_core_set(self):
        out = S.extract_from_blob(_blob_with_countries([4, 5]), "1900.1.1", country_ids=[4, 5], core={4: {7}})
        self.assertEqual(list(out["core"]), [4])
        self.assertEqual(sorted(out["whole"]), [4, 5])

    def test_pops_by_state_peasants_and_unemployed(self):
        blob = _pops([("peasants", 1000, 0, 7), ("laborers", 500, 300, 7), ("laborers", 200, 200, 8)])
        got = S.pops_by_state(blob, {7})
        self.assertEqual(got[7]["peasants"], 1000)
        self.assertEqual(got[7]["employed"], 300)
        self.assertEqual(got[7]["unemployed"], 200)
        self.assertNotIn(8, got)

    def test_pops_by_state_money_and_population(self):
        blob = _pops([("peasants", 1000, 0, 7, {"dep": 500, "wages": 9.0}),
                      ("laborers", 500, 300, 7, {"dep": 250, "wages": 30.0, "welfare": 2.5}),
                      ("clerks", 100, 100, 7, {"wages": 20.0, "location_first": False}),
                      ("je_not_a_pop", 100, 0, 7)])
        got = S.pops_by_state(blob, {7})[7]
        self.assertEqual(got["population"], 1000 + 500 + 500 + 250 + 100)
        self.assertEqual(got["workforce"], 1600)
        self.assertEqual(got["employed"], 400)
        self.assertAlmostEqual(got["wages_weekly"], 50.0)     # peasants' budget is not wages
        self.assertAlmostEqual(got["welfare_weekly"], 2.5)

    def test_buildings_in(self):
        blob = _blob_with_countries([4])
        got = S.buildings_in(blob, {7})
        self.assertEqual(got, [{"type": "building_textile_mill", "levels": 3, "state": 7, "staffing": 2.5,
                                "employees": 300, "goods_sales": 900.0, "goods_cost": 400.0, "pms": ["pm_a", "pm_b"]}])

    def test_land_law(self):
        laws = (_kv(0x5705, [_kv(0x05AB, [
            _block(1, [_kv(0x2B0A, _str("law_serfdom")), _kv(0x2840, _u32(4)), _kv(0x2AB2, _tok(0x000E) + b"\x01")]),
            _block(2, [_kv(0x2B0A, _str("law_homesteading")), _kv(0x2840, _u32(4))]),
            _block(3, [_kv(0x2B0A, _str("law_monarchy")), _kv(0x2840, _u32(4)), _kv(0x2AB2, _tok(0x000E) + b"\x01")]),
        ])]))
        groups = {"law_serfdom": "lawgroup_land_reform", "law_homesteading": "lawgroup_land_reform",
                  "law_monarchy": "lawgroup_governance_principles"}
        self.assertEqual(S.land_laws(laws, [], groups), {4: "law_serfdom"})

    def test_core_owner_is_plurality_by_population(self):    # R16
        """The owner holds the most of the set's people, not the most of its states."""
        blob = (_synthetic_country(4, "FRA", states=(7, 8)) + _synthetic_country(5, "GBR", states=(9,))
                + _pops([("peasants", 100, 0, 7), ("laborers", 100, 100, 8), ("laborers", 5000, 5000, 9)]))
        out = S.extract_from_blob(blob, "1900.1.1", country_ids=[4], core={1: {7, 8, 9}}, core_names={1: "GBR"})
        core = out["core"][1]
        self.assertEqual((core["name"], core["owner_id"]), ("GBR", 5))
        self.assertAlmostEqual(core["owner_share"], 5000 / 5200, places=5)   # rounded to 6 dp
        self.assertEqual(core["population_by_owner"], {"4": 200, "5": 5000})
        self.assertIn(5, out["countries"])                   # the owner's record comes along, techs and land law too
        self.assertIn("land_law", out["countries"][5])
        self.assertEqual(sorted(out["whole"]), [4])          # but no whole slice: it wasn't asked for

    def test_core_of_a_vanished_country_is_still_sliced(self):
        """A set is territory: it is read whoever holds it, even when the id that defined it is gone."""
        out = S.extract_from_blob(_blob_with_countries([4]), "1900.1.1", country_ids=[4], core={1: {7, 9}})
        core = out["core"][1]
        self.assertEqual(core["name"], "1")
        self.assertEqual(core["owner_id"], 4)
        self.assertEqual(sorted(core["states"]), [7, 9])
        self.assertAlmostEqual(core["owner_share"], 2000 / 2200, places=5)   # state 9's 200 laborers are held by nobody
        self.assertEqual(core["population_by_owner"], {"4": 2000, "none": 200})

    def test_cli_skips_unsupported(self):                # Review Focus 1
        rc, out = _run_cli([_tmp_file(b"SAV0100" + b"0" * 17 + b"meta_data={")], "--country-id", "4")
        self.assertEqual(rc, 0)
        self.assertIn("skip", out)

    def test_cli_skips_other_version_and_carries_on(self):
        bad, out_path = _tmp_binary_save(version="1.13.9"), Path(_TMP.name) / "raw_skip.json"
        good = _tmp_binary_save(gamestate=_blob_with_countries([4]))
        rc, out = _run_cli([bad, good], "--country-id", "4", "--out", str(out_path))
        self.assertEqual(rc, 0)
        self.assertIn("skip save.v3: game version 1.13.9", out)
        raws = json.loads(out_path.read_text())
        self.assertEqual(len(raws), 1)
        self.assertEqual(raws[0]["countries"]["4"]["population"], 3820)

    def test_cli_reads_a_1_15_autosave(self):
        """#2361: a 1.15.3 autosave (SAV0103, binary meta) is read, the player's weekly ring and another country's
        monthly one each with its own rate."""
        blob = (_synthetic_country(4, "FRA") + _synthetic_country(5, "A01", states=(25,), ring=((7, 8), 2, 1216),
                                                                  rate=120))
        save, out_path = _tmp_sav0103(_binary_meta("1.15.3"), gamestate=blob), Path(_TMP.name) / "raw_115.json"
        rc, out = _run_cli([save], "--country-id", "4", "--country-id", "5", "--out", str(out_path))
        self.assertEqual(rc, 0)
        self.assertNotIn("skip", out)
        raw = json.loads(out_path.read_text())[0]
        self.assertEqual(raw["version"], "1.15.3")
        ticks = {cid: rec["gdp_sample_ticks"] for cid, rec in raw["countries"].items()}
        self.assertEqual(ticks, {"4": 28, "5": 120})
        self.assertEqual(raw["countries"]["5"]["gdp_weekly"], [7.0, 8.0])
        self.assertEqual(raw["world"]["gdp"], 128.0)

    def test_rebuilt_history_by_version(self):
        """Four runs of four at a ring's start are a rebuilt history on 1.15 and plain weeks on 1.14.5, where a
        dozen countries' rings open that way."""
        ring = [m for month in (10, 20, 30, 40) for m in [month] * 4] + [41, 42]
        blob, found = _synthetic_country(ring=(ring, 18, 5214)), {}
        for version in ("1.14.5", "1.15.3"):
            out_path = Path(_TMP.name) / f"raw_rebuilt_{version}.json"
            rc, out = _run_cli([_tmp_binary_save(version=version, gamestate=blob)], "--country-id", "4",
                               "--out", str(out_path))
            found[version] = (json.loads(out_path.read_text())[0]["countries"]["4"]["gdp_rebuilt_samples"],
                              "stale monthly history" in out)
        self.assertEqual(found, {"1.14.5": (0, False), "1.15.3": (16, True)})

    def test_cli_core_from_json_extract(self):
        good = _tmp_binary_save(gamestate=_blob_with_countries([4, 5]))
        first, second = Path(_TMP.name) / "core_a.json", Path(_TMP.name) / "core_b.json"
        self.assertEqual(_run_cli([good], "--country-id", "4", "--country-id", "5", "--out", str(first))[0], 0)
        rc, _ = _run_cli([good], "--country-id", "4", "--country-id", "5", "--core-from", str(first),
                         "--core-id", "4", "--out", str(second))
        self.assertEqual(rc, 0)
        raw = json.loads(second.read_text())[0]
        self.assertEqual(raw["core"]["4"]["state_ids"], [7, 8])
        self.assertNotIn("5", raw["core"])


    def test_cli_core_names(self):
        good = _tmp_binary_save(gamestate=_blob_with_countries([4, 5]))
        first, second = Path(_TMP.name) / "names_a.json", Path(_TMP.name) / "names_b.json"
        rc, out = _run_cli([good], "--country-id", "4", "--core-from", str(good), "--core-id", "4", "--core-id", "5",
                           "--out", str(first))
        self.assertEqual(rc, 0)
        self.assertIn("FRA owner FRA (4)", out)
        raw = json.loads(first.read_text())[0]
        self.assertEqual((raw["core"]["4"]["name"], raw["core"]["5"]["name"]), ("FRA", "A01"))
        self.assertEqual(raw["core"]["5"]["owner_id"], 5)
        rc, _ = _run_cli([good], "--country-id", "4", "--core-from", str(first), "--core-id", "5", "--out", str(second))
        self.assertEqual(json.loads(second.read_text())[0]["core"]["5"]["name"], "A01")


class TestDataset(unittest.TestCase):
    """build_dataset on synthesized extracts (R16): series follow fixed state sets; the owner gives the country fields."""

    def setUp(self):
        # Three saves four weeks apart. GBR's set is held by id 1, then by a new id 9 (a revolution winner, whose
        # ring starts at index 0 at its creation), then by the player (4). FRA's rings overlap by two weeks;
        # the overlap in the second save holds 999s, which must not be read twice.
        self.saves = [
            _extract("1900.1.29", {4: _owner("FRA", 8000, [10.0, 20.0, 30.0, 40.0], 4),
                                   1: _owner("GBR", 8000, [1.0, 1.0, 1.0, 1.0], 4)},
                     {4: ("FRA", 4, 1.0, _part(2000, 7)), 1: ("GBR", 1, 0.9, _part(2000, 20))},
                     whole=_part(2000, 7, extra_state=8)),
            _extract("1900.2.26", {4: _owner("FRA", 8000, [999.0, 999.0, 50.0, 60.0, 70.0, 80.0], 8),
                                   9: _owner("GBR", 4000, [5.0, 5.0], 2)},
                     {4: ("FRA", 4, 1.0, _part(2000, 7)), 1: ("GBR", 9, 0.8, _part(1000, 20))},
                     whole=_part(2000, 7, extra_state=8)),
            _extract("1900.3.26", {4: _owner("FRA", 9000, [999.0, 999.0, 90.0, 100.0, 110.0, 120.0], 12)},
                     {4: ("FRA", 4, 1.0, _part(2000, 7)), 1: ("GBR", 4, 1.0, _part(1000, 20))},
                     whole=_part(3000, 7, extra_state=20)),
        ]

    def build(self):
        return S.build_dataset(list(reversed(self.saves)))   # input order doesn't matter

    def test_series_and_core_states(self):
        ds = self.build()
        self.assertEqual(list(ds["series"]), ["FRA", "GBR", "union"])
        self.assertEqual(ds["series"]["FRA"]["core_states"], [7])
        self.assertEqual(ds["series"]["GBR"]["core_states"], [20])
        self.assertEqual(ds["series"]["GBR"]["core_id"], 1)
        self.assertEqual(ds["playthrough"], "c480d386")
        self.assertEqual([w["date"] for w in ds["world"]], ["1900.1.29", "1900.2.26", "1900.3.26"])

    def test_owner_fields_scaled_by_population(self):
        point = self.build()["series"]["GBR"]["points"][0]
        self.assertEqual((point["owner_id"], point["owner_tag"], point["owner_share"]), (1, "GBR", 0.9))
        owner = point["owner"]
        self.assertEqual(owner["scale"], 0.25)                               # slice 2000 people / owner 8000
        self.assertEqual(owner["points_weekly"], {"government": 7.5, "private": 2.5})
        self.assertEqual(owner["pool_spend_weekly"], 2.0)
        self.assertEqual((owner["gdp"], owner["population"]), (1.0, 8000))    # unscaled
        self.assertAlmostEqual(owner["gdppc"], 1.0 / 8000)
        self.assertEqual(owner["per_project_cap"], 40.0)
        self.assertEqual(owner["investment_by_type"], {"building_textile_mill": 5.0})
        self.assertEqual((owner["acquired_techs"], owner["land_law"]), (["t1", "t2"], "law_serfdom"))
        self.assertEqual(owner["variables"]["prior_construction_scaling"], 0.5)
        self.assertNotIn("base_wage", owner)

    def test_series_follows_the_set_across_owner_ids(self):
        point = self.build()["series"]["GBR"]["points"][1]
        self.assertEqual((point["owner_id"], point["owner_share"]), (9, 0.8))
        self.assertEqual(point["owner"]["scale"], 0.25)                      # 1000 / 4000
        self.assertEqual(point["slice"]["population"], 1000)

    def test_stops_when_the_player_takes_it(self):                           # R16 stop rule
        ds = self.build()
        self.assertEqual([p["date"] for p in ds["series"]["GBR"]["points"]], ["1900.1.29", "1900.2.26"])
        self.assertEqual(len(ds["series"]["FRA"]["points"]), 3)

    def test_stops_below_half_and_stays_stopped(self):
        self.saves[1]["core"]["1"]["owner_share"] = 0.4
        self.saves[2]["core"]["1"].update(owner_id=9, owner_share=0.9)       # back above half: no restart
        self.saves[2]["countries"]["9"] = _owner("GBR", 4000, [2.0] * 4, 8)
        self.assertEqual([p["date"] for p in self.build()["series"]["GBR"]["points"]], ["1900.1.29"])

    def test_player_series_never_stops(self):
        self.saves[1]["core"]["4"].update(owner_id=9, owner_share=0.3)       # someone else holds most of France
        points = self.build()["series"]["FRA"]["points"]
        self.assertEqual(len(points), 3)
        self.assertEqual((points[1]["owner_tag"], points[1]["owner"]["scale"]), ("GBR", 0.5))

    def test_union_unscaled_with_per_state(self):
        points = self.build()["series"]["union"]["points"]
        self.assertEqual(len(points), 3)
        first = points[0]
        self.assertEqual((first["owner_id"], first["owner_tag"], first["owner_share"]), (4, "FRA", 1.0))
        self.assertEqual(first["owner"]["points_weekly"], {"government": 30.0, "private": 10.0})
        self.assertEqual(first["owner"]["scale"], 1.0)
        self.assertEqual(first["slice"]["population"], 2100)
        # [population, workforce, peasants, unemployed, levels]; a state that appears later is an annexation.
        self.assertEqual(first["per_state"], {"7": [2000, 1500, 1000, 200, 5], "8": [100, 60, 0, 10, 0]})
        self.assertEqual(sorted(points[2]["per_state"]), ["20", "7"])
        self.assertNotIn("per_state", self.build()["series"]["FRA"]["points"][0])

    def test_slices(self):
        sl = self.build()["series"]["FRA"]["points"][0]["slice"]
        self.assertEqual((sl["population"], sl["workforce"], sl["peasants"]), (2000, 1500, 1000))
        self.assertAlmostEqual(sl["wage_per_worker"], 30.0 / 300)
        self.assertEqual(sl["welfare_per_unemployed"], 0.0)
        mill = sl["buildings_by_type"]["building_textile_mill"]
        self.assertEqual((mill["levels"], mill["employees"]), (5, 400))
        self.assertAlmostEqual(mill["goods_sales"], 1400.0)
        self.assertEqual(mill["pms"], {"pm_a": 5, "pm_b": 3, "pm_c": 2})

    def test_gdp_yearly_from_owner_rings(self):
        """Each point's owner ring gives the weeks since the series' previous point, placed by date: a ring's
        index counts from its country's creation, so two owners' indices can't be compared."""
        gdp = self.build()["gdp_yearly"]
        self.assertEqual(gdp["FRA"], {"1900": (10 + 20 + 30 + 40 + 50 + 60 + 70 + 80 + 90 + 100 + 110 + 120) / 12})
        self.assertEqual(gdp["union"], gdp["FRA"])
        # Owner 1's four weeks, then owner 9's two (its ring is that short); the player's save is past the stop.
        self.assertEqual(gdp["GBR"]["1900"], round((1 + 1 + 1 + 1 + 5 + 5) / 6, 2))

    def test_monthly_ring_spaced_by_its_rate(self):
        """A 1.15 ring of a country the player doesn't play holds a sample a month (120 ticks = 30 days), so
        three of them reach back two months, where three weekly ones reach back two weeks. A record without
        the rate (an extract written before #2361) is weekly."""
        hours = S.save_world_report.date_hours("1900.3.1")
        weekly = {"gdp_weekly": [1.0, 2.0, 3.0]}
        monthly = dict(weekly, gdp_sample_ticks=120)
        self.assertEqual(S._ring_since(weekly, hours, hours - 8 * 24), [(1900, 2.0), (1900, 3.0)])
        self.assertEqual(S._ring_since(dict(weekly, gdp_sample_ticks=28), hours, hours - 8 * 24),
                         [(1900, 2.0), (1900, 3.0)])
        self.assertEqual(S._ring_since(monthly, hours, hours - 8 * 24), [(1900, 3.0)])
        self.assertEqual(S._ring_since(monthly, hours, hours - 31 * 24), [(1900, 2.0), (1900, 3.0)])
        self.assertEqual([y for y, _ in S._ring_since(monthly, hours, None)], [1899, 1900, 1900])

    def test_rebuilt_history_left_out(self):
        """The player's 1.15 ring: a stale monthly history four times over, which no date fits, then this
        session's weeks. Only those are placed."""
        hours = S.save_world_report.date_hours("1900.3.1")
        rec = {"gdp_weekly": [9.0] * 4 + [8.0] * 4 + [7.0] * 4 + [1.0, 2.0], "gdp_sample_ticks": 28,
               "gdp_rebuilt_samples": 12}
        self.assertEqual(S._ring_since(rec, hours, None), [(1900, 1.0), (1900, 2.0)])

    def test_rebuilt_history_warned_of(self):
        ring = [m for month in (10, 20, 30, 40) for m in [month] * 4] + [41, 42]
        out = S.extract_from_blob(_synthetic_country(ring=(ring, 18, 5214)), "1900.1.1", country_ids=[4])
        self.assertEqual([w for w in out["warnings"] if "GDP samples" in w],
                         ["country 4 (FRA): the oldest 16 of its 18 GDP samples are a stale monthly history "
                          "rebuilt at load (1.15); gdp_yearly leaves them out"])
        plain = S.extract_from_blob(_synthetic_country(), "1900.1.1", country_ids=[4])
        self.assertEqual([w for w in plain["warnings"] if "GDP samples" in w], [])

    def test_monthly_owner_ring_in_the_dataset(self):
        """GBR's second owner keeps a monthly ring: of its two samples only the newest falls after the first save."""
        self.saves[1]["countries"]["9"]["gdp_sample_ticks"] = 120
        self.assertEqual(self.build()["gdp_yearly"]["GBR"]["1900"], round((1 + 1 + 1 + 1 + 5) / 5, 2))

    def test_missing_owner_record_refused(self):
        del self.saves[0]["countries"]["1"]
        with self.assertRaises(ValueError):
            self.build()

    def test_core_states_must_match(self):
        self.saves[1]["core"]["4"]["state_ids"] = [7, 99]
        with self.assertRaises(ValueError):
            self.build()

    def test_mixed_playthroughs_refused(self):
        self.saves[1]["playthrough"] = "deadbeef-0000-0000-0000-000000000000"
        with self.assertRaises(ValueError):
            self.build()

    def test_undated_extract_refused(self):
        self.saves[0]["date"] = "?"
        with self.assertRaises(ValueError):
            self.build()

    def test_zero_denominators_stay_finite(self):
        part = self.saves[0]["core"]["4"]
        part["states"] = {"7": dict(part["states"]["7"], population=0, employed=0, unemployed=0, wages_weekly=0.0)}
        self.saves[0]["countries"]["4"]["population"] = 0
        point = S.build_dataset([self.saves[0]])["series"]["FRA"]["points"][0]
        self.assertEqual((point["slice"]["wage_per_worker"], point["slice"]["welfare_per_unemployed"]), (0.0, 0.0))
        self.assertEqual(point["owner"]["scale"], 0.0)
        self.assertIsNone(point["owner"]["gdppc"])

    def test_cli_dataset_from_extract_files(self):
        paths = []
        for i, raw in enumerate(self.saves):
            paths.append(Path(_TMP.name) / f"extract_{i}.json")
            paths[-1].write_text(json.dumps(raw))
        out_path = Path(_TMP.name) / "dataset.json"
        rc, _ = _run_cli(paths, "--dataset", str(out_path))
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out_path.read_text()), json.loads(json.dumps(self.build())))


if __name__ == "__main__":
    unittest.main()
