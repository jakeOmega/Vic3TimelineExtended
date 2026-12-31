"""Private Actors, the law pledges' journal entries and their length (docs/systems/mod_systems/private_actors.md
§ Politics at Home, "The pledge's journal entry"; the owner, 2026-12-11: "law pledges for actors to be substantially
longer (I recommend using vanilla as a template), and ... tracking for the pledges via the same mechanism as vanilla
law enactment promises (a journal entry)").

What is pinned here:

- a firm's and an organization's law pledge run five years, vanilla's interest group petition's (je_government_petition,
  1825 days), and the extension is vanilla's three years (negotiation_extension_button, 1095 days) at half the Favor;
- private_actors_config.PLEDGE_JE_SLOTS entries and buttons exist, identical but for the slot's number, each entry
  with a success, a failure and a hidden invalid outcome that read the slot and close it, and no activation triggers
  (so add_journal_entry is its one way in);
- every key the entries' text reads is generated for every slot (a firm's law, an organization's name and Demand);
- one rule for both kinds (te_pa_law_pledge_kept, _broken), and a failed enactment no longer keeps a firm's pledge;
- the pledge's own month marks each kept and broken end, a firm's and an organization's, and the monthly pass runs after both months;
- the extension's marks are dropped with the pledge, and the organization's is a record field (so it waits with a
  disbanded organization's mirror), and its keeping's Favor reads the halving.

Run: .venv/bin/python -m pytest test_private_actors_pledge_je.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402

JE = ROOT / "common/journal_entries/je_te_pa_pledges.txt"
BUTTONS = ROOT / "common/scripted_buttons/te_pa_pledge_je_buttons.txt"
EFFECTS = ROOT / "common/scripted_effects/te_pa_pledge_je_effects.txt"
POLITICS = ROOT / "common/scripted_effects/te_pa_politics_effects.txt"
ORG_PT = ROOT / "common/scripted_effects/te_pa_org_pt_effects.txt"
CORE = ROOT / "common/scripted_effects/te_pa_core_effects.txt"
CUSTOM = ROOT / "common/customizable_localization/te_pa_gen_custom_loc.txt"
GEN_LOC = ROOT / "localization/english/te_pa_generated_l_english.yml"


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(src: str, name: str) -> str:
    """The body of the top-level `name = { ... }`."""
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[i + 1:j]
    raise AssertionError(name)


def value(path: str, name: str) -> float:
    m = re.search(rf"^{name} = ([\d.]+)\s*$", text(ROOT / path), re.M)
    assert m, name
    return float(m.group(1))


def sub(body: str, start: str) -> str:
    """The braced block that opens at the first `start` in body (start ends with '{')."""
    i = body.index(start) + len(start) - 1
    depth = 0
    for j in range(i, len(body)):
        depth += {"{": 1, "}": -1}.get(body[j], 0)
        if depth == 0:
            return body[i + 1:j]
    raise AssertionError(start)


def strip_comments(src: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in src.splitlines())


SLOTS = range(1, cfg.PLEDGE_JE_SLOTS + 1)


class LengthTest(unittest.TestCase):
    def test_five_years_as_vanillas_petition(self):
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_law_months"), 60)
        self.assertIn("te_pa_org_pl_months = { value = te_pa_pl_law_months }",
                      text(ROOT / "common/script_values/te_pa_org_pt_values.txt"))

    def test_the_extension_is_vanillas(self):
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_ext_months"), 36)
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_ext_fv_mult"), 0.5)


class RuleTest(unittest.TestCase):
    """One rule for every actor's law pledge (the owner, 2026-12-11), vanilla's petition's: kept once the law is in
    force, broken once the deadline has passed with the law neither in force nor being enacted."""

    TRIGGERS = ROOT / "common/scripted_triggers/te_pa_politics_triggers.txt"

    def test_the_rule(self):
        src = strip_comments(text(self.TRIGGERS))
        self.assertEqual(re.sub(r"\s+", " ", block(src, "te_pa_law_pledge_kept")).strip(),
                         "OR = { $IN_FORCE$ = yes "
                         "te_pa_law_pledge_kept_other = { AS_GOOD = $AS_GOOD$ FROM = $FROM$ } }")
        broken = re.sub(r"\s+", " ", block(src, "te_pa_law_pledge_broken")).strip()
        self.assertEqual(broken, "has_variable = $UNTIL$ te_history_month_index >= var:$UNTIL$ "
                                 "NOT = { $ENACTING$ = yes }")

    def test_both_kinds_read_it(self):
        firm = block(text(POLITICS), "te_pa_pledge_law_monthly")
        self.assertIn("te_pa_law_pledge_kept = { IN_FORCE = te_pa_pl_firm_law_in_force AS_GOOD = te_pa_pl_firm_as_good "
                      "FROM = te_pa_pl_from }", firm)
        self.assertIn("te_pa_law_pledge_broken = { UNTIL = te_pa_pl_until ENACTING = te_pa_pl_firm_law_enacting }",
                      firm)
        org = block(text(ORG_PT), "te_pa_org_pl_month")
        self.assertIn("te_pa_law_pledge_kept = { IN_FORCE = te_pa_org_pl_in_force AS_GOOD = te_pa_org_pl_as_good "
                      "FROM = te_pa_org_pl_from }", org)
        self.assertIn("te_pa_law_pledge_broken = { UNTIL = te_pa_org_pl_until ENACTING = te_pa_org_pl_enacting }",
                      org)
        # no other deadline test of its own in either month
        self.assertNotIn(">= var:te_pa_pl_until", firm)
        self.assertNotIn("te_pa_org_pl_v_until", org)

    def test_a_failed_enactment_is_not_a_kept_pledge(self):
        firm = block(text(POLITICS), "te_pa_pledge_law_monthly")
        # kept only through the rule's in-force test: the one other end is the broken one
        self.assertEqual(firm.count("te_pa_fv_pledge_kept = yes"), 1)
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_begun }", firm)


class AsGoodLawTest(unittest.TestCase):
    """A law the holder likes at least as much keeps the pledge (the owner, 2026-12-30: Census Suffrage pledged to a
    liberal organization, Universal Suffrage brought in by an event)."""

    TRIGGERS = ROOT / "common/scripted_triggers/te_pa_politics_triggers.txt"
    GEN_TRIGGERS = ROOT / "common/scripted_triggers/te_pa_gen_triggers.txt"
    GEN_EFFECTS = ROOT / "common/scripted_effects/te_pa_gen_effects.txt"

    @classmethod
    def setUpClass(cls):
        cls.rule = strip_comments(text(cls.TRIGGERS))
        gen = text(cls.GEN_TRIGGERS)
        cls.firm = {liked: block(gen, "te_pa_gen_law_n_as_good" + ("_liked" if liked else "")) for liked in (0, 1)}
        cls.org = {liked: block(gen, "te_pa_gen_od_as_good" + ("_liked" if liked else "")) for liked in (0, 1)}
        cls.od_law = {law: int(n) for n, law in re.findall(
            r"var:\$VAR\$ \?= (\d+) owner = \{ has_law = law_type:([\w-]+) \}", block(gen, "te_pa_gen_od_in_force"))}

    def test_only_a_law_brought_in_since_keeps_it(self):
        self.assertEqual(re.sub(r"\s+", " ", block(self.rule, "te_pa_law_pledge_kept_other")).strip(),
                         "has_variable = $FROM$ var:$FROM$ = { save_temporary_scope_as = te_pa_pl_from_t } "
                         "owner = { NOT = { has_law = scope:te_pa_pl_from_t } } $AS_GOOD$ = yes")

    def test_moot_is_the_broken_test_and_a_law_no_worse(self):
        self.assertEqual(re.sub(r"\s+", " ", block(self.rule, "te_pa_law_pledge_moot")).strip(),
                         "te_pa_law_pledge_broken = { UNTIL = $UNTIL$ ENACTING = $ENACTING$ } $NO_WORSE$ = yes")
        for path, name, brk in ((POLITICS, "te_pa_pledge_law_monthly", "te_pa_pledge_break = "),
                                (ORG_PT, "te_pa_org_pl_month", "HOW = 2")):
            body = block(strip_comments(text(path)), name)
            moot = body.index("te_pa_law_pledge_moot = ")
            broken = body.index("te_pa_law_pledge_broken = ")
            self.assertLess(body.index("te_pa_law_pledge_kept = "), moot, name)
            self.assertLess(moot, broken, name)
            branch = body[moot:broken]
            self.assertIn("HOW = 4", branch)
            # nothing gained, nothing lost, no ledger line
            for word in ("te_pa_fv_", "grievance", "te_pa_conn", "VERB", "favor"):
                self.assertNotIn(word, branch, name)
            self.assertIn(brk, body[broken:], name)

    def test_the_law_at_the_pledge_is_kept_and_an_older_pledge_takes_the_one_in_force(self):
        firm = text(POLITICS)
        call = "te_pa_gen_law_n_from = { VAR = te_pa_pl_law TO = te_pa_pl_from }"
        self.assertEqual(firm.count(call), 2)
        month = block(firm, "te_pa_pledge_law_monthly")
        self.assertLess(month.index(call), month.index("te_pa_law_pledge_kept"))
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_from }", block(firm, "te_pa_pledge_drop"))
        org = text(ORG_PT)
        call = "te_pa_gen_od_from = { VAR = te_pa_org_pl_law TO = te_pa_org_pl_from }"
        self.assertEqual(org.count(call), 2)
        month = block(org, "te_pa_org_pl_month")
        self.assertLess(month.index(call), month.index("te_pa_law_pledge_kept"))
        self.assertIn("te_pa_drop = { VAR = te_pa_org_pl_from }", block(org, "te_pa_org_pl_drop"))
        self.assertIn("te_pa_org_pl_from", cfg.ORG_RECORD_A2B)

    def test_every_law_an_actor_can_be_pledged_has_its_group_read(self):
        gen = text(self.GEN_EFFECTS)
        demands = {int(n) for n in re.findall(r"\?= (\d+)", block(gen, "te_pa_gen_od_from"))}
        self.assertEqual(demands, set(self.od_law.values()))
        firms = {int(n) for n in re.findall(r"\?= (\d+)", block(gen, "te_pa_gen_law_n_from"))}
        in_force = {int(n) for n in re.findall(r"\?= (\d+)", block(text(self.GEN_TRIGGERS), "te_pa_gen_law_n_in_force"))}
        self.assertEqual(firms, in_force)

    def test_an_organization_judges_by_its_own_stance(self):
        census = self.od_law["law_census_voting"]
        for liked in (0, 1):
            row = [ln for ln in self.org[liked].splitlines()
                   if re.search(rf"\?= {census} ", ln) and "law_enactment_stance" in ln]
            self.assertEqual(len(row), 1)
            self.assertIn("NOT = { has_law = law_type:law_census_voting }", row[0])
            self.assertIn("NOT = { law_enactment_stance = { law = law_type:law_census_voting value > neutral } }", row[0])
            approves = "law_stance = { law = owner.active_law:lawgroup_distribution_of_power.type value > neutral }"
            self.assertEqual(approves in row[0], bool(liked))

    def test_a_ladder_runs_its_own_way(self):
        """A type that widens or narrows the vote or citizenship is judged by the rung, and never by both tests."""
        for widens, movements in ((True, cfg.ORG_DEMAND_WIDENS), (False, cfg.ORG_DEMAND_NARROWS)):
            part = next(p for p in self.org[1].split("\n\t\tAND = {") if p.lstrip().startswith("OR = {")
                        and f"is_political_movement_type = {movements[0]} " in p.splitlines()[1])
            for rungs in cfg.ORG_DEMAND_LADDERS.values():
                place = {law: r for r, rung in enumerate(rungs) for law in rung}
                for law, r in place.items():
                    if law not in self.od_law:
                        continue
                    m = re.search(rf"\?= {self.od_law[law]} owner = \{{ OR = \{{ (.*?) \}} \}}", part)
                    got = set(re.findall(r"law_type:(\w+)", m.group(1))) if m else set()
                    want = {o for o, r2 in place.items() if o != law and (r2 >= r if widens else r2 <= r)}
                    self.assertEqual(got, want, (widens, law))

    def test_a_firm_compares_its_two_stances(self):
        for liked in (0, 1):
            rows = re.findall(r"has_law = law_type:([\w-]+) \} (te_pa_gen_[\w-]+) >= (te_pa_gen_[\w-]+)(.*) \}",
                              self.firm[liked])
            self.assertGreater(len(rows), 100)
            for law, mine, pledged, rest in rows:
                self.assertTrue(mine.endswith(law), (law, mine))
                self.assertNotEqual(mine, pledged)
                self.assertEqual(rest.strip(), f"{mine} > 0" if liked else "")

    def test_the_ledger_names_a_law_as_good(self):
        custom = text(ROOT / "common/customizable_localization/te_pa_custom_loc.txt")
        for verb, path, name, own in ((52, POLITICS, "te_pa_pledge_law_monthly", "te_pa_pl_firm_law_in_force"),
                                      (390, ORG_PT, "te_pa_org_pl_month", "te_pa_org_pl_in_force")):
            key = f"te_pa_ledger_verb_{verb}"
            self.assertLess(custom.index(f"localization_key = {key}_as_good\n"),
                            custom.index(f"localization_key = {key}\n"))
            body = block(text(path), name)
            self.assertIn("name = te_pa_l_as_good value = 1", body)
            self.assertIn(f"{own} = no", body)

    def test_a_firm_is_paid_once(self):
        favor = text(ROOT / "common/scripted_effects/te_pa_favor_effects.txt")
        self.assertIn("te_pa_law_pledge_kept_other = { AS_GOOD = te_pa_pl_firm_as_good FROM = te_pa_pl_from }",
                      block(favor, "te_pa_fv_law_settled"))
        self.assertNotIn("te_pa_gen_law_n_in_force", block(favor, "te_pa_fv_pledge_kept"))


class EntryTest(unittest.TestCase):
    def test_six_slots(self):
        # the 2026-12-13 pledges design § 9: every pledge (law, rights, protection) takes a slot; a government answers
        # at most one petition a year, so six covers what can run
        self.assertEqual(cfg.PLEDGE_JE_SLOTS, 6)

    def test_one_entry_and_two_buttons_a_slot_identical_but_for_the_number(self):
        je, buttons = strip_comments(text(JE)), strip_comments(text(BUTTONS))
        self.assertEqual(re.findall(r"^(je_te_pa_pledge_\d+) = \{", je, re.M),
                         [f"je_te_pa_pledge_{n}" for n in SLOTS])
        self.assertEqual(re.findall(r"^(te_pa_pje_(?:extend|demand)_\d+) = \{", buttons, re.M),
                         [f"te_pa_pje_{b}_{n}" for n in SLOTS for b in ("extend", "demand")])
        first = block(je, "je_te_pa_pledge_1")
        for n in SLOTS:
            self.assertEqual(re.sub(rf"(_|N = ){n}(?![0-9])", r"\g<1>1", block(je, f"je_te_pa_pledge_{n}")), first, n)
            for b in ("extend", "demand"):
                self.assertEqual(re.sub(rf"(_|N = ){n}(?![0-9])", r"\g<1>1", block(buttons, f"te_pa_pje_{b}_{n}")),
                                 block(buttons, f"te_pa_pje_{b}_1"), (b, n))
        self.assertIn("scripted_button = te_pa_pje_extend_1", first)
        self.assertIn("scripted_button = te_pa_pje_demand_1", first)

    def test_add_only_with_five_outcomes(self):
        body = block(strip_comments(text(JE)), "je_te_pa_pledge_1")
        self.assertNotIn("is_shown_when_inactive", body)
        self.assertNotIn("possible", body)
        self.assertEqual(body.count("outcome = {"), 5)
        for how in (1, 2, 3, 4):
            self.assertIn(f"var:te_pa_pje_end_1 ?= {how}", body)
        # A bare variable test has no text of its own: the entry's "Will complete if" showed the trigger's raw name.
        for how, why in ((1, "kept"), (2, "broken"), (3, "honored"), (4, "moot")):
            self.assertRegex(body, rf"custom_tooltip = \{{\s*text = je_te_pa_pledge_{why}_if\s*var:te_pa_pje_end_1 \?= {how}\s*\}}")
        self.assertIn("te_pa_pje_lost = { N = 1 }", body)
        self.assertIn("flags = { hidden invalid_outcome }", body)
        self.assertEqual(body.count("te_pa_pje_close = { N = 1 }"), 5)
        self.assertIn("conclusion_desc = je_te_pa_pledge_honored_conclusion_desc", body)
        # vanilla's grey (common/named_colors/00_journal_entry_colors.txt); an unnamed colour is dropped without a word
        self.assertRegex(body, r'color = "white_outcome"\s*conclusion_desc = je_te_pa_pledge_honored_conclusion_desc')

    def test_the_text_by_kind_and_phase(self):
        body = block(strip_comments(text(JE)), "je_te_pa_pledge_1")
        for key, cond in (("rights", "var:te_pa_pje_kind_1 ?= 3"), ("protect_wait", "var:te_pa_pje_phase_1 ?= 3"),
                          ("protect_avenge", "var:te_pa_pje_phase_1 ?= 2"), ("protect", "var:te_pa_pje_kind_1 ?= 4")):
            m = re.search(rf"desc = je_te_pa_pledge_1_{key}\s*trigger = \{{([^}}]*)\}}", body)
            self.assertIsNotNone(m, key)
            self.assertIn(cond, m.group(1), key)
        loc = text(ROOT / "localization/english/te_journal_entries_l_english.yml")
        for n in SLOTS:
            for key in ("", "_firm", "_firm_begun", "_org", "_org_begun", "_rights", "_protect", "_protect_avenge",
                        "_protect_wait", "_reason"):
                self.assertRegex(loc, rf"(?m)^ je_te_pa_pledge_{n}{key}:0 \"", (n, key))
            self.assertIn(f"GetCustom('te_pa_pje_kind_name_{n}')", re.search(
                rf"(?m)^ je_te_pa_pledge_{n}:0 \"(.*)\"$", loc).group(1))

    def test_the_effects_cover_every_slot(self):
        src = text(EFFECTS)
        core = text(ROOT / "common/scripted_effects/te_pa_core_effects.txt")
        # the month's (te_pa_pje_month's body, written into te_pa_monthly)
        for name, source in (("te_pa_monthly", core), ("te_pa_pje_take", src), ("te_pa_pje_end", src)):
            body = block(source, name)
            for n in SLOTS:
                self.assertRegex(body, rf"\b{n}\b", (name, n))
        self.assertIn("add_journal_entry = { type = je_te_pa_pledge_$N$ }", block(src, "te_pa_pje_open"))

    def test_every_kind_is_taken(self):
        month = block((ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_monthly")
        self.assertRegex(month, r"limit = \{\s*has_variable = te_pa_rp_state\s*owner = root\s*\}\s*"
                                r"te_pa_pje_take = \{ KIND = 3 \}")
        self.assertRegex(month, r"limit = \{\s*has_variable = te_pa_gp_until\s*owner = root\s*\}\s*"
                                r"te_pa_pje_take = \{ KIND = 4 \}")
        refresh = block(text(EFFECTS), "te_pa_pje_refresh")
        for want in ("te_pa_pje_st_now", "te_pa_pje_ctry_now", "te_pa_pje_phase_now", "te_pa_pje_cause_now"):
            self.assertIn(want, refresh)
        copy = block(text(EFFECTS), "te_pa_pje_copy_abroad")
        for want in ("te_pa_pje_st_$N$", "te_pa_pje_ctry_$N$", "te_pa_pje_phase_$N$", "te_pa_pje_cause_$N$"):
            self.assertIn(f"name = {want}", copy)
        clear = block(text(EFFECTS), "te_pa_pje_clear")
        for var in ("te_pa_pje_st_$N$", "te_pa_pje_ctry_$N$", "te_pa_pje_phase_$N$", "te_pa_pje_cause_$N$"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)
        lost = block(text(ROOT / "common/scripted_triggers/te_pa_pledge_je_triggers.txt"), "te_pa_pje_lost")
        self.assertIn("NOT = { var:te_pa_pje_$N$ ?= { has_variable = te_pa_rp_state } }", lost)
        self.assertIn("NOT = { var:te_pa_pje_$N$ ?= { has_variable = te_pa_gp_until } }", lost)
        # an end the pledge's month marked is the entry's to show, not lost
        self.assertIn("NOT = { has_variable = te_pa_pje_end_$N$ }", lost)

    def test_the_demand_button(self):
        btn = block(strip_comments(text(BUTTONS)), "te_pa_pje_demand_1")
        self.assertIn("var:te_pa_pje_kind_1 ?= 4", sub(btn, "visible = {"))
        self.assertIn("te_pa_pje_can_demand = { N = 1 }", sub(btn, "possible = {"))
        self.assertIn("te_pa_pje_demand = { N = 1 }", sub(btn, "effect = {"))
        # A button's possible has no saved scopes, and one saved in the trigger is not known to reach its tooltip's
        # pass (scripting_best_practices.md § "A Temporary Scope Saved Inside hidden_trigger Is Gone When the Engine
        # Builds the Trigger's Tooltip": don't build a new gate on it). So each clause reaches the other country by a
        # link from the slot, and restates te_pa_gp_can_press's tests, which the effect's te_pa_gp_press reads again.
        can = block(text(ROOT / "common/scripted_triggers/te_pa_pledge_je_triggers.txt"), "te_pa_pje_can_demand")
        self.assertNotIn("save_temporary_scope_as", can)
        self.assertNotIn("scope:", can)
        gate = block(text(ROOT / "common/scripted_triggers/te_pa_protect_triggers.txt"), "te_pa_gp_can_press")
        for test in ("is_country_alive = yes", "has_war_with", "has_variable = te_pa_gp_pressed",
                     "is_diplomatic_play_committed_participant = no", "te_has_renounced_plays = no"):
            self.assertIn(test, gate, test)
            self.assertIn(test, can, test)
        self.assertEqual(can.count("is_diplomatic_play_committed_participant = no"), 2)
        self.assertRegex(can, r"var:te_pa_pje_ctry_\$N\$ \?= \{[^}]*is_diplomatic_play_committed_participant = no")
        self.assertRegex(can, r"var:te_pa_gp_phase \?= 1\s*var:te_pa_gp_phase \?= 2")
        # every clause the player reads is a sentence of the mod's (the raw tests would print variable names)
        self.assertEqual(len(re.findall(r"^\tcustom_tooltip = \{", can, re.M)), len(re.findall(r"^\t[^\s}]", can, re.M)))
        demand = block(text(EFFECTS), "te_pa_pje_demand")
        self.assertIn("custom_tooltip = te_pa_pje_demand_tt", demand)
        self.assertLess(demand.index("var:te_pa_pje_kind_$N$ ?= 4"), demand.index("var:te_pa_pje_$N$ ?= {"))
        self.assertLess(demand.index("var:te_pa_pje_$N$ ?= {"), demand.index("te_pa_gp_press = yes"))

    def test_the_extension_by_kind(self):
        can = block(text(ROOT / "common/scripted_triggers/te_pa_pledge_je_triggers.txt"), "te_pa_pje_can_extend")
        self.assertRegex(can, r"trigger_if = \{\s*limit = \{ var:te_pa_pje_kind_\$N\$ \?= 4 \}\s*custom_tooltip = \{\s*"
                              r"text = te_pa_pje_ext_phase_tt\s*var:te_pa_pje_phase_\$N\$ \?= 1")
        ext = block(text(EFFECTS), "te_pa_pje_extend")
        three = ext[ext.index("var:te_pa_pje_kind_$N$ ?= 3"):]
        self.assertIn("change_variable = { name = te_pa_rp_until add = te_pa_pl_ext_months }", three)
        self.assertIn("set_variable = { name = te_pa_rp_ext value = 1 }", three)
        four = ext[ext.index("var:te_pa_pje_kind_$N$ ?= 4"):]
        self.assertIn("change_variable = { name = te_pa_gp_until add = te_pa_pl_ext_months }", four)
        self.assertIn("set_variable = { name = te_pa_gp_ext value = 1 }", four)
        self.assertIn("change_variable = { name = te_pa_fv_bk_pts multiply = te_pa_pl_ext_fv_mult }", four)
        self.assertIn("te_pa_gp_mark_slot = yes", four)
        # the rights pledge's extension halves what keeping it gains in Connections, and goes with the pledge
        rv = text(ROOT / "common/script_values/te_pa_rights_values.txt")
        self.assertIn("has_variable = te_pa_rp_ext", block(rv, "te_pa_conn_after_rp_kept"))
        self.assertIn("te_pa_drop = { VAR = te_pa_rp_ext }",
                      block(text(ROOT / "common/scripted_effects/te_pa_rights_effects.txt"), "te_pa_rp_drop"))

    def test_the_lost_test_reads_the_rule(self):
        self.assertIn("te_pa_on = no", block(text(ROOT / "common/scripted_triggers/te_pa_pledge_je_triggers.txt"),
                                             "te_pa_pje_lost"))


class DueDateTest(unittest.TestCase):
    """Every pledge shows the month and year it falls due (Jake, 2026-12-30), read from the pledge itself, so it is right
    at once after Announce Delay."""

    VALUES = ROOT / "common/script_values/te_pa_pledge_due_values.txt"
    MONTHS = ("JANUARY", "FEBRUARY", "MARCH", "APRIL", "te_month_may", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
              "NOVEMBER", "DECEMBER")

    def test_each_kind_reads_its_own_deadline(self):
        src = strip_comments(text(self.VALUES))
        for name, until in (("te_pa_pl_due_month", "te_pa_pl_until"), ("te_pa_rp_due_month", "te_pa_rp_until"),
                            ("te_pa_gp_due_month", "te_pa_gp_until"), ("te_pa_org_pl_due_month", "te_pa_org_pl_until")):
            self.assertIn(f"has_variable = {until} }} value = var:{until} }}", block(src, name))
        for n in SLOTS:
            body = re.sub(r"\s+", " ", block(src, f"te_pa_pje_due_{n}"))
            for kind, due in ((1, "te_pa_pl"), (2, "te_pa_org_pl"), (3, "te_pa_rp"), (4, "te_pa_gp")):
                self.assertIn(f"limit = {{ var:te_pa_pje_kind_{n} ?= {kind} }} var:te_pa_pje_{n} ?= "
                              f"{{ add = {due}_due_month }}", body)
        for value in [f"te_pa_pje_due_{n}" for n in SLOTS] + ["te_pa_r_pl_due", "te_pa_r_rp_due", "te_pa_r_opl_due"]:
            self.assertIn(f"{value}_m = {{ value = {value} modulo = 12 }}", src)
            self.assertIn(f"{value}_y = {{ value = {value} subtract = {value}_m divide = 12 }}", src)
            rows = re.findall(rf"trigger = \{{ {value}_m = (\d+) \}}\s*localization_key = (\w+)",
                              block(text(CUSTOM), f"{value}_month"))
            self.assertEqual(rows, [(str(i), key) for i, key in enumerate(self.MONTHS)])

    def test_every_text_with_a_clock_shows_it(self):
        loc = text(ROOT / "localization/english/te_journal_entries_l_english.yml")
        misc = text(ROOT / "localization/english/te_miscellaneous_l_english.yml")
        for n in SLOTS:
            line = f"[ROOT.GetCountry.GetCustom('te_pa_pje_due_line_{n}')]\""
            for key in ("firm", "firm_begun", "org", "org_begun", "rights", "protect", "protect_avenge"):
                got = re.search(rf"(?m)^ je_te_pa_pledge_{n}_{key}:0 (.*)$", loc).group(1)
                self.assertTrue(got.endswith(line), (n, key))
            # a pledge waiting on a war or a play has no clock
            self.assertNotIn("_due_", re.search(rf"(?m)^ je_te_pa_pledge_{n}_protect_wait:0 (.*)$", loc).group(1))
            self.assertIn(f"NOT = {{ var:te_pa_pje_phase_{n} ?= 3 }}", block(text(CUSTOM), f"te_pa_pje_due_line_{n}"))
            due = re.search(rf"(?m)^ te_pa_pje_due_line_{n}:0 (.*)$", misc).group(1)
            self.assertIn(f"GetCustom('te_pa_pje_due_{n}_month')", due)
            self.assertIn(f"ScriptValue('te_pa_pje_due_{n}_y')|0]", due)
        for key, due in (("te_pa_row_pledge_law", "pl"), ("te_pa_row_pledge_raise", "pl"),
                         ("te_pa_row_pledge_lower", "pl"), ("te_pa_det_rights_pledge", "rp"),
                         ("te_pa_org_pl_page", "opl")):
            got = re.search(rf"(?m)^ {key}:0 (.*)$", misc).group(1)
            self.assertIn(f"GetCustom('te_pa_r_{due}_due_month')", got, key)
            self.assertIn(f"ScriptValue('te_pa_r_{due}_due_y')|0]", got, key)


class GeneratedKeysTest(unittest.TestCase):
    def test_every_slot_has_its_names(self):
        custom, loc = text(CUSTOM), text(GEN_LOC)
        for n in SLOTS:
            for key in (f"te_pa_pje_law_{n}", f"te_pa_pje_olaw_{n}", f"te_pa_pje_oname_{n}"):
                self.assertRegex(custom, rf"(?m)^{key} = \{{", key)
            self.assertIn(f"var:te_pa_pje_flaw_{n} ?= 1", block(custom, f"te_pa_pje_law_{n}"))
            self.assertIn(f"var:te_pa_pje_olaw_{n} ?= 1", block(custom, f"te_pa_pje_olaw_{n}"))
            self.assertIn(f"var:te_pa_pje_{n} ?= {{", block(custom, f"te_pa_pje_oname_{n}"))
            self.assertIn(f" te_pa_oname_who_pje{n}:0 \"[ROOT.Var('te_pa_pje_{n}')", loc)
            kinds = block(custom, f"te_pa_pje_kind_name_{n}")
            for kind, key in ((1, "law"), (2, "law"), (3, "rights"), (4, "protect")):
                self.assertRegex(kinds, rf"var:te_pa_pje_kind_{n} \?= {kind}[^}}]*\}}\s*localization_key = "
                                        rf"te_pa_pje_kind_name_{key}")
            reasons = block(custom, f"te_pa_pje_reason_{n}")
            for kind, key in ((1, "law"), (2, "law"), (3, "rights"), (4, "protect")):
                self.assertRegex(reasons, rf"var:te_pa_pje_kind_{n} \?= {kind}[^}}]*\}}\s*localization_key = "
                                          rf"te_pa_pje_reason_{key}")
            causes = block(custom, f"te_pa_pje_cause_{n}")
            for cause, key in ((1, "expelled"), (2, "driven"), (3, "nationalized"), (4, "deadline")):
                self.assertRegex(causes, rf"var:te_pa_pje_cause_{n} \?= {cause} \}}\s*localization_key = "
                                         rf"te_pa_pje_cause_{key}")


class HookTest(unittest.TestCase):
    def test_rights_and_protection_mark_their_ends(self):
        rights = text(ROOT / "common/scripted_effects/te_pa_rights_effects.txt")
        self.assertIn("te_pa_pje_end = { KIND = 3 HOW = 1 }", block(rights, "te_pa_rights_keep"))
        self.assertIn("te_pa_pje_end = { KIND = 3 HOW = 2 }", block(rights, "te_pa_rights_pledge_monthly"))
        # a lapse is no end the entry shows: its hidden invalid outcome
        monthly = block(rights, "te_pa_rights_pledge_monthly")
        lapse = monthly[monthly.index("limit = { te_pa_rp_stands = no }"):monthly.index("else = {")]
        self.assertIn("te_pa_rights_line = { VERB = 164 }", lapse)
        self.assertNotIn("te_pa_pje_end", lapse)
        protect = text(ROOT / "common/scripted_effects/te_pa_protect_effects.txt")
        # the month's keep and lapse branches (te_pa_gp_keep's and te_pa_gp_lapse's bodies, written into it)
        gp = block(protect, "te_pa_gp_monthly")
        lapse = gp[gp.index("limit = { te_pa_gp_lapses = yes }"):gp.index("limit = { te_pa_gp_kept_now = yes }")]
        keep = gp[gp.index("limit = { te_pa_gp_kept_now = yes }"):gp.index("limit = { var:te_pa_gp_phase ?= 1 }",
                                                                     gp.index("te_pa_gp_kept_now = yes"))]
        for name, how, body in (("keep", 1, keep), ("te_pa_gp_break", 2, block(protect, "te_pa_gp_break")),
                                ("te_pa_gp_avenge_month", 3, block(protect, "te_pa_gp_avenge_month"))):
            end = f"te_pa_pje_end = {{ KIND = 4 HOW = {how} }}"
            self.assertIn(end, body, name)
            self.assertIn("te_pa_gp_drop = yes", body[body.index(end):], name)
        self.assertIn("te_pa_gp_drop = yes", lapse)
        self.assertNotIn("te_pa_pje_end", lapse)

    def test_a_firms_pledge_marks_its_ends(self):
        body = block(text(POLITICS), "te_pa_pledge_law_monthly")
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 1 HOW = 1 }"), 1)
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 1 HOW = 2 }"), 1)
        # marked before the pledge goes, so the end's slot is still found
        self.assertLess(body.index("HOW = 2"), body.index("te_pa_pledge_break = { VERB = 54 }"))
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_ext }", block(text(POLITICS), "te_pa_pledge_drop"))

    def test_an_organizations_pledge_marks_its_ends(self):
        src = text(ORG_PT)
        body = block(src, "te_pa_org_pl_month")
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 2 HOW = 1 }"), 1)
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 2 HOW = 2 }"), 1)
        self.assertIn("BY = te_pa_org_pl_kept_fv_value", body)
        self.assertIn("te_pa_drop = { VAR = te_pa_org_pl_ext }", block(src, "te_pa_org_pl_drop"))
        self.assertIn("te_pa_org_pl_ext", cfg.ORG_RECORD_A2B)

    def test_the_month_runs_after_both_pledges(self):
        body = block(text(CORE), "te_pa_monthly")
        self.assertLess(body.index("te_pa_org_monthly = yes"), body.index("te_pa_pje_refresh = { N = 1 }"))
        self.assertLess(body.index("NOT = { has_global_variable = te_pa_sc_tariff_done }"), body.index("te_pa_pje_refresh = { N = 1 }"))


if __name__ == "__main__":
    unittest.main()
