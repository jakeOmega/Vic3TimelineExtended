# -*- coding: utf-8 -*-
"""Solar System Colonization's colony record (slices 0 and 1).

Design: docs/superpowers/specs/2026-10-25-solar-colonization-holders-and-cession-design.md.
scripts/generators/gen_solar_sites.py writes every per-world block from one
table. These tests hold:

- the table to the script it describes: the colony events' specializations,
  the launch-window bodies, the discovery seeds and outcomes;
- the generated files: current, one BOM, the header; complete for every world
  and every modifier the founding and discovery events grant; every global
  variable read guarded;
- the shared helpers' contracts (the sync removes only what is there);
- the journal entry's conditions, the rule's four settings and its gate,
  Cede Colony's article and the panel's rows.
"""

import glob
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))

import gen_launch_windows as glw  # noqa: E402
import gen_solar_sites as gss  # noqa: E402


def _raw(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _block(text, name):
    m = re.search(rf"(?m)^\s*{re.escape(name)}\s*=\s*\{{", text)
    if not m:
        raise AssertionError(f"no block {name}")
    depth, i = 1, m.end()
    while depth:
        c = text[i]
        depth += c == "{"
        depth -= c == "}"
        i += 1
    return text[m.end():i - 1]


GENERATED = {
    gss.EFFECTS_OUT: "effects",
    gss.ENTRY_OUT: "the entry's declarations",
    gss.TRIGGERS_OUT: "triggers",
    gss.VALUES_OUT: "values",
    gss.DISPLAY_OUT: "display values",
    gss.BUILDINGS_OUT: "buildings",
    gss.CUSTOM_LOC_OUT: "custom loc",
    gss.GUI_OUT: "panel rows",
}


# The modifier an option of the founding or discovery events records: its call of sr_site_choose_spec or
# sr_site_choose_disc (gen_solar_sites.choose_call) names it first, as MOD.
CHOSEN = r"\bsr_site_choose_(?:spec|disc) = \{ MOD = (\w+) "


class TableTest(unittest.TestCase):
    """The table is the script's own."""

    def test_the_specializations_are_the_events_options(self):
        events = _raw("events", "space_race_colony_events.txt")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                start = events.index(f"space_race_colony_events.{site.event} = {{")
                nxt = events.find("\nspace_race_colony_events.", start + 10)
                body = events[start:nxt if nxt > 0 else len(events)]
                granted = re.findall(CHOSEN, body)
                self.assertEqual(tuple(granted), gss.spec_modifiers(site))
                for modifier in granted:
                    self.assertIn(gss.choose_call(modifier), body)

    def test_every_specialization_modifier_is_a_site_s(self):
        modifiers = _raw("common", "static_modifiers", "space_race_modifiers.txt")
        defined = set(re.findall(r"^(sr_colony_\w+) = \{", modifiers, re.M))
        table = {m for s in gss.SITES for m in gss.spec_modifiers(s)}
        self.assertEqual(table, defined)

    def test_the_bodies_are_the_launch_windows(self):
        site_body = {site: b.key for b in glw.BODIES for site in b.sites}
        for site in gss.SITES:
            with self.subTest(site=site.key):
                if site.body is None:
                    self.assertIn(site.key, glw.UNGATED_SITES)
                    self.assertEqual(glw.UNGATED_SITES[site.key], site.stage)
                else:
                    self.assertEqual(site_body[site.key], site.body)
        stage_of_body = {b.key: b.stage for b in glw.BODIES}
        for site in gss.SITES:
            if site.body:
                self.assertEqual(stage_of_body[site.body], site.stage, site.key)

    def test_the_discoveries_are_the_seeds_and_the_outcomes(self):
        seeded = [d for s in gss.SITES for d in s.discoveries]
        rolls = re.findall(r"sr_roll_colony_discovery = \{ DISCOVERY = (\w+) ",
                           _raw("common", "scripted_effects", "space_race_discovery_effects.txt"))
        self.assertEqual(sorted(seeded), sorted(rolls))
        self.assertEqual(len(seeded), len(set(seeded)))
        outcomes = set(re.findall(CHOSEN, _raw("events", "space_race_discovery_events.txt")))
        table = {m for d in seeded for m in gss.discovery_modifiers(d)}
        self.assertEqual(table, outcomes)

    def test_a_world_s_index_is_its_place_and_new_worlds_append(self):
        """A world's index (its event, its sr_site_spec_<key>, every queued module's
        site and every fleet's target) is saved, so a new world goes at the end:
        the first 34 keep their places and the Moon's six are 35-40 (lunar
        colonization design § 3)."""
        self.assertEqual([s.index for s in gss.SITES], list(range(1, len(gss.SITES) + 1)))
        self.assertEqual([s.key for s in gss.SITES[:34]], [
            "valles_marineris", "olympus_mons", "hellas_planitia", "utopia_planitia", "arcadia_planitia",
            "ceres", "vesta", "psyche", "pallas", "hygiea", "io", "europa", "ganymede", "callisto",
            "himalia", "amalthea", "venus", "mercury", "titan", "enceladus", "rhea", "mimas", "iapetus",
            "titania", "oberon", "miranda", "ariel", "triton", "proteus", "pluto", "eris", "makemake",
            "haumea", "sedna"])
        # The solar expansion's five after them (docs/superpowers/specs/2026-12-24-solar-expansion-design.md).
        self.assertEqual([s.key for s in gss.SITES[40:]],
                         ["caloris", "rachmaninoff", "maat_mons", "maxwell_montes", "kraken_mare"])
        self.assertEqual({s.key for s in gss.SITES[40:]}, gss.EXPANSION_SITES)
        lunar = gss.SITES[34:40]
        self.assertEqual([s.key for s in lunar], ["shackleton", "peary", "tranquility", "marius_hills",
                                                  "daedalus", "imbrium"])
        self.assertEqual(lunar, gss.LUNAR)
        for site in lunar:
            with self.subTest(site=site.key):
                self.assertEqual(site.event, site.index)
                self.assertEqual((site.stage, site.location, site.body, site.kind), (0, "earth", None, "moon"))
                self.assertEqual(site.discoveries, ())
        self.assertEqual(gss.NO_SPACEPORT, {s.key for s in lunar})

    def test_every_world_has_a_location_and_an_icon(self):
        self.assertEqual(len(gss.SITES), 45)
        self.assertEqual(len({s.key for s in gss.SITES}), 45)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(site.location, gss.LOCATIONS)
                icon = os.path.join(REPO, "gfx", "interface", "icons", "space_race_icons", f"colony_{site.kind}.dds")
                tracked = os.path.exists(icon) or os.system(
                    f"git -C {REPO} ls-files --error-unmatch gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"
                    " >/dev/null 2>&1") == 0
                self.assertTrue(tracked, icon)


class GeneratedFilesTest(unittest.TestCase):
    def test_generated_files_are_current(self):
        result = gss.regenerate(dry_run=True)
        self.assertEqual(result["changed_files"], [], "run python3 scripts/generators/gen_solar_sites.py")

    def test_one_bom_and_the_auto_generated_header(self):
        for path in GENERATED:
            with self.subTest(path=str(path)):
                data = open(os.path.join(REPO, path), "rb").read()
                self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
                self.assertFalse(data[3:].startswith(b"\xef\xbb\xbf"))
                self.assertTrue(data[3:].decode("utf-8").startswith(gss.HEADER))

    def test_every_global_variable_read_is_guarded(self):
        # A read of a global variable enters it with ?= (or is the right side of
        # one), is an exists test, a value, a scope entered under a limit that
        # tested it, or follows its has_global_variable closely.
        # sr_colonization_stage is set on the draw's first line, and the stage
        # check runs only from the draw.
        initialized = {"sr_colonization_stage"}
        for path in (gss.EFFECTS_OUT, gss.TRIGGERS_OUT, gss.VALUES_OUT, gss.DISPLAY_OUT):
            text = _strip(_raw(str(path)))
            for m in re.finditer(r"global_var:([\w$]+)", text):
                var = m.group(1)
                if var in initialized:
                    continue
                before = text[max(0, m.start() - 200):m.start()]
                after = text[m.end():m.end() + 4]
                with self.subTest(path=str(path), var=var, at=m.start()):
                    self.assertTrue(
                        after.lstrip().startswith(("?=", "= {"))
                        or before.rstrip().endswith(("?=", "exists =", "value ="))
                        or f"has_global_variable = {var}" in before
                    )


class RecordTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = _raw(str(gss.EFFECTS_OUT))
        cls.shared = _raw("common", "scripted_effects", "sr_site_effects.txt")

    def test_every_world_has_its_blocks(self):
        for site in gss.SITES:
            for family in (gss.MIRROR_ON, gss.UNMIRROR, gss.RELEASE, gss.MONTHLY):
                with self.subTest(site=site.key, family=family.name(site)):
                    self.assertTrue(family.body_in(self.effects, site).strip())
        # The projection and the transfer are the same at every world: one each.
        for name in ("sr_site_sync", "sr_site_transfer"):
            with self.subTest(effect=name):
                self.assertEqual(len(re.findall(rf"(?m)^{name} = \{{", self.effects)), 1)

    def test_every_granted_modifier_has_a_dispatcher(self):
        events = _raw("events", "space_race_colony_events.txt") + _raw("events", "space_race_discovery_events.txt")
        granted = set(re.findall(CHOSEN, events))
        self.assertEqual(len(granted), 130)
        # Two dispatchers, a specialization's and a discovery outcome's, not one per modifier.
        self.assertEqual(re.findall(r"(?m)^(sr_site_choose_\w+) = \{", self.effects),
                         ["sr_site_choose_spec", "sr_site_choose_disc"])
        self.assertNotIn("sr_grant_colony_modifier", events + _raw("common", "scripted_effects", "space_race_effects.txt"))
        discoveries = {m for s in gss.SITES for d in s.discoveries for m in gss.discovery_modifiers(d)}
        for modifier in granted:
            call = gss.choose_call(modifier)
            body = gss.effect_body(self.effects, call)
            with self.subTest(modifier=modifier):
                self.assertIn(call, events)
                # The option's tooltip shows the modifier the entry then declares (a
                # preview: has_modifier can't see a declared one, and nothing adds it);
                # the record, the held mark and the sync are bookkeeping, hidden. A
                # discovery's outcome shows its boon under simple and full colonies
                # and its modifier under races only, which has no modules.
                preview = ("show_as_tooltip = { je:je_space_race_solar_colonization ?= "
                           f"{{ add_modifier = {{ name = {modifier} }} }} }}")
                if modifier in discoveries:
                    preview = (f"if = {{ limit = {{ sr_colonies_contested_enabled = yes }} custom_tooltip = {modifier}_tt }}"
                               f"\n\telse = {{ {preview} }}")
                self.assertTrue(body.strip().startswith(preview))
                hidden = _block(body, "hidden_effect")
                self.assertIn(f"set_variable = {{ name = {modifier}_held value = yes }}", hidden)
                self.assertRegex(hidden, r"sr_site_sync = \{ KEY = \w+ \}\s*$")
                self.assertNotIn("_mult", body)

    def test_the_draw_names_the_holder_after_the_claim(self):
        draw = _block(self.effects, "sr_establish_colony_effect")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                claim = f"set_global_variable = {{ name = sr_colony_{site.key} value = yes }}"
                holder = f"set_global_variable = {{ name = sr_site_holder_{site.key} value = root }}"
                sync = gss.sync_call(site.key)
                self.assertIn(claim, draw)
                self.assertLess(draw.index(claim), draw.index(holder))
                self.assertLess(draw.index(holder), draw.index(sync))
        # The sync counts the claim: the draw no longer adds to the count.
        self.assertNotIn("change_variable = { name = sr_colony_count", draw)

    def test_each_stage_draws_its_worlds_and_the_released_worlds_before_it(self):
        draw = _block(self.effects, "sr_establish_colony_effect")
        draw = draw[:draw.index("local_var:sr_colonies_claimed_before < sr_total_global_colonies")]
        stages = re.split(r"global_var:sr_colonization_stage = (\d)", draw)
        for i in range(1, len(stages), 2):
            stage, body = int(stages[i]), stages[i + 1]
            drawn = set(re.findall(r"name = sr_colony_(\w+) value = yes", body))
            with self.subTest(stage=stage):
                self.assertEqual(drawn, {s.key for s in gss.SITES if s.stage <= stage})

    def test_the_mirror_names_exactly_the_world_s_modifiers(self):
        for site in gss.SITES:
            own = set(gss.spec_modifiers(site))
            for d in site.discoveries:
                own |= set(gss.discovery_modifiers(d))
            for family in (gss.MIRROR_ON, gss.UNMIRROR):
                body = family.body_in(self.effects, site)
                named = set(re.findall(r"VAR = (\w+)_held", body))
                with self.subTest(site=site.key, family=family.name(site)):
                    self.assertEqual(named, own)
                    self.assertIn("set_variable = { name = sr_colony_count value = sr_sites_held_count }", body)

    def test_the_sync_takes_the_world_from_the_old_mirror_first(self):
        for site in gss.SITES:
            body = gss.effect_body(self.effects, gss.sync_call(site.key))
            with self.subTest(site=site.key):
                self.assertLess(body.index(gss.by_key_lines("unmirror", site.key)[1]),
                                body.index(gss.by_key_lines("mirror_on", site.key)[1]))
                self.assertIn("is_country_alive = yes", body)

    def test_the_shared_helpers_remove_only_what_is_there(self):
        for name in ("sr_site_mark_held", "sr_site_clear_held", "sr_site_clear_discovery", "sr_site_set_discovery_done"):
            body = _block(self.shared, name)
            for m in re.finditer(r"remove_(variable|modifier) = (\S+)", body):
                with self.subTest(helper=name, target=m.group(2)):
                    before = body[:m.start()]
                    test = "has_modifier" if m.group(1) == "modifier" else "has_variable"
                    self.assertIn(f"{test} = {m.group(2)}", before[-120:])

    def test_the_dead_holder_passes_to_the_capital_region_s_owner(self):
        for site in gss.SITES:
            body = gss.MONTHLY.body_in(self.effects, site.key)
            with self.subTest(site=site.key):
                self.assertIn(f"set_global_variable = {{ name = sr_site_region_{site.key} value = capital.state_region }}", body)
                self.assertIn("sr_site_can_hold = yes", body)
                self.assertIn("order_by = state_population", body)
                self.assertIn(gss.transfer_call(site, "heir"), body)
                self.assertIn(gss.by_key_call("release", site.key), body)
        hold = _block(_raw("common", "scripted_triggers", "sr_site_triggers.txt"), "sr_site_can_hold")
        self.assertIn("NOT = { is_country_type = decentralized }", hold)

    def test_every_transfer_cause_has_both_sides(self):
        causes = set(re.findall(r"sr_site_transfer = \{ KEY = [\w$]+ INDEX = [\w$]+ CAUSE = (\w+) \}", self.effects))
        self.assertEqual(causes, {"treaty", "heir", "quiet"})
        for cause in causes:
            for side in ("gained", "lost"):
                with self.subTest(cause=cause, side=side):
                    self.assertRegex(self.shared, rf"(?m)^sr_site_{side}_{cause} = \{{")

    def test_the_revolution_repoints_every_world(self):
        body = _block(self.effects, "sr_sites_repoint_loser")
        for site in gss.SITES:
            self.assertIn(f"global_var:sr_site_holder_{site.key} ?= scope:te_cw_loser", body)
        repair = _block(_raw("common", "scripted_effects", "space_race_effects.txt"), "sr_repair_after_civil_war")
        self.assertIn("sr_sites_repoint_loser = yes", repair)


class EntryTest(unittest.TestCase):
    def test_a_colony_holder_keeps_the_entry_and_colonizing_needs_the_moon_landing(self):
        """Colonization opens on the Moon Landing; the Mars Landing gates each world
        beyond the Moon, not the entry (lunar colonization design § 4)."""
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        entry = _block(je, "je_space_race_solar_colonization")
        for block in ("is_shown_when_inactive", "possible"):
            with self.subTest(block=block):
                body = _block(entry, block)
                self.assertIn("sr_has_space_colony = yes", body)
                self.assertIn("has_variable = sr_completed_moon_landing", body)
                self.assertNotIn("sr_completed_moon_base", body)
                self.assertNotIn("sr_completed_mars_landing", body)
        self.assertIn("has_technology_researched = cislunar_infrastructure", _block(entry, "is_shown_when_inactive"))
        self.assertIn("sr_any_site_unclaimed = yes", _block(entry, "possible"))
        self.assertNotIn("sr_all_colonies_complete", _block(entry, "possible"))
        triggers = _strip(_raw("common", "scripted_triggers", "space_race_triggers.txt"))
        running = _block(triggers, "sr_solar_colonization_running")
        self.assertIn("sr_solar_colonization_qualified = yes", running)
        self.assertEqual(_block(triggers, "sr_solar_colonization_qualified").split(),
                         ["has_variable", "=", "sr_completed_moon_landing"])
        self.assertEqual(_block(triggers, "sr_colonization_beyond_moon").split(),
                         ["has_variable", "=", "sr_completed_mars_landing"])

    def test_beyond_the_moon_needs_the_mars_landing(self):
        """Every way a world of stage 1 or later is chosen tests the Mars Landing (the
        Target button, the automatic pick and a target's validity through
        sr_cf_targetable_<key>; Races Only's draw per branch), and no lunar one does,
        in whichever stage's block the draw lists it."""
        triggers = _strip(_raw(str(gss.TRIGGERS_OUT)))
        for site in gss.SITES:
            with self.subTest(site=site.key):
                body = _block(triggers, f"sr_cf_targetable_{site.key}")
                self.assertEqual("sr_colonization_beyond_moon = yes" in body, site.stage >= 1)
        draw = _block(_strip(_raw(str(gss.EFFECTS_OUT))), "sr_establish_colony_effect")
        branches = re.findall(r"10 = \{\s*trigger = \{(.*?)\}\s*set_global_variable = \{ name = sr_colony_(\w+) value = yes \}",
                              draw, re.S)
        self.assertEqual(len(branches), sum(1 + 5 - s.stage for s in gss.SITES))
        stage_of = {s.key: s.stage for s in gss.SITES}
        for trigger, key in branches:
            with self.subTest(branch=key):
                self.assertEqual("sr_colonization_beyond_moon = yes" in trigger, stage_of[key] >= 1)
        # The greyed Target button says why: its own line, before the catch-all.
        sgui = _block(_strip(_raw("common", "scripted_guis", "sr_colony_sguis.txt")), "sr_colony_target_sgui")
        valid = _block(sgui, "is_valid")
        line = re.search(r"text = sr_cf_req_beyond_moon_tt\s*OR = \{\s*sr_cf_scope_site_is_lunar = yes\s*"
                         r"sr_colonization_beyond_moon = yes\s*\}", valid)
        self.assertIsNotNone(line)
        self.assertLess(line.start(), valid.index("sr_cf_req_targetable_tt"))
        lunar = _block(triggers, "sr_cf_scope_site_is_lunar")
        self.assertEqual(re.findall(r"scope:site = (\d+)", lunar), [str(s.index) for s in gss.LUNAR])


class FirstLunarColonyTest(unittest.TestCase):
    """The first lunar world a country founds with its own fleet takes the Moon
    Base's place in the race (lunar colonization design § 3.6)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.space = _strip(_raw("common", "scripted_effects", "space_race_effects.txt"))

    def test_the_first_lunar_colony_has_its_own_name(self):
        """Review: First Lunar Colony, not the Moon Landing's First on the Moon:
        the Nation tab lists every sr_first_* modifier."""
        loc = {}
        folder = os.path.join(REPO, "localization", "english")
        for name in os.listdir(folder):
            if name.endswith(".yml"):
                loc.update(re.findall(r'^ (sr_first_\w+|sr_moon_base):\d* "(.*)"\s*$', _raw(folder, name), re.M))
        self.assertEqual(loc["sr_first_moon_base"], "First Lunar Colony")
        firsts = [v for k, v in loc.items() if k.startswith("sr_first_")]
        self.assertEqual(len(firsts), len(set(firsts)), firsts)

    def test_founding_a_lunar_world_and_nothing_else_counts(self):
        call = "sr_lunar_colony_founded = yes"
        for site in gss.SITES:
            k = site.key
            found = gss.FOUND.body_in(self.effects, k)
            with self.subTest(site=k):
                self.assertEqual(found.count(call), 1 if site in gss.LUNAR else 0)
                if site in gss.LUNAR:
                    self.assertLess(found.index(gss.sync_call(k)), found.index(call))
                for other in (gss.RELEASE, gss.MONTHLY):
                    self.assertNotIn(call, other.body_in(self.effects, k))
                for other in (gss.transfer_call(site, "heir"), gss.sync_call(k)):
                    self.assertNotIn(call, gss.effect_body(self.effects, other))
        # Every lunar draw branch, the released ones under later stages too.
        draw = _block(self.effects, "sr_establish_colony_effect")
        branches = re.findall(r"set_global_variable = \{ name = sr_colony_(\w+) value = yes \}(.*?)trigger_event",
                              draw, re.S)
        self.assertEqual(len(branches), sum(1 + 5 - s.stage for s in gss.SITES))
        lunar = {s.key for s in gss.LUNAR}
        for key, body in branches:
            with self.subTest(branch=key):
                self.assertEqual(body.count(call), 1 if key in lunar else 0)
                if key in lunar:
                    self.assertLess(body.index(gss.sync_call(key)), body.index(call))

    def test_the_bookkeeping_is_the_moon_base_s_without_the_cost_repost(self):
        body = _block(self.space, "sr_lunar_colony_founded")
        self.assertIn("NOT = { has_variable = sr_completed_moon_base }", body)
        for line in ("set_variable = { name = sr_completed_moon_base value = yes }",
                     "set_global_variable = { name = sr_global_first_moon_base value = yes }",
                     "set_variable = { name = sr_was_first_moon_base value = yes }",
                     "sr_notify_milestone_achievement = { MILESTONE = moon_base }",
                     "trigger_event = { id = space_race_events.6 days = 1 }"):
            self.assertIn(line, body)
        # sr_was_first_moon_base, which .6's text reads, is set before the event.
        self.assertLess(body.index("sr_was_first_moon_base value = yes"), body.index("space_race_events.6"))
        for repost in ("sr_refresh_milestone_statuses", "sr_complete_milestone_effect", "sr_apply_milestone_reward_base"):
            self.assertNotIn(repost, body)

    def test_event_6_pays_the_reward_in_its_one_option(self):
        events = _strip(_raw("events", "space_race_events.txt"))
        event = _block(events, "space_race_events.6")
        options = re.findall(r"\boption = \{", event)
        self.assertEqual(len(options), 1)
        option = _block(event, "option")
        self.assertIn("default_option = yes", option)
        self.assertIn("sr_apply_milestone_reward_base = { MILESTONE = moon_base }", option)
        self.assertIn('lunar_base_dome.dds', event)
        self.assertNotIn("sr_moon_base_scientific", event)


class LunarMoonByChoiceTest(unittest.TestCase):
    """A race that ended with a lunar world free again: the finished programmes
    keep everything and may resume for the Moon (lunar colonization design § 10;
    owner, 2026-10-29). The old-save migration, carry and notice for the
    retired Moon Base went with vanilla 1.15, which loads no older save (#1407)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.triggers = _strip(_raw(str(gss.TRIGGERS_OUT)))
        cls.shared = _strip(_raw("common", "scripted_effects", "sr_site_effects.txt"))
        cls.windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        cls.window_values = _strip(_raw("common", "script_values", "sr_launch_window_values.txt"))
        cls.on_actions = _strip(_raw("common", "on_actions", "space_race_on_actions.txt"))
        cls.space = _strip(_raw("common", "scripted_effects", "space_race_effects.txt"))

    def test_the_old_save_migration_is_gone(self):
        names = ("sr_lunar_migrate", "sr_lunar_initialized", "sr_lunar_carry", "sr_lunar_note",
                 "sr_lunar_fire_notice", "sr_lunar_notice", "sr_launch_banked_progress", "sr_holds_lunar_world",
                 "sr_lunar_world_free_any", "space_race_events.109", "te_debug_space_race.8",
                 # the record's old-save migration and its grace (#1429)
                 "sr_sites_migrate_country", "sr_sites_initialized", "sr_sites_grace")
        for top in ("common", "events"):
            for path in glob.glob(os.path.join(REPO, top, "**", "*.txt"), recursive=True):
                text = _strip(_raw(path))
                for name in names:
                    with self.subTest(path=os.path.relpath(path, REPO), name=name):
                        self.assertNotIn(name, text)
        self.assertFalse(hasattr(gss, "LUNAR_MIGRATION"))
        # the launch month still puts back the fleets a stopped programme banked
        restore = _block(self.windows, "sr_launch_restore_banked_fleets")
        self.assertIn("remove_variable = sr_launch_banked_fleets", restore)

    def test_a_lunar_world_is_free_unclaimed_and_whole(self):
        for site in gss.LUNAR:
            free = _block(self.triggers, f"sr_lunar_world_free_{site.key}")
            self.assertIn(f"NOT = {{ has_global_variable = sr_colony_{site.key} }}", free)
            self.assertIn(f"NOT = {{ has_global_variable = sr_site_ruined_{site.key} }}", free)
        self.assertEqual(re.findall(r"sr_lunar_world_free_(\w+) = yes", _block(self.triggers, "sr_sites_lunar_open")),
                         [s.key for s in gss.LUNAR])

    def test_a_race_ended_with_the_moon_free_keeps_everything(self):
        """Owner, 2026-10-29: nothing is removed. The flag stays as history, and
        the finished programmes keep their record, Interplanetary Trade Networks
        and the dividend."""
        self.assertNotIn("sr_lunar_reopen_colonization", self.shared)
        self.assertNotIn("remove_global_variable = sr_all_colonies_complete", self.shared)
        # the stage check sets the flag as it does on main: no extra unclaimed test
        check = _block(self.effects, "sr_check_colony_stage_effect")
        self.assertNotIn("sr_any_site_unclaimed", check)
        concluded = _block(_strip(_raw("common", "scripted_triggers", "space_race_triggers.txt")),
                           "sr_space_race_concluded")
        self.assertIn("has_global_variable = sr_all_colonies_complete", concluded)
        self.assertIn("sr_has_running_milestone = yes", concluded)

    def test_the_choice_line_shows_only_where_it_applies(self):
        """The entry's choice line (re-review nit)."""
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        possible = _block(_block(je, "je_space_race_solar_colonization"), "possible")
        self.assertRegex(possible, r"trigger_if = \{\s*limit = \{ sr_race_over_moon_free = yes \}\s*"
                                   r"custom_tooltip = \{\s*text = sr_colonization_by_choice_tt\s*"
                                   r"has_variable = sr_colonization_resumed\s*\}\s*\}")

    def test_a_finished_programme_resumes_for_the_moon_only_by_choice(self):
        triggers = _strip(_raw("common", "scripted_triggers", "space_race_triggers.txt"))
        running = _block(triggers, "sr_solar_colonization_running")
        self.assertRegex(running, r"OR = \{\s*NOT = \{ has_variable = sr_completed_solar_colonization \}\s*"
                                  r"has_variable = sr_colonization_resumed\s*\}")
        # with the race over and a lunar world free, nothing runs unchosen
        self.assertIn("sr_colonization_by_choice = yes", running)
        self.assertEqual(_block(triggers, "sr_colonization_by_choice").split(),
                         "OR = { NOT = { sr_race_over_moon_free = yes } has_variable = sr_colonization_resumed }".split())
        self.assertEqual(_block(triggers, "sr_race_over_moon_free").split(),
                         "has_global_variable = sr_all_colonies_complete sr_sites_late_open = yes".split())
        # the dividend's pause, billing and the controls all read `running`
        self.assertIn("sr_solar_colonization_running = yes", _block(triggers, "sr_has_running_milestone"))
        self.assertIn("sr_solar_colonization_running = yes", _block(triggers, "sr_milestone_billed_solar_colonization"))
        resume = _block(self.shared, "sr_resume_solar_colonization")
        self.assertTrue(resume.split()[:7] == "set_variable = { name = sr_colonization_resumed value".split())
        started = resume[resume.index("has_journal_entry = je_space_race_solar_colonization"):]
        for line in ("set_variable = { name = sr_active_solar_colonization value = yes }",
                     "set_variable = { name = sr_funding_solar_colonization value = 1 }",
                     "sr_refresh_milestone_statuses = yes"):
            self.assertIn(line, started)
        self.assertNotRegex(resume, r"remove_(variable|modifier)")
        # with the entry closed the marker opens it, and its immediate starts it
        immediate = _block(_block(_strip(_raw("common", "journal_entries", "je_space_race.txt")),
                                  "je_space_race_solar_colonization"), "immediate")
        self.assertRegex(immediate, r"OR = \{\s*NOT = \{ has_variable = sr_completed_solar_colonization \}\s*"
                                    r"has_variable = sr_colonization_resumed\s*\}\s*\}\s*"
                                    r"set_variable = \{ name = sr_active_solar_colonization")
        expire = _block(self.shared, "sr_colonization_resumed_expire")
        self.assertIn("NOT = { sr_sites_late_reach = yes }", expire)
        self.assertIn("remove_variable = sr_colonization_resumed", expire)
        self.assertIn("sr_colonization_resumed_expire = yes", _block(self.on_actions, "space_race_on_action"))
        decisions = _strip(_raw("common", "decisions", "extra_decisions.txt"))
        decision = _block(decisions, "te_decision_resume_solar_colonization")
        # any country with the method that hasn't chosen, finished or not
        self.assertEqual(_block(decision, "is_shown").split(),
                         "sr_space_race_on = yes modifier:country_sr_solar_colonization_program_bool = yes "
                         "sr_race_over_moon_free = yes NOT = { has_variable = sr_colonization_resumed } "
                         "sr_sites_late_reach = yes".split())
        # a site it can reach: the solar expansion's need what Begin Solar Colonization asks
        self.assertEqual(_block(_strip(_raw("common", "scripted_triggers", "sr_site_triggers.txt")),
                                "sr_sites_late_reach").split(),
                         "sr_sites_late_open = yes OR = { sr_sites_lunar_open = yes AND = { sr_colonization_beyond_moon = yes OR = { "
                         "sr_has_colony_beyond_moon = yes sr_colonization_inner_open = yes "
                         "modifier:country_sr_deep_space_exploration_program_bool = yes } } }".split())
        self.assertIn("sr_resume_solar_colonization = yes", _block(decision, "when_taken"))
        # Begin Solar Colonization in that state is the same choice, and starts
        # the programme the same way (review R1: an entry already open)
        begin = _block(_block(decisions, "te_decision_space_mission_solar"), "when_taken")
        self.assertRegex(begin, r"if = \{\s*limit = \{ sr_race_over_moon_free = yes \}\s*"
                                r"sr_resume_solar_colonization = yes")
        # and a finished programme is offered it only for the Moon: a world beyond
        # it released after the race stays out of reach (review R4)
        self.assertRegex(_block(_block(decisions, "te_decision_space_mission_solar"), "is_shown"),
                         r"OR = \{\s*NOT = \{ has_variable = sr_completed_solar_colonization \}\s*"
                         r"sr_sites_late_open = yes\s*\}")
        # its money check, as a climb's (review R2; a surplus until 2026-12-31)
        self.assertIn("sr_ai_space_overstretched = no", _block(decision, "ai_chance"))
        # it stops again once the Moon is full, keeping one Interplanetary Trade Networks
        entry = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        pulse = _block(_block(entry, "je_space_race_solar_colonization"), "on_monthly_pulse")
        done = pulse[pulse.index("has_global_variable = sr_all_colonies_complete"):]
        done = done[:done.index("sr_refresh_milestone_statuses = yes")]
        self.assertRegex(done, r"OR = \{\s*NOT = \{ has_variable = sr_colonization_resumed \}\s*"
                               r"NOT = \{ sr_sites_late_reach = yes \}\s*\}")
        # The record alone: the entry declares Interplanetary Trade Networks from
        # it, once however often the programme finishes (1.15 scaling modifiers).
        self.assertIn("set_variable = { name = sr_completed_solar_colonization value = yes }", done)
        self.assertNotIn("sr_solar_system_trade", done)
        self.assertRegex(_block(entry, "je_space_race_solar_colonization"),
                         r"scaling_modifiers_while_active = \{\s*modifier = sr_solar_system_trade\s*value = \{\s*"
                         r"value = 0\s*if = \{\s*limit = \{ has_variable = sr_completed_solar_colonization \}\s*"
                         r"add = 1\s*\}\s*\}\s*\}")
        self.assertIn("remove_variable = sr_colonization_resumed", done)
        # no launch-side reader treats the flag as "nothing left to claim"
        for path in (("common", "script_values", "sr_launch_window_values.txt"),
                     ("common", "scripted_effects", "sr_launch_window_effects.txt"),
                     ("common", "scripted_effects", "sr_colony_fleet_effects.txt")):
            with self.subTest(file=path[-1]):
                self.assertNotIn("sr_all_colonies_complete", _strip(_raw(*path)))
        self.assertIn("sr_any_site_unclaimed = yes",
                      _block(_block(decisions, "te_decision_space_mission_solar"), "is_shown"))


class RuleTest(unittest.TestCase):
    def test_four_settings_and_the_old_name_kept(self):
        rules = _raw("common", "game_rules", "extra_game_rules.txt")
        body = _block(rules, "space_race_rule")
        settings = re.findall(r"(?m)^\t(\w+) = \{", body)
        self.assertEqual(settings, ["space_race_colonies_full", "space_race_colonies_simple",
                                    "space_race_enabled", "space_race_disabled"])
        self.assertIn("default = space_race_colonies_full", body)
        for setting in settings:
            self.assertIn(f"flag = {setting}", _block(body, setting))

    def test_no_bare_check_of_races_only(self):
        gate = _block(_raw("common", "scripted_triggers", "sr_site_triggers.txt"), "sr_space_race_on")
        self.assertIn("has_game_rule = space_race_enabled", gate)
        offenders = []
        for top in ("common", "events", "gui"):
            for dirpath, _, files in os.walk(os.path.join(REPO, top)):
                for name in files:
                    if not name.endswith((".txt", ".gui")):
                        continue
                    path = os.path.join(dirpath, name)
                    text = _strip(open(path, encoding="utf-8-sig", errors="replace").read())
                    count = text.count("has_game_rule = space_race_enabled")
                    if name == "sr_site_triggers.txt":
                        count -= 1
                    if count:
                        offenders.append(os.path.relpath(path, REPO))
        self.assertEqual(offenders, [])


class CedeColonyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.article = _block(_raw("common", "treaty_articles", "124_cede_colony.txt"), "te_cede_colony")

    def test_the_article_s_shape(self):
        self.assertIn("kind = directed", self.article)
        self.assertIn("usage_limit = once_per_side_with_same_inputs", self.article)
        flags = _block(self.article, "flags")
        self.assertIn("can_be_enforced", flags)
        self.assertIn("giftable", flags)
        self.assertIn("building_type", _block(self.article, "required_inputs"))
        self.assertIn("sr_cede_site_input_valid = yes", _block(self.article, "building_type_valid_trigger"))
        self.assertIn("sr_colonies_contested_enabled = yes", _block(self.article, "visible"))
        self.assertIn("sr_cede_colony_apply = yes", _block(self.article, "on_entry_into_force"))

    def test_every_world_can_be_named_and_moved(self):
        buildings = _raw(str(gss.BUILDINGS_OUT))
        valid = _block(_raw(str(gss.TRIGGERS_OUT)), "sr_cede_site_input_valid")
        apply = _block(_raw(str(gss.EFFECTS_OUT)), "sr_cede_colony_apply")
        for site in gss.SITES:
            building = gss.site_building(site)
            with self.subTest(site=site.key):
                body = _block(buildings, building)
                self.assertIn("always = no", _block(body, "potential"))
                self.assertIn(f"scope:input = bt:{building} global_var:sr_site_holder_{site.key} ?= root", valid)
                self.assertIn(f"input_building_type ?= bt:{building}", apply)
                self.assertIn(gss.transfer_call(site, "treaty"), apply)


def _gui_type(gui, name):
    m = re.search(rf"type {name} = \w+ \{{", gui)
    if m is None:
        raise AssertionError(f"no type {name}")
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(gui[i], 0)
        i += 1
    return gui[m.end():i]


def _instances(section, type_name):
    """The bodies of every `type_name = { ... }` instance in a section."""
    out = []
    for m in re.finditer(rf"\b{type_name} = \{{", section):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(section[i], 0)
            i += 1
        out.append(section[m.end():i])
    return out


class PanelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.widget = _raw("gui", "journal_entry_widgets", "space_race_widget.gui")
        cls.rows = _raw(str(gss.GUI_OUT))
        cls.display = _strip(_raw(str(gss.DISPLAY_OUT)))

    def test_the_solar_system_rows_follow_the_table(self):
        self.assertIn("te_sr_solar_system_rows = {}", _gui_type(self.widget, "te_sr_sec_solar_system"))
        section = _gui_type(self.rows, "te_sr_solar_system_rows")
        rows = re.findall(r"text = \"sr_site_name_(\w+)\"", section)
        self.assertEqual(rows, [s.key for s in gss.panel_order()])
        for site, row in zip(gss.panel_order(), _instances(section, "te_sr_site_row")):
            with self.subTest(site=site.key):
                self.assertIn(f"Var('sr_ss_cap_{site.key}').GetState", row)
                self.assertIn(f"ScriptValue('sr_disp_site_{site.key}')", row)
                self.assertIn(f"ScriptValue('sr_disp_site_target_{site.key}')", row)
                self.assertIn(f"ScriptValue('sr_disp_site_inbound_{site.key}')", row)
                # Solar System is a list to read (UI pass design § 5): the Target
                # button moved to the colony target popup.
                self.assertNotIn("sr_colony_target_sgui", row)
                self.assertRegex(row, r'blockoverride "site_target_button" \{\s*visible = no\s*\}')
                self.assertNotIn('blockoverride "site_window"', row)

    def test_the_target_picker_rows_follow_the_table(self):
        """The colony target popup (UI pass design § 5): every world under its
        location, shown while the popup lists all or the world is one we can
        target, its Target button naming its own index, and its launch window."""
        section = _gui_type(self.rows, "te_sr_target_picker_rows")
        rows = _instances(section, "te_sr_site_row")
        self.assertEqual(re.findall(r"text = \"sr_site_name_(\w+)\"", section), [s.key for s in gss.panel_order()])
        for site, row in zip(gss.panel_order(), rows):
            with self.subTest(site=site.key):
                visible = re.search(r'blockoverride "site_visible" \{\s*visible = "(.*)"', row).group(1)
                self.assertIn("GetVariableSystem.Exists('sr_panel_target_popup_all_open')", visible)
                self.assertIn(f"ScriptValue('sr_disp_tp_shown_{site.key}')", visible)
                self.assertEqual(set(re.findall(r"MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", row)), {str(site.index)})
                for method in ("IsValid", "Execute", "IsValidTooltip", "ExecuteTooltip"):
                    self.assertIn(f"GetScriptedGui('sr_colony_target_sgui').{method}(", row)
                # Choosing closes the popup, after the choice runs.
                self.assertLess(row.index("GetScriptedGui('sr_colony_target_sgui').Execute("),
                                row.index("onclick = \"[GetVariableSystem.Clear('te_popup')]\""))
                body = gss.transit_body(site)
                window = _instances(row, "te_sr_site_window_cell")
                self.assertEqual(len(window), 1)
                self.assertIn(f"ScriptValue('sr_disp_win_state_{body}')", window[0])
                for part in ("win_wait", "win_paid"):
                    if body in gss.NO_WINDOW:
                        self.assertRegex(window[0], rf'blockoverride "{part}" \{{\s*visible = no\s*\}}')
                    else:
                        self.assertIn(f"je_space_race_widget_{part}_{body}", window[0])

    def test_the_target_picker_counts(self):
        """The popup's headings and count read their own values: a world counts
        while we can target it (sr_disp_site_target_<key> 1 or 2)."""
        section = _gui_type(self.rows, "te_sr_target_picker_rows")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"sr_disp_site_target_{site.key} >= 1", _block(self.display, f"sr_disp_tp_shown_{site.key}"))
        for loc in gss.LOCATIONS:
            with self.subTest(location=loc):
                body = _block(self.display, f"sr_disp_tp_count_{loc}")
                self.assertEqual(re.findall(r"add = sr_disp_tp_shown_(\w+)", body),
                                 [s.key for s in gss.SITES if s.location == loc])
                self.assertIn(f"ScriptValue('sr_disp_tp_count_{loc}')", section)
        self.assertEqual(re.findall(r"add = sr_disp_tp_count_(\w+)", _block(self.display, "sr_disp_tp_count")),
                         list(gss.LOCATIONS))
        self.assertEqual(section.count("GetVariableSystem.Exists('sr_panel_target_popup_all_open')"),
                         len(gss.LOCATIONS) + len(gss.SITES))

    def test_the_colony_and_fleet_rows_follow_the_table(self):
        """The Colonies table's rows (audit SPC-5) in place of the Settlers rows."""
        settlers = _instances(_gui_type(self.rows, "te_sr_colony_rows"), "te_sr_colony_row")
        self.assertEqual(len(settlers), len(gss.SITES))
        for site, row in zip(gss.panel_order(), settlers):
            with self.subTest(site=site.key):
                self.assertIn(f'text = "sr_site_name_{site.key}"', row)
                self.assertIn(f"ScriptValue('sr_disp_site_pop_{site.key}')", row)
                self.assertIn(f"ScriptValue('sr_site_room_{site.key}')", row)
                self.assertIn(f"ScriptValue('sr_disp_site_prio_{site.key}')", row)
                self.assertEqual(set(re.findall(r"AddScope\( 'site', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", row)),
                                 {str(site.index)})
        slots = _instances(_gui_type(self.rows, "te_sr_cf_slot_rows"), "te_sr_cf_slot_row")
        self.assertEqual(len(slots), gss.FLEET_SLOTS)
        for n, row in enumerate(slots, start=1):
            self.assertIn(f"GetCustom('sr_cf_slot_{n}_name')", row)
            self.assertIn(f"je_space_race_widget_cf_slot_{n}_eta", row)
        # each in its tab's part, which the status shows on its tab (test_space_race_layout.TabTest)
        for section, tab in (("te_sr_sec_colony_fleets", "fleets"), ("te_sr_sec_colonies", "colonies")):
            self.assertIn(f"\t\t{section} = {{}}", _gui_type(self.widget, f"te_sr_solar_colonization_{tab}"))
            self.assertIn(f"te_sr_solar_colonization_{tab} = {{", _gui_type(self.widget, "te_sr_solar_colonization_status"))

    def test_the_solar_system_list_is_filtered_by_its_own_values(self):
        """Audit SPC-7: a world shows while Solar System lists all, or while it is
        one our fleets can go to, ours, or bound for; a location's heading while
        any of its worlds shows."""
        section = _gui_type(self.rows, "te_sr_solar_system_rows")
        for site, row in zip(gss.panel_order(), _instances(section, "te_sr_site_row")):
            with self.subTest(site=site.key):
                self.assertIn("GetVariableSystem.Exists('sr_panel_solar_system_all_open')", row)
                self.assertIn(f"ScriptValue('sr_disp_ss_shown_{site.key}')", row)
                self.assertIn(f'tooltip = "je_space_race_widget_ss_site_tt_{site.key}"', row)
                shown = _block(self.display, f"sr_disp_ss_shown_{site.key}")
                for value in (f"sr_disp_site_target_{site.key} >= 1", f"sr_disp_site_{site.key} = 1",
                              f"sr_disp_site_inbound_{site.key} >= 1"):
                    self.assertIn(value, shown)
        for loc in gss.LOCATIONS:
            with self.subTest(location=loc):
                self.assertIn(f"ScriptValue('sr_disp_ss_filtered_{loc}')", section)
                body = _block(self.display, f"sr_disp_ss_filtered_{loc}")
                self.assertEqual(re.findall(r"add = sr_disp_ss_shown_(\w+)", body),
                                 [s.key for s in gss.SITES if s.location == loc])


class FleetTest(unittest.TestCase):
    """Colony fleets (slices 2-3 design §§ 3-9)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.triggers = _strip(_raw(str(gss.TRIGGERS_OUT)))
        cls.values = _strip(_raw(str(gss.VALUES_OUT)))
        cls.fleets = _strip(_raw("common", "scripted_effects", "sr_colony_fleet_effects.txt"))
        cls.windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))

    def test_every_world_has_its_fleet_blocks(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                for family in (gss.FOUND, gss.ARRIVE):
                    self.assertTrue(family.body_in(self.effects, site).strip())
                # Its dispatch, founding at once and inbound record: one effect a shape,
                # called with its key.
                for call in (gss.cf_dispatch_call(site), gss.cf_found_now_call(site), gss.note_inbound_call(k)):
                    self.assertIn(f"KEY = {k}", call)
                    self.assertTrue(gss.effect_body(self.effects, call))
                for kind in ("targetable", "departs", "eligible", "beaten"):
                    self.assertRegex(self.triggers, rf"(?m)^sr_cf_{kind}_{k} = \{{")
                for kind in ("goal", "cost", "arrival", "score"):
                    self.assertRegex(self.values, rf"(?m)^sr_cf_{kind}_{k} = \{{")

    def test_the_founding_names_this_and_opens_the_entry_before_the_event(self):
        for site in gss.SITES:
            body = gss.FOUND.body_in(self.effects, site.key)
            with self.subTest(site=site.key):
                claim = f"set_global_variable = {{ name = sr_colony_{site.key} value = yes }}"
                holder = f"set_global_variable = {{ name = sr_site_holder_{site.key} value = this }}"
                self.assertLess(body.index(claim), body.index(holder))
                self.assertLess(body.index(holder), body.index(gss.sync_call(site.key)))
                self.assertEqual(re.findall(r"DISCOVERY = (\w+)", body), list(site.discoveries))
                self.assertLess(body.index("sr_cf_open_entry = yes"),
                                body.index(f"trigger_event = {{ id = space_race_colony_events.{site.event} }}"))

    def test_a_landing_takes_its_world_then_its_body_s_others_then_is_lost(self):
        for site in gss.SITES:
            body = gss.ARRIVE.body_in(self.effects, site.key)
            founded = re.findall(r"sr_site_by_key = \{ DO = found KEY = (\w+) \}", body)
            with self.subTest(site=site.key):
                self.assertEqual(founded[0], site.key)
                others = [s.key for s in gss.body_group(site) if s is not site]
                self.assertEqual(founded[1:], others)
                self.assertEqual(len(re.findall(r"sr_cf_note_diverted = \{ TARGET = (\d+) FOUNDED = (\d+) \}", body)),
                                 len(others))
                self.assertIn(f"sr_cf_note_lost = {{ TARGET = {site.index} }}", body)
        # Each launch-window body diverts within itself; the asteroids, Venus,
        # Mercury and, since 2026-12-05, each Kuiper Belt world have no other world.
        for site in gss.SITES:
            self.assertTrue(all(s.body == site.body for s in gss.body_group(site)))

    def test_a_dispatch_spends_its_cost_and_checks_the_window(self):
        for site in gss.SITES:
            if site in gss.LUNAR:
                continue  # founded the month it leaves (test_a_lunar_fleet_founds_the_month_it_leaves)
            body = gss.effect_body(self.effects, gss.cf_dispatch_call(site))
            with self.subTest(site=site.key):
                self.assertIn(f"set_local_variable = {{ name = sr_cf_new_site value = {site.index} }}", body)
                self.assertIn(f"value = sr_cf_cost_{site.key}", body)
                # the cost is spent through the draw (colony ships design § 14: our
                # stores at Earth first under Full, then the bar) before the fleet goes
                self.assertIn("set_local_variable = { name = sr_cf_spend_amt value = var:sr_goal_before_colony }", body)
                self.assertLess(body.index("sr_cf_spend = yes"), body.index("sr_cf_store_new = {"))
                gate = re.findall(r"sr_launch_window_gate_check = \{ BODY = (\w+) \}", body)
                self.assertEqual(gate, [site.body] if site.body else [])
                arrival = _block(self.values, f"sr_cf_arrival_{site.key}")
                self.assertIn(f"add = sr_transit_months_{gss.transit_body(site)}", arrival)

    def test_the_outer_worlds_need_deep_space_or_a_colony_under_simple_and_full(self):
        for site in gss.SITES:
            body = _block(self.triggers, f"sr_cf_targetable_{site.key}")
            with self.subTest(site=site.key):
                self.assertIn(f"sr_current_colonization_stage >= {site.stage}", body)
                needs = "country_sr_deep_space_exploration_program_bool" in body
                self.assertEqual(needs, site.stage >= 3)
                # a lunar colony is no way past the Deep Space gate (lunar design § 4),
                # under races only too: there `possible` keeps any colony holder running
                self.assertEqual("sr_has_colony_beyond_moon = yes" in body, site.stage >= 3)
                self.assertNotIn("sr_has_space_colony", body)
                races = re.search(r"AND = \{ NOT = \{ sr_colonies_contested_enabled = yes \} ([^\n]*) \}\n", body)
                self.assertEqual(gss.DEEP_SPACE_OPEN in races.group(1), site.stage >= 3)
        beyond = _block(self.triggers, "sr_has_colony_beyond_moon")
        self.assertEqual(set(re.findall(r"global_var:sr_site_holder_(\w+) \?= this", beyond)),
                         {s.key for s in gss.SITES if s.stage >= 1})
        # free: unclaimed and not a ruin, as sr_cf_targetable_<key> reads it (review M4)
        lunar_open = _block(self.triggers, "sr_sites_lunar_open")
        self.assertEqual(re.findall(r"sr_lunar_world_free_(\w+) = yes", lunar_open),
                         [s.key for s in gss.LUNAR])
        for s_ in gss.LUNAR:
            free = _block(self.triggers, f"sr_lunar_world_free_{s_.key}")
            self.assertIn(f"NOT = {{ has_global_variable = sr_site_ruined_{s_.key} }}", free)
        inner = _block(self.triggers, "sr_sites_inner_beyond_moon_unclaimed")
        self.assertEqual(re.findall(r"sr_colony_(\w+) \}", inner), [s.key for s in gss.SITES if 1 <= s.stage <= 2])

    def test_a_lunar_fleet_founds_the_month_it_leaves(self):
        """The Moon has no transit (design § 3.3): its dispatch founds the colony at
        once, and the slot limit doesn't hold it up, since it never takes a slot."""
        launch = _block(self.fleets, "sr_cf_launch_month")
        self.assertNotIn("sr_cf_has_free_slot", launch)
        for site in gss.SITES:
            k = site.key
            dispatch = gss.effect_body(self.effects, gss.cf_dispatch_call(site))
            eligible = _block(self.triggers, f"sr_cf_eligible_{k}")
            with self.subTest(site=k):
                # a second country this month can't found it: the first's claim is
                # already set, and both ways in test the world unclaimed (review focus 5)
                self.assertIn(f"sr_cf_targetable_{k} = yes", eligible)
                self.assertIn(f"NOT = {{ has_global_variable = sr_colony_{k} }}",
                              _block(self.triggers, f"sr_cf_targetable_{k}"))
                if site in gss.LUNAR:
                    self.assertEqual(dispatch.split(), ["sr_cf_found_now_ungated", "=", "{", "KEY", "=", k, "}",
                                                        "sr_cf_after_found", "=", "{", "INDEX", "=", str(site.index), "}"])
                    self.assertNotIn("sr_cf_has_free_slot", eligible)
                    self.assertEqual(gss.transit_body(site), "moon")
                    # the spend before the claim: our stores at Earth and the bar pay the
                    # world's cost (sr_cf_spend, colony ships design § 14), then it is founded
                    now = gss.effect_body(self.effects, gss.cf_found_now_call(site))
                    self.assertLess(now.index(f"set_variable = {{ name = sr_goal_before_colony value = sr_cf_cost_{k} }}"),
                                    now.index("sr_cf_spend = yes"))
                    self.assertLess(now.index("sr_cf_spend = yes"), now.index(gss.by_key_call("found", k)))
                    # the double claim it can't make: the self-check before the claim
                    found = gss.FOUND.body_in(_raw(str(gss.EFFECTS_OUT)), k)
                    guard = f"has_global_variable = sr_site_holder_{k}"
                    self.assertIn(guard, found)
                    self.assertIn(f"TE_SELF_CHECK BROKEN lunar_double_claim {k}", found)
                    self.assertLess(found.index(guard),
                                    found.index(f"set_global_variable = {{ name = sr_site_holder_{k} value = this }}"))
                else:
                    # under Full a fleet bound for the world's location (colony ships design § 3.1)
                    self.assertIn(f"sr_cf_store_new = {{ LOC = {gss.fleet_location(site)} CODE = {gss.location_code(gss.fleet_location(site))} }}",
                                  dispatch)
                    self.assertIn(f"set_local_variable = {{ name = sr_cf_new_goal value = sr_cf_goal_{k} }}", dispatch)
                    self.assertIn(f"sr_cf_reach_{gss.fleet_location(site)} = yes", eligible)
                    # a free slot, or (under Full) our lowest store at Earth, whose slot
                    # the launch takes (colony ships design § 14; the owner, 2026-12-05)
                    slot = "sr_cf_slot_free_for = yes"
                    self.assertIn(slot, eligible)
                    self.assertLess(eligible.index(f"sr_cf_targetable_{k} = yes"), eligible.index(slot))
        ready = _block(self.triggers, "sr_cf_target_ready")
        for site in gss.SITES:
            with self.subTest(target=site.key):
                branch = re.search(rf"AND = \{{ var:sr_cf_target = {site.index} ([^\n]*) \}}\n", ready)
                self.assertTrue(branch, site.key)
                self.assertEqual("sr_cf_slot_free_for = yes" in branch.group(1),
                                 site not in gss.LUNAR)
                self.assertNotIn("sr_cf_has_free_slot", branch.group(1))
                self.assertIn(f"sr_cf_targetable_{site.key} = yes", branch.group(1))

    def test_the_landing_site_discounts_its_world(self):
        """The Moon Landing's site choice takes 25% off that lunar world's progress
        for the country that made it (design § 3.4). The variables are the
        landing event's own."""
        events = _strip(_raw("events", "space_race_events.txt"))
        chosen = set(re.findall(r"set_variable = \{ name = (sr_moon_site_\w+) value = yes \}", events))
        self.assertEqual(set(gss.LANDING_SITES.values()), chosen)
        self.assertLessEqual(set(gss.LANDING_SITES), {s.key for s in gss.LUNAR})
        factor = _block(_strip(_raw("common", "script_values", "space_race_values.txt")), "sr_landing_site_factor")
        self.assertEqual(factor.split(), ["value", "=", "0.75"])
        for site in gss.SITES:
            base = _block(self.values, f"sr_cf_base_goal_{site.key}")
            goal = _block(self.values, f"sr_cf_goal_{site.key}")
            with self.subTest(site=site.key):
                var = gss.LANDING_SITES.get(site.key)
                self.assertIn(f"value = sr_colonization_goal_stage_{site.stage}", base)
                self.assertNotIn("sr_solar_colonization_goal", base)
                self.assertEqual(goal.split()[:3], ["value", "=", f"sr_cf_base_goal_{site.key}"])
                discount = f"limit = {{ has_variable = {var} }} multiply = sr_landing_site_factor"
                # in the base (simple and full), and in the races only arm, which reads the stage's goal
                self.assertEqual(base.count("multiply = sr_landing_site_factor"), int(var is not None))
                self.assertEqual(goal.count("multiply = sr_landing_site_factor"), int(var is not None))
                if var:
                    self.assertIn(discount, base)
                    self.assertIn(discount, goal)
        # The chosen Target's bar reads the world's own goal, discount and all, through the
        # base goal: sr_cf_goal_<key> reads sr_solar_colonization_goal, which reads this (a cycle).
        target = _block(self.values, "sr_cf_target_goal")
        self.assertEqual(target.split()[:3], ["value", "=", "sr_colonization_goal_stage_0"])
        self.assertNotRegex(target, r"\bsr_cf_goal_")
        for site in gss.SITES:
            self.assertIn(f"value = sr_cf_base_goal_{site.key} }}", target)
        # Races only: the draw's spend has no discount (the stage's goal, sr_launch_fleet_cost).
        fleet_cost = _block(_strip(_raw("common", "script_values", "sr_launch_window_values.txt")), "sr_launch_fleet_cost")
        self.assertEqual(fleet_cost.split(), ["value", "=", "sr_launch_best_cost", "add", "=", "1",
                                              "multiply", "=", "sr_solar_colonization_goal"])
        self.assertNotIn("sr_landing_site_factor", _block(_strip(_raw("common", "script_values", "space_race_values.txt")),
                                                           "sr_solar_colonization_goal"))
        # The hover: 1 while the discount is ours, 2 under races only while the world isn't our Target.
        display = _strip(_raw(str(gss.DISPLAY_OUT)))
        loc = "".join(_raw("localization", "english", f)
                      for f in sorted(os.listdir(os.path.join(REPO, "localization", "english"))) if f.endswith(".yml"))
        for k, var in gss.LANDING_SITES.items():
            index = next(s.index for s in gss.SITES if s.key == k)
            with self.subTest(hover=k):
                shown = _block(display, f"sr_disp_site_landing_{k}")
                self.assertIn(f"limit = {{ has_variable = {var} }}", shown)
                self.assertIn(f"NOT = {{ AND = {{ has_variable = sr_cf_target var:sr_cf_target = {index} }} }}", shown)
                hover = re.search(rf'(?m)^ je_space_race_widget_ss_site_tt_{k}:\d* "(.*)"$', loc).group(1)
                for n, key in ((1, "sr_site_landing_discount_tt"), (2, "sr_site_landing_discount_target_tt")):
                    self.assertIn(f"ScriptValue('sr_disp_site_landing_{k}'), '(CFixedPoint){n}' ), '{key}'", hover)

    def test_the_score_is_the_design_s(self):
        for site in gss.SITES:
            body = _block(self.values, f"sr_cf_score_{site.key}")
            with self.subTest(site=site.key):
                self.assertIn(f"value = {gss.SCORE_BASE - gss.SCORE_PER_STAGE * site.stage}", body)
                self.assertIn(f"divide = {gss.SCORE_TRANSIT_DIVISOR}", body)
                self.assertIn(f"subtract = {gss.SCORE_BEATEN}", body)
                self.assertIn(f"min = {gss.SCORE_FLOOR}", body)
        self.assertGreater(gss.SCORE_FLOOR, -1000)  # above sr_cf_no_score
        self.assertIn("sr_cf_no_score = { value = -1000 }", self.values)
        # The route limit (the owner, 2026-12-05): 168 months, twice a fleet of
        # tenders' 84 months of supply; the fleets read it in quarters.
        self.assertEqual(gss.ROUTE_LIMIT_MONTHS, 168)
        self.assertIn(f"sr_route_limit_months = {{ value = {gss.ROUTE_LIMIT_MONTHS} }}", self.values)
        self.assertIn("sr_route_limit_quarters = { value = sr_route_limit_months multiply = 4 }", self.values)

    def test_the_stage_recompute_lists_each_stage_s_worlds_and_completes(self):
        body = _block(self.effects, "sr_sites_recompute_stage")
        parts = re.split(r"set_global_variable = \{ name = sr_colonization_stage value = (\d) \}", body)
        # each stage's branch, then the else that sets the last stage and completes the race
        self.assertEqual([int(n) for n in parts[1::2]], [*gss.STAGES, gss.STAGES[-1]])
        for i in range(1, 2 * len(gss.STAGES), 2):
            stage = int(parts[i])
            listed = set(re.findall(r"has_global_variable = sr_colony_(\w+)", parts[i - 1]))
            self.assertEqual(listed, {s.key for s in gss.stage_sites(stage)}, stage)
        self.assertIn("set_global_variable = { name = sr_all_colonies_complete value = yes }", body)

    def test_the_stage_goals_are_the_generator_s(self):
        for stage, goal in gss.STAGE_GOALS.items():
            self.assertIn(f"sr_colonization_goal_stage_{stage} = {{ value = {goal} }}", self.values)
        goal = _block(_strip(_raw("common", "script_values", "space_race_values.txt")), "sr_solar_colonization_goal")
        self.assertEqual(set(re.findall(r"sr_colonization_goal_stage_(\d)", goal)), {str(n) for n in gss.STAGES})
        self.assertEqual(gss.STAGE_GOALS, {0: 300, 1: 450, 2: 525, 3: 600, 4: 700, 5: 800})
        self.assertIn("value = sr_cf_target_goal", goal)

    def test_the_launch_month_branches_on_the_rule(self):
        month = _block(self.windows, "sr_launch_month")
        self.assertLess(month.index("NOT = { sr_cf_target_valid = yes }"), month.index("sr_cf_launch_month = yes"))
        self.assertLess(month.index("sr_colonies_contested_enabled = yes"), month.index("sr_cf_launch_month = yes"))
        self.assertLess(month.index("sr_cf_found_target_now = yes"), month.index("sr_launch_fleet_ready = yes"))
        launch = _block(self.fleets, "sr_cf_launch_month")
        # the slot test is the worlds' own (sr_cf_eligible_<k>, sr_cf_target_ready): a
        # lunar fleet takes none (test_a_lunar_fleet_founds_the_month_it_leaves)
        self.assertIn("sr_cf_target_ready = yes", launch)
        self.assertIn("sr_cf_dispatch_target = yes", launch)
        self.assertIn("sr_cf_pick_auto = yes", launch)

    def test_every_slot_is_listed(self):
        site_triggers = _strip(_raw("common", "scripted_triggers", "sr_site_triggers.txt"))
        free = _block(site_triggers, "sr_cf_has_free_slot")
        self.assertEqual(re.findall(r"has_variable = sr_cf_(\d)_site", free),
                         [str(n) for n in range(1, gss.FLEET_SLOTS + 1)])
        for name, call in (("sr_cf_global_arrivals", "sr_cf_arrive_slot"), ("sr_cf_rebuild_inbound", "sr_cf_note_slot"),
                           ("sr_cf_debug_land_all_now", "sr_cf_debug_land_slot")):
            body = _block(self.fleets, name)
            with self.subTest(effect=name):
                self.assertEqual(re.findall(rf"{call} = \{{ N = (\d) \}}", body),
                                 [str(n) for n in range(1, gss.FLEET_SLOTS + 1)])
        store = _block(self.fleets, "sr_cf_store_new")
        self.assertEqual(re.findall(r"sr_cf_fill_slot = \{ N = (\d) \}", store),
                         [str(n) for n in range(1, gss.FLEET_SLOTS + 1)])

    def test_the_global_step_lands_fleets_before_the_worlds_step(self):
        step = _block(_strip(_raw("common", "scripted_effects", "sr_site_effects.txt")), "sr_sites_global_monthly")
        self.assertLess(step.index("sr_cf_global_arrivals = yes"), step.index("sr_sites_monthly = yes"))
        self.assertLess(step.index("sr_sites_monthly = yes"), step.index("sr_cf_global_after = yes"))
        after = _block(self.fleets, "sr_cf_global_after")
        self.assertLess(after.index("sr_cf_rebuild_inbound = yes"), after.index("sr_sites_recompute_stage = yes"))
        clear = _block(self.effects, "sr_sites_clear_inbound")
        for site in gss.SITES:
            for var in (f"sr_site_inbound_{site.key}", f"sr_site_inbound_first_{site.key}",
                        f"sr_site_inbound_by_{site.key}"):
                self.assertIn(f"remove_global_variable = {var} ", clear)

    def test_the_notice_names_both_worlds(self):
        custom = _raw(str(gss.CUSTOM_LOC_OUT))
        for name in ("sr_cf_target_name", "sr_cf_notice_target_name", "sr_cf_notice_founded_name",
                     *[f"sr_cf_slot_{n}_name" for n in range(1, gss.FLEET_SLOTS + 1)]):
            self.assertRegex(custom, rf"(?m)^{name} = \{{")
        events = _strip(_raw("events", "space_race_events.txt"))
        notice = _block(events, "space_race_events.92")
        self.assertIn("sr_cf_clear_notice = yes", notice)


class MoonStageTest(unittest.TestCase):
    """Stage 0, the Moon (lunar colonization design §§ 3-4)."""

    def test_the_race_starts_at_the_moon(self):
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        self.assertIn("set_global_variable = { name = sr_colonization_stage value = 0 }", je)
        self.assertNotIn("set_global_variable = { name = sr_colonization_stage value = 1 }", je)
        self.assertEqual(gss.STAGES, (0, 1, 2, 3, 4, 5))
        draw = _block(_strip(_raw(str(gss.EFFECTS_OUT))), "sr_establish_colony_effect")
        self.assertIn("set_global_variable = { name = sr_colonization_stage value = 0 }", draw)
        # the once-a-game OK in each lunar draw branch; BROKEN when Races Only holds at the Moon
        for site in gss.LUNAR:
            self.assertIn(f"TE_SELF_CHECK OK lunar_stage0_draw world={site.key} ", draw)
        held = _block(_strip(_raw("common", "scripted_effects", "sr_colony_fleet_effects.txt")), "sr_launch_note_held")
        broken = held[held.index("NOT = { sr_colonies_contested_enabled = yes }"):held.index("TE_SELF_CHECK BROKEN")]
        for line in ("NOT = { sr_colonies_contested_enabled = yes }", "NOT = { has_variable = sr_cf_target }",
                     "has_global_variable = sr_colonization_stage", "global_var:sr_colonization_stage = 0",
                     "sr_sites_lunar_open = yes", "var:sr_launch_held_months >= 3",
                     "NOT = { has_global_variable = sr_lunar_stage0_draw_broken_logged }"):
            self.assertIn(line, broken)
        self.assertIn("set_global_variable = { name = sr_lunar_stage0_draw_broken_logged value = yes }", held)
        # Races only steps from the Moon to stage 1 once all six are claimed.
        check = _block(_strip(_raw(str(gss.EFFECTS_OUT))), "sr_check_colony_stage_effect")
        first = _block(check, "if")
        self.assertIn("global_var:sr_colonization_stage = 0", first)
        self.assertEqual(re.findall(r"has_global_variable = sr_colony_(\w+)", first), [s.key for s in gss.LUNAR])
        self.assertIn("set_global_variable = { name = sr_colonization_stage value = 1 }", first)

    def test_the_fabrication_check_skips_the_mass_driver(self):
        """The Mass Driver's points need no method, so a holder's OK would be a false pass."""
        modifiers = _strip(_raw("common", "static_modifiers", "space_race_modifiers.txt"))
        self.assertIn("country_sr_module_fabrication_add", _block(modifiers, "sr_colony_imbrium_massdriver"))
        check = _block(_strip(_raw("common", "scripted_effects", "sr_colony_module_effects.txt")),
                       "sr_mod_fabrication_self_check")
        self.assertIn("NOT = { has_variable = sr_colony_imbrium_massdriver_held }", _block(check, "limit"))
        # the record the declaration's gate reads, which the generated code writes (#1404)
        generated = _raw("common", "scripted_effects", "sr_sites_generated.txt")
        self.assertIn("sr_site_mark_held = { VAR = sr_colony_imbrium_massdriver_held }",
                      gss.MIRROR_ON.body_in(generated, "imbrium"))
        self.assertNotIn("_mult", _block(check, "limit"))
        # the only specialization that fabricates
        fabricating = [m for s in gss.SITES for m in gss.spec_modifiers(s)
                       if "country_sr_module_fabrication_add" in _block(modifiers, m)]
        self.assertEqual(fabricating, ["sr_colony_imbrium_massdriver"])

    def test_the_outer_draw_needs_deep_space_or_a_colony_beyond_the_moon(self):
        """Under races only, `possible` keeps any colony holder running, so a lunar
        colony alone would reach stages 3 to 5 without Deep Space (design § 4)."""
        draw = _block(_strip(_raw(str(gss.EFFECTS_OUT))), "sr_establish_colony_effect")
        branches = re.findall(r"trigger = \{(.*?)\}\s*set_global_variable = \{ name = sr_colony_(\w+) value = yes \}",
                              draw, re.S)
        stage = {s.key: s.stage for s in gss.SITES}
        self.assertEqual({k for _, k in branches}, set(stage))
        for trigger, k in branches:
            with self.subTest(world=k):
                self.assertEqual(gss.DEEP_SPACE_OPEN in trigger, stage[k] >= 3)

    def test_the_world_count_is_the_table_s(self):
        values = _strip(_raw(str(gss.VALUES_OUT)))
        total = _block(values, "sr_total_global_colonies")
        self.assertEqual(re.findall(r"has_global_variable = sr_colony_(\w+) \} add = 1", total),
                         [s.key for s in gss.SITES])
        count = _block(values, "sr_sites_world_count").split()
        head = f"value = {len(gss.SITES) - 5} if = {{ limit = {{ {gss.EXPANSION_ON} = yes }} add = 5 }} else = {{".split()
        self.assertEqual(count[:len(head)], head)
        hand = _strip(_raw("common", "script_values", "space_race_values.txt"))
        self.assertNotRegex(hand, r"(?m)^sr_total_global_colonies = \{")
        display = _strip(_raw("common", "script_values", "space_race_display_values.txt"))
        self.assertNotIn("divide = 34", display)
        self.assertEqual(display.count("divide = sr_sites_world_count"), 2)
        # The panel's world counts read the table's, not a literal (review M1).
        loc = "".join(_raw("localization", "english", f)
                      for f in sorted(os.listdir(os.path.join(REPO, "localization", "english"))) if f.endswith(".yml"))
        for key in ("je_space_race_widget_colonies_held_figure", "je_space_race_widget_ov_worlds",
                    "je_space_race_widget_ov_worlds_tt_ours", "je_space_race_widget_ov_worlds_tt_theirs",
                    "je_space_race_widget_ovc_colonies_fig_calm",
                    "je_space_race_widget_ss_all", "je_space_race_widget_ss_filtered"):
            with self.subTest(key=key):
                text = re.search(rf'(?m)^ {key}:\d* "(.*)"$', loc).group(1)
                self.assertIn("ScriptValue('sr_sites_world_count')", text)
                self.assertNotRegex(text, r"\b(34|40)\b")


class PopulationTest(unittest.TestCase):
    """Colony population (slices 2-3 design § 10)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.values = _strip(_raw(str(gss.VALUES_OUT)))
        cls.population = _strip(_raw("common", "scripted_effects", "sr_colony_population_effects.txt"))
        cls.pop_values = _strip(_raw("common", "script_values", "sr_colony_population_values.txt"))

    def test_every_world_has_room_people_and_weights(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                # The table's room times the base room factor (Space Colonization,
                # Terraforming; test_colony_people.BaseRoomTest).
                self.assertIn(f"sr_site_base_room_{k} = {{ value = sr_site_room_mult_value_{k} "
                              f"multiply = {site.room * 1000} }}", self.values)
                # Habitats add the world's Habitat share of the base room a level
                # (colony people design § 4.4; half before the technologies).
                room = _block(self.values, f"sr_site_room_{k}")
                self.assertIn(f"value = sr_site_hab_value_{k}", room)
                # ... doubled where a discovery there boosts Habitats (2026-11-25).
                self.assertIn(f"multiply = {gss.hab_share_eff(site)}", room)
                self.assertIn(f"multiply = sr_site_base_room_{k}", room)
                for kind in ("sr_site_pop_value", "sr_site_free_room", "sr_site_crews", "sr_emig_prio_weight",
                             "sr_emig_weight"):
                    self.assertRegex(self.values, rf"(?m)^{kind}_{k} = \{{")
                self.assertIn(f"add = sr_emig_weight_{k}", _block(self.values, "sr_emig_weight_total"))
                self.assertIn(f"add = sr_site_pop_value_{k}", _block(self.values, "sr_offworld_pop_total"))
        self.assertEqual(sum(s.room for s in gss.SITES), 945 + 105)  # the solar expansion's five, 105

    def test_the_priority_weights_are_the_design_s(self):
        self.assertEqual(gss.PRIORITY_WEIGHTS, (0, 1, 2, 4))
        for site in gss.SITES:
            body = _block(self.values, f"sr_emig_prio_weight_{site.key}")
            self.assertEqual(re.findall(r"var:sr_emig_prio_\w+ = (\d) \} value = (\d)", body),
                             [("0", "0"), ("1", "1"), ("3", "4")])
            self.assertIn("value = 2", body)

    def test_the_people_stay_with_the_world_and_the_priority_with_the_holder(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertIn(f"remove_global_variable = sr_site_pop_{k}", gss.RELEASE.body_in(self.effects, k))
                self.assertIn(f"remove_variable = sr_emig_prio_{k}", gss.UNMIRROR.body_in(self.effects, k))
                self.assertNotIn("sr_site_pop_", gss.effect_body(self.effects, gss.transfer_call(site, "heir")))
                monthly = gss.MONTHLY.body_in(self.effects, k)
                growth = monthly[monthly.index("# 5.") if "# 5." in monthly else monthly.index("sr_colonies_contested_enabled"):]
                self.assertIn("sr_colonies_contested_enabled = yes", growth)
                self.assertIn(f"multiply = sr_site_growth_{k}", growth)
                # The base rate, faster by the holder's Self-Directed Evolution marker (era 13 spec § 7.3).
                factor = _block(self.values, f"sr_site_growth_{k}")
                self.assertIn(f"value = {1 + gss.GROWTH_PER_MONTH}", factor)
                self.assertIn(f"global_var:sr_site_holder_{k} = {{ add = modifier:{gss.GROWTH_MODIFIER} }}", factor)
                self.assertIn(f"exists = global_var:sr_site_holder_{k}", factor)
                # Less a Habitat's share while one comes down (dismantling, owner 2026-10-31).
                self.assertIn(f"max = sr_site_room_held_{k}", growth)
                share = _block(self.effects, "sr_emig_distribute")
                self.assertIn(f"max = sr_site_free_room_{k}", share)

    def test_a_batch_is_half_middle_and_half_lower_from_every_state(self):
        """Every state gives in proportion to its people (colony people design
        § 6.3; test_sr_settler_draw.py holds the rule)."""
        month = _block(self.population, "sr_emig_month")
        # The batches are taken in sr_emig_take_batches, from both of the month's passes.
        give = _block(self.population, "sr_emig_take_batches")
        self.assertEqual(month.count("sr_emig_take_batches = yes"), 2)
        kills = re.findall(r"kill_population_in_state = \{ value = (\d+) strata = (\w+) \}", give)
        self.assertEqual(kills, [("250", "middle"), ("250", "lower")])
        batch = float(re.search(r"sr_emig_batch_people = \{\s*value = (\d+)", self.pop_values).group(1))
        self.assertEqual(sum(int(v) for v, _ in kills), batch)
        self.assertNotIn("building_space_program", month)
        self.assertIn("count = local_var:sr_emig_take", give)
        self.assertIn("sr_colonies_contested_enabled = yes", month)

    def test_the_entry_declares_its_population_modifiers(self):
        # 1.15 scaling modifiers (#1404): the off-world bonus is declared on the
        # entry from the country value the monthly refresh used to apply it at
        # (test_sr_solar_scaling_modifiers pins them; the emigration programme went:
        # colony people design § 6.2, settlers bill on the Space Program); no refresh is left to call.
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        entry = _block(je, "je_space_race_solar_colonization")
        for name, limit, value in (
                ("sr_offworld_population", "sr_offworld_pop_total >= sr_offworld_bonus_minimum", "sr_offworld_units"),):
            with self.subTest(modifier=name):
                self.assertRegex(entry, r"scaling_modifiers_while_active = \{\s*modifier = " + name + r"\s*value = \{"
                                 r"\s*value = 0\s*if = \{\s*limit = \{\s*sr_colonies_contested_enabled = yes\s*"
                                 + re.escape(limit) + r"\s*\}\s*add = " + value + r"\s*\}\s*\}\s*\}")
        self.assertNotIn("sr_emig_refresh_modifiers", self.population)
        pulse = _block(entry, "on_monthly_pulse")
        for call in ("sr_emig_ai_review = yes", "sr_emig_month = yes"):
            self.assertIn(call, pulse)

    def test_nothing_refreshes_the_entry_s_modifiers(self):
        # The declarations follow their inputs (a level set by the AI's review or
        # the Settlers button, a supply toggled, a module landed): the monthly
        # refresh and its callers are gone, with the once-per-effect rule it needed.
        for parts in (("common", "scripted_effects", "sr_colony_population_effects.txt"),
                      ("common", "scripted_guis", "sr_colony_sguis.txt"),
                      ("common", "journal_entries", "je_space_race.txt"),
                      ("events", "te_debug_space_race_events.txt"),
                      (str(gss.EFFECTS_OUT),)):
            with self.subTest(file=parts[-1]):
                text = _strip(_raw(*parts))
                self.assertNotIn("sr_emig_refresh_modifiers", text)
                self.assertNotIn("sr_mod_refresh_facilities", text)

    def test_every_settler_sent_lands(self):
        # A colony capped at its free room passes the rest on: passes share
        # what is left among the colonies with room until everyone has landed.
        distribute = _block(self.effects, "sr_emig_distribute")
        self.assertIn("set_local_variable = { name = sr_emig_left value = local_var:sr_emig_sent }", distribute)
        loop = _block(distribute, "while")
        limit = _block(loop, "limit")
        self.assertIn("local_var:sr_emig_left >= 1", limit)
        self.assertIn(f"local_var:sr_emig_passes < {len(gss.SITES)}", limit)
        self.assertIn("sr_emig_weight_total > 0", limit)
        self.assertIn("change_local_variable = { name = sr_emig_passes add = 1 }", loop)
        self.assertIn("set_local_variable = { name = sr_emig_weight_sum value = sr_emig_weight_total }", loop)
        self.assertNotIn("sr_emig_weight_sum", _block(self.population, "sr_emig_month"))
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertIn(f"multiply = sr_emig_weight_{k}", loop)
                self.assertIn(f"max = sr_site_free_room_{k}", loop)
                self.assertIn(f"change_global_variable = {{ name = sr_site_pop_{k} add = local_var:sr_emig_share }}", loop)
        self.assertEqual(loop.count("value = local_var:sr_emig_pass\n"), len(gss.SITES))
        self.assertEqual(loop.count("change_local_variable = { name = sr_emig_left subtract = local_var:sr_emig_share }"),
                         len(gss.SITES))


class ModulesTest(unittest.TestCase):
    """Colony modules and Extraplanetary Base room (slice 4,
    2026-10-25-solar-colonization-modules-and-bases-design.md)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.triggers = _strip(_raw(str(gss.TRIGGERS_OUT)))
        cls.values = _strip(_raw(str(gss.VALUES_OUT)))
        cls.shared = _strip(_raw("common", "scripted_effects", "sr_site_effects.txt"))
        cls.modules = _strip(_raw("common", "scripted_effects", "sr_colony_module_effects.txt"))
        cls.rows = _raw(str(gss.GUI_OUT))

    def test_the_table_s_slots_and_base_room(self):
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(site.slots, range(1, 5))
                self.assertIn(site.ebase_room, range(50, 301))
                self.assertIn(site.ebase_grade, range(-45, 31))
        self.assertEqual(sum(s.ebase_room for s in gss.SITES), 4325 + 575)
        best = max(gss.SITES, key=lambda s: s.ebase_grade)
        self.assertEqual(best.key, "psyche")
        # The outer worlds are poorer than the inner, stage by stage on average.
        means = [sum(s.ebase_grade for s in gss.stage_sites(n)) / len(gss.stage_sites(n)) for n in range(1, 6)]
        self.assertEqual(means, sorted(means, reverse=True))

    def test_the_slot_technologies_carry_the_habitat_room_the_worlds_read(self):
        """Colony people design § 5, as a technology marker
        (scripting_best_practices.md § Technology markers): the five
        technologies that gave a module slot each (colony management design
        § 5) carry +0.1 Habitat Room instead, so their tooltips say so, and each
        world's Habitat share reads the holder's modifier, not the technologies."""
        name = gss.HABITAT_MODIFIER
        types = _strip(_raw("common", "modifier_type_definitions", "space_race_modifier_types.txt"))
        self.assertIn("script_only = yes", _block(types, name))
        carriers = {"era_11.txt": ("nuclear_thermal_propulsion",),
                    "era_12.txt": ("orbital_manufacturing", "advanced_nanofabrication", "space_colonization"),
                    "era_13.txt": ("molecular_assemblers",)}
        for era, techs in carriers.items():
            text = _strip(_raw("common", "technology", "technologies", era))
            for tech in techs:
                with self.subTest(tech=tech):
                    self.assertIn(f"{name} = 0.1", _block(text, tech))
            self.assertEqual(len(re.findall(rf"\b{name} = 0\.1\b", text)), len(techs), era)
        found = []
        for root, _, files in os.walk(os.path.join(REPO, "common")):
            for f in files:
                path = os.path.join(root, f)
                if f.endswith(".txt") and re.search(rf"\b{name} = -?[\d.]", _strip(open(path, encoding="utf-8-sig").read())):
                    found.append(os.path.relpath(path, REPO))
        self.assertEqual(sorted(found), sorted(os.path.join("common", "technology", "technologies", e) for e in carriers))
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                body = _block(self.values, f"sr_site_hab_share_now_{k}")
                self.assertIn(f"value = {gss.HABITAT_BASE_SHARE}", body)
                self.assertIn(f"global_var:sr_site_holder_{k} = {{ add = modifier:{name} }}", body)
                self.assertNotIn("has_technology_researched", body)

    def test_a_specialization_reads_its_founding_level_until_a_module_raises_it(self):
        for site in gss.SITES:
            k = site.key
            for slot, option in (("a", 1), ("b", 2)):
                body = _block(self.values, f"sr_site_lvl_{slot}_value_{k}")
                with self.subTest(site=k, slot=slot):
                    self.assertIn(f"value = global_var:sr_site_lvl_{slot}_{k}", body)
                    self.assertIn(f"global_var:sr_site_spec_{k} = {option} }} value = 1", body)
                    self.assertLess(body.index(f"sr_site_lvl_{slot}_{k}"), body.index(f"sr_site_spec_{k}"))

    def test_staffing_counts_crews_against_the_crewed_levels(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                levels = _block(self.values, f"sr_site_levels_{k}")
                self.assertEqual(re.findall(r"= (sr_site_\w+_value_\w+)", levels),
                                 [gss.level_value(t, site) for t in gss.crewed_types(site)])
                self.assertNotIn("hab", levels)
                staffing = _block(self.values, f"sr_site_staffing_{k}")
                self.assertIn("sr_colonies_contested_enabled = yes", staffing)
                self.assertIn(f"sr_site_crews_{k} < sr_site_crew_needed_{k}", staffing)
                # Artificial Intelligence halves the crew; it no longer waives it (colony people design § 4.2).
                self.assertNotIn("artificial_intelligence", staffing)
                self.assertIn(f"value = sr_site_crews_{k}\n\t\tadd = 1\n\t\tdivide = sr_site_levels_{k}", staffing)
                for slot in ("a", "b"):
                    mult = _block(self.values, f"sr_site_mult_{slot}_{k}")
                    self.assertIn(f"value = sr_site_lvl_{slot}_value_{k}", mult)
                    self.assertIn(f"multiply = sr_site_staffing_{k}", mult)

    def test_the_mirror_marks_each_specialization_from_its_level(self):
        # The record the entry's declaration reads (<modifier>_held) is marked
        # while the level is at least 1, cleared otherwise; the declaration's
        # value is the multiplier (test_sr_solar_scaling_modifiers).
        for site in gss.SITES:
            k = site.key
            body = gss.MIRROR_ON.body_in(self.effects, k)
            for slot, modifier in zip(("a", "b"), gss.spec_modifiers(site)):
                with self.subTest(site=k, slot=slot):
                    self.assertRegex(body, rf"if = \{{\s*limit = \{{ sr_site_lvl_{slot}_value_{k} >= 1 \}}\s*"
                                           rf"sr_site_mark_held = \{{ VAR = {modifier}_held \}}\s*\}}\s*else = \{{\s*"
                                           rf"sr_site_clear_held = \{{ VAR = {modifier}_held \}}\s*\}}")

    def test_no_multiplier_record_is_left(self):
        # The <modifier>_mult record only spared a re-add whose multiplier had
        # not changed; a declaration has none to spare (1.15 scaling modifiers, #1404).
        for text in (self.shared, self.effects, _strip(_raw("common", "scripted_effects", "space_race_effects.txt"))):
            self.assertNotIn("_mult value", text)
            self.assertNotIn("$MODIFIER$_mult", text)
        for name in ("sr_site_show_modifier_at", "sr_site_hide_modifier_at", "sr_site_show_modifier",
                     "sr_site_hide_modifier", "sr_mod_seen_self_check", "sr_sites_sync_entry_specs"):
            with self.subTest(name=name):
                self.assertNotRegex(self.shared + self.effects + self.modules, rf"(?m)^{name} = \{{")

    def test_release_clears_the_modules_and_the_unmirror_the_queue(self):
        for site in gss.SITES:
            k = site.key
            release = gss.RELEASE.body_in(self.effects, k)
            unmirror = gss.UNMIRROR.body_in(self.effects, k)
            with self.subTest(site=k):
                for var in gss.module_vars(site):
                    self.assertIn(f"remove_global_variable = {var}", release)
                self.assertIn(f"sr_mq_drop_site = {{ INDEX = {site.index} }}", unmirror)

    def test_the_caps_count_queue_and_shipments(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                for slot in ("a", "b"):
                    can = _block(self.triggers, f"sr_mod_can_queue_{slot}_{k}")
                    self.assertIn(f"global_var:sr_site_holder_{k} ?= this", can)
                    self.assertIn(f"has_global_variable = sr_site_spec_{k}", can)
                    self.assertIn(f"sr_mod_spec_used_{k} < sr_mod_spec_budget", can)
                # No slots (colony people design § 4.1): a generic module needs only the
                # world and a queue place; a Habitat's price must fit in the stock (§ 4.3).
                for t in gss.generic_types(site):
                    can = _block(self.triggers, f"sr_mod_can_queue_{t}_{k}")
                    self.assertIn(f"global_var:sr_site_holder_{k} ?= this", can)
                    self.assertIn("sr_mq_has_room = yes", can)
                    self.assertNotIn("slots", can)
                # no Spaceport on a lunar world: no queue, shipment or level of one
                no_port = site.key in gss.NO_SPACEPORT
                self.assertEqual(f"sr_mod_can_queue_port_{k} =" in self.triggers, not no_port)
                self.assertEqual(f"sr_mq_port_{k}" in self.effects, not no_port)
                self.assertEqual(f"sr_site_ship_port_{k}" in self.effects + self.values, not no_port)
                if no_port:
                    self.assertIn(f"sr_site_port_value_{k} = {{ value = 0 }}", self.values)
                for name, types in (("spec_used", ("a", "b")), ("hab_used", ("hab",))):
                    used = _block(self.values, f"sr_mod_{name}_{k}")
                    for t in types:
                        self.assertIn(f"add = var:sr_mq_{t}_{k}", used)
                        self.assertIn(f"add = global_var:sr_site_ship_{t}_{k}", used)
        self.assertIn(f"sr_mod_spec_budget = {{ value = {gss.SPEC_BUDGET} }}", self.values)

    def test_a_landing_installs_within_its_cap_and_syncs(self):
        for site in gss.SITES:
            k = site.key
            body = gss.INSTALL.body_in(self.effects, k)
            with self.subTest(site=k):
                self.assertIn(f"has_global_variable = sr_colony_{k}", body)
                for t in ("a", "b"):
                    self.assertIn(f"local_var:sr_ms_type_now = {gss.MODULE_CODES[t]} sr_site_spec_built_{k} < "
                                  "sr_mod_spec_budget", body)
                # Every other module has no cap but Terraforming's (colony people design § 4.1).
                for t in gss.generic_types(site):
                    self.assertIn(f"local_var:sr_ms_type_now = {gss.MODULE_CODES[t]}", body)
                    self.assertNotIn("slots", body)
                self.assertIn(gss.sync_call(k), body)

    def test_fabrication_builds_the_queue_first_in_first_out(self):
        q = gss.QUEUE_SLOTS
        month = _block(self.modules, "sr_mod_month")
        loop = _block(month, "while")
        self.assertIn("has_variable = sr_mq_1_site", _block(loop, "limit"))
        self.assertIn("sr_mod_fab_head = yes", loop)
        self.assertLess(month.index("sr_mq_recount = yes"), month.index("while"))
        head = _block(self.effects, "sr_mod_fab_head")
        # The head leaves the queue before it is built, and is built only for a world THIS holds.
        self.assertLess(head.index(gss.mq_remove_lines(1, "")[0]), head.index("sr_mod_fab_build"))
        self.assertIn("\n".join(gss.mq_remove_lines(1, "\t")), head)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"local_var:sr_mq_head_site = {site.index} global_var:sr_site_holder_{site.key} ?= this",
                              head)
                # A lunar world's module takes no shipment slot (the owner, 2026-11-15).
                build = "sr_mod_fab_build_lunar" if site in gss.LUNAR else "sr_mod_fab_build"
                for t in gss.module_types(site):
                    # A Terraforming level for a world finished meanwhile is dropped unbuilt.
                    extra = f" sr_world_terra_open_{gss.world_of(site)} = yes" if t == "terra" else ""
                    self.assertIn(f"local_var:sr_mq_head_type = {gss.MODULE_CODES[t]}{extra} }} {build} = "
                                  f"{{ KEY = {site.key} TYPE = {t} CODE = {gss.MODULE_CODES[t]} INDEX = {site.index} }}",
                                  head)
        # A new entry takes the first free place; a removal moves every later entry up one.
        append = _block(self.effects, "sr_mq_append")
        self.assertEqual(re.findall(r"NOT = \{ has_variable = sr_mq_(\d+)_site \}", append),
                         [str(n) for n in range(1, q + 1)])
        for n in range(1, q + 1):
            remove = self._removal(n)
            with self.subTest(place=n):
                moves = re.findall(r"name = sr_mq_(\d+)_site value = var:sr_mq_(\d+)_site", remove)
                self.assertEqual(moves, [(str(m), str(m + 1)) for m in range(n, q)])
                self.assertIn(f"remove_variable = sr_mq_{q}_site", remove)
        queue = _block(self.modules, "sr_mod_queue")
        self.assertLess(queue.index("sr_mq_append = yes"), queue.index("sr_mq_count_add"))
        self.assertIn(f"sr_mq_has_room = {{ NOT = {{ has_variable = sr_mq_{q}_site }} }}", self.triggers)
        # The head's price, read before it leaves the queue (colony management design § 5).
        self.assertIn("sr_mod_fab_stock_value >= sr_mq_head_cost", _block(loop, "limit"))
        self.assertLess(head.index("name = sr_mq_head_cost_now value = sr_mq_head_cost"), head.index(gss.mq_remove_lines(1, "")[0]))
        build = _block(self.modules, "sr_mod_fab_build")
        for line in ("change_variable = { name = sr_fab_stock subtract = local_var:sr_mq_head_cost_now }",
                     "sr_ms_count_add = { VAR = sr_site_ship_$TYPE$_$KEY$ }", "sr_ms_store_new = yes"):
            self.assertIn(line, build)
        self.assertNotIn("sr_mq_$TYPE$_$KEY$", build)

    def test_the_counts_follow_the_queue(self):
        recount = _block(self.effects, "sr_mq_recount")
        for site in gss.SITES:
            for t in gss.module_types(site):
                self.assertIn(f"remove_variable = sr_mq_{t}_{site.key}", recount)
        for n in range(1, gss.QUEUE_SLOTS + 1):
            self.assertIn(f"value = var:sr_mq_{n}_site", recount)
        drop = _block(self.effects[self.effects.index("\nsr_mq_drop_site = {"):], "sr_mq_drop_site")
        # The world goes in a local, so the long walk is read once and not once a world.
        self.assertEqual(drop.split(), "set_local_variable = { name = sr_mq_drop_index value = $INDEX$ } sr_mq_drop_now = yes".split())
        now = _block(self.effects, "sr_mq_drop_now")
        self.assertNotIn("$", now)
        for n in range(1, gss.QUEUE_SLOTS + 1):
            self.assertEqual(now.count(f"has_variable = sr_mq_{n}_site var:sr_mq_{n}_site = local_var:sr_mq_drop_index }}"), 2)
        self.assertTrue(now.rstrip().endswith("sr_mq_recount = yes"))
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"sr_mq_drop_site = {{ INDEX = {site.index} }}", gss.UNMIRROR.body_in(self.effects, site.key))
                for t in ("a", "b", *gss.generic_types(site)):
                    self.assertIn("sr_mq_has_room = yes", _block(self.triggers, f"sr_mod_can_queue_{t}_{site.key}"))
        self.assertIn("sr_mq_recount = yes", _block(self.effects, "sr_mq_remove_from_scope"))
        rows = self.rows[self.rows.index("type te_sr_mq_rows = flowcontainer {"):]
        for n in range(1, gss.QUEUE_SLOTS + 1):
            self.assertIn(f"GetCustom('sr_mq_{n}_world_name')", rows)
            self.assertIn(f"GetCustom('sr_mq_{n}_module_name')", rows)

    def _removal(self, n):
        """What removing the queue's entry at place n runs (gss.mq_remove_lines), each
        sr_mq_pull it calls put in."""
        return "\n".join(gss.effect_body(self.effects, line.strip()) if line.strip().startswith("sr_mq_pull") else line
                         for line in gss.mq_remove_lines(n, "\t"))

    def _play(self, script, state):
        """Plays the generated queue script `script` (a call, or calls, of sr_mq_
        effects) on `state` (variable -> value): their variable writes and their
        calls of other sr_mq_ effects, in order. Every guard is taken to hold, so
        `state` must be a full queue."""
        local = {}
        step = re.compile(r"set_(local_)?variable = \{ name = (\w+) value = (local_)?var:(\w+) \}"
                          r"|(sr_mq_\w+ = (?:yes|\{[^{}]*\}))")
        for m in step.finditer(script):
            if m.group(5):
                self._play(gss.effect_body(self.effects, m.group(5)), state)
            else:
                (local if m.group(1) else state)[m.group(2)] = (local if m.group(3) else state)[m.group(4)]

    def test_a_queue_line_moves_up_a_place_or_to_the_top(self):
        q = gss.QUEUE_SLOTS
        full = {}
        for n in range(1, q + 1):
            full[f"sr_mq_{n}_site"], full[f"sr_mq_{n}_type"] = 100 + n, 200 + n
        for n in range(2, q + 1):
            with self.subTest(place=n):
                swap = gss.effect_body(self.effects, gss.mq_swap_call(n))
                self.assertIn(f"has_variable = sr_mq_{n - 1}_site has_variable = sr_mq_{n}_site", _block(swap, "limit"))
                state = dict(full)
                self._play(gss.mq_swap_call(n), state)
                order = list(range(1, q + 1))
                order[n - 2], order[n - 1] = n, n - 1
                self.assertEqual(state, {**{f"sr_mq_{p}_site": 100 + m for p, m in enumerate(order, 1)},
                                         **{f"sr_mq_{p}_type": 200 + m for p, m in enumerate(order, 1)}})
                state = dict(full)
                self._play(gss.mq_to_top_calls(n), state)
                order = [n, *range(1, n), *range(n + 1, q + 1)]
                self.assertEqual(state, {**{f"sr_mq_{p}_site": 100 + m for p, m in enumerate(order, 1)},
                                         **{f"sr_mq_{p}_type": 200 + m for p, m in enumerate(order, 1)}})
        # The scripted GUI's op is the place, or the place + QUEUE_TOP_OP to the top; place 1 has no move.
        self.assertGreaterEqual(gss.QUEUE_TOP_OP, q)
        dispatch = _block(self.effects, "sr_mq_move_up_from_scope")
        moves = re.findall(r"scope:op = (\d+) \}\s*((?:sr_mq_swap = \{[^{}]*\}\s*)+)", dispatch)
        self.assertEqual([(op, calls.strip()) for op, calls in moves],
                         [(str(n), gss.mq_swap_call(n)) for n in range(2, q + 1)]
                         + [(str(n + gss.QUEUE_TOP_OP), gss.mq_to_top_calls(n)) for n in range(2, q + 1)])
        self.assertNotIn("sr_mq_recount", dispatch)
        movable = _block(self.triggers, "sr_mq_scope_place_movable")
        self.assertEqual(re.findall(r"scope:op = (\d+) has_variable = sr_mq_(\d+)_site", movable),
                         [(str(n), str(n)) for n in range(2, q + 1)]
                         + [(str(n + gss.QUEUE_TOP_OP), str(n)) for n in range(2, q + 1)])
        sgui = _block(_strip(_raw("common", "scripted_guis", "sr_colony_sguis.txt")), "sr_colony_module_queue_up_sgui")
        self.assertIn("sr_mq_scope_place_movable = yes", _block(sgui, "is_valid"))
        self.assertIn("sr_mq_move_up_from_scope = yes", _block(sgui, "effect"))
        self.assertIn("always = no", _block(sgui, "ai_is_valid"))
        # Every line from place 2 carries the button: click moves up, alt-click to the top.
        rows = self.rows[self.rows.index("type te_sr_mq_rows = flowcontainer {"):]
        for n in range(1, q + 1):
            with self.subTest(row=n):
                row = rows[rows.index(f"sr_disp_mq_{n}'"):]
                button = row[row.index('blockoverride "mq_up_button" {'):row.index('blockoverride "mq_remove_button" {')]
                if n == 1:
                    self.assertEqual(button.split()[3:], ["visible", "=", "no", "}"])
                    continue
                for prop, op in (("enabled", n), ("ondefault", n), ("onalt", n + gss.QUEUE_TOP_OP), ("tooltip", n)):
                    expr = re.search(rf'\b{prop} = "([^"]*)"', button).group(1)
                    self.assertIn("GetScriptedGui('sr_colony_module_queue_up_sgui')", expr, prop)
                    self.assertIn(f"MakeScopeValue( '(CFixedPoint){op}' )", expr, prop)
                self.assertLess(button.index("click_modifiers = {"), button.index("ondefault"))

    def test_the_ai_never_queues_a_placeholder(self):
        """Never Defences or a Spaceport; a Habitat only within the world's cap,
        never at the price past it (colony management design § 7.3; colony people
        design § 9)."""
        for site in gss.SITES:
            k = site.key
            body = gss.AI_PLAN.body_in(self.effects, k)
            with self.subTest(site=k):
                queued = re.findall(r"sr_mod_queue = \{ KEY = \w+ TYPE = (\w+) ", body)
                terra = {"terra"} if gss.terraformable(site) else set()
                # A facility a discovery here doubles, the always useful ones (2026-11-25).
                boons = {t for t in gss.site_boons(site) if t in gss.AI_BOON_ALWAYS}
                # The Off-World Resort since #1948, once the Resort Colony room is full.
                self.assertEqual(set(queued), {"hab", "a", "b", "admin", "mine", "resort", "bunker", "yard", "lab"}
                                 | terra | boons)
                self.assertEqual(body.count(f"sr_mod_hab_used_{k} < sr_site_hab_cap_{k}"), 1)
                # A Mining Complex once the base room is full, queued levels counted (#1952). Built levels never
                # pass the room by building, since both of the base's build gates stop at it, so a rule on built
                # levels never fired.
                mine = re.search(r"else_if = \{\s*limit = \{([^}]*)\}\s*sr_mod_queue = \{ KEY = \w+ TYPE = mine ",
                                 body)
                self.assertIsNotNone(mine)
                self.assertIn("sr_ebase_queued_levels >= sr_ebase_room_total", mine.group(1))
                self.assertNotIn("sr_ebase_levels", mine.group(1))
        review = _block(self.modules, "sr_mod_ai_review")
        self.assertIn("is_ai = yes", review)
        self.assertIn("days = 360", review)

    def test_shipments_move_before_the_worlds_step_under_simple_and_full(self):
        monthly = _block(self.shared, "sr_sites_global_monthly")
        self.assertLess(monthly.index("sr_ms_global_month = yes"), monthly.index("sr_sites_monthly = yes"))
        guarded = monthly[monthly.index("sr_cf_global_arrivals"):monthly.index("sr_sites_monthly = yes")]
        self.assertIn("sr_ms_global_month = yes", guarded)
        step = _block(self.modules, "sr_ms_global_month")
        self.assertLess(step.index("sr_ms_step_slot"), step.index("sr_ms_clear_counters = yes"))
        self.assertLess(step.index("sr_ms_clear_counters = yes"), step.index("sr_ms_count_slot"))
        for n in range(1, gss.SHIP_SLOTS + 1):
            self.assertIn(f"sr_ms_step_slot = {{ N = {n} }}", step)
            self.assertIn(f"sr_ms_count_slot = {{ N = {n} }}", step)
            self.assertIn(f"NOT = {{ has_variable = sr_ms_{n}_site }}", _block(self.modules, "sr_ms_store_new"))

    def test_the_base_room(self):
        """The room the bases fill (design § 9). Where the levels work, the fill, the
        mix and the refresh's figures are gen_ebase.py's (ground types design § 8),
        and test_ebase_assignment.py holds them."""
        # The near-Earth room needs Asteroid Mining; the base itself comes a technology
        # earlier (lunar colonization design § 6).
        self.assertEqual(gss.NEAR_EARTH_TECH, "asteroid_mining")
        room = _block(self.values, "sr_ebase_room_total")
        self.assertIn("value = 0", room)
        self.assertIn(f"if = {{ limit = {{ has_technology_researched = {gss.NEAR_EARTH_TECH} }} "
                      f"add = {gss.NEAR_EARTH_ROOM} }}", room)
        # Each world's room counts while it serves its holder (gss.site_serves:
        # held, not blockaded, not occupied; slice 6): the table's, and 50 a
        # staffed Mining Complex level (colony management design § 7).
        self.assertEqual(sum(s.ebase_room for s in gss.SITES), 4325 + 575)
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertIn(f"{gss.site_serves(site)} }} add = sr_site_ebase_room_{k} }}", room)
                world = _block(self.values, f"sr_site_ebase_room_{k}")
                self.assertIn(f"value = {site.ebase_room}", world)
                # ... doubled where a discovery there boosts the Mining Complex (2026-11-25).
                self.assertIn(f"add = {{ value = {gss.eff_value(site, 'mine')} multiply = sr_mod_mine_room floor = yes }}",
                              world)
        # The order by grade, best first, the near-Earth room first among grade 0.
        grades = [0 if t is None else t.ebase_grade for t in gss.ebase_tiers()]
        self.assertEqual(len(grades), len(gss.SITES) + 1)
        self.assertEqual(grades, sorted(grades, reverse=True))
        self.assertIsNone(gss.ebase_tiers()[grades.index(0)])

    def test_the_refresh_averages_over_every_level(self):
        refresh = _block(self.modules, "sr_ebase_refresh")
        self.assertLess(refresh.index("remove_modifier = sr_ebase_room_bonus"), refresh.index("add_modifier"))
        self.assertLess(refresh.index("remove_modifier = sr_ebase_room_penalty"), refresh.index("add_modifier"))
        self.assertLess(refresh.index("sr_eb_compute_mix = yes"), refresh.index("add_modifier"))
        self.assertIn("sr_colonies_contested_enabled = yes", refresh)
        modifiers = _strip(_raw("common", "static_modifiers", "space_race_modifiers.txt"))
        self.assertIn("building_space_mine_throughput_add = 0.01", _block(modifiers, "sr_ebase_room_bonus"))
        self.assertIn("building_space_mine_throughput_add = -0.01", _block(modifiers, "sr_ebase_room_penalty"))
        # The owner's example: room for 10, 20 levels built, -75% past the room (owner,
        # 2026-10-31; -50% before), -37.5% in all.
        self.assertEqual(gss.OVERFLOW_GRADE, -75)
        self.assertEqual(10 * 0 + 10 * gss.OVERFLOW_GRADE, -37.5 * 20)

    def test_the_build_gates_hold_the_ai_and_private_investors_to_the_room(self):
        buildings = _strip(_raw("common", "buildings", "extra_buildings.txt"))
        mine = _block(buildings, "REPLACE_OR_CREATE:building_space_mine")
        self.assertIn("owner ?= { sr_ebase_may_build_government = yes }", _block(mine, "can_build_government"))
        self.assertIn("owner ?= { sr_ebase_may_build_private = yes }", _block(mine, "can_build_private"))
        gates = _strip(_raw(*gss.TRIGGERS_OUT.parts))  # gss.render_room_gates (#1951)
        self.assertIn("is_ai = no", _block(gates, "sr_ebase_may_build_government"))
        self.assertNotIn("is_ai", _block(gates, "sr_ebase_may_build_private"))
        room = _block(gates, "sr_ebase_has_room")
        self.assertIn("NOT = { sr_colonies_contested_enabled = yes }", room)
        self.assertIn("sr_ebase_queued_levels < sr_ebase_room_total", room)

    def test_the_fabrication_group_is_on_the_space_program(self):
        buildings = _strip(_raw("common", "buildings", "extra_buildings.txt"))
        program = _block(buildings, "REPLACE_OR_CREATE:building_space_program")
        self.assertIn("pmg_space_program_module_fabrication", program)
        group = _strip(_raw("common", "production_method_groups", "sr_colony_module_pmgs.txt"))
        self.assertIn("ai_selection = most_productive", group)
        pms = _strip(_raw("common", "production_methods", "sr_colony_module_pms.txt"))
        points = {}
        for method in re.findall(r"(?m)^(pm_sr_fabrication_\w+) = \{", pms):
            m = re.search(r"country_sr_module_fabrication_add = (\d+)", _block(pms, method))
            if m:
                points[method] = int(m.group(1))
        self.assertEqual(points, {"pm_sr_fabrication_orbital_assembly": 5, "pm_sr_fabrication_lunar_foundries": 12,
                                  "pm_sr_fabrication_fusion_shipyards": 25})
        self.assertNotIn("building_employment_", pms)
        self.assertIn("script_only = yes", _block(_raw("common", "modifier_type_definitions",
                                                       "space_race_modifier_types.txt"),
                                                  "country_sr_module_fabrication_add"))

    def test_von_neumann_machines_doubles_fabrication_from_every_source(self):
        """Von Neumann Machines carries +100% fabrication (the owner, 2026-11-26),
        and the rate multiplies its whole total, the Orbital Yards' points
        included, so every reader of sr_mod_fab_rate takes the bonus."""
        techs = _strip(_raw("common", "technology", "technologies", "era_13.txt"))
        self.assertIn("country_sr_module_fabrication_mult = 1", _block(techs, "von_neumann_machines"))
        values = _strip(_raw("common", "script_values", "sr_colony_module_values.txt"))
        rate = _block(values, "sr_mod_fab_rate")
        self.assertRegex(rate, r"value = sr_mod_fab_rate_method\s+add = \{ value = sr_mod_units_yard "
                               r"multiply = sr_mod_yard_points \}\s+multiply = sr_mod_fab_rate_factor")
        factor = _block(values, "sr_mod_fab_rate_factor")
        self.assertIn("value = 1", factor)
        self.assertIn("add = modifier:country_sr_module_fabrication_mult", factor)
        types = _raw("common", "modifier_type_definitions", "space_race_modifier_types.txt")
        mult = _block(types, "country_sr_module_fabrication_mult")
        self.assertIn("percent = yes", mult)
        self.assertIn("script_only = yes", mult)
        # The panel's hover shows the bonus.
        loc = _raw("localization", "english", "te_journal_entries_l_english.yml")
        hover = re.search(r"(?m)^ je_space_race_widget_fab_tt:0 (.*)$", loc).group(1)
        self.assertIn("sr_disp_fab_mult_pct", hover)
        self.assertIn("$von_neumann_machines$", hover)

    # ---- The module stock, Moon modules and the price past a world's slots (the owner, 2026-11-15) ----

    def test_the_stock_holds_a_base_a_year_of_fabrication_and_storage(self):
        values = _strip(_raw("common", "script_values", "sr_colony_module_values.txt"))
        self.assertIn("sr_mod_fab_stock_base = { value = 500 }", values)
        self.assertIn("sr_mod_fab_stock_months = { value = 12 }", values)
        cap = _block(values, "sr_mod_fab_stock_cap")
        for line in ("value = sr_mod_fab_stock_base", "add = sr_mod_fab_stock_year", "add = sr_mod_fab_storage"):
            self.assertIn(line, cap)
        year = _block(values, "sr_mod_fab_stock_year")
        self.assertIn("value = sr_mod_fab_rate", year)
        self.assertIn("multiply = sr_mod_fab_stock_months", year)
        self.assertIn("modifier:country_sr_module_storage_add", _block(values, "sr_mod_fab_storage"))
        # The month fills to the cap, or to the queue's first module's price where
        # that is more, so a module queued under a higher cap is still built.
        fill = _block(values, "sr_mod_fab_stock_fill_cap")
        self.assertIn("value = sr_mod_fab_stock_cap", fill)
        self.assertRegex(fill, r"limit = \{ has_variable = sr_mq_1_site \}\s*min = sr_mq_head_cost")
        # Points go in only below it, so a stock above a cap that fell is kept, not cut.
        month = _block(self.modules, "sr_mod_month")
        add = month[:month.index("set_local_variable = { name = sr_fab_built")]
        self.assertIn("sr_mod_fab_stock_value < sr_mod_fab_stock_fill_cap", add)
        self.assertIn("max = sr_mod_fab_stock_fill_cap", add)

    def test_the_storage_group_is_on_the_space_program(self):
        buildings = _strip(_raw("common", "buildings", "extra_buildings.txt"))
        self.assertIn("pmg_space_program_module_storage", _block(buildings, "REPLACE_OR_CREATE:building_space_program"))
        group = _block(_strip(_raw("common", "production_method_groups", "sr_colony_module_pmgs.txt")),
                       "pmg_space_program_module_storage")
        methods = ("pm_sr_storage_none", "pm_sr_storage_component_depot", "pm_sr_storage_orbital_depot")
        self.assertEqual(re.findall(r"pm_sr_storage_\w+", group), list(methods))
        pms = _strip(_raw("common", "production_methods", "sr_colony_module_pms.txt"))
        storage = {}
        for method in methods:
            body = _block(pms, method)
            m = re.search(r"country_modifiers = \{\s*workforce_scaled = \{\s*country_sr_module_storage_add = (\d+)", body)
            storage[method] = int(m.group(1)) if m else 0
        self.assertEqual(storage, {"pm_sr_storage_none": 0, "pm_sr_storage_component_depot": 1000,
                                   "pm_sr_storage_orbital_depot": 3000})
        self.assertIn("cislunar_infrastructure", _block(pms, "pm_sr_storage_component_depot"))
        self.assertIn("space_colonization", _block(pms, "pm_sr_storage_orbital_depot"))
        types = _raw("common", "modifier_type_definitions", "space_race_modifier_types.txt")
        self.assertIn("script_only = yes", _block(types, "country_sr_module_storage_add"))
        # The self-check reads both methods, and the month runs it.
        triggers = _strip(_raw("common", "scripted_triggers", "sr_colony_module_triggers.txt"))
        runs = _block(triggers, "sr_mod_storage_runs")
        for method in methods[1:]:
            self.assertIn(f"has_active_production_method = {method}", runs)
        self.assertIn("occupancy >= 0.5", runs)
        self.assertIn("sr_mod_storage_self_check = yes", _block(self.modules, "sr_mod_month"))

    # ---- The methods' goods (the owner, 2026-11-20) ----

    FABRICATION = ("pm_sr_fabrication_orbital_assembly", "pm_sr_fabrication_lunar_foundries",
                   "pm_sr_fabrication_fusion_shipyards")
    STORAGE = ("pm_sr_storage_component_depot", "pm_sr_storage_orbital_depot")

    @staticmethod
    def _tech_era(tech):
        for path in glob.glob(os.path.join(REPO, "common", "technology", "technologies", "era_*.txt")):
            with open(path, encoding="utf-8-sig") as f:
                if re.search(rf"(?m)^{tech} = \{{", f.read()):
                    return int(re.search(r"era_(\d+)\.txt$", path).group(1))
        raise AssertionError(f"no era file defines {tech}")

    @staticmethod
    def _bill(body, prices):
        """A method's weekly bill at full staff and base prices."""
        return sum(float(qty) * prices[good] for good, qty in re.findall(r"goods_input_(\w+)_add = ([\d.]+)", body))

    def test_no_method_takes_advanced_materials_before_the_fabricator(self):
        """Orbital Assembly and Component Depot (Cislunar Infrastructure, era 10)
        once took Advanced Materials, whose fabricator comes in era 11."""
        industry = _strip(_raw("common", "buildings", "01_zz_te_industry.txt"))
        fabricator = _block(industry, "building_advanced_material_fabricator")
        unlock = re.search(r"unlocking_technologies = \{\s*(\w+)", fabricator).group(1)
        fabricator_era = self._tech_era(unlock)
        pms = _strip(_raw("common", "production_methods", "sr_colony_module_pms.txt"))
        for method in self.FABRICATION + self.STORAGE:
            body = _block(pms, method)
            era = self._tech_era(re.search(r"unlocking_technologies = \{\s*(\w+)", body).group(1))
            with self.subTest(method=method, era=era):
                if era < fabricator_era:
                    self.assertNotIn("goods_input_advanced_materials_add", body)
        for method in ("pm_sr_fabrication_orbital_assembly", "pm_sr_storage_component_depot"):
            self.assertLess(self._tech_era(re.search(r"unlocking_technologies = \{\s*(\w+)",
                                                     _block(pms, method)).group(1)), fabricator_era)

    def test_each_later_method_costs_more_a_week_and_a_little_less_a_point(self):
        """At base prices each later method's bill is higher and its cost a point
        (of fabrication a month, or of storage) 5% to 15% lower than the one before:
        the owner's 2026-11-20 rule, about 10%. Until then Fusion Shipyards cost a
        quarter of Orbital Assembly a point, and the Orbital Depot more than the
        Component Depot."""
        import pm_costs

        prices = pm_costs.load_goods()
        pms = _strip(_raw("common", "production_methods", "sr_colony_module_pms.txt"))
        for methods, field in ((self.FABRICATION, "country_sr_module_fabrication_add"),
                               (self.STORAGE, "country_sr_module_storage_add")):
            rows = []
            for method in methods:
                body = _block(pms, method)
                units = float(re.search(rf"{field} = ([\d.]+)", body).group(1))
                rows.append((method, self._bill(body, prices), units))
            for (low, low_bill, low_units), (high, high_bill, high_units) in zip(rows, rows[1:]):
                with self.subTest(low=low, high=high):
                    self.assertGreater(high_bill, low_bill)
                    ratio = (high_bill / high_units) / (low_bill / low_units)
                    self.assertGreaterEqual(ratio, 0.85)
                    self.assertLessEqual(ratio, 0.95)

    def test_the_ai_takes_the_dearest_method_within_its_budget(self):
        """The two dearer methods run only while their bill fits in the AI's
        fabrication budget, half the mission's climbing share; the cheapest one
        the country has runs whatever the budget."""
        import pm_costs

        prices = pm_costs.load_goods()
        pms = _strip(_raw("common", "production_methods", "sr_colony_module_pms.txt"))
        values = _strip(_raw("common", "script_values", "sr_colony_module_values.txt"))
        for key in ("orbital_assembly", "lunar_foundries", "fusion_shipyards"):
            with self.subTest(method=key):
                base = float(re.search(r"value = ([\d.]+)", _block(values, f"sr_mod_fab_bill_base_{key}")).group(1))
                self.assertEqual(base, self._bill(_block(pms, f"pm_sr_fabrication_{key}"), prices))
                if key == "orbital_assembly":
                    continue
                room = _block(values, f"sr_mod_ai_fab_room_{key}")
                self.assertIn("value = sr_mod_ai_fab_budget", room)
                self.assertIn(f"value = sr_mod_fab_bill_base_{key}", room)
                self.assertIn("multiply = sr_mod_fab_bill_price_factor", room)
        factor = _block(values, "sr_mod_fab_bill_price_factor")
        self.assertIn("value = sr_ai_program_throughput_funded", factor)
        self.assertIn("add = sr_launch_capacity_price_up", factor)
        self.assertIn("value = fixed_income", _block(values, "sr_mod_ai_fab_budget"))
        share = float(re.search(r"value = ([\d.]+)", _block(values, "sr_mod_ai_fab_share")).group(1))
        budget = _strip(_raw("common", "script_values", "sr_ai_mission_budget_values.txt"))
        climb = float(re.search(r"(?m)^sr_ai_mission_share_up = ([\d.]+)", budget).group(1))
        self.assertAlmostEqual(share, climb / 2)
        # The ladder, dearest first; the budget gates only the two dearer methods.
        best = _block(self.modules, "sr_mod_activate_best_fabrication")
        branches = re.findall(r"limit = \{([^{}]*)\}\s*sr_mod_run_method = \{ PM = (\w+) \}", best)
        self.assertEqual([(" ".join(cond.split()), pm) for cond, pm in branches], [
            ("has_technology_researched = compact_fusion_reactors sr_mod_ai_fab_room_fusion_shipyards >= 0",
             "pm_sr_fabrication_fusion_shipyards"),
            ("has_technology_researched = space_colonization sr_mod_ai_fab_room_lunar_foundries >= 0",
             "pm_sr_fabrication_lunar_foundries"),
            ("has_technology_researched = cislunar_infrastructure", "pm_sr_fabrication_orbital_assembly"),
            ("has_technology_researched = space_colonization", "pm_sr_fabrication_lunar_foundries"),
            ("has_technology_researched = compact_fusion_reactors", "pm_sr_fabrication_fusion_shipyards"),
        ])
        # One chain, so only the first branch that holds runs.
        self.assertTrue(best.strip().startswith("if = {"))
        self.assertEqual(len(re.findall(r"\belse_if = \{", best)), 4)
        review = _block(self.modules, "sr_mod_ai_review")
        self.assertIn("sr_mod_activate_best_fabrication = yes", review)
        # Only while something is queued and the stock has room (the owner,
        # 2026-11-23): a module waiting for its window stays queued, and a full
        # stock would bill the method for points the month throws away.
        fabricate = review[:review.index("sr_mod_activate_best_fabrication = yes")]
        fabricate = fabricate[fabricate.rindex("limit = {"):]
        for term in ("sr_mq_any = yes", "sr_mod_fab_stock_value < sr_mod_fab_stock_fill_cap",
                     "in_default = no", "net_fixed_income > 0"):
            self.assertIn(term, fabricate)
        self.assertIn("sr_mod_run_method = { PM = pm_sr_fabrication_none }", review[review.index("sr_mod_activate_best_fabrication = yes"):])

    def test_a_lunar_module_takes_no_shipment_slot(self):
        lunar = sorted(s.index for s in gss.LUNAR)
        self.assertEqual(len(lunar), 6)
        head = _block(self.triggers, "sr_mq_head_ready")
        # The head can go: never while launches are barred, a lunar world's with no slot.
        self.assertEqual(head.strip(), "NOT = { sr_launches_barred = yes } " + gss.ready_test("var:sr_mq_1_site"))
        lunar_part = gss.lunar_open_test("var:sr_mq_1_site")
        self.assertEqual(sorted(int(i) for i in re.findall(r"var:sr_mq_1_site \?= (\d+)", lunar_part)), lunar)
        self.assertLess(head.index(lunar_part), head.index("sr_ms_has_free_slot = yes"))
        # Only a world that can take the module now: a blockaded or occupied one
        # would lose it the month it is paid for (review of #1847), so it waits
        # in the queue (the owner, 2026-11-23).
        for site in gss.LUNAR:
            self.assertIn(f"AND = {{ var:sr_mq_1_site ?= {site.index} NOT = {{ has_global_variable = sr_site_blockaded_{site.key} }} "
                          f"NOT = {{ has_global_variable = sr_site_occupier_{site.key} }} }}", head)
        closed = _block(self.triggers, "sr_mq_head_lunar_closed")
        for site in gss.LUNAR:
            self.assertIn(f"AND = {{ var:sr_mq_1_site ?= {site.index} OR = {{ has_global_variable = sr_site_blockaded_{site.key} "
                          f"has_global_variable = sr_site_occupier_{site.key} }} }}", closed)
        triggers = _strip(_raw("common", "scripted_triggers", "sr_colony_module_triggers.txt"))
        self.assertNotIn("sr_mq_head_needs_no_slot", triggers)
        # The build loop takes only a head that can go; the test holds the slot.
        loop = _block(_block(self.modules, "sr_mod_month"), "while")
        self.assertIn("sr_mq_head_ready = yes", _block(loop, "limit"))
        self.assertNotIn("sr_ms_has_free_slot", _block(loop, "limit"))
        # Installed at once through the landing's install, unless launches are
        # barred; then into a slot like any other.
        build = _block(self.modules, "sr_mod_fab_build_lunar")
        go = build[:build.index("else = {")]
        # The same three tests as sr_mq_head_ready's lunar part, so the loop never reaches the slot branch.
        for term in ("NOT = { sr_launches_barred = yes }", "NOT = { has_global_variable = sr_site_blockaded_$KEY$ }",
                     "NOT = { has_global_variable = sr_site_occupier_$KEY$ }"):
            self.assertIn(term, _block(go, "limit"))
        self.assertIn("sr_mod_fab_install_now = { KEY = $KEY$ CODE = $CODE$ INDEX = $INDEX$ }", go)
        self.assertNotIn("sr_ms_store_new", go)
        now = _block(self.modules[self.modules.index("\nsr_mod_fab_install_now = {"):], "sr_mod_fab_install_now")
        self.assertIn("change_variable = { name = sr_fab_stock subtract = local_var:sr_mq_head_cost_now }", now)
        self.assertIn("set_local_variable = { name = sr_ms_type_now value = $CODE$ }", now)
        self.assertLess(now.index("name = sr_ms_installed value = 0"), now.index(gss.by_key_call("install", "$KEY$")))
        self.assertNotIn("sr_ms_store_new", now)
        self.assertIn("sr_mod_fab_build = { KEY = $KEY$ TYPE = $TYPE$ CODE = $CODE$ INDEX = $INDEX$ }",
                      build[build.index("else = {"):])
        # The install a landing runs: the world's own blockade and occupation lose it.
        for site in gss.LUNAR:
            install = gss.INSTALL.body_in(self.effects, site.key)
            self.assertIn(f"NOT = {{ has_global_variable = sr_site_blockaded_{site.key} }}", install)
            self.assertIn(gss.sync_call(site.key), install)

    def test_a_module_is_built_only_once_its_window_is_near(self):
        """The owner, 2026-11-23: a module waiting for a launch window stays in
        the queue, its points in the stock, instead of holding a shipment slot;
        it is built once its window is a month off (sr_mod_build_lead_months)."""
        values = _strip(_raw("common", "script_values", "sr_colony_module_values.txt"))
        self.assertRegex(values, r"(?m)^sr_mod_build_lead_months = \{ value = 1 \}")
        test = gss.ready_test("var:sr_mq_4_site")
        slot = test[test.index("AND = { sr_ms_has_free_slot = yes"):]
        for site in gss.SITES:
            with self.subTest(site=site.key):
                if site in gss.LUNAR:
                    # No slot, no window: the Moon is at Earth's location.
                    self.assertNotIn(f"var:sr_mq_4_site ?= {site.index} ", slot)
                    self.assertIsNone(site.body)
                elif site.body:
                    self.assertIn(f"AND = {{ var:sr_mq_4_site ?= {site.index} "
                                  f"sr_mod_wait_months_{site.key} <= sr_mod_build_lead_months }}", slot)
                else:
                    # Mercury has no window: only a slot.
                    self.assertIn(f"AND = {{ var:sr_mq_4_site ?= {site.index} }}", slot)
        self.assertEqual([s.key for s in gss.SITES if not s.body and s not in gss.LUNAR],
                         ["mercury", "caloris", "rachmaninoff"])
        # The wait the gate reads is the Next Module hover's: 0 while the window is
        # open or windows don't bind THIS, and a window's last month counts as missed.
        for site in (s for s in gss.SITES if s.body):
            self.assertIn(f"sr_mod_wait_months_{site.key} = {{ value = 0 if = {{ limit = {{ sr_launch_windows_apply = yes }} ",
                          self.values)
        # The head's wait, for the Next Module row (sr_mq_head_window_months).
        wait = _block(self.values, "sr_mq_head_wait_months")
        self.assertEqual(sorted(int(i) for i in re.findall(r"var:sr_mq_1_site \?= (\d+)", wait)),
                         sorted(s.index for s in gss.SITES if s.body))
        for site in (s for s in gss.SITES if s.body):
            self.assertIn(f"limit = {{ var:sr_mq_1_site ?= {site.index} }} value = sr_mod_wait_months_{site.key}", wait)
        window = _block(values, "sr_mq_head_window_months")
        self.assertRegex(window, r"value = sr_mq_head_wait_months\s*subtract = sr_mod_build_lead_months\s*min = 0")

    def test_the_first_module_that_can_go_goes_ahead_of_a_head_that_can_t(self):
        promote = _block(self.effects, "sr_mq_promote_ready")
        self.assertNotIn("sr_mq_promote_lunar", self.effects + self.modules)
        gate = _block(promote, "limit")
        for term in ("has_variable = sr_mq_1_site", "NOT = { sr_mq_head_ready = yes }",
                     "NOT = { sr_launches_barred = yes }"):
            self.assertIn(term, gate)
        # The first entry from place 2 on that can go now and that the stock can
        # pay for moves to the top (review of #1847: an unpaid one would hold a paid
        # head back), so a Mercury module never waits behind a Mars one.
        moves = [(test, n) for test, calls, n in re.findall(
            r"limit = \{ (OR = \{ .*?) \}\s*(sr_mq_swap = \{ N = (\d+) [^\n]*)", promote)
            if calls.strip() == gss.mq_to_top_calls(int(n))]
        self.assertEqual([int(n) for _, n in moves], list(range(2, gss.QUEUE_SLOTS + 1)))
        for test, n in moves:
            with self.subTest(place=n):
                self.assertEqual(test.strip(), gss.ready_test(f"var:sr_mq_{n}_site", f"var:sr_mq_{n}_type"))
                for site in gss.LUNAR:
                    self.assertIn(f"var:sr_mq_{n}_site ?= {site.index} NOT = {{ has_global_variable = sr_site_blockaded_{site.key} }} "
                                  f"NOT = {{ has_global_variable = sr_site_occupier_{site.key} }} "
                                  "sr_mod_fab_stock_value >= sr_module_points "
                                  f"OR = {{ NOT = {{ var:sr_mq_{n}_type ?= 3 }} "
                                  f"sr_mod_fab_stock_value >= sr_mod_hab_cost_{site.key} }}", test)
                for site in gss.SITES:
                    if site in gss.LUNAR:
                        continue
                    wait = f" sr_mod_wait_months_{site.key} <= sr_mod_build_lead_months" if site.body else ""
                    self.assertIn(f"AND = {{ var:sr_mq_{n}_site ?= {site.index}{wait} "
                                  "sr_mod_fab_stock_value >= sr_module_points "
                                  f"OR = {{ NOT = {{ var:sr_mq_{n}_type ?= 3 }} "
                                  f"sr_mod_fab_stock_value >= sr_mod_hab_cost_{site.key} }} }}", test)
        # The hover's Moon note reads the same entries behind the head.
        behind = _block(self.triggers, "sr_mq_lunar_behind")
        self.assertNotIn("var:sr_mq_1_site", behind)
        for n in range(2, gss.QUEUE_SLOTS + 1):
            self.assertIn(gss.lunar_open_test(f"var:sr_mq_{n}_site"), behind)
        # Before the first build and after each, through sr_mq_promote_next: while the
        # month's four aren't built and launches aren't barred.
        month = _block(self.modules, "sr_mod_month")
        self.assertLess(month.index("sr_mq_promote_next = yes"), month.index("while = {"))
        loop = _block(month, "while")
        self.assertLess(loop.index("sr_mod_fab_head = yes"), loop.index("sr_mq_promote_next = yes"))
        nxt = _block(self.modules, "sr_mq_promote_next")
        go = nxt[:nxt.index("else = {")]
        for term in ("local_var:sr_fab_built < sr_mod_fab_per_month", "NOT = { sr_launches_barred = yes }"):
            self.assertIn(term, _block(go, "limit"))
        self.assertIn("sr_mq_promote_ready = yes", go)
        self.assertIn("sr_mq_promote_yard = yes", nxt[nxt.index("else = {"):])

    def test_a_module_for_a_world_with_an_orbital_yard_is_built_there(self):
        """The owner, 2026-11-24: a module for a colony on a world where we have an
        Orbital Yard needs no delivery and comes on top of the month's four, for the
        same points. Since 2026-11-25 a giant planet's moons are one place for it."""
        mars = [s for s in gss.SITES if gss.world_of(s) == "mars"]
        self.assertEqual(len(mars), 5)
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                test = _block(self.triggers, f"sr_site_yard_builds_{k}")
                # The site is ours, neither blockaded nor occupied, and a yard stands
                # there or at a colony of ours in the same place that serves us.
                self.assertIn(gss.site_serves(site), test)
                self.assertIn(f"sr_site_yard_value_{k} >= 1", test)
                for mate in gss.yard_mates(site):
                    self.assertIn(f"AND = {{ {gss.site_serves(mate)} sr_site_yard_value_{mate.key} >= 1 }}", test)
                others = [s for s in gss.SITES if s is not site and s not in gss.yard_mates(site)]
                for other in others:
                    self.assertNotIn(f"sr_site_yard_value_{other.key} ", test)
        # Io's yard builds for Europa, and so does every other Jovian moon's.
        europa = _block(self.triggers, "sr_site_yard_builds_europa")
        for moon in ("io", "ganymede", "callisto", "himalia", "amalthea"):
            self.assertIn(f"sr_site_yard_value_{moon} >= 1", europa)
        self.assertNotIn("sr_site_yard_value_titan", europa)
        # A yard's place: its world, and every moon of a giant planet with the others.
        for site in gss.SITES:
            with self.subTest(place=site.key):
                mates = {t.key for t in gss.yard_mates(site)}
                if site.location in ("jupiter", "saturn", "uranus", "neptune"):
                    self.assertEqual(mates, {t.key for t in gss.SITES
                                             if t.location == site.location and t is not site})
                else:
                    # The Moon, Mars, and a place of its own for each asteroid, Venus,
                    # Mercury and each of the Kuiper Belt's.
                    self.assertEqual(mates, {t.key for t in gss.world_mates(site)})
                self.assertTrue(set(t.key for t in gss.world_mates(site)) <= mates)
        self.assertEqual(gss.yard_mates(gss.SITES[[s.key for s in gss.SITES].index("ceres")]), [])
        self.assertEqual(gss.yard_mates(gss.SITES[[s.key for s in gss.SITES].index("pluto")]), [])
        # Ready with no slot and no window, the yard's part first.
        ready = gss.ready_test("var:sr_mq_3_site", "var:sr_mq_3_type")
        yard = gss.yard_ready_test("var:sr_mq_3_site", "var:sr_mq_3_type")
        self.assertTrue(ready.startswith("OR = { " + yard))
        for site in gss.SITES:
            self.assertIn(f"AND = {{ var:sr_mq_3_site ?= {site.index} sr_site_yard_builds_{site.key} = yes "
                          "sr_mod_fab_stock_value >= sr_module_points", yard)
        self.assertNotIn("sr_ms_has_free_slot", yard)
        self.assertNotIn("sr_mod_wait_months", yard)
        head = _block(self.triggers, "sr_mq_head_yard_ready")
        self.assertEqual(head.strip(), gss.yard_ready_test("var:sr_mq_1_site"))
        self.assertNotIn("sr_launches_barred", head)
        # The loop builds a yard head while launches are barred and past the four,
        # and counts only the others.
        month = _block(self.modules, "sr_mod_month")
        loop = _block(month, "while")
        limit = _block(loop, "limit")
        gate = _block(limit, "OR")
        self.assertIn("sr_mq_head_yard_ready = yes", gate)
        earth = _block(gate, "AND")
        for term in ("local_var:sr_fab_built < sr_mod_fab_per_month", "NOT = { sr_launch_site_lost = yes }",
                     "sr_mq_head_ready = yes"):
            self.assertIn(term, earth)
            self.assertNotIn(term, gate.replace(earth, ""))
        self.assertIn("sr_mod_fab_stock_value >= sr_mq_head_cost", limit.replace(gate, ""))
        count = loop[:loop.index("sr_mod_fab_head = yes")]
        self.assertRegex(count, r"limit = \{ NOT = \{ sr_mq_head_yard_ready = yes \} \}\s*"
                                r"change_local_variable = \{ name = sr_fab_built add = 1 \}")
        # Past the four, or while launches are barred, a yard module further down goes
        # ahead of a head that isn't one, in queue order and only once the stock covers it.
        promote = _block(self.effects, "sr_mq_promote_yard")
        self.assertIn("NOT = { sr_mq_head_yard_ready = yes }", _block(promote, "limit"))
        moves = [(test, n) for test, calls, n in re.findall(
            r"limit = \{ (OR = \{ .*?) \}\s*(sr_mq_swap = \{ N = (\d+) [^\n]*)", promote)
            if calls.strip() == gss.mq_to_top_calls(int(n))]
        self.assertEqual([int(n) for _, n in moves], list(range(2, gss.QUEUE_SLOTS + 1)))
        for test, n in moves:
            self.assertEqual(test.strip(), gss.yard_ready_test(f"var:sr_mq_{n}_site", f"var:sr_mq_{n}_type"))
        # Built there: installed at once, no shipment slot, the same points.
        build = _block(self.modules, "sr_mod_fab_build")
        yard_branch = build[:build.index("else = {")]
        self.assertIn("limit = { sr_site_yard_builds_$KEY$ = yes }", yard_branch)
        self.assertIn("sr_mod_fab_install_now = { KEY = $KEY$ CODE = $CODE$ INDEX = $INDEX$ }", yard_branch)
        self.assertNotIn("sr_ms_store_new", yard_branch)
        self.assertIn("sr_ms_store_new = yes", build[build.index("else = {"):])
        # Its window never holds it.
        values = _strip(_raw("common", "script_values", "sr_colony_module_values.txt"))
        window = _block(values, "sr_mq_head_window_months")
        self.assertRegex(window, r"limit = \{ sr_mq_head_yard_ready = yes \}\s*value = 0")
        # The facility's hover says so.
        loc = _raw("localization", "english", "te_journal_entries_l_english.yml")

        def text(key):
            return re.search(rf'^ {key}:0 "(.*)"$', loc, re.M).group(1)

        self.assertIn("no shipment slot, launch window or launch", text("je_space_race_widget_mod_yard_tt_built"))
        self.assertIn("$je_space_race_widget_mod_yard_tt_built$", text("je_space_race_widget_mod_yard_tt"))
        self.assertIn("around Jupiter, Saturn, Uranus or Neptune on all of its planet's moons",
                      text("je_space_race_widget_mod_yard_tt"))

    def test_a_yard_s_hover_names_the_colonies_it_builds_for(self):
        """Each site's Orbital Yard cell names its place (the owner, 2026-11-25:
        "make this understandable in game from the module tooltips"): the giant
        planets' hovers name the planet whose moons it serves, and say the moons'
        Defenses and marines stay apart."""
        loc = _raw("localization", "english", "te_journal_entries_l_english.yml")

        def text(key):
            found = re.search(rf'^ {key}:0 "(.*)"$', loc, re.M)
            self.assertIsNotNone(found, key)
            return found.group(1)

        rows = _raw("gui", "journal_entry_widgets", "sr_sites_generated_rows.gui")
        self.assertNotIn('tooltip = "je_space_race_widget_mod_yard_tt"', rows)
        for site in gss.SITES:
            key = gss.yard_tooltip(site)
            with self.subTest(site=site.key):
                tip = text(key)
                self.assertTrue(tip.startswith("$je_space_race_widget_mod_yard_tt_head$"))
                self.assertIn("$je_space_race_widget_mod_yard_tt_built$", tip)
                if not gss.yard_mates(site):
                    self.assertEqual(key, "je_space_race_widget_mod_yard_tt_alone")
                if site.location in gss.YARD_SYSTEMS:
                    self.assertIn(f"on all of {gss.YARD_SYSTEMS[site.location]}'s moons", tip)
                    self.assertIn("$je_space_race_widget_mod_yard_tt_moons_apart$", tip)
        self.assertIn("Defenses and marines defend it alone", text("je_space_race_widget_mod_yard_tt_moons_apart"))
        self.assertIn("on Mars", text("je_space_race_widget_mod_yard_tt_mars"))
        self.assertIn("on the Moon", text("je_space_race_widget_mod_yard_tt_moon"))
        # The Defenses hover says the moons stay apart.
        self.assertIn("Each moon of Jupiter, Saturn, Uranus or Neptune is defended by its own alone",
                      text("je_space_race_widget_mod_def_tt"))
        # Every yard hover links Yard Reach, which lists each place's sites.
        for key in {gss.yard_tooltip(site) for site in gss.SITES} | {"je_space_race_widget_mod_yard_tt"}:
            self.assertIn("[concept_sr_yard_reach]", text(key), key)
        self.assertIn("[concept_sr_yard_reach]", text("je_space_race_widget_mod_def_tt"))
        concepts = _raw("localization", "english", "te_concepts_l_english.yml")
        reach = re.search(r'^ concept_sr_yard_reach_desc:0 "(.*)"$', concepts, re.M).group(1)
        lines = reach.split("\\n")
        heads = {"moon": "#bold The Moon:#! ", "mars": "#bold Mars:#! ",
                 **{loc: f"#bold {planet}'s moons:#! " for loc, planet in gss.YARD_SYSTEMS.items()}}
        # The solar expansion's sites and their worlds join the concept when it is switched on
        # (this fails then until they do), not before: a player can't see them.
        switch = _block(_strip(_raw("common", "scripted_triggers", "sr_site_triggers.txt")), gss.EXPANSION_ON)
        on = switch.split() == ["always", "=", "yes"]
        if on:
            heads.update({"mercury": "#bold Mercury:#! ", "venus": "#bold Venus:#! "})
        places = {gss.yard_place_of(s) for s in gss.SITES} & set(gss.YARD_PLACES)
        self.assertEqual(set(heads), places if on else places - {"mercury", "venus"})
        for place, head in heads.items():
            with self.subTest(place=place):
                line = next(x for x in lines if x.startswith(head))
                listed = re.findall(r"\$sr_site_name_(\w+)\$", line)
                self.assertEqual(listed, [t.key for t in gss.SITES if gss.yard_place_of(t) == place
                                          and (on or not gss.in_expansion(t))])
        self.assertIn(("every other" if on else "each") + " moon of Jupiter, Saturn, Uranus and Neptune is defended by "
                      "its own alone", reach)
        self.assertIn("concept_sr_yard_reach = {}", _raw("common", "game_concepts", "extra_concepts.txt"))

    def test_past_its_cap_a_habitat_needs_its_price_in_stock(self):
        """No top past the cap (the owner's call 7, colony people design § 4.3):
        the stock alone limits how far."""
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertNotIn(f"sr_site_slots_max_{k}", self.values)
                self.assertIn(f"sr_mod_next_hab_cost_{k} <= sr_mod_fab_stock_cap",
                              _block(self.triggers, f"sr_mod_can_queue_hab_{k}"))
                self.assertIn(f"AND = {{ scope:site = {site.index} sr_mod_next_hab_cost_{k} <= sr_mod_fab_stock_cap }}",
                              _block(self.triggers, "sr_mod_scope_hab_price_fits"))
        sgui = _strip(_raw("common", "scripted_guis", "sr_colony_sguis.txt"))
        self.assertRegex(sgui, r"text = sr_mod_req_hab_price_fits_tt\s*sr_mod_scope_hab_price_fits = yes")

    def test_the_hover_reads_each_waiting_shipment_s_window(self):
        gated = [s for s in gss.SITES if s.body]
        for site in gated:
            with self.subTest(site=site.key):
                # In a window's last month one still waiting leaves at the next window
                # (review of #1847): the gap since the last one less 2 stands in for it.
                self.assertIn(f"sr_mod_wait_months_{site.key} = {{ value = 0 if = {{ limit = {{ sr_launch_windows_apply = yes }} "
                              f"value = sr_window_months_to_next_{site.body} if = {{ limit = {{ te_history_month_index > "
                              f"sr_window_next_optimum_{site.body} }} value = sr_window_previous_gap_{site.body} subtract = 2 }} }} }}",
                              self.values)
        for n in range(1, gss.SHIP_SLOTS + 1):
            body = _block(self.values, f"sr_ms_wait_months_{n}")
            with self.subTest(slot=n):
                self.assertIn(f"has_variable = sr_ms_{n}_site NOT = {{ has_variable = sr_ms_{n}_arrive }}", body)
                self.assertEqual(sorted(int(i) for i in re.findall(rf"var:sr_ms_{n}_site = (\d+)", body)),
                                 sorted(s.index for s in gated))
        # The Moon and Mercury are never gated: a module waiting for one leaves the next month.
        self.assertFalse(any(s.body for s in gss.LUNAR))

    def test_the_module_rows_follow_the_table(self):
        rows = self.rows[self.rows.index("type te_sr_colony_rows = flowcontainer {"):]
        rows = rows[:rows.index("\ttype ", 1)] if "\ttype " in rows[1:] else rows
        names = re.findall(r'text = "sr_site_name_(\w+)"', rows)
        self.assertEqual(names, [s.key for s in gss.panel_order()])
        for site in gss.SITES:
            with self.subTest(site=site.key):
                for t in ("a", "b", *gss.generic_types(site)):
                    self.assertIn(f"AddScope( 'site', MakeScopeValue( '(CFixedPoint){site.index}' ) )"
                                  f".AddScope( 'op', MakeScopeValue( '(CFixedPoint){gss.MODULE_CODES[t]}' ) )", rows)
                port = (f"AddScope( 'site', MakeScopeValue( '(CFixedPoint){site.index}' ) )"
                        f".AddScope( 'op', MakeScopeValue( '(CFixedPoint){gss.MODULE_CODES['port']}' ) )")
                self.assertEqual(port in rows, site.key not in gss.NO_SPACEPORT)

    def test_the_cession_value_counts_the_modules(self):
        value = _block(self.values, "sr_cede_ai_input_value")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"add = {{ value = sr_site_extra_levels_{site.key} multiply = {gss.MODULE_AI_VALUE} }}", value)


