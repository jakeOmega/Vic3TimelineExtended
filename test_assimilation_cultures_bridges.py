"""The assimilation cultures' bridges, and the one-time repair for a game played before them.

Docs: docs/systems/mod_systems/assimilation_cultures.md, "The Bridges" (owner, 2026-11-29). Vanilla's heritage groups
cut through peoples who have long lived on the same land. Across an OPEN PAIR of groups (te_hc_open_pair), a culture
that shares a homeland state the country holds with one of its primary cultures is bridged: under Hybrid Cultures and
None its pops join the state's host at the full rate, with no Bodily Autonomy law and no language step. Never a slave
pop, never under Ancestral Citizenship's block, and under Unrestricted (where every pop already joins the host) no
list is made. The bridged cultures are kept in the country's variable list te_hc_bridged for the length of one pass.

The pairs left closed are the ones whose shared homelands come from settlement or slavery. The data test holds the
two lists to the base game: every pair of groups with a shared homeland state in vanilla's start is in one of them,
so a patch that adds a pair gets a decision.

The repair (TEMPORARY) joins the pops of two hybrids (Greek-speaking Middle Eastern, Oghuz-speaking European) to
their state's host, whole. It runs once a game from the monthly pulse and shows each player the notice
te_debug_hc.2; te_debug_hc.1 runs it again from the console.

The script runs through test_assimilation_cultures_pass.py's interpreter, over stub worlds.

Run: python3 -m pytest test_assimilation_cultures_bridges.py
"""

import itertools
import re
import unittest

import test_assimilation_cultures_pass as tp
from test_assimilation_cultures_pass import (
    CROSS_STEP, GROUPS, ROOT, STEP, Interp, Script, World, body_text, code, conversions_of, country_modifiers,
    named_cultures, read, script, top_level, vanilla_parsed,
)

DEBUG_EFFECTS = ROOT / "common/scripted_effects/te_debug_hc_effects.txt"
DEBUG_EVENTS = ROOT / "events/te_debug_hc_events.txt"
DEBUG_ON_ACTIONS = ROOT / "common/on_actions/te_debug_hc_on_actions.txt"
LIST = "te_hc_bridged"


def pair(a, b):
    return frozenset((a, b))


# The owner's rulings of 2026-11-29. Open: old neighbors.
OPEN = {
    pair("european", "middle_eastern"),          # Greek, Bulgarian, Armenian with Turkish, Kurdish, Azerbaijani
    pair("middle_eastern", "central_asian"),     # Uzbek and Hazara with Tajik, Turkmen with Persian
    pair("african", "middle_eastern"),           # Sudanese and Haratin with Bedouin and Bidan, the Sahel with Tuareg
    pair("east_asian", "north_asian"),           # Han with Manchu and Mongol, Japanese with Ainu
    pair("east_asian", "southeast_asian"),       # Han and Yi with Zhuang
    pair("east_asian", "south_asian"),           # Tibetan with Kashmiri and Nepali
    pair("south_asian", "southeast_asian"),      # Assamese and Bengali with Manipuri and Naga
    pair("middle_eastern", "south_asian"),       # Pathan with Hindustani
    pair("central_asian", "north_asian"),        # Uighur with Mongol
}
# Closed, though the base game has homeland states shared across them: settlement and slavery.
CLOSED = {
    pair("european", "indigenous_american"),
    pair("african", "european"),
    pair("african", "indigenous_american"),
    pair("european", "north_asian"),             # Russians in Siberia
    pair("european", "indigenous_oceanic"),
    pair("east_asian", "indigenous_oceanic"),    # Formosa
    pair("indigenous_american", "north_asian"),  # Inuit and Chukchi in Kamchatka
}


def script_pairs():
    """The pairs te_hc_open_pair lists, as written: [(A, B, OTHER)]."""
    body = script().body("trigger", "te_hc_open_pair", {"OTHER": "x"})
    assert len(body) == 1 and body[0].key == "OR", body
    out = []
    for n in body[0].children:
        assert n.key == "te_hc_bridge_pair", n
        args = {c.key: c.value for c in n.children}
        assert set(args) == {"A", "B", "OTHER"}, n
        out.append((args["A"], args["B"], args["OTHER"]))
    return out


