"""Private Actors Phase 3, step 1: the Criminal Network forms and shows, with no effects (plan
docs/superpowers/plans/2026-12-11-pa-criminal-networks.md, Task 1; spec
docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md § 4 and Appendix B).

A network is a container actor of type 3. What is pinned:

- the entry: a country refreshes its network from the chassis's month, before the container host's month; a state
  that changes hands is cleared from the on-action;
- the host's type-3 branches: hosted, income, seat, the row copy, the name, no host line at its end (it writes 861);
- the refresh's order (prune, inputs, terms, counters, self-checks, make or end, store) and the hysteresis: forming
  and ending each read a run of refreshes;
- one network a country: te_crim_net_actor is written only by te_crim_make and dropped only by te_crim_end and the
  prune, and te_pa_ca_make is called with TYPE 3 only from te_crim_make;
- the identity bar (spec § 2.3, § 4.5 item 5): no culture or religion is read in any te_crim_* file;
- no effect yet: te_crim_* adds no modifier;
- the ledger: codes 860-863 are written only in te_crim_effects.txt, each has a custom-loc branch, a loc line and an
  AI-probe tier;
- the window's focus key gives a network a prefix of its own, so one seated in a bloc's anchor never shares its key;
- the generated banned-goods count is current (gen_crim_goods.py --check).

Run: .venv/bin/python -m pytest test_crim_network.py -q
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/te_crim_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_crim_triggers.txt"
VALUES = ROOT / "common/script_values/te_crim_values.txt"
HOLD_VALUES = ROOT / "common/script_values/te_crim_hold_values.txt"
PV_VALUES = ROOT / "common/script_values/te_crim_pv_values.txt"
ACT_VALUES = ROOT / "common/script_values/te_crim_act_values.txt"
VERB_VALUES = ROOT / "common/script_values/te_crim_verb_values.txt"
CRIM_EVENTS = ROOT / "events/te_crim_events.txt"
SGUIS = ROOT / "common/scripted_guis/te_crim_sguis.txt"
GOODS = ROOT / "common/script_values/te_crim_goods_generated.txt"
CRIM_FILES = (EFFECTS, TRIGGERS, VALUES, HOLD_VALUES, PV_VALUES, ACT_VALUES, VERB_VALUES, SGUIS, GOODS, CRIM_EVENTS)
HOLDINGS = ("crk", "cpl", "cen", "cbo")
MODIFIERS = {"te_crim_racket": "te_crim_state_pulse", "te_crim_turf": "te_crim_state_pulse",
             "te_crim_smuggling": "te_crim_state_pulse", "te_crim_leakage": "te_crim_country_month",
             # step 4a: a Political Machine Deal's legitimacy, scaled by the network's Connections
             "te_crim_pv_mch": "te_crim_country_month"}
# Step 4a: Hired Muscle's flat modifier, re-added by the same refresh while the deal holds
FLAT = {"te_crim_pv_mus": "te_crim_country_month",
        # step 4b: a Militarized Crackdown's and a Customs Inspection Regime's, on the states it works
        "te_crim_lb_mcr": "te_crim_state_pulse", "te_crim_lb_cus": "te_crim_state_pulse"}
# Step 3a's timed modifiers, what the state's actions cost it: each added by its action with a literal duration
TIMED = {"te_crim_task_force": "te_crim_sa_tf", "te_crim_prosecution": "te_crim_sa_pros", "te_crim_raid": "te_crim_sa_raid",
         "te_crim_purge_ig": "te_crim_sa_purge"}
ACTIONS = ("tf", "pros", "raid", "purge")
POSTURES = ("favored", "tolerated", "restrained")
CA_EFFECTS = ROOT / "common/scripted_effects/te_pa_ca_effects.txt"
CA_TRIGGERS = ROOT / "common/scripted_triggers/te_pa_ca_triggers.txt"
CA_VALUES = ROOT / "common/script_values/te_pa_ca_values.txt"
CORE = ROOT / "common/scripted_effects/te_pa_core_effects.txt"
ON_ACTIONS = ROOT / "common/on_actions/extra_on_actions.txt"
CUSTOM_LOC = ROOT / "common/customizable_localization/te_pa_custom_loc.txt"
LEDGER_CODES = tuple(range(860, 931))
# Step 3b: the rare events' timed modifiers, added by an option (events/te_crim_events.txt) or the purge's on the
# governing groups
EVENT_TIMED = ("te_crim_street_patrols", "te_crim_vacuum_war", "te_crim_cover_up", "te_crim_judge_guard",
               "te_crim_courts_cowed")


def text(path):
    return Path(path).read_text(encoding="utf-8-sig")


def bare(src):
    return re.sub(r"#[^\n]*", "", src)


def top_level(path):
    """{name: body text} for each top-level block of a script file, comments dropped."""
    src = bare(text(path))
    out, i = {}, 0
    for m in re.finditer(r"^(\w+)\s*=\s*\{", src, re.M):
        if m.start() < i:
            continue
        depth, j = 0, m.end() - 1
        while True:
            if src[j] == "{":
                depth += 1
            elif src[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[m.group(1)] = src[m.end():j]
        i = j
    return out


def loc_keys():
    keys = {}
    for path in (ROOT / "localization/english").glob("*.yml"):
        for m in re.finditer(r"^ ([\w.]+):\d* \"(.*)\"$", text(path), re.M):
            keys[m.group(1)] = m.group(2)
    return keys


class EntryTest(unittest.TestCase):
    def test_month_calls_the_refresh_before_the_host(self):
        body = top_level(CORE)["te_pa_monthly"]
        self.assertIn("te_crim_country_month = yes", body)
        self.assertLess(body.index("te_crim_country_month = yes"), body.index("te_pa_ca_monthly = yes"))

    def test_first_refresh_waits_for_the_census(self):
        body = top_level(EFFECTS)["te_crim_country_month"]
        self.assertIn("te_crim_inputs_ready = no", body)
        self.assertIn("te_pa_ca_may_make = yes", body)

    def test_owner_change_clears_the_state(self):
        self.assertIn("te_pa_drop = { VAR = te_crim_in }", bare(text(ON_ACTIONS)))


class HostBranchTest(unittest.TestCase):
    def test_hosted(self):
        self.assertIn("var:te_pa_ca_type ?= 3", top_level(CA_TRIGGERS)["te_pa_ca_hosted"])

    def test_income(self):
        body = top_level(CA_VALUES)["te_pa_ca_income_year"]
        self.assertRegex(body, r"var:te_pa_ca_type \?= 3\s*\}\s*value = te_crim_income_year")

    def test_seat(self):
        self.assertIn("var:te_crim_seat", top_level(CA_EFFECTS)["te_pa_ca_seat"])

    def test_row_copy(self):
        self.assertIn("te_crim_ca_row_copy = yes", top_level(CA_EFFECTS)["te_pa_ca_row_copy"])

    def test_end_writes_no_host_line(self):
        self.assertIn("NOT = { var:te_pa_ca_type ?= 3 }", top_level(CA_EFFECTS)["te_pa_ca_end"])

    def test_name_branches(self):
        body = top_level(CUSTOM_LOC)["te_pa_ca_name"]
        keys = loc_keys()
        for k in ("te_pa_ca_name_3_row", "te_pa_ca_name_3_line", "te_pa_ca_name_3_actor"):
            self.assertIn(k, body)
            self.assertIn(k, keys)
        for k in ("te_crim_kind_1", "te_crim_kind_2", "te_crim_kind_3"):
            self.assertIn(k, keys)


class RefreshTest(unittest.TestCase):
    def test_order(self):
        body = top_level(EFFECTS)["te_crim_refresh"]
        steps = ["has_variable = te_crim_net_actor", "te_crim_inputs = yes", "te_crim_terms = yes", "set_variable = { name = te_crim_up_n value = 0 }",
                 "NOT = { has_global_variable = te_crim_sc_ban_done }", "te_pa_ca_make = { TYPE = 3 LEDGER = no }", "te_crim_end = yes", "te_crim_store = yes"]
        places = [body.index(s) for s in steps]
        self.assertEqual(places, sorted(places))

    def test_hysteresis(self):
        body = top_level(EFFECTS)["te_crim_refresh"]
        self.assertIn("var:te_crim_up_n >= te_crim_form_checks", body)
        self.assertIn("var:te_crim_down_n >= te_crim_end_checks", body)
        values = top_level(VALUES)
        self.assertNotIn("te_crim_form_at", values)  # a bare value, not a block
        src = bare(text(VALUES))
        form = float(re.search(r"^te_crim_form_at = (-?[\d.]+)", src, re.M).group(1))
        end = float(re.search(r"^te_crim_end_at = (-?[\d.]+)", src, re.M).group(1))
        self.assertGreater(form, end, "forming must need more than ending allows, or a network flickers")

    def test_store_takes_at_most_the_cap(self):
        body = top_level(EFFECTS)["te_crim_store"]
        self.assertEqual(body.count("te_crim_pick_one = yes"), 5)
        self.assertRegex(bare(text(VALUES)), r"(?m)^te_crim_max_states = 5$")


class OneNetworkTest(unittest.TestCase):
    def test_writers(self):
        for name, body in top_level(EFFECTS).items():
            if re.search(r"set_variable = \{ name = te_crim_net_actor", body):
                self.assertEqual(name, "te_crim_refresh")
            if "remove_variable = te_crim_net_actor" in body:
                self.assertIn(name, ("te_crim_end", "te_crim_refresh"))

    def test_only_one_maker(self):
        calls = []
        for path in (ROOT / "common/scripted_effects").glob("*.txt"):
            for name, body in top_level(path).items():
                if re.search(r"te_pa_ca_make = \{ TYPE = 3\b", body):
                    calls.append(name)
        self.assertEqual(calls, ["te_crim_refresh"])

    def test_make_only_without_one(self):
        body = top_level(EFFECTS)["te_crim_refresh"]
        make = body.index("te_pa_ca_make = { TYPE = 3 LEDGER = no }")
        self.assertIn("NOT = { has_variable = te_crim_net_actor }", body[:make])


class IdentityBarTest(unittest.TestCase):
    PATTERN = re.compile(r"culture|religion|faith|has_homeland|primary_cultures", re.I)

    def test_no_culture_or_religion(self):
        for path in CRIM_FILES:
            src = bare(text(path))
            self.assertIsNone(self.PATTERN.search(src), f"{path.name} reads a culture or a religion")


class ModifierTest(unittest.TestCase):
    """Step 2's four modifiers: each added from one refresh site, removed there first, defined, named and placed in
    the Nation tab's registry."""

    def test_one_refresh_site_each(self):
        effects = top_level(EFFECTS)
        for name, site in MODIFIERS.items():
            with self.subTest(modifier=name):
                adders = [k for k, body in effects.items() if re.search(rf"add_modifier = {{ name = {name} multiplier", body)]
                self.assertEqual(adders, [site])
                body = effects[site]
                self.assertLess(body.index(f"MODIFIER = {name} }}"), body.index(f"name = {name} "))
        for path in CRIM_FILES:
            for m in re.finditer(r"add_modifier = \{ name = (\w+)", bare(text(path))):
                self.assertIn(m.group(1), {**MODIFIERS, **FLAT, **TIMED, **dict.fromkeys(EVENT_TIMED)})

    def test_defined_named_and_registered(self):
        statics = text(ROOT / "common/static_modifiers/extra_modifiers.txt")
        keys = loc_keys()
        tab = text(ROOT / "scripts/generators/gen_nation_tab.py")
        for name in MODIFIERS:
            with self.subTest(modifier=name):
                self.assertRegex(statics, rf"\n{name} = \{{")
                self.assertIn(name, keys)
                self.assertIn(f"{name}_desc", keys)
                self.assertIn(f'"{name}"', tab)

    def test_off_with_the_rule(self):
        pulse = top_level(EFFECTS)["te_crim_state_pulse"]
        self.assertIn("te_pa_on = yes", pulse)
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_crim_leakage }", top_level(CORE)["te_pa_teardown"])
        self.assertIn("te_crim_state_pulse = yes", text(ROOT / "common/scripted_effects/te_pa_trust_effects.txt"))


