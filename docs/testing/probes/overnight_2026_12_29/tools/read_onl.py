#!/usr/bin/env python3
"""Summarize the overnight run's debug.log copy: read_onl.py LOG [LOG...]"""
import collections, re, sys
C = collections.Counter
KV = re.compile(r"(\w+)=(\S+)")
def num(s):
    try: return float(s.replace(",", ""))
    except ValueError: return 0.0
for path in sys.argv[1:]:
    print("==", path)
    garlost, D, orgl = C(), [], []
    vict, att, last, was = collections.defaultdict(list), C(), None, None     # AWM and AWE print before the month's AWV
    year, W, AW, AO, ORG, HIT, tag = 0, [], collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), C(), C()
    reb, joined, broken, bad, dlc, wars, foes = [], C(), [], C(), 0, collections.defaultdict(list), C()
    per = collections.defaultdict(lambda: collections.defaultdict(list))
    for l in open(path, encoding="utf-8", errors="replace"):
        if "Could not find item in store backend" in l: dlc += 1
        if "TE_SELF_CHECK BROKEN" in l: broken.append(l[l.index("TE_SELF"):].strip()[:220])
        if "TE_REB start" in l or "TE_REB end" in l or "TE_REB census" in l: reb.append(l[l.index("TE_REB"):].strip()[:260])
        if "TE_ORGANIZATIONS census" in l or "TE_ORGANIZATIONS war" in l: orgl.append(l[l.index("TE_ORG"):].strip()[17:])
        if "TE_GAR lost" in l: garlost[l.split("owner=")[1].split(" had=")[0]] += 1
        if "TE_ORGANIZATIONS " in l: joined[l.split("TE_ORGANIZATIONS ")[1].split()[0]] += 1
        if "TE_ONL " not in l: continue
        body = l.split("TE_ONL ", 1)[1].split(); kind, d = body[0], dict(KV.findall(l.split("TE_ONL ", 1)[1])); tag[kind] += 1
        if kind == "W": W.append(d); year = int(num(d["y"]))
        elif kind == "D": D.append(d)
        elif kind == "AW": AW[year].append(d)
        elif kind == "AO": AO[year].append(d)
        elif kind == "ORG": ORG[year].append(d)
        elif kind == "HIT": HIT[year] += 1
        elif kind == "AWM":
            if was == "AWV": att.clear()
            wars[d["t"]].append(d); last = d
        elif kind == "AWE":
            foes[d["enemy"]] += 1
            if last: att[d["enemy"]] += num(last.get("bombers", "0"))
        elif kind == "AWV": vict[d["t"]].append((d, att[d["t"]], l.split("date=")[1].strip().rstrip('"')))
        if kind.startswith("AW") and len(kind) == 3: was = kind
        if kind in ("GAR", "INS", "POS", "ARMS", "ARMREB"): per[year][kind].append(d)
    print("lines by kind:", dict(tag)); print("DLC lookups failed:", dlc)
    for d in W: print("  W", " ".join("%s=%s" % x for x in d.items()))
    for d in D: print("  DEBT", " ".join("%s=%s" % x for x in d.items()))
    print("  garrisons the AI took down (state-months), by owner:", dict(garlost))
    for y in sorted(per):        # supplies about 450 a level a week; wages are not in it
        for d in sorted(per[y]["GAR"], key=lambda d: -num(d["levels"]))[:5]:
            print("  GARRISON %d %s: %s levels, %s men, supplies about %.1f%% of income, net %s, debt %s, default %s" % (
                y, d["t"], d["levels"], d.get("men"), 45000 * num(d["levels"]) / max(num(d.get("income", "0")), 1), d["net"], d.get("debt"), d.get("default")))
    for y in sorted(AW):
        r = AW[y]; own = [d for d in r if num(d["levels"]) > 0]
        over = [d["t"] for d in own if num(d["cost"]) > num(d["budget"])]
        print("  AIR %d: %d with bases, levels %d (wanted %d), wings %.0f, supply under half: %s, over budget: %s, in default: %s, missions set: %d, at war: %d, closed: %d, states hit %d" % (
            y, len(own), sum(num(d["levels"]) for d in own), sum(num(d["wanted"]) for d in r), sum(num(d["wings"]) for d in own),
            [d["t"] for d in own if num(d["supply"]) < .5], over, [d["t"] for d in own if num(d["default"])],
            sum(num(d["ind"]) + num(d["rail"]) + num(d["city"]) > 0 for d in AO[y]), sum(num(d["war"]) for d in AO[y]), sum(num(d["closed"]) for d in AO[y]), HIT[y]))
    for y in sorted(ORG): print("  ORG %d: %d, members %s, purposes %s" % (y, len(ORG[y]), sorted((int(num(d["members"])) for d in ORG[y]), reverse=True), dict(C(d["purpose"] for d in ORG[y]))))
    for y in sorted(per):
        p = per[y]; print("  LAND %d: garrison levels %d in %d countries, occupied states resisting %d in %d, postures %s, arming governments %d, rebels %d" % (
            y, sum(num(d["levels"]) for d in p["GAR"]), len(p["GAR"]), sum(num(d["states"]) for d in p["INS"]), len(p["INS"]), dict(C(d["posture"] for d in p["POS"])), len(p["ARMS"]), len(p["ARMREB"])))
    for t, r in wars.items(): print("  BOMBER WAR %s: %d months, most states hit %d, wings lost %s, civilians killed %s, GDP %s to %s" % (t, len(r), max(num(d["hits"]) for d in r), r[-1]["lost"], r[-1]["killed"], r[0]["gdp"], r[-1]["gdp"]))
    for t, r in vict.items():       # gaps between two campaigns are not split: read the dates
        for n in sorted({1, 3, 6, 12, 24, len(r)}):
            if n <= len(r):
                d, b, when = r[n - 1]
                print("  BOMBED %s month %d (%s): industry lost %s%%, railways %s%%, defense %s, interceptors %s, attackers' bombers %.0f, GDP %s" % (t, n, when, d["ind"], d["rail"], d["defense"], d["interceptors"], b, d["gdp"]))
    print("  aimed at:", dict(foes)); print("  organizations:", dict(joined))
    fm = [num(x.split("fellow_members=")[1].split()[0]) for x in orgl if "fellow_members=" in x]
    print("  wars on members: %d; five or more fellows in it: %d, ten or more: %d, most: %s" % (len(fm), sum(x >= 5 for x in fm), sum(x >= 10 for x in fm), max(fm, default=0)))
    print("\n".join("    " + x for x in orgl))
    print("  rebellions: %d starts, %d ends" % (sum("TE_REB start" in x for x in reb), sum("TE_REB end" in x for x in reb))); print("\n".join("    " + x for x in reb))
    print("  BROKEN self-checks:"); print("\n".join("    " + x for x in broken))
