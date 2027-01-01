"""Political violence and counterterrorism (docs/systems/mod_systems/counterterrorism.md).

The figures are evaluated from te_ct_values.txt and held to a Python model of the design's tables; the rest pins what a
later change could break without a word: the switch and what it leaves on, the promise that no people is ever read, the
teardown, and the entry's declared modifiers.
"""

import re
import unittest
from pathlib import Path

from test_pa_org import Eval, items, parse

ROOT = Path(__file__).resolve().parent
VALUES = "common/script_values/te_ct_values.txt"
TRIGGERS = "common/scripted_triggers/te_ct_triggers.txt"
EFFECTS = "common/scripted_effects/te_ct_effects.txt"
ENTRY = "common/journal_entries/je_te_political_violence.txt"
OWN_FILES = (
    VALUES, TRIGGERS, EFFECTS, ENTRY,
    "common/on_actions/te_ct_on_actions.txt",
    "common/scripted_guis/te_ct_sguis.txt",
    "common/static_modifiers/te_ct_modifiers.txt",
    "common/customizable_localization/te_ct_custom_loc.txt",
    "events/te_ct_events.txt",
    "common/treaty_articles/127_security_cooperation.txt",
)
PROTECTION, INTELLIGENCE, POWERS, RECONCILIATION = 1, 2, 3, 4


def code(rel: str) -> str:
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


class CtEval(Eval):
    """The values with a country's readings: its variables, `laws` it holds, and technologies."""

    def __init__(self, laws=(), techs=(), grants=(), **variables):
        env = {f"var:te_ct_{k}": v for k, v in variables.items() if k not in ("gdp", "unit", "radicals", "exposure", "arms", "legitimacy", "rebellion")}
        env |= {
            "gdp": variables.get("gdp", 0),
            "te_institution_level_bur_value": variables.get("unit", 0),
            "radical_fraction": variables.get("radicals", 0),
            "modifier:country_org_exposure_add": variables.get("exposure", 0),
            "te_pa_on": False,
            "te_proxy_war_on": False,
            "te_reb_resent": variables.get("rebellion", 0),
        }
        env |= {f"grant:{g}": True for g in grants} | {"government_legitimacy": variables.get("legitimacy", 0)}
        if "arms" in variables:
            env["var:decol_arms_leak"] = variables["arms"]
        super().__init__(parse(VALUES), env)
        self.triggers, self.laws, self.techs = parse(TRIGGERS), set(laws), set(techs)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "has_law_or_variant":
                ok = v.split(":", 1)[1] in self.laws
            elif key == "has_technology_researched":
                ok = v in self.techs
            elif key == "te_ct_granted":
                ok = self.env.get(f"grant:{dict((k, x) for k, _, x in items(v))['G']}", False)
            elif v in ("yes", "no") and key in self.triggers:
                ok = self.holds(self.triggers[key][1]) == (v == "yes")
            else:
                ok = super().holds({key: (op, v)})
            if not ok:
                return False
        return True


def value(name, **kw):
    return CtEval(**kw).num(name)


