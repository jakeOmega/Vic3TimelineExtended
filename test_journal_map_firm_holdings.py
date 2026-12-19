"""The Map Room's One Firm map (selector 93, 2026-12-07; idea 2 of F5 of that day's play-test feedback).

One firm's holdings, chosen from its page in the Private Actors window. A paint reaches no firm, so the click and the
monthly pulse mark the firm's states (te_jmap_fp_store, te_journal_map_effects.txt) and the paint and the hover ask
only those states' own variables. These tests hold the pieces together: the pick that greys until a firm is chosen,
the page's button, the store, the paint and its stripes, the hover and its loc, and the self-check.
docs/systems/mod_systems/journal_map_modes.md § The Systems' Maps, "One firm's holdings".
"""
import os
import re
import sys
import unittest

import test_journal_map_modes as jm
from gui_test_helpers import _strip_comments, pa_gui

SEL = 93
SECTION = "One firm's holdings"
# The kinds in the paint's order (te_jmap_fp_lead): its number, its state variable's suffix and its color's.
KINDS = ((2, "cn"), (3, "lab"), (4, "town"), (5, "found"), (6, "rhq"))


def effects_section():
    """The effects file's One Firm section, comments removed."""
    text = jm.code(jm.EFFECTS)
    start = jm.read(jm.EFFECTS).index(SECTION)
    # the code() copy keeps line breaks, so the same line number starts the section there
    line = jm.read(jm.EFFECTS)[:start].count("\n")
    return "\n".join(text.splitlines()[line:])


def defn(text, key):
    """The body of the top-level definition `key = { ... }` (at a line's start), not of a call."""
    m = re.search(r"^" + re.escape(key) + r"\s*=\s*\{", text, re.M)
    return jm.block(text[m.start():], key)


def picks_module():
    sys.path.insert(0, os.path.join(jm.REPO, "scripts", "generators"))
    import gen_journal_map_picks as picks
    return picks


class PickTest(unittest.TestCase):
    def test_the_row_waits_for_a_firm(self):
        picks = picks_module()
        row = next(m for m in picks.MAPS if m["key"] == "firm_holdings")
        self.assertEqual((row["sel"], row["gate"], row["ready"]), (SEL, "te_pa_on = yes", "te_jmap_fp_ready = 1"))
        # beside Concessions, a row of their own, which hides with the rule
        economy = next(g for g in picks.GROUPS if g["key"] == "economy")
        self.assertIn(["concessions", "firm_holdings", "firm_leads"], economy["rows"])

    def test_the_scripted_gui_is_invalid_until_ready(self):
        body = " ".join(jm.block(jm.code(jm.PICK_SGUIS), "te_jmap_pick_firm_holdings_sgui").split())
        self.assertIn("is_valid = { NOT = { te_jmap_selector = 93 } te_jmap_fp_ready = 1 }", body)
        self.assertIn("te_jmap_set_selector = { SEL = 93 }", body)

    def test_the_button_greys_rather_than_drawing_pressed(self):
        gui = jm.code(jm.PICKS_GUI)
        m = re.search(r'te_jmap_pick_button\s*=\s*\{\s*text = "te_jmap_pick_firm_holdings"', gui)
        body = jm.enclosing(gui, m.end())
        down = "EqualTo_CFixedPoint( GetPlayer.MakeScope.ScriptValue('te_jmap_selector'), '(CFixedPoint)93' )"
        self.assertIn(f'down = "[{down}]"', body)
        self.assertIn(f'enabled = "[Or( {down}, GetScriptedGui(\'te_jmap_pick_firm_holdings_sgui\').IsValid(', body)
        # every other pick still draws pressed from its own is_valid
        concessions = jm.enclosing(gui, gui.index('text = "te_jmap_pick_concessions"'))
        self.assertIn("down = \"[Not( GetScriptedGui('te_jmap_pick_concessions_sgui').IsValid(", concessions)
        self.assertNotIn("enabled =", concessions)

    def test_ready_reads_the_firm_and_the_rule(self):
        body = " ".join(jm.block(jm.code(jm.VALUES), "te_jmap_fp_ready").split())
        self.assertIn("te_pa_on = yes global_var:te_jmap_fp_firm ?= { te_jmap_fp_is_firm = yes }", body)
        firm = " ".join(jm.block(jm.code(jm.TRIGGERS), "te_jmap_fp_is_firm").split())
        self.assertEqual(firm, "has_variable = te_pa_init NOT = { te_pa_is_ma = yes }")


