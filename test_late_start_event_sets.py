"""What no single test of the 1946 start's event sets looks at: names that the engine takes for something else, a modifier that two
events of one country both give, and texts and questions that the review of December 25, 2026 found wrong."""
import csv
import re
import unittest
from collections import defaultdict
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
DROP = "te_ecw_drop_modifier = {{ NAME = {} }}"
# Given to two countries, or the two answers exclude each other
APART = {
    "te_amer46_hollow_army": "the revolution in Bolivia, or the army that held; Costa Rica",
    "te_meaf46_no_single_command": "a country joins the war once",
    "te_meaf46_volunteers": "Egypt, and the Arab state that is asked after it",
}

# The answer that had no price, or no reason to give it, before the review of December 27, 2026, and what it brings now.
# docs/*_method.md say why
WEIGHED = {
    "te_ecw.97": {"a": ["add_treasury", "te_ecw_volunteers", "c:USA value = -50"], "b": ["c:NKO value = -30"], "c": ["c:RUS value = -30", "c:USA value = -15"],
                  "e": ["ig_trade_unions", "add_radicals", "c:NKO value = -80"]},
    "te_ecw.99": {"a": ["TAG = PCN VALUE = -20"], "b": ["te_ecw_every_man_on_the_island", "TAG = SKO VALUE = -15"], "c": ["add_treasury", "TAG = USA VALUE = -20"],
                  "e": ["TAG = USA VALUE = -40", "ig_armed_forces"]},
    "te_ecw.100": {"a": ["TAG = CHI VALUE = -15"], "b": ["TAG = PCN VALUE = -50", "te_ecw_raise_tension"], "c": ["add_treasury", "TAG = PCN VALUE = -30"]},
    "te_ecw.102": {"a": ["id = te_ecw.103"], "b": ["ig_intelligentsia", "add_radicals"], "c": ["ig_armed_forces", "TAG = USA VALUE = -20"],
                   "e": ["add_radicals", "ig_intelligentsia"], "g": ["ig_industrialists", "TAG = USA VALUE = -60"]},
    "te_ecw.103": {"a": ["te_ecw_japan_keeps_quiet"], "b": ["add_radicals", "TAG = USA VALUE = -15"], "c": ["ig_armed_forces", "TAG = USA VALUE = -25"]},
    "te_thaw46.60": {"a": ["TAG = RUS VALUE = -20", "ig_armed_forces"], "b": ["te_thaw46_names_approved", "add_radicals"], "c": ["TAG = RUS VALUE = -45", "ig_trade_unions"]},
    "te_thaw46.61": {"a": ["add_cohesion_number = -3", "ig_armed_forces"], "b": ["change_infamy = 12", "te_thaw46_after_warsaw"], "c": ["te_asia46_grant", "ig_armed_forces"],
                     "e": ["add_cohesion_number = -15", "ig_armed_forces"]},
    "te_thaw46.62": {"a": ["add_radicals"], "b": ["add_treasury"], "c": ["ig_trade_unions", "TAG = RUS VALUE = -25"]},
    "te_thaw46.63": {"a": ["ig_trade_unions"], "b": ["ig_industrialists", "TAG = RUS VALUE = -20"], "c": ["add_radicals", "ig_intelligentsia"]},
    "te_thaw46.64": {"a": ["add_treasury", "TAG = RUS VALUE = -15"], "b": ["add_radicals"], "c": ["TAG = RUS VALUE = -50"]},
    "te_thaw46.56": {"a": ["ig_armed_forces"], "b": ["TAG = USA VALUE = -10"], "c": ["TAG = USA VALUE = -40"], "e": ["ig_devout", "TAG = USA VALUE = -25"], "g": ["ig_armed_forces", "ig_industrialists"]},
    "te_thaw46.57": {"a": ["te_asia46_grant"], "b": ["TAG = RUS VALUE = -45", "te_ecw_raise_tension"], "c": ["TAG = TUR VALUE = -35"]},
    "te_ls_hongkong.1": {"a": ["te_ls_hk_garrison", "c:USA value = -10"], "b": ["te_ls_hk_fortress", "VALUE = -30"], "c": ["ig_armed_forces", "ig_industrialists"],
                         "e": ["VALUE = -20", "ig_industrialists"]},
    "te_ls_hongkong.2": {"a": ["ig_armed_forces"], "b": ["te_ls_hk_border_shut", "VALUE = -25"], "c": ["VALUE = -40", "change_infamy = 5"]},
    "te_ls_hongkong.3": {"a": ["te_ls_hk_london_terms"], "b": ["ig_armed_forces"]},
    "te_ls_hongkong.4": {"a": ["add_claim", "te_ls_hk_garrison"], "b": ["te_ls_hk_given_up", "ig_armed_forces"]},
    "te_ecw.96": {"a": ["te_ecw_divisions_in_korea", "ig_trade_unions", "c:NKO value = -60"], "b": ["c:SKO value = -20", "c:USA value = -15"],
                  "c": ["ig_armed_forces", "add_treasury"], "e": ["add_treasury", "c:SKO value = -40"],
                  "g": ["te_ecw_divisions_in_korea", "ig_landowners", "c:USA value = -60"]},
    "te_thaw46.1": {"a": ["te_thaw46_speech_read", "ig_trade_unions", "add_cohesion_number = -5"], "c": ["ig_intelligentsia", "add_radicals"]},
    "te_thaw46.3": {"a": ["te_thaw46_ask_moscow", "TAG = RUS VALUE = -40"], "c": ["add_radicals", "te_thaw46_council_men_sent_home"]},
    "te_thaw46.4": {"a": ["change_infamy = 8", "te_thaw46_after_budapest"], "b": ["add_cohesion_number = -12", "ig_armed_forces"], "c": ["add_cohesion_number = -4", "ig_armed_forces"]},
    "te_thaw46.6": {"a": ["add_treasury", "TAG = RUS VALUE = -20"], "b": ["ig_devout"], "c": ["te_thaw46_closed_border", "add_radicals"]},
    "te_thaw46.7": {"a": ["ig_intelligentsia", "add_radicals"], "b": ["add_treasury", "ig_trade_unions"], "c": ["ig_armed_forces"]},
    "te_thaw46.20": {"a": ["ig_intelligentsia", "TAG = USA VALUE = -20"], "b": ["ig_armed_forces"], "c": ["add_treasury", "ig_rural_folk"]},
    "te_thaw46.21": {"a": ["ig_armed_forces"], "b": ["TAG = RUS VALUE = -25"], "c": ["te_thaw46_left_berlin", "ig_armed_forces"]},
    "te_thaw46.22": {"b": ["add_treasury", "ig_armed_forces"], "c": ["te_thaw46_arrests_on_the_trains", "add_radicals"]},
    "te_thaw46.23": {"a": ["te_thaw46_wall_in_berlin"], "b": ["add_treasury", "add_cohesion_number = -3"], "c": ["change_infamy = 6"]},
    "te_thaw46.40": {"a": ["ig_intelligentsia"], "b": ["add_treasury", "add_radicals"], "c": ["ig_armed_forces"]},
    "te_thaw46.44": {"a": ["TAG = USA VALUE = -70", "ig_industrialists"], "b": ["ig_landowners"], "c": ["te_thaw46_loan_from_new_york", "add_radicals"]},
    "te_thaw46.45": {"a": ["change_infamy = 5"], "b": ["change_infamy = 20", "te_thaw46_marines_in_havana"], "c": ["te_thaw46_brigade_in_miami", "ig_armed_forces"]},
    "te_thaw46.48": {"a": ["TAG = RUS VALUE = -30"], "b": ["TAG = TUR VALUE = -25", "ig_armed_forces"], "c": ["change_infamy = 5"], "e": ["te_thaw46_rockets_next_door"]},
    "te_thaw46.49": {"a": ["ig_armed_forces", "TAG = CUB VALUE = -45"], "b": ["change_infamy = 6"], "c": ["add_treasury", "TAG = USA VALUE = -45"]},
    "te_thaw46.8": {"a": ["ig_industrialists"], "b": ["ig_trade_unions"], "c": ["ig_intelligentsia"]},
    "te_ecw.3": {"a": ["te_ecw_londons_client"]},
    "te_ecw.12": {"a": ["te_ecw_dollars_well_spent"], "b": ["te_ecw_dollars_well_spent"]},
    "te_ecw.14": {"a": ["te_ecw_americans_at_the_accounts"]},
    "te_ecw.15": {"a": ["te_ecw_soviet_grain"]},
    "te_ecw.19": {"b": ["te_ecw_berlin_left_out"]},
    "te_ecw.40": {"b": ["add_cohesion_number = -15"]},
    "te_ecw.42": {"a": ["add_cohesion_number = 5"], "b": ["add_cohesion_number = 5"]},
    "te_ecw.66": {"b": ["te_ecw_secret_towns", "ig_armed_forces"]},
    "te_ecw.67": {"a": ["ig_industrialists", "ig_armed_forces"]},
    "te_ecw.68": {"a": ["te_ecw_tied_to_the_west", "ig_trade_unions"], "b": ["te_ecw_tied_to_the_west", "ig_trade_unions"]},
    "te_ecw.69": {"a": ["ig_industrialists", "add_radicals"]},
    "te_ecw.70": {"b": ["ig_trade_unions", "add_cohesion_number = -5"]},
    "te_ecw.81": {"a": ["add_cohesion_number = 3"], "b": ["add_cohesion_number = -10", "te_ecw_strikes_pay = yes"]},
    "te_ecw.85": {"a": ["ig_trade_unions", "ig_armed_forces", "add_radicals"], "b": ["ig_trade_unions"]},
    "te_late_start.4": {"b": ["te_late_start_order_in_india"], "e": ["te_late_start_order_in_india"]},
    "te_late_start.6": {"e": ["change_relations = { country = c:FRA value = -25 }", "change_relations = { country = c:GBR value = -25 }"]},
    "te_late_start.19": {"a": ["add_treasury"]},
    "te_ls_canada.1": {"a": ["te_ls_canada_quebec_doubts"], "b": ["ig_armed_forces", "change_relations"], "c": ["ig_intelligentsia"]},
    "te_ls_canada.3": {"b": ["ig_petty_bourgeoisie"]},
    "te_ls_comecon.1": {"b": ["change_relations"]},
    "te_ls_orgs.1": {"b": ["change_relations"]},
    "te_ls_orgs.2": {"b": ["change_relations"]},
    "te_ls_orgs.5": {"b": ["change_relations"]},
    "te_ls_orgs.7": {"b": ["ig_industrialists", "change_relations"]},
    "te_ls_orgs.9": {"b": ["te_ls_orgs_lend_south = yes"], "c": ["te_ls_orgs_free_hand", "change_relations = { country = ROOT value = -10 }"]},
    "te_ls_orgs.11": {"b": ["change_relations = { country = ROOT value = -10 }", "te_ls_orgs_old_dominion"]},
    "te_ls_orgs.13": {"b": ["change_relations = { country = ROOT value = -5 }"]},
    "te_ls_india.1": {"a": ["ig_petty_bourgeoisie", "ig_rural_folk"], "b": ["ig_intelligentsia", "ig_petty_bourgeoisie"], "c": ["ig_devout", "te_ls_india_league_marches"]},
    "te_ls_india.2": {"a": ["ig_intelligentsia"], "b": ["te_ls_india_refuses", "add_radicals"]},
    "te_ls_indonesia.1": {"a": ["ig_petty_bourgeoisie", "ig_devout"], "b": ["ig_intelligentsia", "ig_trade_unions", "change_relations"], "c": ["ig_intelligentsia"]},
    "te_ls_indonesia.2": {"a": ["ig_trade_unions", "ig_petty_bourgeoisie"], "b": ["ig_trade_unions", "change_relations"], "c": ["ig_intelligentsia", "change_relations"]},
    "te_ls_indonesia.3": {"a": ["ig_petty_bourgeoisie", "ig_armed_forces"], "b": ["te_ls_envoys_everywhere", "change_relations"]},
    "te_ls_terms.1": {"b": ["ig_armed_forces", "ig_petty_bourgeoisie"], "c": ["te_ls_zone_to_govern", "change_relations"]},
    "te_ls_terms.2": {"a": ["ig_industrialists"], "c": ["te_ls_zone_to_govern", "change_relations"]},
    "te_ls_terms.3": {"a": ["ig_armed_forces"], "b": ["te_ls_zone_to_govern", "add_radicals"]},
    "te_ls_terms.5": {"a": ["te_ls_allies_chancellor", "ig_trade_unions"], "b": ["change_relations"]},
    "te_china_1946.12": {"a": ["ig_armed_forces"]},
    "te_meaf46.13": {"a": ["ig_armed_forces"]},
    "te_meaf46.30": {"c": ["te_meaf46_hand_on_cairo"]},
    "te_meaf46.32": {"a": ["te_meaf46_order_on_the_canal", "ig_armed_forces"]},
    "te_meaf46.46": {"b": ["te_ls_pay_for_suez"], "c": ["te_ls_pay_for_suez"]},
    "te_meaf46.47": {"a": ["add_cohesion_number = -5"], "b": ["te_meaf46_looked_away"], "c": ["te_meaf46_looked_away"]},
    "te_meaf46.49": {"a": ["te_ls_pay_for_suez"], "b": ["te_ls_pay_for_suez", "te_meaf46_holds_the_canal", "change_infamy"]},
    "te_meaf46.38": {"b": ["te_meaf46_brotherhood_spared"]},
    "te_meaf46.64": {"a": ["ig_petty_bourgeoisie", "ig_rural_folk"], "b": ["ig_petty_bourgeoisie"]},
    "te_meaf46.66": {"a": ["ig_petty_bourgeoisie", "ig_rural_folk"]},
    "te_meaf46.70": {"b": ["add_treasury", "ig_armed_forces"]},
    "te_meaf46.80": {"b": ["ig_landowners", "ig_armed_forces"]},
    "te_meaf46.84": {"c": ["ig_landowners", "ig_armed_forces"]},
    "te_meaf46.92": {"a": ["ig_landowners"], "b": ["ig_landowners", "te_amer46_majority_falls"]},
    "te_meaf46.94": {"a": ["ig_landowners", "ig_armed_forces"], "b": ["ig_landowners", "ig_armed_forces"]},
    "te_meaf46.95": {"a": ["ig_armed_forces"], "b": ["ig_landowners", "ig_armed_forces"]},
    "te_meaf46.97": {"a": ["ig_landowners", "ig_armed_forces", "te_amer46_majority_falls"], "c": ["ig_armed_forces"]},
    "te_votes46.1": {"a": ["te_votes46_closed_count", "ig_rural_folk"], "b": ["ig_armed_forces", "call_election"], "c": ["ig_rural_folk", "add_radicals"]},
    "te_votes46.2": {"a": ["ig_petty_bourgeoisie", "WAY = add N = 10"], "b": ["ig_landowners", "ig_armed_forces"], "c": ["te_votes46_tutelage", "ig_intelligentsia"]},
    "te_crown46.1": {"a": ["ig_devout", "ig_landowners"], "b": ["ig_trade_unions", "change_relations"]},
    "te_crown46.11": {"a": ["ig_landowners", "te_crown46_in_the_south"], "b": ["ig_trade_unions", "te_crown46_in_the_north"], "c": ["te_crown46_against_the_vote", "add_radicals"]},
    "te_crown46.20": {"a": ["ig_trade_unions", "te_crown46_bands_at_the_polls"], "b": ["ig_landowners", "ig_armed_forces"]},
    "te_crown46.21": {"a": ["ig_trade_unions"], "b": ["ig_landowners", "ig_armed_forces"]},
    "te_crown46.23": {"a": ["add_treasury"], "b": ["ig_landowners"]},
    "te_crown46.40": {"a": ["ig_landowners"], "b": ["te_crown46_write_to_otto"], "c": ["ig_devout"]},
    "te_crown46.41": {"a": ["ig_devout", "te_crown46_objects"], "b": ["ig_devout", "te_crown46_oath_of_office"]},
    "te_crown46.42": {"a": ["ig_devout", "te_crown46_stranger_king"]},
    "te_amer46.6": {"a": ["ig_trade_unions"]},
    "te_amer46.16": {"a": ["ig_trade_unions"], "b": ["ig_trade_unions"]},
}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def events() -> dict[str, str]:
    text = "\n".join(read(path) for path in sorted((MOD / "events").glob("*.txt")))
    return {m[1]: m[0] for m in re.finditer(r"^(\w+\.\d+) = \{\n.*?^\}", text, re.M | re.S)}


