"""Private Actors, pa7: a firm's campaign money split three ways, between the side its law asks for, its owners' group
and its executive's own group, and the Politics section's hover that says who gives each group its patronage and why
(docs/systems/mod_systems/private_actors.md § Politics at Home).

The owner, 2026-12-02, about 10:50: "Hmm, maybe we split it three ways? 50%, 25%, 25% - with the large share being law
for law goals and the owners for the rest? Ideally, the owner bit could be from the owners in the company headquarters
building, since capitalists can sometimes favor an IG other than industrialists." The coordinator's rules: one group in
two roles adds their shares; a missing role's share goes to the lead, or, the lead missing, is split between the others;
the total never changes. Of the owners' group's fallbacks, the owner: "a better fallback, if it is possible, is the
owning pop type's political leanings in the state (if possible) or country in question, rather than their usual in an
abstract sense" (the read, te_pa_own_read, says which of those script can reach).

What is pinned here:

- the split's arithmetic, as a Python model (split()) held to the script's named values, and a model of
  te_pa_cm_shares's steps (parts()): the lead (the law's side under A Friendly Law, code 4, the one goal
  te_pa_cm_goal_fits_law counts; its owners' group otherwise) takes te_pa_cm_share_lead, each other role
  te_pa_cm_share_other; the parts always add up to the whole spend;
- the roles: its owners' group is te_pa_own_ig (read at its turn where its headquarters is found), else its
  executive's; the government's side and a movement take it all;
- the owners' read: the owners' kind's usual group, aristocrats where they outnumber the capitalists;
- the spend: each part through one dispatcher (te_pa_gen_pat_part, te_pa_gen_cmp_add on the part's scope), each the
  part's share of the units, pounds and momentum; the open units are what the firm's own record by group counts
  (te_pa_pu_<group>), so a group's total is its firms' records plus the money no record names;
- the patronage modifier keeps its one refresh site and a group's total its one writer;
- the ledger's lines 43 and 44 name every part on the same line, what each is for on an open line alone, and a line is
  rewritten only for the same split; an organization's line (never split) is found and rewritten as a firm's is, the
  line it would rewrite found by te_pa_ledger_add_replacing's own conditions (#2321);
- the Politics row's hover: its three largest patrons, each with its share and its roles in the game's terms, the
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
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import gen_private_actors as gen  # noqa: E402
import pa_actor_reach as reach  # noqa: E402
import private_actors_config as cfg  # noqa: E402

POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
GEN_CUSTOM_LOC = "common/customizable_localization/te_pa_gen_custom_loc.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"

LAW_GOAL = 4  # A Friendly Law (te_pa_goal_4)
LAW, OWNERS, EXEC = 1, 2, 4  # the marks (te_pa_cm_why, _why2, _why3)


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


def custom(name: str) -> str:
    body = text(CUSTOM_LOC)
    start = body.index(f"\n{name} = {{")
    return body[start:body.index("\n}\n", start)]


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


def figures():
    return number(POLITICS_VALUES, "te_pa_cm_share_lead"), number(POLITICS_VALUES, "te_pa_cm_share_other")


def parts(goal: int, law, owners, executive) -> list:
    """te_pa_cm_shares's steps: [(group, share, marks)] in the order the parts are saved (A, B, C)."""
    lead_share, other = figures()
    roles = {"L": law, "O": owners, "E": executive}
    marks = {"L": LAW, "O": OWNERS, "E": EXEC}
    present = [r for r in roles if roles[r] is not None]
    lead = "L" if goal == LAW_GOAL else "O"
    share = {r: 0.0 for r in roles}
    if roles[lead] is not None:
        for r in present:
            share[r] = other
        share[lead] = min(1.0, lead_share + other * (3 - len(present)))
    else:
        for r in present:
            share[r] = 1 / len(present)
    # one group in two roles or three: O into L, E into L, E into O
    for a, b in (("L", "O"), ("L", "E"), ("O", "E")):
        if roles[a] is not None and roles[b] is not None and roles[a] == roles[b]:
            share[a] += share[b]
            marks[a] += marks[b]
            roles[b] = None
    order = (["O"] if goal != LAW_GOAL else []) + ["L", "O", "E"]
    out, seen = [], set()
    for r in order:
        if roles[r] is not None and roles[r] not in seen:
            out.append((roles[r], share[r], marks[r]))
            seen.add(roles[r])
    return out


def split(goal: int, law, owners, executive) -> dict:
    return {g: s for g, s, _ in parts(goal, law, owners, executive)}