class FreeColoniesTest(unittest.TestCase):
    """Autonomy, free colonies, abandonment, the covert hooks and colony life
    (slice 5, 2026-10-26-solar-colonization-free-colonies-design.md)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(str(gss.EFFECTS_OUT)))
        cls.triggers = _strip(_raw(str(gss.TRIGGERS_OUT)))
        cls.values = _strip(_raw(str(gss.VALUES_OUT)))
        cls.display = _strip(_raw(str(gss.DISPLAY_OUT)))
        cls.shared = _strip(_raw("common", "scripted_effects", "sr_colony_autonomy_effects.txt"))
        cls.numbers = _strip(_raw("common", "script_values", "sr_colony_autonomy_values.txt"))
        cls.events = _strip(_raw("events", "space_race_events.txt"))
        cls.rows = _raw(str(gss.GUI_OUT))
        cls.custom_loc = _raw(str(gss.CUSTOM_LOC_OUT))

    def _number(self, name):
        return float(re.search(rf"(?m)^{name} = \{{ value = (-?[\d.]+) \}}", self.numbers).group(1))

    def test_every_world_has_its_slice_5_blocks(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                for family in (gss.SET_FREE, gss.REJOIN):
                    self.assertIn(f"sr_site_free_{k}", family.body_in(self.effects, site))
                    self.assertIn(family.call(site), _block(self.effects, f"sr_site_{family.do}_by_index"))
                # One effect each for every world (its autonomy step its own on the Moon and Mars).
                for call in (gss.free_or_release_call(k), gss.clear_ties_call(k), gss.free_step_call(site),
                             gss.aut_step_call(site)):
                    self.assertTrue(gss.effect_body(self.effects, call))
                for name in (f"sr_site_autonomy_value_{k}", f"sr_site_months_since_contact_{k}",
                             f"sr_site_aut_drift_{k}", f"sr_site_charter_factor_{k}", f"sr_site_suppliers_value_{k}",
                             f"sr_free_ties_value_{k}", f"sr_free_trade_share_{k}"):
                    self.assertRegex(self.values, rf"(?m)^{name} = \{{")
                self.assertRegex(self.triggers, rf"(?m)^sr_free_may_petition_{k} = \{{")
                for name in (f"sr_disp_site_aut_{k}", f"sr_disp_site_aut_drift_{k}", f"sr_disp_site_aut_status_{k}",
                             f"sr_disp_free_{k}", f"sr_disp_free_ties_{k}", f"sr_disp_free_supplied_{k}"):
                    self.assertRegex(self.display, rf"(?m)^{name} = \{{")

    def test_a_release_clears_the_whole_slice_5_record(self):
        for site in gss.SITES:
            release = gss.RELEASE.body_in(self.effects, site.key)
            with self.subTest(site=site.key):
                for var in gss.slice5_vars(site):
                    self.assertIn(f"remove_global_variable = {var}", release)
                self.assertIn(gss.clear_ties_call(site.key), release)

    def test_a_free_colony_keeps_its_people_and_modules(self):
        for site in gss.SITES:
            k = site.key
            free = gss.SET_FREE.body_in(self.effects, k)
            with self.subTest(site=k):
                self.assertIn(f"set_global_variable = {{ name = sr_site_free_{k} value = yes }}", free)
                self.assertIn(f"remove_global_variable = sr_site_holder_{k}", free)
                self.assertIn(gss.sync_call(k), free)
                for kept in [f"sr_site_pop_{k}", f"sr_colony_{k}", f"sr_site_spec_{k}", *gss.module_vars(site)]:
                    self.assertNotIn(f"remove_global_variable = {kept} ", free + " ")
                for gone in (f"sr_site_autonomy_{k}", f"sr_site_charter_{k}", f"sr_site_garrison_{k}"):
                    self.assertIn(f"remove_global_variable = {gone}", free)

    def test_the_monthly_step_spares_a_free_colony_and_grows_it_only_supplied(self):
        for site in gss.SITES:
            k = site.key
            monthly = gss.MONTHLY.body_in(self.effects, k)
            with self.subTest(site=k):
                # The adopt-or-release branch skips a free colony, which would be released after the grace.
                adopt = monthly[monthly.index("random_country"):]
                limit = monthly[:monthly.index("random_country")]
                self.assertIn(f"NOT = {{ has_global_variable = sr_site_free_{k} }}", limit[limit.rindex("else_if"):])
                self.assertIn(gss.by_key_call("release", k), adopt)
                # No heir: free or released, never straight to a release.
                self.assertIn(gss.free_or_release_call(k), monthly)
                # Growth needs a supplier at a free colony.
                growth = monthly[monthly.index(f"multiply = sr_site_growth_{k}") - 600:]
                self.assertIn(f"sr_site_suppliers_value_{k} >= 1", growth)
                self.assertIn(gss.free_step_call(site), monthly)
                self.assertIn(gss.aut_step_call(site), monthly)
                self.assertLess(monthly.index(gss.free_step_call(site)), monthly.index(f"sr_site_suppliers_value_{k} >= 1"))
                choice = gss.effect_body(self.effects, gss.free_or_release_call(k))
                self.assertIn("sr_colonies_contested_enabled = yes", choice)
                self.assertIn(f"sr_site_pop_value_{k} >= sr_free_colony_minimum", choice)

    def test_autonomy_breaks_at_100_and_asks_at_50_once_in_five_years(self):
        # 75 until 2026-10-31 (owner).
        self.assertEqual(self._number("sr_aut_ask_level"), 50)
        self.assertEqual(self._number("sr_aut_break_level"), 100)
        for site in gss.SITES:
            k = site.key
            step = gss.effect_body(self.effects, gss.aut_step_call(site))
            with self.subTest(site=k):
                self.assertIn(f"add = sr_site_aut_drift_{k}", step)
                self.assertIn("min = 0", step)
                self.assertIn("max = sr_aut_break_level", step)
                # At 100 it is held or declares (sr_site_declare frees it through
                # sr_aut_break_away; owner, 2026-11-25), before the demand at 50.
                self.assertLess(step.index(gss.declare_call(site)), step.index("sr_aut_ask ="))
                self.assertIn(f"name = sr_site_aut_asked_{k} value = yes days = 1825", step)
                # The drift is the pressure less settling (colony management design § 4.2).
                drift = _block(self.values, f"sr_site_aut_drift_{k}")
                self.assertIn(f"value = sr_site_aut_pressure_{k}", drift)
                self.assertIn(f"subtract = {{ value = sr_site_autonomy_value_{k} multiply = sr_aut_settle_rate }}", drift)
                pressure = _block(self.values, f"sr_site_aut_pressure_{k}")
                for term in ("sr_aut_home_pull", "sr_aut_per_10k_people", "sr_aut_per_transit_month",
                             "sr_aut_distance_cap", "sr_aut_no_contact", "sr_aut_at_war", "sr_aut_garrisoned",
                             "sr_aut_chartered"):
                    self.assertIn(term, pressure)
                self.assertIn(f"sr_transit_months_{gss.transit_body(site)}", pressure)

    def test_colony_politics_need_a_free_colonys_people(self):
        """Owner, 2026-11-12 (#1620): a world under sr_free_colony_minimum people
        builds no autonomy (its pressure is 0, so it only settles) and neither
        demands self-government nor breaks away, and the overview counts and
        lists only colonies that size as restless."""
        self.assertEqual(self._number("sr_free_colony_minimum"), 1000)
        count = _block(self.display, "sr_disp_aut_restless_count")
        listed = _block(self.effects, "sr_ov_list_restless")
        named = _block(self.custom_loc, "sr_ov_restless_site")
        for site in gss.SITES:
            k = site.key
            peopled = f"sr_site_peopled_{k} = yes"
            with self.subTest(site=k):
                self.assertEqual(_block(self.triggers, f"sr_site_peopled_{k}").strip(),
                                 f"sr_site_pop_value_{k} >= sr_free_colony_minimum")
                # the pressure's last line zeroes it under the minimum
                pressure = _block(self.values, f"sr_site_aut_pressure_{k}").strip().splitlines()
                self.assertEqual(pressure[-1].strip(), f"if = {{ limit = {{ NOT = {{ {peopled} }} }} value = 0 }}")
                # both thresholds test the people
                step = gss.effect_body(self.effects, gss.aut_step_call(site))
                brk = step[step.index("local_var:sr_aut_peak >= sr_aut_break_level"):step.index(f"sr_site_may_hold_{k}")]
                ask = step[step.index("else_if"):step.index("sr_aut_ask =")]
                self.assertIn("sr_aut_break_level", brk)
                self.assertIn(peopled, brk)
                self.assertIn("sr_aut_ask_level", ask)
                self.assertIn(peopled, ask)
                # the overview's count, list and name
                self.assertIn(f"sr_site_autonomy_value_{k} >= sr_aut_ask_level {peopled}", count)
                self.assertIn(f"sr_site_autonomy_value_{k} >= sr_aut_ask_level {peopled}", listed)
                self.assertIn(f"sr_site_autonomy_value_{k} >= sr_aut_ask_level {peopled}", named)
                # the drift hover's flag
                self.assertIn(f"if = {{ limit = {{ NOT = {{ {peopled} }} }} value = 1 }}",
                              _block(self.display, f"sr_disp_aut_unpeopled_{k}"))
        # No other reader of the two levels in the generated script skips the test.
        for text in (self.effects, self.values, self.display, self.custom_loc, self.triggers):
            for m in re.finditer(r"autonomy_value_(\w+) >= sr_aut_(?:ask|break)_level", text):
                # the same limit names the world's people, on that line or the next
                near = text[m.end():m.end() + 120].split("}")[0]
                self.assertIn(f"sr_site_peopled_{m.group(1)} = yes", near, text[m.start():m.end() + 120])
        # An autonomy gain needs the people too (incitement, sabotage, a destroyed colony's resentment).
        add = _block(self.shared, "sr_site_aut_add_at")
        self.assertIn("local_var:sr_aut_delta < 0", add)
        self.assertIn("sr_site_peopled_$KEY$ = yes", add)
        # Incite Colonial Autonomy starts only against a colony that size.
        ops = _strip(_raw("common", "diplomatic_actions", "covert_operations.txt"))
        incite = _block(ops, "covert_incite_autonomy_action")
        possible = _block(incite, "possible")
        self.assertIn("sr_life_has_colony = { MIN = sr_free_colony_minimum }", possible)
        # .93's free option needs it as well.
        free = _block(self.events, "space_race_events.93")
        free = free[free.index("name = space_race_events.93.b"):]
        self.assertIn("MIN = sr_free_colony_minimum", free[:free.index("custom_tooltip")])

    def test_autonomy_settles_at_a_hundred_times_its_pressure(self):
        """Settling (colony management design § 4.2): 1% of the autonomy a month,
        so a colony settles at 100 x the other terms' sum."""
        self.assertEqual(self._number("sr_aut_settle_rate"), 0.01)

    def test_the_charter_scales_the_specializations(self):
        self.assertEqual(self._number("sr_aut_charter_share"), 0.8)
        for site in gss.SITES:
            for slot in ("a", "b"):
                with self.subTest(site=site.key, slot=slot):
                    self.assertIn(f"multiply = sr_site_charter_factor_{site.key}",
                                  _block(self.values, f"sr_site_mult_{slot}_{site.key}"))

    def test_a_charter_can_be_revoked_at_a_cost(self):
        """Revoking a charter (owner, 2026-11-23): the colony's page asks first
        (space_race_events.113); the charter goes, every colony we hold gains
        sr_aut_revoke_spike, the colony itself is set to sr_aut_revoke_level, and
        its five-year demand cooldown starts again. The AI never revokes."""
        self.assertEqual(self._number("sr_aut_revoke_spike"), 10)
        self.assertEqual(self._number("sr_aut_revoke_level"), 99)
        self.assertLess(self._number("sr_aut_revoke_level"), self._number("sr_aut_break_level"))
        body = _block(self.shared, "sr_site_revoke_at")
        self.assertIn("global_var:sr_site_holder_$KEY$ ?= this", body)
        self.assertIn("has_global_variable = sr_site_charter_$KEY$", body)
        order = ["remove_global_variable = sr_site_charter_$KEY$",
                 "set_local_variable = { name = sr_aut_delta value = sr_aut_revoke_spike }",
                 "sr_site_aut_add_all = yes",
                 "value = sr_aut_revoke_level",
                 "subtract = sr_site_autonomy_value_$KEY$",
                 "sr_site_aut_add_at = { KEY = $KEY$ }",
                 "set_global_variable = { name = sr_site_aut_asked_$KEY$ value = yes days = 1825 }",
                 "sr_site_sync = { KEY = $KEY$ }"]
        at = [body.index(step) for step in order]
        self.assertEqual(at, sorted(at), "the spike must come before the colony is set to its level")
        # The same cooldown the demand sets.
        self.assertIn("set_global_variable = { name = sr_site_aut_asked_valles_marineris value = yes days = 1825 }",
                      gss.AUT_STEP.body_in(self.effects, "valles_marineris"))
        # The button: held, chartered, not occupied, no question open; never the AI.
        sgui = _block(_strip(_raw("common", "scripted_guis", "sr_colony_sguis.txt")), "sr_colony_revoke_sgui")
        self.assertIn("always = no", _block(sgui, "ai_is_valid"))
        valid = _block(sgui, "is_valid")
        for line in ("sr_cf_scope_site_held = yes", "sr_aut_scope_site_chartered = yes",
                     "sr_md_scope_not_occupied = yes", "NOT = { has_variable = sr_revoke_site }"):
            self.assertIn(line, valid)
        effect = _block(sgui, "effect")
        self.assertIn("sr_site_revoke_ask_from_scope = yes", effect)
        self.assertIn("trigger_event = { id = space_race_events.113 }", effect)
        self.assertIn("sr_site_clear_stale_var = { VAR = sr_revoke_site }",
                      _block(self.shared, "sr_site_events_clear_stale"))
        revoke = _block(self.events, "space_race_events.113")
        self.assertIn("sr_site_by_index = { DO = revoke }", revoke)
        chartered = _block(self.triggers, "sr_aut_scope_site_chartered")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"AND = {{ scope:site = {site.index} has_global_variable = sr_site_charter_{site.key} }}",
                              chartered)
                self.assertIn(f"sr_site_event_open = {{ VAR = sr_revoke_site INDEX = {site.index} }}",
                              _block(self.effects, "sr_site_revoke_ask_from_scope"))
        # Each colony's page shows the button only while chartered (status 1 or 3).
        self.assertEqual(self.rows.count('blockoverride "aut_revoke_button"'), len(gss.SITES))
        for site in gss.SITES:
            status = f"JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_site_aut_status_{site.key}')"
            with self.subTest(site=site.key):
                self.assertIn(f"visible = \"[Or( EqualTo_CFixedPoint( {status}, '(CFixedPoint)1' ), "
                              f"EqualTo_CFixedPoint( {status}, '(CFixedPoint)3' ) )]\"", self.rows)
        # The tooltips give the script's figures.
        misc = _raw("localization", "english", "te_miscellaneous_l_english.yml")
        spike = re.search(r'(?m)^ sr_revoke_spike_tt:0 "(.*)"$', misc).group(1)
        level = re.search(r'(?m)^ sr_revoke_autonomy_tt:0 "(.*)"$', misc).group(1)
        self.assertIn(f"#v {int(self._number('sr_aut_revoke_spike'))}#! autonomy", spike)
        self.assertIn(f"#v {int(self._number('sr_free_colony_minimum')):,}#! people", spike)
        self.assertIn(f"rises to #v {int(self._number('sr_aut_revoke_level'))}#!", level)

    def test_a_colony_pushed_to_the_break_level_breaks_away(self):
        """Design § 2: at 100 a colony breaks away whatever its status, unless under
        Full Colonies our marines hold it (owner, 2026-11-25; test_colony_hold.py).
        The month's settling takes 1% of the autonomy off before the check, so a
        colony an incitement, a sabotage or a revoked charter's spike pushed to 100
        would drift back under it: the check reads the higher of the autonomy before
        the drift and after (sr_aut_peak). A colony already held reads it after
        alone, since the hold set it at 100."""
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                step = gss.effect_body(self.effects, gss.aut_step_call(site))
                before = step.index(f"set_local_variable = {{ name = sr_aut_peak value = sr_site_autonomy_value_{k} }}")
                held = step.index(f"if = {{ limit = {{ has_global_variable = sr_site_resisting_{k} }} "
                                  "set_local_variable = { name = sr_aut_peak value = 0 } }")
                drift = step.index(f"add = sr_site_aut_drift_{k}")
                after = step.index(f"value = local_var:sr_aut_peak min = sr_site_autonomy_value_{k}")
                brk = step.index(gss.declare_call(site))
                self.assertLess(before, held)
                self.assertLess(held, drift)
                self.assertLess(drift, after)
                self.assertLess(after, brk)
                self.assertIn(f"limit = {{ local_var:sr_aut_peak >= sr_aut_break_level sr_site_peopled_{k} = yes }}",
                              step[after:brk])
                declare = gss.effect_body(self.effects, gss.declare_call(site))
                self.assertIn(f"sr_aut_break_away = {{ KEY = {k} INDEX = {site.index} }}", declare)

    def test_the_garrison_goes_home_with_a_cession(self):
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"remove_global_variable = sr_site_garrison_{site.key}",
                              gss.effect_body(self.effects, gss.transfer_call(site, "treaty")))

    def test_every_dispatched_helper_exists_and_names_its_key(self):
        # The fleets' console actions (slice 6) live with the fleets.
        fleets = _strip(_raw("common", "scripted_effects", "sr_fleet_effects.txt"))
        economy = _strip(_raw("common", "scripted_effects", "sr_colony_economy_effects.txt"))
        for action in gss.SITE_ACTIONS:
            with self.subTest(action=action):
                home = (fleets if action in ("debug_integrity", "debug_occupy")
                        else economy if action == "focus_step" else self.shared)
                body = _block(home, f"sr_site_{action}_at")
                self.assertIn("$KEY$", body)
        for dispatcher in ("sr_site_by_index", "sr_site_by_scope"):
            body = _block(self.effects, dispatcher)
            self.assertEqual(body.count("sr_site_$DO$_at = { KEY = "), len(gss.SITES))
        # Every DO a caller passes is one of them.
        used = set()
        for text in (self.events, self.shared, self.effects,
                     _strip(_raw("common", "scripted_guis", "sr_colony_sguis.txt")),
                     _strip(_raw("events", "te_debug_space_race_events.txt"))):
            used |= set(re.findall(r"sr_site_by_(?:index|scope) = \{ DO = (\w+) \}", text))
        self.assertTrue(used)
        self.assertLessEqual(used, set(gss.SITE_ACTIONS))

    def test_the_covert_operations_act_through_the_colony_s_own_figures(self):
        """Owner, 2026-12-04: an uncaught operation hides who runs it, not what it
        does. Incite Colonial Autonomy and Sabotage Colony are pressure terms read
        from the target's monthly totals (sr_cov_colony_pushes_refresh), so the
        drift, where it settles, the alerts and the AI count them, and the world's
        own step takes sabotage's people; nothing applies them directly."""
        refresh = _block(self.shared, "sr_cov_colony_pushes_refresh")
        for tag, add in (("iw_op_incite_autonomy", "sr_cov_push_agitation_add"),
                         ("iw_op_sabotage_colony", "sr_cov_push_sabotage_add")):
            with self.subTest(operation=tag):
                self.assertIn(f"has_tag = {tag}", refresh)
                self.assertIn(f"{add} = yes", refresh)
        for gate in ("covert_op_is_established = yes", "var:iw_funding_level >= 1", "te_covert_warfare_on = yes",
                     "sr_cov_sabotage_pick = yes", "set_local_variable = { name = sr_cov_mult value = covert_op_applied_effect_mult }"):
            self.assertIn(gate, refresh)
        # The priority upkeep is charged at until the next covert pulse, never the current one: a
        # raise just before the refresh and a drop after must not buy a month's effect.
        applied = _block(_strip(_raw("common", "script_values", "covert_warfare_script_values.txt")),
                         "covert_op_applied_effect_mult")
        self.assertIn("var:iw_priority_applied >= 3", applied)
        self.assertNotIn("covert_op_priority_at_least", applied)
        self.assertNotIn("var:iw_priority ", applied)
        # Last month's totals go first, on every country, so an operation that ended stops counting.
        self.assertLess(refresh.index("remove_variable = sr_cov_push_agitation"), refresh.index("every_in_list"))
        # Before the worlds' steps.
        month = _block(_strip(_raw("common", "scripted_effects", "sr_site_effects.txt")), "sr_sites_global_monthly")
        self.assertLess(month.index("sr_cov_colony_pushes_refresh = yes"), month.index("sr_sites_monthly = yes"))
        self.assertIn("max = 1", _block(self.shared, "sr_cov_push_sabotage_add"))
        # The old direct hooks are gone.
        for gone in ("sr_cov_incite_autonomy = {", "sr_cov_sabotage_colony = {"):
            self.assertNotIn(gone, self.effects)
        pick = _block(self.effects, "sr_cov_sabotage_pick")
        monthly = {site.key: gss.MONTHLY.body_in(self.effects, site) for site in gss.SITES}
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertIn(f"sr_site_pop_value_{k} > local_var:sr_cov_best", pick)
                self.assertIn(f"set_local_variable = {{ name = sr_site_idx value = {site.index} }}", pick)
                pressure = _block(self.values, f"sr_site_aut_pressure_{k}")
                self.assertIn("add = var:sr_cov_push_agitation", pressure)
                self.assertIn(f"var:sr_cov_push_sabotage_site ?= {site.index}", pressure)
                # inside the pressure's terms, before an unpeopled colony zeroes them
                self.assertLess(pressure.index("sr_cov_push_agitation"), pressure.index("value = 0"))
                body = monthly[k]
                self.assertIn(f"var:sr_cov_push_sabotage_site ?= {site.index}", body)
                self.assertIn(f"sr_site_sabotage_at = {{ KEY = {k} }}", body)
                # after growth, so the month's people are counted before they are lost
                self.assertLess(body.index(f"multiply = sr_site_growth_{k}"), body.index("sr_site_sabotage_at"))
                self.assertIn(f"var:sr_cov_push_sabotage_site ?= {site.index}",
                              _block(self.display, f"sr_disp_aut_sabotaged_{k}"))
        # The people go by the share, and only there: no autonomy in the helper.
        helper = _block(self.shared, "sr_site_sabotage_at")
        self.assertIn("subtract = var:sr_cov_push_sabotage_share", helper)
        self.assertNotIn("sr_site_aut_add_at", helper)

    def test_each_event_names_its_world_and_clears_it(self):
        names = {"sr_abandon_site": 93, "sr_aut_site": 94, "sr_life_site": (95, 96, 97), "sr_freed_site": 98,
                 "sr_petition_site": 99, "sr_revoke_site": 113}
        for var, ids in names.items():
            self.assertIn(f"{var}_name = {{", self.custom_loc)
            for n in (ids if isinstance(ids, tuple) else (ids,)):
                with self.subTest(event=n):
                    event = _block(self.events, f"space_race_events.{n}")
                    self.assertIn(f"trigger = {{ has_variable = {var} }}", event)
                    self.assertIn(f"sr_site_clear_event_var = {{ VAR = {var} }}", _block(event, "after"))

    def test_colony_life_stays_rare(self):
        # Owner, 2026-10-26: a few two-option events seen too often break
        # immersion. The first child once per nation; a strike or a breach
        # starts ten quiet years for both; chances in whole percents.
        month = _block(self.shared, "sr_life_month")
        first = month[:month.index("space_race_events.95")]
        self.assertIn("NOT = { has_variable = sr_life_first_child_done }", first)
        self.assertIn("set_variable = { name = sr_life_first_child_done value = yes }", first)
        for before, event in (("space_race_events.95", "space_race_events.96"),
                              ("space_race_events.96", "space_race_events.97")):
            roll = month[month.index(before):month.index(event)]
            with self.subTest(event=event):
                self.assertIn("NOT = { has_variable = sr_life_cooldown }", roll)
                self.assertIn("sr_life_start_cooldown = yes", roll)
        self.assertIn("name = sr_life_cooldown value = yes days = 3650",
                      _block(self.shared, "sr_life_start_cooldown"))
        self.assertEqual(self._number("sr_life_strike_chance"), 1)
        self.assertEqual(self._number("sr_life_breach_chance"), 1)
        self.assertIn("chance = 50", month[month.index("chance = sr_life_breach_chance"):])
        self.assertNotRegex(month, r"chance = \d+\.\d")

    def test_the_first_child_waits_for_years_not_only_people(self):
        # Owner, 2026-11-20: at 2,000 people alone the first child came one to
        # four months after the settlers, since a people bar counts months of
        # emigration. The nation's clock starts at its first colony of
        # sr_free_colony_minimum people, once, and the pick waits three years.
        month = _block(self.shared, "sr_life_month")
        first = month[:month.index("space_race_events.95")]
        start = first.index("set_variable = { name = sr_life_first_child_from value = te_history_month_index }")
        clock = first[first.rindex("if = {", 0, start):start]
        self.assertIn("NOT = { has_variable = sr_life_first_child_from }", clock)
        self.assertIn("sr_life_has_colony = { MIN = sr_free_colony_minimum }", clock)
        pick = first.index("sr_life_first_child_pick = yes")
        self.assertLess(start, pick)
        self.assertIn("sr_life_first_child_months_settled >= sr_life_first_child_wait_months",
                      first[start:pick])
        self.assertIn("remove_variable = sr_life_first_child_from", first[pick:])
        self.assertEqual(self._number("sr_life_first_child_people"), 5000)
        self.assertEqual(self._number("sr_life_first_child_wait_months"), 36)
        settled = _block(self.numbers, "sr_life_first_child_months_settled")
        self.assertIn("has_variable = sr_life_first_child_from", settled)
        self.assertIn("subtract = var:sr_life_first_child_from", settled)

    def test_the_autonomy_and_free_rows_follow_the_table(self):
        for row_type in ("te_sr_colony_rows", "te_sr_free_rows"):
            rows = self.rows[self.rows.index(f"type {row_type} = flowcontainer {{"):]
            rows = rows[:rows.index("\ttype ", 1)] if "\ttype " in rows[1:] else rows
            with self.subTest(rows=row_type):
                self.assertEqual(re.findall(r'text = "sr_site_name_(\w+)"', rows), [s.key for s in gss.panel_order()])
        solar = _gui_type(self.rows, "te_sr_solar_system_rows")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"has_global_variable = sr_site_free_{site.key} }} value = 4", self.display)
        self.assertEqual(solar.count('blockoverride "site_free_visible"'), len(gss.SITES))