class DoctrineTest(unittest.TestCase):
    def test_foil_chance(self):
        for doctrine, each in ((PROTECTION, 8), (INTELLIGENCE, 12), (POWERS, 6), (RECONCILIATION, 0)):
            for ready in (0, 50, 100):
                got = value("te_ct_foil_chance", doctrine=doctrine, ready=ready, exposure=12)
                self.assertAlmostEqual(got, 22 + each * min(3, ready / 33.333), places=2)

    def test_the_laws_part_is_held_to_thirty(self):
        self.assertEqual(value("te_ct_foil_state", exposure=60), 30)
        self.assertEqual(value("te_ct_foil_state", exposure=-40), 0)

    def test_an_attack_frightens_less_under_a_guard(self):
        self.assertAlmostEqual(value("te_ct_fear_cut", doctrine=PROTECTION, ready=100), 0.55, places=2)
        self.assertAlmostEqual(value("te_ct_fear_cut", doctrine=INTELLIGENCE, ready=100), 0.85, places=2)
        self.assertEqual(value("te_ct_fear_cut", doctrine=POWERS, ready=100), 1)

    def test_resentment_a_month(self):
        gain = "te_ct_resent_gain"
        self.assertAlmostEqual(value(gain, doctrine=INTELLIGENCE, ready=100), 0.9, places=2)
        self.assertAlmostEqual(value(gain, doctrine=INTELLIGENCE, ready=100, laws=["law_strong_privacy_rights"]), 1.8, places=2)
        self.assertAlmostEqual(value(gain, doctrine=INTELLIGENCE, ready=100, laws=["law_intrusive_surveillance"]), 0.45, places=2)
        self.assertAlmostEqual(value(gain, doctrine=POWERS, ready=100, fear=0), 3, places=2)
        self.assertAlmostEqual(value(gain, doctrine=POWERS, ready=100, fear=75), 1.5, places=2)
        self.assertAlmostEqual(value(gain, doctrine=RECONCILIATION, ready=100), -0.9, places=2)
        self.assertEqual(value(gain, doctrine=PROTECTION, ready=100), 0)
        self.assertAlmostEqual(value(gain, doctrine=PROTECTION, ready=100, rebellion=0.6), 0.6, places=2)

    def test_the_bill_follows_the_higher_of_effort_and_strength(self):
        """Neither keeping a doctrine ready at Effort 0 nor dropping Effort after an attack is free."""
        for effort, ready in ((3, 0), (0, 100), (3, 100)):
            self.assertAlmostEqual(value("te_ct_authority_held", doctrine=POWERS, effort=effort, ready=ready), 120, places=1)
            self.assertAlmostEqual(value("te_ct_bur_now", doctrine=PROTECTION, effort=effort, ready=ready, unit=400), 300, delta=1)
        self.assertEqual(value("te_ct_bur_now", doctrine=POWERS, effort=3, unit=400), 0)
        self.assertAlmostEqual(value("te_ct_bur_now", doctrine=RECONCILIATION, effort=1, unit=400), 150, delta=1)

    def test_readiness_moves_toward_effort(self):
        def after(months, **kw):
            state = dict(kw)
            for _ in range(months):
                state["ready"] = value("te_ct_ready_next", **state)
            return state["ready"]
        self.assertAlmostEqual(after(8, doctrine=PROTECTION, effort=1, ready=0), 32)
        self.assertAlmostEqual(after(12, doctrine=PROTECTION, effort=1, ready=0), 100 / 3)
        # the panel cuts decimals off, so full Readiness must be 100 and no less
        self.assertEqual(after(40, doctrine=PROTECTION, effort=3, ready=0), 100)
        self.assertAlmostEqual(after(10, doctrine=POWERS, effort=3, ready=0), 100)
        self.assertAlmostEqual(after(5, doctrine=POWERS, effort=0, ready=100), 80)
        self.assertEqual(after(30, doctrine=POWERS, effort=0, ready=100), 0)

    def test_costs_only_where_the_law_or_the_mood_is_against_it(self):
        self.assertEqual(value("te_ct_powers_legit_now", doctrine=POWERS, effort=2), 0)
        self.assertEqual(value("te_ct_powers_legit_now", doctrine=POWERS, effort=2, laws=["law_protected_speech"]), 6)
        self.assertEqual(value("te_ct_soft_now", doctrine=RECONCILIATION, effort=2, fear=29), 0)
        self.assertEqual(value("te_ct_soft_now", doctrine=RECONCILIATION, effort=2, fear=30), 2)