class SplitModelTest(unittest.TestCase):
    """The owner's three ways of 2026-12-02, on the script's own figures."""

    def test_the_figures_are_a_half_and_two_quarters(self):
        lead, other = figures()
        self.assertEqual((lead, other), (0.5, 0.25))
        self.assertAlmostEqual(lead + 2 * other, 1.0, msg="the three shares are the whole spend")

    def test_the_owners_example(self):
        # "half to the Industrialists, its owners' group; a quarter to the Landowners, who stand best for <law>; a
        # quarter to the Devout, its chairman's own": a firm pursuing any goal but A Friendly Law.
        self.assertEqual(parts(5, "ig_landowners", "ig_industrialists", "ig_devout"),
                         [("ig_industrialists", 0.5, OWNERS), ("ig_landowners", 0.25, LAW), ("ig_devout", 0.25, EXEC)])

    def test_a_law_goal_gives_the_laws_side_half(self):
        self.assertEqual(parts(LAW_GOAL, "ig_landowners", "ig_industrialists", "ig_devout"),
                         [("ig_landowners", 0.5, LAW), ("ig_industrialists", 0.25, OWNERS), ("ig_devout", 0.25, EXEC)])

    def test_any_other_goal_gives_its_owners_group_half(self):
        for goal in (1, 2, 3, 5, 6, 7, 8):
            with self.subTest(goal=goal):
                self.assertEqual(split(goal, "ig_landowners", "ig_industrialists", "ig_devout"),
                                 {"ig_industrialists": 0.5, "ig_landowners": 0.25, "ig_devout": 0.25})

    def test_one_group_in_two_roles_adds_their_shares(self):
        self.assertEqual(parts(5, "ig_devout", "ig_industrialists", "ig_devout"),
                         [("ig_industrialists", 0.5, OWNERS), ("ig_devout", 0.5, LAW + EXEC)])
        self.assertEqual(parts(LAW_GOAL, "ig_landowners", "ig_industrialists", "ig_industrialists"),
                         [("ig_landowners", 0.5, LAW), ("ig_industrialists", 0.5, OWNERS + EXEC)])
        self.assertEqual(parts(5, "ig_industrialists", "ig_industrialists", "ig_devout"),
                         [("ig_industrialists", 0.75, LAW + OWNERS), ("ig_devout", 0.25, EXEC)])
        for goal in range(1, 9):
            self.assertEqual(parts(goal, "ig_industrialists", "ig_industrialists", "ig_industrialists"),
                             [("ig_industrialists", 1.0, LAW + OWNERS + EXEC)])

    def test_a_missing_roles_share_goes_to_the_lead(self):
        # no side for its law: its quarter to the owners' group, the lead
        self.assertEqual(split(5, None, "ig_industrialists", "ig_devout"),
                         {"ig_industrialists": 0.75, "ig_devout": 0.25})
        # no executive's group (and so no owners' fallback): the law's side, the lead, takes three quarters
        self.assertEqual(split(LAW_GOAL, "ig_landowners", "ig_industrialists", None),
                         {"ig_landowners": 0.75, "ig_industrialists": 0.25})

    def test_with_the_lead_missing_the_others_share_it(self):
        self.assertEqual(split(LAW_GOAL, None, "ig_industrialists", "ig_devout"),
                         {"ig_industrialists": 0.5, "ig_devout": 0.5})
        self.assertEqual(split(LAW_GOAL, None, None, "ig_devout"), {"ig_devout": 1.0})
        self.assertEqual(split(5, None, None, None), {})

    def test_the_parts_are_the_whole_spend_never_more(self):
        groups = (None, "a", "b", "c")
        for goal in range(1, 9):
            for law in groups:
                for owners in groups:
                    for ex in groups:
                        if law is None and owners is None and ex is None:
                            continue
                        with self.subTest(goal=goal, law=law, owners=owners, ex=ex):
                            got = parts(goal, law, owners, ex)
                            self.assertAlmostEqual(sum(s for _, s, _ in got), 1.0)
                            self.assertLessEqual(len(got), 3)
                            # the first part is a largest
                            self.assertEqual(got[0][1], max(s for _, s, _ in got))