class EbaseCellTest(unittest.TestCase):
    """The Extraplanetary Base cell (UI pass design § 8): where the next level
    would work, counting queued levels, and the overview cell that shows it."""

    @classmethod
    def setUpClass(cls):
        # The next level's grade is gen_ebase.py's since the ground types (design § 8).
        cls.effects = _strip(_raw("common", "scripted_effects", "sr_ebase_generated.txt"))
        cls.modules = _strip(_raw("common", "scripted_effects", "sr_colony_module_effects.txt"))
        # The cell's values: the base's own and the room buildings' shared (gss.render_room_display, #1951).
        cls.display = (_strip(_raw("common", "script_values", "space_race_display_values.txt"))
                       + _strip(_raw(*gss.DISPLAY_OUT.parts)))
        cls.widget = _raw("gui", "journal_entry_widgets", "space_race_widget.gui")

    def test_next_place_sets_the_next_grade_with_queued_levels(self):
        """Where the next level goes is the month's rule in force (gen_ebase.py,
        test_ebase_assignment.MonthTwinTest.test_next_place runs it against the model);
        the cell reads its grade: each place's, or the overflow grade past the room."""
        nxt = _block(self.effects, "sr_eb_next_place")
        self.assertIn("value = sr_ebase_queued_levels subtract = local_var:sr_ebi_built min = 0 add = 1", nxt)
        self.assertIn("set_variable = { name = sr_ebase_next_place value = -1 }", nxt)
        self.assertIn(f"set_variable = {{ name = sr_ebase_next_grade value = {gss.OVERFLOW_GRADE} }}", nxt)
        grades = re.findall(r"limit = \{ local_var:sr_ebn_put = (\d+) \}\s*set_variable = \{ name = "
                            r"sr_ebase_next_grade value = (-?\d+) \}", nxt)
        import ebase_ground as eg
        import gen_ebase as ge
        self.assertEqual({int(i): int(g) for i, g in grades}, {i: ge.grade_pct(k) for i, k in enumerate(eg.PLACES)})
        self.assertEqual(sorted(ge.grade_pct(k) for k in eg.PLACES),
                         sorted(0 if t is None else t.ebase_grade for t in gss.ebase_tiers()))

    def test_the_refresh_sets_the_next_grade(self):
        refresh = _block(self.modules, "sr_ebase_refresh")
        self.assertIn("sr_eb_next_place = yes", refresh)
        self.assertLess(refresh.index("sr_colonies_contested_enabled = yes"), refresh.index("sr_eb_next_place = yes"))
        self.assertLess(refresh.index("sr_eb_month = yes"), refresh.index("sr_eb_next_place = yes"))

    def test_the_display_values(self):
        queued = _block(self.display, "sr_disp_ebase_queued")
        self.assertIn("value = sr_ebase_queued_levels", queued)
        self.assertIn("subtract = sr_ebase_levels", queued)
        self.assertIn("min = 0", queued)
        next_grade = _block(self.display, "sr_disp_ebase_next_grade")
        self.assertIn("var:sr_ebase_next_grade", next_grade)
        # Past all of the room it reads the overflow grade live, after the record.
        live = f"if = {{ limit = {{ sr_ebase_queued_levels >= sr_disp_ebase_room }} value = {gss.OVERFLOW_GRADE} }}"
        self.assertIn(live, next_grade)
        self.assertLess(next_grade.index("var:sr_ebase_next_grade"), next_grade.index(live))
        self.assertIn("sr_ebase_queued_levels > sr_disp_ebase_room", _block(self.display, "sr_disp_ebase_past"))
        # The word counts the queue: built plus queued, the same sum the red reads...
        total = _block(self.display, "sr_disp_ebase_total")
        self.assertIn("value = sr_ebase_levels", total)
        self.assertIn("add = sr_disp_ebase_queued", total)
        # ...shown apart only while levels are queued (test_space_race_labels.py
        # holds the split word to the bounds).
        self.assertIn("sr_disp_ebase_queued > 0", _block(self.display, "sr_disp_ebase_split"))
        self.assertIn("has_technology_researched = in_situ_resource_utilization", _block(self.display, "sr_disp_ebase_shown"))

    def test_the_cells_read_the_stored_room(self):
        """The live total walks every world, about 20 times a frame between the two
        cells (#2080): the display values read the store, which each site that can
        change the room fills, and the total only before a save's first store."""
        players = _block(_strip(_raw("common", "scripted_effects", "sr_site_effects.txt")), "sr_sites_refresh_players")
        for key in ("ebase", "resort"):
            with self.subTest(building=key):
                room = _block(self.display, f"sr_disp_{key}_room")
                self.assertIn(f"value = var:sr_{key}_room", room)
                self.assertIn(f"else = {{ value = sr_{key}_room_total }}", room)
                self.assertEqual(self.display.count(f"sr_{key}_room_total"), 1)
                store = f"set_variable = {{ name = sr_{key}_room value = sr_{key}_room_total }}"
                self.assertIn(store, players)
                self.assertIn(store, _block(self.modules, f"sr_{key}_refresh"))

    def test_the_cell(self):
        cell = re.search(r'te_banking_ov_cell = \{\s*visible = "([^"]+)"\s*tooltip = "je_space_race_widget_ovc_ebase_tt"', self.widget)
        self.assertIsNotNone(cell)
        start = self.widget.rindex("flowcontainer = {", 0, cell.start())
        body = self.widget[cell.start():]
        body = body[:body.index("\n\t\t\t\t\t\t}\n")]
        # The row it shares with the Hostile Fleet cell shows while either does;
        # the cell itself only with the technology.
        self.assertIn("ScriptValue('sr_disp_ebase_shown')", self.widget[start:cell.start()])
        self.assertEqual(cell.group(1), "[EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_disp_ebase_shown'), '(CFixedPoint)1' )]")
        self.assertIn('text = "je_space_race_widget_ovc_ebase_cap"', body)
        for word in ("word", "word_past", "word_split", "word_split_past", "fig", "fig_past"):
            with self.subTest(word=word):
                self.assertIn(f'text = "je_space_race_widget_ovc_ebase_{word}"', body)
        self.assertIn("ScriptValue('sr_disp_ebase_past')", body)
        self.assertIn("ScriptValue('sr_disp_ebase_split')", body)
        # Its last line: the next place's name, or past the room "next at -75%" (ground
        # types design § 9.3), read live.
        self.assertIn("ScriptValue('sr_disp_ebase_next_past')", body)
        self.assertIn("building_space_mine.dds", body)
        # It sits after the Modules cell, on a row of its own, in the grid that
        # shows under Simple and Full Colonies only.
        self.assertLess(self.widget.index('tooltip = "je_space_race_widget_ovc_modules_tt"'), cell.start())
        grid = self.widget.rindex("ScriptValue('sr_disp_colonies_contested')", 0, cell.start())
        opener = self.widget.rindex("flowcontainer = {", 0, grid)
        depth, i = 0, opener + len("flowcontainer = ")
        while True:
            depth += {"{": 1, "}": -1}.get(self.widget[i], 0)
            if depth == 0:
                break
            i += 1
        self.assertGreater(i, cell.end(), "the cell is outside the Simple and Full Colonies grid")

    def test_the_modules_view_shows_queued_levels(self):
        row = self.widget.index('text = "je_space_race_widget_ebase_queued_label"')
        opener = self.widget.rindex("te_sr_value_row = {", 0, row)
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_ebase_queued'), "
                      "'(CFixedPoint)0' )]\"", self.widget[opener:row])
        self.assertIn('text = "je_space_race_widget_ebase_queued_figure"', self.widget[row:row + 300])