class HoldingsTest(unittest.TestCase):
    """Step 2's holdings on the strength module, as a bloc's: each with the module's values, its ceiling terms (the
    effect's and the values' agree), its secrecy, its step and its buying."""

    def test_strength_module_pieces(self):
        values = top_level(HOLD_VALUES)
        effects = top_level(EFFECTS)
        triggers = top_level(TRIGGERS)
        for h in HOLDINGS:
            with self.subTest(holding=h):
                for v in (f"te_pa_v_{h}", f"te_pa_{h}_ceiling_value", f"te_pa_{h}_base_price", f"te_pa_{h}_base_upkeep",
                          f"te_pa_{h}_in_conn", f"te_pa_{h}_price_value", f"te_pa_{h}_upkeep_value",
                          f"te_pa_{h}_unpaid_quarter"):
                    self.assertRegex(bare(text(HOLD_VALUES)), rf"(?m)^{v} =")
                terms = re.findall(rf"H = {h} T = (\w+)", effects[f"te_pa_ct_terms_{h}"])
                # step 4a adds the grants' term (pv) to the three, in te_crim_pv_values.txt (the Enforcers' from 4b);
                # step 5 the regional blocs' (bloc) to the Rackets, the Pipeline and Bought Officials
                # the owner, 2026-12-19: the posture's (te_pa_ceiling_posture_term) on every holding
                self.assertEqual(len(terms), 5 if h == "cen" else 6)
                self.assertIn("posture", terms)
                for t in terms:
                    self.assertIn(f"te_pa_ct_{h}_{t}_value", {**values, **top_level(PV_VALUES)})
                    self.assertIn(f"te_pa_ct_{h}_{t}_value", values[f"te_pa_{h}_ceiling_value"])
                self.assertIn(f"te_pa_st_hidden_{h}", triggers)
                self.assertRegex(effects["te_crim_quarter"], rf"te_crim_h_quarter = {{ H = {h} ")
                self.assertIn(f"H = {h} ", effects["te_crim_quarter"])
        self.assertIn("always = no", triggers["te_pa_st_hidden_crk"])
        self.assertIn("te_crim_cbo_known", triggers["te_pa_st_hidden_cbo"])

    def test_enforcers_only_when_armed(self):
        values = top_level(HOLD_VALUES)
        self.assertIn("te_crim_v_stage < 3", values["te_pa_ct_cen_stage_value"])

    def test_hidden_officials_stay_off_the_row(self):
        body = top_level(EFFECTS)["te_crim_ca_row_copy"]
        known = body.index("te_crim_cbo_known ?= 1")
        self.assertNotIn("TO = te_pa_r_cbo ", body[:known])

    def test_turn_and_quarter_marks(self):
        ca = text(CA_EFFECTS)
        turn = top_level(CA_EFFECTS)["te_pa_ca_turn"]
        quarter = top_level(CA_EFFECTS)["te_pa_ca_quarter_one"]
        self.assertIn("te_crim_turn = yes", turn)
        self.assertIn("te_crim_quarter = yes", quarter)
        self.assertTrue(ca)