def vanilla_shared_pairs():
    """{pair of heritage groups: {(culture, culture), ...}} for every two cultures of different groups that share a
    homeland state in the base game's start."""
    data = vanilla_parsed.load(str(ROOT / "vanilla_parsed")).data
    traits = data["Discrimination Traits"]
    group = {}
    for key, entry in data["Cultures"].items():
        body = entry[1]
        if "heritage" in body:
            group[key] = traits[body["heritage"][1]][1]["trait_group"][1][len("heritage_group_"):]
    out = {}
    for states in vanilla_parsed.load_state_history(str(ROOT / "vanilla_parsed")).values():
        for record in states.values():
            for a, b in itertools.combinations(sorted(record.get("homelands", [])), 2):
                if a in group and b in group and group[a] != group[b]:
                    out.setdefault(pair(group[a], group[b]), set()).add((a, b))
    return out


class OpenPairsTest(unittest.TestCase):
    def test_the_script_lists_the_open_pairs_once_each(self):
        written = script_pairs()
        self.assertEqual({pair(a, b) for a, b, _ in written}, OPEN)
        self.assertEqual(len(written), len(OPEN))
        for a, b, other in written:
            self.assertEqual(other, "x", "each line hands the caller's $OTHER$ on")
            self.assertIn(a, GROUPS)
            self.assertIn(b, GROUPS)
            self.assertNotEqual(a, b)

    def test_a_pair_holds_both_ways_and_no_other_pair_does(self):
        w = World()
        for g in GROUPS:
            w.culture(f"C_{g}", g, f"l_{g}")
        for a in GROUPS:
            for b in GROUPS:
                interp = Interp(script(), w, saved={"other": f"C_{b}"})
                got = interp.trigger("te_hc_open_pair", [f"C_{a}"], {"OTHER": "other"})
                self.assertEqual(got, pair(a, b) in OPEN, (a, b))

    def test_every_shared_homeland_pair_of_the_base_game_is_ruled_on(self):
        shared = vanilla_shared_pairs()
        self.assertFalse(OPEN & CLOSED)
        self.assertEqual(set(shared), OPEN | CLOSED,
                         "a pair of heritage groups shares a homeland state in the base game and is in neither list "
                         "(or a listed pair shares none any more): rule on it in te_hc_open_pair and here")

    def test_the_cases_the_owner_named(self):
        shared = vanilla_shared_pairs()
        self.assertIn(("greek", "turkish"), shared[pair("european", "middle_eastern")])
        self.assertIn(("han", "manchu"), shared[pair("east_asian", "north_asian")])
        # Afro-American with Dixie, and a settler with an indigenous people, stay behind the wall.
        self.assertIn(("afro_american", "dixie"), shared[pair("african", "european")])
        self.assertIn(pair("african", "european"), CLOSED)
        self.assertIn(pair("european", "indigenous_american"), CLOSED)

    def test_the_bridge_names_no_culture(self):
        text = " ".join(body_text(tp.TRIGGERS, name) for name in
                        ("te_hc_bridge_pair", "te_hc_open_pair", "te_hc_culture_bridged", "te_hc_pop_bridged"))
        text += " " + body_text(tp.EFFECTS, "te_hc_find_bridged") + " " + body_text(tp.EFFECTS, "te_hc_clear_bridged")
        self.assertNotIn("cu:", text)
        self.assertEqual(named_cultures(text.replace("$", "")), set())


# ---------------------------------------------------------------------------------------------------------------
# The pass
# ---------------------------------------------------------------------------------------------------------------

def _save_targets(interp, stack, args):
    # As the generated ladder: a hybrid of the host's language for every group.
    state = interp.ent(stack[-1])
    for group in GROUPS:
        interp.saved[f"te_hc_t_{group}"] = f"HYB_{group}_{state.id}"
    interp.locals["te_hc_has_targets"] = 1