class PageButtonTest(unittest.TestCase):
    def test_the_choice_then_the_pick(self):
        body = " ".join(jm.block(jm.code(jm.SGUIS), "te_jmap_fp_choose_sgui").split())
        self.assertIn("saved_scopes = { te_pa_row }", body)
        self.assertIn("ai_is_valid = { always = no }", body)
        effect = jm.block(body, "effect")
        self.assertLess(effect.index("te_jmap_fp_choose = yes"), effect.index("te_jmap_set_selector = { SEL = 93 }"))
        choose = " ".join(defn(effects_section(), "te_jmap_fp_choose").split())
        self.assertIn("scope:te_pa_row ?= { var:te_pa_r_firm ?= {", choose)
        self.assertIn("set_global_variable = { name = te_jmap_fp_firm value = this }", choose)
        self.assertIn("owner ?= { set_global_variable = { name = te_jmap_fp_home value = this } }", choose)

    def test_the_button_opens_the_room_and_closes_the_window_last(self):
        body = jm.block(jm.code(jm.WIDGETS), "te_jmap_fp_map_button")
        self.assertIn("using = te_own_country_only", body)
        self.assertIn('visible = "[Not( GetMetaPlayer.IsObserver )]"', body)
        clicks = re.findall(r'onclick = "\[(.*?)\]"', body)
        self.assertEqual(len(clicks), 4)
        self.assertIn("te_je_see_through", clicks[0])
        self.assertIn("GetScriptedGui('te_jmap_fp_choose_sgui').Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
                      ".AddScope( 'te_pa_row', ScriptContainer.MakeScope ).End )", clicks[1])
        self.assertIn("OpenJournalEntryPanel", clicks[2])
        self.assertEqual(clicks[3], "GetVariableSystem.Clear('te_popup')")
        self.assertIn("datacontext = \"[GetPlayerJournalEntry('je_te_map_room')]\"", body)

    def test_it_sits_in_the_page_head_beside_the_name(self):
        widgets = _strip_comments(pa_gui())
        head = jm.block(widgets[widgets.index("type te_pa_page_header"):], "te_pa_page_header")
        self.assertIn("te_jmap_fp_map_button = {}", head)
        # the name leaves the button its 29 and 8 between: 48 + 395 + 8 + 29 = 480
        self.assertIn("maximumsize = { 395 44 }", head)


class StoreTest(unittest.TestCase):
    def test_a_pick_of_93_stores_and_the_month_refreshes(self):
        sel = " ".join(jm.block(jm.code(jm.EFFECTS), "te_jmap_set_selector").split())
        self.assertIn("if = { limit = { global_var:te_jmap_sel ?= 93 } te_jmap_fp_store = yes }", sel)
        monthly = " ".join(jm.code(jm.ON_ACTIONS).split())
        self.assertIn("te_jmap_fp_monthly = yes", monthly)
        body = " ".join(defn(effects_section(), "te_jmap_fp_monthly").split())
        self.assertIn("limit = { te_jmap_selector = 93 } te_jmap_fp_store = yes", body)

    def test_the_store_runs_only_on_a_click_or_a_pulse(self):
        # a pick's tooltip walks it while 93 is the pick, writing nothing: the click-only marker first
        body = " ".join(defn(effects_section(), "te_jmap_fp_store").split())
        self.assertTrue(body.startswith("set_global_variable = te_jmap_fp_running if = { limit = { "
                                        "has_global_variable = te_jmap_fp_running } remove_global_variable = "
                                        "te_jmap_fp_running te_jmap_fp_clear = yes"), body[:200])
        self.assertIn("limit = { te_jmap_fp_ready = 1 }", body)

    def test_the_clear_removes_every_mark_the_store_sets(self):
        section = effects_section()
        set_names = set(re.findall(r"set_variable = \{ name = (te_jmap_fp_\w+?)(?:_\$H\$)?\s", section))
        set_names |= set(re.findall(r"set_variable = (te_jmap_fp_\w+)\b", section))
        set_names |= {f"te_jmap_fp_{h}" for h in ("lab", "town", "found")}   # te_jmap_fp_$H$
        set_names.discard("te_jmap_fp_")
        cleared = set(re.findall(r"remove_variable = (te_jmap_fp_\w+)", defn(section, "te_jmap_fp_clear")))
        self.assertEqual(set_names, cleared)

    def test_every_state_read_is_a_mark(self):
        room = jm.code(jm.HOST)
        loc = jm.loc_values()
        reads = set(re.findall(r"\b(?:has_variable = |var:)(te_jmap_fp_\w+)", room))
        reads |= {k for key, v in loc.items() if key.startswith("te_jmap_tt_fp_")
                  for k in re.findall(r"Var\('(te_jmap_fp_\w+)'\)", v)}
        values = jm.code(jm.VALUES)
        reads |= set(re.findall(r"\b(?:has_variable = |var:)(te_jmap_fp_\w+)", jm.block(values, "te_jmap_fp_str")))
        cleared = set(re.findall(r"remove_variable = (te_jmap_fp_\w+)", defn(effects_section(), "te_jmap_fp_clear")))
        self.assertTrue(reads)
        self.assertLessEqual(reads, cleared)

    def test_a_concession_kept_quietly_is_left_off(self):
        body = " ".join(defn(effects_section(), "te_jmap_fp_mark_cn").split())
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", body)
        self.assertIn("var:te_pa_c$N$_firm ?= scope:te_jmap_fp_f", body)

    def test_the_self_check(self):
        body = defn(effects_section(), "te_jmap_fp_store")
        self.assertIn("TE_SELF_CHECK OK jmap_firm_store states=", body)
        self.assertIn("TE_SELF_CHECK BROKEN jmap_firm_store states=", body)
        self.assertIn("set_global_variable = te_jmap_fp_selfcheck_done", body)
        # a firm with a seat, which every store marks, so OK can't pass on an empty store
        self.assertIn("scope:te_jmap_fp_clicked = { has_variable = te_pa_seat }", " ".join(body.split()))
        self.assertIn("jmap_firm_store", jm.read(jm.PLAYTEST))


