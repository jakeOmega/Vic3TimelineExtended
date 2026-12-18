"""Private Actors, politics at home (docs/systems/mod_systems/private_actors.md § Politics at Home; plan Task 5a).

What is pinned here:

- a patronage modifier for every interest group type the game has (vanilla's and the mod's, merged), each carrying
  its group's political strength at the cap, every one removed by the teardown, and applied from the quarter only;
- every Electoral Finance law has its campaign-money rule (one of te_pa_ef_*'s triggers names it, or it is the
  group's "none" law), and every speech law has its press rule;
- the sides' settlement runs once for an ended law: it is called only behind has_variable = te_pa_side_law, and its
  body reads whether the law passed and then removes te_pa_side_law before it pays any firm;
- campaign money is spent only through te_pa_spend_funds, from te_pa_campaign_spend, which every money verb calls;
- the verbs: A Friendly Law's list, campaign money in Cheaper Inputs', A Protected Market's and Dominance's, the press
  in the cartel firm's lists, the side spend and the press after the goal's verb, stall widened (the quarter's stays
  the cartel's);
- the presses' terms in the exposure hook, beside the inquiry's; the election's end hooked; ledger codes in 40-49;
  the two self-checks with their play-test rows;
- secret money names no firm until exposed (the side's sums, its ranking, the row's total and the settlement's lines
  count the open part), its exposure taints the foundation and takes back from each group what it was given, and
  Donation Limits caps a firm's open money a year; the teardown drops a campaign's records and its wagers (review B);
- a firm page's Political Ties (playtest notes U1) is written by the row sync for a firm alone, changes nothing but the
  row, ranks the groups by the firm's open money, and names a wager only where the spend that placed it was open.

Run: .venv/bin/python -m pytest test_private_actors_politics.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402

POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
ON_ACTIONS = "common/on_actions/te_pa_on_actions.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def te_pa(folder: str, generated: bool = True) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        if generated or "_gen_" not in path.name:
            out.update(parse(path.relative_to(ROOT)))
    return out


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def callers(callee: str) -> set:
    out = set()
    for folder in ("common/scripted_effects", "common/on_actions", "common/scripted_guis"):
        for path in sorted((ROOT / folder).glob("*.txt")):
            body = path.read_text(encoding="utf-8-sig", errors="replace")
            if callee not in body:
                continue
            for top, (_op, value) in parse(path.relative_to(ROOT)).items():
                if any(k == callee for k, _ in walk(value)):
                    out.add(top)
    return out


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


class PatronageTest(unittest.TestCase):
    """§ 8.3: patronage is a country modifier per interest group, capped, from one refresh site, off with the rule."""

    @classmethod
    def setUpClass(cls):
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        cls.state = gen.load_state()

    def test_every_interest_group_type_has_its_modifier(self):
        groups = set(self.state.get_data("Interest Groups") or {})
        self.assertGreaterEqual(len(groups), 8)
        self.assertEqual(set(plan().igs), groups)
        for ig in sorted(groups):
            with self.subTest(ig=ig):
                name = f"{gen.PATRONAGE_PREFIX}{ig}"
                self.assertIn(name, self.modifiers)
                body = dict(items(self.modifiers[name][1]))
                self.assertEqual(body[f"interest_group_{ig}_pol_str_mult"],
                                 gen._fmt(gen.cfg.NUMBERS["patronage_cap"]))

    def test_the_cap_is_twenty_percent(self):
        self.assertEqual(gen.cfg.NUMBERS["patronage_cap"], 0.2)
        # the multiplier never passes 1 (te_pa_pat_quarter_one clamps it)
        self.assertIn("clamp_variable = { name = te_pa_pm_$IG$ max = 1 min = 0 }",
                      block(POLITICS_EFFECTS, "te_pa_pat_quarter_one"))

    def test_the_teardown_removes_every_patronage_modifier(self):
        effects = {**te_pa("common/scripted_effects")}
        removed, seen = set(), set()

        def visit(name):
            if name in seen or name not in effects:
                return
            seen.add(name)
            for key, value in walk(effects[name][1]):
                if key == "remove_modifier":
                    removed.add(value)
                elif key in effects:
                    visit(key)

        visit("te_pa_teardown")
        self.assertIn("te_pa_gen_patronage_remove_all", seen)
        wanted = {name for name in self.modifiers if name.startswith(gen.PATRONAGE_PREFIX)}
        self.assertTrue(wanted)
        self.assertEqual(wanted - removed, set())

    def test_applied_from_the_quarter_only(self):
        self.assertEqual(callers("te_pa_gen_patronage_quarter"), {"te_pa_quarter"})
        adds = {dict(items(v))["name"] for k, v in walk(parse(gen.EFFECTS_OUT)["te_pa_gen_patronage_quarter"][1])
                if k == "add_modifier"}
        self.assertEqual(adds, {f"{gen.PATRONAGE_PREFIX}{ig}" for ig in plan().igs})

    def test_the_nation_tab_lists_them(self):
        nation = (ROOT / "scripts/generators/gen_nation_tab.py").read_text(encoding="utf-8")
        self.assertIn('"te_pa_patronage_*"', nation)


class LawRulesTest(unittest.TestCase):
    """§ 8.3's and § 8.5's tables: every Electoral Finance law and every speech law has its rule."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = parse(POLITICS_TRIGGERS)
        cls.laws = plan().laws
        state = gen.load_state()
        cls.all_laws = state.get_data("Laws") or {}

    def group(self, name: str) -> list[str]:
        return sorted(k for k, v in self.all_laws.items() if gen._unwrap(gen._body(self.all_laws, k).get("group")) == name)

    def test_every_electoral_finance_law_has_a_campaign_money_rule(self):
        laws = self.group("lawgroup_electoral_finance")
        self.assertEqual(len(laws), 4)
        named = set()
        for trigger in ("te_pa_ef_none", "te_pa_ef_open", "te_pa_ef_limits", "te_pa_ef_public"):
            named |= {v.removeprefix("law_type:") for k, v in walk(self.triggers[trigger][1]) if k == "has_law"}
        # te_pa_ef_none is the law with no other rule (No Campaign Finance Laws): it names the other three, negated
        for law in laws:
            with self.subTest(law=law):
                self.assertTrue(law in named or law == "law_no_campaign_finance_laws", law)
        self.assertEqual(named, set(laws) - {"law_no_campaign_finance_laws"})
        # each rule is read where the money is split (te_pa_cm_open_value / _hidden_value) or the form chosen
        values = text(POLITICS_VALUES)
        for trigger in ("te_pa_ef_limits", "te_pa_ef_public"):
            self.assertIn(f"{trigger} = yes", values)
        self.assertIn("te_pa_ef_none = no", block(POLITICS_TRIGGERS, "te_pa_cm_momentum_form"))

    def test_every_speech_law_has_a_press_rule(self):
        laws = self.group("lawgroup_free_speech")
        self.assertEqual(set(laws), {"law_outlawed_dissent", "law_censorship", "law_right_of_assembly",
                                     "law_protected_speech"})
        rules = text(POLITICS_TRIGGERS) + text(POLITICS_EFFECTS)
        # Outlawed Dissent: none founded (te_pa_press_allowed), one that exists closes (te_pa_press_quarter)
        self.assertIn("has_law = law_type:law_outlawed_dissent", block(POLITICS_TRIGGERS, "te_pa_press_allowed"))
        self.assertIn("has_law = law_type:law_outlawed_dissent", block(POLITICS_EFFECTS, "te_pa_politics_firm_quarter"))
        # Censorship: Favored and Tolerated only; a Restrained firm's closed at no cost
        self.assertIn("has_law = law_type:law_censorship", block(POLITICS_TRIGGERS, "te_pa_press_allowed"))
        self.assertIn("has_law = law_type:law_censorship", block(POLITICS_TRIGGERS, "te_pa_press_close_free"))
        # Right of Assembly and Protected Speech: free, and closing takes a suit won (the court's bar)
        self.assertIn("te_pa_v_cartel_barred_until > te_history_month_index",
                      block(POLITICS_TRIGGERS, "te_pa_sa_can_close_press"))
        for law in ("law_right_of_assembly", "law_protected_speech"):
            # neither is named: the default, free, is theirs, and the suit is their way to close one
            self.assertNotIn(f"law_type:{law}", rules, law)


