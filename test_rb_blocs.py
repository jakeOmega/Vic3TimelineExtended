"""Private Actors Phase 2, slice (a): Regional Blocs form and take states (plan
docs/superpowers/plans/2026-12-10-pa-regional-blocs.md; spec
docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md § 3).

A bloc is a container actor of type 2. What is pinned:

- the entry: a country refreshes its blocs from the chassis's month, before the container host's month, and a state
  that changes hands is cleared from the on-action;
- the refresh's order (prune, profile, repin, means, floor, cap, anchor rings, displace, split, seed, assign, anchor check,
  color, store, self-checks);
- the slots: te_rb_b<n> is written only by te_rb_slot_take and dropped only by te_rb_slot_free;
- the identity bar (spec § 2.3): culture is read only by te_rb_profile_culture, te_rb_culture_at (its helper),
  te_rb_aff_culture (with the faith, te_rb_profile_religion and te_rb_rl_weigh), the self-checks, Regional
  Diversity's te_rb_div_culture and the page's label (te_rb_pol_heritage and its values), and only by a share of a stored culture, never a named culture or
  religion;
- the ledger: codes 720-739 are slice (a)'s, written only in te_rb_effects.txt;
- the generated weights match their table (gen_rb_weights.py --check);
- the map: selector 94 paints a state by its bloc's color, stripes an anchor and hovers by membership.

Run: .venv/bin/python -m pytest test_rb_blocs.py -q
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/te_rb_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_rb_triggers.txt"
VALUES = ROOT / "common/script_values/te_rb_values.txt"
RB_FILES = (EFFECTS, TRIGGERS, VALUES,
            ROOT / "common/script_values/te_rb_slots_generated.txt",
            ROOT / "common/script_values/te_rb_weights_generated.txt",
            ROOT / "common/scripted_effects/te_rb_historic_generated.txt",
            ROOT / "common/scripted_effects/te_rb_names_generated.txt")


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


class EntryTest(unittest.TestCase):
    def test_the_month_runs_the_blocs_before_the_container_host(self):
        core = bare(text(ROOT / "common/scripted_effects/te_pa_core_effects.txt"))
        self.assertEqual(core.count("te_rb_country_month = yes"), 1)
        self.assertLess(core.index("te_rb_country_month = yes"), core.index("te_pa_ca_monthly = yes"))

    def test_a_state_that_changes_hands_is_cleared(self):
        on = bare(text(ROOT / "common/on_actions/extra_on_actions.txt"))
        block = re.search(r"te_on_state_owner_change\s*=\s*\{.*?\n\}", on, re.S)
        self.assertIsNotNone(block)
        self.assertIn("te_rb_state_clear = yes", block.group(0))

    def test_historical_seats_seed_on_the_first_refresh_only(self):
        """The 1836 starts' seats (rb_weights.HISTORIC_SEEDS, owner 2026-12-10) seed on a country's first refresh, each
        through te_rb_seed_at (te_rb_seed_ok: never an unincorporated state), and keep te_rb_hist_seat."""
        body = top_level(EFFECTS)["te_rb_refresh"]
        m = re.search(r"limit\s*=\s*\{\s*var:te_rb_yr\s*=\s*1\s*\}\s*te_rb_seed_historic\s*=\s*yes", body)
        self.assertIsNotNone(m)
        at = top_level(EFFECTS)["te_rb_seed_at"]
        self.assertEqual(at.count("te_rb_seed_ok = yes"), 2)
        self.assertIn("te_rb_hist_seat", at)
        self.assertIn("te_rb_anchor_ratio_hist", top_level(EFFECTS)["te_rb_anchor_check"])
        gen = text(ROOT / "common/scripted_effects/te_rb_historic_generated.txt")
        sys.path.insert(0, str(ROOT / "scripts" / "generators" / "data"))
        import rb_weights
        for tag, seats in rb_weights.HISTORIC_SEEDS.items():
            for st in seats:
                with self.subTest(tag=tag, state=st):
                    self.assertIn(f"te_rb_seed_at = {{ S = {st} }}", gen)

    def test_the_first_refresh_waits_for_its_inputs(self):
        """With no census counts every state weighs 0 and the seeds fall on ties (owner, 2026-12-10): the first refresh
        waits a month at a time until te_rb_inputs_ready, before any refresh runs."""
        month = top_level(EFFECTS)["te_rb_country_month"]
        wait = month.index("te_rb_inputs_ready = no")
        self.assertLess(wait, month.index("te_rb_refresh = yes"))
        self.assertLess(month.index("has_variable = te_rb_in_first", month.index("limit")), wait)
        ready = top_level(TRIGGERS)["te_rb_inputs_ready"]
        self.assertIn("te_dg_walk_pop", ready)
        self.assertIn("te_dg_cls_peasants", ready)

    def test_type_2_is_hosted(self):
        trig = bare(text(ROOT / "common/scripted_triggers/te_pa_ca_triggers.txt"))
        self.assertIn("var:te_pa_ca_type ?= 2", trig)


class NameClashTest(unittest.TestCase):
    """A scripted effect that shares a script value's name never ran in the owner's game: te_rb_floor (the
    regional blocs' floor check, which reads the te_rb_floor value) left one-state blocs standing 115 refreshes with
    te_rb_floor_n 0 (2026-12-13). No effect may share a script value's name: the five other clashes it found were renamed the same day."""

    @staticmethod
    def _tops(pattern):
        names = set()
        for f in ROOT.glob(pattern):
            names |= set(re.findall(r"^([A-Za-z_]\w*)\s*=", f.read_text(encoding="utf-8-sig"), re.M))
        return names

    def test_no_effect_shares_a_script_values_name(self):
        clash = self._tops("common/scripted_effects/*.txt") & self._tops("common/script_values/*.txt")
        self.assertEqual(sorted(clash), [])


class SlotTest(unittest.TestCase):
    def test_slots_are_written_by_take_and_free_alone(self):
        blocks = top_level(EFFECTS)
        writers = set()
        for name, body in blocks.items():
            if re.search(r"set_variable\s*=\s*\{\s*name\s*=\s*te_rb_b(\$N\$|\d)(?!\w)", body):
                writers.add(name)
            if re.search(r"(?:te_pa_drop\s*=\s*\{\s*VAR|remove_variable)\s*=\s*te_rb_b(\$N\$|\d)(?!\w)", body):
                writers.add(name)
        self.assertEqual(writers, {"te_rb_make_in", "te_rb_slot_free"})
        for path in ROOT.joinpath("common").rglob("*.txt"):
            if path == EFFECTS:
                continue
            self.assertIsNone(re.search(r"name\s*=\s*te_rb_b\d\b", bare(text(path))), path)


class IdentityTest(unittest.TestCase):
    ALLOWED = {"te_rb_profile_culture", "te_rb_culture_at", "te_rb_aff_culture", "te_rb_self_checks",
               "te_rb_div_store",  # slice b: the primary cultures' share, a generic match, and the state religion's
               "te_rb_dv_rel_share",  # (owner, 2026-12-11: a faith term at half the culture term's size)
               # the page's label of what a bloc's people share (owner, 2026-12-11: a label derived from the data is
               # player transparency, not a mechanic); test_rb_politics.HeritageTest holds it to the page
               "te_rb_pol_heritage", "te_rb_hr_cu_people", "te_rb_hr_rel_people",
               # faith in heritage (owner, 2026-12-11): the bloc's faith, picked by a generic share
               "te_rb_profile_religion", "te_rb_rl_weigh", "te_rb_rl_c_share", "te_rb_rl_c_people",
               # kinship (owner, 2026-12-11): how alike cultures and faiths are, from the traits they share
               "te_rb_refresh", "te_rb_kin_culture", "te_rb_aff_culture", "te_rb_kc_share", "te_rb_kr_share",
               # the name (owner, 2026-12-11: "Catholic Bloc"): the stored faith or people, only where the page's
               # label names it; test_rb_politics.NameTest holds it to the label
               "te_rb_nm_try_heritage", "te_rb_nm_try_faith", "te_rb_nm_try_people", "te_rb_nm_fits"}
    # the mod's own names (te_rb_religion, the stored faith; te_rb_profile_religion, a call) are not reads
    OWN = re.compile(r"\bte_rb_\w*religion\w*")
    READS = re.compile(r"\b(culture_percent_state|\w*_scope_culture|has_culture\w*|\w*religion\w*|shares_\w+|"
                       r"culture\s*=\s*cu:|cu:\w+|rel:\w+)\b")

    def test_culture_is_read_only_where_the_bar_allows(self):
        for path in RB_FILES:
            for name, body in top_level(path).items():
                if name in self.ALLOWED:
                    continue
                with self.subTest(definition=name):
                    self.assertIsNone(self.READS.search(self.OWN.sub("", body)), f"{name} reads culture or religion")

    def test_no_named_culture_or_religion(self):
        for path in RB_FILES:
            self.assertIsNone(re.search(r"\b(cu|rel):\w+", bare(text(path))), path)


class LedgerTest(unittest.TestCase):
    def test_slice_a_codes_are_written_in_the_blocs_file_alone(self):
        for path in ROOT.joinpath("common").rglob("*.txt"):
            codes = {int(c) for c in re.findall(r"\b(?:CODE|VERB)\s*=\s*(\d+)", bare(text(path)))}
            got = {c for c in codes if 720 <= c <= 739}
            if path == EFFECTS:
                self.assertTrue(got, "the blocs write no line")
            else:
                self.assertEqual(got, set(), path)

    def test_each_code_has_a_verb(self):
        codes = {int(c) for c in re.findall(r"\b(?:CODE|VERB)\s*=\s*(\d+)", bare(text(EFFECTS)))}
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        for code in codes:
            self.assertIn(f" te_pa_ledger_verb_{code}:", loc)


class GeneratedTest(unittest.TestCase):
    def test_the_weights_are_current(self):
        r = subprocess.run([sys.executable, "scripts/generators/gen_rb_weights.py", "--check"], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_weight_the_script_reads_is_generated(self):
        gen = text(ROOT / "common/script_values/te_rb_weights_generated.txt")
        defined = set(re.findall(r"^(te_rb_\w+)\s*=", gen, re.M))
        used = set()
        for path in RB_FILES:
            used |= set(re.findall(r"\b(te_rb_(?:" + "|".join(
                k[len("te_rb_"):] for k in sorted(defined, key=len, reverse=True)) + r"))\b", bare(text(path))))
        self.assertTrue(used)
        self.assertLessEqual(used, defined)


class SplitTest(unittest.TestCase):
    """An oversized bloc's far region splits off, and a state no ring reaches favors the nearest anchor (owner,
    2026-12-27); the offline model runs the same rules (test_rb_bloc_model.SplitTest)."""

    def test_the_split_follows_the_displacement_and_comes_before_the_seeding(self):
        body = top_level(EFFECTS)["te_rb_refresh"]
        steps = [body.index(f"{s} = yes") for s in ("te_rb_displace_check", "te_rb_split_check", "te_rb_seed_one",
                                                    "te_rb_assign_pass")]
        self.assertEqual(steps, sorted(steps))

    def test_the_candidates_literal_is_the_weight(self):
        gen = text(ROOT / "common/script_values/te_rb_weights_generated.txt")
        weight = re.search(r"^te_rb_split_cands = (\d+)", gen, re.M).group(1)
        self.assertEqual(re.findall(r"\bmax = (\d+)", top_level(EFFECTS)["te_rb_split_check"]), [weight])

    def test_a_states_place_is_read_before_any_distance(self):
        blocks = top_level(EFFECTS)
        self.assertIn("te_rb_geo_read = yes", blocks["te_rb_profile_all"])
        refresh = blocks["te_rb_refresh"]
        self.assertLess(refresh.index("te_rb_profile_all"), refresh.index("te_rb_split_check"))

    def test_the_scores_read_the_distances_first(self):
        body = top_level(EFFECTS)["te_rb_assign_pass"]
        self.assertLess(body.index("te_rb_sea_read = yes"), body.index("te_rb_score = { N = 1 }"))


class MapTest(unittest.TestCase):
    def test_selector_94_paints_by_bloc(self):
        maps = bare(text(ROOT / "common/journal_entries/te_journal_maps.txt"))
        for n in range(1, 13):
            self.assertIn(f'"te_jmap_rb_{n}"', maps)
        self.assertIn("te_jmap_rb_anchor", maps)
        for key in ("te_jmap_tt_rb", "te_jmap_tt_rb_anchor", "te_jmap_tt_rb_uninc", "te_jmap_tt_rb_none"):
            self.assertIn(f"custom_tooltip_no_bullet = {key}\n", maps.replace("\t", "").replace(" \n", "\n") + "\n")
        colors = text(ROOT / "common/named_colors/te_journal_map_colors.txt")
        for n in range(1, 13):
            self.assertRegex(colors, rf"\bte_jmap_rb_{n}\s*=")

    def test_a_countrys_blocs_never_share_a_color(self):
        taken = re.sub(r"\s+", " ", top_level(TRIGGERS)["te_rb_col_taken"])
        for n in range(1, 6):
            self.assertIn(f"var:te_rb_b{n} ?= {{ NOT = {{ var:te_rb_n = $N$ }} var:te_rb_col = local_var:te_rb_c }}", taken)
        self.assertIn("NOT = { owner ?= scope:te_rb_home }", taken)

    def test_colors_are_dealt_in_turn(self):
        body = re.sub(r"\s+", " ", top_level(EFFECTS)["te_rb_color"])
        self.assertIn("set_local_variable = { name = te_rb_c value = global_var:te_rb_col_next }", body)
        self.assertIn("local_var:te_rb_c_tries < 12", body)
        self.assertIn("change_global_variable = { name = te_rb_col_next add = 1 }", body)
        self.assertIn("set_variable = te_rb_col_dealt", body)

    def test_the_floor_is_weight_alone(self):
        """A bloc of one state at 38% of the weight was due to dissolve, and its page read "38% of the country's
        weight, under 4%" (2026-12-28). The check and the page's warning read the weight and nothing else."""
        check = top_level(EFFECTS)["te_rb_floor_check"]
        self.assertIn("var:te_rb_share < te_rb_floor", check)
        self.assertNotIn("te_rb_states_n", check)
        gui = text(ROOT / "gui/te_pa_ca.gui")
        shown = re.findall(r'visible = "([^"\n]*)"\s+tooltip = "te_pa_ca_rb_under_floor_tt"', gui)
        self.assertEqual(len(shown), 1)
        self.assertIn("'te_rb_floor'", shown[0])
        self.assertNotIn("te_pa_r_rb_states_n", shown[0])

    def test_the_bloc_page_opens_the_map(self):
        widgets = text(ROOT / "gui/te_map_widgets.gui")
        self.assertIn("te_jmap_pick_regional_blocs_sgui", widgets)
        page = text(ROOT / "gui/te_pa_ca.gui")
        self.assertIn("te_jmap_rb_map_button = {}", page)


if __name__ == "__main__":
    unittest.main()