class RoomBuildingsTest(unittest.TestCase):
    """The Extraplanetary Base's and the Resort Colony's shared room pieces
    (#1951): one generator function a piece, called for each building."""

    PIECES = ((gss.TRIGGERS_OUT, lambda b: gss.render_room_gates(b)),
              (gss.EFFECTS_OUT, lambda b: gss.render_room_hook(b)),
              (gss.VALUES_OUT, lambda b: gss.render_room_levels(b) + gss.render_room_total(b)),
              (gss.DISPLAY_OUT, lambda b: gss.render_room_display(b)))

    def test_both_buildings(self):
        self.assertEqual([(b.key, b.building) for b in gss.ROOM_BUILDINGS],
                         [("ebase", "building_space_mine"), ("resort", "building_space_resort")])
        self.assertEqual((gss.EBASE.measure, gss.RESORT.measure), ("grade", "draw"))
        self.assertEqual(gss.EBASE.overflow, gss.OVERFLOW_GRADE)
        self.assertEqual(gss.RESORT.overflow, gss.RESORT_OVERFLOW_DRAW)

    def test_each_piece_is_defined_once_by_the_generator(self):
        """A hand-written copy would sort before the generated file and win (scripted
        triggers and effects keep the first definition) or lose without a word
        (script values keep the last), so neither may come back."""
        for out, render in self.PIECES:
            folder = os.path.join(REPO, out.parent)
            texts = {}
            for path in sorted(glob.glob(os.path.join(folder, "*.txt"))):
                texts[os.path.relpath(path, REPO)] = _strip(_raw(os.path.relpath(path, REPO)))
            for b in gss.ROOM_BUILDINGS:
                names = re.findall(r"(?m)^(\w+) = \{", "\n".join(render(b)))
                self.assertTrue(names)
                for name in names:
                    with self.subTest(name=name):
                        where = [rel for rel, text in texts.items()
                                 for _ in re.finditer(rf"(?m)^{name} = \{{", text)]
                        self.assertEqual(where, [str(out)])
        # ... and each world's room, from one function too.
        values = _strip(_raw(*gss.VALUES_OUT.parts))
        for b in gss.ROOM_BUILDINGS:
            for site in gss.SITES:
                with self.subTest(building=b.key, site=site.key):
                    self.assertIn("\n".join(gss.site_room_values(b, site)[1:]), values)