class SettlementTest(unittest.TestCase):
    """§ 8.2: the sides are settled once when the turn or the quarter finds their law no longer enacted."""

    def test_the_settlement_runs_once_per_ended_law(self):
        self.assertEqual(callers("te_pa_sides_settle"), {"te_pa_sides_check"})
        check = parse(POLITICS_EFFECTS)["te_pa_sides_check"][1]
        branches = [v for k, v in items(check) if k == "if"]
        guarded = [b for b in branches if ("te_pa_sides_settle", "yes") in list(items(b))]
        self.assertEqual(len(guarded), 1)
        limit = list(items(dict(items(guarded[0]))["limit"]))
        self.assertIn(("has_variable", "te_pa_side_law"), limit)
        self.assertIn(("te_pa_side_law_enacting", "no"), limit)
        body = block(POLITICS_EFFECTS, "te_pa_sides_settle")
        read = body.index("te_pa_gen_law_n_in_force = { VAR = te_pa_side_law }")
        removed = body.index("remove_variable = te_pa_side_law")
        paid = body.index("every_company")
        self.assertLess(read, removed)
        self.assertLess(removed, paid)
        # the sides are opened only while none are
        opener = [b for b in branches if b is not guarded[0]][0]
        self.assertIn(("NOT", {"has_variable": ("=", "te_pa_side_law")}), list(items(dict(items(opener))["limit"])))

    def test_a_side_s_place_past_its_end_takes_no_firm(self):
        # 2026-11-29: "Given position was bigger than the list" at the ordered list, 4 lines; a position past the end
        # takes the last firm again, so the third place showed the second firm. The place is taken only when the
        # side has that many firms, counted on the ordered list's own conditions, and each call's place is N - 1.
        one = parse(POLITICS_EFFECTS)["te_pa_side_top_one"][1]
        guard = next(v for k, v in items(one) if k == "if")
        count = dict(items(dict(items(guard))["limit"]))["any_company"]
        ordered = dict(items(guard))["ordered_company"]
        conditions = [kv for kv in items(count) if kv[0] != "count"]
        self.assertEqual(conditions, list(items(dict(items(ordered))["limit"])))
        self.assertIn(("count", "$N$"), list(items(count)))
        self.assertIn(">=", str(count))
        self.assertNotIn("ordered_company", [k for k, _ in items(one)])
        calls = re.findall(r"te_pa_side_top_one = \{ SIDE = (\w+) SIGN = -?1 POS = (\d) N = (\d) \}",
                           block(POLITICS_EFFECTS, "te_pa_sides_top"))
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(int(pos) == int(n) - 1 for _, pos, n in calls))

    def test_a_petition_s_place_past_its_end_takes_no_firm(self):
        # Seen in game, 2026-11-29 (a copy of the owner's 1936 save, 95 days): the same "Given position was bigger
        # than the list" at te_pa_pt_top_one, the top three firms behind each side of a petition. It gets the guard
        # te_pa_side_top_one has: the place is taken only when that many firms have spent on that side.
        one = parse(POLITICS_EFFECTS)["te_pa_pt_top_one"][1]
        guard = next(v for k, v in items(one) if k == "if" and "ordered_company" in dict(items(v)))
        count = dict(items(dict(items(guard))["limit"]))["any_company"]
        ordered = dict(items(guard))["ordered_company"]
        conditions = [kv for kv in items(count) if kv[0] != "count"]
        self.assertEqual(conditions, list(items(dict(items(ordered))["limit"])))
        self.assertIn(("count", "$N$"), list(items(count)))
        self.assertNotIn("ordered_company", [k for k, _ in items(one)])
        calls = re.findall(r"te_pa_pt_top_one = \{ SIDE = (\w+) SIGN = -?1 POS = (\d) N = (\d) \}",
                           block(POLITICS_EFFECTS, "te_pa_pt_side_spend"))
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(int(pos) == int(n) - 1 for _, pos, n in calls))

    def test_the_check_runs_at_the_turn_and_the_quarter(self):
        self.assertEqual(callers("te_pa_sides_check"), {"te_pa_turn", "te_pa_quarter"})

    def test_winners_gain_and_losers_lose_five(self):
        values = parse(POLITICS_VALUES)
        self.assertEqual(values["te_pa_side_conn_win"][1], "5")
        self.assertEqual(values["te_pa_side_conn_lose"][1], "5")

    def test_the_election_is_settled_once_a_month_after_its_end(self):
        hooks = text(ON_ACTIONS)
        hook = hooks[hooks.index("on_election_campaign_end = {"):]
        self.assertIn("te_pa_election_end_on_action", hook[:hook.index("}")])
        self.assertIn("te_pa_on = yes", block("common/on_actions/te_pa_on_actions.txt", "te_pa_election_end_on_action"))
        settle = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        settle = settle[settle.index("remove_variable = te_pa_elect_end"):]
        self.assertLess(settle.index("every_company"), settle.index("te_pa_bet_settle = yes"))
        monthly = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertIn("te_history_month_index > var:te_pa_elect_end", monthly)