class LedgerTest(unittest.TestCase):
    def test_codes_written_only_here(self):
        for path in (ROOT / "common/scripted_effects").glob("*.txt"):
            src = bare(text(path))
            for code in LEDGER_CODES:
                if re.search(rf"VERB = {code}\b", src):
                    self.assertEqual(path.name, EFFECTS.name, f"{code} in {path.name}")

    def test_each_code_written_rendered_and_tiered(self):
        # step 4a's grant and revoke buttons pass their codes (884-899) from te_crim_sguis.txt, as step 4b's (910-925)
        src = bare(text(EFFECTS)) + bare(text(SGUIS))
        loc = bare(text(CUSTOM_LOC))
        keys = loc_keys()
        probe = text(ROOT / "scripts/generators/gen_ai_probe.py")
        for code in LEDGER_CODES:
            self.assertRegex(src, rf"VERB = {code}\b")
            self.assertIn(f"localization_key = te_pa_ledger_verb_{code}", loc)
            self.assertIn(f"te_pa_ledger_verb_{code}", keys)
            self.assertRegex(probe, rf"\n\s+{code}: \(")

    def test_line_carries_the_flavor(self):
        body = top_level(ROOT / "common/scripted_effects/te_pa_ledger_effects.txt")["te_pa_ledger_actor_fields"]
        self.assertIn("te_pa_l_crim_kind", body)