def bridge_world(mode=1, blocked=0, cross=0.0, held=True, greeks=True):
    """A country whose one primary culture is TURK (Middle Eastern), with its capital S_ANK. R_A is a homeland of
    TURK and GREEK; the country holds it (S_A) when `held`, else OTHER does. In S_ANK, outside every homeland but
    TURK's, live:

      P_GREEK   European; shares R_A with TURK: bridged when the country holds S_A
      P_SLAVE   the same culture, a slave pop
      P_SERB    European; no homeland shared with TURK
      P_BULG    European; shares R_B with TURK, which OTHER holds
      P_NAHUA   Indigenous American; shares R_A with TURK, but the pair is closed
      P_UZBEK   Central Asian; shares R_A with TURK across a second open pair
    ARMN (European, R_A) is listed for the country with nobody in it. P_HOME is a Greek pop in S_A, its homeland."""
    w = World(mode=mode)
    w.culture("TURK", "middle_eastern", "l_turk", homelands={"R_A", "R_ANK", "R_B"})
    w.culture("GREEK", "european", "l_greek", homelands={"R_A", "R_ATT"})
    w.culture("SERB", "european", "l_serb", homelands={"R_SRB"})
    w.culture("BULG", "european", "l_bulg", homelands={"R_B"})
    w.culture("NAHUA", "indigenous_american", "l_nahua", homelands={"R_A"})
    w.culture("UZBEK", "central_asian", "l_uzbek", homelands={"R_A"})
    w.culture("ARMN", "european", "l_armn", homelands={"R_A"})
    living = ["TURK", "SERB", "BULG", "NAHUA", "UZBEK"] + (["GREEK"] if greeks else [])
    w.country("OWNER", ["TURK"], capital="S_ANK", modifiers=country_modifiers(blocked, cross),
              cultures=living + ["ARMN"])
    w.country("OTHER", [])
    w.state("S_ANK", "OWNER", region="R_ANK")
    w.state("S_A", "OWNER" if held else "OTHER", region="R_A")
    w.state("S_B", "OTHER", region="R_B")
    for sid in ("S_ANK", "S_A"):
        for g in GROUPS:
            w.culture(f"HYB_{g}_{sid}", g, "l_turk")
    w.pop("P_TURK", "S_ANK", "TURK")
    if greeks:
        w.pop("P_GREEK", "S_ANK", "GREEK")
        w.pop("P_SLAVE", "S_ANK", "GREEK", slave=True)
        w.pop("P_HOME", "S_A", "GREEK")
    w.pop("P_SERB", "S_ANK", "SERB")
    w.pop("P_BULG", "S_ANK", "BULG")
    w.pop("P_NAHUA", "S_ANK", "NAHUA")
    w.pop("P_UZBEK", "S_ANK", "UZBEK")
    w.pop("P_ARMN", "S_B", "ARMN")
    return w


def run_pass(world, rate=0.024, stale=None):
    cross = world.ents["OWNER"].modifiers[tp.SHARE]
    interp = Interp(script(), world, effects={"te_hcg_save_targets": _save_targets},
                    values={"te_hc_pop_rate": rate, STEP: rate, CROSS_STEP: rate * cross})
    if stale is not None:
        interp.lists[("OWNER", LIST)] = list(stale)
    interp.run_effect("te_hc_yearly_country", ["OWNER"])
    return interp


HOST = ("scope:te_hc_host", STEP)
HOST_AT_SHARE = ("scope:te_hc_host", CROSS_STEP)


def hybrid(group):
    return (f"scope:te_hc_t_{group}", STEP)


class BridgedCultureTest(unittest.TestCase):
    """te_hc_find_bridged on its own (country scope)."""

    def bridged(self, world):
        interp = Interp(script(), world, saved={"te_hc_owner": "OWNER"}, locals_={"te_hc_has_bridged": 0})
        interp.run_effect("te_hc_find_bridged", ["OWNER"])
        return interp.lists.get(("OWNER", LIST), []), interp.locals["te_hc_has_bridged"]

    def test_an_open_pair_and_a_shared_homeland_the_country_holds(self):
        # GREEK and UZBEK: across an open pair from TURK, sharing the held R_A. Not SERB (no shared homeland), BULG
        # (the shared homeland is another country's), NAHUA (a closed pair) or ARMN (nobody in the country).
        self.assertEqual(self.bridged(bridge_world()), (["UZBEK", "GREEK"], 1))

    def test_no_bridge_without_the_shared_homeland_in_the_country(self):
        self.assertEqual(self.bridged(bridge_world(held=False)), ([], 0))

    def test_a_primary_culture_with_nobody_left_still_bridges(self):
        w = bridge_world()
        w.ents["S_ANK"].pops.remove("P_TURK")
        del w.ents["P_TURK"]
        self.assertEqual(self.bridged(w), (["UZBEK", "GREEK"], 1))

    def test_a_culture_of_a_primary_cultures_group_is_not_listed(self):
        w = bridge_world()
        w.culture("KURD", "middle_eastern", "l_kurd", homelands={"R_A"})
        w.ents["OWNER"].cultures.append("KURD")
        w.pop("P_KURD", "S_ANK", "KURD")
        self.assertNotIn("KURD", self.bridged(w)[0])

    def test_the_pair_is_tested_before_the_states_are_walked(self):
        # A culture across no open pair from a primary culture costs no walk of the country's states.
        w = bridge_world(greeks=False)
        w.ents["OWNER"].cultures.remove("UZBEK")
        w.ents["S_ANK"].pops.remove("P_UZBEK")
        del w.ents["P_UZBEK"]
        interp = Interp(script(), w, saved={"te_hc_owner": "OWNER"}, locals_={"te_hc_has_bridged": 0})
        interp.run_effect("te_hc_find_bridged", ["OWNER"])
        stacks = [stack for key, _, _, stack in interp.walks if key == "any_scope_state"]
        # SERB and BULG are European, across an open pair from TURK, and live in the country: they reach the walk.
        self.assertTrue([s for s in stacks if "SERB" in s])
        # NAHUA is across a closed pair, and ARMN has nobody in the country (asked before the bridge is).
        self.assertFalse([s for s in stacks if "NAHUA" in s or "ARMN" in s])