class MoneyTest(unittest.TestCase):
    """Money from nowhere or money twice (plan Review Focus 4): campaign money goes through te_pa_spend_funds."""

    def test_campaign_money_is_spent_only_through_te_pa_spend_funds(self):
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_cm_spend_value USE = camp }", spend)
        # the money's effects only once it is spent
        self.assertLess(spend.index("te_pa_spend_funds"), spend.index("var:te_pa_spent ?= 1"))
        self.assertLess(spend.index("var:te_pa_spent ?= 1"), spend.index("add_momentum"))
        # Task 5b: a firm whose petition the government took up backs its side at the next election; the third pass's
        # laws track: a firm's campaign for a law (te_pa_campaign_effects.txt) spends through the same site; the
        # third pass's Favor (F8): its two money requests spend through the one path, so the Electoral Finance law
        # splits them as it splits a firm's own (test_private_actors_favor.py)
        # organizations A2a: an organization's Campaign spends its Funds through the same path (te_pa_orgv_do_campaign);
        # A2b: and its Back This Law and Back the Groups in Government (te_pa_org_pt_effects.txt)
        self.assertEqual(callers("te_pa_campaign_spend"),
                         {"te_pa_do_campaign", "te_pa_do_back_side", "te_pa_monthly",
                          "te_pa_do_law_campaign", "te_pa_fv_back_spend_now", "te_pa_fv_req_gov",
                          "te_pa_orgv_do_campaign", "te_pa_ofv_back_spend", "te_pa_ofv_gov"})
        # nothing else in the area touches the funds or the pool
        for rel in (POLITICS_EFFECTS,):
            body = text(rel)
            self.assertNotIn("name = te_pa_funds ", body)
            self.assertNotIn("add_investment_pool", body)
            self.assertNotIn("add_treasury", body)
        for m in re.finditer(r"te_pa_spend_funds = \{ AMOUNT = (\S+) USE = \w+ \}", text(POLITICS_EFFECTS)):
            self.assertRegex(m.group(1), r"^te_pa_\w+_value$")

    def test_the_secret_part_is_what_the_law_forbids(self):
        values = text(POLITICS_VALUES)
        hidden = block(POLITICS_VALUES, "te_pa_cm_hidden_value")
        self.assertIn("te_pa_v_bold >= te_pa_cm_secret_bold", hidden)
        self.assertIn("te_pa_ef_limits = yes", hidden)
        self.assertIn("te_pa_ef_public = yes", hidden)
        self.assertIn("multiply = te_pa_cm_secret_public_mult", block(POLITICS_VALUES, "te_pa_cm_secret_units_value"))
        self.assertIn("te_pa_cm_limit_share = 0.01", values)


class SecretMoneyTest(unittest.TestCase):
    """§ 4.6: secret campaign money names no firm until it is exposed (review B1, B3, B5, B9)."""

    def test_the_named_figures_count_the_open_part_only(self):
        side = block(POLITICS_EFFECTS, "te_pa_do_back_side")
        # the side's sums and the firm's side spend take the open part; the secret part is held apart, unnamed
        self.assertNotIn("te_pa_cm_paid", side)
        self.assertIn("add = scope:te_pa_side_firm.var:te_pa_cm_open }", side)
        self.assertIn("add = var:te_pa_cm_open", block(POLITICS_VALUES, "te_pa_side_spent_after"))
        self.assertIn("add = var:te_pa_cm_hidden", block(POLITICS_VALUES, "te_pa_side_hidden_after"))
        # the row shows what is known; the full sum stays where no firm is named (the Electoral Finance stance)
        core = text("common/scripted_effects/te_pa_core_effects.txt")
        self.assertIn("FROM = te_pa_campaign_open TO = te_pa_r_cm_total", core)
        self.assertNotIn("FROM = te_pa_campaign_total TO", core)
        self.assertNotIn("cm_hidden", block(POLITICS_VALUES, "te_pa_campaign_open_after"))
        gen_values = text(gen.VALUES_OUT)
        stance = gen_values[gen_values.index("\nte_pa_gen_campaign_share = {"):]
        self.assertIn("var:te_pa_campaign_total", stance[:stance.index("\n}")])
        # the ranking and the settlement's lines read the open figure only
        self.assertEqual(parse(POLITICS_VALUES)["te_pa_side_rank_order"][1], {"value": ("=", "te_pa_v_side_spent")})
        settle = block(POLITICS_EFFECTS, "te_pa_sides_settle")
        self.assertIn("TOTAL = te_pa_side_for VERB = 41", settle)
        self.assertIn("te_pa_drop = { VAR = te_pa_side_hidden }", settle)

    def test_an_exposure_names_it_and_takes_back_by_group(self):
        expose = block(POLITICS_EFFECTS, "te_pa_expose_cm")
        reveal = expose.index("te_pa_ledger_reveal = { WHICH = cm }")
        # what it gave in secret joins the named figures only here
        self.assertLess(reveal, expose.index("name = te_pa_campaign_open value = te_pa_v_campaign_total"))
        self.assertIn("value = te_pa_side_spent_exposed", expose)
        self.assertIn("te_pa_sides_top = yes", expose)
        # B3: the foundation is tainted, as every other exposure's costs do
        self.assertIn("te_pa_taint_found = yes", expose)
        self.assertIn("te_pa_press_discredit_apply = yes", expose)
        # B5: kept by group at the spend, taken back from each group
        self.assertIn("te_pa_gen_cms_take = yes", expose)
        # pa7, the split: each part of a spend goes through the generated te_pa_gen_pat_part, whose helper keeps the
        # part's secret units by group (te_pa_cms_add_one) beside the group's total
        self.assertIn("te_pa_cm_pat_part = { WHO = te_pa_cm_ig SH = te_pa_cm_sh_a_value }",
                      block(POLITICS_EFFECTS, "te_pa_campaign_spend"))
        part = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        self.assertIn("change_variable = { name = te_pa_cms_$IG$ add = te_pa_cm_part_secret_units_value }", part)
        self.assertIn("limit = { var:te_pa_cm_hidden > 0 }", part)
        self.assertIn("te_pa_cm_part_secret_units_value", block(POLITICS_EFFECTS, "te_pa_pat_part_one"))
        self.assertNotIn("te_pa_cm_secret_ig", text(POLITICS_EFFECTS))
        generated = parse(gen.EFFECTS_OUT)
        for name, helper in (("te_pa_gen_pat_part", "te_pa_pat_part_one"), ("te_pa_gen_cms_take", "te_pa_cms_take_one"),
                             ("te_pa_gen_cms_quarter", "te_pa_cms_quarter_one"),
                             ("te_pa_gen_cms_clear", "te_pa_cms_clear_one")):
            with self.subTest(effect=name):
                groups = {dict(items(v)).get("IG") for k, v in walk(generated[name][1]) if k == helper}
                self.assertEqual(groups, set(plan().igs))
        take = block(POLITICS_EFFECTS, "te_pa_cms_take_one")
        self.assertIn("change_variable = { name = te_pa_pat_$IG$ subtract = te_pa_v_cm_stage }", take)
        self.assertIn("remove_variable = te_pa_cms_$IG$", take)
        # the quarter fades it and the clear drops it with the money
        quarter = block(POLITICS_EFFECTS, "te_pa_politics_firm_quarter")
        self.assertIn("te_pa_gen_cms_quarter = yes", quarter)
        self.assertIn("te_pa_gen_cms_clear = yes", quarter)
        self.assertIn("te_pa_gen_cms_clear = yes", block(POLITICS_EFFECTS, "te_pa_politics_clear"))

    def test_donation_limits_caps_a_firms_open_money_a_year(self):
        # B9: the cap reads the firm's open money since its last turn, and the turn starts the count again
        room = block(POLITICS_VALUES, "te_pa_cm_cap_room")
        self.assertIn("owner = { add = te_pa_cm_cap }", room)
        self.assertIn("subtract = te_pa_v_cm_open_year", room)
        self.assertIn("max = te_pa_cm_cap_room", block(POLITICS_VALUES, "te_pa_cm_open_value"))
        self.assertIn("subtract = te_pa_cm_cap_room", block(POLITICS_VALUES, "te_pa_cm_hidden_value"))
        self.assertIn("name = te_pa_cm_open_year value = te_pa_cm_open_year_after",
                      block(POLITICS_EFFECTS, "te_pa_campaign_spend"))
        self.assertIn("add = var:te_pa_cm_open", block(POLITICS_VALUES, "te_pa_cm_open_year_after"))
        turn = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")
        self.assertLess(turn.index("te_pa_drop = { VAR = te_pa_cm_open_year }"), turn.index("te_pa_stake_pick"))


