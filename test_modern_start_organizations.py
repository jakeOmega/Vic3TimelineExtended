"""companions/modern_start_2026: the organizations it opens with, NATO to the Red Cross, follow the main mod's recipe and names."""
import csv
import itertools
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    """The body of a top-level `name = { }`."""
    return re.search(rf"^{name} = {{$(.*?)^}}", text, re.M | re.S)[1]


class ModernStartOrganizationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (MOD / "data/systems/organizations.csv").open(encoding="utf-8", newline="") as f:
            cls.rows = {row["name"]: row for row in csv.DictReader(f)}
        cls.table = read(MOD / "common/scripted_effects/te_modern_start_organizations_table.txt")
        cls.effects = read(MOD / "common/scripted_effects/te_modern_start_organizations.txt")
        cls.main = read(REPO / "common/scripted_effects/te_io_effects.txt")

    def test_members_are_counted(self):
        seats = {name: 1 + len(row["members"].split()) for name, row in self.rows.items()}
        self.assertEqual({"nato": 32, "csto": 5, "asean": 11, "african_union": 48, "anzus": 3, "five_eyes": 5, "gulf_cooperation_council": 6, "mercosur": 5,
                          "rcep": 14, "space_agency": 23, "iter": 34}, {name: count for name, count in seats.items() if name != "red_cross"})
        self.assertEqual(7, len(self.rows["african_union"]["may_join"].split()))

    def test_every_ally_with_a_treaty_sits_in_nato(self):
        treaties = read(MOD / "common/history/treaties/te_modern_start_treaties.txt")
        allies = set(re.findall(r"name = te_modern_start_treaty_nato\s+first_country = c:USA\s+second_country = c:(\w+)", treaties))
        self.assertEqual(allies, set(self.rows["nato"]["members"].split()))

    def test_the_system_is_on_and_founded_as_the_campaign_opens(self):
        trigger = block(read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"), "te_start_runs_organizations")
        self.assertIn("always = yes", trigger)
        opening = block(read(MOD / "common/scripted_effects/te_modern_start_systems.txt"), "te_modern_start_systems_opening")
        self.assertIn("te_modern_start_organizations_opening = yes", opening)

    def test_recipe_uses_what_the_main_mod_has(self):
        script = self.table + self.effects
        for name in ("te_io_store_make", "te_io_draft", "te_io_join", "te_io_activate"):
            self.assertRegex(self.main, rf"(?m)^{name} = {{", name)
            self.assertIn(f"{name} = yes", script)
        header = self.main[:self.main.index("te_io_store_make = {")]
        for name in ("te_io_pk", "te_io_pb", "te_io_nm", "te_io_sp", "te_io_y0", "te_io_l"):
            self.assertRegex(header, rf"\b{name}\b", name)
            self.assertRegex(script, rf"\b{name}\b", name)
        for text in re.split(r"(?m)^\t# ", block(self.table, "te_modern_start_found_organizations"))[1:]:
            seats = "te_modern_start_seat_everyone" if text.startswith("red_cross") else "te_modern_start_take_seat"
            order = [text.index(step) for step in ("te_io_draft", "te_io_y0", seats, "te_io_activate")]
            self.assertEqual(sorted(order), order)

    def test_names_are_the_main_mods(self):
        names = read(REPO / "common/customizable_localization/te_io_custom_loc.txt")
        for row in self.rows.values():
            self.assertIn(f"localization_key = te_io_nm_{row['code']}", names)

    def test_checks_read_the_main_mods_modifiers_and_triggers(self):
        modifiers = read(REPO / "common/static_modifiers/te_io_modifiers.txt") + read(REPO / "common/static_modifiers/space_race_modifiers.txt")
        for name in set(re.findall(r"has_modifier = (\w+)", self.effects)):
            self.assertRegex(modifiers, rf"(?m)^{name} = {{", name)
        war = read(MOD / "common/on_actions/zz_te_modern_start_organizations_on_actions.txt")
        triggers = read(REPO / "common/scripted_triggers/te_io_triggers.txt")
        for name in ("te_io_on", "te_io_play_no_attack", "te_io_defends_with"):
            self.assertIn(name, war)
            self.assertRegex(triggers, rf"(?m)^{name} = {{", name)
        event = re.search(r"trigger_event = { id = (\w+)\.1 ", war)[1]
        self.assertIn(f"namespace = {event}\n", read(MOD / "events/te_modern_start_organizations_events.txt"))

    def test_years_of_membership_stand_in_for_holds(self):
        """Loyalty comes from the real years. NATO alone has readiness beside them, for its newest members."""
        self.assertNotIn("te_io_hy", self.table)
        self.assertEqual({"nato": "20"}, {name: row["readiness"] for name, row in self.rows.items() if row["readiness"]})
        self.assertEqual(["20"], re.findall(r"te_io_rd value = (\d+)", self.table))
        self.assertRegex(read(REPO / "common/scripted_effects/te_io_loyalty_effects.txt"), r"(?m)^te_io_seat_since = {")
        parts = re.split(r"(?m)^\t# (\w+)$", self.table)
        for name, text in zip(parts[1::2], parts[2::2]):
            row = self.rows[name]
            after = text.split("te_io_activate = yes")[1]
            years = re.findall(r"c:(\w+) \?= { te_io_seat_since = { WHO = c:(\w+) YEAR = (\d+) } }", after)
            self.assertEqual(row["joined"].split(), [f"{tag}={year}" for tag, who, year in years if tag == who])
            self.assertIn(f"name = te_io_y0 value = {row['founded']} }}", text)
        self.assertIn("SWE=2024", self.rows["nato"]["joined"])
        self.assertEqual(20, len(self.rows["nato"]["joined"].split()))  # 12 founded it

    def organization(self, name):
        return re.split(rf"(?m)^\t# {name}$", self.table)[1].split("te_io_activate")[0]

    def test_three_of_them_decide_by_consensus(self):
        """Every member agrees is 4 for admission and 3 for big decisions, by the main mod's list of rules."""
        header = self.main[:self.main.index("te_io_store_make = {")]
        self.assertRegex(header, r"te_io_u_1  admission:[^\n]*\b2 majority \[2\][^\n]*\b4 every\n")
        self.assertRegex(header, r"te_io_u_2  big decisions:[^\n]*\b2 two for each against \[2\], 3 every member agrees")
        for name, rules in {"nato": (4, 3), "csto": (4, 3), "asean": (4, 3), "african_union": (2, 2)}.items():
            text = self.organization(name)
            for number, choice in enumerate(rules, 1):
                self.assertIn(f"name = te_io_u_{number} value = {choice} }}", text, name)

    def test_the_other_rules(self):
        """Staying out (5): 3 prestige too, 5 a little. Attacking a member (6): 2 the seat, 3 infamy. Shared authority (11)."""
        header = " ".join(self.main[:self.main.index("te_io_store_make = {")].replace("#", " ").split())
        self.assertRegex(header, r"te_io_u_5 staying out \(defense\): [^\[]*3 prestige too[^\[]*5 a little of its relations")
        self.assertRegex(header, r"te_io_u_6 attacking a member: .*?2 the seat, 3 infamy")
        for name, rules in {"nato": (3, 2, 3), "csto": (5, 2, 2), "asean": (5, 3, 1), "african_union": (5, 3, 1)}.items():
            text = self.organization(name)
            for number, choice in zip((5, 6, 11), rules):
                self.assertIn(f"name = te_io_u_{number} value = {choice} }}", text, name)
        # A start's te_io_d would raise the price of staying out again (te_io_charter_end)
        self.assertNotIn("name = te_io_d ", self.table)

    def test_nato_and_anzus_wait_for_an_attack_on_home_soil(self):
        """Rule 4, choice 3, and te_io_hr, which has a named list keep to its regions. The main mod must read both."""
        for name, row in self.rows.items():
            text, home = self.organization(name), name in ("nato", "anzus")
            if "defense" in row["purpose"] or row["purpose"] == "consultation":
                self.assertIn(f"name = te_io_u_4 value = {3 if home else 1} }}", text, name)
            self.assertEqual(home, "name = te_io_hr value = 1" in text, name)
        triggers = read(REPO / "common/scripted_triggers/te_io_triggers.txt")
        self.assertIn("te_io_soil_struck = yes", block(triggers, "te_io_covers"))
        self.assertIn("has_variable = te_io_hr", block(triggers, "te_io_state_home"))
        # Greenland, the Faroes and Bermuda are unincorporated and still home soil
        self.assertIn("has_variable = te_io_hr", block(triggers, "te_io_soil"))

    def test_the_united_states_owes_new_zealand_nothing(self):
        """One way, as in 1986, and after the seats are made."""
        self.assertEqual(["\t\tte_io_duty_suspend = { BY = c:USA WHO = c:NZL }"], [line for line in self.table.splitlines() if "te_io_duty_suspend" in line])
        anzus = re.split(r"(?m)^\t# anzus$", self.table)[1]
        self.assertLess(anzus.index("te_io_activate"), anzus.index("te_io_duty_suspend"))
        with (MOD / "data/ties/relations.csv").open(encoding="utf-8", newline="") as f:
            relations = {(row["first"], row["second"]): int(row["value"]) for row in csv.DictReader(f)}
        back = re.search(r"(?m)^te_io_duty_back = (\d+)", read(REPO / "common/script_values/te_io_loyalty_values.txt"))[1]
        self.assertLess(relations["USA", "NZL"], int(back))
        self.assertIn(f"80; they open at {relations['USA', 'NZL']}", " ".join(read(MOD / "docs/player_guide.md").split()))

    def test_the_gulf_is_for_trade_first_and_defense_too(self):
        """The draft reads a second purpose from the founder, whose marks must be gone before the next draft."""
        text = self.organization("gulf_cooperation_council")
        self.assertIn("name = te_io_pk value = 2 }", text)
        order = [text.index(step) for step in ("te_io_pk_1 value = 1", "te_io_draft", "remove_variable = te_io_pk_1")]
        self.assertEqual(sorted(order), order)
        self.assertIn("P = te_io_pk_1 O = te_io_k_1", block(self.main, "te_io_draft"))
        first = [row["purpose"].split()[0] for row in self.rows.values()]
        most = int(re.search(r"(?m)^te_io_max = (\d+)", read(REPO / "common/script_values/te_io_values.txt"))[1])
        self.assertLess(max(first.count("defense"), first.count("trade")), most)  # the AI may still found one

    def test_the_red_cross_is_free_and_for_everyone(self):
        text = self.organization("red_cross")
        self.assertIn("name = te_io_b value = 5 }", text)
        self.assertNotIn("te_io_sp", text)
        self.assertIn("name = te_io_u_6 value = 1 }", text)  # Russia and Ukraine both sit in it
        self.assertEqual(["1864", "1929", "1949"], re.findall(r"te_io_rv_\d value = (\d+)", text))
        self.assertIn("te_io_may_sit = yes", block(self.effects, "te_modern_start_seat_everyone"))

    def test_europe_shares_its_space_agency(self):
        """France hosts, and each member has a part of the probes' reward: the parts are written out, since GDP still reads 0 as the campaign opens."""
        text = re.split(r"(?m)^\t# space_agency$", self.table)[1].split("\n}\n")[0]
        self.assertIn("limit = { sr_space_race_on = yes }", text)
        self.assertNotIn("te_io_sp", text)  # a seat in an agency takes no influence
        order = [text.index(step) for step in ("te_io_draft", "te_io_sam value = 1", "N = te_io_saa", "te_modern_start_take_seat", "te_io_activate", "te_io_saq_probe",
                                               "te_io_sa_start_milestone = { M = probe }")]
        self.assertEqual(sorted(order), order)
        row = self.rows["space_agency"]
        parts = {tag: float(part) for tag, part in re.findall(r"c:(\w+) \?= { set_variable = { name = te_io_saq_probe value = ([\d.]+) } }", text)}
        self.assertEqual({row["founder"], *row["members"].split()}, set(parts))
        self.assertAlmostEqual(1, sum(parts.values()), delta=0.002)
        self.assertEqual("GER", max(parts, key=parts.get))
        agency = read(REPO / "common/scripted_effects/te_io_agency_effects.txt")
        self.assertIn("NOT = { has_variable = te_io_saq_$M$ }", block(agency, "te_io_sa_start_milestone"))  # the main mod keeps a part set by hand
        # A member that had the whole milestone already would be left out of the sharing
        systems = read(MOD / "common/scripted_effects/te_modern_start_systems.txt")
        self.assertEqual(set(), set(parts) & set(re.findall(r"c:(\w+) \?= {[^\n]*(?:\n\t\t[^\n]*)*?MILESTONE", block(systems, "te_modern_start_seed_space"))))
        opening = block(systems, "te_modern_start_systems_opening")
        self.assertLess(opening.index("te_modern_start_award_milestones"), opening.index("te_modern_start_organizations_opening"))

    def test_iter_payments_are_watched(self):
        """April notes what each member had paid, and January compares and clears it."""
        effects = (MOD / "common/scripted_effects/te_modern_start_organizations.txt").read_text(encoding="utf-8-sig")
        pulse = (MOD / "common/on_actions/zz_te_modern_start_organizations_on_actions.txt").read_text(encoding="utf-8-sig")
        body = {name: re.search(rf"(?ms)^{name} = {{$(.*?)^}}", effects)[1] for name in ("te_modern_start_check_iter", "te_modern_start_check_iter_paid")}
        self.assertIn("te_modern_start_note_iter = yes", body["te_modern_start_check_iter"])
        self.assertIn("remove_variable = te_modern_start_iter_then", body["te_modern_start_check_iter_paid"])
        self.assertLess(pulse.index("te_modern_start_check_iter = yes"), pulse.index("te_modern_start_check_iter_paid = yes"))

    def test_iter_is_under_way(self):
        """Three fifths paid, by those who paid it, and the research of two quarters in data/research.csv."""
        text = re.split(r"(?m)^\t# iter$", self.table)[1].split("\n}\n")[0]
        self.assertNotIn("te_io_sp", text)
        order = [text.index(step) for step in ("te_io_jp_k value = 6", "te_io_draft", "remove_variable = te_io_jp_k", "te_io_jps value = s:STATE_PROVENCE.region_state:FRA",
                                               "te_io_activate", "te_io_jpy_6")]
        self.assertEqual(sorted(order), order)
        bill, done = (int(re.search(rf"name = {name} value = (\d+)", text)[1]) for name in ("te_io_jpb", "te_io_jpd"))
        paid = {tag: int(pounds) for tag, pounds in re.findall(r"c:(\w+) \?= { set_variable = { name = te_io_jpy_6 value = (\d+)", text)}
        self.assertEqual(done, sum(paid.values()))
        self.assertAlmostEqual(0.6, done / bill, places=3)
        years = int(re.search(r"name = te_io_jpn value = (\d+)", text)[1])
        self.assertAlmostEqual(2034, 2026 + years * (1 - done / bill), places=2)
        row = self.rows["iter"]
        self.assertEqual({row["founder"], *row["members"].split()} - {"SWI"}, set(paid))
        self.assertEqual("FRA", max(paid, key=paid.get))
        private = {"USA": 10, "CHI": 10}  # of the 2026 start's own
        steps = {tag: int(count) for tag, count in re.findall(r"c:(\w+) \?= { set_variable = { name = te_io_jpe_6 value = (\d+)", text)}
        with (MOD / "data/research.csv").open(encoding="utf-8", newline="") as f:
            begun = {line["tag"]: float(line["percent"]) for line in csv.DictReader(f) if line["technology"] == "fusion_power"}
        self.assertEqual({tag: count / 4 + private.get(tag, 0) for tag, count in steps.items()}, begun)
        values = read(REPO / "common/script_values/te_io_joint_values.txt")
        self.assertRegex(values, r"(?m)^te_io_jp_research_steps = 10\b")
        self.assertRegex(values, r"(?m)^te_io_jp_part_most = 1\.5\b")

    def test_five_eyes_have_the_ministry_a_seat_asks_for(self):
        """And nothing is founded where the main mod would close it at once."""
        self.assertIn("limit = { te_covert_warfare_on = yes }", self.organization("five_eyes"))
        laws = {}
        for path in (MOD / "common/history/countries").glob("te_modern_start_*.txt"):
            for tag, body in re.findall(r"(?ms)^\tc:(\w+) \?= {$(.*?)^\t}", read(path)):
                laws[tag] = laws.get(tag, "") + body
        row = self.rows["five_eyes"]
        for tag in (row["founder"], *row["members"].split()):
            self.assertIn("activate_law = law_type:law_ministry_of_intelligence_and_security", laws[tag], tag)

    def test_natos_territory_holds_every_members_capital(self):
        """Its area is marked in the main mod's codes for parts of the world: Europe is 1, and its parts 11 to 16."""
        text = self.organization("nato")
        codes = set(re.findall(r"te_io_rg value = (\d+)", text)) | set(re.findall(r"te_io_rg_(\d+) value = 1", text))
        self.assertEqual({"1", "21", "41"}, codes)
        codes = codes - {"1"} | {str(part) for part in range(11, 17)}
        lies = read(REPO / "common/scripted_triggers/te_io_triggers.txt")
        regions = {name for code in codes for name in re.findall(r"region = sr:(\w+)", block(lies, f"te_io_lies_{code}"))}
        states = {}
        for name, entry in json.loads((REPO / "vanilla_parsed/common/strategic_regions.json").read_text(encoding="utf-8")).items():
            states[name] = set(entry[1].get("states", ["=", []])[1])
        for path in (REPO / "common/strategic_regions").glob("*.txt"):
            for name, body in re.findall(r"(?ms)^REPLACE:(\w+) = {(.*?)^}", read(path)):
                states[name] = set(re.search(r"states = {([^}]*)}", body)[1].split())
        area = set().union(*(states[name] for name in regions))
        with (MOD / "data/capitals.csv").open(encoding="utf-8", newline="") as f:
            capitals = {row["tag"]: f"STATE_{row['state']}" for row in csv.DictReader(f)}
        members = [self.rows["nato"]["founder"], *self.rows["nato"]["members"].split()]
        self.assertEqual([], [tag for tag in members if capitals[tag] not in area])
        self.assertNotIn("STATE_HAWAIIAN_ISLANDS", area)

    def test_no_two_members_have_an_embargo_between_them(self):
        with (MOD / "data/ties/embargoes.csv").open(encoding="utf-8", newline="") as f:
            embargoes = [(row["maker"], row["target"]) for row in csv.DictReader(f)]
        self.assertTrue(embargoes)
        # ITER seats Russia with three that have one on it, and the main mod's rule lets it
        self.assertIn("te_io_jp_research = no", block(read(REPO / "common/scripted_triggers/te_io_triggers.txt"), "te_io_heeds_embargoes"))
        for name, row in self.rows.items():
            if name == "iter":
                continue
            seated = {row["founder"], *row["members"].split()}
            self.assertEqual([], [pair for pair in embargoes if seated.issuperset(pair)], name)

    def test_every_two_nato_members_have_relations(self):
        pairs = set()
        for file in ("te_modern_start_ties.txt", "te_modern_start_relations.txt"):
            for first, body in re.findall(r"(?ms)^\tc:(\w+) \?= {$(.*?)^\t}", read(MOD / "common/history/diplomacy" / file)):
                pairs |= {frozenset((first, second)) for second in re.findall(r"country = c:(\w+) value", body)}
        members = [self.rows["nato"]["founder"], *self.rows["nato"]["members"].split()]
        self.assertEqual([], [pair for pair in itertools.combinations(members, 2) if frozenset(pair) not in pairs])


if __name__ == "__main__":
    unittest.main()
