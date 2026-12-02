"""The census-history decoder (#2234): a country's te_dg_hist samples from a binary save.

The samples are containers the country's te_dg_hist list names (te_demog_history_effects.txt); these tests build a
synthetic binary save with the probe tests' builders and read it back.
"""
import io
import struct
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
sys.path.insert(0, str(ROOT))

import demographics_history as DH  # noqa: E402
import save_country_probe as scp  # noqa: E402
from test_save_country_probe import CLOSE, EQ, I64, OPEN, U32, country, string, tok, variable_block, write_save  # noqa: E402


def container(cid, variables):
    """One container record: `<id> = { 0x0555 = { ... } }`, as the census's samples sit in a save."""
    return U32 + struct.pack("<I", cid) + EQ + OPEN + variable_block(variables) + CLOSE


def odd_list(name, ids, unreadable):
    """A te_dg_hist list whose last item carries no value token, so its id reads '?'."""
    token = {v: k for k, v in scp.LIST_KINDS.items()}["container"]
    items = b"".join(
        tok(scp.KEY_LIST_ITEM) + EQ + OPEN + tok(scp.KEY_KIND) + EQ + tok(token)
        + tok(scp.KEY_VAL) + EQ + I64 + struct.pack("<q", i) + CLOSE
        for i in ids
    )
    if unreadable:
        items += tok(scp.KEY_LIST_ITEM) + EQ + OPEN + tok(scp.KEY_KIND) + EQ + tok(token) + CLOSE
    return OPEN + tok(scp.KEY_LIST_NAME) + EQ + string(name) + items + CLOSE


def gbr_with_list(raw_list):
    """GBR (id 7) whose variable block holds the given raw list entry."""
    body = tok(scp.KEY_DEF) + EQ + string("GBR")
    body += tok(scp.KEY_VARS) + EQ + OPEN + tok(scp.KEY_LIST) + EQ + OPEN + raw_list + CLOSE + CLOSE
    return U32 + struct.pack("<I", 7) + EQ + OPEN + body + CLOSE


SAMPLES = (container(11, {"te_hist_i": 1, "te_dg_h_e0": 40.5}), container(12, {"te_hist_i": 2, "te_dg_h_e0": 41.0}))


class HistoryRowsTest(unittest.TestCase):

    def test_reads_a_countrys_samples_in_order(self):
        path = write_save([country(7, "GBR", lists={"te_dg_hist": ("container", [12, 11])})], SAMPLES)
        rows = DH.history_rows(path, "GBR")
        self.assertEqual([r["te_hist_i"] for r in rows], [1, 2])
        self.assertAlmostEqual(rows[0]["te_dg_h_e0"], 40.5)

    def test_skips_samples_it_cannot_read(self):
        # 99 names no record, and the last item's id reads '?'
        path = write_save([gbr_with_list(odd_list("te_dg_hist", [11, 99], unreadable=True))], SAMPLES[:1])
        self.assertEqual([r["te_hist_i"] for r in DH.history_rows(path, "GBR")], [1])

    def test_an_absent_tag_raises(self):
        path = write_save([country(7, "GBR", lists={"te_dg_hist": ("container", [11])})], SAMPLES[:1])
        with self.assertRaises(KeyError):
            DH.history_rows(path, "FRA")

    def test_the_cli_prints_each_tag_and_absent_ones(self):
        path = write_save([country(7, "GBR", lists={"te_dg_hist": ("container", [11])})], SAMPLES[:1])
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(DH.main([path, "GBR", "FRA"]), 0)
        self.assertIn("== GBR", out.getvalue())
        self.assertIn("e0=40.5", out.getvalue())
        self.assertIn("FRA absent", out.getvalue())


if __name__ == "__main__":
    unittest.main()