class FocusKeyTest(unittest.TestCase):
    def test_prefix_by_type(self):
        for name in ("te_pa_ca.gui", "te_pa_window.gui", "te_pa_grants.gui"):
            src = text(ROOT / "gui" / name)
            for m in re.finditer(r"Concatenate\( [^\n]*'te_pa_ca:'", src):
                line = src[m.start():src.index("\n", m.start())]
                self.assertIn("'te_pa_crim:'", line, f"{name}: a container key without the network's prefix")


class PageTest(unittest.TestCase):
    def test_page_keys(self):
        gui = text(ROOT / "gui/te_pa_ca.gui")
        keys = loc_keys()
        for type_name in ("te_pa_ca_page_crim_why", "te_pa_ca_page_crim_states", "te_pa_ca_page_crim_ring",
                          "te_pa_ca_page_crim_holdings"):
            self.assertIn(f"type {type_name} = flowcontainer", gui)
            self.assertIn(f"{type_name} = {{", gui)
        for key in re.findall(r'"(te_pa_ca_(?:page_)?crim_[a-z_]+)"', gui):
            self.assertIn(key, keys)

    def test_row_fields_written(self):
        """Every te_pa_r_crim_* field the loc reads is written by the row copy."""
        body = top_level(EFFECTS)["te_crim_ca_row_copy"]
        keys = loc_keys()
        read = set()
        for k, v in keys.items():
            if k.startswith(("te_pa_ca_crim_", "te_pa_ca_page_crim_", "te_pa_ca_name_3")):
                read.update(re.findall(r"'(te_pa_r_crim_\w+)'", v))
        self.assertTrue(read)
        for field in read:
            self.assertIn(field, body, field)


