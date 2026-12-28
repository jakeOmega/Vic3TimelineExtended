#!/usr/bin/env python3
"""The Regional Blocs' offline model (Private Actors Phase 2, slice a; plan docs/superpowers/plans/
2026-12-10-pa-regional-blocs.md, Task a1). It runs the refresh's rules (te_rb_effects.txt) over a game start and
prints each country's blocs: seeding, the ring fills, the synchronous assignment passes, stickiness and the anchor.
The weights are the script's own, from scripts/generators/data/rb_weights.py.

    rb_bloc_model.py [TAG ...]              # print the blocs of every country that forms them (or of the tags)
    rb_bloc_model.py --check                # exit 1 unless the 1836 United States reads North, South and West
    rb_bloc_model.py --refresh [--game-dir DIR]   # rewrite rb_bloc_inputs.json from the base game's history

The game's history isn't in the repo and CI has no game, so its inputs sit beside this file as a snapshot
(rb_bloc_inputs.json): each state's owner, whether it is incorporated, its people and slaves, its cultures' and
religions' shares (a pop with no religion of its own holds its culture's), and its building levels by group. The
adjacency is split_state_adjacency.json (demographics_adjacency.py; land only, as the script's
any_neighbouring_state): a state region with two owners is one state per owner, each with the neighbours its own
provinces touch (#2420).

What the model reads in place of the script's inputs, and so where the two can differ:
  - the class shares. The script reads the census walk's stored counts (te_dg_cls_<pop>). 1836's history pops carry
    no type but slaves, so the model takes the agrarian, industrial and urban shares from the history's building
    levels (5,000 workers a level) against the state's free people. Only the slave share is exact.
  - GDP. The script reads the state's gdp; the model the building levels.
Both read as shares within the country, and the profile reads each share against its spread there, so the model
puts the boundaries where the script will if the stand-ins rank the states as the census does.
"""

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators" / "data"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import rb_weights  # noqa: E402

W = rb_weights.value
SNAPSHOT = Path(__file__).resolve().parent / "rb_bloc_inputs.json"
ADJACENCY = Path(__file__).resolve().parent / "split_state_adjacency.json"
WORKERS_PER_LEVEL = 5000
DIMS = ("agr", "ind", "urb", "slv")

# Building groups (their root group, vanilla_parsed/common/building_groups.json) by the profile share they stand in
# for. Subsistence farms are the peasants' and are not in the history; the agrarian share is what is left.
GROUP_SHARE = {
    "bg_manufacturing": "ind", "bg_extraction": "ind", "bg_power": "ind",
    "bg_urban_facilities": "urb", "bg_government": "urb", "bg_infrastructure": "urb", "bg_service": "urb",
}


# ---------------------------------------------------------------------------
# The snapshot
# ---------------------------------------------------------------------------

_TOKEN = re.compile(r'"[^"]*"|[{}=]|[^\s{}="#]+|#[^\n]*')


def parse(text):
    """A Paradox file as nested lists of (key, value) pairs, duplicates kept; comments dropped."""
    toks = [t for t in _TOKEN.findall(text) if not t.startswith("#")]
    pos = 0

    def block():
        nonlocal pos
        out = []
        while pos < len(toks):
            t = toks[pos]
            if t == "}":
                pos += 1
                return out
            if pos + 1 < len(toks) and toks[pos + 1] == "=":
                pos += 2
                if toks[pos] == "{":
                    pos += 1
                    out.append((t.strip('"'), block()))
                else:
                    out.append((t.strip('"'), toks[pos].strip('"')))
                    pos += 1
            elif t == "{":
                pos += 1
                out.append((None, block()))
            else:
                out.append((None, t.strip('"')))
                pos += 1
        return out

    return block()


def _get(pairs, key):
    return [v for k, v in pairs if k == key]


def _building_roots():
    b = json.loads((ROOT / "vanilla_parsed" / "common" / "buildings.json").read_text(encoding="utf-8"))
    g = json.loads((ROOT / "vanilla_parsed" / "common" / "building_groups.json").read_text(encoding="utf-8"))
    parent = {k: v[1].get("parent_group", [None, None])[1] for k, v in g.items()}

    def root(x):
        while parent.get(x):
            x = parent[x]
        return x
    return {k: root(v[1]["building_group"][1]) for k, v in b.items() if "building_group" in v[1]}


def _culture_religions(game_dir):
    out = {}
    for path in sorted((Path(game_dir) / "common" / "cultures").glob("*.txt")):
        for key, body in parse(path.read_text(encoding="utf-8-sig")):
            if key and isinstance(body, list) and _get(body, "religion"):
                out[key] = _get(body, "religion")[0]
    return out