class AiTest(unittest.TestCase):
    def effort(self, threat, doctrine, bureaucracy=100, authority=100, debt=0):
        ev = CtEval(threat=threat, doctrine=doctrine, effort=2, ready=66)
        ev.env |= {"in_default": False, "scaled_debt": debt, "te_pa_free_authority": authority, "bureaucracy": bureaucracy}
        return ev.num("te_ct_ai_effort")

    def test_it_eases_when_short_of_what_its_doctrine_takes(self):
        for doctrine in (PROTECTION, INTELLIGENCE, POWERS, RECONCILIATION):
            self.assertEqual([self.effort(t, doctrine) for t in (10, 20, 40, 70)], [0, 1, 2, 3])
            self.assertEqual(self.effort(70, doctrine, debt=0.6), 2)
            self.assertEqual(self.effort(70, doctrine, bureaucracy=-5), 3 if doctrine == POWERS else 2)
            self.assertEqual(self.effort(70, doctrine, authority=-5), 2 if doctrine in (INTELLIGENCE, POWERS) else 3)
        self.assertEqual(self.effort(10, PROTECTION, bureaucracy=-5), 0)


class ThreatTest(unittest.TestCase):
    def test_target(self):
        got = value("te_ct_threat_target", groups=29, radicals=0.1, resent=40, arms=4, money=6)
        self.assertAlmostEqual(got, 29 + 5 + 10 + 4 + 6)

    def test_each_term_is_held(self):
        got = value("te_ct_threat_target", groups=200, radicals=0.9, resent=100, arms=80, money=36)
        self.assertEqual(got, 100)
        self.assertEqual(value("te_ct_t_groups", groups=200), 55)
        self.assertEqual(value("te_ct_t_radicals", radicals=0.9), 15)
        self.assertEqual(value("te_ct_t_arms", arms=80), 10)
        self.assertEqual(value("te_ct_t_money", money=36), 10)

    def test_doctrines_that_lower_it(self):
        self.assertAlmostEqual(value("te_ct_t_doctrine", doctrine=POWERS, ready=100), -30, places=1)
        self.assertAlmostEqual(value("te_ct_t_doctrine", doctrine=RECONCILIATION, ready=100), -18, places=1)
        for doctrine in (PROTECTION, INTELLIGENCE):
            self.assertEqual(value("te_ct_t_doctrine", doctrine=doctrine, ready=100), 0)

    def test_no_hidden_group_no_cell(self):
        self.assertEqual(value("te_ct_attempt_chance", threat=80), 0)
        self.assertAlmostEqual(value("te_ct_attempt_chance", threat=80, c3=1), 9.6)

    def test_severity(self):
        self.assertEqual(value("te_ct_major_chance"), 0)
        self.assertEqual(value("te_ct_serious_roll"), 10)
        kw = {"techs": ["dynamite"]}
        self.assertEqual(value("te_ct_major_chance", **kw), 10)
        self.assertAlmostEqual(value("te_ct_serious_roll", **kw) * 0.9, 30)
        kw |= {"doctrine": PROTECTION, "ready": 100}
        self.assertAlmostEqual(value("te_ct_major_chance", **kw), 5, places=1)
        self.assertAlmostEqual(value("te_ct_serious_chance", **kw), 20, places=1)

    def test_no_doctrine_is_best_at_everything(self):
        """The long run at Effort 3 in a country with 29 points of groups, attacks aside: Extraordinary Powers buy Threat
        at first and give most of it back as Resentment; Reconciliation is the only one that ends lower on both."""
        ends = {}
        for doctrine in (PROTECTION, INTELLIGENCE, POWERS, RECONCILIATION):
            s = {"doctrine": doctrine, "effort": 3, "ready": 0, "threat": 40.0, "resent": 0.0, "fear": 5, "groups": 29,
                 "radicals": 0.15}
            path = []
            for _ in range(240):
                s |= {k: value(f"te_ct_{k}_next", **s) for k in ("resent", "threat", "ready")}
                path.append(s["threat"])
            ends[doctrine] = (min(path), s["threat"], s["resent"])
        low, end, resent = ends[POWERS]
        self.assertLess(low, 20)
        self.assertGreater(end, 28)
        self.assertGreater(resent, 85)
        self.assertGreater(ends[INTELLIGENCE][1], ends[PROTECTION][1])
        self.assertLess(ends[RECONCILIATION][1], 20)
        self.assertEqual(ends[RECONCILIATION][2], 0)