class GeneratedTest(unittest.TestCase):
    def test_goods_current(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/generators/gen_crim_goods.py"), "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)



class ActionsTest(unittest.TestCase):
    """Step 3a: the state against the network. Exposure at its turn, the Task Force's end and an AI government's use
    at its quarter; the posture and the four actions as buttons (te_crim_sguis.txt) on the page's actions section, each
    checked by a trigger that names its reason and doing what its action effect does; their timed costs."""

    def test_turn_and_quarter(self):
        effects = top_level(EFFECTS)
        effects["te_crim_turn"]
        quarter = effects["te_crim_quarter"]
        self.assertIn("has_variable = te_crim_tf_m", quarter)
        self.assertIn("var:te_crim_cbo_known ?= 1", quarter)
        self.assertIn("is_ai = yes", effects["te_crim_quarter"])

    def test_crackdown(self):
        """A player's Restrained posture acts by itself, each action only with the authority its modifier takes."""
        quarter = top_level(EFFECTS)["te_crim_quarter"]
        body = quarter[quarter.index("var:te_pa_posture ?= -1"):]
        order = [body.index(f"te_crim_sa_{a} = yes") for a in ("purge", "tf", "raid", "pros")]
        self.assertEqual(order, sorted(order))
        self.assertLess(quarter.index("is_ai = yes"), quarter.index("var:te_pa_posture ?= -1"))
        values = bare(text(ACT_VALUES))
        statics = text(ROOT / "common/static_modifiers/extra_modifiers.txt")
        for value, modifier in (("tf_base", "te_crim_task_force"), ("raid_auth", "te_crim_raid"),
                                ("pros_auth", "te_crim_prosecution")):
            with self.subTest(modifier=modifier):
                need = re.search(rf"^te_crim_auto_{value} = (\d+)", values, re.M).group(1)
                cost = re.search(rf"^{modifier} = \{{[^}}]*country_authority_cost_add = (\d+)", statics, re.M).group(1)
                self.assertEqual(need, cost)

    def test_buttons(self):
        sguis = top_level(SGUIS)
        triggers = top_level(TRIGGERS)
        effects = top_level(EFFECTS)
        gui = text(ROOT / "gui/te_pa_ca.gui")
        keys = loc_keys()
        for a in ACTIONS:
            with self.subTest(action=a):
                body = sguis[f"te_crim_sa_{a}_sgui"]
                self.assertIn("ai_is_valid = { always = no }", body)
                self.assertIn(f"te_crim_can_{a} = yes", body)
                self.assertIn(f"te_crim_sa_{a} = yes", body)
                self.assertIn("te_crim_act_ours = yes", triggers[f"te_crim_can_{a}"])
                self.assertIn(f"te_crim_sa_{a}", effects)
                self.assertIn("te_pa_row_sync = yes", effects[f"te_crim_sa_{a}"])
                self.assertIn(f"GetScriptedGui('te_crim_sa_{a}_sgui')", gui)
                for key in (f"te_crim_{a}_btn", f"te_crim_{a}_btn_tt", f"te_crim_{a}_does_tt"):
                    self.assertIn(key, keys)
        for p in POSTURES:
            with self.subTest(posture=p):
                self.assertIn(f"te_crim_posture_{p}_sgui", sguis)
                self.assertIn(f"GetScriptedGui('te_crim_posture_{p}_sgui')", gui)
                self.assertIn(f"te_crim_posture_{p}_does_tt", keys)
        for name in re.findall(r"text = (te_crim_\w+_tt)", bare(text(TRIGGERS))):
            self.assertIn(name, keys)

    def test_timed_costs(self):
        effects = top_level(EFFECTS)
        statics = text(ROOT / "common/static_modifiers/extra_modifiers.txt")
        keys = loc_keys()
        for name, site in TIMED.items():
            with self.subTest(modifier=name):
                self.assertRegex(effects[site], rf"add_modifier = {{ name = {name} months = \d+")
                self.assertRegex(statics, rf"\n{name} = \{{")
                self.assertIn(name, keys)
                self.assertIn(f"{name}_desc", keys)

    def test_justice_term_in_opportunity(self):
        terms = top_level(EFFECTS)["te_crim_terms"]
        self.assertIn("add = var:te_crim_o_justice", terms)
        self.assertIn("te_pa_r_crim_o_justice", text(ROOT / "localization/english/te_miscellaneous_l_english.yml"))