def build(game_dir):
    hist = Path(game_dir) / "common" / "history"
    faith_of = _culture_religions(game_dir)
    states = {}

    def rec(region, tag):
        return states.setdefault(f"{region}:{tag}", dict(
            region=region, owner=tag, incorporated=True, people=0, slaves=0, cultures={}, religions={}, levels={}))

    for path in sorted((hist / "states").glob("*.txt")):
        for _, top in parse(path.read_text(encoding="utf-8-sig")):
            for key, body in top if isinstance(top, list) else []:
                if not (key or "").startswith("s:"):
                    continue
                region = key[2:]
                for cs in _get(body, "create_state"):
                    tag = _get(cs, "country")[0].replace("c:", "")
                    r = rec(region, tag)
                    r["incorporated"] = "unincorporated" not in _get(cs, "state_type")
    for path in sorted((hist / "pops").glob("*.txt")):
        for _, top in parse(path.read_text(encoding="utf-8-sig")):
            for key, body in top if isinstance(top, list) else []:
                if not (key or "").startswith("s:"):
                    continue
                for rk, rbody in body:
                    if not (rk or "").startswith("region_state:"):
                        continue
                    r = rec(key[2:], rk.split(":", 1)[1])
                    for pop in _get(rbody, "create_pop"):
                        size = int(float((_get(pop, "size") or ["0"])[0]))
                        r["people"] += size
                        if (_get(pop, "pop_type") or [""])[0] == "slaves":
                            r["slaves"] += size
                        cu = (_get(pop, "culture") or ["?"])[0]
                        r["cultures"][cu] = r["cultures"].get(cu, 0) + size
                        rel = (_get(pop, "religion") or [faith_of.get(cu, "?")])[0]
                        r["religions"][rel] = r["religions"].get(rel, 0) + size
    roots = _building_roots()
    for path in sorted((hist / "buildings").glob("*.txt")):
        for _, top in parse(path.read_text(encoding="utf-8-sig")):
            for key, body in top if isinstance(top, list) else []:
                if not (key or "").startswith("s:"):
                    continue
                for rk, rbody in body:
                    if not (rk or "").startswith("region_state:"):
                        continue
                    r = rec(key[2:], rk.split(":", 1)[1])
                    for cb in _get(rbody, "create_building"):
                        btype = (_get(cb, "building") or [""])[0]
                        levels = 0
                        for own in _get(cb, "add_ownership"):
                            for _, ob in own:
                                if isinstance(ob, list):
                                    levels += sum(int(x) for x in _get(ob, "levels"))
                        levels = levels or int((_get(cb, "level") or ["1"])[0])
                        g = roots.get(btype, "other")
                        r["levels"][g] = r["levels"].get(g, 0) + levels
    out = {}
    for k, r in sorted(states.items()):
        if r["people"] <= 0:
            continue
        total = r["people"]
        r["cultures"] = {c: round(n / total, 4) for c, n in sorted(r["cultures"].items(), key=lambda x: -x[1])[:4]}
        r["religions"] = {c: round(n / total, 4) for c, n in sorted(r["religions"].items(), key=lambda x: -x[1])[:4]}
        out[k] = r
    return out


def load(path=SNAPSHOT):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# The straits the engine's any_neighbouring_state crosses: read off the owner's 1944 save (2026-12-27), whose stored rings
# (te_rb_ring_<n>, te_rb_ar_<n>) step over these three and over no other the country held (not Gibraltar). The rest of
# the snapshot's "strait" pairs are unread, and left out.
STRAITS = {frozenset(p) for p in (("STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR"), ("STATE_CALABRIA", "STATE_SICILY"),
                                  ("STATE_LOWLANDS", "STATE_ULSTER"))}


def neighbours():
    """{"<STATE_REGION>|<TAG>": the states it touches}, over land and the straits the engine crosses (STRAITS)."""
    snap = json.loads(ADJACENCY.read_text(encoding="utf-8"))
    out = {k: set(v) for k, v in snap["land"].items()}
    for k, v in snap["strait"].items():
        for n in v:
            if frozenset((k.split("|")[0], n.split("|")[0])) in STRAITS:
                out.setdefault(k, set()).add(n)
                out.setdefault(n, set()).add(k)
    return out


_PLACES = {}


def distance(a, b):
    """te_rb_dist_read: degrees between two states' reference places, the larger of north-south and east-west plus 0.4
    of the smaller (script has no square root); None where either has no place."""
    if not _PLACES:
        _PLACES.update(places())
    if a not in _PLACES or b not in _PLACES:
        return None
    (y1, x1, c1), (y2, x2, c2) = _PLACES[a], _PLACES[b]
    dy, dx = abs(y1 - y2), abs(x1 - x2)
    dx = min(dx, 360 - dx) * (c1 + c2) / 2
    return max(dy, dx) + 0.4 * min(dy, dx)