class BitterPeaceTest(unittest.TestCase):
    def test_reads_the_name_the_occupations_give(self):
        """An unknown modifier name reads as never held, without a word in the log."""
        self.assertIn("has_modifier = te_ins_bitter_peace_modifier", code(VALUES))
        self.assertIn("te_ins_bitter_peace_modifier = {", code("common/static_modifiers/te_resistance_modifiers.txt"))

    def test_nothing_while_that_system_is_off(self):
        self.assertEqual(value("te_ct_t_bitter"), 0)


class NetworkTest(unittest.TestCase):
    def test_points(self):
        self.assertEqual(value("te_ct_t_net", a1=4, a3=5), 9)
        self.assertEqual(value("te_ct_t_net", a1=40, a3=5), 20)
        self.assertEqual(value("te_ct_t_net", a1=40, partners=2), 10)
        self.assertEqual(value("te_ct_t_net", a1=40, partners=9), 5)

    def test_reach_grows_with_the_age(self):
        reach = ["mass_media", "television_broadcasting", "social_media"]
        for n in range(4):
            self.assertEqual(value("te_ct_connection", techs=reach[:n]), 0.25 * (n + 1))

    def test_partners_warn(self):
        self.assertEqual(value("te_ct_foil_chance", partners=5), 19)

    def test_a_militant_group_with_friends_abroad_breeds_cells(self):
        self.assertAlmostEqual(value("te_ct_attempt_chance", threat=50, a2=3), 6)

    def test_the_article_waits_on_the_switch(self):
        article = code("common/treaty_articles/127_security_cooperation.txt")
        self.assertRegex(article, r"visible = \{\s*te_ct_on = yes")
        self.assertRegex(article, r"requirement_to_maintain = \{\s*trigger = \{\s*custom_tooltip = \{\s*text = \w+\s*te_ct_on = yes")


class SwitchTest(unittest.TestCase):
    def test_it_is_off_and_so_is_its_rule(self):
        """Off since 2026-12-25. On again, the switch reads the rule against its disabled setting, for older saves."""
        body = code(TRIGGERS).split("te_ct_on = {", 1)[1].split("\n}", 1)[0]
        self.assertEqual(body.split(), "always = no".split())
        self.assertNotIn("te_political_violence", code("common/game_rules/extra_game_rules.txt"))

    def test_everything_waits_on_the_switch(self):
        entry = code(ENTRY)
        self.assertEqual(entry.count("te_ct_on = yes"), 2)
        self.assertNotIn("disable_evaluation", entry)
        self.assertRegex(entry, r"flags = \{ hidden invalid_outcome \}[\s\S]*?te_ct_on = no")
        self.assertIn("te_ct_on = yes", code("common/on_actions/te_ct_on_actions.txt"))
        self.assertIn("te_ct_on = yes", code(TRIGGERS).split("te_ct_entry_due = {")[1].split("}")[0])

    def test_the_older_attacks_stand_down_only_while_it_is_on(self):
        for rel, event in (("events/social_tensions_events.txt", "social_tensions_events.1"),
                           ("events/society_technology_events.txt", "society_technology_events.11")):
            body = code(rel).split(f"\n{event} = {{", 1)[1].split("\n}", 1)[0]
            self.assertIn("te_ct_on = no", body, event)

    def test_exposure_gains_nothing_while_it_is_off(self):
        body = code(VALUES).split("\nte_ct_expose_term = {", 1)[1].split("\n}", 1)[0]
        self.assertIn("te_ct_on = yes", body)

    def test_the_teardown_drops_every_variable(self):
        effects = code(EFFECTS)
        written = set(re.findall(r"set_variable = \{\s*name = (te_ct_\w+)\s", re.sub(r"set_local_variable", "local", effects)))
        written |= {f"te_ct_{x}{n}" for n in range(1, 6) for x in "cha"} | {f"te_ct_e{n}" for n in range(1, 8)} | {"te_ct_peak"}
        written |= {f"te_ct_{g}_until" for g in re.findall(r"te_ct_grant = \{ G = (\w+)", code("events/te_ct_events.txt"))}
        close = effects.split("te_ct_close = {", 1)[1]
        self.assertEqual(written - set(re.findall(r"remove_variable = (\w+)", close)), set())


