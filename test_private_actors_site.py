"""Private Actors, concessions: the site preference, the ask, and a basis that ends (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "The site" and "When the basis ends";
plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C2).

What is pinned here:

- the site order ranks a candidate's tier first (a state with the firm's regional headquarters, then one where its
  home's investors own levels of its building types, then one that answers its goal) and the soft caps' price only
  within a tier, so no price lifts a candidate over a better tier;
- the search marks its firm's regional headquarters' states before it walks, weighs those states too, and clears the
  marks after; the search stays bounded;
- the generated reading has a branch for every registered type: the levels the home's investors own of the type's
  plain building types in the state;
- the ask: a candidate with no basis whose host could grant one (a country, not closed to the home, P23) is ranked
  as a site is; the firm keeps the best as te_pa_cn_ask (with its host) only when it ranks above the best site with a
  basis, or there is none (P9), and opens where it can either way;
- a concession with no basis buys no points, pays no upkeep (P7), wears down at the unpaid rate and carries +30
  Trouble (Review Focus 1);
- a slot from the first version has no basis: every read of it is null-safe or guarded;
- no slot records what it came for (C2's `came`, read by nothing once privilege was sized against upkeep, went in C8);
  the search still looks for its input's maker under Cheaper Inputs and its main building type under Dominance.

Run: .venv/bin/python -m pytest test_private_actors_site.py -q
"""

import re
import unittest

from test_private_actors_basis import (EFFECTS, TRIGGERS, VALUES, ROOT, block, chain, depth_at, get,
                                       holds, items, mask, parse, parse_text, te_pa, text, walk)

import gen_private_actors as gen

STRENGTH = "common/scripted_effects/te_pa_strength_effects.txt"
LOC = ROOT / "localization" / "english"

_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def inner(source: str, start: int) -> str:
    """The block opened by the first brace at or after start, braces included."""
    masked = mask(source)
    i = masked.index("{", start)
    depth = 0
    while True:
        if masked[i] == "{":
            depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0:
                return source[start:i + 1]
        i += 1


def type_branch(body: str, company: str) -> str:
    """The if / else_if branch of a generated per-type dispatch on the concession's firm, for one company type."""
    m = re.search(rf"(?:if|else_if) = \{{\n\t+limit = \{{ scope:te_pa_cn_firm = \{{ is_company_type = "
                  rf"company_type:{company} \}} \}}\n", body)
    if not m:
        raise AssertionError(f"no branch for {company}")
    return inner(body, m.start())


def number(values: dict, name: str) -> float:
    return float(values[name][1])


def truth(limit, env: dict) -> bool:
    """A limit's truth for the forms the ask's keep uses: exists = scope:X (env holds the saved scopes), NOT, OR,
    var:X > var:Y (env holds the variables)."""
    for key, op, value in items(limit):
        if key == "exists":
            ok = value in env
        elif key == "NOT":
            ok = not truth(value, env)
        elif key == "OR":
            ok = any(truth({k: (o, v)}, env) for k, o, v in items(value))
        elif key.startswith("var:") and op == ">" and value.startswith("var:"):
            ok = env[key[4:]] > env[value[4:]]
        elif key.startswith("var:") and op == "?=":
            ok = key[4:] in env and env[key[4:]] == float(value)
        else:
            raise AssertionError(f"unmodeled trigger {key}")
        if not ok:
            return False
    return True


class SiteOrderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(VALUES)
        cls.values_text = text(VALUES)

    def test_the_site_order_ranks_tiers_first(self):
        parts = list(items(self.values["te_pa_cn_site_order"][1]))
        self.assertEqual(parts[0], ("value", "=", "te_pa_cn_site_tier"))
        self.assertEqual(parts[1], ("multiply", "=", "te_pa_cn_tier_step"))
        self.assertEqual(parts[2][:2], ("add", "="))
        self.assertEqual([(k, v) for k, _o, v in items(parts[2][2])],
                         [("value", "100"), ("divide", "te_pa_cn_site_factor")])
        self.assertEqual(len(parts), 3)
        step = number(self.values, "te_pa_cn_tier_step")
        self.assertEqual(step, 1000)
        # the soft caps' extremes: every halving at once is the cheapest site, every doubling the dearest
        factor = block(self.values_text, "te_pa_cn_site_factor")
        halves = factor.count("multiply = te_pa_cn_cap_half")
        doubles = factor.count("multiply = te_pa_cn_cap_double")
        cheapest = number(self.values, "te_pa_cn_cap_half") ** halves
        dearest = number(self.values, "te_pa_cn_cap_double") ** doubles

        def order(tier, f):
            return tier * step + 100 / f

        # the dearest site of a tier ranks above the cheapest of the tier below (400 the most the price adds)
        self.assertGreater(step, 100 / cheapest)
        for tier in (1, 2):
            with self.subTest(tier=tier):
                self.assertGreater(order(tier + 1, dearest), order(tier, cheapest))
        # within a tier, the cheaper first, as before
        self.assertGreater(order(1, 1), order(1, 2))
        # the order is read by the site's try, and the ask's try reads it times the ask's reach (the rights track's
        # third pass, R3: te_pa_cn_ask_order)
        effects = te_pa("common/scripted_effects")
        self.assertEqual({top for top, (_op, body) in effects.items()
                          if any(v == "te_pa_cn_site_order" for _k, _o, v in walk(body))},
                         {"te_pa_cn_site_weigh"})
        self.assertEqual({top for top, (_op, body) in effects.items()
                          if any(v == "te_pa_cn_ask_order" for _k, _o, v in walk(body))},
                         {"te_pa_cn_site_weigh"})

    def test_the_tier_reads_hq_then_levels_then_goal(self):
        _op, body = self.values["te_pa_cn_site_tier"]
        parts = list(items(body))
        self.assertEqual(parts[0], ("value", "=", "1"))
        self.assertEqual([k for k, _o, _v in parts[1:]], ["if", "else_if"])
        got = [(limit, get(branch, "value")) for limit, branch in chain(body)]
        self.assertEqual(got, [
            ({"var:te_pa_cn_rhq_of": ("?=", "scope:te_pa_cn_firm")}, "3"),
            ({"te_pa_gen_cn_owned_levels": (">", "0")}, "2"),
        ])
        # every candidate answers the goal already (the search's limit, te_pa_cn_site_has), so 1 is its floor
        search = block(text(EFFECTS), "te_pa_cn_search_sites")
        self.assertEqual(search.count("te_pa_cn_site_has = { MAIN = $MAIN$ IN = $IN$ }"), 3)

    def test_the_hq_marks_are_cleared(self):
        search = block(text(EFFECTS), "te_pa_cn_search_sites")
        walks = [m.start() for m in re.finditer(r"scope:te_pa_cn_firm = \{\s*every_scope_regional_hqs = \{\s*"
                                                r"state \?= \{", search)]
        self.assertEqual(len(walks), 2, "one walk marks, one weighs and clears")
        mark, clear = (inner(search, start) for start in walks)
        home = search.index("scope:te_pa_home = {")
        # marked before the home's walks, which rank by the marks; cleared after them
        self.assertLess(walks[0], home)
        self.assertLess(search.index("every_neighbouring_state"), walks[1])
        self.assertIn("state ?= { set_variable = { name = te_pa_cn_rhq_of value = scope:te_pa_cn_firm } }", mark)
        self.assertNotIn("te_pa_cn_site_weigh", mark)
        # the clearing walk weighs its state while the mark is on it (its own headquarters' state is a candidate
        # wherever it is, once), then drops the mark whatever the weighing found
        weighed = clear.index("te_pa_cn_site_weigh = yes")
        dropped = clear.index("te_pa_drop = { VAR = te_pa_cn_rhq_of }")
        self.assertLess(weighed, dropped)
        state_block = clear.index("state ?= {")
        self.assertEqual(depth_at(clear, dropped), depth_at(clear, state_block) + 1)
        guard = clear[clear.rindex("limit = {", 0, weighed):weighed]
        for needed in ("has_variable = te_pa_cn_rhq_of", "te_pa_cn_site_ok = yes",
                       "te_pa_cn_site_has = { MAIN = $MAIN$ IN = $IN$ }"):
            self.assertIn(needed, guard)
        # the mark is written and dropped in the search alone, and read by the tier alone
        for folder in ("common/scripted_effects", "common/script_values", "common/scripted_triggers"):
            for path in sorted((ROOT / folder).glob("*.txt")):
                source = mask(path.read_text(encoding="utf-8-sig"))
                n = len(re.findall(r"\bte_pa_cn_rhq_of\b", source))
                with self.subTest(file=path.name):
                    if path.name == "te_pa_abroad_effects.txt":
                        self.assertEqual(n, mask(search).count("te_pa_cn_rhq_of"))
                    elif path.name == "te_pa_abroad_values.txt":
                        self.assertEqual(n, 1)
                    else:
                        self.assertEqual(n, 0)

    def test_the_search_stays_bounded(self):
        search = block(text(EFFECTS), "te_pa_cn_search_sites")
        self.assertNotRegex(search, r"\bevery_(state|country|company)\b")
        self.assertEqual(search.count("te_pa_cn_site_weigh = yes"), 3)


class OwnedLevelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = text(gen.VALUES_OUT)
        cls.plan = plan()

    def test_the_owned_levels_cover_every_type(self):
        owned = block(self.values, "te_pa_gen_cn_owned_levels")
        self.assertEqual(list(items(parse_text(owned).popitem()[1][1]))[0], ("value", "=", "0"))
        self.assertEqual(len(re.findall(r"is_company_type = company_type:", owned)), len(self.plan.sectors))
        self.assertGreater(len(self.plan.sectors), 300)
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                branch = type_branch(owned, s.company)
                self.assertEqual(branch.count("every_scope_building = {"), 1)
                self.assertEqual(sorted(re.findall(r"is_building_type = (\w+)", branch)), sorted(s.plain))
                self.assertIn('add = "levels_owned_by_country(scope:te_pa_home)"', branch)
                # each a building type of the plan's
                for name in re.findall(r"is_building_type = (\w+)", branch):
                    self.assertGreaterEqual(self.plan.building_index(name), 1)

    def test_the_readings_are_generated(self):
        self.assertIn("te_pa_gen_cn_owned_levels = {", gen.render_values(self.plan))
        # the levels of the building a concession came for were the flat privilege's reading; privilege is sized
        # against upkeep (the owner, 2026-11-29) and no surface reads them, so the generator writes them no more
        # (the Concessions track's C7)
        self.assertNotIn("te_pa_gen_cn_came_levels", gen.render_values(self.plan))
        self.assertNotIn("te_pa_cn_w_came ?=", gen.render_values(self.plan))


class AskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = text(EFFECTS)
        cls.effects = parse(EFFECTS)
        cls.triggers = text(TRIGGERS)

    def test_the_ask_needs_a_host_that_could_grant(self):
        ok = block(self.triggers, "te_pa_cn_ask_ok")
        self.assertIn("NOT = { is_country_type = decentralized }", ok)
        self.assertIn("NOT = { te_pa_cn_host_closed = { HOME = scope:te_pa_home } }", ok)
        self.assertIn("owner = {", ok)
        # the rights track's third pass (R2): and its grantor (the owner, or the top overlord that grants a puppet's
        # rights) could grant them: not the home, not closed to it
        self.assertIn("te_pa_rp_grantor_open = yes", ok)
        _op, weigh = self.effects["te_pa_cn_site_weigh"]
        branches = chain(weigh)
        self.assertEqual(len(branches), 2)
        (try_limit, tried), (ask_limit, asked) = branches
        # the first ranks the site as a site, the second as an ask, into its own best
        self.assertIn(("set_variable", "te_pa_cn_site_order"),
                      [(k, get(v, "value")) for k, _o, v in items(tried) if k == "set_variable"])
        self.assertIn(("set_variable", "te_pa_cn_ask_order"),
                      [(k, get(v, "value")) for k, _o, v in items(asked) if k == "set_variable"])
        self.assertEqual(ask_limit, {"var:te_pa_cn_basis_now": ("?=", "0"), "te_pa_cn_ask_ok": ("=", "yes")})
        # a site with any basis is never asked for, closed host or not
        for code in range(1, 7):
            self.assertFalse(holds({"var:te_pa_cn_basis_now": ("?=", "0")}, {"te_pa_cn_basis_now": code}))
        body = block(self.text, "te_pa_cn_site_weigh")
        self.assertLess(body.index("set_variable = { name = te_pa_cn_try value = te_pa_cn_ask_order }"),
                        body.index("remove_variable = te_pa_cn_basis_now"))
        # ranked as a site is, into its own best
        ask = block(self.text, "te_pa_cn_site_weigh")
        for needed in ("set_variable = { name = te_pa_cn_try value = te_pa_cn_ask_order }",
                       "var:te_pa_cn_try > scope:te_pa_cn_firm.var:te_pa_cn_ask_best",
                       "save_scope_as = te_pa_cn_ask_pick",
                       "name = te_pa_cn_ask_best value = scope:te_pa_cn_ask_pick.var:te_pa_cn_try",
                       "remove_variable = te_pa_cn_try"):
            self.assertIn(needed, ask)

    def test_the_ask_is_kept_only_above_the_best_site(self):
        do = block(self.text, "te_pa_do_open_concession")
        search = do.index("te_pa_gen_cn_search = yes")
        for needed in ("clear_saved_scope = te_pa_cn_ask_pick", "set_variable = { name = te_pa_cn_ask_best value = 0 }"):
            self.assertLess(do.index(needed), search)
        keep_at = do.index("name = te_pa_cn_ask value = scope:te_pa_cn_ask_pick")
        self.assertLess(search, keep_at)
        # both bests are read by the keep before they go
        self.assertLess(keep_at, do.index("remove_variable = te_pa_cn_best"))
        self.assertLess(keep_at, do.index("remove_variable = te_pa_cn_ask_best"))
        _op, body = self.effects["te_pa_do_open_concession"]
        keeps = [v for k, _o, v in items(body) if k == "if"
                 and any(k2 == "set_variable" and get(v2, "name") == "te_pa_cn_ask"
                         for k2, _o2, v2 in items(v))]
        self.assertEqual(len(keeps), 1)
        keep = keeps[0]
        limit = get(keep, "limit")
        # an ask its quarter wrote for a concession of its own whose basis has ended (te_pa_cn_ask_held) is left
        # alone (NoBasisTest in test_private_actors_rights.py)
        self.assertEqual(limit, {
            "NOT": ("=", {"var:te_pa_cn_ask_held": ("?=", "1")}),
            "exists": ("=", "scope:te_pa_cn_ask_pick"),
            "OR": ("=", {"NOT": ("=", {"exists": ("=", "scope:te_pa_cn_pick")}),
                         "var:te_pa_cn_ask_best": (">", "var:te_pa_cn_best")}),
        })
        sets = {get(v, "name"): get(v, "value") for k, _o, v in items(keep) if k == "set_variable"}
        self.assertEqual(sets, {"te_pa_cn_ask": "scope:te_pa_cn_ask_pick",
                                "te_pa_cn_ask_host": "scope:te_pa_cn_ask_pick.owner"})
        # else both go, but a held ask
        branch_else = do[do.index("else_if = {", keep_at):]
        branch_else = inner(branch_else, 0)
        self.assertIn("limit = { NOT = { var:te_pa_cn_ask_held ?= 1 } }", branch_else)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask }", branch_else)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask_host }", branch_else)
        # P9's table: kept above the best site, or with no site at all; never without an ask; never over a held ask
        cases = [
            ({}, False),
            ({"te_pa_cn_ask_held": 1, "scope:te_pa_cn_ask_pick": 1, "te_pa_cn_ask_best": 1500, "te_pa_cn_best": 0},
             False),
            ({"scope:te_pa_cn_ask_pick": 1, "te_pa_cn_ask_best": 1500, "te_pa_cn_best": 0}, True),
            ({"scope:te_pa_cn_ask_pick": 1, "scope:te_pa_cn_pick": 1, "te_pa_cn_ask_best": 3050, "te_pa_cn_best": 1100},
             True),
            ({"scope:te_pa_cn_ask_pick": 1, "scope:te_pa_cn_pick": 1, "te_pa_cn_ask_best": 1100, "te_pa_cn_best": 1100},
             False),
            ({"scope:te_pa_cn_ask_pick": 1, "scope:te_pa_cn_pick": 1, "te_pa_cn_ask_best": 1050, "te_pa_cn_best": 2200},
             False),
        ]
        for env, want in cases:
            with self.subTest(env=env):
                self.assertEqual(truth(limit, env), want)
        # the firm still opens where it can: the opening reads the pick alone
        opening = do[do.rindex("if = {", 0, do.index("te_pa_cn_open = yes")):]
        self.assertIn("scope:te_pa_cn_pick = { te_pa_cn_open = yes }", opening)
        self.assertNotIn("ask", do[do.index("exists = scope:te_pa_cn_pick\n"):])

    def test_the_ask_ranks_by_its_reach(self):
        """The rights track's third pass (R3): among the sites with no basis, the order is the site's own times how
        attainable the rights are (te_pa_cn_ask_reach), so a sheltered major power's best site loses to an ordinary
        site within reach; and the P9 keep compares that product with the best site's order (a basis's reach is 1)."""
        rights = text("common/script_values/te_pa_rights_values.txt")
        order = block(rights, "te_pa_cn_ask_order")
        self.assertIn("value = te_pa_cn_site_order", order)
        self.assertIn("multiply = te_pa_cn_ask_reach", order)
        self.assertIn("set_variable = { name = te_pa_cn_try value = te_pa_cn_ask_order }",
                      block(self.text, "te_pa_cn_site_weigh"))
        self.assertIn("set_variable = { name = te_pa_cn_try value = te_pa_cn_site_order }",
                      block(self.text, "te_pa_cn_site_weigh"))
        # the dearest tier-1 site within reach (100 / the dearest factor, at least 12.5) outranks the cheapest tier-3
        # site of a major power a great power's bloc shelters (reach 0.1: 0.5 x 0.2)
        step = number(parse(VALUES), "te_pa_cn_tier_step")
        self.assertGreater(1 * step + 12.5, (3 * step + 400) * 0.5 * 0.2)

    def test_the_ask_goes_with_its_firm(self):
        clear = block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_clear_firm")
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask }", clear)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask_host }", clear)
        header = self.text[:self.text.index("te_pa_do_open_concession = {")]
        self.assertIn("te_pa_cn_ask", header)


class NoBasisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strength = parse(STRENGTH)
        cls.strength_text = text(STRENGTH)
        cls.values = parse(VALUES)

    def step_parts(self):
        _op, body = self.strength["te_pa_cn_strength_step"]
        return list(items(body))

    def test_a_basis_that_ends_stops_buying_and_decays(self):
        parts = self.step_parts()
        none = {"var:te_pa_cn_w_basis": ("?=", "0")}
        at = next(i for i, (k, _o, v) in enumerate(parts) if k == "if" and get(v, "limit") == none)
        branch = parts[at][2]
        self.assertEqual(parts[at + 1][0], "else")
        paid = parts[at + 1][2]
        sets = {get(v, "name"): get(v, "value") for k, _o, v in items(branch) if k == "set_variable"}
        # P7: no upkeep billed for nothing; the unpaid rate's decay; the status no basis
        self.assertEqual(sets, {"te_pa_c$N$_upk": "0", "te_pa_cn_w_str": "te_pa_cn_str_after_decay",
                                "te_pa_c$N$_st": "3"})
        self.assertFalse([k for k, _o, _v in walk(branch) if k in ("te_pa_spend_funds", "change_variable")])
        # the other branch is the step as before: its upkeep, paid or its decay
        flat = [k for k, _o, _v in walk(paid)]
        self.assertIn("te_pa_spend_funds", flat)
        self.assertIn(("te_pa_c$N$_upk", "te_pa_cn_upkeep_value"),
                      [(get(v, "name"), get(v, "value")) for k, _o, v in items(paid) if k == "set_variable"])
        self.assertIn("te_pa_cn_str_after_decay", [v for _k, _o, v in walk(paid)])
        # the unpaid rate: the decay value subtracts the concession's unpaid decay
        decay = [(k, v) for k, _o, v in items(self.values["te_pa_cn_str_after_decay"][1])]
        self.assertIn(("subtract", "te_pa_cn_decay_quarter"), decay)
        # no points are bought without a basis: the buy sits under its own test, after the wear
        buys = [(i, v) for i, (k, _o, v) in enumerate(parts) if k == "if"
                and any(k2 == "te_pa_cn_strength_buy" for k2, _o2, _v2 in items(v))]
        self.assertEqual(len(buys), 1)
        self.assertEqual(get(buys[0][1], "limit"), {"NOT": ("=", none)})
        self.assertFalse([k for k, _o, _v in parts if k == "te_pa_cn_strength_buy"])
        source = block(self.strength_text, "te_pa_cn_strength_step")
        self.assertEqual(source.count("te_pa_cn_strength_buy = { N = $N$ }"), 1)
        self.assertLess(source.index("limit = { te_pa_v_st_s > te_pa_v_st_ceil }"),
                        source.index("te_pa_cn_strength_buy = { N = $N$ }"))
        # the wear above the ceiling keeps the status no basis (it marks 2 only a sound one)
        self.assertIn("limit = { var:te_pa_c$N$_st ?= 0 }", source)
        # Review Focus 1: a host that breaks free reads no basis at the next quarter, before the step and Trouble
        slot = block(text(EFFECTS), "te_pa_cn_slot_quarter")
        self.assertLess(slot.index("te_pa_cn_basis_write = yes"), slot.index("te_pa_cn_strength_step"))
        self.assertLess(slot.index("te_pa_cn_strength_step"), slot.index("te_pa_cn_trouble_value"))
        # what the notice tells a player home is what the step does
        notes = (LOC / "te_notifications_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertRegex(notes, r"notification_te_pa_cn_basis_lost_desc:0 \".*can buy no strength and wears down")

    def test_no_basis_adds_trouble(self):
        self.assertEqual(self.values["te_pa_cn_t_no_basis"][1], "30")
        parts = list(items(self.values["te_pa_cn_trouble_value"][1]))
        found = [i for i, (k, _o, v) in enumerate(parts) if k == "if"
                 and get(v, "limit") == {"var:te_pa_cn_w_basis": ("?=", "0")}]
        self.assertEqual(len(found), 1)
        self.assertEqual([(k, v) for k, _o, v in items(parts[found[0]][2]) if k != "limit"],
                         [("add", "te_pa_cn_t_no_basis")])
        # before the clamps
        self.assertLess(found[0], [k for k, _o, _v in parts].index("min"))

    def test_retrenchment_cuts_only_what_it_pays_for(self):
        # P7's consequence: a concession with no basis pays no upkeep, so it is neither counted as paid for (the
        # hook's test, te_pa_retrench_has_concession) nor picked as the weakest to stop paying for
        effects = text(EFFECTS)
        tally = block(effects, "te_pa_cn_tally")
        paid = tally[tally.rindex("limit = {", 0, tally.index("name = te_pa_cn_paid_n add = 1")):]
        paid = paid[:paid.index("change_variable")]
        self.assertIn("NOT = { scope:te_pa_cn_tally_state = { var:te_pa_c$N$_basis ?= 0 } }", paid)
        weak = block(effects, "te_pa_cn_weak_try")
        self.assertIn("NOT = { var:te_pa_c$N$_basis ?= 0 }", weak[:weak.index("save_scope_as = te_pa_cn_weak")])

    def test_the_has_basis_trigger(self):
        body = block(text(TRIGGERS), "te_pa_cn_has_basis")
        self.assertRegex(body, r"has_variable = te_pa_c\$N\$_basis\s+var:te_pa_c\$N\$_basis > 0")