# ---------------------------------------------------------------------------
# Kinship: how alike two cultures or two faiths are (te_rb_kin_culture, te_rb_kin_faith), from their traits alone
# ---------------------------------------------------------------------------

_TRAITS = {}


def _traits():
    if not _TRAITS:
        vp = ROOT / "vanilla_parsed" / "common"
        dt = json.loads((vp / "discrimination_traits.json").read_text(encoding="utf-8"))
        group = {k: (v[1].get("trait_group") or [None, None])[1] for k, v in dt.items() if isinstance(v[1], dict)}

        def one(v, key):
            x = v.get(key)
            return x[1] if x else None

        def many(v, key):
            x = v.get(key)
            return set(x[1]) if x and isinstance(x[1], list) else set()
        cu = json.loads((vp / "cultures.json").read_text(encoding="utf-8"))
        _TRAITS["cultures"] = {k: dict(her=one(v[1], "heritage"), lang=one(v[1], "language"),
                                       trad=many(v[1], "traditions")) for k, v in cu.items()}
        rl = json.loads((vp / "religions.json").read_text(encoding="utf-8"))
        _TRAITS["religions"] = {k: dict(her=one(v[1], "heritage")) for k, v in rl.items()}
        _TRAITS["group"] = group
    return _TRAITS


def kin(field, a, b):
    """How alike two cultures (field "cultures") or two faiths ("religions") are, 0 to 1: 1 the same; otherwise a
    shared heritage trait (else trait group), language trait (else group) and tradition each add their part
    (rb_weights kin_*), capped at kin_max. The script's te_rb_kin_culture and te_rb_kin_faith read the same traits
    through the engine's shares_* triggers."""
    if a == b:
        return 1.0
    t = _traits()
    x, y = t[field].get(a), t[field].get(b)
    if not x or not y:
        return 0.0
    g = t["group"]
    pre = "kin_" if field == "cultures" else "kin_rel_"
    s = 0.0
    if x["her"] and x["her"] == y["her"]:
        s += W(pre + "heritage")
    elif x["her"] and g.get(x["her"]) and g.get(x["her"]) == g.get(y["her"]):
        s += W(pre + "heritage_group")
    if field == "cultures":
        if x["lang"] and x["lang"] == y["lang"]:
            s += W("kin_language")
        elif x["lang"] and g.get(x["lang"]) and g.get(x["lang"]) == g.get(y["lang"]):
            s += W("kin_language_group")
        if x["trad"] & y["trad"]:
            s += W("kin_tradition")
    return min(s, W("kin_max"))


# ---------------------------------------------------------------------------
# The refresh
# ---------------------------------------------------------------------------

class Bloc:
    def __init__(self, n, anchor, culture, religion=None):
        self.n, self.anchor, self.culture, self.religion = n, anchor, culture, religion
        self.mean = {}
        self.weight = 0.0
        self.members = []
        self.anchor_chal = 0
        self.floor_n = 0
        self.since = 0
        self.trial = False