class MovesTest(unittest.TestCase):
    """Step 3b: the network's own moves. A verb a year by its aim and a declared move at its turn, after its aim;
    the secret verbs written with KNOWN 0; the three rare events fired from their causes, guarded, each with a
    picture, a default option and their modifiers named and defined."""

    def test_turn_order(self):
        turn = top_level(EFFECTS)["te_crim_turn"]
        self.assertLess(turn.index("te_crim_aim_pick"), turn.index("te_crim_verb"))

    def test_secret_verbs(self):
        effects = top_level(EFFECTS)
        verb = effects["te_crim_verb"]
        for code in (879, 881):
            self.assertIn(f"te_crim_ledger_secret = {{ VERB = {code} }}", verb)
        self.assertIn("KNOWN = 0", effects["te_crim_ledger_secret"])
        self.assertIn("USE = secret", verb)

    def test_skim_reads_the_headquarters(self):
        skim = top_level(EFFECTS)["te_crim_verb"]
        self.assertIn("te_pa_hq_state", skim)
        self.assertIn("has_variable = te_crim_in", skim)

    def test_events_fired_and_guarded(self):
        effects = top_level(EFFECTS)
        self.assertIn("te_crim_ev_fire = { N = 1 }", effects["te_crim_sa_raid"])
        self.assertIn("te_crim_ev_fire = { N = 2 }", effects["te_crim_found_check"])
        self.assertIn("te_crim_ev_fire = { N = 3 }", effects["te_crim_turn"])
        self.assertIn("te_crim_ev_ready", effects["te_crim_ev_fire"])
        src = text(CRIM_EVENTS)
        statics = text(ROOT / "common/static_modifiers/extra_modifiers.txt")
        keys = loc_keys()
        for n in (1, 2, 3):
            with self.subTest(event=n):
                body = src[src.index(f"te_crim.{n} = {{"):]
                body = body[: body.index("\nte_crim.", 1)] if f"te_crim.{n + 1} = {{" in body else body
                self.assertIn("event_image", body)
                self.assertIn("te_pa_on = yes", body)
                self.assertEqual(body.count("default_option = yes"), 1)
                for suffix in ("t", "d", "f", "a", "b"):
                    self.assertIn(f"te_crim.{n}.{suffix}", keys)
        for name in re.findall(r"add_modifier = \{ name = (te_crim_\w+)", src):
            self.assertRegex(statics, rf"\n{name} = \{{")
            self.assertIn(name, keys)
            self.assertIn(f"{name}_desc", keys)