class FirstVersionTest(unittest.TestCase):
    """A slot the first version made carries no basis until its first quarter."""

    READ = re.compile(r"var:(te_pa_c(?:\$N\$|1|2)_basis|te_pa_cn_w_basis)\b(\s*(\?=|[<>!]=?|=))?")

    def test_a_first_version_slot_starts_without_a_basis(self):
        seen = 0
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            source = path.read_text(encoding="utf-8-sig")
            masked = mask(source)
            for m in self.READ.finditer(masked):
                seen += 1
                name, op = m.group(1), m.group(3)
                if op == "?=":
                    continue
                # the innermost block holding the read must test the variable first
                depth, i = 0, m.start()
                while i > 0:
                    i -= 1
                    if masked[i] == "}":
                        depth += 1
                    elif masked[i] == "{":
                        if depth == 0:
                            break
                        depth -= 1
                with self.subTest(file=path.name, at=source[m.start():m.end() + 10]):
                    self.assertIn(f"has_variable = {name}", masked[i:m.start()])
        self.assertGreater(seen, 5)
        # the basis is written each quarter before the step reads it, under no limit of its own
        read = block(text(EFFECTS), "te_pa_cn_slot_quarter")
        at = read.index("set_variable = { name = te_pa_cn_w_basis value = var:te_pa_cn_basis_now }")
        # (in the slot's else branch, a held slot's quarter, and under no limit of its own there)
        self.assertEqual(depth_at(read, at), 2)
        self.assertGreater(read.rfind("\n\telse = {", 0, at), read.rfind("\n\tif = {", 0, at))
        self.assertIn("var:te_pa_cn_w_basis ?= 0", block(text(STRENGTH), "te_pa_cn_strength_step"))

    def test_the_search_looks_for_what_the_goal_needs(self):
        # the search's goal test: Cheaper Inputs (1) looks for its input's maker, Dominance (5) its main building; P4 of
        # the play-test notes of 2026-12-04: a large firm of any other goal diversifying abroad looks where Dominance does
        has = block(text(TRIGGERS), "te_pa_cn_site_has")
        self.assertRegex(has, r"var:te_pa_goal \?= 1 \}\s*has_building = \$IN\$")
        self.assertRegex(has, r"NOT = \{ scope:te_pa_cn_firm = \{ var:te_pa_goal \?= 1 \} \}\s*has_building = \$MAIN\$")

    def test_no_slot_records_what_it_came_for(self):
        # C2's `came` was read by nothing once privilege was sized against upkeep, so it went (C8): no file writes,
        # copies or drops it, and the header lists no such field
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            source = path.read_text(encoding="utf-8-sig")
            with self.subTest(file=path.name):
                self.assertNotRegex(source, r"te_pa_c(?:\$N\$|<N>|1|2)_came\b|te_pa_cn_w_came\b")


if __name__ == "__main__":
    unittest.main()