class SplitScriptTest(unittest.TestCase):
    """The script's branches are the model's."""

    def test_the_lead_and_even_shares(self):
        lead = block(POLITICS_VALUES, "te_pa_cm_lead_share_value")
        for needed in ("value = 3", "subtract = var:te_pa_cm_nr", "multiply = te_pa_cm_share_other",
                       "add = te_pa_cm_share_lead", "max = 1"):
            self.assertIn(needed, lead)
        even = block(POLITICS_VALUES, "te_pa_cm_even_share_value")
        self.assertIn("value = 1", even)
        self.assertIn("value = var:te_pa_cm_nr", even)
        goal = block(POLITICS_VALUES, "te_pa_cm_goal_fits_law")
        self.assertIn(f"var:te_pa_goal ?= {LAW_GOAL}", goal)
        self.assertEqual(len(re.findall(r"var:te_pa_goal \?=", goal)), 1, "A Friendly Law is the one goal counted")
        self.assertNotIn("te_pa_cm_split_fit", text(POLITICS_VALUES))

    def test_the_shares_steps_are_the_models(self):
        shares = block(POLITICS_EFFECTS, "te_pa_cm_shares")
        # the lead: the law's side under a law goal, its owners' group otherwise, else everyone even
        law_lead = shares.index("te_pa_cm_goal_fits_law > 0\n\t\t\texists = scope:$L$")
        own_lead = shares.index("te_pa_cm_goal_fits_law <= 0\n\t\t\texists = scope:$O$")
        even = shares.index("te_pa_cm_even_share_value")
        self.assertLess(law_lead, own_lead)
        self.assertLess(own_lead, even)
        self.assertEqual(shares.count("value = te_pa_cm_lead_share_value"), 2)
        # the merges, in the model's order
        merges = [shares.index(f"scope:${a}$ ?= {{ this = scope:${b}$ }}") for a, b in (("L", "O"), ("L", "E"), ("O", "E"))]
        self.assertEqual(merges, sorted(merges))
        self.assertLess(even, merges[0])
        # the parts: the owners' group first under any goal but a law's, then L, O, E
        puts = re.findall(r"te_pa_cm_slot_put = \{ G = \$(\w)\$ S = te_pa_cm_s(\w) M = te_pa_cm_m(\w)", shares)
        self.assertEqual(puts, [("O", "o", "o"), ("L", "l", "l"), ("O", "o", "o"), ("E", "e", "e")])
        self.assertLess(merges[-1], shares.index("te_pa_cm_slot_put"))
        first = shares.index("te_pa_cm_slot_put")
        self.assertIn("limit = { te_pa_cm_goal_fits_law <= 0 }", shares[first - 200:first])
        # the temporaries go
        for var in ("nr", "sl", "so", "se", "ml", "mo", "me"):
            self.assertIn(f"set_variable = {{ name = te_pa_cm_{var} value", shares)
            self.assertIn(f"remove_variable = te_pa_cm_{var}\n", shares + "\n")
        put = block(POLITICS_EFFECTS, "te_pa_cm_slot_put")
        for slot, sh, why in (("A", "te_pa_cm_sh", "te_pa_cm_why"), ("B", "te_pa_cm_sh2", "te_pa_cm_why2"),
                              ("C", "te_pa_cm_sh3", "te_pa_cm_why3")):
            self.assertIn(f"scope:$G$ = {{ save_scope_as = ${slot}$ }}\n\t\t\tset_variable = {{ name = {sh} value = var:$S$ }}"
                          f"\n\t\t\tset_variable = {{ name = {why} value = var:$M$ }}", put)

    def test_the_roles(self):
        roles = block(POLITICS_EFFECTS, "te_pa_cm_roles")
        self.assertIn("executive ?= { interest_group ?= { save_scope_as = te_pa_cm_re } }", roles)
        self.assertIn("var:te_pa_own_ig ?= {", roles)
        self.assertIn("limit = { owner ?= scope:te_pa_home }", roles)
        # the owner's fifth step: no owners' group read, its executive's
        self.assertLess(roles.index("var:te_pa_own_ig ?="), roles.index("scope:te_pa_cm_re ?= { save_scope_as = te_pa_cm_ro }"))
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        self.assertEqual(pick.count("te_pa_cm_roles = yes"), 4)
        self.assertIn("te_pa_cm_shares = { L = te_pa_cm_rl O = te_pa_cm_po E = te_pa_cm_pe A = te_pa_cm_party "
                      "B = te_pa_cm_party2 C = te_pa_cm_party3 }", pick)
        self.assertIn("te_pa_cm_shares = { L = te_pa_cm_rl O = te_pa_cm_ro E = te_pa_cm_re A = te_pa_cm_ig "
                      "B = te_pa_cm_ig2 C = te_pa_cm_ig3 }", pick)
        self.assertIn("scope:te_pa_cm_ro ?= { party ?= { save_scope_as = te_pa_cm_po } }", pick)
        self.assertIn("scope:te_pa_cm_re ?= { party ?= { save_scope_as = te_pa_cm_pe } }", pick)
        # the law's side is looked for afresh each time
        self.assertEqual(pick.count("clear_saved_scope = te_pa_cm_rl"), 2)
        # the government's side is all of it, and marked 8
        self.assertIn("te_pa_cm_pick_gov = yes\n\t\t\tset_variable = { name = te_pa_cm_why value = 8 }", pick)
        gov = block(POLITICS_EFFECTS, "te_pa_cm_pick_gov")
        for name in ("_ig2", "party2", "te_pa_cm_shares"):
            self.assertNotIn(name, gov)
        # the defaults before any pick: all of it to the first part
        for needed in ("name = te_pa_cm_sh value = 1 }", "name = te_pa_cm_sh2 value = 0 }", "name = te_pa_cm_sh3 value = 0 }"):
            self.assertIn(needed, pick[:pick.index("te_pa_cm_pick_gov = yes")])

    def test_an_organization_gives_it_all_to_its_own_group(self):
        # The coordinator, 2026-12-02 (A2a's merge): an organization's money takes the whole-sum path, all of it to its
        # own group or that group's party, share 1, no second or third part, why 16; the split is the firms' rule, and
        # every company-only read in it (the executive, the owners' group, the goal, the pledge) is a firm's alone.
        roles = block(POLITICS_EFFECTS, "te_pa_cm_roles")
        org, firm = roles.split("else = {", 1)
        org = org[org.index("if = {"):]
        self.assertIn("limit = { te_pa_is_ma = yes }", org)
        self.assertIn("var:te_pa_ma_ig ?= { save_scope_as = te_pa_cm_re }", org)
        for company_only in ("executive", "te_pa_own_ig", "te_pa_cm_ro"):
            self.assertNotIn(company_only, org)
            self.assertIn(company_only, firm)
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        self.assertIn("scope:te_pa_cm_re ?= { party ?= { save_scope_as = te_pa_cm_party } }\n\t\t\tset_variable = "
                      "{ name = te_pa_cm_why value = 16 }", pick)
        self.assertIn("scope:te_pa_cm_re ?= { save_scope_as = te_pa_cm_ig }\n\t\t\tset_variable = "
                      "{ name = te_pa_cm_why value = 16 }", pick)
        for branch in pick.split("limit = { te_pa_is_ma = yes }")[1:]:
            branch = branch[:branch.index("else = {")]
            for firm_only in ("te_pa_cm_shares", "te_pa_party_side_value", "te_pa_ig_side_value", "te_pa_cm_rl"):
                self.assertNotIn(firm_only, branch)
        # the pledge and the movement money stay a firm's; the defaults (share 1, why 0) are written for every spender
        head = pick[:pick.index("te_pa_cm_pick_gov = yes")]
        self.assertIn("limit = { te_pa_is_ma = no }", head)
        self.assertLess(head.index("name = te_pa_cm_why value = 0 }"), head.index("limit = { te_pa_is_ma = no }"))
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        note = spend[:spend.index("te_pa_cm_split_note = yes")]
        self.assertIn("limit = { te_pa_is_ma = no }", note[note.rindex("if = {"):])
        # its open money is counted on its country by group (the Politics section's organizations' line) and, since
        # its page's Political Ties (2026-12-09), on its own record under the firms' name too; no secret record
        part = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        firm_side, org_side = part.split("else = {", 1)
        self.assertIn("te_pa_pu_add_one = { IG = $IG$ }", firm_side)
        self.assertIn("change_variable = { name = te_pa_cms_$IG$ add = te_pa_cm_part_secret_units_value }", firm_side)
        self.assertIn("set_variable = { name = te_pa_pom_$IG$ value = 0 }", org_side)
        self.assertIn("te_pa_pu_add_one = { IG = $IG$ }", org_side)
        self.assertNotIn("te_pa_pat_part_one", org_side)
        pom = block(POLITICS_EFFECTS, "te_pa_pat_part_one")
        self.assertIn("change_variable = { name = te_pa_pom_$IG$ add = scope:te_pa_stake_firm.var:te_pa_cm_part_units }",
                      pom)
        self.assertIn("remove_variable = te_pa_cm_part_units", pom)
        fade = block(POLITICS_EFFECTS, "te_pa_pat_quarter_one")
        self.assertIn("change_variable = { name = te_pa_pom_$IG$ multiply = te_pa_pat_keep }", fade)
        self.assertEqual(fade.count("te_pa_drop = { VAR = te_pa_pom_$IG$ }"), 2)
        # the fields its path writes are classed (test_pa_actor_reach.py's record rule)
        for name in ("te_pa_cm_sh", "te_pa_cm_sh2", "te_pa_cm_sh3", "te_pa_cm_why", "te_pa_cm_why2", "te_pa_cm_why3",
                     "te_pa_cm_nl", "te_pa_cm_n2", "te_pa_cm_n3"):
            self.assertIn(name, cfg.MA_DERIVED_FIELDS)
        for name in ("te_pa_cm_part", "te_pa_cm_part_mom", "te_pa_cm_part_paid", "te_pa_cm_part_units"):
            self.assertIn(name, cfg.MA_STAGED_FIELDS)

    def test_the_politics_rows_shares_add_up_with_organizations(self):
        # a group's patronage is its firms' records, the organizations' part and what no record names
        firms = block(POLITICS_EFFECTS, "te_pa_pv_firms")
        self.assertIn("set_variable = { name = te_pa_pv_org_raw value = scope:te_pa_pv_home.var:te_pa_pom_$IG$ }", firms)
        self.assertIn("change_variable = { name = te_pa_pv_org_raw divide = scope:te_pa_pv_home.var:te_pa_pat_$IG$ }",
                      firms)
        self.assertLess(firms.index("te_pa_pv_org value = te_pa_pv_org_value"),
                        firms.index("te_pa_pv_rest value = te_pa_pv_rest_value"))
        self.assertLess(firms.index("te_pa_pv_rest value = te_pa_pv_rest_value"),
                        firms.index("remove_variable = te_pa_pv_org_raw"))
        values = text(POLITICS_VALUES)
        rest = values[values.index("\nte_pa_pv_rest_raw = {"):]
        rest = rest[:rest.index("\n}")]
        self.assertIn("subtract = var:te_pa_pv_named", rest)
        self.assertIn("subtract = var:te_pa_pv_org_raw", rest)
        self.assertIn("set_variable = { name = te_pa_pv_org value = 0 }", block(POLITICS_EFFECTS, "te_pa_pol_view_one"))
        keys = loc()
        tip = keys["te_pa_pol_row_tt"]
        self.assertLess(tip.index("'te_pa_pol_row_org'"), tip.index("'te_pa_pol_row_rest'"))
        self.assertIn("own group", keys["te_pa_pol_row_org"])
        self.assertIn("te_pa_pv_org", keys["te_pa_pol_row_org"])

    def test_a_partys_share_without_a_member_goes_to_the_first_part(self):
        lead = block(POLITICS_EFFECTS, "te_pa_cm_part_lead")
        self.assertIn("change_variable = { name = te_pa_cm_sh add = var:$SH$ }", lead)
        self.assertIn("clear_saved_scope = $PARTY$", lead)
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        self.assertIn("te_pa_cm_part_lead = { PARTY = te_pa_cm_party2 LEAD = te_pa_cm_lead2 SH = te_pa_cm_sh2 }", pick)
        self.assertIn("te_pa_cm_part_lead = { PARTY = te_pa_cm_party3 LEAD = te_pa_cm_lead3 SH = te_pa_cm_sh3 }", pick)

    def test_the_reasons_are_the_hovers(self):
        for k in (1, 2, 3):
            why = custom(f"te_pa_pv_why_{k}")
            self.assertIn(f"trigger = {{ var:te_pa_pv_r{k} ?= 8 }}\n\t\tlocalization_key = te_pa_pv_why_gov", why)
            for m in range(1, 8):
                self.assertIn(f"trigger = {{ var:te_pa_pv_r{k} ?= {m} }}\n\t\tlocalization_key = te_pa_pv_why_{k}_part", why)
            self.assertTrue(why.rstrip().endswith("localization_key = te_pa_pv_why_old\n\t}"))
            role = custom(f"te_pa_pv_role_{k}")
            for m, key in ((1, f"te_pa_pv_role_{k}_l"), (2, "te_pa_pv_role_o"), (3, f"te_pa_pv_role_{k}_lo"),
                           (4, "te_pa_pv_role_e"), (5, f"te_pa_pv_role_{k}_le"), (6, "te_pa_pv_role_oe"),
                           (7, f"te_pa_pv_role_{k}_loe")):
                with self.subTest(k=k, m=m):
                    self.assertIn(f"trigger = {{ var:te_pa_pv_r{k} ?= {m} }}\n\t\tlocalization_key = {key}", role)
            nl = custom(f"te_pa_pv_nl_{k}")
            self.assertIn(f"var:te_pa_pv_l{k} ?= 1 }}\n\t\tlocalization_key = te_pa_pv_why_nolaw", nl)
            self.assertIn(f"var:te_pa_pv_l{k} ?= 2 }}\n\t\tlocalization_key = te_pa_pv_why_nostake", nl)
        nl_value = block(POLITICS_VALUES, "te_pa_cm_nl_value")
        self.assertIn("value = 2", nl_value)
        self.assertIn("value = 1", nl_value)