class TiesTest(unittest.TestCase):
    """Playtest notes U1 (2026-12-03, the owner: "The Politics box shows support by company, but a company has no
    display of support for IGs"): a firm page's Political Ties, display only, from figures the module keeps; secret
    money in none of them (§ 4.6). Since 2026-12-09 an organization's page ranks its own patronage the same way (the
    owner, 2026-12-08: "Movements should probably get a political ties and patronage section to match firms")."""

    @classmethod
    def setUpClass(cls):
        # the firm's Political Ties row (te_pa_ties_row's body, written into te_pa_row_sync's firm branch)
        sync = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_row_sync")
        start = sync.index("te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_own_ig TO = te_pa_r_own_ig }")
        end = sync.index("\n", sync.index("set_variable = { name = te_pa_r_bet_form", start))
        cls.row = sync[start:end]
        cls.rank = block(POLITICS_EFFECTS, "te_pa_ties_rank")
        cls.slot = block(POLITICS_EFFECTS, "te_pa_ties_slot")
        cls.mark = block(POLITICS_EFFECTS, "te_pa_ties_mark")

    def test_the_row_sync_writes_it_for_a_firm_and_the_group_for_an_organization(self):
        sync = text("common/scripted_effects/te_pa_core_effects.txt")
        sync = sync[sync.index("\nte_pa_row_sync = {"):]
        sync = sync[:sync.index("\n}")]
        firm_at = sync.index("limit = { te_pa_is_ma = no }")
        movement_at = sync.index("\telse = {", firm_at)
        self.assertEqual(sync.count("te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_own_ig TO = te_pa_r_own_ig }"), 1)
        self.assertTrue(firm_at < sync.index("te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_own_ig TO = te_pa_r_own_ig }") < movement_at)
        self.assertGreater(sync.index("FROM = te_pa_ma_ig TO = te_pa_r_ma_ig"), movement_at)

    def test_display_only(self):
        # it writes the row and nothing else: no figure of the firm's or its country's changes
        for name, body in (("row", self.row), ("rank", self.rank), ("slot", self.slot), ("mark", self.mark)):
            with self.subTest(part=name):
                self.assertNotIn("change_variable", body)
                for var in re.findall(r"set_variable = \{ name = (\w+)", body):
                    self.assertTrue(var.startswith("te_pa_r_"), var)

    def test_the_groups_largest_first_from_the_open_money(self):
        self.assertIn("te_pa_ties_rank = yes", self.row)
        self.assertIn("set_variable = { name = te_pa_r_tie_n value = 0 }", self.rank)
        for k in (1, 2, 3):
            self.assertIn(f"te_pa_ties_slot = {{ K = {k} POS = {k - 1} }}", self.rank)
        self.assertIn("count >= $K$", self.slot)
        self.assertIn("order_by = te_pa_gen_tie_pu", self.slot)
        self.assertIn("check_range_bounds = no", self.slot)
        values = parse(gen.VALUES_OUT)
        for name, holder, prefix in (("te_pa_gen_tie_pu", "scope:te_pa_tie_firm", "te_pa_pu_"),
                                     ("te_pa_gen_tie_pat", "owner", "te_pa_pat_"),
                                     ("te_pa_gen_tie_pm", "owner", "te_pa_pm_")):
            with self.subTest(value=name):
                read = {v for k, v in walk(values[name][1]) if k == "value" and isinstance(v, str) and "var:" in v}
                self.assertEqual(read, {f"{holder}.var:{prefix}{ig}" for ig in plan().igs})
        # the share is of the group's whole total, so the parts named never add up to the secret money
        share = block(POLITICS_VALUES, "te_pa_tie_share")
        self.assertIn("value = te_pa_gen_tie_pu", share)
        self.assertIn("divide = te_pa_gen_tie_pat", share)
        self.assertIn("multiply = te_pa_gen_patronage_cap", block(POLITICS_VALUES, "te_pa_tie_strength"))
        part = block(POLITICS_VALUES, "te_pa_tie_part")
        self.assertIn("value = te_pa_tie_share", part)
        self.assertIn("multiply = te_pa_tie_strength", part)

    def test_secret_money_stays_out(self):
        values = text(gen.VALUES_OUT)
        tie = values[values.index("\nte_pa_gen_tie_pu = {"):]
        tie = tie[:tie.index("\n}")]
        for body in (self.row, self.rank, self.slot, self.mark, tie):
            for secret in ("te_pa_cms_", "te_pa_cm_secret", "te_pa_cm_hidden"):
                self.assertNotIn(secret, body)
        # the wager is named only where the spend that placed it was open in part
        place = block(POLITICS_EFFECTS, "te_pa_bet_place")
        seen = place[place.index("var:te_pa_cm_open > 0"):]
        self.assertIn("set_variable = { name = te_pa_bet_seen value = 1 }", seen[:200])
        self.assertLess(place.index("te_pa_drop = { VAR = te_pa_bet_seen }"), place.index("var:te_pa_cm_open > 0"))
        self.assertIn("var:te_pa_bet_seen ?= 1", self.row)
        # it goes wherever the wager goes
        effects = text(POLITICS_EFFECTS)
        self.assertEqual(effects.count("te_pa_drop = { VAR = te_pa_bet_form }"),
                         effects.count("te_pa_drop = { VAR = te_pa_bet_seen }") - 1)

    def test_the_reason_is_the_last_spends_part(self):
        for p in ("a", "b", "c"):
            self.assertIn(f"te_pa_ties_mark = {{ K = $K$ P = {p} }}", self.slot)
        self.assertIn("te_pa_gen_ig_n = scope:te_pa_sync_firm.var:te_pa_cmx_$P$", self.mark)
        self.assertIn("value = scope:te_pa_sync_firm.var:te_pa_cmx_why_$P$", self.mark)

    # ---- an organization's (the movement page's Political Ties, 2026-12-09) ----

    def test_an_organization_keeps_its_open_patronage_by_group(self):
        # its spend's part onto its own record under the firms' name, beside its country's organizations' total, its
        # open units alone (the record never sees its secret part, which goes to te_pa_org_cm_secret)
        part = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        org = part[part.index("else = {"):]
        self.assertLess(org.index("set_variable = { name = te_pa_pom_$IG$ value = 0 }"),
                        org.index("te_pa_pu_add_one = { IG = $IG$ }"))
        add = block(POLITICS_EFFECTS, "te_pa_pu_add_one")
        self.assertIn("change_variable = { name = te_pa_pu_$IG$ add = te_pa_cm_part_open_units_value }", add)
        for secret in ("te_pa_cms_", "te_pa_cm_secret", "te_pa_cm_hidden", "secret_units"):
            self.assertNotIn(secret, add)
        # te_pa_pom_add_one stages and removes its own temporary, so the record's add reads the spend's figures
        pom = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        self.assertIn("remove_variable = te_pa_cm_part_units", pom)
        # its last patronage spend's one part noted as a firm's first, for the hover's reason; no b or c
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        note = spend[spend.index("te_pa_cm_split_note = yes"):]
        note = note[:note.index("te_pa_cm_lines = { OPEN = 44")]
        self.assertIn("else = {\n\t\t\t\tte_pa_cm_note_part = { WHO = te_pa_cm_ig N = a SH = te_pa_cm_sh "
                      "WHY = te_pa_cm_why }", note)
        self.assertNotIn("N = b", note)

    def test_an_organizations_tally_fades_with_the_totals_after_its_row(self):
        quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        # the politics quarter's walk (its body written into te_pa_quarter): the one that fades the tallies
        walk_at = quarter.index("every_political_movement = {", quarter.index("te_pa_gen_patronage_quarter = yes"))
        movements = quarter[walk_at:quarter.index("te_pa_pol_refresh = yes", walk_at)]
        self.assertIn("te_pa_is_ma = yes", movements)
        self.assertIn("has_variable = te_pa_init", movements)
        self.assertIn("te_pa_gen_pu_quarter = yes", movements)
        self.assertLess(quarter.index("te_pa_gen_patronage_quarter = yes"), walk_at)
        # the organization's quarter (its row's sync) runs before the country's patronage fade, as a firm's does
        core = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertLess(core.index("te_pa_ma_quarter_one = yes"), core.index("te_pa_gen_patronage_quarter = yes"))
        self.assertIn("te_pa_row_sync = yes", block("common/scripted_effects/te_pa_ma_effects.txt",
                                                    "te_pa_ma_quarter_one"))

    def test_an_organizations_tally_goes_at_its_suspend_and_is_never_mirrored(self):
        suspend = block("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_suspend")
        self.assertIn("te_pa_gen_pu_clear = yes", suspend)
        for var in ("te_pa_cmx_a", "te_pa_cmx_sh_a", "te_pa_cmx_why_a"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", suspend)
        # outside the MIRROR = yes branch, so every suspend drops it, a displacement's and a revolution's included
        mirror = suspend[suspend.index("always = $MIRROR$"):]
        mirror = mirror[:mirror.index("te_pa_ledger_firm = { VERB = 342 }")]
        self.assertNotIn("te_pa_gen_pu_clear", mirror)
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg
        for field in ("te_pa_pu_ig_*", "te_pa_cmx_a", "te_pa_cmx_sh_a", "te_pa_cmx_why_a"):
            with self.subTest(field=field):
                self.assertIn(field, cfg.MA_DERIVED_FIELDS)
                self.assertNotIn(field, cfg.MA_MIRROR_FIELDS)
        self.assertFalse([f for f in cfg.MA_MIRROR_FIELDS if f.startswith(("te_pa_pu_", "te_pa_cmx_"))])

    def test_an_organizations_row_and_page(self):
        org = text("common/scripted_effects/te_pa_org_effects.txt")
        copy = org[org.index("\nte_pa_org_row_copy = {"):]
        self.assertIn("te_pa_ties_rank = yes", copy[:copy.index("\n}")])
        # the hover's reason: 16 its own group, 8 the government's side, 1 the law's side, else earlier money
        loc = text("common/customizable_localization/te_pa_custom_loc.txt")
        for k in (1, 2, 3):
            why = loc[loc.index(f"\nte_pa_oties_why_{k} = {{"):]
            why = why[:why.index("\n}")]
            with self.subTest(place=k):
                for mark, key in ((16, "own"), (8, "gov"), (1, "law")):
                    self.assertIn(f"trigger = {{ var:te_pa_r_tie_w{k} ?= {mark} }}\n\t\tlocalization_key = "
                                  f"te_pa_oties_why_{key}", why)
                self.assertTrue(why.rstrip().endswith("localization_key = te_pa_oties_why_old\n\t}"), why[-80:])
        # the page: the no-money line only while there is none, then the firm's three lines with an organization's
        # hover
        gui = text("gui/te_pa_movement.gui")
        page = gui[gui.index("type te_pa_ma_page_ties = flowcontainer {"):]
        page = page[:page.index("\n\t}\n")]
        self.assertIn("visible = \"[EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_tie_n'), "
                      "'(CFixedPoint)0' )]\"\n\t\t\ttooltip = \"te_pa_oties_pat_tt\"", page)
        for k in (1, 2, 3):
            self.assertIn(f"'(CFixedPoint){k - 1}' )]\"\n\t\t\ttooltip = \"te_pa_oties_pat_{k}_tt\"\n\t\t\t"
                          f"text = \"te_pa_ties_pat_{k}\"", page)


class TeardownTest(unittest.TestCase):
    def test_the_rule_off_mid_campaign_leaves_no_campaign_behind(self):
        # B6: the campaign's records and the firms' wagers on it go with the election awaiting settlement
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        self.assertIn("te_pa_drop = { VAR = te_pa_elect_end }", teardown)
        self.assertIn("te_pa_gen_campaign_clear = yes", teardown)
        wager = teardown[teardown.index("limit = { var:te_pa_bet_form ?= 1 }"):]
        for var in ("te_pa_bet_ig", "te_pa_bet_form", "te_pa_bet_out", "te_pa_bet_until"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", wager[:wager.index("\n\t}")])


class VerbsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")

    def verbs(self, name: str) -> list[str]:
        return [k.removeprefix("te_pa_do_") for k, _ in walk(self.effects[name][1]) if k.startswith("te_pa_do_")]

    @staticmethod
    def goal_list(n: int) -> str:
        """te_pa_act's branch for goal n (the goal's list of verbs, written into its dispatch), comments out."""
        act = re.sub(r"#[^\n]*", "", block(TRUST_EFFECTS, "te_pa_act"))
        start = re.search(rf"\t(?:else_)?if = \{{\n\t\tlimit = \{{ var:te_pa_goal \?= {n} \}}", act).start()
        return act[start:act.index("\n\t}", start + 1)]

    def goal_verbs(self, n: int) -> list[str]:
        return re.findall(r"\bte_pa_do_(\w+) = ", self.goal_list(n))

    def test_a_friendly_law_list(self):
        # Task 5b's petition for the law (a declared move) before campaign money; the third pass's laws track: while
        # its law is not ripe, its campaign's money first (te_pa_do_law_campaign), the law at stake's after
        # (Speed's body written between Stall and the petition)
        self.assertEqual(self.goal_verbs(4), ["stall", "declare_law", "law_campaign", "campaign"])
        law = self.goal_list(4)
        self.assertLess(law.index("te_pa_do_stall"), law.index("add_law_progress = te_pa_speed_progress"))
        self.assertLess(law.index("add_law_progress = te_pa_speed_progress"), law.index("te_pa_do_declare_law"))

    def test_campaign_money_and_the_press_in_the_lists(self):
        self.assertEqual(self.goal_verbs(1)[-1], "campaign")
        for name, goal in (("te_pa_act_market", 2), ("te_pa_act_dominance", 5)):
            with self.subTest(list=name):
                verbs = self.goal_verbs(goal)
                self.assertIn("found_press", verbs)
                self.assertEqual(verbs[-1], "campaign")
                self.assertLess(verbs.index("capture_reg"), verbs.index("found_press"))

    def test_the_side_and_the_press_follow_the_goals_verb(self):
        law = re.sub(r"#[^\n]*", "", block(TRUST_EFFECTS, "te_pa_act"))
        self.assertLess(law.index("limit = { var:te_pa_goal ?= 4 }"), law.index("te_pa_do_back_side = yes"))
        # the turn's shared verbs after the goals' lists (which now hold their own Found a Press)
        tail = law[law.index("te_pa_note_short = { VERB = endow }"):]
        self.assertLess(tail.index("te_pa_do_endow = yes"), tail.index("te_pa_do_back_side = yes"))
        self.assertLess(tail.index("te_pa_do_back_side = yes"), tail.index("te_pa_do_found_press = yes"))
        turn = [k for k, _ in items(self.effects["te_pa_turn"][1])]
        # the politics turn's own steps, written into te_pa_turn
        self.assertLess(turn.index("te_pa_choose_goal"), turn.index("te_pa_stake_pick"))
        self.assertLess(turn.index("te_pa_stake_pick"), turn.index("te_pa_act"))

    def test_stall_is_widened_and_the_quarter_keeps_the_cartels(self):
        stall = block(POLITICS_TRIGGERS, "te_pa_can_stall")
        # its side (issue #2188): against the law, or against it because the law would outlaw its cartel
        self.assertIn("te_pa_gen_side_enacting < 0", stall)
        self.assertNotIn("te_pa_gen_stance_enacting", stall)
        self.assertIn("te_pa_law_setback_open = yes", stall)
        self.assertIn("te_pa_can_stall_cartel = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))
        self.assertNotIn("te_pa_can_stall = {", text("common/scripted_triggers/te_pa_trust_triggers.txt"))
        # one setback and one progress a year a law from all firms together
        self.assertIn("te_pa_stall_law_month", block(TRUST_EFFECTS, "te_pa_do_stall"))
        self.assertIn("te_pa_speed_law_month", block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        self.assertIn("te_pa_law_progress_open = yes", block(POLITICS_TRIGGERS, "te_pa_can_speed"))

    def test_speed_adds_a_tenth_of_the_checkpoint(self):
        self.assertIn("add_law_progress = te_pa_speed_progress", block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        self.assertEqual(parse(POLITICS_VALUES)["te_pa_speed_progress"][1], "0.1")


class PressTest(unittest.TestCase):
    def test_the_presses_terms_sit_in_the_hook_beside_the_inquiry(self):
        hook = block("common/script_values/te_pa_trust_values.txt", "te_pa_expose_hook_value")
        for term in ("te_pa_inquiry_term", "te_pa_press_own_term", "te_pa_press_rival_term"):
            self.assertIn(f"add = {term}", hook)
        # the rolled firm is saved for the rival term wherever a roll is made
        self.assertIn("save_scope_as = te_pa_expose_firm", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn"))
        self.assertIn("save_scope_as = te_pa_expose_firm",
                      block("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_sa_audit"))

    def test_an_exposure_discredits_the_press_and_costs_it_half_the_standing(self):
        self.assertIn("te_pa_press_discredit_apply = yes", block(TRUST_EFFECTS, "te_pa_exposure_costs"))
        self.assertIn("te_pa_press_discredit_apply = yes", block(POLITICS_EFFECTS, "te_pa_expose_cm"))
        self.assertIn("multiply = te_pa_press_stand_factor",
                      block("common/script_values/te_pa_trust_values.txt", "te_pa_stand_after_exposure"))
        values = parse(POLITICS_VALUES)
        self.assertEqual(values["te_pa_press_discredit"][1], "30")
        # second pass § 6.3: a press no longer grows by itself; its points are bought (te_pa_strength_effects.txt)
        self.assertNotIn("te_pa_press_growth_year", values)

    def test_the_press_applies_no_modifier(self):
        for rel in (POLITICS_EFFECTS,):
            self.assertNotIn("add_modifier", text(rel).replace("te_pa_gen_patronage", ""))


class LawTooltipTest(unittest.TestCase):
    """The law tooltip's firms (private_actors.md § Politics at Home, "The law tooltip"; the GUI block's own tests are
    test_law_effects_gui.FirmsBlockTest): every covered law reachable through the hovered law's ladder, each rung
    reading its own law's stance, every reader behind the scope-type guard, a law with no terms shown nothing, the
    counts read as the Politics section reads them, the names by Market Power, the first level's gate on the stored
    sides, the sides' counts written as they open, and the law_tooltip self-check (each read paired with the
    Politics section's figure, every variable removed) with its row."""

    VALUES = "common/script_values/te_pa_gen_values.txt"
    EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"

    @classmethod
    def setUpClass(cls):
        cls.values = text(cls.VALUES)
        cls.effects = text(cls.EFFECTS)

    def ladder(self, body):
        return re.findall(r"limit = \{ scope:te_pa_tip_law\.type = law_type:(\w+) \}", body)

    def rungs(self, rel, name):
        """A reader's outer limit (its guard) and its rungs in order, (law, rung body) each, from the parse."""
        outer = [v for k, v in items(parse(rel)[name][1]) if k == "if"]
        self.assertEqual(len(outer), 1, name)
        guard, rungs = None, []
        for key, value in items(outer[0]):
            if key == "limit":
                guard = list(items(value))
            elif key in ("if", "else_if"):
                limit = [v for k, v in items(value) if k == "limit"][0]
                rungs.append((dict(items(limit))["scope:te_pa_tip_law.type"].removeprefix("law_type:"), value))
            else:
                self.fail(f"{name}: {key} beside its rungs")
        return guard, rungs

    def test_every_covered_law_is_reachable_and_numbered_as_the_enacting_one(self):
        laws = plan().laws
        index = block(self.VALUES, "te_pa_gen_tip_law_index")
        enacting = block(self.VALUES, "te_pa_gen_enacting_law_index")
        self.assertIn("exists = scope:te_pa_tip_law", index)
        for law in laws:
            with self.subTest(law=law.key):
                self.assertIn(f"scope:te_pa_tip_law.type = law_type:{law.key} }} value = {law.index} }}", index)
                self.assertIn(f"is_enacting_law = law_type:{law.key} }} value = {law.index} }}", enacting)
        signed = [law.key for law in laws if law.row.terms]
        self.assertGreater(len(signed), 40)
        for name in ("te_pa_gen_tip_shown", "te_pa_gen_tip_n_for", "te_pa_gen_tip_n_against"):
            with self.subTest(value=name):
                self.assertEqual(self.ladder(block(self.VALUES, name)), signed)
        for side in ("for", "against"):
            with self.subTest(effect=side):
                self.assertEqual(self.ladder(block(self.EFFECTS, f"te_pa_gen_tip_names_{side}")), signed)

    def test_each_rung_reads_the_stance_of_its_own_law(self):
        """A rung's limit names a law and its body reads that law's stance and no other's: a ladder shifted by one
        would show every law's firms as the next law's."""
        signed = [law.key for law in plan().laws if law.row.terms]
        readers = [(self.VALUES, "te_pa_gen_tip_shown"), (self.VALUES, "te_pa_gen_tip_n_for"),
                   (self.VALUES, "te_pa_gen_tip_n_against"), (self.EFFECTS, "te_pa_gen_tip_names_for"),
                   (self.EFFECTS, "te_pa_gen_tip_names_against")]
        for rel, name in readers:
            _guard, rungs = self.rungs(rel, name)
            with self.subTest(reader=name):
                self.assertEqual([law for law, _ in rungs], signed)
            for law, body in rungs:
                with self.subTest(reader=name, law=law):
                    # its stance, or its side where the law could outlaw a cartel (issue #2188), of its own law
                    reads = {re.sub(r"^te_pa_gen_(stance|side)_", "", k) for k, _ in walk(body)
                             if re.match(r"te_pa_gen_(stance|side)_", k)}
                    self.assertEqual(reads, {law})
        index = {law.key: law.index for law in plan().laws}
        _guard, rungs = self.rungs(self.VALUES, "te_pa_gen_tip_law_index")
        self.assertEqual([law for law, _ in rungs], [law.key for law in plan().laws])
        for law, body in rungs:
            with self.subTest(index=law):
                self.assertEqual(dict(items(body))["value"], str(index[law]))

    def test_a_scope_of_the_wrong_type_stops_at_the_guard(self):
        """Every reader's outer limit asks first that the scope exists and then that its type link resolves, the link
        every rung reads, so a scope that is not a law logs at most once an evaluation, not once a rung."""
        readers = [(self.VALUES, n) for n in ("te_pa_gen_tip_law_index", "te_pa_gen_tip_shown", "te_pa_gen_tip_n_for",
                                              "te_pa_gen_tip_n_against")]
        readers += [(self.EFFECTS, f"te_pa_gen_tip_names_{side}") for side in ("for", "against")]
        for rel, name in readers:
            with self.subTest(reader=name):
                guard, rungs = self.rungs(rel, name)
                self.assertEqual(guard, [("exists", "scope:te_pa_tip_law"), ("exists", "scope:te_pa_tip_law.type")])
                self.assertTrue(rungs)
        # no read of the hovered law anywhere but inside a guarded reader
        for rel in (self.VALUES, self.EFFECTS):
            for top, (_op, value) in parse(rel).items():
                if "scope:te_pa_tip_law" in str(value):
                    with self.subTest(top=top):
                        self.assertIn((rel, top), readers)
        playtest = text(PLAYTEST)
        item = playtest[playtest.index("273. **"):playtest.index("274. **")]
        self.assertIn("exists = scope:te_pa_tip_law.type", item)
        self.assertIn("error.log", item)

    def test_a_law_with_no_terms_shows_nothing(self):
        unsigned = [law.key for law in plan().laws if not law.row.terms]
        self.assertTrue(unsigned)
        shown = block(self.VALUES, "te_pa_gen_tip_shown")
        for key in unsigned:
            self.assertNotIn(f"law_type:{key} }}", shown)

    def test_the_counts_read_each_stance_as_the_politics_section_does(self):
        for side, test in (("for", "> 0"), ("against", "< 0")):
            body = block(self.VALUES, f"te_pa_gen_tip_n_{side}")
            for law in plan().laws:
                if law.row.terms:
                    with self.subTest(side=side, law=law.key):
                        read = (f"te_pa_gen_side_{law.key}" if gen.cfg.cartel_threat_kinds(law.key)
                                else f"te_pa_gen_stance_{law.key}")
                        self.assertIn(f"every_company = {{ limit = {{ has_variable = te_pa_init "
                                      f"{read} {test} }} add = 1 }}", body)
            # the Politics section's count, which the law_tooltip self-check compares with (the side: issue #2188)
            self.assertIn(f"te_pa_gen_side_enacting {test}", block(POLITICS_VALUES, f"te_pa_side_count_{side}"))
        shown = block(self.VALUES, "te_pa_gen_tip_shown")
        # a law outside the cartel tables reads its stance (Laissez-Faire, which forbids monopolies, reads a side since
        # the second review of #2188; the side's own reads are test_pa_cartel_side.py's)
        self.assertIn("any_company = { has_variable = te_pa_init te_pa_gen_stance_law_interventionism != 0 }", shown)
        self.assertIn("any_company = { has_variable = te_pa_init te_pa_gen_side_law_laissez_faire != 0 }", shown)

    def test_the_names_are_the_most_market_power_a_side(self):
        for side, test in (("for", "> 0"), ("against", "< 0")):
            body = block(self.EFFECTS, f"te_pa_gen_tip_names_{side}")
            with self.subTest(side=side):
                self.assertEqual(body.count("ordered_company = {"), len(self.ladder(body)))
                self.assertEqual(body.count("order_by = te_pa_v_power"), len(self.ladder(body)))
                # how many and which line are the caller's: the law tooltip's names and the Enact button's leading
                # firm (play-test notes U6) walk the same ladder
                self.assertEqual(body.count("max = $MAX$"), len(self.ladder(body)))
                self.assertEqual(body.count("custom_tooltip_no_bullet = $LINE$"), len(self.ladder(body)))
                self.assertIn(f"te_pa_gen_stance_law_interventionism {test} }}", body)
                self.assertIn(f"te_pa_gen_side_law_laissez_faire {test} }}", body)
                self.assertNotIn("set_variable", body)
        self.assertEqual(gen.cfg.LAW_TIP_NAMED, 3)

    def test_the_scripted_guis_only_print(self):
        """The law tooltip's names (LAW_TIP_NAMED of them, te_pa_lawtip_name) and the Enact button's leading firm
        (one, te_pa_lawtip_lead; play-test notes U6) are the one walk, called with its count and its line."""
        sguis = text("common/scripted_guis/te_pa_sguis.txt")
        for side in ("for", "against"):
            for name, count, line in ((f"te_pa_lawtip_{side}_sgui", gen.cfg.LAW_TIP_NAMED, "te_pa_lawtip_name"),
                                      (f"te_pa_lawtip_lead_{side}_sgui", 1, "te_pa_lawtip_lead")):
                body = block("common/scripted_guis/te_pa_sguis.txt", name)
                with self.subTest(sgui=name):
                    self.assertIn("saved_scopes = { te_pa_tip_law }", body)
                    self.assertIn("is_valid = { always = no }", body)
                    self.assertIn("ai_is_valid = { always = no }", body)
                    self.assertIn(f"effect = {{ te_pa_gen_tip_names_{side} = {{ MAX = {count} LINE = {line} }} }}", body)
            with self.subTest(callers=side):
                self.assertEqual(callers(f"te_pa_gen_tip_names_{side}"),
                                 {f"te_pa_lawtip_{side}_sgui", f"te_pa_lawtip_lead_{side}_sgui"})
        self.assertIn("ExecuteTooltip", sguis)

    def test_the_first_levels_gate_reads_the_open_sides(self):
        gate = block(POLITICS_VALUES, "te_pa_tip_sides_shown")
        for needle in ("has_variable = te_pa_side_law", "te_pa_side_law_enacting = yes", "te_pa_pol_n_for > 0",
                       "te_pa_pol_n_against > 0", "te_pa_pol_for > 0", "te_pa_pol_against > 0"):
            self.assertIn(needle, gate)
        self.assertIn("te_pa_tip_power_points = { value = te_pa_v_power multiply = 100 }", text(POLITICS_VALUES))

    def test_the_sides_open_with_their_counts(self):
        """The counts the first level's gate reads are written the day the sides open, not only at the first spend
        or the quarter (an enactment opened at a firm's turn read 0 firms until then)."""
        check = parse(POLITICS_EFFECTS)["te_pa_sides_check"][1]
        opener = [v for k, v in items(check) if k == "if" and ("te_pa_sides_settle", "yes") not in list(items(v))][0]
        body = list(items(opener))
        self.assertIn(("te_pa_sides_top", "yes"), body)
        keys = [k for k, _ in body]
        self.assertLess([i for i, (k, v) in enumerate(body) if k == "set_variable"][0], keys.index("te_pa_sides_top"))
        top = block(POLITICS_EFFECTS, "te_pa_sides_top")
        self.assertIn("set_variable = { name = te_pa_side_n_for value = te_pa_side_count_for }", top)
        self.assertIn("set_variable = { name = te_pa_side_n_against value = te_pa_side_count_against }", top)

    def test_the_self_check(self):
        debug = text("common/scripted_effects/te_pa_debug_effects.txt")
        body = block("common/scripted_effects/te_pa_debug_effects.txt", "te_pa_debug_lawtip_read")
        self.assertIn("te_pa_debug_lawtip_read = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
        self.assertIn("NOT = { has_global_variable = te_pa_sc_lawtip_done }", body)
        self.assertIn("set_global_variable = { name = te_pa_sc_lawtip_done value = 1 }", body)
        # the degenerate case left out: a law no firm stands on
        self.assertIn("te_pa_gen_side_enacting != 0", body)
        saved = body.index("currently_enacting_law = { save_scope_as = te_pa_tip_law }")
        cleared = body.index("clear_saved_scope = te_pa_tip_law")
        for read in ("te_pa_gen_tip_law_index", "te_pa_gen_tip_n_for", "te_pa_gen_tip_n_against",
                     "te_pa_gen_tip_shown", "te_pa_side_count_for", "te_pa_side_count_against"):
            with self.subTest(read=read):
                self.assertTrue(saved < body.index(read) < cleared)
        for verdict in ("OK", "BROKEN"):
            self.assertIn(f"TE_SELF_CHECK {verdict} law_tooltip", debug)
        # what each staged variable holds, each tooltip read paired with the Politics section's own figure
        outer = dict(items(parse("common/scripted_effects/te_pa_debug_effects.txt")["te_pa_debug_lawtip_read"][1]))["if"]
        steps = list(items(outer))
        staged = {dict(items(v))["name"]: dict(items(v))["value"] for k, v in steps if k == "set_variable"}
        self.assertEqual(staged, {
            "te_pa_sc_lt_n": "te_pa_gen_tip_law_index", "te_pa_sc_lt_want": "te_pa_gen_enacting_law_index",
            "te_pa_sc_lt_for": "te_pa_gen_tip_n_for", "te_pa_sc_lt_for_want": "te_pa_side_count_for",
            "te_pa_sc_lt_against": "te_pa_gen_tip_n_against", "te_pa_sc_lt_against_want": "te_pa_side_count_against",
            "te_pa_sc_lt_shown": "te_pa_gen_tip_shown"})
        verdict = [v for k, v in steps if k == "if"]
        self.assertEqual(len(verdict), 1)
        ok = list(items(dict(items(verdict[0]))["limit"]))
        tests = {(k, v) for k, v in ok}
        for got, want in (("n", "want"), ("for", "for_want"), ("against", "against_want")):
            with self.subTest(pair=got):
                # equal, in both directions (a script value comparison has no ==)
                self.assertTrue(any(k == f"var:te_pa_sc_lt_{got}" and v == f"var:te_pa_sc_lt_{want}" for k, v in tests))
        raw = block("common/scripted_effects/te_pa_debug_effects.txt", "te_pa_debug_lawtip_read")
        for got, want in (("n", "want"), ("for", "for_want"), ("against", "against_want")):
            self.assertIn(f"var:te_pa_sc_lt_{got} >= var:te_pa_sc_lt_{want}", raw)
            self.assertIn(f"var:te_pa_sc_lt_{got} <= var:te_pa_sc_lt_{want}", raw)
        self.assertIn("var:te_pa_sc_lt_n > 0", raw)
        self.assertIn("var:te_pa_sc_lt_shown >= 1", raw)
        # every staged variable removed, after both verdicts' lines; each printed by both
        keys = [k for k, _ in steps]
        removed = [v for k, v in steps if k == "remove_variable"]
        self.assertEqual(sorted(removed), sorted(staged))
        self.assertTrue(all(i > keys.index("else") for i, k in enumerate(keys) if k == "remove_variable"))
        self.assertLess(keys.index("clear_saved_scope"), keys.index("if"))
        for line in (l for l in raw.splitlines() if "TE_SELF_CHECK" in l):
            for name in staged:
                with self.subTest(printed=name, line=line[:40]):
                    self.assertIn(f"THIS.Var('{name}').GetValue", line)
        self.assertIn("FIRMS_ANY_LAW = False", body[body.index("TE_SELF_CHECK BROKEN"):])
        playtest = text(PLAYTEST)
        row = next(line for line in playtest.splitlines() if line.startswith("| `law_tooltip`"))
        self.assertIn("FIRMS_ANY_LAW", row)

    def test_the_play_test_items(self):
        playtest = text(PLAYTEST)
        section = playtest[playtest.index("### The firms in the law tooltip"):]
        for n in (273, 274, 275, 276):
            with self.subTest(item=n):
                self.assertRegex(section, rf"(?m)^{n}\. \*\*")
        self.assertIn("FIRMS_ANY_LAW", section)


class LedgerAndChecksTest(unittest.TestCase):
    def test_task_5s_codes_sit_in_its_block(self):
        # Task 5a's 40-49 and Task 5b's 50-59
        # (but the campaign's movement lines, te_pa_camp_mv_lines 183-184, which the campaign spend writes)
        verbs = {int(v) for v in re.findall(r"(?<!te_pa_camp_mv_lines = \{ )\bVERB = (\d+)", text(POLITICS_EFFECTS))}
        self.assertTrue(verbs)
        self.assertLessEqual(verbs, set(range(40, 60)))
        # the OPEN argument carries 43 and 44 to te_pa_cm_line's VERB
        self.assertIn("OPEN = 43", text(POLITICS_EFFECTS))
        self.assertIn("OPEN = 44", text(POLITICS_EFFECTS))
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        for code in range(40, 50):
            self.assertIn(f"var:te_pa_l_verb ?= {code} }}", custom)

    def test_the_self_checks_have_their_rows(self):
        playtest = text(PLAYTEST)
        # (the reads sit in the month, te_pa_monthly, and the spend, te_pa_politics_effects.txt)
        debug = (text("common/scripted_effects/te_pa_debug_effects.txt") + text(POLITICS_EFFECTS)
                 + text("common/scripted_effects/te_pa_core_effects.txt"))
        for name in ("law_progress", "momentum_from_pulse"):
            with self.subTest(check=name):
                self.assertIn(f"| `{name}`", playtest)
                self.assertIn(f"TE_SELF_CHECK OK {name}", debug)
                self.assertIn(f"TE_SELF_CHECK BROKEN {name}", debug)


if __name__ == "__main__":
    unittest.main()