class BridgePassTest(unittest.TestCase):
    def conversions(self, interp):
        return {pop: conversions_of(interp, pop) for pop in
                ("P_GREEK", "P_SLAVE", "P_HOME", "P_SERB", "P_BULG", "P_NAHUA", "P_UZBEK", "P_TURK")}

    def assert_host_is_the_turks(self, interp):
        for pop, target, saved, _ in interp.conversions:
            if target == "scope:te_hc_host":
                self.assertEqual(saved, "TURK", pop)

    def test_hybrid_cultures_a_bridged_pop_joins_the_host_and_the_rest_take_the_language_step(self):
        for cross in (0.0, 0.5):
            with self.subTest(cross=cross):
                interp = run_pass(bridge_world(mode=1, cross=cross))
                self.assertEqual(self.conversions(interp), {
                    "P_GREEK": [HOST], "P_UZBEK": [HOST],
                    "P_SLAVE": [hybrid("european")],            # a slave never joins the host
                    "P_HOME": [],                               # nobody assimilates in a homeland
                    "P_SERB": [hybrid("european")], "P_BULG": [hybrid("european")],
                    "P_NAHUA": [hybrid("indigenous_american")],
                    "P_TURK": [],
                })
                self.assert_host_is_the_turks(interp)

    def test_hybrid_cultures_without_the_shared_homeland_nobody_is_bridged(self):
        interp = run_pass(bridge_world(mode=1, held=False))
        self.assertEqual(conversions_of(interp, "P_GREEK"), [hybrid("european")])
        self.assertEqual(conversions_of(interp, "P_UZBEK"), [hybrid("central_asian")])

    def test_none_a_bridged_pop_joins_the_host_with_no_law(self):
        interp = run_pass(bridge_world(mode=3, cross=0.0))
        self.assertEqual(self.conversions(interp), {
            "P_GREEK": [HOST], "P_UZBEK": [HOST], "P_SLAVE": [], "P_HOME": [], "P_SERB": [], "P_BULG": [],
            "P_NAHUA": [], "P_TURK": [],
        })
        self.assert_host_is_the_turks(interp)

    def test_none_with_a_law_the_bridged_pop_is_at_the_full_rate_and_the_rest_at_the_share(self):
        interp = run_pass(bridge_world(mode=3, cross=0.5))
        got = self.conversions(interp)
        self.assertEqual(got["P_GREEK"], [HOST])
        self.assertEqual(got["P_SERB"], [HOST_AT_SHARE])
        self.assertEqual(got["P_NAHUA"], [HOST_AT_SHARE])
        self.assertEqual(got["P_SLAVE"], [])

    def test_none_with_no_law_and_no_bridge_walks_no_state(self):
        interp = run_pass(bridge_world(mode=3, cross=0.0, held=False))
        self.assertEqual(interp.conversions, [])
        self.assertNotIn("te_hc_state_pass", [name for name, _ in interp.calls])

    def test_unrestricted_makes_no_list_and_converts_as_before(self):
        interp = run_pass(bridge_world(mode=2))
        self.assertNotIn("te_hc_find_bridged", [name for name, _ in interp.calls])
        got = self.conversions(interp)
        for pop in ("P_GREEK", "P_SERB", "P_BULG", "P_NAHUA", "P_UZBEK"):
            self.assertEqual(got[pop], [HOST], pop)
        self.assertEqual(got["P_SLAVE"], [])

    def test_the_block_closes_the_bridge(self):
        # Ancestral Citizenship: no pop joins a culture of another heritage group. The language step still runs.
        interp = run_pass(bridge_world(mode=1, blocked=1, cross=1.0))
        self.assertNotIn("te_hc_find_bridged", [name for name, _ in interp.calls])
        self.assertEqual(conversions_of(interp, "P_GREEK"), [hybrid("european")])
        interp = run_pass(bridge_world(mode=3, blocked=1, cross=1.0))
        self.assertEqual(interp.conversions, [])

    def test_a_rate_of_zero_converts_nobody(self):
        self.assertEqual(run_pass(bridge_world(mode=1), rate=0.0).conversions, [])

    def test_the_list_lasts_one_pass(self):
        for mode, blocked in ((1, 0), (2, 0), (3, 0), (1, 1)):
            with self.subTest(mode=mode, blocked=blocked):
                # A list left by an earlier pass (there should be none) is emptied before anything reads it.
                interp = run_pass(bridge_world(mode=mode, blocked=blocked), stale=["SERB"])
                self.assertEqual(interp.lists, {})
                if mode == 1:
                    self.assertEqual(conversions_of(interp, "P_SERB"), [hybrid("european")])

    def test_a_bridged_pop_takes_one_step_a_year(self):
        interp = run_pass(bridge_world(mode=1, cross=1.0))
        for pop in ("P_GREEK", "P_UZBEK"):
            self.assertEqual(len(conversions_of(interp, pop)), 1, pop)

    def test_the_bridge_comes_first_and_reads_its_flag(self):
        body = tp.words(body_text(tp.EFFECTS, "te_hc_convert_pop"))
        bridge = body.index("te_hc_pop_bridged = yes")
        self.assertLess(bridge, body.index("te_hc_language_step"))
        self.assertIn("limit = { local_var:te_hc_has_bridged = 1 te_hc_pop_bridged = yes }", body)
        # The flag is set to 0 before the list is cleared or made, in every country.
        country = tp.words(body_text(tp.EFFECTS, "te_hc_yearly_country"))
        self.assertLess(country.index("name = te_hc_has_bridged value = 0"), country.index("te_hc_find_bridged = yes"))
        self.assertEqual(country.count("te_hc_clear_bridged = yes"), 2)