class OwnersReadTest(unittest.TestCase):
    """The owners' group: read at the firm's turn where its headquarters is found, by the owners' kind."""

    def test_read_where_the_headquarters_is_found(self):
        # the headquarters is looked for first (te_pa_hq_locate, shared with the cartel's quarter since the pa7
        # follow-up; at the turn's start since issue #2490, whose main type reads it), then the owners are read where
        # it is found
        power = block(CORE_EFFECTS, "te_pa_read_power")
        self.assertIn("te_pa_own_read = yes", power)
        self.assertNotIn("te_pa_hq_locate = yes", power)
        self.assertIn("te_pa_gen_hq_find = yes", block(CORE_EFFECTS, "te_pa_hq_locate"))
        turn = block(CORE_EFFECTS, "te_pa_turn")
        self.assertIn("save_scope_as = te_pa_firm", turn[:turn.index("te_pa_hq_locate = yes")])
        self.assertLess(turn.index("te_pa_hq_locate = yes"), turn.index("te_pa_gen_main_pick = yes"))
        self.assertLess(turn.index("te_pa_gen_main_pick = yes"), turn.index("te_pa_gen_assess = yes"))
        self.assertLess(turn.index("te_pa_gen_assess = yes"), turn.index("te_pa_read_power = yes"))

    def test_the_kinds_and_their_groups(self):
        read = block(CORE_EFFECTS, "te_pa_own_read")
        self.assertTrue(read.lstrip("\n").startswith("te_pa_own_read = {\n\tte_pa_drop = { VAR = te_pa_own_ig }"))
        order = [read.index(s) for s in (
            "var:te_pa_own_ari > var:te_pa_own_cap", "ig:ig_landowners", "var:te_pa_own_cap > 0", "ig:ig_industrialists",
            "TYPE = bureaucrats", "ig:ig_intelligentsia", "TYPE = shopkeepers", "ig:ig_petty_bourgeoisie",
            "TYPE = clergymen", "ig:ig_devout")]
        self.assertEqual(order, sorted(order))
        self.assertIn("set_variable = { name = te_pa_own_ig value = scope:te_pa_own_found }", read)
        self.assertIn("clear_saved_scope = te_pa_own_found", read)
        for var in ("te_pa_own_cap", "te_pa_own_ari"):
            self.assertIn(f"remove_variable = {var}", read)
        self.assertLess(read.index("NOT = { has_global_variable = te_pa_sc_own_done }"), read.index("remove_variable = te_pa_own_cap"))
        # the owner's words where the rule is set down
        self.assertIn("rather than their usual in an abstract sense", text(CORE_EFFECTS))
        # the walk: the headquarters' state's pops that work there
        for name in ("te_pa_own_cap_n", "te_pa_own_ari_n"):
            body = block(CORE_VALUES, name)
            self.assertIn("workplace ?= { this = scope:te_pa_hq }", body)
            self.assertIn("add = total_size", body)
        self.assertIn("workplace ?= { this = scope:te_pa_hq }", block(CORE_TRIGGERS, "te_pa_hq_employs"))

    def test_the_self_check(self):
        check = block(CORE_EFFECTS, "te_pa_own_read")
        self.assertIn("NOT = { has_global_variable = te_pa_sc_own_done }", check)
        self.assertIn("occupancy >= 0.5", check)
        self.assertIn("TE_SELF_CHECK OK owners_read", check)
        self.assertIn("TE_SELF_CHECK BROKEN owners_read", check)
        for var in ("pops", "occ", "cap", "ari"):
            self.assertIn(f"remove_global_variable = te_pa_sc_own_{var}", check)
        self.assertIn("owners_read", text("docs/testing/private-actors-playtest.md"))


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
        self.assertIn("add_momentum = te_pa_cm_mom_c_value", spend)
        self.assertIn("te_pa_cm_cmp_part = { WHO = te_pa_cm_lead3 SH = te_pa_cm_sh_c_value }", spend)
        self.assertIn("te_pa_cm_pat_part = { WHO = te_pa_cm_ig3 SH = te_pa_cm_sh_c_value }", spend)
        self.assertNotIn("te_pa_gen_pat_add", spend)
        # the momentum's cap is the whole spend's (te_pa_cm_momentum_value), split after
        a, b = block(POLITICS_VALUES, "te_pa_cm_mom_a_value"), block(POLITICS_VALUES, "te_pa_cm_mom_b_value")
        self.assertIn("value = te_pa_cm_momentum_value", a)
        c = block(POLITICS_VALUES, "te_pa_cm_mom_c_value")
        self.assertIn("multiply = scope:te_pa_stake_firm.var:te_pa_cm_sh\n", a)
        self.assertIn("value = te_pa_cm_momentum_value\n\t\tmultiply = scope:te_pa_stake_firm.var:te_pa_cm_sh2", b)
        self.assertIn("value = te_pa_cm_momentum_value\n\t\tmultiply = scope:te_pa_stake_firm.var:te_pa_cm_sh3", c)
        for name, var in (("te_pa_cm_sh_a_value", "te_pa_cm_sh"), ("te_pa_cm_sh_b_value", "te_pa_cm_sh2"),
                          ("te_pa_cm_sh_c_value", "te_pa_cm_sh3")):
            self.assertIn(f"value = var:{var}", block(POLITICS_VALUES, name))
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
        self.assertIn("te_pa_gen_patronage_quarter = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))

    def test_a_firm_that_has_gone_is_not_named(self):
        # review, 2026-12-02: every path that clears a firm reads the Politics section's patrons again after its
        # records are dropped, behind the rule's gate, so no row names it once it has gone
        clear = block(CORE_EFFECTS, "te_pa_clear_firm")
        self.assertLess(clear.index("te_pa_politics_clear = yes"), clear.index("te_pa_pol_refresh = yes"))
        gate = clear[:clear.index("te_pa_pol_refresh = yes")]
        gate = gate[gate.rindex("if = {"):]
        self.assertIn("limit = { te_pa_on = yes }", gate)
        self.assertIn("te_pa_ov_refresh = yes", gate)
        self.assertNotIn("}", gate.replace("limit = { te_pa_on = yes }", ""))
        self.assertIn("te_pa_gen_pu_clear = yes", block(POLITICS_EFFECTS, "te_pa_politics_clear"))
        on_actions = text("common/on_actions/te_pa_on_actions.txt")
        disband = on_actions[on_actions.index("\nte_pa_company_disbanded = {"):]
        self.assertIn("te_pa_clear_firm = yes", disband[:disband.index("\n}")])
        self.assertIn("te_pa_clear_firm = yes", block(CORE_EFFECTS, "te_pa_clear_before_removal"))

    def test_the_records_fade_with_the_totals_and_go_with_the_firm(self):
        # faded at the country's quarter beside the totals, before the Politics rows are rebuilt
        quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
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
        body = text(POLITICS_EFFECTS)
        body += "".join(body.replace("$N$", n) for n in ("a", "b", "c"))
        written = set(re.findall(r"set_variable = \{ name = (te_pa_cmx_\w+|te_pa_cm_sh[23]?|te_pa_cm_why[23]?|"
                                 r"te_pa_cm_n[23]|te_pa_cm_nl) ", body))
        self.assertTrue({"te_pa_cmx_c", "te_pa_cmx_sh_c", "te_pa_cmx_why_c", "te_pa_cm_sh3", "te_pa_cm_why3"} <= written)
        # the parts' numbers on the firm, written through te_pa_cm_line_n's parameter
        written |= {"te_pa_cm_n2", "te_pa_cm_n3"}
        self.assertTrue(written)
        for var in written:
            with self.subTest(var=var):
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)

    def test_the_records_share_the_totals_decay(self):
        """A model of four quarters: a group's total and its firms' records fade alike, so the shares hold."""
        keep = number(POLITICS_VALUES, "te_pa_pat_keep")
        fit = 1 - number(POLITICS_VALUES, "te_pa_cm_share_other")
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
    """One line a spend names every part; a line is rewritten only for the same split."""

    def test_the_line_names_every_part(self):
        lines = block(POLITICS_EFFECTS, "te_pa_cm_lines")
        self.assertIn("te_pa_cm_line_n = { WHO = $TWO$ N = te_pa_cm_n2 }", lines)
        self.assertIn("te_pa_cm_line_n = { WHO = $THREE$ N = te_pa_cm_n3 }", lines)
        self.assertIn("scope:$WHO$ ?= { save_scope_value_as = { name = te_pa_cm_nx value = te_pa_gen_ig_n } }",
                      block(POLITICS_EFFECTS, "te_pa_cm_line_n"))
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertIn("te_pa_cm_lines = { OPEN = 43 TWO = te_pa_cm_lead2 THREE = te_pa_cm_lead3 }", spend)
        self.assertIn("te_pa_cm_lines = { OPEN = 44 TWO = te_pa_cm_ig2 THREE = te_pa_cm_ig3 }", spend)
        line = block(POLITICS_EFFECTS, "te_pa_cm_line")
        for var, src in (("te_pa_l_ig2", "te_pa_cm_n2"), ("te_pa_l_ig3", "te_pa_cm_n3"), ("te_pa_l_sh", "te_pa_cm_sh"),
                         ("te_pa_l_sh2", "te_pa_cm_sh2"), ("te_pa_l_sh3", "te_pa_cm_sh3"), ("te_pa_l_r1", "te_pa_cm_why"),
                         ("te_pa_l_r2", "te_pa_cm_why2"), ("te_pa_l_r3", "te_pa_cm_why3"),
                         ("te_pa_l_law", "te_pa_stake_law")):
            with self.subTest(var=var):
                self.assertIn(f"set_variable = {{ name = {var} value = scope:te_pa_cm_line_firm.var:{src} }}", line)
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", line)
        self.assertIn("te_pa_drop = { VAR = te_pa_l_trade }", line)
        for gap in ("te_pa_cm_l_two_gap", "te_pa_cm_l_three_gap", "te_pa_cm_l_sh_gap", "te_pa_cm_l_sh2_gap"):
            self.assertIn(f"{gap} > ", line)
            self.assertIn(f"{gap} < -", line)
        prev = block(POLITICS_EFFECTS, "te_pa_cm_line_prev")
        for needed in ("var:te_pa_l_verb ?= $VERB$", "var:te_pa_l_known ?= $KNOWN$", "NOT = { has_variable = te_pa_l_akind }",
                       "var:te_pa_l_actor ?= scope:te_pa_l_actor", "var:te_pa_l_target ?= scope:te_pa_l_target",
                       "order_by = te_pa_ledger_recency_order"):
            self.assertIn(needed, prev)
        # the akind test comes before the actor comparison, so no movement is compared with a company
        self.assertLess(prev.index("te_pa_l_akind"), prev.index("var:te_pa_l_actor ?="))

    def test_an_organizations_line_is_found_and_rewritten_as_a_firms_is(self):
        # #2321: an organization's Campaign spends through te_pa_campaign_spend, so te_pa_cm_line's spender, and the
        # scope:te_pa_l_actor te_pa_cm_line_prev compares each line's actor with, may be a political movement. The
        # design (organizations § 10.3, "43, 44 (shared)"; § Politics at Home) gives its lines the firms' rule: one line
        # a spender, verb, known flag and group, rewritten with its sum added. So te_pa_cm_line_prev finds the line
        # te_pa_ledger_add_replacing would rewrite, by the same conditions (a line of the spender's own kind alone, the
        # gone check before any comparison; test_pa_actor_reach.py's ledger_pair_findings holds the kinds), and an
        # organization's spend, never split, stands 0 from its own earlier line on every gap, so it is rewritten.
        def walk_limit(rel, name):
            d = next(n for n in reach.parse_file(ROOT / rel) if n.key == name)

            def find(nodes):
                for n in nodes or []:
                    if n.key == "ordered_in_list":
                        return next(c.val for c in n.val if c.key == "limit")
                    if isinstance(n.val, list) and (got := find(n.val)) is not None:
                        return got
                return None
            return [reach._flat(c) for c in find(d.val)]

        prev = walk_limit(POLITICS_EFFECTS, "te_pa_cm_line_prev")
        repl = walk_limit("common/scripted_effects/te_pa_ledger_effects.txt", "te_pa_ledger_add_replacing")
        target = "var:te_pa_l_target scope:te_pa_l_target"
        self.assertIn(target, prev)
        self.assertTrue(any(c.startswith("OR AND exists scope:te_pa_l_target " + target) for c in repl))
        self.assertEqual(sorted(c for c in prev if c != target), sorted(c for c in repl if not c.startswith("OR AND exists")))
        actor = prev.index("var:te_pa_l_actor scope:te_pa_l_actor")
        self.assertLess(prev.index("NOT has_variable te_pa_l_gone"), actor)
        self.assertLess(next(i for i, c in enumerate(prev) if c.startswith("OR AND var:te_pa_l_akind 2")), actor)

        values = {n.key: n for n in reach.parse_file(ROOT / POLITICS_VALUES)}

        def gap(name: str, line: dict, spender: dict) -> float:
            """te_pa_cm_l_<k>_gap in a line's scope (its variables `line`), scope:te_pa_cm_line_firm's `spender`."""
            out, last = 0.0, None
            for n in values[name].val:
                if n.key == "value":
                    out = float(n.val)
                    continue
                if n.key == "else":
                    body, ok = n.val, not last
                else:
                    self.assertEqual(n.key, "if")
                    cond = next(c for c in n.val if c.key == "limit").val[0]
                    if cond.key == "has_variable":
                        ok = cond.val in line
                    else:
                        self.assertEqual(cond.key, "scope:te_pa_cm_line_firm")
                        ok = cond.val[0].val in spender
                    body, last = [c for c in n.val if c.key != "limit"], ok
                for c in body if ok else []:
                    src = c.val.split("var:")[-1]
                    num = float(c.val) if reach.NUM.match(c.val) else (
                        spender[src] if c.val.startswith("scope:te_pa_cm_line_firm.") else line[src])
                    out = num if c.key == "value" else out - num
            return out

        gaps = ("te_pa_cm_l_two_gap", "te_pa_cm_l_three_gap", "te_pa_cm_l_sh_gap", "te_pa_cm_l_sh2_gap")
        # an organization: te_pa_cm_pick writes share 1 and no second or third part for every spender, and its line
        # carries no split (te_pa_cm_line drops the fields and writes them only where te_pa_cm_n2 > 0)
        org = {"te_pa_cm_sh": 1, "te_pa_cm_sh2": 0, "te_pa_cm_sh3": 0, "te_pa_cm_n2": 0, "te_pa_cm_n3": 0}
        for name in gaps:
            with self.subTest(organization=name):
                self.assertEqual(gap(name, {}, org), 0)
        # a firm: the same split rewrites its line, another writes a new one
        firm = {"te_pa_cm_sh": 0.5, "te_pa_cm_sh2": 0.25, "te_pa_cm_sh3": 0.25, "te_pa_cm_n2": 3, "te_pa_cm_n3": 7}
        same = {"te_pa_l_ig2": 3, "te_pa_l_ig3": 7, "te_pa_l_sh": 0.5, "te_pa_l_sh2": 0.25}
        self.assertEqual([gap(name, same, firm) for name in gaps], [0, 0, 0, 0])
        self.assertNotEqual([gap(name, {**same, "te_pa_l_ig2": 4}, firm) for name in gaps], [0, 0, 0, 0])
        self.assertNotEqual([gap(name, {}, firm) for name in gaps], [0, 0, 0, 0])
        line = block(POLITICS_EFFECTS, "te_pa_cm_line")
        self.assertIn("limit = { scope:te_pa_cm_line_firm = { var:te_pa_cm_n2 > 0 } }", line)
        self.assertIn("else = {\n\t\tscope:te_pa_home = { te_pa_ledger_add_replacing = { VERB = $VERB$ KNOWN = $KNOWN$ } }",
                      line)

    def test_the_lines_text(self):
        keys = loc()
        for verb in (43, 44):
            with self.subTest(verb=verb):
                self.assertTrue(keys[f"te_pa_ledger_verb_{verb}"].endswith("[ScriptContainer.GetCustom('te_pa_ledger_split')]"))
                two, three = keys[f"te_pa_ledger_split_{verb}"], keys[f"te_pa_ledger_split3_{verb}"]
                for k in (1, 2):
                    self.assertIn(f"GetCustom('te_pa_ledger_shw_{k}')][ScriptContainer.GetCustom('te_pa_ledger_why_{k}')]", two)
                for k in (1, 2, 3):
                    self.assertIn(f"GetCustom('te_pa_ledger_shw_{k}')][ScriptContainer.GetCustom('te_pa_ledger_why_{k}')]", three)
                self.assertIn("GetCustom('te_pa_ledger_ig2')", two)
                self.assertIn("GetCustom('te_pa_ledger_ig3')", three)
        split_loc = custom("te_pa_ledger_split")
        order = [split_loc.index(k + "\n") for k in ("te_pa_ledger_split_others_43", "te_pa_ledger_split_others_44",
                                                     "te_pa_ledger_split3_43", "te_pa_ledger_split3_44",
                                                     "te_pa_ledger_split_43", "te_pa_ledger_split_44")]
        self.assertEqual(order, sorted(order))
        self.assertTrue(split_loc.rstrip().endswith("localization_key = te_pa_empty\n\t}"))
        # what each part is for and its share show on an open line alone (review, 2026-12-02): a secret line names
        # its largest part's group (the verb's te_pa_ledger_ig) and "and others" where there are more, nothing else
        entries = [e for e in split_loc.split("text = {")[1:]]
        secret = [e for e in entries if "NOT = { var:te_pa_l_known ?= 1 }" in e]
        self.assertEqual(len(secret), 3)
        self.assertEqual(entries[:3], secret)
        for e in secret:
            key = re.search(r"localization_key = (\w+)", e).group(1)
            self.assertIn(key, ("te_pa_ledger_split_others_43", "te_pa_ledger_split_others_44", "te_pa_empty"))
        for verb in (43, 44):
            others = keys[f"te_pa_ledger_split_others_{verb}"]
            self.assertIn("others", others)
            self.assertNotIn("[", others)
        # the money's hand unknown, the Politics row's breakdown gives its share of the group's patronage alone
        self.assertEqual(keys["te_pa_pol_row_rest"].count("["), 1)
        self.assertIn("te_pa_pv_rest", keys["te_pa_pol_row_rest"])
        # what each part is for shows on an open line alone
        for k in (1, 2, 3):
            why = custom(f"te_pa_ledger_why_{k}")
            entries = why.count("localization_key = ")
            self.assertEqual(why.count("var:te_pa_l_known ?= 1"), entries - 1)
            self.assertTrue(why.rstrip().endswith("localization_key = te_pa_empty\n\t}"))
            for m in range(1, 7):
                self.assertIn(f"var:te_pa_l_r{k} ?= {m}", why)
            shw = custom(f"te_pa_ledger_shw_{k}")
            for key in ("te_pa_shw_all", "te_pa_shw_3q", "te_pa_shw_half", "te_pa_shw_q", f"te_pa_ledger_shw_{k}_pct"):
                self.assertIn(key, shw)
                self.assertIn(key, keys)
        for m in range(1, 7):
            self.assertIn(f"te_pa_ledger_r_{m}", keys)
        names = {n.key: n.variable for n in cfg.NAME_LOCS}
        self.assertEqual(names["te_pa_ledger_ig2"], "te_pa_l_ig2")
        self.assertEqual(names["te_pa_ledger_ig3"], "te_pa_l_ig3")
        self.assertIn("te_pa_ledger_ig3 = {", text(GEN_CUSTOM_LOC))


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
        for stem in ("te_pa_pol_row_f{k}", "te_pa_pv_why_{k}_part", "te_pa_pv_role_{k}_l", "te_pa_pv_role_{k}_lo",
                     "te_pa_pv_role_{k}_le", "te_pa_pv_role_{k}_loe", "te_pa_pv_shw_{k}_pct",
                     "te_pa_pv_side_{k}_for", "te_pa_pv_side_{k}_against"):
            first = keys[stem.format(k=1)]
            for k in (2, 3):
                with self.subTest(stem=stem, k=k):
                    self.assertEqual(keys[stem.format(k=k)], first.replace("1'", f"{k}'"))
        for key in ("te_pa_pv_why_nolaw", "te_pa_pv_why_nostake", "te_pa_pv_why_gov", "te_pa_pv_why_old",
                    "te_pa_pv_role_o", "te_pa_pv_role_e", "te_pa_pv_role_oe",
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
        hover = " ".join(v for k, v in keys.items()
                         if k.startswith(("te_pa_pol_row_", "te_pa_pv_why_", "te_pa_pv_side_", "te_pa_pv_role_", "te_pa_pv_shw_")))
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
        for part in ("a", "b", "c"):
            self.assertIn(f"te_pa_pv_slot_part = {{ N = $N$ K = $K$ P = {part} }}", slot)
        one = block(POLITICS_EFFECTS, "te_pa_pv_slot_part")
        self.assertIn("var:te_pa_cmx_$P$ ?= $N$", one)
        self.assertIn("value = scope:te_pa_pv_pick.var:te_pa_cmx_why_$P$", one)
        self.assertIn("value = scope:te_pa_pv_pick.var:te_pa_cmx_sh_$P$", one)
        note = block(POLITICS_EFFECTS, "te_pa_cm_split_note")
        for part, who, sh, why in (("a", "te_pa_cm_ig", "te_pa_cm_sh", "te_pa_cm_why"),
                                   ("b", "te_pa_cm_ig2", "te_pa_cm_sh2", "te_pa_cm_why2"),
                                   ("c", "te_pa_cm_ig3", "te_pa_cm_sh3", "te_pa_cm_why3")):
            self.assertIn(f"te_pa_cm_note_part = {{ WHO = {who} N = {part} SH = {sh} WHY = {why} }}", note)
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