class EbaseRefreshTest(unittest.TestCase):
    """The Base Room cell refreshed when a base is built (UI pass design § 8):
    the building hooks fire a hidden country event on the owner, whose ROOT is
    the country the refresh's multipliers resolve against."""

    @classmethod
    def setUpClass(cls):
        cls.on_actions = _strip(_raw("common", "on_actions", "extra_on_actions.txt"))
        cls.events = _strip(_raw("events", "space_race_events.txt"))
        cls.modules = _strip(_raw("common", "scripted_effects", "sr_colony_module_effects.txt"))

    def test_the_hooks_fire_a_hidden_country_event_on_the_owner(self):
        for vanilla, ours in (("on_building_built", "te_on_building_built"),
                              ("on_building_expanded", "te_on_building_expanded")):
            with self.subTest(hook=vanilla):
                hook = _block(self.on_actions, vanilla)
                self.assertIn(ours, _block(hook, "on_actions"))
                self.assertNotIn("effect", hook)   # never an effect on a vanilla on_action
                body = _block(self.on_actions, ours)
                arm = body[body.index("is_building_type = building_space_mine"):]
                self.assertIn("owner = { sr_ebase_hook_fire = yes }", arm)
                self.assertNotIn("space_race_events.110", body)

    def test_one_event_a_day_the_next_day(self):
        """However many levels finish on one day, the refresh runs once, the
        next day: a second same-day run of its remove-and-add might stack."""
        fire = _block(_strip(_raw(*gss.EFFECTS_OUT.parts)), "sr_ebase_hook_fire")  # gss.render_room_hook (#1951)
        self.assertRegex(fire, r"limit = \{ NOT = \{ has_variable = sr_ebase_hook_pending \} \}\s*"
                               r"set_variable = \{ name = sr_ebase_hook_pending value = yes days = 2 \}\s*"
                               r"trigger_event = \{ id = space_race_events\.110 days = 1 \}")

    def test_the_event_is_hidden_and_refreshes(self):
        event = _block(self.events, "space_race_events.110")
        self.assertIn("type = country_event", event)
        self.assertIn("hidden = yes", event)
        immediate = _block(event, "immediate")
        self.assertIn("sr_ebase_refresh = yes", immediate)
        # The marker goes after the refresh, so TE_SELF_CHECK ebase_mix waits through it
        # (test_ebase_assignment.MixSelfCheckTest); nothing in the refresh fires the hook.
        self.assertLess(immediate.index("sr_ebase_refresh = yes"), immediate.index("remove_variable = sr_ebase_hook_pending"))


if __name__ == "__main__":
    unittest.main()
