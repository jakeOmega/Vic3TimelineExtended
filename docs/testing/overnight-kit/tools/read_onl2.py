#!/usr/bin/env python3
"""New lines of the 12-31 run: read_onl2.py LOG [LOG...] (one log per session, in order)"""
import collections, re, sys
KV = re.compile(r"(\w+)=(\S+)")
num = lambda s: float(re.sub(r"[^0-9.\-]", "", s) or 0)
before = {}
for path in sys.argv[1:]:
    print("==", path); io, months, nuc, un, other, chairs, taboo = {}, [], collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(set)), collections.Counter(), collections.Counter(), []
    formed, nukes, orgs, dlc = [], collections.Counter(), collections.Counter(), 0
    first = {}
    for l in open(path, encoding="utf-8", errors="replace"):
        if "Could not find item in store backend" in l: dlc += 1
        if "TE_NUCLEAR:" in l: b = l.split("TE_NUCLEAR:", 1)[1].strip(); nukes[re.sub(r"[0-9.,]+", "#", b)[:60]] += 1; ("crisis_open" in b or "nuclear_use" in b or "type=upkeep" in b) and print("  ", b[:420])
        if "TE_ORGANIZATIONS " in l:
            b = l.split("TE_ORGANIZATIONS ", 1)[1].strip(); orgs[b.split()[0].split("=")[0]] += 1
            if not b.startswith(("census", "joined")): print("   ORG", b[:240])
        if "TE_ONL " not in l: continue
        t = l.split("TE_ONL ", 1)[1].strip().rstrip('"'); k, d = t.split()[0], dict(KV.findall(t)); other[k] += 1
        if k == "IO":
            key = (d["since"], d["purpose"], d["founder"]); v = {x: d[x] for x in d if x != "date"}
            first.setdefault(key, v)
            if key in io and any(io[key][x] != v[x] for x in v if x[0] == "r"): print("   RULES CHANGED", key, {x: (io[key][x], v[x]) for x in v if io[key][x] != v[x]}, t.split("date=")[1])
            io[key] = v
        elif k == "IOCH": chairs[(d["since"], d["purpose"], d["chair"])] += 1
        elif k == "NUC": nuc[d["y"]].append(d)
        elif k == "UN": un[(d["y"], d["region"], d["t"])]["g"].add(d["gate"])
        elif k == "FORMED": formed.append(t)
        elif k == "SPACE": print("   SPACE", t[6:])
        elif k == "TABOO": taboo.append(d["taboo"])
    print("  lines", dict(other), "DLC failures", dlc); print("  nuclear lines", dict(nukes)); print("  organization lines", dict(orgs))
    print("  formed", formed); print("  chairs (months)", dict(chairs)); print("  taboo", taboo[:1], taboo[-1:])
    if before:
        for key in sorted(set(before) | set(first)):
            a, b = before.get(key), first.get(key); print("  RELOAD", key, "same" if a == b else ("before", a, "after", b))
    before = io
    for key, v in sorted(io.items()): print("  LAST", v)
    for y in sorted(nuc):
        for d in sorted(nuc[y], key=lambda d: -num(d["pct100"])): print("  NUC", " ".join("%s=%s" % x for x in d.items()))
    for k in sorted(un): print("  UNION", *k, "missing:", sorted({"external_pressure", "ai_outranked", "ai_long_partners", "bloc_aligned", "no_internal_rivalry"} - un[k]["g"]))