def options(event: str) -> list[str]:
    return re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)


class EventSetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = events()
        cls.sent = "\n".join(read(p) for kind in ("on_actions", "scripted_effects") for p in (MOD / "common" / kind).glob("*.txt"))

    def test_no_option_is_named_like_a_part_of_the_event(self):
        """`.t`, `.d` and `.f` are the title, the description and the flavor: an option of that name shows the wrong text."""
        for name, event in self.events.items():
            for option in options(event):
                self.assertNotRegex(option, rf"name = {re.escape(name)}\.[tdf]\b")

    def test_a_modifier_from_two_events_of_one_country_never_stacks(self):
        """A second add_modifier of the same name counts double. Each site drops the old copy first."""
        sites = defaultdict(lambda: defaultdict(list))
        for name, event in self.events.items():
            if not re.match(r"te_(asia|meaf|amer|pact|thaw)46", name):
                continue
            trigger = re.search(r"\n\ttrigger = \{ *\n(.*?)\n\t\}", event, re.S)
            countries = re.findall(r"^\t\tc:(\w+) \?= this", trigger[1] if trigger else "", re.M)
            for option in options(event):
                for modifier in re.findall(r"add_modifier = \{ name = (\w+)", option):
                    for country in countries:
                        sites[modifier][country].append((name, DROP.format(modifier) in option))
        checked = 0
        for modifier, countries in sites.items():
            for country, found in countries.items():
                if modifier in APART or len({name for name, _ in found}) < 2:
                    continue
                checked += 1
                self.assertEqual([], sorted({name for name, drops in found if not drops}), f"{modifier} of {country} isn't dropped first")
        self.assertGreater(checked, 15)

    def test_the_better_answer_keeps_its_price(self):
        for event, answers in WEIGHED.items():
            for letter, weighs in answers.items():
                with self.subTest(event=event, answer=letter):
                    [option] = [o for o in options(self.events[event]) if re.search(rf"name = {re.escape(event)}\.{letter}\b", o)]
                    for what in weighs:
                        self.assertIn(what, option)

    def test_roads_opened_again_leave_the_way_out_through_berlin(self):
        """Closing the roads has a prize only if every way of opening them, the entry's button included, gives it up."""
        for event, letter in (("te_ecw.20", "b"), ("te_ecw.20", "c"), ("te_ecw.24", "a")):
            [option] = [o for o in options(self.events[event]) if f"name = {event}.{letter}" in o]
            self.assertIn("te_ecw_open_the_city = yes", option)
        buttons = read(MOD / "common/scripted_buttons/te_ecw_buttons.txt")
        button = re.search(r"^te_ecw_lift_blockade_button = \{.*?^\}", buttons, re.M | re.S)[0]
        self.assertIn("te_ecw_open_the_city = yes", button)

    def test_nothing_begins_after_1955(self):
        """No story of the American set opens later. The others may end one that began earlier."""
        text = read(MOD / "common/on_actions/zz_te_amer46_on_actions.txt")
        ends = {}
        for block in text.split("limit = {")[1:]:
            event = re.search(r"NOT = \{ has_global_variable = te_amer46_sent_(\d+) \}", block)
            end = re.search(r"game_date < (\d{4})", block)
            if event and end:
                ends.setdefault(int(event[1]), int(end[1]))
        self.assertGreater(len(ends), 40)
        late = {event for event, year in ends.items() if year > 1956}
        # Peron's quarrel with the Church began in 1954
        self.assertLessEqual(late, {10})

    def test_macarthur_is_dismissed_over_china(self):
        self.assertIn("c:PCN ?= { var:te_ecw_korea_side ?= 1 }", self.events["te_amer46.52"])

    def test_a_fallen_mendes_france_is_not_named(self):
        self.assertIn("trigger = { global_var:te_amer46_mendes ?= 1 }", self.events["te_meaf46.95"])
        self.assertRegex(self.sent, r"te_amer46_new_cabinet = \{\s+te_amer46_mendes_falls = yes")

    def test_no_ai_is_a_candidate_for_a_big_union_before_1966(self):
        """A candidate's AI opens the unification play whatever ai_will_do says (the twenty-fourth test game)."""
        ours = read(MOD / "common/country_formation/zz_te_late_start_formations.txt")
        main = read(MOD.parents[1] / "common/country_formation/te_formable_countries.txt")
        for text, tags in ((ours, ("REPLACE:GER", "REPLACE:ITA", "REPLACE:YUG")), (main, ("BHA", "NUS", "ZHO", "BKF"))):
            for tag in tags:
                with self.subTest(tag=tag):
                    entry = re.search(rf"^{tag} = \{{(.*?)^\}}", text, re.M | re.S)[1]
                    who = entry.split("can_be_formation_candidate = {")[1]
                    self.assertRegex(who, r"^\s*(#.*\s*)?OR = \{\s+is_ai = no\s+te_ai_may_found_unions = yes\s+\}")

    def test_west_germany_is_bound_and_no_subject(self):
        """Its own country from the first day, with three treaties; what tested for America's subject asks for the statute too."""
        effects = read(MOD / "common/scripted_effects/te_ls_germany.txt")
        self.assertIn("te_ls_statute_begins = yes", read(MOD / "common/scripted_effects/te_late_start_settlements.txt"))
        for tag in ("USA", "GBR", "FRA"):
            self.assertIn(f"te_ls_sign_with = {{ TAG = {tag} }}", self.events["te_ls_germany.3"])
        for article in ("guarantee_independence", "military_access"):
            self.assertIn(f"article = {article}", effects)
        self.assertIn("te_ls_statute_ends = yes", read(MOD / "common/scripted_effects/te_ecw_fifties_effects.txt"))
        for name in ("te_ecw_triggers", "te_ecw_fifties_triggers"):
            triggers = read(MOD / f"common/scripted_triggers/{name}.txt")
            self.assertIn("te_ls_answers_to_america = yes", triggers)
            self.assertNotIn("is_subject_of = c:USA", triggers)

    def test_the_victors_answer_a_germany_with_austria(self):
        self.assertIn("te_ls_germany_month = yes", read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt"))
        self.assertIn("te_ls_object_to_germany = yes", self.events["te_ls_germany.1"])
        self.assertIn("te_ls_free_austria = yes", self.events["te_ls_germany.2"])

    def test_nothing_is_queued_before_its_trigger_can_hold(self):
        """The engine drops a delayed event whose trigger is false on the day it is queued. The demand waited for objections that
        nobody had made yet."""
        effects = read(MOD / "common/scripted_effects/te_ls_germany.txt")
        self.assertNotIn("id = te_ls_germany.2", effects)
        self.assertIn("trigger_event = { id = te_ls_germany.2 popup = yes }", self.events["te_ls_germany.4"])
        self.assertIn("trigger_event = { id = te_ls_germany.4 days = 25 }", effects)
        self.assertNotIn("\n\ttrigger = {", self.events["te_ls_germany.4"])

    def test_one_germany_may_have_an_army(self):
        settlements = read(MOD / "common/scripted_effects/te_late_start_settlements.txt")
        one_germany = re.search(r"^te_late_start_one_germany = \{.*?^\}", settlements, re.M | re.S)[0]
        self.assertIn("te_ls_may_have_army = yes", one_germany)

    def test_everyone_the_german_merger_changes_is_told(self):
        """Jake, 2026-12-30: the American zone's player found new laws and a new map, and no word about it. Whoever plays a zone
        that is annexed goes on in the country that takes it in, and the power that decided is not told of its own decision."""
        settlements = read(MOD / "common/scripted_effects/te_late_start_settlements.txt")
        told = read(MOD / "common/scripted_effects/te_ls_told.txt")
        bodies = {m[1]: m[0] for m in re.finditer(r"^(\w+) = \{.*?^\}", settlements + "\n" + told, re.M | re.S)}
        for name in ("te_late_start_two_germanies", "te_late_start_one_germany"):
            body = bodies[name]
            self.assertLess(body.index("te_ls_told_zones_join = yes"), body.index("te_late_start_join_western_zones = yes"), name)
        one = bodies["te_late_start_one_germany"]
        self.assertLess(one.index("te_ls_told_east_joins = yes"), one.index("annex = c:GSV"))
        self.assertGreater(one.index("te_ls_told_one_germany = yes"), one.index("change_tag = GER"))
        self.assertIn("te_ls_play_on_as = { TAG = GUS }", bodies["te_ls_told_zone_given"])
        self.assertIn("c:GSV = { te_ls_play_on_as = { TAG = GUS } }", bodies["te_ls_told_east_joins"])
        self.assertIn("NOT = { this = ROOT }", bodies["te_ls_told_superpower"])
        sent = {f"te_ls_germany.{n}" for n in re.findall(r"te_ls_germany\.(\d+)", told)}
        self.assertEqual({f"te_ls_germany.{n}" for n in range(5, 12)}, sent)
        for event in sent:
            self.assertNotIn("\n\ttrigger = {", self.events[event], f"{event}: false on the day it is sent, it would be dropped")
            self.assertEqual(1, self.events[event].count("default_option = yes"), event)
            self.assertNotRegex(self.events[event], r"\n\t\t(?:change_|add_|set_|remove_)", f"{event} only tells")

    def test_the_allies_answer_before_america_is_asked(self):
        """Britain and France say what they want for their zones, and every answer clears the wait that holds America's question back."""
        triggers = read(MOD / "common/scripted_triggers/te_late_start_triggers.txt")
        for name in ("te_late_start_zones_can_join", "te_late_start_zones_are_whole"):
            body = re.search(rf"^{name} = \{{.*?^\}}", triggers, re.M | re.S)[0]
            self.assertEqual(2, body.count("te_ls_zone_will_join = "), name)
        pulse = read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt")
        block = pulse[pulse.index("has_global_variable = te_late_start_sent_6"):pulse.index("id = te_late_start.6 ")]
        self.assertIn("te_ls_allies_have_answered = yes", block)
        for event in ("te_ls_terms.1", "te_ls_terms.2"):
            for option in options(self.events[event]):
                self.assertIn("te_ls_has_answered = ", option, event)
        settlements = read(MOD / "common/scripted_effects/te_late_start_settlements.txt")
        two = re.search(r"^te_late_start_two_germanies = \{.*?^\}", settlements, re.M | re.S)[0]
        self.assertLess(two.index("te_late_start_join_western_zones = yes"), two.index("te_ls_carry_out_terms = yes"))
        self.assertLess(two.index("te_ls_carry_out_terms = yes"), two.index("te_ls_told_two_germanies = yes"))

    def test_one_germany_needs_every_zone(self):
        """Neither Washington's offer nor Moscow's comes while Britain or France keeps a zone out."""
        [offer] = [o for o in options(self.events["te_late_start.6"]) if "name = te_late_start.6.b\n" in o]
        self.assertIn("te_ls_nobody_keeps_a_zone = yes", offer)
        fifties = read(MOD / "common/scripted_triggers/te_ecw_fifties_triggers.txt")
        one = re.search(r"^te_ecw_germany_can_be_one = \{.*?^\}", fifties, re.M | re.S)[0]
        self.assertIn("te_ls_nobody_keeps_a_zone = yes", one)

    def test_the_ruhr_has_one_master_at_a_time(self):
        """France's firmer hold of 1950 takes the place of the authority of 1949, and the pool takes over from it."""
        effects = read(MOD / "common/scripted_effects/te_ecw_fifties_effects.txt")
        for name in ("te_ecw_hold_the_ruhr", "te_ecw_open_pool"):
            body = re.search(rf"^{name} = \{{.*?^\}}", effects, re.M | re.S)[0]
            self.assertIn("te_ls_end_ruhr_authority = yes", body, name)

    def test_india_answers_before_london_is_asked(self):
        """India's answer comes first, weighs on London's, and is asked for again when London puts the question off."""
        pulse = read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt")
        self.assertLess(pulse.index("te_ls_ask_india = yes"), pulse.index("id = te_late_start.4 "))
        self.assertIn("NOT = { has_global_variable = te_ls_india_answering }", pulse)
        answers = set()
        for option in options(self.events["te_ls_india.1"]):
            answers.add(re.search(r"te_ls_india_answers = \{ ANSWER = (\d) \}", option)[1])
        self.assertEqual({"1", "2", "3"}, answers)
        london = {re.search(r"name = te_late_start\.4\.(\w)", o)[1]: o for o in options(self.events["te_late_start.4"])}
        self.assertRegex(london["e"], r"trigger = \{ global_var:te_ls_india_answer \?= 2 \}")
        self.assertIn("remove_global_variable = te_ls_india_asked", london["c"])
        self.assertIn("id = te_ls_india.2 ", london["c"])
        self.assertNotIn("WHAT = wait", london["c"])

    def test_indonesia_answers_before_the_dutch_are_asked(self):
        """Both times its answer comes first and picks what the Dutch can say, and a Dutch refusal in 1949 brings both questions back."""
        pulse = read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt")
        for which, number, dutch in (("indonesia", 1, 8), ("the_hague", 2, 9)):
            asked = pulse.index(f"te_ls_ask_indonesia = {{ WHICH = {which} EVENT = te_ls_indonesia.{number} ")
            sent = pulse.index(f"id = te_late_start.{dutch} ")
            self.assertLess(asked, sent)
            self.assertIn("NOT = { has_global_variable = te_ls_indonesia_answering }", pulse[asked:sent])
            answers = [re.search(rf"te_ls_indonesia_answers = \{{ WHICH = {which} ANSWER = (\d) \}}", o)[1] for o in options(self.events[f"te_ls_indonesia.{number}"])]
            self.assertEqual(["1", "2", "3"], answers)
        self.assertIn("NOT = { has_global_variable = te_late_start_later_indies }", pulse[asked:sent])
        reply = {re.search(r"name = te_late_start\.8\.(\w)", o)[1]: o for o in options(self.events["te_late_start.8"])}
        # One default for whatever Indonesia said
        self.assertEqual({"a", "e"}, {name for name, o in reply.items() if "default_option = yes" in o})
        self.assertIn("trigger = { te_ls_indonesia_will_sign = yes }", reply["a"])
        self.assertIn("trigger = { te_ls_indonesia_will_sign = no }", reply["e"])
        self.assertNotIn("\n\t\ttrigger = {", reply["b"])
        keep = re.search(r"^te_ls_keep_the_indies = \{.*?^\}", read(MOD / "common/scripted_effects/te_ls_indonesia.txt"), re.M | re.S)[0]
        self.assertIn("remove_global_variable = te_ls_the_hague_asked", keep)
        self.assertLess(keep.index("id = te_ls_indonesia.3 "), keep.index("te_late_start_ask_once_more = { WHAT = indies SENT = te_late_start_sent_9 }"))

    def test_a_country_changed_by_another_ones_choice_is_told(self):
        """te_ls_told.1 to .32: each is sent, each text can be reached, and none of them does anything or can be dropped."""
        script = "\n".join(read(p) for folder in ("events", "common/scripted_effects") for p in sorted((MOD / folder).glob("*.txt")))
        told = {name: body for name, body in self.events.items() if name.startswith("te_ls_told.")}
        self.assertEqual({f"te_ls_told.{n}" for n in range(1, 33)}, set(told))
        sent = {}
        for event, what in re.findall(r"te_ls_(?:tell|hear|tell_the_protected) = \{(?: TAG = \w+)? EVENT = (te_ls_told\.\d+) WHAT = (\w+) \}", script):
            sent.setdefault(event, set()).add(what)
        for event in re.findall(r"te_ls_world_tell = \{ EVENT = (te_ls_told\.\d+) KNOWS", script):
            sent.setdefault(event, set()).add("world")
        for event in re.findall(r"te_ls_play_on_as_told = \{ TAG = \w+ EVENT = (te_ls_told\.\d+) \}", script):
            sent.setdefault(event, set())
        self.assertEqual(set(told), set(sent))
        for event, body in told.items():
            with self.subTest(event):
                self.assertNotIn("\n\ttrigger = {", body, "false on the day it is sent, it would be dropped")
                self.assertEqual(1, body.count("default_option = yes"))
                self.assertNotRegex(body, r"\n\t\t(?:change_|add_|set_|remove_)", "it only tells")
                read_here = set(re.findall(r"has_variable = te_ls_told_(\w+)", body))
                self.assertLessEqual(read_here, sent[event], "a text for something nobody sends")
                texts = len(re.findall(rf"desc = {re.escape(event)}\.d", body))
                self.assertLessEqual(len(sent[event] - {"news"}), max(texts, 1), "sent for something it has no text for")

    def test_a_country_changed_a_little_gets_a_notice(self):
        """Every te_ls_note_ is defined, has text and is sent, and nobody gets a notice and an event for one and the same option."""
        notes = set(re.findall(r"^te_ls_note_(\w+) = \{", read(MOD / "common/messages/te_ls_told_messages.txt"), re.M))
        text = read(MOD / "localization/english/te_ls_notes_l_english.yml")
        for note in sorted(notes):
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"\n notification_te_ls_note_{note}_{part}:0 ", text)
        sent = set()
        for path in sorted((MOD / "events").glob("*.txt")):
            for option in re.findall(r"^\toption = \{\n.*?^\t\}", read(path), re.M | re.S):
                noticed = re.findall(r"te_ls_notice = \{ TAG = (\w+) NOTE = (\w+) \}", option)
                sent |= {note for _, note in noticed} | set(re.findall(r"te_ls_notice_\w+ = \{(?: WHO = [\w:]+)? NOTE = (\w+) \}", option))
                told = set(re.findall(r"te_ls_tell\w* = \{ TAG = (\w+)", option))
                self.assertFalse(told & {tag for tag, _ in noticed}, option[:80])
        # What chance decides is told where it is drawn
        sent |= set(re.findall(r"te_ls_notice = \{ TAG = \w+ NOTE = (\w+) \}", read(MOD / "common/scripted_effects/te_thaw46_effects.txt")))
        for name in ("te_ls_standing", "te_late_start_cabinets"):
            sent |= set(re.findall(r"post_notification = te_ls_note_(\w+)", read(MOD / f"common/scripted_effects/{name}.txt")))
        self.assertEqual(notes, sent)

    def test_the_world_hears_of_the_largest_events(self):
        """te_ls_world: every event and notice has its text and is sent, and nobody hears of one and the same thing twice."""
        script = {p.name: read(p) for folder in ("events", "common/scripted_effects") for p in sorted((MOD / folder).glob("*.txt"))}
        every = "\n".join(script.values())
        text = read(MOD / "localization/english/te_ls_world_l_english.yml")
        helpers = {name: body for name, body in re.findall(r"^(te_ls_world_\w+) = \{\n(.*?)^\}", script["te_ls_world.txt"], re.M | re.S)}
        for name in ("te_ls_world_tell", "te_ls_world_note"):
            self.assertIn("is_player = yes\n\t\t\t\tNOT = { $KNOWS$ = yes }", helpers[name])
        knows = {}
        for name, body in re.findall(r"^(te_ls_knows_of_\w+) = \{\n(.*?)^\}", read(MOD / "common/scripted_triggers/te_ls_world.txt"), re.M | re.S):
            knows[name] = set(re.findall(r"c:(\w+) \?= this", body))
        calls = re.findall(r"te_ls_world_\w+ = \{[^}]*KNOWS = (te_ls_\w+) \}", every)
        self.assertEqual(set(knows) - {"te_ls_knows_of_the_sudan"}, set(calls))

        notes = set(re.findall(r"^te_ls_note_world_(\w+) = \{", read(MOD / "common/messages/te_ls_world_messages.txt"), re.M))
        sent = {note for call in re.findall(r"te_ls_world_note = \{ NOTE = (\S+) ", every)
                for note in ([call.replace("$SIDE$", side) for side in ("NKO", "SKO")] if "$" in call else [call])}
        self.assertEqual(notes, sent | {"new_country"})
        for note in sorted(notes):
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"\n notification_te_ls_note_world_{note}_{part}:0 ", text)

        events = {name: body for name, body in self.events.items() if name.startswith("te_ls_world.")}
        self.assertEqual(set(events), set(re.findall(r"te_ls_world_tell = \{ EVENT = (te_ls_world\.\d+) ", every)))
        for event, body in events.items():
            with self.subTest(event):
                self.assertNotIn("\n\ttrigger = {", body, "false on the day it is sent, it would be dropped")
                self.assertEqual(1, body.count("default_option = yes"))
                self.assertNotRegex(body, r"\n\t\t(?:change_|add_|set_|remove_)", "it only tells")

        # Whoever gets a notice or an event from the same block isn't told a second time
        blocks = [b for s in script.values() for b in re.findall(r"^(?:\toption|\w+) = \{\n.*?^\t?\}", s, re.M | re.S)]
        checked = 0
        for block in blocks:
            for call in re.findall(r"te_ls_world_\w+ = \{[^}]*KNOWS = (te_ls_knows_of_\w+) \}", block):
                told = set(re.findall(r"te_ls_(?:tell|notice) = \{ TAG = (\w+) ", block))
                told |= set(re.findall(r"c:(\w+) \??= \{ (?:te_ls_hear|trigger_event = \{ id = \S+ days = \d+ popup)", block))
                # te_thaw46_brigade_lands draws one of two, and Moscow is told of one of them
                self.assertLessEqual(told - ({"RUS"} if call.endswith("the_landing_lost") else set()), knows[call], f"{call}: {block[:60]}")
                checked += bool(told)
        self.assertGreater(checked, 15)

    def test_hong_kong_is_asked_about_once_and_answered(self):
        """Each of Britain's four answers sends China the event that fits it, and only a demand comes back to London."""
        self.assertEqual([("1", "2"), ("2", "2"), ("3", "3"), ("4", "2")],
                         re.findall(r"te_ls_hk_answer = \{ ANSWER = (\d) EVENT = te_ls_hongkong\.(\d) \}", self.events["te_ls_hongkong.1"]))
        self.assertEqual(["te_ls_hongkong.2"], [name for name, body in self.events.items() if "id = te_ls_hongkong.4 " in body])
        self.assertIn("NOT = { has_global_variable = te_ls_hk_sent }", read(MOD / "common/scripted_effects/te_ls_hongkong.txt").split("te_ls_hk_month = {")[1].split("\n}")[0])

    def test_every_war_that_the_world_hears_of_ends(self):
        """A player who was told that a war began is told how it ended."""
        every = "\n".join(read(p) for p in sorted((MOD / "common/scripted_effects").glob("*.txt")))
        for begins, ends in (("te_ls_told.30", "te_ls_world.7"), ("te_ls_told.31", "te_ls_world.8"), ("te_ls_told.32", "te_ls_world.9"),
                             ("te_ls_world.1", "te_ls_world.2"), ("te_ls_world.3", "te_ls_world.4"), ("te_ls_world.5", "te_ls_world.6"),
                             ("te_ls_world.10", "te_ls_world.11")):
            self.assertIn(f"te_ls_world_tell = {{ EVENT = {begins} ", every)
            self.assertIn(f"te_ls_world_tell = {{ EVENT = {ends} ", every)

    def test_whoever_plays_a_country_that_is_annexed_plays_on(self):
        """An option that annexes a country by event first moves its player to the country that takes it in."""
        for path in [*sorted((MOD / "events").glob("*.txt")), *sorted((MOD / "common/scripted_effects").glob("*.txt"))]:
            text = read(path)
            for found in re.finditer(r"\bannex(?:_with_incorporation)? = c:(\w+)", text):
                if found[1] in ("GUK", "GFR", "GSV"):  # te_ls_told_zones_join and te_ls_told_east_joins, tested above
                    continue
                before = text[max(0, found.start() - 1200):found.start()]
                self.assertRegex(before, r"play_as = (?:c|scope):|te_ls_play_on_as(?:_told)? = ", f"{path.name}: {found[0]}")

    def test_a_sorted_pick_says_how_many(self):
        """Without `max`, an `ordered_` effect runs for every match, and a scope saved in it is the last one, not the first."""
        for path in sorted((MOD / "common").rglob("*.txt")) + sorted((MOD / "events").glob("*.txt")):
            for found in re.finditer(r"^(\t+)ordered_\w+ = \{\n(.*?)^\1\}", read(path), re.M | re.S):
                self.assertRegex(found[2], r"\bmax = ", f"{path.name}: {found[0][:60]}")

    def test_the_very_old_who_come_later_live_on(self):
        """The engine draws a natural death at about 75. Two men older than 70 are made by events and really lived for years."""
        effects = "\n".join(read(p) for p in (MOD / "common/scripted_effects").glob("*.txt"))
        for who in ("te_late_start_GUK_konrad_adenauer", "te_meaf46_SYR_hashim_al_atassi"):
            self.assertRegex(effects, rf"template = {who}\s+on_created = \{{[^{{}}]*te_late_start_lives_on = \{{ DAYS = \d+ \}}")