# ---------------------------------------------------------------------------------------------------------------
# The one-time repair (TEMPORARY: delete with events/te_debug_hc_events.txt)
# ---------------------------------------------------------------------------------------------------------------

class FixScript(Script):
    def __init__(self):
        super().__init__()
        self.effects = dict(self.effects, **top_level(DEBUG_EFFECTS))


def fix_world():
    """GRC (primary GREEK), TUR (primary TURK) and ANC (primary GREEK, under Ancestral Citizenship's block), each
    with one state holding a pop of the primary culture and pops of the two hybrids the repair takes (GME: Greek
    language, Middle Eastern diaspora heritage; TEU: Oghuz language, European diaspora heritage) and of one it does
    not (GAF: Greek language, the African diaspora heritage)."""
    w = World(mode=1)
    w.culture("GREEK", "european", "greek", homelands={"R_GRC"})
    w.culture("TURK", "middle_eastern", "oghuz", homelands={"R_TUR"})
    w.culture("GME", "middle_eastern", "greek", heritage="heritage_hc_middle_eastern")
    w.culture("TEU", "european", "oghuz", heritage="heritage_hc_european")
    w.culture("GAF", "african", "greek", heritage="heritage_african_diaspora")
    for tag, primary, blocked in (("GRC", "GREEK", 0), ("TUR", "TURK", 0), ("ANC", "GREEK", 1)):
        w.country(tag, [primary], capital=f"S_{tag}", modifiers=country_modifiers(blocked=blocked))
        w.state(f"S_{tag}", tag, region=f"R_{tag}")
        w.state(f"U_{tag}", tag, region=f"R_U_{tag}", incorporated=False)
        w.pop(f"{tag}_OWN", f"S_{tag}", primary)
        for hyb in ("GME", "TEU", "GAF"):
            w.pop(f"{tag}_{hyb}", f"S_{tag}", hyb)
        w.pop(f"{tag}_GME_SLAVE", f"S_{tag}", "GME", slave=True)
        w.pop(f"{tag}_GME_UNINC", f"U_{tag}", "GME")
    return w


