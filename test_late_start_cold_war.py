"""The 1946 companion's early Cold War chains (companions/late_start_1946/docs/cold_war_method.md)."""

import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
PARTS = {
    "events": "events",
    "pulse": "common/on_actions",
    "effects": "common/scripted_effects",
    "triggers": "common/scripted_triggers",
    "values": "common/script_values",
    "modifiers": "common/static_modifiers",
    "entries": "common/journal_entries",
    "buttons": "common/scripted_buttons",
    "bars": "common/scripted_progress_bars",
    "plays": "common/diplomatic_plays",
    "goals": "common/war_goal_types",
    "people": "common/character_templates",
}


def read(folder: str) -> str:
    """Every te_ecw file of a folder, without its comments."""
    files = sorted((MOD / folder).glob("*te_ecw_*.txt"))
    return "\n".join(re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig")) for path in files)


def names(text: str) -> set[str]:
    """What a file defines at its top level."""
    return set(re.findall(r"^([\w.]+) = \{", text, re.M))


class ColdWarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = {part: read(path) for part, path in PARTS.items()}
        cls.all = "\n".join(cls.text.values())
        loc = "\n".join(path.read_text(encoding="utf-8-sig") for path in sorted((MOD / "localization/english").glob("te_ecw_*.yml")))
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: #.*)?$', loc, re.M))
        cls.events = dict(re.findall(r"^(te_ecw\.\d+) = \{(.*?)^\}", cls.text["events"], re.M | re.S))

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_ecw\.\d+)", self.all)))

    def test_every_event_offers_an_option_to_whoever_gets_it(self):
        # .27 shares four options between two outcomes and two sides
        for name, body in self.events.items():
            if "hidden = yes" in body:
                continue
            options = re.findall(r"^\toption = \{(.*?)^\t\}", body, re.M | re.S)
            self.assertEqual(1, sum("default_option = yes" in o for o in options), name)
            open_to_all = [o for o in options if "\t\ttrigger = {" not in re.sub(r"\t\tai_chance = \{.*", "", o, flags=re.S)]
            self.assertTrue(open_to_all or name == "te_ecw.27", name)

    def test_every_text_exists_and_is_used(self):
        script = self.all.replace("$BY$", "5")
        used = set(re.findall(r"\b(?:title|desc|flavor|name|text|header|effect_header|conclusion_desc|custom_tooltip|first_name|last_name) = \"?"
                              r"((?:te_ecw|je_te_ecw)[\w.]+)", re.sub(r"variable = {\s*name = \w+", "", script)))
        used = {key for key in used if not key.startswith("te_ecw_sent")}
        for step in (5, 10, 15, 20):
            used |= {f"te_ecw_tension_{way}_{step}" for way in ("up", "down")}
        for entry in names(self.text["entries"]):
            used |= {entry, f"{entry}_reason"}
        for modifier in names(self.text["modifiers"]):
            used |= {modifier, f"{modifier}_desc"}
        used |= {"je_group_te_late_start", *names(self.text["plays"]), *(f"{play}_desc" for play in names(self.text["plays"]))}
        used |= {f"war_goal_{goal}{end}" for goal in names(self.text["goals"])
                 for end in ("", "_desc", "_sway_desc", "_type_name", "_type_desc")}
        self.assertEqual(set(), used - set(self.loc))
        self.assertEqual(set(), set(self.loc) - used)

    def test_everything_called_is_defined(self):
        defined = {part: names(text) for part, text in self.text.items()}
        calls = re.findall(r"\b(te_ecw_\w+) = (yes|no|\{ [A-Z]+ =)", self.all)
        self.assertEqual(set(), {name for name, _ in calls} - defined["effects"] - defined["triggers"])
        self.assertEqual(defined["modifiers"], set(re.findall(r"(?:add_modifier = \{ name|MODIFIER) = (te_ecw_\w+)", self.all)))
        self.assertEqual(defined["entries"], set(re.findall(r"JE = (je_te_ecw_\w+)", self.all)))
        self.assertEqual(defined["buttons"], set(re.findall(r"scripted_button = (\w+)", self.text["entries"])))
        self.assertEqual(defined["bars"], set(re.findall(r"scripted_progress_bar = (\w+)", self.text["entries"])))

    def test_every_variable_tested_is_set(self):
        sets = r"set_(?:global_)?variable = (?:\{ name = )?(te_ecw_\w+)"
        tested = set(re.findall(r"has_(?:global_)?variable = (te_ecw_\w+)|(?:global_)?var:(te_ecw_\w+)", self.all))
        self.assertEqual(set(), {a or b for a, b in tested} - set(re.findall(sets, self.all)))

    # ---- The two contests, run month by month on the script's own figures ----

    def rate(self, value: str, condition: str) -> float:
        """What the branch of a script value adds or subtracts where its limit names `condition`."""
        body = re.search(rf"^{value} = \{{(.*?)^\}}", self.text["values"], re.M | re.S)[1]
        branch = next(b for b in re.findall(r"^\tif = \{(.*?)^\t\}", body, re.M | re.S) if condition in b)
        sign, amount = re.findall(r"\b(add|subtract|multiply) = ([\d.]+)", branch)[-1]
        return -float(amount) if sign == "subtract" else float(amount)

    def greek_war(self, helpers) -> tuple[str, int]:
        """`helpers(month)` gives the names that count that month; month 1 is November 1946."""
        hold, american = 50.0, 0
        for month in range(1, 120):
            now = helpers(month)
            hold -= 1
            hold += sum(self.rate("te_ecw_front_change", name) for name in now)
            if "te_ecw_greece_american" in now:
                american += 1
                hold += self.rate("te_ecw_front_change", "te_ecw_greece_american >= 12") if american >= 12 else 0
                hold += 6 if american % 12 == 6 else 0      # an offensive a year
            if hold >= 100 or hold <= 0:
                return ("won" if hold >= 100 else "lost"), month
        return "neither", 0

    def test_the_war_in_greece_goes_as_it_did_with_american_help(self):
        neighbors = ["c:YUG", "c:ALB", "c:BUL"]
        result, month = self.greek_war(
            lambda m: neighbors + (["te_ecw_greece_british"] if m < 5 else ["te_ecw_greece_american"]))
        self.assertEqual("won", result)
        self.assertTrue(24 <= month <= 40, f"month {month}: the real war ended in October 1949, month 36")

    def test_greece_falls_without_help(self):
        result, month = self.greek_war(lambda m: ["c:YUG", "c:ALB", "c:BUL"] + (["te_ecw_greece_british"] if m < 5 else []))
        self.assertEqual("lost", result)
        self.assertTrue(12 <= month <= 24, month)

    def test_the_war_in_greece_always_ends(self):
        """In a test game it ran from 1946 to 1956 with the hold between 0 and 23: Greece paid alone and one neighbor sent arms."""
        body = re.search(r"^te_ecw_front_change = \{(.*?)^\}", self.text["values"], re.M | re.S)[1]
        closed = float(re.search(r"NOR = \{.*?\badd = ([\d.]+)", body, re.S)[1])
        late = self.rate("te_ecw_front_change", "te_ecw_greek_months >= 60")
        for payer in (["te_ecw_greece_british"], ["te_ecw_greece_american"], ["te_ecw_greece_alone"], []):
            for arms in ([], ["c:YUG"], ["c:ALB"], ["c:ALB", "c:BUL"], ["c:YUG", "c:ALB"], ["c:YUG", "c:ALB", "c:BUL"]):
                hold, month = 50.0, 0
                while 0 < hold < 100 and month < 120:
                    month += 1
                    hold += (-1 + sum(self.rate("te_ecw_front_change", name) for name in payer + arms)
                             + (0 if arms else closed) + (late if month >= 60 else 0))
                self.assertLess(month, 90, (payer, arms))

    def berlin(self, effort) -> dict[str, int]:
        """`effort(month)` is the American step; month 0 is July 1948."""
        stocks, seen = 45.0, {}
        for month in range(24):
            stocks += -10 + 4 * effort(month) + self.rate("te_ecw_berlin_change", "te_ecw_lift_british")
            if (6 + month) % 12 in (10, 11, 0, 1):
                stocks += self.rate("te_ecw_berlin_change", "te_ecw_is_winter")
            if stocks <= 0:
                seen.setdefault("empty", month)
            if stocks >= 80:
                seen.setdefault("full", month)
        return seen

    def test_a_growing_airlift_outlasts_the_blockade(self):
        self.assertIn('text = te_ecw_tt_lift_not_full', self.text["buttons"])
        grown = self.berlin(lambda m: min(4, 1 + m // 3))
        self.assertNotIn("empty", grown)
        self.assertTrue(8 <= grown["full"] <= 13, f"month {grown['full']}: the real blockade ended in May 1949, month 10")

    def test_an_airlift_left_as_it_began_loses_the_city(self):
        idle = self.berlin(lambda m: 1)
        self.assertNotIn("full", idle)
        self.assertTrue(4 <= idle["empty"] <= 10, idle)

    # ---- The Italian vote ----

    def test_whoever_hears_how_korea_ended_heard_it_begin(self):
        """A player of China read The Guns Stop in Korea and had never been told of a war (January 1, 2027)."""
        begins, ends = self.body("te_ecw_korea_war_begins"), self.body("te_ecw_korea_close")
        ends, brigades = ends.split("has_global_variable = te_ecw_sent_55")
        told = set(re.findall(r"c:(\w+) \?= \{ te_ls_hear = \{ EVENT = te_ls_told\.30", begins)) | set(re.findall(r"te_ecw_korea_tell_china = \{ TAG = (\w+)", begins))
        self.assertEqual({"USA"}, set(re.findall(r"c:(\w+) \?= \{ trigger_event = \{ id = te_ecw\.54 ", begins)))
        heard = r"c:(\w+) \?= \{ trigger_event = \{ id = te_ecw\.60 "
        self.assertEqual(told | {"USA"}, set(re.findall(heard, ends)))
        self.assertIn("CHI", told)
        # The others who are asked for a brigade (te_ecw.56) hear the end if they were
        asked = set(re.findall(r"te_ecw_korea_ask_brigade = \{ TAG = (\w+)", self.body("te_ecw_korea_war_month")))
        self.assertEqual(asked - told, set(re.findall(heard, brigades)))

    def test_a_china_that_is_not_communist_has_a_say_in_korea(self):
        """te_ecw.96: the north's side is open to a China that gets on badly with the south's friends, and the AI takes it only then."""
        event = self.body(r"te_ecw\.96")
        options = dict(re.findall(r"^\toption = \{\n\t\tname = te_ecw\.96\.(\w)\n(.*?)^\t\}", event, re.M | re.S))
        self.assertEqual(set("abceg"), set(options))
        self.assertNotIn("trigger = {", options["b"], "one answer is always open")
        for letter in "eg":
            self.assertIn("te_ecw_china_may_help_north = yes", options[letter])
            chance = options[letter].split("ai_chance = {")[1]
            self.assertIn("base = 0\n", chance)
            self.assertEqual(chance.count("modifier = {"), chance.count("te_ecw_china_is_against_the_south = yes"))
        self.assertIn("SIDE = SKO OTHER = NKO N = 2", options["a"])
        self.assertIn("SIDE = NKO OTHER = SKO N = 1", options["g"])
        # One China never gets both events
        self.assertIn("te_ecw_is_communist = no", self.body("te_ecw_other_china_can_join"))
        self.assertIn("te_ecw_is_communist = yes", self.body("te_ecw_china_can_join"))

    def test_a_communist_china_that_broke_with_moscow_has_its_own_say(self):
        """te_ecw.97 takes the place of .57, never comes beside it, and the AI fights for the south only if it leans west."""
        event = self.body(r"te_ecw\.97")
        options = dict(re.findall(r"^\toption = \{\n\t\tname = te_ecw\.97\.(\w)\n(.*?)^\t\}", event, re.M | re.S))
        self.assertEqual(set("abce"), set(options))
        self.assertNotIn("trigger = {", options["b"], "one answer is always open")
        self.assertIn("te_ecw_split_china_may_help_south = yes", options["e"])
        chance = options["e"].split("ai_chance = {")[1]
        self.assertIn("base = 0\n", chance)
        self.assertEqual(chance.count("modifier = {"), chance.count("te_ecw_split_china_leans_west = yes"))
        month = self.body("te_ecw_korea_war_month")
        self.assertEqual(2, month.count("NOT = { has_global_variable = te_ecw_sent_57 }\n\t\t\t\tNOT = { has_global_variable = te_ecw_sent_97 }"))
        asked = month.split("set_global_variable = te_ecw_sent_57")[1].split("id = te_ecw.57")[0]
        for block in (asked, self.body("te_ecw_china_borders_korea"), self.body("te_ecw_communist_china_on_yalu")):
            self.assertIn("te_ecw_has_left_moscow = no", block)

    def test_formosa_offers_and_whoever_leads_the_war_answers(self):
        """An effect joins ROOT to a war, so the Nationalists join in an event of their own, and a truce with the other China ends first."""
        asks = self.body("te_ecw_taiwan_asks")
        self.assertEqual(2, asks.count("id = te_ecw.100 "))
        self.assertNotIn("te_ecw_join_korean_war", self.body(r"te_ecw\.100"))
        self.assertIn("te_ecw_join_korean_war = { SIDE = SKO OTHER = NKO N = 2 }", self.body(r"te_ecw\.101"))
        join = self.body("te_ecw_join_korean_war")
        self.assertLess(join.index("end_truce = root"), join.index("join_war = {"))

    def test_an_occupied_japan_sends_boats_and_nothing_more(self):
        event = self.body(r"te_ecw\.102")
        self.assertEqual(2, event.count("te_ecw_japan_may_choose = yes"))
        self.assertIn("is_subject = no", self.body("te_ecw_japan_may_choose"))

    def test_whoever_hears_how_greece_and_berlin_ended_heard_them_begin(self):
        """Except those who are asked what to do about it, `asked`."""
        for begins, ends, event, start, asked in (("te_ecw_begin_greek_war", "te_ecw_greek_news", 11, 31, {"USA", "YUG"}), ("te_ecw_lay_blockade", "te_ecw_end_blockade", 27, 32, {"USA", "RUS"})):
            told = set(re.findall(rf"te_ls_tell = \{{ TAG = (\w+) EVENT = te_ls_told\.{start} ", self.body(begins)))
            self.assertEqual(told | asked, set(re.findall(rf"c:(\w+) \?= \{{ trigger_event = \{{ id = te_ecw\.{event} ", self.body(ends))))

    def test_the_soviet_zones_get_a_planned_economy(self):
        """A subject without one, under an overlord with one, gains 1 liberty desire a week: North Korea fought the Soviet Union over it."""
        zone = re.search(r"^te_ecw_zone_without_a_plan = \{(.*?)^\}", self.all, re.M | re.S)[1]
        for test in ("has_radical_leftist_government = no", "has_radical_leftist_economy = no", "c:RUS ?= this"):
            self.assertIn(test, zone)
        self.assertIn("LAW = law_type:law_command_economy", self.body("te_ecw_zone_gets_a_plan"))
        self.assertIn("te_ecw_zone_gets_a_plan = yes", self.events["te_ecw.95"])
        germany = (MOD / "events/te_ls_germany_events.txt").read_text(encoding="utf-8-sig")
        east = re.search(r"^te_ls_germany\.6 = \{(.*?)^\}", germany, re.M | re.S)[1]
        self.assertIn("te_ecw_zone_gets_a_plan = yes", east)

    def test_no_radical_law_given_by_script_meets_the_backlash(self):
        """The main mod answers a radical law with Societal Tremors (extra_law_events.36), in which North Korea's AI took its
        planned economy back a day later. A one-party state or council republic given first, or the variable, keeps it away."""
        repo = MOD.parents[1]
        triggers = (repo / "common/scripted_triggers/misc_triggers.txt").read_text(encoding="utf-8-sig")
        lists = {name: re.findall(r"= law_type:(law_\w+)", re.search(rf"^{name} = \{{(.*?)^\}}", triggers, re.M | re.S)[1])
                 for name in ("is_radical_law_activated", "is_exempt_from_radical_backlash")}
        radical, exempt = ("|".join(laws) for laws in lists.values())
        variable = "ch_hegemonic_law_backlash_immunity"
        hook = (repo / "common/on_actions/extra_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn(f"NOT = {{ has_variable = {variable} }}", re.search(r"^radical_law_backlash_on_action = \{(.*?)^\}", hook, re.M | re.S)[1])
        given = r"(?:LAW|activate_law|enact_law) = law_type:(?:%s)\b"
        safe = re.compile(given % exempt + rf"|set_variable = \{{ name = {variable} ")
        found = []
        for path in sorted([*(MOD / "events").glob("*.txt"), *(MOD / "common/scripted_effects").glob("*.txt")]):
            text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
            for name, body in re.findall(r"^([\w.]+) = \{(.*?)^\}", text, re.M | re.S):
                for law in re.finditer(given % radical, body):
                    found.append(name)
                    self.assertRegex(body[:law.start()], safe, f"{name}: {law[0]}")
        self.assertEqual({"te_ecw_found_north_korea", "te_ecw_prague_turns", "te_ecw_zone_gets_a_plan", "te_thaw46_seat_kadar", "te_thaw46_cuba_turns"}, set(found))

    def front_wins(self, *facts: str) -> float:
        """The Popular Front's chance in te_ecw_italy_counts when each of `facts` holds."""
        body = re.search(r"^te_ecw_italy_counts = \{(.*?)^\}", self.text["effects"], re.M | re.S)[1]
        weights = []
        for base, branch in re.findall(r"^\t\t(\d+) = \{(.*?)^\t\t\}", body, re.M | re.S):
            tilts = re.findall(r"limit = \{ (.*) \}\s+add = (-?\d+)", branch)
            weights.append(int(base) + sum(int(n) for limit, n in tilts if any(fact in limit for fact in facts)))
        return weights[1] / sum(weights)

    def test_the_soviet_bomb_follows_the_program(self):
        before, _ = self.text["pulse"].split("set_global_variable = te_ecw_sent_64")
        gate = before[before.rindex("limit = {"):]
        self.assertIn("c:RUS ?= { te_ecw_has_bomb = yes }", gate)
        self.assertNotIn("game_date", gate)

    def test_stalin_dies_only_if_he_rules(self):
        self.assertIn("ruler ?= { has_template = te_late_start_RUS_joseph_stalin }", self.events["te_ecw.78"])
        self.assertIn("kill_character", self.text["effects"].split("te_ecw_stalin_dies = {")[1].split("\n}")[0])

    def test_old_age_waits_for_stalins_stroke(self):
        """The engine draws the day a character dies as he is made: Stalin's was March 4, 1950 in a test game."""
        start = (MOD / "common/on_actions/zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("set_character_immortal = yes", start)
        dies = self.text["effects"].split("te_ecw_stalin_dies = {")[1].split("\n}")[0]
        self.assertLess(dies.index("set_character_immortal = no"), dies.index("kill_character"))
        self.assertIn("set_character_immortal = no",
                      self.text["effects"].split("te_ecw_stalin_rules_no_more = {")[1].split("\n}")[0])

    def body(self, name: str) -> str:
        return re.search(rf"^{name} = \{{(.*?)^\}}", self.all, re.M | re.S)[1]

    def test_the_occupation_of_austria_ends_on_every_road(self):
        """By each answer to the treaty, or without one as soon as Austria or a power drops out."""
        ends = self.body("te_ecw_occupation_ends")
        for left in ("te_ecw_four_powers", "te_ecw_still_occupied", "te_ecw_zone_in_austria", "te_ecw_road_to_vienna", "te_ecw_occupied"):
            self.assertRegex(ends, rf"(NAME|remove_modifier) = {left}\b")
        for tag in ("USA", "GBR", "RUS", "FRA"):
            self.assertIn(f"te_ls_leave_treaties = {{ WITH = c:{tag} ARTICLE = military_access }}", ends)
        options = re.findall(r"^\toption = \{(.*?)^\t\}", self.events["te_ecw.88"], re.M | re.S)
        self.assertEqual(3, sum("te_ecw_occupation_ends = yes" in option for option in options))
        self.assertIn("te_ecw_occupation_ends = yes", self.body("te_ecw_austria_month").split("else_if")[1])

    def test_moscow_is_asked_about_austria_for_as_long_as_it_stays(self):
        month = self.body("te_ecw_austria_month")
        stays = self.body("te_ecw_stays_in_austria")
        self.assertNotIn("game_date < 195", month)
        self.assertIn("remove_global_variable = te_ecw_sent_87", stays)
        self.assertIn("name = te_late_start_later_austria value = yes days = 730", stays)
        self.assertIn("NOT = { has_global_variable = te_late_start_later_austria }", month)
        self.assertIn("te_ecw_stays_in_austria = yes", self.events["te_ecw.87"])

    def test_nato_asks_austria_only_once_it_may_join(self):
        """What keeps it out of a bloc still counts on the day the modifier goes."""
        self.assertIn("id = te_ecw.93 days = 2", self.events["te_ecw.88"])
        self.assertNotIn("te_late_start_invite_to_nato", self.events["te_ecw.88"])

    def test_the_texts_give_what_austria_pays(self):
        rate = float(re.search(r"multiply = ([\d.]+)", self.body("te_ecw_zone_payment"))[1])
        for modifier in ("te_ecw_four_powers", "te_ecw_zone_in_austria"):
            self.assertIn(f"{rate:.1%} of Austria's yearly GDP", self.loc[f"{modifier}_desc"])

    def test_moscow_pays_more_for_its_parades_and_gains_at_home(self):
        us, ussr = (dict(re.findall(r"(\w+) = (-?[\d.]+)$", self.body(name), re.M)) for name in ("te_ecw_parade", "te_ecw_parade_soviet"))
        self.assertNotIn("country_legitimacy_base_add", us)
        self.assertEqual("5", ussr["country_legitimacy_base_add"])
        self.assertGreater(float(ussr["country_military_goods_cost_mult"]), float(us["country_military_goods_cost_mult"]))
        for side in (us, ussr):
            self.assertGreater(float(side["interest_group_ig_armed_forces_approval_add"]), 0)

    def test_the_italian_vote_follows_the_campaign(self):
        real = self.front_wins("italy_american", "italy_soviet", "campaign ?= 1", "te_ecw_prague", "te_ecw_joined")
        alone = self.front_wins("campaign ?= 3")
        self.assertTrue(0.03 <= real <= 0.1, real)
        self.assertTrue(0.5 <= alone <= 0.7, alone)


if __name__ == "__main__":
    unittest.main()