class EventTest(unittest.TestCase):
    def test_grants(self):
        self.assertEqual(value("te_ct_foil_chance", grants=["hunt", "quiet"]), 25)
        self.assertEqual(value("te_ct_authority_held", grants=["hunt"]), 20)
        self.assertAlmostEqual(value("te_ct_bur_now", grants=["hunt"], unit=400), 100, delta=1)
        self.assertEqual(value("te_ct_fear_cut", grants=["vow"]), 1.25)
        self.assertEqual(value("te_ct_soft_now", grants=["soft"]), 2)
        self.assertEqual(value("te_ct_credit_now", grants=["credit"], effort=3), 5)
        self.assertEqual(value("te_ct_credit_now", grants=["home"], effort=0), 5)
        self.assertEqual(value("te_ct_credit_now", grants=["home", "credit"], effort=0), 5)
        self.assertEqual(value("te_ct_credit_now", grants=["home"], effort=1), 0)
        self.assertRegex(code(EFFECTS), r"has_variable = te_ct_home_until\s+te_ct_v_effort > 0\s+\}\s+remove_variable = te_ct_home_until")
        # It goes the moment Effort rises, not at the month's count, so lowering it again saves nothing.
        rises = []
        for path in (EFFECTS, "common/scripted_guis/te_ct_sguis.txt", "events/te_ct_events.txt"):
            rises += re.findall(r"(?:set_variable = \{ name = te_ct_effort value = 2 \}|"
                                r"change_variable = \{ name = te_ct_effort add = 1 \})\s*(\S+)", code(path))
        self.assertEqual(rises, ["te_ct_end_home"] * 3)
        events = code("events/te_ct_events.txt")
        for option in ("1.b", "6.a", "6.b"):
            self.assertRegex(events, r"te_ct_raise_ends_home = yes \}\s*custom_tooltip = te_ct_effort_raise_home_tt\s*\}\s*"
                                     r"custom_tooltip = \{\s*text = te_ct\." + option.replace(".", r"\.") + "_tt")
        self.assertAlmostEqual(value("te_ct_firm_fear", fear=50, legitimacy=60), -12)

    def test_a_grant_never_cuts_a_longer_one_short(self):
        """Standing firm (a year's vow) inside the two years that saying nothing (te_ct.2) costs left only the year."""
        body = code(EFFECTS).split("\nte_ct_grant = {", 1)[1].split("\n}", 1)[0]
        self.assertRegex(body, r"has_variable = te_ct_\$G\$_until \} min = var:te_ct_\$G\$_until")

    def test_calls_for_action_never_lower_effort(self):
        """The event can wait for months, in which Effort may have gone to 3."""
        option = code("events/te_ct_events.txt").split("text = te_ct.6.a_tt", 1)[1].split("ai_chance", 1)[0]
        self.assertRegex(option, r"limit = \{ te_ct_v_effort < 2 \}\s*set_variable = \{ name = te_ct_effort value = 2 \}")

    def test_every_grant_is_read(self):
        read = set(re.findall(r"te_ct_granted = \{ G = (\w+)", code(VALUES) + code(EFFECTS)))
        given = set(re.findall(r"te_ct_grant = \{ G = (\w+)", code("events/te_ct_events.txt")))
        self.assertEqual(given, read)

    def test_a_tooltip_gives_the_figures_its_option_moves(self):
        """None of it prints by itself (variables only), so the tooltip is all a player has."""
        loc = (ROOT / "localization/english/te_events_l_english.yml").read_text(encoding="utf-8-sig")
        events = code("events/te_ct_events.txt")
        options = re.findall(r"text = (te_ct\.\d\.\w_tt)\n(.*?)\n\t\t\}", events, re.S)
        self.assertEqual(len(options), 17)
        for key, body in options:
            text = re.search(rf"^ {re.escape(key)}:0 \"(.*)\"$", loc, re.M).group(1)
            for by in re.findall(r"te_ct_move = \{ M = \w+ BY = -?(\d+)", body):
                with self.subTest(key, by=by):
                    self.assertRegex(text, rf"#[GRv] {by}#!")

    def test_each_event_has_one_default(self):
        events = code("events/te_ct_events.txt").split("type = country_event")[1:]
        self.assertEqual([e.count("default_option = yes") for e in events], [1] * 7)