class DayOneTest(unittest.TestCase):
    """History's activate_law and force_resource_discovery fire the same hooks as play, so what they set must not be told as
    news. The Soviet player of December 27, 2026 had eleven language questions, an oil rush and a revolution on day one."""

    @classmethod
    def setUpClass(cls):
        cls.countries = {}
        for path in sorted((MOD / "common/history/countries").glob("*.txt")):
            for m in re.finditer(r"^\tc:(\w+) \?= \{\n(.*?)^\t\}", read(path), re.M | re.S):
                cls.countries[m[1]] = cls.countries.get(m[1], "") + m[2]
        cls.systems = read(MOD / "common/scripted_effects/te_late_start_systems.txt")

    def having(self, law: str) -> set[str]:
        return {tag for tag, body in self.countries.items() if f"law_type:{law}\n" in body}

    def test_no_council_republic_rises_on_the_first_day(self):
        republics = self.having("law_council_republic")
        self.assertIn("RUS", republics)
        for tag in republics:
            with self.subTest(tag):
                self.assertRegex(self.countries[tag], r"set_variable = rcw_russian_faction\n"
                                 r"\t\tactivate_law = law_type:law_council_republic\n\t\tremove_variable = rcw_russian_faction\n")
        settled = set(re.findall(r"te_late_start_settled_revolution = \{ TAG = (\w+) \}", self.systems))
        self.assertEqual(republics, settled, "each gets State and Revolution, which the event would have brought")
        self.assertLessEqual(set(re.findall(r"te_late_start_social_revolution = \{ TAG = (\w+) \}", self.systems)), republics)
        self.assertIn("te_late_start_settled_revolutions = yes", read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt"))

    def test_no_old_republic_stamps_out_its_king_on_the_first_day(self):
        """Every country holds a monarchy as the game loads, so the law of a long republic opened Stamp Out Monarchism (game M)."""
        for law in ("law_presidential_republic", "law_parliamentary_republic", "law_corporate_state"):
            tags = self.having(law)
            self.assertTrue(tags, law)
            for tag in tags:
                with self.subTest(tag):
                    self.assertRegex(self.countries[tag], r"set_variable = monarchy_stamped_out_var\n"
                                     rf"\t\tactivate_law = law_type:{law}\n\t\tremove_variable = monarchy_stamped_out_var\n")
        self.assertIn("te_late_start_no_old_kings = yes", read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt"))

    def test_old_fields_start_no_rush(self):
        """Oil!, Rubber Rush and Gold Rush! each wait while the country has the variable of an earlier one. A find in one part of
        a split state is told to the owners of the others too: one side's rubber in Mozambique once gave the other a rush there."""
        owners = defaultdict(set)
        for path in (MOD / "common/history/states").glob("*.txt"):
            for m in re.finditer(r"^\ts:STATE_(\w+) = \{(.*?)^\t\}", read(path), re.M | re.S):
                owners[m[1]] |= set(re.findall(r"country = c:(\w+)", m[2]))
        checked = {}
        for path in (MOD / "common/history/buildings").glob("*.txt"):
            for m in re.finditer(r"^\ts:STATE_(\w+) = \{(.*?)^\t\}", read(path), re.M | re.S):
                before, find, _ = m[2].partition("force_resource_discovery")
                if find:
                    checked[m[1]] = set(re.findall(r"region_state:(\w+) = \{ owner = \{ te_late_start_old_finds = yes \} \}", before))
                    self.assertEqual(owners[m[1]], checked[m[1]], m[1])
        self.assertGreater(len(checked), 80)
        self.assertEqual({"INC", "VNM"}, checked["MEKONG"], "both hold a part of it, and only one has the rubber")
        effect = self.systems.split("te_late_start_old_finds = {")[1].split("\n}")[0]
        for variable in ("oil_rush_active", "rubber_rush_event_var", "goldrush_active"):
            self.assertIn(f"set_variable = {{ name = {variable} days = 31 }}", effect)

    def test_every_language_reform_says_what_it_reforms(self):
        """Without a kind of reform, the yearly pool would ask for one (extra_law_events.25)."""
        kinds = "|".join(("national_script", "simplification", "revival"))
        extra = read(MOD / "common/history/extra_history.txt")
        told = {m[1] for m in re.finditer(r"\n\tc:(\w+) \?= \{\n(.*?)\n\t\}", extra, re.S)
                if re.search(rf"type = amendment_langreform_({kinds})\b", m[2])}
        self.assertEqual(self.having("law_state_led_language_reform"), told)

    def test_the_laws_of_loading_announce_no_king(self):
        """Every country holds a monarchy for a moment as the game loads, and vanilla asks France and Spain for a king then."""
        for tag in ("FRA", "SPA"):
            self.assertNotIn("law_type:law_monarchy", self.countries[tag])
        retired = events()
        self.assertIn("\ttrigger = {\n\t\tte_past_start_date = yes\n\t}", retired["french_pretenders.7"])
        entry = read(MOD / "common/journal_entries/te_late_start_retired_entries.txt").split("REPLACE:je_spain_provisional_government = {")[1]
        self.assertRegex(entry, r"flags = \{ hidden invalid_outcome \}[^}]*trigger = \{\s*always = yes")

    def test_settled_questions_are_not_asked(self):
        extra = read(MOD / "common/history/extra_history.txt")
        for tag in ("FRA", "SPA"):
            self.assertIn(f"c:{tag} ?= {{ set_variable = je_vernacular_policy_var }}", extra)
        # The Sagrada Familia's second stage needs the first one standing, its mark, and no question whether to begin
        self.assertIn('building = "building_sagrada_familia_cathedral_1"', read(MOD / "common/history/buildings/te_late_start_landmarks.txt"))
        self.assertIn("set_variable = sagrada_familia_stage_complete_1_var", extra)
        self.assertRegex(events()["sagrada_familia.1"], r"trigger = \{\s*always = no")
        self.assertRegex(events()["communism.10"], r"trigger = \{\s*always = no")

    def test_a_country_founded_later_finds_the_old_business_done(self):
        """Marks set only by history missed India, Israel and every other country founded or freed during play."""
        extra = read(MOD / "common/history/extra_history.txt")
        self.assertIn("\tevery_country = { te_late_start_old_business = yes }\n", extra)
        effect = self.systems.split("\nte_late_start_old_business = {")[1].split("\n}")[0]
        self.assertIn("set_variable = te_late_start_old_business_done", effect)
        actions = read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt")
        self.assertRegex(actions, r"on_monthly_pulse_country = \{\s*on_actions = \{[^}]*\bte_late_start_new_country\b")
        self.assertRegex(actions, r"\nte_late_start_new_country = \{\s*trigger = \{\s*NOT = \{ has_variable = te_late_start_old_business_done \}"
                                  r"\s*\}\s*effect = \{\s*te_late_start_old_business = yes")

    def test_entries_of_the_19th_century_never_open(self):
        """Jake, 2026-12-28: these opened in 1946, or could in a country founded later."""
        retired = read(MOD / "common/journal_entries/te_late_start_retired_entries.txt")
        for entry in ("je_ukraine_cultural_renaissance", "je_belarus_cultural_renaissance", "je_spanish_anarchism", "je_communism_1",
                      "je_the_red_scare", "je_scotland_yard", "je_romanticism", "je_realism", "je_camera", "je_film",
                      "je_liberalism_1", "je_corn_laws", "je_south_american_national_identity_emergence",
                      "je_urbanization_events_2"):
            body = retired.split(f"\nREPLACE:{entry} = {{")[1].split("\n}")[0]
            for block in ("is_shown_when_inactive", "possible"):
                self.assertRegex(body, block + r" = \{\s*always = no\s*\}", entry)

    def test_events_of_another_time_stay_away(self):
        """The game of December 30, 2026 logged each of these in 1946, or a country that could have got it."""
        found = events()
        for name in ("caudillo.1", "historical_events.1", "rubber_events.1", "suffragist_events.3", "suffragist_events.4", "amazon.2",
                     "amazon.4", "utopian.1", "slave_revolt.1", "india_events.8"):
            self.assertRegex(found[name], r"trigger = \{\s*always = no", name)
        retired = read(MOD / "common/journal_entries/te_late_start_retired_entries.txt")
        self.assertRegex(retired.split("\nREPLACE:je_boxer_rebellion = {")[1], r"is_shown_when_inactive = \{\s*always = no")
        self.assertRegex(read(MOD / "common/decisions/te_late_start_retired_decisions.txt"),
                         r"REPLACE:revive_olympic_games_decision = \{\s*is_shown = \{\s*always = no")
        self.assertIn("\tset_global_variable = fra_annexed_savoy\n", read(MOD / "common/history/extra_history.txt"))
        effect = self.systems.split("\nte_late_start_old_business = {")[1].split("\n}")[0]
        for mark in ("budapest_made_capital_var", "princely_state_decision_taken"):
            self.assertIn(f"set_variable = {mark}", effect)

    def test_the_caudillos_are_gone_whenever_vanilla_brings_them(self):
        """Vanilla's armed forces bring them to every Latin American country made in any year, a revolution's winner too."""
        actions = read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt")
        self.assertIn("\t\tevery_country = { te_late_start_no_caudillos = yes }\n", actions)
        self.assertRegex(actions, r"on_monthly_pulse_country = \{\s*on_actions = \{[^}]*\bte_late_start_caudillos_again\b")
        effect = self.systems.split("\nte_late_start_no_caudillos = {")[1].split("\n}")[0]
        self.assertIn("remove_modifier = age_of_caudillos_modifier", effect)
        self.assertIn("remove_ideology = ideology_caudillismo", effect)

    def test_entries_the_main_mod_replaces_too_are_closed_in_the_last_file(self):
        """Portugal's Regeneration was closed in a file read before the main mod's own REPLACE of it."""
        def replaced(folder: Path) -> dict[str, str]:
            return {name: path.name for path in sorted((folder / "common/journal_entries").glob("*.txt"))
                    for name in re.findall(r"^REPLACE:(\w+)", read(path), re.M)}
        main, ours = replaced(MOD.parents[1]), replaced(MOD)
        both = set(main) & set(ours)
        self.assertIn("je_portugal_regeneration", both)
        for name in both - {"je_south_american_national_identity_emergence"}:     # its flag closes it as well
            self.assertGreater(ours[name], main[name], name)

    def test_married_monarchs_do_not_marry_again(self):
        """Vanilla's royal wedding takes a ruler or heir without is_married for single."""
        single = {("GBR", "Elizabeth"), ("BEL", "Charles"), ("BEL", "Baudouin"), ("BUL", "Simeon II"), ("ITA", "Vittorio Emanuele"),
                  ("LUX", "Jean"), ("ROM", "Michael"), ("TNG", "Tupou IV")}
        christian = {"ETH", "RHS", "SAF", "CAN", "AST", "NZL", "TNG", "GBR", "BEL", "BUL", "DEN", "GRE", "HUN", "ITA", "LUX", "NET",
                     "NOR", "ROM", "SWE"}
        with (MOD / "data/married.csv").open(encoding="utf-8") as table:
            married = {(r["tag"], r["last"]) for r in csv.DictReader(table)}
        crowned = set()
        for path in (MOD / "data/leaders").glob("*.csv"):
            with path.open(encoding="utf-8-sig") as table:
                crowned |= {(r["tag"], r["last"]) for r in csv.DictReader(table)
                            if r["tag"] in christian and {"ruler", "heir"} & set(r["roles"].split(";"))}
        self.assertEqual(crowned - single, married)
        history = "".join(read(p) for p in (MOD / "common/history/characters").glob("*.txt"))
        self.assertEqual(len(married), history.count("set_variable = is_married"))

    def test_the_old_democracies_are_not_asked_to_rig_a_vote(self):
        """Jake, 2026-12-31: give them vanilla's Tradition of Free Elections. It attaches to a voting law on its list only."""
        extra = read(MOD / "common/history/extra_history.txt")
        block = extra.split("set_variable = free_elections_var")[0].rsplit("every_country = {", 1)[1]
        old = set(re.findall(r"c:(\w+) \?= this", block))
        self.assertLessEqual({"USA", "GBR", "FRA", "SWE", "CZH"}, old)
        self.assertFalse({"ITA", "JAP", "SAF", "COS"} & old, "docs/nations_method.md says why not")
        self.assertLessEqual(old, self.having("law_universal_suffrage"))
        self.assertIn("late_start_free_elections", self.systems)

    def test_old_harvests_have_no_pioneer(self):
        """Jake, 2026-12-30: America was the first country with petrochemicals on day one. The main mod gives the land without
        the event for a technology that history hands out, so its check needs both technologies to be history's."""
        self.assertRegex(self.countries["USA"], r"add_era_researched = era_6\n")
        self.assertIn("te_late_start_old_harvests = yes", read(MOD / "common/on_actions/zz_te_late_start_on_actions.txt"))
        triggers = read(MOD / "common/scripted_triggers/te_start_date_triggers.txt")
        self.assertRegex(triggers, r"\nte_past_start_date = \{\s*game_date > 1946\.1\.1\s*\}")

    def test_francos_spain_flies_red_and_yellow(self):
        """Vanilla flies the Falange's flag over any Spain with the Corporate State, at priority 750."""
        self.assertTrue({"law_type:law_corporate_state", "law_type:law_autocracy"} <= set(re.findall(r"law_type:\w+", str(self.countries["SPA"]))))
        flags = read(MOD / "common/flag_definitions/te_late_start_flags.txt")
        self.assertRegex(flags, r"INJECT:SPA = \{\s*flag_definition = \{\s*coa = te_ls_flag_spain\s")
        spain = flags.split("INJECT:SPA = {")[1]
        self.assertGreater(int(re.search(r"priority = (\d+)", spain)[1]), 750)

    def test_every_country_of_this_mod_has_a_flag(self):
        """Without a flag definition or a coat of arms of its tag a country flies a random one: twelve did until 2026-12-28."""
        flags = read(MOD / "common/flag_definitions/te_late_start_flags.txt")
        coats = "".join(read(path) for path in sorted((MOD / "common/coat_of_arms/coat_of_arms").glob("*.txt")))
        drawn = set(re.findall(r"^(\w+) = \{", coats, re.M))
        given = set(re.findall(r"^(?:INJECT:)?([A-Z]{3}) = \{", flags, re.M))
        for path in sorted((MOD / "common/country_definitions").glob("*.txt")):
            for tag in re.findall(r"^([A-Z]{3}) = \{", read(path), re.M):
                self.assertIn(tag, given | drawn)
        ours = {name for name in drawn if name.startswith("te_ls_flag_")}
        self.assertEqual(ours, set(re.findall(r"\bcoa = (te_ls_flag_\w+)", flags)))

    def test_recognized_countries_do_not_earn_recognition(self):
        """Recognizing China as the game opened came too late: its entry had opened, and only vanilla's event ends that."""
        extra = read(MOD / "common/history/extra_history.txt")
        block = re.search(r"\tevery_country = \{\n\t\tlimit = \{\n\t\t\tis_country_type = unrecognized\n(.*?)\n\t\}\n", extra, re.S)[1]
        self.assertIn("set_country_type = recognized", block)
        self.assertLessEqual({"CHI", "EGY", "ETH", "LIB", "PER", "SIA"}, set(re.findall(r"c:(\w+) \?= this", block)))
        entry = read(MOD / "common/journal_entries/te_late_start_recognition.txt")
        self.assertRegex(entry, r"flags = \{ hidden invalid_outcome \}[^}]*trigger = \{\s*is_country_type = recognized\s*\}")


if __name__ == "__main__":
    unittest.main()