class MapRoomTest(unittest.TestCase):
    """Step 3c: the Map Room's Illicit Activity map (104) reads only the marks the state pulse puts on a state its
    owner's network works, and the network's page opens it."""

    def test_pulse_marks_the_seat_and_located(self):
        pulse = top_level(EFFECTS)["te_crim_state_pulse"]
        for var in ("te_crim_seat_m", "te_crim_loc_m"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", pulse)
            self.assertIn(f"set_variable = {{ name = {var} value = 1 }}", pulse)

    def test_map_reads_the_marks(self):
        room = text(ROOT / "common/journal_entries/te_journal_maps.txt")
        self.assertRegex(room, r"te_jmap_selector = 104\s+has_variable = te_crim_rk_m\s*\}")
        self.assertRegex(room, r"te_jmap_selector = 104\s+te_jmap_in_area = yes\s+has_variable = te_crim_loc_m")
        # never its Bought Officials (spec § 4's map: secrecy holds on the map)
        self.assertNotIn("cbo", room[room.index("te_jmap_selector = 104"):])
        picks = text(ROOT / "scripts/generators/gen_journal_map_picks.py")
        self.assertIn('dict(key="illicit_activity", sel=104, gate="te_pa_on = yes")', picks)

    def test_page_map_button(self):
        page = text(ROOT / "gui/te_pa_ca.gui")
        widgets = text(ROOT / "gui/te_map_widgets.gui")
        self.assertIn("te_jmap_crim_map_button = {}", page)
        self.assertIn("te_jmap_pick_illicit_activity_sgui", widgets)
        self.assertIn("te_jmap_crim_button_tt", loc_keys())


if __name__ == "__main__":
    unittest.main()
