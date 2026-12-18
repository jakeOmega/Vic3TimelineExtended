"""Issue #2383: a firm's walks are as long as its own concessions and holdings are many, not the world's or its country's.

Three lists on the firm (a company) carry that:

- te_pa_cn_states, its own index of the states it holds a concession slot in, walked where the world's index
  (te_pa_concession_states) was: its quarter, its disbanding, retrenchment's cut, relief's scaling, a works site, and
  its country's Abroad rows. Made from the world's index once (te_pa_cn_list_check), added to at an opening
  (te_pa_cn_list_add), rebuilt without a state it left (te_pa_cn_list_prune), dropped with its tallies.
- te_pa_ab_mine, its own rows of its country's te_pa_ab_out, read by its page's concessions card and that card's head.
- te_pa_rec_list (older: the holding records), which its town, foundation and laboratory cards now read in place of
  the country's te_pa_rec_rows.

The script is run, not read, on test_private_actors_holding_records.py's interpreter, extended with a country's
companies; the checks on the GUI and on which walks remain are read from the files.
"""

import re
import unittest

from test_private_actors_holding_records import ROOT, Obj, Run, World, block_text, script

ABROAD = "common/scripted_effects/te_pa_abroad_effects.txt"
INDEX = "te_pa_concession_states"


class FirmRun(Run):
    """The interpreter with a country's companies (every_company, any_company), is_in_list and random_in_list."""

    def one(self, key, op, val, scope):
        if key == "is_in_list":
            return scope in self.temp.get(val, [])
        if key == "any_company":
            return any(self.cond(val, f) for f in self.w.firms if f.owner is scope)
        return super().one(key, op, val, scope)

    def do(self, key, op, val, scope):
        if key == "every_company":
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for f in [f for f in self.w.firms if f.owner is scope]:
                if self.cond(lim, f):
                    self.effect([x for x in val if x[0] != "limit"], f)
            return None
        if key == "random_in_list":
            got, _fl = self.list_of(val, scope)
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for o in got:
                if isinstance(o, Obj) and (o.alive or self.visit_dead) and self.cond(lim, o):
                    self.effect([x for x in val if x[0] not in ("variable", "limit")], o)
                    break
            return None
        return super().do(key, op, val, scope)


class FirmWorld(World):
    """A home with two firms, two hosts, and six states abroad. Slots as te_pa_cn_write_new leaves them."""

    def __init__(self):
        super().__init__()
        self.host2 = Obj("country", "HO2")
        self.other = Obj("country", "OTH")
        self.firm2 = Obj("company", "G", owner=self.home)
        self.firm3 = Obj("company", "X", owner=self.other)
        self.firms = [self.firm, self.firm2, self.firm3]
        for n, f in enumerate(self.firms, start=1):
            f.vars.update({"te_pa_init": 1.0, "te_pa_g_type": float(n)})
        self.land = {n: Obj("state", n, owner=self.abroad if n < "S4" else self.host2)
                     for n in ("S1", "S2", "S3", "S4", "S5", "S6")}

    def slot(self, state, n, firm, strength=40.0, index=True):
        s = self.land[state]
        s.vars.update({f"te_pa_c{n}_str": strength, f"te_pa_c{n}_firm": firm, f"te_pa_c{n}_home": firm.owner,
                       f"te_pa_c{n}_type": firm.vars["te_pa_g_type"]})
        if index and s not in self.glob.lists.setdefault(INDEX, []):
            self.glob.lists[INDEX].append(s)
        firm.vars["te_pa_cn_n"] = firm.vars.get("te_pa_cn_n", 0.0) + 1
        return s

    def unslot(self, state, n):
        for k in [k for k in self.land[state].vars if k.startswith(f"te_pa_c{n}_")]:
            del self.land[state].vars[k]


def runner(world, firm=None, opaque=()):
    effects, triggers, values = script()
    effects = {k: v for k, v in effects.items() if k not in opaque}
    run = FirmRun(world, effects, triggers, values)
    run.saved["te_pa_home"] = (firm or world.firm).owner
    run.saved["te_pa_cn_firm"] = firm or world.firm
    return run


def names(objs):
    return [o.name for o in objs]


def spread(world):
    """F holds S1, S3 (slot 2, beside G) and S5; G holds S2, S3 and S6; X, another country's, holds S4 and S1's slot 2."""
    world.slot("S1", 1, world.firm)
    world.slot("S2", 1, world.firm2)
    world.slot("S3", 1, world.firm2)
    world.slot("S3", 2, world.firm)
    world.slot("S4", 1, world.firm3)
    world.slot("S5", 1, world.firm)
    world.slot("S6", 1, world.firm2)
    world.slot("S1", 2, world.firm3)
    return world