class PanelTest(unittest.TestCase):
    GUI = "gui/journal_entry_widgets/te_political_violence_widget.gui"

    def test_every_control_has_its_handler(self):
        gui = code(self.GUI)
        handlers = set(re.findall(r"^(te_ct_\w+_sgui) = \{", code("common/scripted_guis/te_ct_sguis.txt"), re.M))
        self.assertEqual(set(re.findall(r"GetScriptedGui\('(te_ct_\w+)'\)", gui)), handlers)
        self.assertEqual(len(handlers), 6)

    def test_every_figure_and_text_exists(self):
        gui = code(self.GUI)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        lines = dict(re.findall(r'^ ((?:te_ct|concept_te_ct)_\w+):0 "(.*)"$', loc, re.M))
        keys = set(re.findall(r'(?:text|tooltip) = "(te_ct_\w+)"', gui)) | set(re.findall(r"'(te_ct_stage_\d)'", gui))
        self.assertEqual(keys - set(lines), set())
        defined = set(re.findall(r"^(te_ct_\w+) = ", code(VALUES), re.M))
        used = set(re.findall(r"ScriptValue\('(te_ct_\w+)'\)", gui + "".join(lines[k] for k in keys)))
        self.assertGreater(len(used), 25)
        self.assertEqual(used - defined, set())

    def test_a_doctrines_line_gives_the_scripts_figures(self):
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for doctrine, names in {
            "protection": ("te_ct_foil_protection",),
            "intelligence": ("te_ct_foil_intelligence", "te_ct_auth_intelligence"),
            "powers": ("te_ct_foil_powers", "te_ct_auth_powers", "te_ct_powers_threat"),
            "reconciliation": ("te_ct_reconciliation_threat",),
        }.items():
            line = re.search(rf"^ te_ct_doctrine_{doctrine}_line:0 (.*)$", loc, re.M).group(1)
            for name in names:
                with self.subTest(name):
                    self.assertRegex(line, rf"\b{abs(int(value(name)))}\b")


class IdentityTest(unittest.TestCase):
    """The owner's bar for Private Actors' organizations holds here: an act may aim at an organization, never at a kind
    of people. This system reads no culture, faith or homeland at all, and names a cause, not whose."""

    def test_no_people_is_read(self):
        for rel in OWN_FILES:
            with self.subTest(rel):
                found = re.findall(r"\b(?:culture|religion|heritage|homeland|pop_acceptance|cu:|rel:)\w*", code(rel))
                self.assertEqual(found, [])

    def test_it_never_writes_an_organization(self):
        text = "".join(code(rel) for rel in OWN_FILES)
        self.assertEqual(re.findall(r"(?:set|change|remove)_variable = \{?\s*(?:name = )?(te_pa_\w+)", text), [])


class EntryTest(unittest.TestCase):
    def test_every_standing_modifier_is_declared_once(self):
        defined = set(re.findall(r"^(te_ct_\w+) = \{", code("common/static_modifiers/te_ct_modifiers.txt"), re.M))
        declared = re.findall(r"modifier = (te_ct_\w+)", code(ENTRY))
        self.assertEqual(len(declared), len(set(declared)))
        self.assertEqual(set(declared), {m for m in defined if not m.startswith("te_ct_struck_")})


if __name__ == "__main__":
    unittest.main()