class RepairTest(unittest.TestCase):
    def test_the_two_hybrids_join_their_host_whole(self):
        world = fix_world()
        interp = Interp(FixScript(), world)
        for tag in ("GRC", "TUR", "ANC"):
            interp.run_effect("te_hc_debug_fix_country", [tag])
        got = {pop: (saved, value) for pop, target, saved, value in interp.conversions}
        self.assertEqual(got, {"GRC_GME": ("GREEK", "1"), "TUR_TEU": ("TURK", "1")})
        self.assertEqual({target for _, target, _, _ in interp.conversions}, {"scope:te_hc_host"})

    def test_the_repair_names_no_culture_and_reads_no_rule(self):
        text = code(DEBUG_EFFECTS)
        self.assertNotIn("cu:", text)
        self.assertEqual(named_cultures(text), set())
        self.assertNotIn("has_game_rule", text + code(DEBUG_EVENTS))
        self.assertNotIn("te_hc_mode", text)

    def test_the_repair_runs_once_a_game_from_the_monthly_pulse(self):
        hook = tp.words(code(DEBUG_ON_ACTIONS))
        self.assertIn("on_monthly_pulse = { on_actions = { te_hc_debug_fix_on_action } }", hook)
        self.assertIn("te_hc_debug_fix_on_action = { effect = { te_hc_debug_fix_once = yes } }", hook)
        once = tp.words(top_level(DEBUG_EFFECTS)["te_hc_debug_fix_once"][1])
        # Everything sits behind the latch, and the latch is set before the work and the notice.
        self.assertTrue(once.startswith("if = { limit = { NOT = { has_global_variable = te_hc_fix_done } }"), once)
        order = [once.index(part) for part in (
            "set_global_variable = { name = te_hc_fix_done value = yes }", "te_hc_debug_fix_world = yes",
            "every_country = { limit = { is_player = yes } trigger_event = { id = te_debug_hc.2 popup = yes } }")]
        self.assertEqual(order, sorted(order))
        self.assertEqual(once.count("if ="), 1)
        # Nothing else sets or clears the latch.
        self.assertEqual(code(DEBUG_EFFECTS).count("te_hc_fix_done"), 2)

    def test_the_world_repair_counts_then_runs_every_country_then_logs(self):
        world = tp.words(top_level(DEBUG_EFFECTS)["te_hc_debug_fix_world"][1])
        order = [world.index(part) for part in ("set_global_variable = { name = te_hc_fix_pops value = 0 }",
                                               "every_country = { te_hc_debug_fix_country = yes }",
                                               "debug_log = \"TE_HC_FIX")]
        self.assertEqual(order, sorted(order))
        # The count stays: the notice prints it.
        self.assertNotIn("remove_global_variable", code(DEBUG_EFFECTS) + code(DEBUG_EVENTS))
        country = top_level(DEBUG_EFFECTS)["te_hc_debug_fix_country"][1]
        self.assertEqual(country.count("change_global_variable = { name = te_hc_fix_pops add = 1 }"), 1)

    def test_the_console_event_and_the_notice(self):
        text = read(DEBUG_EVENTS)
        self.assertRegex(text, r"(?m)^namespace = te_debug_hc$")
        self.assertRegex(text, r"(?m)^te_debug_hc\.1 = \{ # REVIEWED \d{4}-\d{2}-\d{2}: console-only")
        events = top_level(DEBUG_EVENTS)
        console, notice = tp.words(events["te_debug_hc.1"][1]), tp.words(events["te_debug_hc.2"][1])
        self.assertIn("hidden = yes", console)
        self.assertIn("immediate = { te_hc_debug_fix_world = yes trigger_event = { id = te_debug_hc.2 popup = yes } }",
                      console)
        # The notice: visible, with a picture, no trigger (it is fired undelayed) and nothing that runs script.
        self.assertNotIn("hidden", notice)
        self.assertIn("event_image", notice)
        for word in ("trigger =", "immediate", "te_hc_"):
            self.assertNotIn(word, notice)
        loc = read(ROOT / "localization/english/te_events_l_english.yml")
        for suffix in ("t", "d", "f", "a"):
            self.assertIn(f"te_debug_hc.2.{suffix}", notice)
            self.assertRegex(loc, rf"(?m)^ te_debug_hc\.2\.{suffix}:0 \"")
        self.assertIn("GetGlobalVariable('te_hc_fix_pops')", loc)
        # Only the repair's own files fire these events.
        own = {DEBUG_EVENTS, DEBUG_EFFECTS}
        for root in ("common", "events"):
            for path in sorted((ROOT / root).rglob("*.txt")):
                if path not in own:
                    self.assertNotIn("te_debug_hc.", code(path), path)


if __name__ == "__main__":
    unittest.main()
