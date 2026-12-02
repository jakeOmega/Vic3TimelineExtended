"""Private Actors, pa7: a firm's campaign money split between the side its law asks for and its executive's own group,
and the Politics section's hover that says who gives each group its patronage and why
(docs/systems/mod_systems/private_actors.md § Politics at Home).

The owner, 2026-12-02: "I think splitting it makes sense, with maybe more going to the law IG when their goal is the
law one? I.e. if they are pursuing dominance or whatever, more goes to whomever their executive favors." The
coordinator's figures: three quarters to the one that fits the goal, a quarter to the other; one group for both, or
none on one side, all of it to the one there is; a split of what the spend buys, never more.

What is pinned here:

- the split's arithmetic, as a Python model (split()) held to the script's named values and its branches: the law's
  side takes te_pa_cm_split_fit while the goal is A Friendly Law (code 4, the one goal te_pa_cm_goal_fits_law
  counts) and the rest otherwise; the parts always add up to the whole spend;
- the pick: the second part is its executive's own group (or that group's party), taken only where the first pick is
  the side its law asks for and dropped where the two are one; the government's side and a movement take it all;
- the spend: both parts go through one dispatcher (te_pa_gen_pat_part, te_pa_gen_cmp_add on the part's scope), each
  the part's share of the units, pounds and momentum; the open units are what the firm's own record by group counts
  (te_pa_pu_<group>), so a group's total is its firms' records plus the money no record names;
- the patronage modifier keeps its one refresh site and a group's total its one writer;
- the ledger's lines 43 and 44 name the second group on the same line, and a line is rewritten only for the same pair;
- the Politics row's hover: its three largest patrons, each with its share and the reason in the game's terms, the
  other firms' share and what no record names; every key the hover reaches exists and the three places match.

Run: .venv/bin/python -m pytest test_pa_patronage_split.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
GEN_CUSTOM_LOC = "common/customizable_localization/te_pa_gen_custom_loc.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"

LAW_GOAL = 4  # A Friendly Law (te_pa_goal_4)


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def loc() -> dict:
    out = {}
    for line in text(LOC).splitlines():
        m = re.match(r'\s+([\w.]+):\d* "(.*)"\s*(#.*)?$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def number(rel: str, name: str) -> float:
    m = re.search(rf"^{name} = ([\d.]+)\s*$", text(rel), re.M)
    assert m, name
    return float(m.group(1))


FIT = None


def split(goal: int, law_group, exec_group) -> dict:
    """The split as the script makes it: group -> share of the spend (te_pa_cm_pick, te_pa_cm_share_a_value)."""
    fit = FIT if FIT is not None else number(POLITICS_VALUES, "te_pa_cm_split_fit")
    if law_group is None:
        return {exec_group: 1.0} if exec_group is not None else {}
    if exec_group is None or exec_group == law_group:
        return {law_group: 1.0}
    a = fit if goal == LAW_GOAL else 1 - fit
    return {law_group: a, exec_group: 1 - a}


class SplitModelTest(unittest.TestCase):
    """The coordinator's cases of 2026-12-02, on the script's own figure."""

    def setUp(self):
        global FIT
        FIT = number(POLITICS_VALUES, "te_pa_cm_split_fit")

    def test_the_figure_is_three_quarters(self):
        self.assertEqual(FIT, 0.75)

    def test_a_law_goal_gives_the_laws_side_three_quarters(self):
        self.assertEqual(split(LAW_GOAL, "ig_landowners", "ig_industrialists"),
                         {"ig_landowners": 0.75, "ig_industrialists": 0.25})

    def test_any_other_goal_gives_its_executives_group_three_quarters(self):
        for goal in (1, 2, 3, 5, 6, 7, 8):
            with self.subTest(goal=goal):
                self.assertEqual(split(goal, "ig_landowners", "ig_industrialists"),
                                 {"ig_landowners": 0.25, "ig_industrialists": 0.75})

    def test_one_group_for_both_takes_it_all(self):
        for goal in range(1, 9):
            self.assertEqual(split(goal, "ig_industrialists", "ig_industrialists"), {"ig_industrialists": 1.0})

    def test_no_side_for_its_law_leaves_it_all_to_its_executives_group(self):
        self.assertEqual(split(LAW_GOAL, None, "ig_industrialists"), {"ig_industrialists": 1.0})
        self.assertEqual(split(5, None, "ig_industrialists"), {"ig_industrialists": 1.0})

    def test_no_executives_group_leaves_it_all_to_the_laws_side(self):
        self.assertEqual(split(5, "ig_landowners", None), {"ig_landowners": 1.0})

    def test_the_parts_are_the_whole_spend_never_more(self):
        for goal in range(1, 9):
            for law, ex in (("a", "b"), ("a", "a"), (None, "b"), ("a", None)):
                with self.subTest(goal=goal, law=law, ex=ex):
                    self.assertAlmostEqual(sum(split(goal, law, ex).values()), 1.0)

    def test_the_owners_kind_of_firm_mostly_strengthens_its_executives_group(self):
        # The owner's expectation: an industrialist-run firm pursuing Dominance mostly strengthens the Industrialists.
        parts = split(5, "ig_landowners", "ig_industrialists")
        self.assertGreater(parts["ig_industrialists"], parts["ig_landowners"])


class SplitScriptTest(unittest.TestCase):
    """The script's branches are the model's."""

    def test_the_first_picks_share_is_the_models(self):
        share = block(POLITICS_VALUES, "te_pa_cm_share_a_value")
        self.assertTrue(share.lstrip("\n").startswith("te_pa_cm_share_a_value = {\n\tvalue = 1\n"))
        # with a second part: the rest by default, the fit under a law goal
        self.assertIn("exists = scope:te_pa_cm_ig2", share)
        self.assertIn("exists = scope:te_pa_cm_party2", share)
        self.assertLess(share.index("subtract = te_pa_cm_split_fit"), share.index("te_pa_cm_goal_fits_law > 0"))
        self.assertIn("value = te_pa_cm_split_fit", share)
        goal = block(POLITICS_VALUES, "te_pa_cm_goal_fits_law")
        self.assertIn(f"var:te_pa_goal ?= {LAW_GOAL}", goal)
        self.assertEqual(len(re.findall(r"var:te_pa_goal \?=", goal)), 1, "A Friendly Law is the one goal counted")
        self.assertIn("subtract = te_pa_cm_sh_a_value", block(POLITICS_VALUES, "te_pa_cm_sh_b_value"))

    def test_the_second_part_is_its_executives_and_only_beside_the_laws_side(self):
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        for scope in ("te_pa_cm_party2", "te_pa_cm_lead2", "te_pa_cm_ig2"):
            self.assertIn(f"clear_saved_scope = {scope}", pick)
        # patronage: the second part is read inside the law pick's branch and dropped where the two are one
        branch = pick[pick.index("# pa7: the split's other part, its executive's own group, where"):]
        self.assertTrue(branch.split("\n", 2)[1].strip().startswith("if = {"))
        self.assertIn("limit = { exists = scope:te_pa_cm_ig }", branch[:400])
        self.assertIn("executive ?= { interest_group ?= { save_scope_as = te_pa_cm_ig2 } }", branch)
        self.assertIn("limit = { scope:te_pa_cm_ig2 ?= { this = scope:te_pa_cm_ig } }", branch)
        # the campaign: the same for parties
        self.assertIn("executive ?= { interest_group ?= { party ?= { save_scope_as = te_pa_cm_party2 } } }", pick)
        self.assertIn("limit = { scope:te_pa_cm_party2 ?= { this = scope:te_pa_cm_party } }", pick)
        # the government's side is all of it: its pick never reads a second part
        gov = block(POLITICS_EFFECTS, "te_pa_cm_pick_gov")
        self.assertNotIn("_ig2", gov)
        self.assertNotIn("party2", gov)
        self.assertTrue(pick.rstrip().endswith("set_variable = { name = te_pa_cm_sh value = te_pa_cm_share_a_value }"))

    def test_the_reasons_are_the_hovers(self):
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        for why in (1, 5, 6):
            self.assertIn(f"set_variable = {{ name = te_pa_cm_why value = {why} }}", pick)
        self.assertIn("set_variable = { name = te_pa_cm_why value = te_pa_cm_why_exec_value }", pick)
        exec_value = block(POLITICS_VALUES, "te_pa_cm_why_exec_value")
        self.assertIn("value = 4", exec_value)
        self.assertIn("value = 3", exec_value)
        custom = text(CUSTOM_LOC)
        for k in (1, 2, 3):
            why = custom[custom.index(f"te_pa_pv_why_{k} = {{"):]
            why = why[:why.index("\n}\n")]
            for code, key in ((1, f"te_pa_pv_why_{k}_law"), (2, f"te_pa_pv_why_{k}_exec"), (3, "te_pa_pv_why_nolaw"),
                              (4, "te_pa_pv_why_nostake"), (5, "te_pa_pv_why_gov"), (6, f"te_pa_pv_why_{k}_both")):
                with self.subTest(k=k, code=code):
                    self.assertIn(f"trigger = {{ var:te_pa_pv_r{k} ?= {code} }}\n\t\tlocalization_key = {key}", why)
            self.assertTrue(why.rstrip().endswith("localization_key = te_pa_pv_why_old\n\t}"))


class SpendTest(unittest.TestCase):
    """Each part is its share of the spend, through one dispatcher a kind."""

    def test_each_part_is_its_share(self):
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertIn("add_momentum = te_pa_cm_mom_a_value", spend)
        self.assertIn("add_momentum = te_pa_cm_mom_b_value", spend)
        self.assertIn("te_pa_cm_cmp_part = { WHO = te_pa_cm_bet_ig SH = te_pa_cm_sh_a_value }", spend)
        self.assertIn("te_pa_cm_cmp_part = { WHO = te_pa_cm_lead2 SH = te_pa_cm_sh_b_value }", spend)
        self.assertIn("te_pa_cm_pat_part = { WHO = te_pa_cm_ig SH = te_pa_cm_sh_a_value }", spend)
        self.assertIn("te_pa_cm_pat_part = { WHO = te_pa_cm_ig2 SH = te_pa_cm_sh_b_value }", spend)
        self.assertNotIn("te_pa_gen_pat_add", spend)
        # the momentum's cap is the whole spend's (te_pa_cm_momentum_value), split after
        a, b = block(POLITICS_VALUES, "te_pa_cm_mom_a_value"), block(POLITICS_VALUES, "te_pa_cm_mom_b_value")
        self.assertIn("value = te_pa_cm_momentum_value", a)
        self.assertIn("multiply = scope:te_pa_stake_firm.var:te_pa_cm_sh", a)
        self.assertIn("subtract = scope:te_pa_stake_firm.var:te_pa_cm_sh\n\t\tmultiply = te_pa_cm_momentum_value", b)
        for part in ("paid", "mom", "units", "open_units", "secret_units"):
            with self.subTest(part=part):
                self.assertIn("multiply = te_pa_v_cm_part", block(POLITICS_VALUES, f"te_pa_cm_part_{part}_value"))
        units = block(POLITICS_VALUES, "te_pa_cm_units_value")
        self.assertIn("value = te_pa_cm_open_units_value", units)
        self.assertIn("add = te_pa_cm_secret_units_value", units)

    def test_a_part_is_staged_and_cleared(self):
        for name in ("te_pa_cm_pat_part", "te_pa_cm_cmp_part"):
            body = block(POLITICS_EFFECTS, name)
            with self.subTest(effect=name):
                self.assertIn("set_variable = { name = te_pa_cm_part value = $SH$ }", body)
                self.assertIn("remove_variable = te_pa_cm_part\n", body + "\n")
                self.assertIn("scope:$WHO$ ?= { save_scope_as = te_pa_cm_part_ig }", body)
        part = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        self.assertIn("te_pa_pat_add_one = { IG = $IG$ }", part)
        self.assertIn("te_pa_pu_add_one = { IG = $IG$ }", part)
        # the firm's own record counts its open money alone: no figure that names a firm counts secret money (§ 4.6)
        self.assertIn("te_pa_cm_part_open_units_value", block(POLITICS_EFFECTS, "te_pa_pu_add_one"))

    def test_the_generated_dispatchers_name_every_group(self):
        generated = text(gen.EFFECTS_OUT)
        igs = list(gen.build_plan(gen.load_state()).igs)
        for name, helper, scope in (("te_pa_gen_pat_part", "te_pa_pat_part_one", "te_pa_cm_part_ig"),
                                    ("te_pa_gen_cmp_add", "te_pa_cmp_add_one", "te_pa_cm_part_ig"),
                                    ("te_pa_gen_pu_quarter", "te_pa_pu_quarter_one", None),
                                    ("te_pa_gen_pu_clear", "te_pa_pu_clear_one", None)):
            body = block(gen.EFFECTS_OUT, name)
            with self.subTest(effect=name):
                self.assertEqual(set(re.findall(rf"{helper} = {{ IG = (\w+)", body)), set(igs))
                if scope:
                    self.assertIn(f"scope:{scope} ?= {{ is_interest_group_type", body)
        self.assertNotIn("\nte_pa_gen_cms_add = {", generated)
        # the protector's campaign money abroad keeps the one-group adder
        self.assertIn("\nte_pa_gen_pat_add = {", generated)

    def test_a_groups_total_keeps_one_writer_and_one_refresh_site(self):
        callers = [m.start() for m in re.finditer(r"te_pa_pat_add_one = \{ IG", text(POLITICS_EFFECTS))]
        self.assertEqual(len(callers), 1, "te_pa_pat_part_one is the one hand-written caller")
        generated = text(gen.EFFECTS_OUT)
        self.assertEqual(generated.count("add_modifier = { name = te_pa_patronage_"),
                         len(gen.build_plan(gen.load_state()).igs))
        self.assertIn("te_pa_gen_patronage_quarter = yes", block(POLITICS_EFFECTS, "te_pa_politics_quarter"))

    def test_the_records_fade_with_the_totals_and_go_with_the_firm(self):
        # faded at the country's quarter beside the totals, before the Politics rows are rebuilt
        quarter = block(POLITICS_EFFECTS, "te_pa_politics_quarter")
        self.assertLess(quarter.index("te_pa_gen_patronage_quarter = yes"),
                        quarter.index("every_company = { te_pa_gen_pu_quarter = yes }"))
        self.assertLess(quarter.index("every_company = { te_pa_gen_pu_quarter = yes }"),
                        quarter.index("te_pa_pol_refresh = yes"))
        self.assertNotIn("te_pa_gen_pu_quarter", block(POLITICS_EFFECTS, "te_pa_politics_firm_quarter"))
        fade = block(POLITICS_EFFECTS, "te_pa_pu_quarter_one")
        self.assertIn("multiply = te_pa_pat_keep", fade)
        self.assertIn("te_pa_pat_floor", fade)
        self.assertIn("multiply = te_pa_pat_keep", block(POLITICS_EFFECTS, "te_pa_pat_quarter_one"))
        clear = block(POLITICS_EFFECTS, "te_pa_politics_clear")
        self.assertIn("te_pa_gen_pu_clear = yes", clear)
        written = set(re.findall(r"set_variable = \{ name = (te_pa_cmx_\w+|te_pa_cm_sh2?|te_pa_cm_why|te_pa_cm_n2) ",
                                 text(POLITICS_EFFECTS)))
        self.assertTrue(written)
        for var in written:
            with self.subTest(var=var):
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)

    def test_the_records_share_the_totals_decay(self):
        """A model of four quarters: a group's total and its firms' records fade alike, so the shares hold."""
        keep = number(POLITICS_VALUES, "te_pa_pat_keep")
        fit = number(POLITICS_VALUES, "te_pa_cm_split_fit")
        total, records = 0.0, {"A": 0.0, "B": 0.0}
        for units, firm in ((4.0, "A"), (2.0, "B")):
            part = units * (1 - fit)  # each is a Dominance firm's quarter to this group
            total += part
            records[firm] += part
        for _ in range(4):
            total *= keep
            records = {k: v * keep for k, v in records.items()}
        self.assertAlmostEqual(sum(records.values()) / total, 1.0)
        self.assertAlmostEqual(records["A"] / total, 2 / 3)

    def test_the_momentum_self_check_reads_the_first_parts_amount(self):
        arm = block(DEBUG_EFFECTS, "te_pa_debug_momentum_arm")
        self.assertIn("te_pa_cm_mom_a_value >= te_pa_sc_mom_min", arm)
        self.assertIn("name = te_pa_sc_mom_want value = te_pa_cm_mom_a_value", arm)


class LedgerTest(unittest.TestCase):
    """One line a spend names both groups; a line is rewritten only for the same pair."""

    def test_the_line_names_the_second_group(self):
        lines = block(POLITICS_EFFECTS, "te_pa_cm_lines")
        self.assertIn("scope:$TWO$ ?= { save_scope_value_as = { name = te_pa_cm_n2s value = te_pa_gen_ig_n } }", lines)
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertIn("te_pa_cm_lines = { OPEN = 43 TWO = te_pa_cm_lead2 }", spend)
        self.assertIn("te_pa_cm_lines = { OPEN = 44 TWO = te_pa_cm_ig2 }", spend)
        line = block(POLITICS_EFFECTS, "te_pa_cm_line")
        for var in ("te_pa_l_ig2", "te_pa_l_sh", "te_pa_l_sh2"):
            self.assertIn(f"set_variable = {{ name = {var} value = scope:te_pa_cm_line_firm.var:", line)
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", line)
        prev = block(POLITICS_EFFECTS, "te_pa_cm_line_prev")
        for needed in ("var:te_pa_l_verb ?= $VERB$", "var:te_pa_l_known ?= $KNOWN$", "NOT = { has_variable = te_pa_l_akind }",
                       "var:te_pa_l_actor ?= scope:te_pa_l_actor", "var:te_pa_l_target ?= scope:te_pa_l_target",
                       "order_by = te_pa_ledger_recency_order"):
            self.assertIn(needed, prev)
        # the akind test comes before the actor comparison, so no movement is compared with a company
        self.assertLess(prev.index("te_pa_l_akind"), prev.index("var:te_pa_l_actor ?="))

    def test_the_lines_text(self):
        keys = loc()
        for verb in (43, 44):
            with self.subTest(verb=verb):
                self.assertTrue(keys[f"te_pa_ledger_verb_{verb}"].endswith("[ScriptContainer.GetCustom('te_pa_ledger_split')]"))
                split_text = keys[f"te_pa_ledger_split_{verb}"]
                self.assertIn("GetCustom('te_pa_ledger_ig2')", split_text)
                self.assertIn("GetVariableValue('te_pa_l_sh')|%0", split_text)
                self.assertIn("GetVariableValue('te_pa_l_sh2')|%0", split_text)
        custom = text(CUSTOM_LOC)
        split_loc = custom[custom.index("te_pa_ledger_split = {"):]
        split_loc = split_loc[:split_loc.index("\n}\n")]
        self.assertLess(split_loc.index("te_pa_ledger_split_43"), split_loc.index("te_pa_ledger_split_44"))
        self.assertIn("localization_key = te_pa_empty", split_loc)
        names = {n.key: n.variable for n in cfg.NAME_LOCS}
        self.assertEqual(names["te_pa_ledger_ig2"], "te_pa_l_ig2")
        self.assertIn("te_pa_ledger_ig2 = {", text(GEN_CUSTOM_LOC))


class HoverTest(unittest.TestCase):
    """The Politics row's hover: who gives the group its patronage, and why."""

    def test_the_rows_hover_reaches_every_place(self):
        keys = loc()
        tt = keys["te_pa_pol_row_tt"]
        for key in ("te_pa_pol_row_who", "te_pa_pol_row_f1", "te_pa_pol_row_f2", "te_pa_pol_row_f3",
                    "te_pa_pol_row_other", "te_pa_pol_row_rest"):
            with self.subTest(key=key):
                self.assertIn(f"'{key}'", tt)
                self.assertIn(key, keys)
        # place K shows while K firms are named
        for k in (1, 2, 3):
            self.assertIn(f"ScriptContainer.GetVariableValue('te_pa_pv_n'), '(CFixedPoint){k - 1}' ), 'te_pa_pol_row_f{k}'", tt)
        # the row reads its container alone (gotcha #24): no Country, no player
        self.assertNotIn("Country.", tt)
        self.assertNotIn("GetPlayer", tt)

    def test_the_three_places_match(self):
        keys = loc()
        for stem in ("te_pa_pol_row_f{k}", "te_pa_pv_why_{k}_law", "te_pa_pv_why_{k}_exec", "te_pa_pv_why_{k}_both",
                     "te_pa_pv_side_{k}_for", "te_pa_pv_side_{k}_against"):
            first = keys[stem.format(k=1)]
            for k in (2, 3):
                with self.subTest(stem=stem, k=k):
                    self.assertEqual(keys[stem.format(k=k)], first.replace("1'", f"{k}'"))
        for key in ("te_pa_pv_why_nolaw", "te_pa_pv_why_nostake", "te_pa_pv_why_gov", "te_pa_pv_why_old",
                    "te_pa_pv_side_trade_for", "te_pa_pv_side_trade_against"):
            self.assertIn(key, keys)
        # the law is named by its own loc key, never spelled by hand
        self.assertIn("$law_free_trade$", keys["te_pa_pv_side_trade_for"])
        names = {n.key: (n.kind, n.variable) for n in cfg.NAME_LOCS}
        for k in (1, 2, 3):
            self.assertEqual(names[f"te_pa_pv_law_{k}"], ("law", f"te_pa_pv_s{k}"))
            self.assertIn(f"te_pa_pv_law_{k} = {{", text(GEN_CUSTOM_LOC))

    def test_every_field_the_hover_reads_is_written(self):
        keys = loc()
        hover = " ".join(v for k, v in keys.items() if k.startswith(("te_pa_pol_row_", "te_pa_pv_why_", "te_pa_pv_side_")))
        custom = text(CUSTOM_LOC)
        read = set(re.findall(r"'(te_pa_pv_[a-z]+\d?)'", hover)) | set(re.findall(r"var:(te_pa_pv_[a-z]\d)\b", custom))
        read -= {"te_pa_pv_pol_str", "te_pa_pv_ig_name"}
        written = set(re.findall(r"name = (te_pa_pv_[a-z]+)\$K\$", text(POLITICS_EFFECTS)))
        written = {f"{w}{k}" for w in written for k in (1, 2, 3)}
        written |= set(re.findall(r"name = (te_pa_pv_[a-z]+) value", text(POLITICS_EFFECTS)))
        self.assertTrue(read)
        self.assertEqual(sorted(read - written), [])

    def test_the_slots_order_and_shares(self):
        slot = block(POLITICS_EFFECTS, "te_pa_pv_slot")
        self.assertIn("count >= $K$", slot)
        self.assertIn("order_by = te_pa_pv_rank_order", slot)
        self.assertIn("position = $POS$", slot)
        self.assertIn("change_variable = { name = te_pa_pv_u$K$ divide = scope:te_pa_pv_home.var:te_pa_pat_$IG$ }", slot)
        self.assertIn("var:te_pa_cmx_a ?= $N$", slot)
        self.assertIn("var:te_pa_cmx_b ?= $N$", slot)
        firms = block(POLITICS_EFFECTS, "te_pa_pv_firms")
        for k, pos in ((1, 0), (2, 1), (3, 2)):
            self.assertIn(f"te_pa_pv_slot = {{ IG = $IG$ N = $N$ K = {k} POS = {pos} }}", firms)
        self.assertIn("set_variable = { name = te_pa_pv_rank value = var:te_pa_pu_$IG$ }", firms)
        self.assertLess(firms.index("te_pa_pv_slot = { IG = $IG$ N = $N$ K = 3"), firms.index("remove_variable = te_pa_pv_rank"))
        self.assertIn("te_pa_pv_firms = { IG = $IG$ N = $N$ }", block(POLITICS_EFFECTS, "te_pa_pol_view_one"))
        self.assertIn("te_pa_pv_rest_min", block(POLITICS_VALUES, "te_pa_pv_other_value"))
        self.assertIn("te_pa_pv_rest_min", block(POLITICS_VALUES, "te_pa_pv_rest_value"))


if __name__ == "__main__":
    unittest.main()