class Country:
    """One country's states (state records keyed by region), its blocs and its refreshes."""

    def __init__(self, tag, recs, adjacency, ease=1.0):
        self.tag = tag
        self.s = {r["region"]: dict(r) for r in recs}
        self.adj = {k: sorted(n.split("|")[0] for n in adjacency.get(f"{k}|{tag}", ()) if n.endswith(f"|{tag}"))
                    for k in self.s}
        self.ease = ease
        self.blocs = {}
        self.slot = {k: 0 for k in self.s}
        self.no_seed = {}          # te_rb_seed_no: a state whose bloc dissolved or was displaced, by refresh
        self.year = 0
        self.disp_n = 0
        self.split_n = 0           # te_rb_split_n: refreshes a far region has led
        self.split_no = 0          # te_rb_split_no: the refresh before which no bloc splits again
        self.log = []
        self.hist = set()          # te_rb_hist_seat: the historical seats seeded on the first refresh
        self._profile()

    # The weights and the profile (te_rb_profile_all).
    def _profile(self):
        pop = sum(r["people"] for r in self.s.values()) or 1
        lv = sum(sum(r["levels"].values()) for r in self.s.values()) or 1
        for r in self.s.values():
            w = 0.5 * r["people"] / pop + 0.5 * sum(r["levels"].values()) / lv
            r["w"] = w * (1 if r["incorporated"] else W("unincorporated_weight"))
            free = max(r["people"] - r["slaves"], 1)
            sh = {d: 0.0 for d in DIMS}
            for g, n in r["levels"].items():
                d = GROUP_SHARE.get(g)
                if d:
                    sh[d] += n * WORKERS_PER_LEVEL / free
            sh["ind"] = min(sh["ind"], 1)
            sh["urb"] = min(sh["urb"], 1)
            sh["agr"] = max(0.0, 1 - sh["ind"] - sh["urb"]) * free / r["people"]
            sh["ind"] *= free / r["people"]
            sh["urb"] *= free / r["people"]
            sh["slv"] = r["slaves"] / r["people"]
            r["p"] = sh
        tw = sum(r["w"] for r in self.s.values()) or 1
        self.nmean = {d: sum(r["w"] * r["p"][d] for r in self.s.values()) / tw for d in DIMS}
        self.spread = {d: max(W("prof_spread_floor"),
                              sum(r["w"] * abs(r["p"][d] - self.nmean[d]) for r in self.s.values()) / tw)
                       for d in DIMS}
        self.total_w = tw

    def n_inc(self):
        return sum(1 for r in self.s.values() if r["incorporated"])

    def cap(self):
        n = self.n_inc()
        return 0 if n < W("min_states") else min(W("cap_max"), n // W("per_bloc"))

    # te_rb_ring_fill: hops from a set of states, to ring_max; unset beyond.
    def rings(self, start):
        ring = {k: 0 for k in start}
        frontier = list(start)
        for k in range(1, W("ring_max") + 1):
            nxt = []
            for s in self.s:
                if s not in ring and any(ring.get(n) == k - 1 for n in self.adj[s]):
                    nxt.append(s)
            for s in nxt:
                ring[s] = k
            frontier = nxt
            if not frontier:
                break
        return ring

    def pdist(self, s, mean):
        p = self.s[s]["p"]
        d = sum(abs(p[x] - mean[x]) / self.spread[x] for x in DIMS) / len(DIMS)
        return min(d, W("prof_dist_max"))

    @staticmethod
    def plurality(rec):
        got = rec.get("cultures") or {}
        return max(got, key=got.get) if got else None

    def faith(self, b):
        """te_rb_profile_religion: of the religions in the bloc's anchor (rel_cand_share of its people or more), the one whose share
        of the bloc's people most exceeds its share of the rest of the country's, where it holds rel_minor_share of
        the bloc's people or more. Re-read after each refresh's assignment, and at forming (the anchor alone)."""
        members = [s for s in self.s if self.slot[s] == b.n] or [b.anchor]
        rest = [s for s in self.s if s not in members]
        cands = [r for r, x in (self.s[b.anchor].get("religions") or {}).items() if x >= W("rel_cand_share")]

        def share(states, rel):
            pop = sum(self.s[s]["people"] for s in states)
            return sum(self.s[s]["people"] * (self.s[s].get("religions") or {}).get(rel, 0) for s in states) / pop \
                if pop else 0
        best, lift = None, None
        for rel in sorted(cands):
            inside = share(members, rel)
            if inside < W("rel_minor_share"):
                continue
            x = inside - share(rest, rel)
            if lift is None or x > lift:
                best, lift = rel, x
        return best

    def core(self, b):
        """te_rb_core_fill: the members joined to the anchor through members (core_max passes). A member outside it
        is an exclave and reads its geography as a non-member does."""
        core = {b.anchor}
        for _ in range(W("core_max")):
            more = {s for s in self.s if self.slot[s] == b.n and s not in core and any(n in core for n in self.adj[s])}
            if not more:
                break
            core |= more
        return core

    # te_rb_aff_* for one state and one bloc, by term. ring: the hops from the bloc's core (0 in it).
    # near: the distance to the nearest anchor among the blocs that reach the state by no ring (te_rb_sea_read).
    def affinity(self, s, b, ring, near=None):
        g = ring.get(s)
        if g is None:
            geo = W("geo_none")
            d = distance(s, b.anchor)
            if near is not None and d is not None:
                geo -= min(W("sea_max"), W("sea_step") * (d - near))
        elif g <= 1:
            geo = W("geo_contig")
        else:
            geo = -W("geo_ring_step") * (g - 1)
        geo *= self.ease
        prof = -W("prof") * self.pdist(s, b.mean)
        # heritage (te_rb_aff_culture): the state's people weighted by how alike their culture is to the bloc's, and
        # their faith to its faith (kin()), full at cult_major_share and rel_major_share
        share = sum(x * kin("cultures", c, b.culture) for c, x in self.s[s]["cultures"].items()) if b.culture else 0
        cult = W("cult_major") * min(1.0, share / W("cult_major_share"))
        share = sum(x * kin("religions", r, b.religion) for r, x in (self.s[s].get("religions") or {}).items()) \
            if b.religion else 0
        cult += W("rel_major") * min(1.0, share / W("rel_major_share"))
        stick = W("stick") if self.slot[s] == b.n else 0
        return dict(geo=geo, prof=prof, cult=cult, stick=stick, total=geo + prof + cult + stick)

    def bloc_means(self):
        for b in self.blocs.values():
            mem = [s for s in self.s if self.slot[s] == b.n] or [b.anchor]
            tw = sum(self.s[s]["w"] for s in mem) or 1
            b.mean = {d: sum(self.s[s]["w"] * self.s[s]["p"][d] for s in mem) / tw for d in DIMS}
            b.weight = sum(self.s[s]["w"] for s in mem if self.slot[s] == b.n)
            b.members = sorted(s for s in mem if self.slot[s] == b.n)

    def seed_score(self, s, anchor_rings):
        """A candidate seed's score: its weight x (its nearest anchor's capped ring distance x (1 + profile
        distance from its bloc)), summed over the blocs. Unincorporated states never seed."""
        if not self.s[s]["incorporated"]:
            return -1
        if not self.blocs:
            return self.s[s]["w"]
        total = 0
        for b in self.blocs.values():
            g = min(anchor_rings[b.n].get(s, W("seed_ring_cap")), W("seed_ring_cap"))
            total += g * (1 + self.pdist(s, b.mean))
        return self.s[s]["w"] * total

    def seed(self):
        """Seed blocs up to the cap: the first at the largest weight, each next where the score is highest and at
        least seed_min_ring rings from every anchor. Returns whether any was seeded."""
        seeded = False
        while len(self.blocs) < self.cap():
            ar = {b.n: self.rings([b.anchor]) for b in self.blocs.values()}
            cands = [s for s in self.s if self.s[s]["incorporated"] and self.seedable(s)
                     and all(s != b.anchor for b in self.blocs.values())
                     and all(ar[b.n].get(s, 99) >= W("seed_min_ring") for b in self.blocs.values())]
            if not cands:
                break
            s = max(cands, key=lambda x: (self.seed_score(x, ar), x))
            self.make(s).trial = True
            seeded = True
        return seeded

    def seed_historic(self):
        """te_rb_seed_historic, on a country's first refresh: its historical seats (rb_weights.HISTORIC_SEEDS) seed
        first, in order, each where it may seed and only up to the cap. A seat seeded so keeps the mark
        (te_rb_hist_seat): a challenger needs anchor_ratio_hist times its weight, not anchor_ratio."""
        seeded = False
        for s in rb_weights.HISTORIC_SEEDS.get(self.tag, ()):
            if len(self.blocs) >= self.cap() or s not in self.s or not self.s[s]["incorporated"] \
                    or not self.seedable(s):
                continue
            ar = {b.n: self.rings([b.anchor]) for b in self.blocs.values()}
            if all(ar[b.n].get(s, 99) >= W("seed_min_ring") for b in self.blocs.values()):
                self.make(s).trial = True
                self.hist.add(s)
                seeded = True
        return seeded

    def seedable(self, s):
        """te_rb_seed_ok's waits and weight: not the anchor of a bloc that ended within seed_wait refreshes, and at
        least seed_min_share of the country's weight (a seed too light to clear the floor makes a bloc of nothing)."""
        return self.year - self.no_seed.get(s, -999) >= W("seed_wait") \
            and self.s[s]["w"] >= W("seed_min_share") * self.total_w

    def make(self, s):
        n = min(set(range(1, 6)) - set(self.blocs))
        b = Bloc(n, s, self.plurality(self.s[s]))
        b.mean = dict(self.s[s]["p"])
        self.blocs[n] = b
        self.slot[s] = n
        b.religion = self.faith(b)
        return b

    def end(self, b, verb):
        """te_rb_bloc_end: the bloc's states are let go (their slot 0 until the next pass) and its anchor may not
        seed for seed_wait refreshes."""
        self.no_seed[b.anchor] = self.year
        for s in self.s:
            if self.slot[s] == b.n:
                self.slot[s] = 0
        del self.blocs[b.n]
        self.log.append(f"{self.year}: {verb} the {b.anchor} bloc ends")

    def floor_and_cap(self):
        """te_rb_floor_check: a bloc under the floor (a share of the country's weight, or one state) at floor_checks
        refreshes running dissolves; past the cap (the country lost states), the weakest dissolves at once.
        Returns whether any ended."""
        ended = False
        for b in sorted(self.blocs.values(), key=lambda x: x.n):
            under = b.weight < W("floor") * self.total_w or len(b.members) <= 1
            b.floor_n = b.floor_n + 1 if under else 0
            if b.floor_n >= W("floor_checks") and len(self.blocs) > 1:
                self.end(b, 724)
                ended = True
        while len(self.blocs) > self.cap():
            self.end(min(self.blocs.values(), key=lambda x: (x.weight, x.n)), 724)
            ended = True
        return ended

    def form_check(self):
        """te_rb_form_check: a bloc seeded this refresh (not a displacement's) that its first assignment left under
        form_min of the country's weight ends unannounced, unless it is the country's last. Returns whether any
        ended."""
        ended = False
        for b in sorted(self.blocs.values(), key=lambda x: x.n):
            if b.trial and b.weight < W("form_min") * self.total_w and len(self.blocs) > 1:
                self.end(b, "stillborn")
                ended = True
        return ended

    def displace(self):
        """te_rb_displace_check: at the cap, the best seed (seed_min_ring from every anchor) at disp_ratio times the
        weakest bloc's anchor weight, disp_checks refreshes running, the weakest having stood disp_tenure refreshes,
        takes its slot."""
        if not self.blocs or len(self.blocs) < self.cap():
            self.disp_n = 0
            return False
        ar = {b.n: self.rings([b.anchor]) for b in self.blocs.values()}
        cands = [s for s in self.s if self.s[s]["incorporated"] and self.seedable(s)
                 and all(s != b.anchor for b in self.blocs.values())
                 and all(ar[b.n].get(s, 99) >= W("seed_min_ring") for b in self.blocs.values())]
        weak = min(self.blocs.values(), key=lambda x: (x.weight, x.n))
        best = max(cands, key=lambda x: (self.seed_score(x, ar), x)) if cands else None
        if best and self.s[best]["w"] >= W("disp_ratio") * self.s[weak.anchor]["w"] + 0.01 \
                and weak.since >= W("disp_tenure"):
            self.disp_n += 1
        else:
            self.disp_n = 0
        if self.disp_n >= W("disp_checks"):
            self.disp_n = 0
            self.end(weak, 725)
            self.bloc_means()
            self.make(best)
            return True
        return False

    def split(self):
        """te_rb_split_check: at the cap, a bloc of split_over times the mean bloc's states is oversized. Of its
        split_cands heaviest members that may seed, the one whose region (the members nearer to it than to the bloc's
        anchor) weighs most would be a new seat; at split_ratio times the weakest bloc's weight, split_checks
        refreshes running, the weakest having stood disp_tenure, the region leaves as a bloc in the weakest's slot."""
        if len(self.blocs) < 2 or len(self.blocs) < self.cap() or self.year < self.split_no:
            self.split_n = 0
            return False
        big = max(self.blocs.values(), key=lambda b: (len(b.members), -b.n))
        weak = min(self.blocs.values(), key=lambda b: (b.weight, b.n))
        held = sum(len(b.members) for b in self.blocs.values())
        best, region, most = None, [], 0
        if big is not weak and weak.since >= W("disp_tenure") \
                and len(big.members) * len(self.blocs) >= W("split_over") * held:
            ar = {b.n: self.rings([b.anchor]) for b in self.blocs.values()}
            own = {m: distance(m, big.anchor) for m in big.members}
            own = {m: d for m, d in own.items() if d is not None}
            cands = [s for s in own if self.s[s]["incorporated"] and self.seedable(s) and s != big.anchor
                     and all(ar[b.n].get(s, 99) >= W("seed_min_ring") for b in self.blocs.values())]
            for s in sorted(cands, key=lambda x: (-self.s[x]["w"], x))[:W("split_cands")]:
                reg = [m for m in own if distance(m, s) < own[m]]
                w = sum(self.s[m]["w"] for m in reg)
                if w > most:
                    best, region, most = s, reg, w
        if best is None or most < W("split_ratio") * weak.weight:
            self.split_n = 0
            return False
        self.split_n += 1
        if self.split_n < W("split_checks"):
            return False
        self.split_n, self.split_no = 0, self.year + W("split_wait")
        self.end(weak, 725)
        n = self.make(best).n
        for m in region:
            self.slot[m] = n
        self.bloc_means()
        return True

    def assign_pass(self):
        """One synchronous pass: every state's affinity read against last pass's membership, then all move at once.
        An anchor stays with its bloc."""
        if not self.blocs:
            # every bloc ended this refresh (its floor or the cap): no state holds a slot
            self.slot = {}
            return False
        rings = {b.n: self.rings(self.core(b)) for b in self.blocs.values()}
        new = {}
        self.why = {}
        for s in self.s:
            # te_rb_score: an unincorporated state joins only a bloc that reaches it over its country's land (a ring
            # from the bloc's core); one that none reaches, an island or an overseas colony, joins none (slot 0).
            reach = [b for b in self.blocs.values() if self.s[s]["incorporated"] or s in rings[b.n]]
            away = [distance(s, b.anchor) for b in self.blocs.values() if s not in rings[b.n]]
            near = min((d for d in away if d is not None), default=None)
            scored = sorted(((self.affinity(s, b, rings[b.n], near), b.n) for b in reach),
                            key=lambda x: (-x[0]["total"], x[1]))
            pick = scored[0][1] if scored else 0
            for b in self.blocs.values():
                if b.anchor == s:
                    pick = b.n
            new[s] = pick
            self.why[s] = scored
        moved = sum(1 for s in self.s if new[s] != self.slot[s])
        self.slot = new
        self.bloc_means()
        return moved

    def anchors(self):
        for b in self.blocs.values():
            inc = [s for s in b.members if self.s[s]["incorporated"]]
            if not inc:
                continue
            top = max(inc, key=lambda x: (self.s[x]["w"], x))
            if b.anchor not in b.members:
                b.anchor, b.anchor_chal = top, 0
            elif top != b.anchor and self.s[top]["w"] >= W("anchor_ratio_hist" if b.anchor in self.hist else "anchor_ratio") \
                    * self.s[b.anchor]["w"]:
                b.anchor_chal += 1
                if b.anchor_chal >= W("anchor_checks"):
                    b.anchor, b.anchor_chal = top, 0
            else:
                b.anchor_chal = 0
            # te_rb_profile_culture on the new anchor: the heritage the states are measured by moves with it
            b.culture = self.plurality(self.s[b.anchor])

    def refresh(self):
        self.year += 1
        self.bloc_means()
        changed = self.floor_and_cap()
        self.bloc_means()
        changed = self.displace() or changed
        self.bloc_means()
        changed = self.split() or changed
        self.bloc_means()
        if self.year == 1:
            changed = self.seed_historic() or changed
            self.bloc_means()
        changed = self.seed() or changed
        self.bloc_means()
        for _ in range(W("form_passes") if changed else 1):
            self.assign_pass()
        if self.form_check():
            for _ in range(W("form_passes")):
                self.assign_pass()
        self.anchors()
        for b in self.blocs.values():
            if b.since == 0:
                self.log.append(f"{self.year}: 720 the {b.anchor} bloc forms")
            b.trial = False
            b.since += 1
            b.religion = self.faith(b)
        return changed

    def report(self):
        lines = [f"{self.tag}: {self.n_inc()} incorporated states of {len(self.s)}, cap {self.cap()}"]
        for b in sorted(self.blocs.values(), key=lambda x: -x.weight):
            names = [s.replace("STATE_", "").title() + ("" if self.s[s]["incorporated"] else "*") for s in b.members]
            lines.append(f"  The {b.anchor.replace('STATE_', '').replace('_', ' ').title()} Bloc "
                         f"({b.weight / self.total_w:.0%} of weight, {len(b.members)} states; {b.culture}, {b.religion}): " + ", ".join(names))
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# The compass point a bloc may be named for (te_rb_nm_dir_read, te_rb_nm_dir_prefer)
# ---------------------------------------------------------------------------

def places():
    """{state region: (latitude, longitude, cosine of the latitude)}, as te_rb_geo_read has them."""
    out = {}
    with (Path(__file__).resolve().parent / "local_climate_sun_coords.csv").open(encoding="utf-8") as f:
        for row in csv.reader(line for line in f if line.startswith("STATE_")):
            lat, lon = float(row[2]), float(row[3])
            out[row[0]] = (lat, lon + 360 if lon < -169 else lon, math.cos(math.radians(lat)))
    return out


def octant(dy, dx):
    """te_rb_nm_dir_read: C within nm_central degrees, else N, NE, E, SE, S, SW, W or NW."""
    if dy * dy + dx * dx < W("nm_central") ** 2:
        return "C"
    ns, ew = "N" if dy > 0 else "S", "E" if dx > 0 else "W"
    if abs(dy) > abs(dx) * W("nm_diag"):
        return ns
    if abs(dx) > abs(dy) * W("nm_diag"):
        return ew
    return ns + ew


def compass(offsets):
    """te_rb_nm_dir_prefer: each bloc's point, from every bloc's (degrees north, degrees east) of the centre."""
    own = {k: octant(*v) for k, v in offsets.items()}
    along = {"N": lambda v: v[0], "S": lambda v: -v[0], "E": lambda v: v[1], "W": lambda v: -v[1]}
    out = {}
    for k, (dy, dx) in offsets.items():
        out[k] = own[k]
        if len(own[k]) == 2:
            sides = own[k] if abs(dx) <= abs(dy) * W("nm_lean") else own[k][::-1]
            for side in sides:
                if not any(own[j] == side or along[side](v) > along[side](offsets[k])
                           for j, v in offsets.items() if j != k and own[j] != "C"):
                    out[k] = side
                    break
    return out


def bloc_compass(c):
    """{a bloc's anchor: its compass point} for a refreshed country."""
    at = places()

    def centre(states):
        known = [s for s in states if s in at]
        w = sum(c.s[s]["w"] for s in known)
        return [sum(c.s[s]["w"] * at[s][i] for s in known) / w for i in range(3)]

    home = centre([s for s in c.s if c.slot[s]])
    offsets = {}
    for b in c.blocs.values():
        lat, lon, _ = centre(b.members)
        offsets[b.anchor] = (lat - home[0], (lon - home[1]) * home[2])
    return compass(offsets)


def countries(snapshot=None, adjacency=None):
    snap = load() if snapshot is None else snapshot
    adj = neighbours() if adjacency is None else adjacency
    by = {}
    for r in snap.values():
        by.setdefault(r["owner"], []).append(r)
    return {tag: Country(tag, recs, adj) for tag, recs in sorted(by.items())}


def run(tag, refreshes=3, snapshot=None, adjacency=None):
    c = countries(snapshot, adjacency)[tag]
    for _ in range(refreshes):
        c.refresh()
    return c


# The 1836 United States (spec § 3.5 item 1; plan Task a1).
US_NORTH = {"STATE_NEW_YORK", "STATE_MASSACHUSETTS", "STATE_CONNECTICUT", "STATE_NEW_HAMPSHIRE", "STATE_VERMONT",
            "STATE_MAINE", "STATE_NEW_JERSEY", "STATE_PENNSYLVANIA"}
US_SOUTH = {"STATE_VIRGINIA", "STATE_NORTH_CAROLINA", "STATE_SOUTH_CAROLINA", "STATE_GEORGIA", "STATE_ALABAMA",
            "STATE_MISSISSIPPI", "STATE_LOUISIANA"}
US_WEST = {"STATE_OHIO", "STATE_INDIANA", "STATE_ILLINOIS", "STATE_MISSOURI"}
US_WEST_UNINC = {"STATE_MICHIGAN", "STATE_WISCONSIN", "STATE_IOWA", "STATE_MINNESOTA"}
# Arkansas lies between the South and the West (its neighbours Louisiana and Mississippi, Missouri and Tennessee) and
# is less slave-holding than the South's mean, so it may join either; Florida reaches only the South.
US_SOUTH_UNINC = {"STATE_FLORIDA"}


def check_us(c):
    """The problems with the 1836 US's blocs, empty when it reads North, South and West."""
    out = []
    if len(c.blocs) != 3:
        return [f"{len(c.blocs)} blocs, not 3"]

    def bloc_of(group):
        got = {c.slot[s] for s in group if s in c.slot}
        return got

    for name, group in (("North", US_NORTH), ("South", US_SOUTH), ("West", US_WEST)):
        got = bloc_of(group)
        if len(got) != 1:
            out.append(f"the {name} is split: " + ", ".join(
                f"{s}->{c.slot.get(s)}" for s in sorted(group) if s in c.slot))
    n, s_, w = (next(iter(bloc_of(g)), None) for g in (US_NORTH, US_SOUTH, US_WEST))
    if len({n, s_, w}) != 3:
        out.append(f"North, South and West share a bloc ({n}, {s_}, {w})")
    for st in US_WEST_UNINC:
        if st in c.slot and c.slot[st] != w:
            out.append(f"{st} (unincorporated) is not with the West")
    for st in US_SOUTH_UNINC:
        if st in c.slot and c.slot[st] != s_:
            out.append(f"{st} (unincorporated) is not with the South")
    for b in c.blocs.values():
        if not c.s[b.anchor]["incorporated"]:
            out.append(f"bloc {b.n}'s anchor {b.anchor} is unincorporated")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tags", nargs="*")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--game-dir")
    ap.add_argument("--refreshes", type=int, default=3)
    ap.add_argument("--why", help="a state region: print its affinity to each bloc by term")
    args = ap.parse_args(argv)
    if args.refresh:
        game = args.game_dir
        if not game:
            import path_constants
            game = Path(path_constants.base_game_path) / "game"
        snap = build(game)
        SNAPSHOT.write_text(json.dumps(snap, indent=0, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{SNAPSHOT.name}: {len(snap)} states")
        return 0
    if args.check:
        c = run("USA", args.refreshes)
        print(c.report())
        bad = check_us(c)
        for b in bad:
            print("FAIL:", b)
        return 1 if bad else 0
    cs = countries()
    tags = args.tags or [t for t, c in cs.items() if c.cap() > 0]
    for t in tags:
        c = cs[t]
        for _ in range(args.refreshes):
            c.refresh()
        print(c.report())
        if args.why and args.why in c.s:
            for aff, n in c.why[args.why]:
                print(f"    bloc {n}: " + ", ".join(f"{k} {v:+.1f}" for k, v in aff.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
