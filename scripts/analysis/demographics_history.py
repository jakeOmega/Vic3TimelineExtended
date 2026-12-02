#!/usr/bin/env python3
"""A country's census history from a binary save: the samples its te_dg_hist list names.

The census keeps a country's history as containers (te_demog_history_effects.txt): each sample is one container's
variables, te_hist_i its order and te_dg_h_* its figures (people, life expectancy, children per woman and the rest).
The save stores the list as container ids, and each container elsewhere as `<id> = { 0x0555 = { ... } }`.
Samples this reader can't resolve (an id that reads '?', or one with no record) are skipped: two of the owner's saves
held some (#2234).

Usage:
    python3 scripts/analysis/demographics_history.py SAVE TAG [TAG ...]
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import save_country_probe as SCP  # noqa: E402

LIST = "te_dg_hist"


def _container(blob, cid):
    """The variables of container `cid`, or None when the save holds no such record."""
    pattern = b"\x14\x00" + struct.pack("<I", cid) + b"\x01\x00\x03\x00\x55\x05\x01\x00\x03\x00"
    at = blob.find(pattern)
    if at < 0:
        return None
    items, _ = SCP.parse_block(blob, at)
    return SCP.read_variables(items)


def history_rows(save, tag):
    """[{variable: value}] for the samples `tag`'s te_dg_hist list names, in te_hist_i order. KeyError(tag) when the
    save holds no country with that tag."""
    blob = SCP.read_gamestate(str(save))
    heads = {t: start for start, _cid, t, _flags in SCP.country_headers(blob)}
    if tag not in heads:
        raise KeyError(tag)
    items, _ = SCP.parse_block(blob, heads[tag])
    rows = []
    for ref in SCP.read_lists(items).get(LIST, []):
        cid = ref.split("#")[-1]
        if not cid.isdigit():
            continue
        row = _container(blob, int(cid))
        if row:
            rows.append(row)
    rows.sort(key=lambda r: r.get("te_hist_i", 0))
    return rows


def _short(name):
    return name.replace("te_dg_h_", "").replace("te_hist_", "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("save")
    ap.add_argument("tags", nargs="+")
    args = ap.parse_args(argv)
    for tag in args.tags:
        try:
            rows = history_rows(args.save, tag)
        except KeyError:
            print(f"{tag} absent")
            continue
        print(f"== {tag} {Path(args.save).name}")
        for r in rows:
            print("   " + " ".join(f"{_short(k)}={r[k]}" for k in sorted(r)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