class PaintTest(jm._RoomBranches, unittest.TestCase):
    def test_the_paint_follows_the_lead(self):
        colors = self.of(self.colors, SEL)
        limits = [limit for limit, _ in colors]
        want = [f"te_jmap_selector = 93 var:te_jmap_fp_lead ?= {n}" for n in range(1, 7)]
        want += ["te_jmap_selector = 93 te_jmap_fp_owner_is_home = yes", "te_jmap_selector = 93"]
        self.assertEqual(limits, want)
        bodies = [body for _, body in colors]
        self.assertEqual(bodies[0], 'value = "te_jmap_fp_hq"')
        for (_n, kind), body in zip(KINDS[:4], bodies[1:5]):
            self.assertEqual(body, f'lerp = {{ min_color = "te_jmap_fp_{kind}_pale" max_color = "te_jmap_fp_{kind}" '
                                   f'factor = te_jmap_fp_factor }}')
        self.assertEqual(bodies[5:], ['value = "te_jmap_fp_rhq"', 'value = "te_jmap_fp_country"',
                                      'value = "te_jmap_none"'])

    def test_the_stripes_are_the_second_kind(self):
        stripes = jm.branches_of(jm.block(self.room, "map_color_second"))
        ours = [(limit, body) for limit, body in stripes if limit.startswith("te_jmap_selector = 93 ")]
        self.assertEqual(ours, [(f"te_jmap_selector = 93 te_jmap_in_area = yes var:te_jmap_fp_second ?= {n}",
                                 f'value = "te_jmap_fp_{kind}"') for n, kind in KINDS])

    def test_the_second_is_after_the_lead(self):
        body = " ".join(defn(effects_section(), "te_jmap_fp_lead_set").split())
        for n, kind in KINDS:
            self.assertIn(f"limit = {{ var:te_jmap_fp_lead < {n} has_variable = te_jmap_fp_{kind} }} "
                          f"set_variable = {{ name = te_jmap_fp_second value = {n} }}", body)

    def test_every_color_is_named(self):
        named = jm.code(jm.COLORS)
        for name in ["hq", "rhq", "country"] + [k for _, k in KINDS[:4]] + [f"{k}_pale" for _, k in KINDS[:4]]:
            self.assertRegex(named, r"\bte_jmap_fp_" + name + r" = hsv360 \{", name)

    def test_the_fade_is_a_fixed_row(self):
        sys.path.insert(0, os.path.join(jm.REPO, "scripts", "generators"))
        import gen_journal_map_scales as scales
        row = next(s for s in scales.SCALES if s["name"] == "fp")
        self.assertEqual((row["input"], row["knots"]), ("te_jmap_fp_str", scales.linear(5, 100)))
        self.assertNotIn("sel", row)
        self.assertIn("te_jmap_fp_factor = {", jm.code(jm.SCALES))


class HoverTest(jm._RoomBranches, unittest.TestCase):
    def test_the_hover_follows_the_paint(self):
        hover = self.of(self.hover, SEL)
        self.assertEqual([limit for limit, _ in hover],
                         ["te_jmap_selector = 93 te_jmap_fp_ready = 0",
                          "te_jmap_selector = 93 has_variable = te_jmap_fp_on",
                          "te_jmap_selector = 93 te_jmap_fp_owner_is_home = yes", "te_jmap_selector = 93"])
        lines = re.findall(r"custom_tooltip_no_bullet = (te_jmap_tt_fp_\w+)", hover[1][1])
        self.assertEqual(lines, ["te_jmap_tt_fp_head", "te_jmap_tt_fp_hq", "te_jmap_tt_fp_seat", "te_jmap_tt_fp_cn",
                                 "te_jmap_tt_fp_lab", "te_jmap_tt_fp_town_harsh", "te_jmap_tt_fp_town",
                                 "te_jmap_tt_fp_found", "te_jmap_tt_fp_rhq"])

    def test_the_loc_reads_the_state_and_the_firm(self):
        loc = jm.loc_values()
        keys = [k for k in loc if k.startswith("te_jmap_tt_fp_")]
        self.assertEqual(len(keys), 12)
        for key in keys:
            self.assertNotRegex(loc[key], r"(?<![.\w])State\.", key)
        firm = "GetGlobalVariable('te_jmap_fp_firm').GetCompany.GetName"
        for key in ("te_jmap_tt_fp_head", "te_jmap_tt_fp_country", "te_jmap_tt_fp_none", "te_jmap_fp_page_firm"):
            self.assertIn(firm, loc[key], key)
        for key in ("te_jmap_pick_firm_holdings", "te_jmap_pick_firm_holdings_desc", "te_jmap_fp_button_tt",
                    "te_jmap_fp_page_none"):
            self.assertIn(key, loc)


if __name__ == "__main__":
    unittest.main()