class OwnIndexTest(unittest.TestCase):
    def test_the_check_makes_the_list_from_the_index_once(self):
        world = spread(FirmWorld())
        run = runner(world)
        run.run("te_pa_cn_list_check = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])
        self.assertEqual(world.firm.vars["te_pa_cn_listed"], 1.0)
        # listed: the world's index is not read again, so a state it gains there without an opening is not picked up
        world.glob.lists[INDEX] = []
        run.run("te_pa_cn_list_check = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])

    def test_a_list_lost_or_stale_is_made_again(self):
        world = spread(FirmWorld())
        run = runner(world)
        world.firm.vars["te_pa_cn_listed"] = 1.0                    # the mark kept, the list gone (a company's lost list)
        run.run("te_pa_cn_list_check = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])
        del world.firm.vars["te_pa_cn_listed"]                      # a list with no mark is not trusted
        world.firm.lists["te_pa_cn_states"] = [world.land["S6"]]
        run.run("te_pa_cn_list_check = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])

    def test_the_slot_found_by_type_and_home_is_listed(self):
        """Probe 3's fallback identity (te_pa_cn_slot_of's second branch): the slot's company does not read back."""
        world = spread(FirmWorld())
        world.land["S5"].vars["te_pa_c1_firm"] = None
        run = runner(world)
        run.run("te_pa_cn_list_check = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])

    def open_in(self, world, run, state, firm):
        run.saved["te_pa_cn_list_state"] = world.land[state]
        run.run("te_pa_cn_list_add = yes", firm)

    def test_an_opening_starts_the_list_and_adds_to_it(self):
        world = FirmWorld()
        run = runner(world)
        self.open_in(world, run, "S2", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S2"])
        self.assertEqual(world.firm.vars["te_pa_cn_listed"], 1.0)
        world.slot("S2", 1, world.firm)
        self.open_in(world, run, "S4", world.firm)
        self.open_in(world, run, "S4", world.firm)                  # its second slot's state is listed once
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S2", "S4"])

    def test_an_opening_never_starts_a_list_short_of_what_the_firm_holds(self):
        """A save from before the list, and a mark whose list is gone: the next quarter makes the list whole."""
        for marked in (False, True):
            with self.subTest(marked=marked):
                world = spread(FirmWorld())
                if marked:
                    world.firm.vars["te_pa_cn_listed"] = 1.0
                run = runner(world)
                world.slot("S2", 2, world.firm)
                self.open_in(world, run, "S2", world.firm)
                self.assertFalse(world.firm.lists.get("te_pa_cn_states"))
                self.assertFalse(run.cond(script()[1]["te_pa_cn_is_listed"], world.firm))
                run.run("te_pa_cn_list_check = yes", world.firm)
                self.assertEqual(sorted(names(world.firm.lists["te_pa_cn_states"])), ["S1", "S2", "S3", "S5"])

    def test_the_prune_drops_a_state_it_left_and_keeps_the_order(self):
        for visit_dead in (False, True):
            with self.subTest(visit_dead=visit_dead):
                world = spread(FirmWorld())
                run = runner(world)
                run.visit_dead = visit_dead
                run.run("te_pa_cn_list_check = yes", world.firm)
                run.run("te_pa_cn_list_prune = yes", world.firm)
                self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S1", "S3", "S5"])
                world.unslot("S1", 1)                               # the state pulse cleared its ended concession
                run.run("te_pa_cn_list_prune = yes", world.firm)
                self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S3", "S5"])
                self.assertFalse(world.firm.lists.get("te_pa_cn_keep"))
                world.unslot("S3", 2)
                World.cull(world.land["S5"])                        # and a state the engine removed
                run.run("te_pa_cn_list_prune = yes", world.firm)
                self.assertFalse([s for s in world.firm.lists.get("te_pa_cn_states", []) if s.alive])
                self.assertFalse(run.errors)

    def test_the_tallies_drop_takes_the_list(self):
        world = spread(FirmWorld())
        run = runner(world)
        run.run("te_pa_cn_list_check = yes", world.firm)
        run.run("te_pa_cn_drop_firm = yes", world.firm)
        self.assertFalse(world.firm.lists.get("te_pa_cn_states"))
        self.assertNotIn("te_pa_cn_listed", world.firm.vars)


class WalksTest(unittest.TestCase):
    def quarter(self, world, firm, run=None):
        """The firm's quarter with te_pa_cn_slot_quarter logged, each logged slot counted as its tally would."""
        run = run or runner(world, firm, opaque=("te_pa_cn_slot_quarter",))
        run.saved.update({"te_pa_home": firm.owner, "te_pa_cn_firm": firm})
        seen = []

        def count(key, val, scope):
            if key == "te_pa_cn_slot_quarter":
                seen.append((scope.name, int(dict((k, v) for k, _o, v in val)["N"])))
                firm.vars["te_pa_cn_n"] += 1
        run.on_opaque = count
        run.run("te_pa_abroad_firm_quarter = yes", firm)
        return seen, run

    def test_the_quarter_steps_each_of_its_slots_once(self):
        world = spread(FirmWorld())
        for firm, want in ((world.firm, [("S1", 1), ("S3", 2), ("S5", 1)]), (world.firm2, [("S2", 1), ("S3", 1), ("S6", 1)]),
                           (world.firm3, [("S4", 1), ("S1", 2)])):
            seen, _run = self.quarter(world, firm)
            self.assertEqual(sorted(seen), sorted(want), firm.name)
            self.assertEqual(firm.vars["te_pa_cn_n"], len(want))

    def test_a_listed_firm_s_quarter_reads_its_own_list_alone(self):
        """With the list made, the world's index can hold anything: the firm's quarter does not read it."""
        world = spread(FirmWorld())
        self.quarter(world, world.firm)
        world.glob.lists[INDEX] = [world.land["S2"]]
        seen, _run = self.quarter(world, world.firm)
        self.assertEqual(sorted(seen), [("S1", 1), ("S3", 2), ("S5", 1)])

    def test_the_quarter_walks_its_own_list_and_never_the_index_twice(self):
        body = block_text(ABROAD, "te_pa_abroad_firm_quarter")
        self.assertNotIn(INDEX, body)
        self.assertLess(body.index("te_pa_cn_list_check = yes"), body.index("variable = te_pa_cn_states"))
        self.assertLess(body.index("variable = te_pa_cn_states"), body.index("te_pa_cn_list_prune = yes"))
        self.assertLess(body.index("te_pa_cn_list_prune = yes"), body.index("te_pa_cn_drop_firm = yes"))

    def test_a_firm_left_with_none_drops_its_list_and_starts_anew(self):
        world = spread(FirmWorld())
        self.quarter(world, world.firm)
        for state, n in (("S1", 1), ("S3", 2), ("S5", 1)):
            world.unslot(state, n)
        seen, run = self.quarter(world, world.firm)
        self.assertEqual(seen, [])
        self.assertFalse(world.firm.lists.get("te_pa_cn_states"))
        self.assertNotIn("te_pa_cn_n", world.firm.vars)
        world.slot("S6", 2, world.firm)
        del world.firm.vars["te_pa_cn_n"]                           # as te_pa_cn_open finds it, before its count rises
        run.saved["te_pa_cn_list_state"] = world.land["S6"]
        run.run("te_pa_cn_list_add = yes", world.firm)
        self.assertEqual(names(world.firm.lists["te_pa_cn_states"]), ["S6"])

    def test_every_other_walk_of_a_firm_s_concessions_reads_its_list_when_listed(self):
        """Relief's scaling, listed and not: the same slots scaled, and listed without the world's index."""
        for listed in (True, False):
            with self.subTest(listed=listed):
                world = spread(FirmWorld())
                run = runner(world)
                if listed:
                    run.run("te_pa_cn_list_check = yes", world.firm)
                    world.glob.lists[INDEX] = [world.land["S2"]]
                run.run("te_pa_holdings_scale = { KEEP = 0.5 }", world.firm)
                got = {(s.name, n): s.vars.get(f"te_pa_c{n}_str") for s in world.land.values() for n in (1, 2)
                       if f"te_pa_c{n}_str" in s.vars}
                want = {("S1", 1): 20.0, ("S3", 2): 20.0, ("S5", 1): 20.0, ("S2", 1): 40.0, ("S3", 1): 40.0,
                        ("S4", 1): 40.0, ("S6", 1): 40.0, ("S1", 2): 40.0}
                self.assertEqual(got, want)

    def test_no_walk_of_one_firm_s_concessions_reads_the_index_unguarded(self):
        """Every walk of the world's index for one firm's slots (te_pa_cn_holds_firm, te_pa_wk_cn_here) is the list's
        making or the branch a firm not yet listed takes."""
        guarded = 0
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            text = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"(every|random)_in_global_list = \{\s*variable = te_pa_concession_states\s*"
                                 r"limit = \{\s*(te_pa_cn_holds_firm = yes|te_pa_wk_cn_here = yes)", text):
                before = text[:m.start()]
                name = re.findall(r"^(te_pa_\w+) = \{", before, flags=re.M)[-1]
                if name == "te_pa_cn_list_check":
                    continue
                head = before[before.rindex("te_pa_cn_is_listed = yes"):]
                self.assertRegex(head, r"\n\t+else(_if)? = \{", f"{path.name}: {name}")
                self.assertLess(len(head), 900, f"{path.name}: {name} reads the index far from its listed branch")
                guarded += 1
        self.assertEqual(guarded, 4, "te_pa_clear_firm, retrenchment's cut, te_pa_holdings_scale, te_pa_wk_try")


class AbroadRowsTest(unittest.TestCase):
    def rows(self, world, how, listed=True):
        """The home's te_pa_ab_out made by te_pa_ab_out_by_<how>, te_pa_ab_row_fill logged: (host, state, slot), in order."""
        run = runner(world, opaque=("te_pa_ab_row_fill",))
        if listed:
            for firm in world.firms:
                run.saved.update({"te_pa_home": firm.owner, "te_pa_cn_firm": firm})
                run.run("te_pa_cn_list_check = yes", firm)
        run.saved["te_pa_ab_home"] = world.home

        def fill(key, val, scope):
            if key == "te_pa_ab_row_fill":
                n = int(dict((k, v) for k, _o, v in val)["N"])
                state = run.saved["te_pa_ab_row_state"]
                scope.vars.update({"te_pa_ab_state": state, "te_pa_ab_n": float(n), "te_pa_ab_quiet": 0.0,
                                   "te_pa_ab_firm": state.vars[f"te_pa_c{n}_firm"]})
        run.on_opaque = fill
        run.run(f"te_pa_ab_out_by_{how} = yes\nte_pa_ab_mine_make = yes", world.home)
        out = world.home.lists.get("te_pa_ab_out", [])
        return [(r.vars["te_pa_ab_state"].owner.name, r.vars["te_pa_ab_state"].name, int(r.vars["te_pa_ab_n"]))
                for r in out], run

    def test_the_rows_from_the_firms_lists_are_the_index_s(self):
        want = {("FOR", "S1", 1), ("FOR", "S2", 1), ("FOR", "S3", 1), ("FOR", "S3", 2), ("HO2", "S5", 1),
                ("HO2", "S6", 1)}
        by_index, _run = self.rows(spread(FirmWorld()), "index")
        by_lists, _run = self.rows(spread(FirmWorld()), "lists")
        self.assertEqual(set(by_index), want)
        self.assertEqual(sorted(by_lists), sorted(by_index), "a row missing or made twice")
        hosts = [h for h, _s, _n in by_lists]
        self.assertEqual(hosts, sorted(hosts, key=hosts.index), "the rows come by host")
        self.assertEqual(len({h for i, h in enumerate(hosts) if i == 0 or hosts[i - 1] != h}), 2)

    def test_a_quiet_slot_a_dead_one_and_one_at_home_make_no_row(self):
        world = spread(FirmWorld())
        world.land["S1"].vars["te_pa_c1_quiet"] = 1.0
        world.land["S5"].vars["te_pa_c1_str"] = 0.0
        world.land["S6"].owner = world.home
        by_lists, _run = self.rows(world, "lists")
        self.assertEqual(sorted(by_lists), [("FOR", "S2", 1), ("FOR", "S3", 1), ("FOR", "S3", 2)])

    def test_the_refresh_reads_the_index_while_a_firm_is_not_listed(self):
        world = spread(FirmWorld())
        run = runner(world)
        triggers = script()[1]
        self.assertFalse(run.cond(triggers["te_pa_ab_firms_listed"], world.home))
        for firm in (world.firm, world.firm2):
            run.saved["te_pa_cn_firm"] = firm
            run.run("te_pa_cn_list_check = yes", firm)
        self.assertTrue(run.cond(triggers["te_pa_ab_firms_listed"], world.home))
        world.firm2.vars.pop("te_pa_cn_listed")
        self.assertFalse(run.cond(triggers["te_pa_ab_firms_listed"], world.home))
        world.firm2.vars.pop("te_pa_cn_n")                          # a firm with none needs no list
        self.assertTrue(run.cond(triggers["te_pa_ab_firms_listed"], world.home))
        body = block_text(ABROAD, "te_pa_ab_refresh")
        self.assertRegex(body, r"limit = \{ te_pa_ab_firms_listed = yes \}\s*te_pa_ab_out_by_lists = yes\s*\}\s*"
                               r"else = \{\s*te_pa_ab_out_by_index = yes")
        self.assertLess(body.index("te_pa_ab_out_by_index = yes"), body.index("te_pa_ab_mine_make = yes"))
        self.assertLess(body.index("te_pa_ab_mine_make = yes"), body.index("te_pa_ab_worst_clear = yes"))

    def test_each_firm_s_rows_are_its_own_and_go_with_the_country_s(self):
        world = spread(FirmWorld())
        _rows, run = self.rows(world, "lists")
        for firm, want in ((world.firm, ["S1", "S3", "S5"]), (world.firm2, ["S2", "S3", "S6"])):
            mine = firm.lists["te_pa_ab_mine"]
            self.assertEqual(sorted(r.vars["te_pa_ab_state"].name for r in mine), want)
            self.assertTrue(all(r.vars["te_pa_ab_firm"] is firm for r in mine))
        self.assertFalse(world.firm3.lists.get("te_pa_ab_mine"))
        # made again: no row twice
        run.run("te_pa_ab_mine_make = yes", world.home)
        self.assertEqual(len(world.firm.lists["te_pa_ab_mine"]), 3)
        rows = list(world.home.lists["te_pa_ab_out"])
        run.run("te_pa_ab_clear = yes", world.home)
        self.assertFalse(any(r.alive for r in rows))
        for firm in world.firms:
            self.assertFalse(firm.lists.get("te_pa_ab_mine"), "a firm's list kept a destroyed row")
        self.assertFalse(run.errors)

    def test_the_page_s_values_read_the_firm_s_own_rows(self):
        world = spread(FirmWorld())
        _rows, run = self.rows(world, "lists")
        values = script()[2]
        row = Obj("container", "row", tags=("te_pa_row",))
        row.vars["te_pa_r_firm"] = world.firm
        self.assertEqual(run.inline(values["te_pa_page_cn_unpaid"], row), 0)
        world.firm2.lists["te_pa_ab_mine"][0].vars["te_pa_ab_st"] = 1.0   # another firm's unpaid row
        self.assertEqual(run.inline(values["te_pa_page_cn_unpaid"], row), 0)
        world.firm.lists["te_pa_ab_mine"][1].vars["te_pa_ab_st"] = 1.0
        self.assertEqual(run.inline(values["te_pa_page_cn_unpaid"], row), 1)
        self.assertEqual(run.inline(values["te_pa_page_cn_unsound"], row), 1)
        self.assertEqual(run.inline(values["te_pa_page_cn_above"], row), 0)
        text = (ROOT / "common/script_values/te_pa_window_values.txt").read_text(encoding="utf-8-sig")
        self.assertNotIn("variable = te_pa_ab_out", text)
        self.assertEqual(text.count("variable = te_pa_ab_mine"), 6)
        count = block_text("common/script_values/te_pa_window_values.txt", "te_pa_page_cn_rows")   # a sum: read, not run
        self.assertIn("variable = te_pa_ab_mine", count)
        self.assertNotIn("owner", count)


class CardsReadTheFirmTest(unittest.TestCase):
    """The four cards of a firm's page that list rows build an item for each of the firm's own, none for another's."""

    def test_the_cards_lists_are_the_firm_s(self):
        text = (ROOT / "gui/te_pa_cards.gui").read_text(encoding="utf-8-sig")
        models = re.findall(r'datamodel = "\[([^"]*GetList\(\'(te_pa_\w+)\'\))\]"', text)
        own = "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetList('%s')"
        self.assertEqual(sorted(m for m, _n in models),
                         sorted([own % "te_pa_rec_list"] * 3 + [own % "te_pa_ab_mine"]))
        for kind in ("town", "lab", "found"):
            self.assertIn(f"ScriptContainer.HasTag('te_pa_rec_{kind}')", text)
        self.assertNotIn("GetList('te_pa_rec_rows')", text)
        self.assertNotIn("GetList('te_pa_ab_out')", text)


if __name__ == "__main__":
    unittest.main()
