"""Tests for the mod_state_server endpoints added to close issues #35–#38:

- #35: `Country Formation` entity registration (assertion against module globals).
- #38: `_loc_keys_for` pure helper covering the LOC_KEY_FAMILIES seed set.
- #37: `_diplomatic_actions` summary logic — exercised against the live server
       via HTTP if it's up, skipped otherwise (90s cold-start makes spinning a
       fresh ModState per test too expensive; the helpers are pure-Python and
       reachable through the existing service).
- #36: `_build_gui_render_index` pure function over a tempdir of hand-written
       `.gui` files — covers both the loc-attr scan and the [DataType.Method]
       walker without needing real game files.

Pattern mirrors test_engine_docs_server.py (direct module import, no HTTP
spin-up required for the pure paths).
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import unittest
from unittest import mock
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen

import mod_state_server as mss


SERVER = "http://127.0.0.1:8950"


def _server_up() -> bool:
    try:
        urlopen(f"{SERVER}/status", timeout=2)
        return True
    except (URLError, OSError):
        return False


def _get(path: str, timeout: int = 10):
    with urlopen(f"{SERVER}{path}", timeout=timeout) as resp:
        return json.loads(resp.read())


def _get_error(path: str, timeout: int = 10):
    """Fetch a path expected to fail, returning (status, decoded JSON body).

    `_EndpointError` is documented as "a rich error body at a chosen status", so
    an endpoint's failure mode is a status code AND a payload, and a test that
    checks one without the other is only half a test. `urlopen` raises on a
    non-2xx, which is why plain `_get` cannot be used here — same shape as the
    CORS tests further down, which read `json.loads(ctx.exception.read())`.
    """
    try:
        with urlopen(f"{SERVER}{path}", timeout=timeout) as resp:
            raise AssertionError(
                f"expected {path} to fail, got HTTP {resp.status}"
            )
    except HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _post(path: str):
    from urllib.request import Request
    req = Request(f"{SERVER}{path}", method="POST", data=b"")
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def _server_has_new_code() -> bool:
    """True only if the running server exposes the #227/#229 additions (the
    `versions` block in /status). HTTP tests for the new endpoints skip cleanly
    when the server is still on pre-restart code — the orchestrator restart then
    activates them — so they never spuriously fail against stale code."""
    if not _server_up():
        return False
    try:
        st = _get("/status")
        return isinstance(st, dict) and "versions" in st
    except (URLError, OSError, ValueError):
        return False


# ---------------------------------------------------------------------------
# #35 — Country Formation entity registration
# ---------------------------------------------------------------------------
class CountryFormationRegistryTests(unittest.TestCase):
    def test_registered_in_base_game_paths(self):
        self.assertIn("Country Formation", mss.base_game_paths)
        self.assertTrue(mss.base_game_paths["Country Formation"].endswith("country_formation"))

    def test_registered_in_mod_paths(self):
        self.assertIn("Country Formation", mss.mod_paths)
        self.assertTrue(mss.mod_paths["Country Formation"].endswith("country_formation"))

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_raw_endpoint_returns_AFU(self):
        data = _get("/raw/" + quote("Country Formation") + "/AFU")
        # Shape is ['=', {...}] post-serialize. Inner dict has is_major_formation.
        self.assertIsInstance(data, list)
        self.assertEqual(data[0], "=")
        inner = data[1]
        self.assertEqual(inner["is_major_formation"], ["=", "yes"])
        self.assertEqual(inner["unification_play"], ["=", "dp_unify_african_union"])


# ---------------------------------------------------------------------------
# #38 — loc-key family helper (pure, no ms dependency)
# ---------------------------------------------------------------------------
class LocKeysFamilyTests(unittest.TestCase):
    def test_treaty_article_family(self):
        loc = {
            "money_transfer": "Money Transfer",
            "money_transfer_desc": "",
            "money_transfer_effects_desc": "• transfers cash",
            # article_short_desc intentionally absent
        }
        result = mss._loc_keys_for("Treaty Articles", "money_transfer", loc)
        self.assertEqual(result["type"], "Treaty Articles")
        self.assertEqual(result["id"], "money_transfer")
        keys = result["keys"]
        self.assertTrue(keys["name"]["found"])
        self.assertEqual(keys["name"]["value"], "Money Transfer")
        # empty-but-defined: found=True, value=""
        self.assertTrue(keys["desc"]["found"])
        self.assertEqual(keys["desc"]["value"], "")
        # absent: found=False
        self.assertFalse(keys["article_short_desc"]["found"])
        # present with content
        self.assertTrue(keys["effects_desc"]["found"])

    def test_unknown_entity_type_returns_error(self):
        result = mss._loc_keys_for("Bogus Type", "foo", {})
        self.assertIn("error", result)
        self.assertIn("Treaty Articles", result["known_types"])

    def test_journal_entries_family_size(self):
        # JE family: name/desc/reason/goal, and since 1.15 the concluded name
        # and the four conclusion texts the converter names.
        family = mss.LOC_KEY_FAMILIES["Journal Entries"]
        self.assertEqual(len(family), 9)
        roles = {r for r, _ in family}
        self.assertSetEqual(roles, {
            "name", "desc", "reason", "goal", "concluded", "complete_conclusion",
            "fail_conclusion", "timeout_conclusion", "invalid_conclusion",
        })

    def test_journal_entry_outcome_keys_come_from_the_body(self):
        body = ("=", {"outcome": [
            ("=", {"header": ("=", "je_standard_completion_header"),
                   "effect_header": ("=", "je_standard_on_completion_header"),
                   "conclusion_desc": ("=", "je_x_complete_conclusion_desc")}),
            ("=", {"flags": ("=", ["hidden", "invalid_outcome"]),
                   "conclusion_desc": ("=", "je_x_invalid_conclusion_desc")}),
        ]})
        loc = {"je_standard_completion_header": "Complete", "je_x_complete_conclusion_desc": "Done."}
        keys = mss._loc_keys_for("Journal Entries", "je_x", loc, body)["keys"]
        self.assertEqual(keys["outcome1_header"],
                         {"key": "je_standard_completion_header", "value": "Complete", "found": True})
        self.assertFalse(keys["outcome1_effect_header"]["found"])
        self.assertTrue(keys["outcome1_conclusion_desc"]["found"])
        self.assertEqual(keys["outcome2_conclusion_desc"]["key"], "je_x_invalid_conclusion_desc")
        self.assertNotIn("outcome2_header", keys)
        self.assertTrue(keys["complete_conclusion"]["found"])  # the suffix family
        # Other types ignore a body.
        self.assertNotIn("outcome1_header",
                         mss._loc_keys_for("Decisions", "d", {}, body)["keys"])

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_treaty_articles_loc_keys_via_http(self):
        data = _get("/loc-keys/" + quote("Treaty Articles") + "/money_transfer")
        self.assertEqual(data["type"], "Treaty Articles")
        # money_transfer_effects_desc is non-empty in vanilla — robust signal.
        self.assertTrue(data["keys"]["effects_desc"]["found"])

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_treaty_articles_sub_route(self):
        data = _get("/treaty-articles/money_transfer/loc-keys")
        self.assertEqual(data["type"], "Treaty Articles")
        self.assertEqual(data["id"], "money_transfer")


# ---------------------------------------------------------------------------
# #37 — diplomatic-actions catalog (live-server tests only)
# ---------------------------------------------------------------------------
@unittest.skipUnless(_server_up(), "mod_state_server not running")
class DiplomaticActionsCatalogTests(unittest.TestCase):
    def test_list_returns_many_entries(self):
        data = _get("/diplomatic-actions")
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 40)  # vanilla has ~60+
        ids = {e["id"] for e in data}
        self.assertIn("increase_relations", ids)
        self.assertIn("puppet", ids)

    def test_general_action_category(self):
        data = _get("/diplomatic-actions/increase_relations")
        self.assertEqual(data["category"], "general")
        self.assertIn("general", data["groups"])
        self.assertFalse(data["is_subject_relation"])

    def test_subject_action_flagged_via_subject_type(self):
        data = _get("/diplomatic-actions/puppet")
        # puppet's groups field says "general" but its pact.subject_type
        # makes it a subject relation — verify the heuristic catches it.
        self.assertTrue(data["is_subject_relation"])
        self.assertEqual(data["category"], "subject_relation")
        self.assertEqual(data["subject_type"], "subject_type_puppet")

    def test_detail_includes_pact_block(self):
        data = _get("/diplomatic-actions/increase_relations")
        self.assertIn("pact", data)
        self.assertIn("raw", data)


# ---------------------------------------------------------------------------
# #36 — GUI render-site index over a tempdir of hand-written .gui files
# ---------------------------------------------------------------------------
class GuiRenderIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="vic3_gui_test_")
        gui_a = os.path.join(cls.tmp, "panel_a.gui")
        gui_b = os.path.join(cls.tmp, "panel_b.gui")
        # Two GUI files exercising:
        #  - text = "<key>"   (direct loc ref)
        #  - tooltip = "<key>" (loc ref via another attr)
        #  - [Article.GetName] (entity-method walker)
        #  - [Article.GetNameNoFormatting] (variant)
        #  - text = "Some literal." (NOT a key — has space + period; must be ignored)
        with open(gui_a, "w") as f:
            f.write(
                'widget = {\n'
                '\tname = "my_widget"\n'
                '\ttext = "money_transfer_desc"\n'
                '\ttooltip = "concept_binding_period_desc"\n'
                '}\n'
            )
        with open(gui_b, "w") as f:
            f.write(
                'widget = {\n'
                '\ttext = "[Article.GetNameNoFormatting]"\n'
                '\tdescription = "[Article.GetDesc]"\n'
                '\traw_text = "Some literal."\n'  # should be ignored (non-id value)
                '}\n'
            )
        cls.index = mss._build_gui_render_index([(cls.tmp, cls.tmp)])

    def test_loc_key_indexed(self):
        sites = self.index["by_key"].get("money_transfer_desc")
        self.assertIsNotNone(sites)
        self.assertEqual(len(sites), 1)
        self.assertEqual(sites[0]["attr"], "text")
        self.assertEqual(sites[0]["file"], "panel_a.gui")

    def test_tooltip_attr_indexed(self):
        sites = self.index["by_key"].get("concept_binding_period_desc")
        self.assertIsNotNone(sites)
        self.assertEqual(sites[0]["attr"], "tooltip")

    def test_literal_string_not_indexed(self):
        # "Some literal." is not a loc key (has spaces/punctuation) -> ignored.
        self.assertNotIn("Some literal.", self.index["by_key"])
        # Also the attr `name = "my_widget"` is in loc-attrs? No, "name" is NOT
        # in _GUI_LOC_ATTRS (widget names are not loc refs). Verify.
        self.assertNotIn("my_widget", self.index["by_key"])

    def test_datatype_method_indexed(self):
        article_getname = self.index["by_method"].get(("Article", "GetNameNoFormatting"))
        self.assertIsNotNone(article_getname)
        self.assertEqual(len(article_getname), 1)
        self.assertEqual(article_getname[0]["file"], "panel_b.gui")

        article_getdesc = self.index["by_method"].get(("Article", "GetDesc"))
        self.assertIsNotNone(article_getdesc)

    def test_nested_dataref_indexed(self):
        # Vanilla pattern: `visible = "[Not(StringIsEmpty(Article.GetX))]"`
        # The DataType.Method ref is buried inside two function calls.
        nested = os.path.join(self.tmp, "nested.gui")
        with open(nested, "w") as f:
            f.write(
                'widget = {\n'
                '\tvisible = "[Not(StringIsEmpty(Article.GetEffectsDesc))]"\n'
                '}\n'
            )
        index = mss._build_gui_render_index([(self.tmp, self.tmp)])
        hits = index["by_method"].get(("Article", "GetEffectsDesc"))
        self.assertIsNotNone(hits, "regex must traverse nested [Foo(Bar(Type.Method))]")
        self.assertEqual(hits[0]["file"], "nested.gui")


@unittest.skipUnless(_server_up(), "mod_state_server not running")
class GuiRenderEndpointsTests(unittest.TestCase):
    def test_render_sites_endpoint(self):
        data = _get("/gui/render-sites/concept_binding_period_desc")
        # The mod's treaty_panel.gui (or similar) references this tooltip.
        self.assertIn("sites", data)
        # At least some site must reference it.
        self.assertGreaterEqual(data["count"], 1)

    def test_render_paths_treaty_article_name(self):
        data = _get("/gui/render-paths/" + quote("Treaty Articles") + "?field=name")
        self.assertEqual(data["entity_type"], "Treaty Articles")
        self.assertEqual(data["datatype"], "Article")
        # Vanilla custom_tooltip.gui renders [Article.GetNameNoFormatting] —
        # so we expect at least one site.
        self.assertGreaterEqual(data["count"], 1)
        self.assertIn("GetNameNoFormatting", data["methods_matched"])

    def test_render_paths_unknown_type(self):
        # 404 with a payload, not 200 with an "error" key: an entity type that
        # is not mapped is exactly what NotFound means, and the endpoint says so
        # with `raise _EndpointError({...}, 404)`. The body still has to carry
        # the recovery hint, so assert both halves.
        status, data = _get_error("/gui/render-paths/" + quote("Bogus") + "?field=name")
        self.assertEqual(status, 404)
        self.assertIn("error", data)
        self.assertIn("Treaty Articles", data["supported_entity_types"])


# ---------------------------------------------------------------------------
# #128 — reverse modifier-grant lookup (_scan_file_for_grants /
#        _grant_block_label / _find_modifier_grants). Pure file-scan helpers,
#        exercised over hand-written tempfiles; live lookup gated behind import.
# ---------------------------------------------------------------------------
class ModifierGrantBlockLabelTests(unittest.TestCase):
    def test_direct_mode_depth_one(self):
        self.assertEqual(mss._grant_block_label(["base_values"], "direct"), "direct")
        self.assertIsNone(mss._grant_block_label(["base_values", "modifier"], "direct"))

    def test_wrapped_known_bag(self):
        self.assertEqual(mss._grant_block_label(["law_x", "modifier"], "wrapped"), "modifier")
        self.assertEqual(
            mss._grant_block_label(["p_x", "member_modifier"], "wrapped"), "member_modifier")

    def test_wrapped_rejects_non_bag(self):
        # possible/ai_weight blocks are not modifier bags.
        self.assertIsNone(mss._grant_block_label(["law_x", "possible"], "wrapped"))
        self.assertIsNone(mss._grant_block_label(["law_x"], "wrapped"))

    def test_wrapped_matches_bag_names_not_a_list(self):
        for bag in ("acceptance_modifier", "prosperity_modifier", "country_modifier",
                    "building_modifiers", "upkeep_modifier_unscaled",
                    "tax_modifier_very_high", "unit_modifier", "mutual_modifier"):
            with self.subTest(bag=bag):
                self.assertEqual(mss._grant_block_label(["e", bag], "wrapped"), bag)

    def test_wrapped_rejects_ai_weight_modifiers(self):
        self.assertIsNone(
            mss._grant_block_label(["law_x", "ai_enact_weight_modifier"], "wrapped"))
        self.assertIsNone(mss._grant_block_label(["law_x", None], "wrapped"))

    def test_pact_container_is_transparent(self):
        self.assertEqual(
            mss._grant_block_label(["act", "pact", "first_modifier"], "wrapped"),
            "pact/first_modifier")
        self.assertIsNone(mss._grant_block_label(["act", "pact"], "wrapped"))
        self.assertIsNone(mss._grant_block_label(["act", "pact", "possible"], "wrapped"))

    def test_throughput_scaled_wrapper(self):
        self.assertEqual(
            mss._grant_block_label(["pm", "country_modifiers", "throughput_scaled"], "wrapped"),
            "country_modifiers/throughput_scaled")

    def test_wrapped_scaling_wrapper_nested(self):
        self.assertEqual(
            mss._grant_block_label(["b", "construction_modifier", "workforce_scaled"], "wrapped"),
            "construction_modifier/workforce_scaled",
        )


class ModifierGrantScanTests(unittest.TestCase):
    def _scan(self, body, entity_type="Laws", mode="wrapped", target="target_mod"):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f.txt")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)
            return list(mss._scan_file_for_grants(
                p, "common/x/f.txt", entity_type, mode, "mod", target))

    def test_law_modifier_block(self):
        out = self._scan(
            "law_x = {\n\tmodifier = {\n\t\ttarget_mod = 0.5\n\t}\n}\n")
        self.assertEqual(len(out), 1)
        g = out[0]
        self.assertEqual(g["entity_id"], "law_x")
        self.assertEqual(g["block"], "modifier")
        self.assertEqual(g["value"], 0.5)
        self.assertEqual(g["line"], 3)

    def test_static_modifier_direct_with_inject_prefix(self):
        out = self._scan(
            "INJECT:base_values = {\n\tother = 1\n\ttarget_mod = 0.6\n}\n",
            entity_type="Modifiers", mode="direct")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["entity_id"], "base_values")  # prefix stripped
        self.assertEqual(out[0]["block"], "direct")
        self.assertEqual(out[0]["value"], 0.6)

    def test_principle_two_tiers_and_other_block(self):
        body = (
            "p_x = {\n"
            "\tmember_modifier = {\n\t\ttarget_mod = 0.2\n\t}\n"
            "\tmember_modifier = {\n\t\ttarget_mod = 0.4\n\t}\n"
            "\tinstitution_modifier = {\n\t\ttarget_mod = 0.1\n\t}\n"
            "}\n")
        out = self._scan(body, entity_type="Principles")
        self.assertEqual(len(out), 3)
        self.assertEqual([g["block"] for g in out],
                         ["member_modifier", "member_modifier", "institution_modifier"])
        self.assertEqual([g["value"] for g in out], [0.2, 0.4, 0.1])

    def test_rejects_nested_non_modifier_scopes(self):
        body = (
            "p_x = {\n"
            "\tpossible = {\n\t\ttarget_mod = 5\n\t}\n"
            "\tai_weight = {\n\t\ttarget_mod = 9\n\t}\n"
            "\tmodifier = {\n\t\ttarget_mod = 0.3\n\t}\n"
            "}\n")
        out = self._scan(body)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["value"], 0.3)
        self.assertEqual(out[0]["block"], "modifier")

    def test_whole_word_match_not_substring(self):
        out = self._scan(
            "law_x = {\n\tmodifier = {\n\t\ttarget_mod_extra = 1\n\t}\n}\n")
        self.assertEqual(out, [])

    def test_boolean_value(self):
        out = self._scan(
            "law_x = {\n\tmodifier = {\n\t\ttarget_mod = yes\n\t}\n}\n")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["value"], "yes")

    def test_target_none_captures_all_keys(self):
        out = self._scan(
            "law_x = {\n\tmodifier = {\n\t\ta_add = 1\n\t\tb_mult = 2\n\t}\n}\n",
            target=None)
        self.assertEqual(len(out), 2)

    def test_trailing_comment_stripped(self):
        out = self._scan(
            "law_x = {\n\tmodifier = {\n\t\ttarget_mod = 0.5 # note\n\t}\n}\n")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["value"], 0.5)

    def test_hyphenated_entity_id(self):
        # #327: `post-scarcity_economy = {` never opened an entity, so its
        # grants were silently dropped.
        out = self._scan(
            "post-scarcity_economy = {\n\tmodifier = {\n\t\ttarget_mod = 0.2\n\t}\n}\n",
            entity_type="Technologies")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["entity_id"], "post-scarcity_economy")
        out = self._scan(
            "INJECT:pan-nationalism = {\n\tmodifier = {\n\t\ttarget_mod = 1\n\t}\n}\n",
            entity_type="Technologies")
        self.assertEqual([g["entity_id"] for g in out], ["pan-nationalism"])

    def test_a_number_never_opens_an_entity(self):
        # `-1 = {` opens an anonymous block, so nothing inside it is an entity's field.
        self.assertEqual(self._scan("-1 = {\n\tmodifier = {\n\t\ttarget_mod = 1\n\t}\n}\n"), [])
        self.assertEqual(
            [stack[0] for stack, *_ in mss._grant_fields("lab-grown_food = {\n\tmodifier = { x = 1 }\n}\n")],
            ["lab-grown_food"])

    def test_every_directive_is_stripped_from_the_entity(self):
        for prefix in ("INJECT", "TRY_INJECT", "INJECT_OR_CREATE", "REPLACE", "TRY_REPLACE", "REPLACE_OR_CREATE"):
            with self.subTest(prefix=prefix):
                out = self._scan(f"{prefix}:law_x = {{\n\tmodifier = {{\n\t\ttarget_mod = 1\n\t}}\n}}\n")
                self.assertEqual([g["entity_id"] for g in out], ["law_x"])

    def test_a_block_written_on_one_line(self):
        # #1685: the line scan read none of these, 105 of tax_income_add's 117 sites among them.
        out = self._scan("amendment_x = {\n\tcountry_modifiers = { target_mod = 0.05 }\n}\n",
                         entity_type="Amendments")
        self.assertEqual([(g["entity_id"], g["block"], g["value"], g["line"]) for g in out],
                         [("amendment_x", "country_modifiers", 0.05, 2)])
        out = self._scan("law_x = {\n\tmodifier = {\n\t\tother_add = 1 target_mod = -2\n\t\ttarget_mod = yes\n"
                         "\t}\n}\n")
        self.assertEqual([(g["value"], g["line"]) for g in out], [(-2, 3), ("yes", 4)])
        out = self._scan("law_x = { modifier = { a_add = 1 b_mult = 0.5 } possible = { c_add = 2 } }\n",
                         target=None)
        self.assertEqual([(g["value"], g["block"]) for g in out], [(1, "modifier"), (0.5, "modifier")])

    def test_a_brace_or_a_field_in_a_string_or_comment_is_not_code(self):
        out = self._scan('law_x = {\n\tdesc = "a { target_mod = 9"\n\tmodifier = {\n'
                         '\t\t# target_mod = 8 }\n\t\ttarget_mod = 0.5\n\t}\n}\n')
        self.assertEqual([(g["value"], g["line"]) for g in out], [(0.5, 5)])

    def test_a_constant_or_a_string_value_is_not_a_grant_row(self):
        self.assertEqual(self._scan("law_x = {\n\tmodifier = { target_mod = @x target_mod = \"y\" }\n}\n"), [])

    def test_replace_or_create_entity_opens(self):
        # #327: only INJECT:/REPLACE: were recognised, so an entity opened by
        # REPLACE_OR_CREATE: never opened and its grants were dropped.
        out = self._scan(
            "REPLACE_OR_CREATE:building_x = {\n\tmodifier = {\n\t\ttarget_mod = 2\n\t}\n}\n",
            entity_type="Buildings")
        self.assertEqual([(g["entity_id"], g["value"]) for g in out], [("building_x", 2)])

    def test_new_bag_names_from_the_issue(self):
        # #327: each of these types carries a real grant the first version missed.
        cases = [
            ("Country Ranks", "great_power = {\n\tmodifier = {\n\t\ttarget_mod = -0.5\n\t}\n}\n", "modifier"),
            ("Institutions", "inst_x = {\n\tmodifier = {\n\t\ttarget_mod = -0.05\n\t}\n}\n", "modifier"),
            ("Company Types", "company_x = {\n\tprosperity_modifier = {\n\t\ttarget_mod = 0.1\n\t}\n}\n", "prosperity_modifier"),
            ("Interest Group Traits", "ig_trait_x = {\n\tmodifier = {\n\t\ttarget_mod = 0.1\n\t}\n}\n", "modifier"),
            ("PMs", "pm_x = {\n\tcountry_modifiers = {\n\t\tworkforce_scaled = {\n\t\t\ttarget_mod = 0.3\n\t\t}\n\t}\n}\n",
             "country_modifiers/workforce_scaled"),
            ("Character Traits", "trait_x = {\n\tcountry_modifier = {\n\t\ttarget_mod = 0.2\n\t}\n}\n", "country_modifier"),
            ("Laws", "law_x = {\n\tacceptance_modifier = {\n\t\ttarget_mod = 0.2\n\t}\n}\n", "acceptance_modifier"),
        ]
        for entity_type, body, block in cases:
            with self.subTest(entity_type=entity_type):
                out = self._scan(body, entity_type=entity_type)
                self.assertEqual([g["block"] for g in out], [block])

    def test_file_without_the_target_is_skipped(self):
        self.assertEqual(
            self._scan("law_x = {\n\tmodifier = {\n\t\tother_mod = 1\n\t}\n}\n"), [])


class ExtractModifierFieldsTests(unittest.TestCase):
    """#336 — /modifier-search's field walker keeps registered booleans."""

    # Parsed shape: every value is an (operator, value) tuple.
    RAW = ("=", {
        "modifier": ("=", {
            "country_minting_mult": ("=", "0.1"),
            "country_can_create_unbacked_money_bool": ("=", "yes"),
            "country_banking_lock_asset_relief_bool": ("=", "no"),
        }),
        "is_shown_when_inactive": ("=", "yes"),
        "possible": ("=", {"is_at_war": ("=", "yes")}),
    })
    REGISTERED = {
        "country_minting_mult",
        "country_can_create_unbacked_money_bool",
        "country_banking_lock_asset_relief_bool",
    }

    def test_registered_boolean_kept_as_string(self):
        out = mss._extract_modifier_fields(self.RAW, bool_keys=self.REGISTERED)
        self.assertEqual(out["country_can_create_unbacked_money_bool"], "yes")
        self.assertEqual(out["country_banking_lock_asset_relief_bool"], "no")
        self.assertEqual(out["country_minting_mult"], 0.1)

    def test_unregistered_yes_flags_dropped(self):
        out = mss._extract_modifier_fields(self.RAW, bool_keys=self.REGISTERED)
        self.assertNotIn("is_shown_when_inactive", out)
        self.assertNotIn("is_at_war", out)

    def test_without_registry_only_numerics(self):
        out = mss._extract_modifier_fields(self.RAW)
        self.assertEqual(out, {"country_minting_mult": 0.1})


class ModifierGrantLookupTests(unittest.TestCase):
    """Live import-level test against the real mod tree (no server needed)."""
    def test_invalid_identifier(self):
        r = mss._find_modifier_grants("Not Valid")
        self.assertIn("error", r)
        self.assertEqual(r["grants"], [])

    def test_bad_scope(self):
        r = mss._find_modifier_grants("state_assimilation_mult", scope="bogus")
        self.assertIn("error", r)

    def test_empty_result(self):
        r = mss._find_modifier_grants("phantom_modifier_does_not_exist_xyz")
        self.assertEqual(r["returned"], 0)

    @unittest.skipUnless(os.path.isdir(mss._MOD_COMMON), "mod common/ not found")
    def test_homeland_modifier_grants_from_mod(self):
        r = mss._find_modifier_grants(
            "state_homeland_creation_threshold_add", scope="mod", limit=300)
        self.assertGreater(r["returned"], 0)
        types = {g["entity_type"] for g in r["grants"]}
        # Mod's homelands system grants this from laws + the base_values static.
        self.assertIn("Laws", types)
        self.assertIn("Modifiers", types)
        for g in r["grants"]:
            self.assertTrue(g["file"] and g["line"] >= 1)
            self.assertIn("block", g)
            self.assertEqual(g["origin"], "mod")

    @unittest.skipUnless(os.path.isdir(mss._MOD_COMMON), "mod common/ not found")
    def test_limit_truncates(self):
        r = mss._find_modifier_grants(
            "state_homeland_creation_threshold_add", scope="mod", limit=2)
        self.assertEqual(r["returned"], 2)
        self.assertTrue(r["truncated"])


class ModifierGrantFinderTreeTests(unittest.TestCase):
    """#327 — `_find_modifier_grants` over a hand-built mod + vanilla tree."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.mod = os.path.join(self._tmp.name, "mod")
        self.base = os.path.join(self._tmp.name, "base")
        os.makedirs(os.path.join(self.mod, "common"))
        os.makedirs(os.path.join(self.base, "game", "common"))
        for name, value in (
            ("mod_path", self.mod),
            ("_MOD_COMMON", os.path.join(self.mod, "common")),
            ("base_game_path", self.base),
            ("_BASE_COMMON", os.path.join(self.base, "game", "common")),
        ):
            patcher = mock.patch.object(mss, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _write(self, origin, rel, body):
        root = self.mod if origin == "mod" else os.path.join(self.base, "game")
        path = os.path.join(root, "common", *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    @staticmethod
    def _bag(entity, bag="modifier", value=1, key="target_mod", prefix=""):
        return f"{prefix}{entity} = {{\n\t{bag} = {{\n\t\t{key} = {value}\n\t}}\n}}\n"

    def test_walks_every_entity_directory_not_a_list(self):
        self._write("mod", "country_ranks/r.txt", self._bag("great_power", value=-0.5))
        self._write("mod", "institutions/i.txt", self._bag("inst_x"))
        self._write("mod", "company_types/c.txt", self._bag("company_x", "prosperity_modifier"))
        # A directory the endpoint has never heard of is still walked...
        self._write("mod", "brand_new_things/b.txt", self._bag("thing_x"))
        # ...but script directories are not: their `modifier = {}` blocks are weights.
        self._write("mod", "scripted_effects/e.txt", self._bag("effect_x"))
        self._write("mod", "script_values/v.txt", self._bag("value_x"))
        r = mss._find_modifier_grants("target_mod", scope="mod")
        self.assertEqual(
            {(g["entity_type"], g["entity_id"]) for g in r["grants"]},
            {("Country Ranks", "great_power"), ("Institutions", "inst_x"),
             ("Company Types", "company_x"), ("Brand New Things", "thing_x")})
        self.assertEqual(
            r["entity_types_scanned"],
            ["Country Ranks", "Institutions", "Company Types", "Brand New Things"])
        self.assertEqual(r["origins_scanned"], ["mod"])
        self.assertEqual((r["total"], r["returned"], r["truncated"]), (4, 4, False))
        self.assertEqual(r["warnings"], [])

    def test_hyphenated_directive_and_technology_subdirectories(self):
        self._write("mod", "technology/technologies/t.txt",
                    self._bag("post-scarcity_economy", prefix=""))
        self._write("mod", "technology/eras/e.txt", self._bag("era_x"))
        r = mss._find_modifier_grants("target_mod", scope="mod")
        self.assertEqual(
            sorted((g["entity_type"], g["entity_id"]) for g in r["grants"]),
            [("Technologies", "post-scarcity_economy"), ("Technology Eras", "era_x")])

    def test_entity_types_filter_accepts_names_and_directory_names(self):
        self._write("mod", "country_ranks/r.txt", self._bag("great_power"))
        self._write("mod", "production_methods/p.txt", self._bag("pm_x", "country_modifiers"))
        self._write("mod", "laws/l.txt", self._bag("law_x"))
        for filt in (["Country Ranks"], ["country_ranks"], ["COUNTRY RANKS"]):
            with self.subTest(filt=filt):
                r = mss._find_modifier_grants("target_mod", scope="mod", entity_types=filt)
                self.assertEqual(r["entity_types_scanned"], ["Country Ranks"])
                self.assertEqual([g["entity_id"] for g in r["grants"]], ["great_power"])
        r = mss._find_modifier_grants(
            "target_mod", scope="mod", entity_types=["pms", "production_methods", "Laws"])
        self.assertEqual(r["entity_types_scanned"], ["Laws", "PMs"])

    def test_pm_bag_gets_its_scaling_label(self):
        self._write(
            "mod", "production_methods/p.txt",
            "pm_x = {\n\tcountry_modifiers = {\n\t\tworkforce_scaled = {\n"
            "\t\t\ttarget_mod = 0.5\n\t\t}\n\t}\n\tstate_modifiers = {\n"
            "\t\tlevel_scaled = {\n\t\t\ttarget_mod = 2\n\t\t}\n\t}\n}\n")
        r = mss._find_modifier_grants("target_mod", scope="mod")
        self.assertEqual([g["block"] for g in r["grants"]],
                         ["country_modifiers/workforce_scaled", "state_modifiers/level_scaled"])

    def test_unknown_entity_type_is_an_error_listing_the_known_ones(self):
        self._write("mod", "laws/l.txt", self._bag("law_x"))
        r = mss._find_modifier_grants("target_mod", scope="mod", entity_types=["Lawz"])
        self.assertIn("lawz", r["error"])
        self.assertEqual(r["known_types"], ["Laws"])
        self.assertEqual(r["grants"], [])

    def test_blank_entity_types_filter_means_no_filter(self):
        self._write("mod", "laws/l.txt", self._bag("law_x"))
        r = mss._find_modifier_grants("target_mod", scope="mod", entity_types=[" "])
        self.assertEqual(r["returned"], 1)

    def test_total_and_truncated_are_exact(self):
        body = "".join(self._bag(f"law_{i}") for i in range(5))
        self._write("mod", "laws/l.txt", body)
        for limit, truncated in ((5, False), (6, False), (4, True), (0, True)):
            with self.subTest(limit=limit):
                r = mss._find_modifier_grants("target_mod", scope="mod", limit=limit)
                self.assertEqual(r["total"], 5)
                self.assertEqual(r["returned"], min(limit, 5))
                self.assertEqual(r["truncated"], truncated)

    def test_missing_vanilla_is_reported_not_silent(self):
        os.rmdir(os.path.join(self.base, "game", "common"))
        self._write("mod", "laws/l.txt", self._bag("law_x"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        self.assertEqual(r["origins_scanned"], ["mod"])
        self.assertEqual(len(r["warnings"]), 1)
        self.assertIn("vanilla", r["warnings"][0])
        self.assertEqual(r["returned"], 1)

    def test_filter_with_no_tree_to_scan_is_a_warning_not_an_unknown_type(self):
        os.rmdir(os.path.join(self.base, "game", "common"))
        r = mss._find_modifier_grants("target_mod", scope="vanilla", entity_types=["Laws"])
        self.assertNotIn("error", r)
        self.assertEqual((r["grants"], r["origins_scanned"], r["entity_types_scanned"]),
                         ([], [], []))
        self.assertEqual(len(r["warnings"]), 1)

    def test_both_origins_scanned_when_both_trees_exist(self):
        self._write("mod", "laws/l.txt", self._bag("law_x"))
        self._write("vanilla", "laws/00_laws.txt", self._bag("law_v"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        self.assertEqual(r["origins_scanned"], ["mod", "vanilla"])
        self.assertEqual(sorted(g["origin"] for g in r["grants"]), ["mod", "vanilla"])

    def test_mod_replace_marks_the_vanilla_row_shadowed(self):
        self._write("vanilla", "static_modifiers/00.txt",
                    "declared_bankruptcy = {\n\ttarget_mod = 1\n}\nkept = {\n\ttarget_mod = 2\n}\n")
        self._write("mod", "static_modifiers/mod.txt",
                    "REPLACE:declared_bankruptcy = {\n\ttarget_mod = 3\n}\n")
        r = mss._find_modifier_grants("target_mod", scope="both")
        rows = {(g["origin"], g["entity_id"]): g for g in r["grants"]}
        self.assertEqual(rows[("vanilla", "declared_bankruptcy")]["shadowed_by"], "mod")
        self.assertNotIn("shadowed_by", rows[("mod", "declared_bankruptcy")])
        self.assertNotIn("shadowed_by", rows[("vanilla", "kept")])

    def test_replace_that_drops_the_grant_still_shadows_the_vanilla_row(self):
        # The mod's replacement does not grant target_mod at all, so there is no
        # mod row to point at; the vanilla row must still be marked.
        self._write("vanilla", "laws/00.txt", self._bag("law_x"))
        self._write("mod", "laws/mod.txt", self._bag("law_x", key="other_mod", prefix="REPLACE:"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        self.assertEqual([(g["origin"], g.get("shadowed_by")) for g in r["grants"]],
                         [("vanilla", "mod")])
        r = mss._find_modifier_grants("target_mod", scope="both", effective=True)
        self.assertEqual((r["grants"], r["total"], r["effective"]), ([], 0, True))

    def test_replace_or_create_shadows_too(self):
        self._write("vanilla", "buildings/00.txt", self._bag("building_x"))
        self._write("mod", "buildings/mod.txt",
                    self._bag("building_x", prefix="REPLACE_OR_CREATE:"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        marks = {g["origin"]: g.get("shadowed_by") for g in r["grants"]}
        self.assertEqual(marks, {"vanilla": "mod", "mod": None})

    def test_same_path_mod_file_shadows_the_whole_vanilla_file(self):
        self._write("vanilla", "institutions/00_institutions.txt", self._bag("inst_a"))
        self._write("vanilla", "institutions/01_other.txt", self._bag("inst_b"))
        self._write("mod", "institutions/00_institutions.txt", self._bag("inst_c"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        marks = {g["entity_id"]: g.get("shadowed_by") for g in r["grants"]}
        self.assertEqual(marks, {"inst_a": "mod", "inst_b": None, "inst_c": None})

    def test_inject_does_not_shadow(self):
        self._write("vanilla", "laws/00.txt", self._bag("law_x"))
        self._write("mod", "laws/mod.txt", self._bag("law_x", value=5, prefix="INJECT:"))
        r = mss._find_modifier_grants("target_mod", scope="both")
        self.assertEqual(len(r["grants"]), 2)
        self.assertTrue(all("shadowed_by" not in g for g in r["grants"]))

    def test_effective_drops_shadowed_rows_and_keeps_the_rest(self):
        self._write("vanilla", "laws/00.txt", self._bag("law_a") + self._bag("law_b"))
        self._write("mod", "laws/mod.txt", self._bag("law_a", value=9, prefix="REPLACE:"))
        r = mss._find_modifier_grants("target_mod", scope="both", effective=True)
        self.assertEqual(sorted((g["origin"], g["entity_id"]) for g in r["grants"]),
                         [("mod", "law_a"), ("vanilla", "law_b")])
        self.assertEqual(r["total"], 2)

    def test_shadowing_is_per_entity_type(self):
        # A mod REPLACE of `thing` in laws must not shadow a vanilla `thing` in institutions.
        self._write("vanilla", "institutions/00.txt", self._bag("thing"))
        self._write("mod", "laws/mod.txt", self._bag("thing", prefix="REPLACE:"))
        r = mss._find_modifier_grants("target_mod", scope="vanilla")
        self.assertNotIn("shadowed_by", r["grants"][0])

    def test_scope_vanilla_still_marks_shadowed_rows(self):
        self._write("vanilla", "laws/00.txt", self._bag("law_x"))
        self._write("mod", "laws/mod.txt", self._bag("law_x", key="other_mod", prefix="REPLACE:"))
        r = mss._find_modifier_grants("target_mod", scope="vanilla")
        self.assertEqual(r["grants"][0]["shadowed_by"], "mod")


class ModifierGrantCoverageTests(unittest.TestCase):
    """#327 — the walk must claim every grant in the real mod tree. An allow-list
    fails silently, so a modifier written in a block the scanner does not
    recognise as a bag fails here instead of vanishing from /modifier-grants."""

    # Registered modifier names that are used as plain fields, not grants.
    # `construction_goods` / `materiel_goods` hold the goods a ship costs to
    # build or supply (`goods_input_steel_add = 1700`); nothing applies them.
    NON_GRANT_BLOCKS = {"construction_goods", "materiel_goods"}

    # The test's own line scan, independent of the server's token walk (`_grant_fields`): a field alone on its
    # line, and a block opener. It cannot see a block written on one line, which the scan's own tests cover.
    LINE_RE = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*=\s*(-?\d+(?:\.\d+)?|yes|no)\s*$")
    OPENER_RE = re.compile(r"^\s*(?:(?P<directive>[A-Z][A-Z_]*):)?(?P<name>[A-Za-z_][\w-]*)\s*=\s*\{")

    @unittest.skipUnless(os.path.isdir(mss._MOD_COMMON), "mod common/ not found")
    def test_every_registered_modifier_in_an_entity_file_is_claimed(self):
        import glob
        from paradox_file_parser import ParadoxFileParser

        vanilla_types = os.path.join(
            os.path.dirname(os.path.abspath(mss.__file__)),
            "vanilla_parsed", "common", "modifier_types.json")
        if not os.path.isfile(vanilla_types):
            self.skipTest("vanilla_parsed/ not found")
        with open(vanilla_types, encoding="utf-8") as fh:
            registered = set(json.load(fh))
        for path in glob.glob(os.path.join(mss._MOD_COMMON, "modifier_type_definitions", "*.txt")):
            parser = ParadoxFileParser()
            parser.parse_file(path, apply_directives=False)
            registered.update(parser.data)

        claimed = set()
        for entity_type, subdir, mode in mss._grant_scan_plan([mss._MOD_COMMON]):
            for dirpath, _dirs, files in os.walk(
                    os.path.join(mss._MOD_COMMON, *subdir.split("/"))):
                for fname in files:
                    if fname.endswith(".txt") and not fname.startswith("_"):
                        abs_path = os.path.join(dirpath, fname)
                        for g in mss._scan_file_for_grants(
                                abs_path, abs_path, entity_type, mode, "mod", None):
                            claimed.add((abs_path, g["line"]))

        missed = []
        for subdir in (d for d in os.listdir(mss._MOD_COMMON)
                       if d not in mss._GRANT_SKIP_DIRS and not d.startswith("_")):
            for abs_path in glob.glob(
                    os.path.join(mss._MOD_COMMON, subdir, "**", "*.txt"), recursive=True):
                # Independent brace tracker: stack[0] is the entity, stack[1]
                # the first block inside it.
                stack: list = []
                depth = 0
                with open(abs_path, encoding="utf-8-sig") as fh:
                    lines = fh.read().split("\n")
                for lineno, raw in enumerate(lines, 1):
                    text = raw.split("#", 1)[0]
                    m = self.LINE_RE.match(text)
                    if (m and m.group(1) in registered and len(stack) >= 2
                            and (abs_path, lineno) not in claimed
                            and stack[1] not in self.NON_GRANT_BLOCKS):
                        missed.append(
                            f"{os.path.relpath(abs_path, mss.mod_path)}:{lineno} "
                            f"{text.strip()} in {'/'.join(map(str, stack))}")
                    opener = self.OPENER_RE.match(text)
                    opens, closes = text.count("{"), text.count("}")
                    if opener and opens:
                        stack.append(opener.group("name"))
                        stack.extend([None] * (opens - 1))
                        depth += opens
                    elif opens:
                        stack.extend([None] * opens)
                        depth += opens
                    for _ in range(closes):
                        if stack:
                            stack.pop()
                        depth -= 1
                        if depth <= 0:
                            depth, stack = 0, []
        self.assertEqual(missed, [], "grants in blocks the scanner does not recognise "
                         "as modifier bags (extend _is_modifier_bag / _GRANT_SKIP_DIRS)")

    @unittest.skipUnless(os.path.isdir(mss._MOD_COMMON), "mod common/ not found")
    def test_the_types_the_issue_names_are_scanned(self):
        r = mss._find_modifier_grants("phantom_modifier_does_not_exist_xyz", scope="mod")
        for entity_type in ("Country Ranks", "Institutions", "Company Types",
                            "Interest Group Traits", "PMs", "Character Traits"):
            self.assertIn(entity_type, r["entity_types_scanned"])
        self.assertEqual(r["total"], 0)
        self.assertFalse(r["truncated"])

    @unittest.skipUnless(os.path.isdir(mss._MOD_COMMON), "mod common/ not found")
    def test_post_scarcity_economy_is_found(self):
        # #327: the hyphenated id was missing from this modifier's grants.
        r = mss._find_modifier_grants("country_voting_power_mult", scope="mod", limit=500)
        self.assertIn("post-scarcity_economy", {g["entity_id"] for g in r["grants"]})


# ---------------------------------------------------------------------------
# #131 — Principles / Amendments registration + structured endpoints
# ---------------------------------------------------------------------------
class PrinciplesAmendmentsRegistryTests(unittest.TestCase):
    def test_registered_in_both_path_dicts(self):
        for et, sub in (
            ("Principles", "power_bloc_principles"),
            ("Principle Groups", "power_bloc_principle_groups"),
            ("Amendments", "amendments"),
            # loc_coverage_audit reads ms.mod_parsers["Messages"] to check the
            # notification_<name>_name/_desc/_tooltip keys; that category only
            # exists if the directory is registered in both path dicts.
            ("Messages", "messages"),
        ):
            self.assertIn(et, mss.base_game_paths)
            self.assertIn(et, mss.mod_paths)
            self.assertTrue(mss.base_game_paths[et].endswith(sub))
            self.assertTrue(mss.mod_paths[et].endswith(sub))

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_principle_detail_has_modifier_blocks(self):
        d = _get("/principles/principle_food_standardization_2")
        self.assertEqual(d["type"], "Principles")
        self.assertIn("modifier_blocks", d)
        blocks = {b["block"] for b in d["modifier_blocks"]}
        self.assertIn("member_modifier", blocks)
        self.assertIn("group_levels", d)  # reverse-looked-up from Principle Groups

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_amendment_detail_resolves_parent_and_modifiers(self):
        d = _get("/amendments/amendment_geheime_staatskonferenz_metternich")
        self.assertEqual(d["parent"]["id"], "law_autocracy")
        self.assertIn("country_legitimacy_base_add", d["modifiers"])
        self.assertEqual(d["allowed_laws"][0]["id"], "law_autocracy")


# ---------------------------------------------------------------------------
# #132 — scripted-effects / scripted-triggers caller index
# ---------------------------------------------------------------------------
class ScriptedHelperEndpointTests(unittest.TestCase):
    def test_extract_parameters_finds_placeholders(self):
        raw = ("=", {"add_modifier": ("=", {"name": ("=", "$GOOD$_mod")}),
                     "x_$RANK$_add": ("=", "$RANK$")})
        self.assertEqual(mss._extract_parameters(raw), ["GOOD", "RANK"])

    def test_caller_type_classification(self):
        self.assertEqual(mss._caller_type("events/foo_events.txt"), "Events")
        self.assertEqual(
            mss._caller_type("common/scripted_effects/x.txt"), "Scripted Effects")
        self.assertEqual(
            mss._caller_type("common/on_actions/x.txt"), "On Actions")

    def test_scan_tree_for_calls_covers_events_and_common(self):
        from collections import defaultdict
        with tempfile.TemporaryDirectory() as td:
            for rel in ("events/e.txt", "common/scripted_effects/s.txt"):
                fp = os.path.join(td, rel)
                os.makedirs(os.path.dirname(fp), exist_ok=True)
                with open(fp, "w", encoding="utf-8") as fh:
                    fh.write("ent.1 = {\n\timmediate = {\n\t\tte_helper = yes\n\t}\n}\n")
            index: dict = defaultdict(list)
            mss._scan_tree_for_calls("mod", td, td, frozenset({"te_helper"}), index)
            self.assertEqual(len(index["te_helper"]), 2)
            self.assertEqual(
                {r["file"].replace(os.sep, "/") for r in index["te_helper"]},
                {"events/e.txt", "common/scripted_effects/s.txt"},
            )
            self.assertEqual({r["origin"] for r in index["te_helper"]}, {"mod"})

    def test_vanilla_call_index_built_once_per_process(self):
        # #296: the vanilla half is the bulk of the scan and can't change while
        # the process lives, so a reload must not re-walk it.
        with tempfile.TemporaryDirectory() as td:
            ev = os.path.join(td, "game", "events")
            os.makedirs(ev)
            with open(os.path.join(ev, "e.txt"), "w", encoding="utf-8") as fh:
                fh.write("v.1 = {\n\timmediate = {\n\t\tvanilla_helper = yes\n\t}\n}\n")
            prev_cache, prev_base = mss._vanilla_call_index_cache, mss.base_game_path
            try:
                mss._vanilla_call_index_cache = None
                mss.base_game_path = td
                callables = frozenset({"vanilla_helper"})
                first = mss._get_vanilla_call_index(callables)
                self.assertEqual(len(first["vanilla_helper"]), 1)
                self.assertEqual(first["vanilla_helper"][0]["origin"], "vanilla")
                # Adding a file and asking again returns the same cached object.
                with open(os.path.join(ev, "e2.txt"), "w", encoding="utf-8") as fh:
                    fh.write("v.2 = {\n\timmediate = {\n\t\tvanilla_helper = yes\n\t}\n}\n")
                second = mss._get_vanilla_call_index(callables)
                self.assertIs(second, first)
                self.assertEqual(len(second["vanilla_helper"]), 1)
            finally:
                mss._vanilla_call_index_cache = prev_cache
                mss.base_game_path = prev_base

    def test_vanilla_call_index_empty_without_install(self):
        prev_cache, prev_base = mss._vanilla_call_index_cache, mss.base_game_path
        try:
            mss._vanilla_call_index_cache = None
            mss.base_game_path = os.path.join(tempfile.gettempdir(), "no_such_vic3_install")
            self.assertEqual(mss._get_vanilla_call_index(frozenset({"x"})), {})
        finally:
            mss._vanilla_call_index_cache = prev_cache
            mss.base_game_path = prev_base

    def test_concurrent_get_call_index_builds_once(self):
        # #296: a request racing the background warm must wait for the in-flight
        # scan, not start a second one.
        import threading
        import time
        from unittest import mock
        prev_cache = mss._call_index_cache
        builds = []
        start = threading.Barrier(2)

        def _slow_build():
            builds.append(1)
            time.sleep(0.2)
            return {"te_helper": []}

        try:
            mss._call_index_cache = None
            with mock.patch.object(mss, "_build_call_index", _slow_build):
                def _call():
                    start.wait(timeout=5)
                    mss._get_call_index()
                threads = [threading.Thread(target=_call) for _ in range(2)]
                for t in threads:
                    t.start()
                for t in threads:
                    t.join(timeout=10)
            self.assertEqual(len(builds), 1, "index was built more than once")
            self.assertEqual(mss._call_index_cache, {"te_helper": []})
        finally:
            mss._call_index_cache = prev_cache

    def test_scan_file_for_calls_captures_args(self):
        from collections import defaultdict
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "ev.txt")
            with open(fp, "w", encoding="utf-8") as fh:
                fh.write(
                    "homeland.3 = {\n"
                    "\timmediate = {\n"
                    "\t\tte_apply_homeland_deltas = {\n"
                    "\t\t\tGOOD = grain\n"
                    "\t\t\tRANK = 2\n"
                    "\t\t}\n"
                    "\t\tsome_trigger = yes\n"
                    "\t}\n"
                    "}\n"
                )
            index: dict = defaultdict(list)
            callables = frozenset({"te_apply_homeland_deltas", "some_trigger"})
            mss._scan_file_for_calls(fp, "events/ev.txt", "mod", callables, index)
            self.assertEqual(len(index["te_apply_homeland_deltas"]), 1)
            rec = index["te_apply_homeland_deltas"][0]
            self.assertEqual(rec["id"], "homeland.3")
            self.assertEqual(rec["line"], 3)
            self.assertEqual(rec["args"], {"GOOD": "grain", "RANK": 2})
            self.assertEqual(len(index["some_trigger"]), 1)
            self.assertEqual(index["some_trigger"][0]["args"], {})

    def test_scan_file_for_calls_skips_file_with_no_callable(self):
        # The #293 prefilter: a file that never writes `<helper> =` is rejected
        # before the line scan. Must not change what the scan finds.
        from collections import defaultdict
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "ev.txt")
            with open(fp, "w", encoding="utf-8") as fh:
                fh.write("vanilla.1 = {\n\timmediate = {\n"
                         "\t\tadd_modifier = { name = x }\n\t}\n}\n")
            index: dict = defaultdict(list)
            mss._scan_file_for_calls(
                fp, "events/ev.txt", "vanilla",
                frozenset({"te_helper_that_is_absent"}), index)
            self.assertEqual(dict(index), {})

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_scripted_effect_detail_has_callers(self):
        listing = _get("/scripted-effects")
        withp = [e for e in listing if e.get("parameters")]
        self.assertTrue(withp)
        # The callers index is warmed in the background after each (re)load, but
        # a request that races that warm still pays the full mod+vanilla scan —
        # more than the default 10 s. Don't call a cold build a failure (#293).
        d = _get("/scripted-effects/" + withp[0]["id"], timeout=60)
        self.assertIn("callers", d)
        self.assertIn("parameters", d)
        self.assertIn("raw", d)

    @unittest.skipUnless(_server_has_new_code(), "server lacks #288 endpoint")
    def test_scripted_helpers_unresolved(self):
        d = _get("/scripted-helpers/unresolved", timeout=60)
        self.assertIn("unresolved_helper_calls", d)
        self.assertEqual(d["count"], len(d["unresolved_helper_calls"]))
        self.assertFalse(d["include_reviewed"])
        for row in d["unresolved_helper_calls"]:
            self.assertEqual(set(row) >= {"name", "file", "line", "kind"}, True)

    @unittest.skipUnless(_server_has_new_code(), "server lacks #732 endpoint")
    def test_script_args(self):
        try:
            d = _get("/script-args", timeout=60)
        except HTTPError as exc:
            if exc.code == 404:
                self.skipTest("running server predates /script-args (#732)")
            raise
        self.assertEqual(d["count"], len(d["flags"]))
        self.assertFalse(d["include_reviewed"])
        for row in d["flags"]:
            self.assertTrue(set(row) >= {"file", "line", "call", "callee", "unknown", "missing"})
        info = _get("/script-args/te_tax_obl_is_maintenance_2", timeout=60)
        self.assertEqual(info["params"], ["ARG", "TARGET"])
        self.assertTrue(any(c["call"] == "te_tax_obl_is_maintenance_$KIND$" for c in info["callers"]))

    def test_script_args_result_is_cached_per_reload(self):
        calls = []

        def fake_audit(**kwargs):
            calls.append(kwargs)
            return object()

        saved = (mss._script_args_cache, mss._call_index_generation)
        try:
            mss._script_args_cache = None
            with mock.patch.object(mss.script_argument_audit, "audit", side_effect=fake_audit):
                first = mss._get_script_args_result()
                self.assertIs(mss._get_script_args_result(), first)
                mss._invalidate_call_index()
                self.assertIsNot(mss._get_script_args_result(), first)
            self.assertEqual(len(calls), 2)
        finally:
            mss._script_args_cache, mss._call_index_generation = saved

    def test_reload_during_index_build_does_not_cache_stale_index(self):
        # A warm thread that started before a reload must not overwrite the
        # freshly-invalidated cache with its pre-reload scan (#293).
        saved_build = mss._build_call_index
        saved_cache, saved_gen = mss._call_index_cache, mss._call_index_generation
        try:
            mss._call_index_cache = None

            def _build_then_reload():
                mss._invalidate_call_index()     # a reload lands mid-scan
                return {"stale": []}

            mss._build_call_index = _build_then_reload
            self.assertEqual(mss._get_call_index(), {"stale": []})
            self.assertIsNone(mss._call_index_cache)
        finally:
            mss._build_call_index = saved_build
            mss._call_index_cache = saved_cache
            mss._call_index_generation = saved_gen

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_status_reports_call_index_readiness(self):
        st = _get("/status")
        if "call_index_ready" not in st:
            self.skipTest("server predates #293")
        self.assertIsInstance(st["call_index_ready"], bool)


# ---------------------------------------------------------------------------
# #133 — mod-vs-vanilla diff
# ---------------------------------------------------------------------------
class DiffEndpointTests(unittest.TestCase):
    def test_diff_entity_fields_flattens_and_keeps_both_sides(self):
        # Operates on raw parser data: dict values are ('=', value) tuples.
        vanilla = {"modifier": ("=", {"a_mult": ("=", "0.1"),
                                      "b_add": ("=", "5")})}
        mod = {"modifier": ("=", {"a_mult": ("=", "0.2"),
                                  "c_add": ("=", "3")})}
        added, removed, changed = mss._diff_entity_fields(vanilla, mod)
        self.assertEqual(added, {"modifier.c_add": "3"})
        self.assertEqual(removed, {"modifier.b_add": "5"})
        self.assertEqual(
            changed, {"modifier.a_mult": {"vanilla": "0.1", "mod": "0.2"}})

    def test_diff_entity_fields_mod_only_all_added(self):
        added, removed, changed = mss._diff_entity_fields(
            {}, {"type": ("=", "country_event"), "hidden": ("=", "yes")})
        self.assertEqual(set(added), {"type", "hidden"})
        self.assertEqual(removed, {})
        self.assertEqual(changed, {})

    def test_paradox_text_renders_nested_block(self):
        text = mss._paradox_text(
            "x", ("=", {"modifier": ("=", {"a_mult": ("=", "0.1")})}))
        self.assertIn("x = {", text)
        self.assertIn("\tmodifier = {", text)
        self.assertIn("\t\ta_mult = 0.1", text)

    @unittest.skipUnless(_server_up(), "mod_state_server not running")
    def test_diff_replaced_principle(self):
        d = _get("/diff/Principles/principle_food_standardization_2")
        self.assertTrue(d["in_vanilla"])
        self.assertIn("added", d)
        self.assertIn("removed", d)
        self.assertIn("changed", d)


# ---------------------------------------------------------------------------
# #227 — version-aware /status (pure helpers; no server needed)
# ---------------------------------------------------------------------------
class VersionStatusHelperTests(unittest.TestCase):
    def test_version_from_text_extracts_last(self):
        self.assertEqual(mss._version_from_text("1.13.9 (Matcha)"), "1.13.9")
        self.assertEqual(
            mss._version_from_text("/home/x/Modding-Digests/1.13.9/docs"), "1.13.9")
        self.assertEqual(mss._version_from_text("1.13"), "1.13")
        self.assertIsNone(mss._version_from_text(""))
        self.assertIsNone(mss._version_from_text(None))
        self.assertIsNone(mss._version_from_text("mod_loaded"))

    def test_versions_mismatch(self):
        self.assertFalse(mss._versions_mismatch("1.13.9", "1.13.9", "1.13.9"))
        self.assertTrue(mss._versions_mismatch("1.13.9", "1.13.8", "1.13.9"))
        self.assertFalse(mss._versions_mismatch("1.13.9", None, None))
        self.assertFalse(mss._versions_mismatch(None, None, None))

    def test_read_live_game_version_type(self):
        v = mss._read_live_game_version()
        self.assertTrue(v is None or isinstance(v, str))

    def test_repo_head_info_has_subject_and_preserves_date(self):
        rh = mss._load_vanilla_repo_head_info()
        if not rh:
            self.skipTest("vanilla source mirror not present")
        # Additive keys.
        self.assertIn("subject", rh)
        self.assertIn("version", rh)
        # Pre-existing keys the staleness check depends on are intact and the
        # subject didn't bleed into date_iso (the %ai%n%s parse trap).
        self.assertIn("sha", rh)
        self.assertIsInstance(rh["date_unix"], int)
        self.assertNotIn(rh.get("subject") or "\0", rh["date_iso"])

    def test_compute_version_status_shape(self):
        vs = mss._compute_version_status()
        for k in ("live_game", "vanilla_clone_head", "engine_docs_source", "mismatch"):
            self.assertIn(k, vs)
        self.assertIsInstance(vs["mismatch"], bool)


# ---------------------------------------------------------------------------
# #229 — entity-type resolver (pure; no server needed)
# ---------------------------------------------------------------------------
class EntityTypeResolverTests(unittest.TestCase):
    KNOWN = ["Amendments", "Buildings", "Cultures", "Law Groups", "Laws",
             "PMs", "PM Groups", "Technologies", "Country Formation",
             "Ship Name Definitions", "Treaty Articles"]

    def _r(self, s):
        return mss._resolve_entity_type(s, self.KNOWN)

    def test_exact_and_case_insensitive(self):
        self.assertEqual(self._r("Laws"), "Laws")
        self.assertEqual(self._r("laws"), "Laws")
        self.assertEqual(self._r("LAWS"), "Laws")

    def test_singular_plural_trailing_s(self):
        self.assertEqual(self._r("Building"), "Buildings")
        self.assertEqual(self._r("culture"), "Cultures")
        self.assertEqual(self._r("PM"), "PMs")

    def test_ies_to_y(self):
        self.assertEqual(self._r("Technology"), "Technologies")
        self.assertEqual(self._r("technologies"), "Technologies")

    def test_multi_word(self):
        self.assertEqual(self._r("Law Group"), "Law Groups")
        self.assertEqual(self._r("law group"), "Law Groups")
        self.assertEqual(self._r("pm group"), "PM Groups")
        self.assertEqual(self._r("Ship Name Definition"), "Ship Name Definitions")

    def test_singular_key_plural_query(self):
        self.assertEqual(self._r("Country Formations"), "Country Formation")
        self.assertEqual(self._r("country formation"), "Country Formation")

    def test_miss_returns_none(self):
        self.assertIsNone(self._r("Bogus Type"))
        self.assertIsNone(self._r("xyz"))


# ---------------------------------------------------------------------------
# /tech-unlocks record copy must isolate the cached index from ?annotate=
# ---------------------------------------------------------------------------
class TechUnlocksRecordCopyTests(unittest.TestCase):
    def test_annotating_copy_leaves_cached_entries_untouched(self):
        cached = {
            "by_type": {"PMs": [{"type": "PMs", "id": "pm_x"}]},
            "summary": {"PMs": 1},
            "n_total": 1,
        }
        copied = mss.ModStateHandler._copy_unlocks_record(cached)
        # Stand-in for annotators.annotate_entries, which does e.update(extra).
        copied["by_type"]["PMs"][0]["flag"] = "OK"
        self.assertNotIn("flag", cached["by_type"]["PMs"][0])


# ---------------------------------------------------------------------------
# #227 / #229 — HTTP surfaces (skip until the server is restarted on new code)
# ---------------------------------------------------------------------------
class VersionAwareStatusHTTPTests(unittest.TestCase):
    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_status_has_versions_block(self):
        st = _get("/status")
        v = st["versions"]
        for k in ("live_game", "vanilla_clone_head", "engine_docs_source", "mismatch"):
            self.assertIn(k, v)
        self.assertIn("last_reload", st)


class EntityTypesEndpointHTTPTests(unittest.TestCase):
    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_wrapped_by_default(self):
        d = _get("/entity-types")
        self.assertIsInstance(d, dict)
        self.assertIn("entity_types", d)
        self.assertIn("Laws", d["entity_types"])

    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_bare_flag_returns_list(self):
        d = _get("/entity-types?bare=true")
        self.assertIsInstance(d, list)
        self.assertIn("Laws", d)


class RawResolverHTTPTests(unittest.TestCase):
    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_case_insensitive_type_resolves(self):
        # `laws` (lowercase) and `Law` (singular) resolve to the canonical `Laws`
        # and return the identical raw dict.
        canonical = _get("/raw/Laws")
        self.assertIsInstance(canonical, dict)
        self.assertEqual(_get("/raw/laws"), canonical)
        self.assertEqual(_get("/raw/Law"), canonical)

    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_unknown_type_returns_did_you_mean(self):
        from urllib.error import HTTPError
        try:
            d = _get("/raw/Bogus%20Type")
        except HTTPError as e:
            d = json.loads(e.read())
        self.assertIn("did_you_mean", d)
        self.assertIsInstance(d["did_you_mean"], list)


class ValidateRegistriesHTTPTests(unittest.TestCase):
    @unittest.skipUnless(_server_has_new_code(), "requires restarted server (#227/#229)")
    def test_validate_registries_shape(self):
        d = _post("/validate/registries")
        self.assertEqual(d["status"], "validated")
        self.assertIn("warning_count", d)
        self.assertIsInstance(d["warnings"], list)
        from game_log_reader import REGISTRY_WARNING_KEYS

        for w in d["warnings"]:
            # Each kind's own keys (#1949): `helper_anchor_mod_calls` (#730), `mod_only_anchor` (#873), and the
            # plain {label, detail} of a warning with no kind.
            self.assertIn(w.get("kind"), REGISTRY_WARNING_KEYS, w)
            self.assertEqual(set(w.keys()), REGISTRY_WARNING_KEYS[w.get("kind")], w)
        if "helper_anchor_check" in d:
            self.assertTrue(d["helper_anchor_check"] == "ran"
                            or d["helper_anchor_check"].startswith("skipped"))



# ---------------------------------------------------------------------------
# #254 — server hardening: local-origin gate, path containment, honest statuses
#
# All pure-Python: the handler is driven directly (no live server) except the
# LocalOriginGateHTTPTests class, which binds an ephemeral loopback port so the
# gate is exercised against what urllib really puts on the wire.
# ---------------------------------------------------------------------------
import io
import logging
import threading
import types
from http.server import ThreadingHTTPServer
from urllib.request import Request

import mod_state_client


class _StubModState:
    """Minimal ModState stand-in for handler-level tests."""

    def __init__(self, data=None, localization=None):
        self._data = data or {}
        self.localization = localization or {}
        self.mod_parsers = {}
        self.base_parsers = {}
        self.parse_failures = []

    def get_data(self, etype):
        return self._data.get(etype)

    def localize(self, key):
        return self.localization.get(key, key)

    def get_description(self, key):
        return None

    def unlocalize(self, text):
        return [k for k, v in self.localization.items() if text.lower() in str(v).lower()]

    def search_localization(self, query, limit=50):
        return []


class _CapturingHandler(mss.ModStateHandler):
    """A ModStateHandler that never touches a socket: __init__ is bypassed and
    `_respond_json` records instead of writing."""

    def __init__(self, path="/status", headers=None, port=8950, body=None):
        self.path = path
        self.headers = headers if headers is not None else {"Host": f"127.0.0.1:{port}"}
        self.server = types.SimpleNamespace(server_port=port)
        self.responses = []
        self.routed = []

    def _respond_json(self, data, status=200):
        self.responses.append((status, data))

    @property
    def last(self):
        return self.responses[-1]


class LocalRequestRejectionTests(unittest.TestCase):
    """The pure Host/Origin predicate (#254 §1)."""

    def test_accepts_what_curl_urllib_and_requests_send(self):
        for host in ("127.0.0.1:8950", "localhost:8950", "[::1]:8950",
                     "LOCALHOST:8950", "127.0.0.1", "localhost", "[::1]", "::1"):
            with self.subTest(host=host):
                self.assertIsNone(mss._local_request_rejection(host, None, 8950))

    def test_accepts_own_origin(self):
        for origin in ("http://127.0.0.1:8950", "http://localhost:8950",
                       "http://[::1]:8950"):
            with self.subTest(origin=origin):
                self.assertIsNone(
                    mss._local_request_rejection("localhost:8950", origin, 8950))

    def test_rejects_foreign_host_dns_rebinding(self):
        reason = mss._local_request_rejection("evil.example.com:8950", None, 8950)
        self.assertIsNotNone(reason)
        self.assertIn("evil.example.com", reason)

    def test_rejects_host_for_a_different_port(self):
        reason = mss._local_request_rejection("localhost:9999", None, 8950)
        self.assertIn("bind port", reason)

    def test_rejects_missing_host(self):
        self.assertEqual(mss._local_request_rejection(None, None, 8950),
                         "missing Host header")

    def test_rejects_cross_site_origin(self):
        reason = mss._local_request_rejection(
            "localhost:8950", "https://evil.example.com", 8950)
        self.assertIn("Origin", reason)

    def test_rejects_null_origin(self):
        reason = mss._local_request_rejection("localhost:8950", "null", 8950)
        self.assertIn("Origin", reason)

    def test_rejects_origin_on_another_port(self):
        self.assertIsNotNone(
            mss._local_request_rejection("localhost:8950", "http://localhost:3000", 8950))

    def test_port_is_read_from_the_bound_server(self):
        # Same header, different bind port: allowed on 9001, refused on 8950.
        self.assertIsNone(mss._local_request_rejection("localhost:9001", None, 9001))
        self.assertIsNotNone(mss._local_request_rejection("localhost:9001", None, 8950))


class LocalOriginGateHandlerTests(unittest.TestCase):
    """do_GET / do_POST refuse before doing any work (#254 §1)."""

    def test_do_get_rejects_foreign_host_without_routing(self):
        h = _CapturingHandler("/status", headers={"Host": "evil.example.com"})
        with mock.patch.object(mss.ModStateHandler, "route",
                               side_effect=AssertionError("route must not run")):
            with self.assertLogs(mss.logger, level="WARNING") as cap:
                h.do_GET()
        status, body = h.last
        self.assertEqual(status, 403)
        self.assertIn("Forbidden", body["error"])
        self.assertTrue(any("evil.example.com" in line for line in cap.output))

    def test_do_get_allows_loopback_host(self):
        h = _CapturingHandler("/status", headers={"Host": "localhost:8950"})
        with mock.patch.object(mss.ModStateHandler, "route", return_value={"ok": True}):
            h.do_GET()
        self.assertEqual(h.last, (200, {"ok": True}))

    def test_do_post_reload_rejects_cross_site_origin_without_reloading(self):
        h = _CapturingHandler(
            "/reload",
            headers={"Host": "localhost:8950", "Origin": "http://evil.example.com"},
        )
        with mock.patch.object(mss, "_load_mod_state",
                               side_effect=AssertionError("reload must not run")):
            with self.assertLogs(mss.logger, level="WARNING") as cap:
                h.do_POST()
        status, body = h.last
        self.assertEqual(status, 403)
        self.assertIn("Origin", body["error"])
        self.assertTrue(any("evil.example.com" in line for line in cap.output))

    def test_do_post_rejects_foreign_host(self):
        h = _CapturingHandler("/reload", headers={"Host": "attacker.test:8950"})
        with mock.patch.object(mss, "_load_mod_state",
                               side_effect=AssertionError("reload must not run")):
            with self.assertLogs(mss.logger, level="WARNING"):
                h.do_POST()
        self.assertEqual(h.last[0], 403)


def _can_bind_loopback() -> bool:
    import socket
    try:
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.close()
        return True
    except OSError:
        return False


class _GateTestHandler(mss.ModStateHandler):
    """Real handler over a real socket, with the data-dependent routing stubbed."""

    def route(self, parts, params):
        return {"ok": True, "parts": parts}

    def log_message(self, *args, **kwargs):
        pass


@unittest.skipUnless(_can_bind_loopback(), "cannot bind a loopback socket here")
class LocalOriginGateHTTPTests(unittest.TestCase):
    """End-to-end on an ephemeral port — proves the gate reads the real bind
    port (never the hardcoded 8950) and that a plain urllib/curl request passes."""

    def setUp(self):
        # The gate logs every rejection at WARNING; keep the deliberate ones
        # out of the test run's console output.
        previous = mss.logger.level
        mss.logger.setLevel(logging.CRITICAL + 1)
        self.addCleanup(mss.logger.setLevel, previous)

    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _GateTestHandler)
        cls.port = cls.httpd.server_port
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=5)

    def _url(self, path="/status"):
        return f"http://127.0.0.1:{self.port}{path}"

    def test_default_urllib_request_passes(self):
        with urlopen(self._url(), timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertTrue(json.loads(resp.read())["ok"])

    def test_curl_style_localhost_host_passes(self):
        req = Request(self._url(), headers={"Host": f"localhost:{self.port}"})
        with urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)

    def test_rebound_host_header_is_rejected(self):
        req = Request(self._url(), headers={"Host": "evil.example.com"})
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 403)

    def test_browser_origin_is_rejected(self):
        req = Request(self._url(), headers={"Origin": "https://evil.example.com"})
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 403)
        self.assertIn("error", json.loads(ctx.exception.read()))

    def test_post_reload_from_a_page_is_rejected_before_reloading(self):
        req = Request(
            self._url("/reload"), method="POST", data=b"",
            headers={"Origin": "https://evil.example.com"},
        )
        with mock.patch.object(mss, "_load_mod_state",
                               side_effect=AssertionError("reload must not run")):
            with self.assertRaises(HTTPError) as ctx:
                urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 403)


class EventBalanceFileParamTests(unittest.TestCase):
    """?file= must stay inside the mod tree (#254 §2)."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "events"))
        self.rel = "events/sample_events.txt"
        with open(os.path.join(self.root, self.rel), "w", encoding="utf-8") as f:
            f.write(
                "namespace = sample\n"
                "sample.1 = { type = country_event option = { name = sample.1.a } }\n"
            )
        patcher = mock.patch.object(mss, "mod_path", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_relative_path_inside_the_mod_resolves(self):
        resolved = mss._resolve_mod_relative_path(self.rel)
        self.assertEqual(resolved, os.path.join(os.path.realpath(self.root), self.rel))
        self.assertEqual(mss._event_ids_from_mod_file(self.rel), ["sample.1"])

    def test_absolute_path_is_rejected(self):
        with self.assertRaises(mss.BadRequest) as ctx:
            mss._resolve_mod_relative_path("/etc/passwd")
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("absolute", ctx.exception.payload["error"])

    def test_dotdot_escape_is_rejected(self):
        for attempt in ("../../etc/passwd", "events/../../../etc/passwd", ".."):
            with self.subTest(attempt=attempt):
                with self.assertRaises(mss.BadRequest) as ctx:
                    mss._resolve_mod_relative_path(attempt)
                self.assertEqual(ctx.exception.status, 400)

    def test_dotdot_that_stays_inside_is_allowed(self):
        self.assertEqual(
            mss._resolve_mod_relative_path("events/../" + self.rel),
            os.path.join(os.path.realpath(self.root), self.rel),
        )

    def test_symlink_out_of_the_mod_tree_is_rejected(self):
        target = tempfile.mkdtemp()
        link = os.path.join(self.root, "escape")
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaises(mss.BadRequest):
            mss._resolve_mod_relative_path("escape/secret.txt")

    def test_embedded_nul_byte_is_400_not_500(self):
        # `?file=x%00y` reaches the handler as a real NUL; os.path.realpath
        # raises ValueError on it, which used to escape as a 500 + traceback.
        with self.assertRaises(mss.BadRequest) as ctx:
            mss._resolve_mod_relative_path("events/foo\x00.txt")
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("NUL", ctx.exception.payload["error"])

    def test_nul_byte_through_the_handler_is_400(self):
        handler = _CapturingHandler("/event-balance?file=events/foo%00.txt")
        stub = _StubModState({"Events": {"sample.1": ("=", {})}})
        with mock.patch.object(mss, "ms", stub):
            with self.assertRaises(mss.BadRequest) as ctx:
                mss.ModStateHandler._event_balance(
                    handler, [], {"file": ["events/foo\x00.txt"]})
        self.assertEqual(ctx.exception.status, 400)

    def test_missing_but_contained_file_is_404(self):
        with self.assertRaises(mss._EndpointError) as ctx:
            mss._event_ids_from_mod_file("events/no_such_file.txt")
        self.assertEqual(ctx.exception.status, 404)

    def test_handler_rejects_traversal_with_400(self):
        handler = _CapturingHandler()
        stub = _StubModState({"Events": {"sample.1": ("=", {})}})
        with mock.patch.object(mss, "ms", stub):
            with self.assertRaises(mss.BadRequest) as ctx:
                mss.ModStateHandler._event_balance(
                    handler, [], {"file": ["../../../etc/passwd"]})
        self.assertEqual(ctx.exception.status, 400)

    def test_issues_handler_rejects_traversal_with_400(self):
        handler = _CapturingHandler()
        stub = _StubModState({"Events": {"sample.1": ("=", {})}})
        with mock.patch.object(mss, "ms", stub):
            with self.assertRaises(mss.BadRequest) as ctx:
                mss.ModStateHandler._event_balance_issues(
                    handler, {"file": ["/etc/passwd"]}, "json")
        self.assertEqual(ctx.exception.status, 400)


class NotFoundVsKeyErrorTests(unittest.TestCase):
    """Only deliberate misses are 404; a real KeyError is a 500 (#254 §3)."""

    def test_notfound_payload_matches_the_pre_change_body(self):
        exc = mss.NotFound("law_nope")
        self.assertEqual(exc.status, 404)
        self.assertEqual(exc.payload["error"], "Not found: 'law_nope'")
        self.assertIn("hint", exc.payload)

    def test_do_get_maps_notfound_to_404(self):
        h = _CapturingHandler("/laws/law_nope")
        with mock.patch.object(mss.ModStateHandler, "route",
                               side_effect=mss.NotFound("law_nope")):
            h.do_GET()
        status, body = h.last
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "Not found: 'law_nope'")

    def test_do_get_maps_a_genuine_keyerror_to_500(self):
        h = _CapturingHandler("/tech-unlocks/x")
        with mock.patch.object(mss.ModStateHandler, "route",
                               side_effect=KeyError("by_type")):
            with self.assertLogs(mss.logger, level="ERROR"):
                h.do_GET()
        status, body = h.last
        self.assertEqual(status, 500)
        self.assertEqual(body["error"], "KeyError: 'by_type'")

    def test_unknown_endpoint_is_still_404(self):
        h = _CapturingHandler("/no-such-endpoint")
        h.do_GET()
        self.assertEqual(h.last[0], 404)

    def test_missing_entity_lookups_raise_notfound(self):
        stub = _StubModState({
            "Laws": {"law_monarchy": ("=", {})},
            "Events": {"ev.1": ("=", {})},
            "Technologies": {"tech_a": ("=", {})},
            "On Actions": {"oa_a": ("=", {})},
        })
        handler = _CapturingHandler()
        with mock.patch.object(mss, "ms", stub):
            for method, args in (
                (mss.ModStateHandler._laws, (["law_nope"],)),
                (mss.ModStateHandler._events, (["ev.nope"], {})),
                (mss.ModStateHandler._tech_tree, (["tech_nope"],)),
                (mss.ModStateHandler._on_actions, (["oa_nope"],)),
            ):
                with self.subTest(method=method.__name__):
                    with self.assertRaises(mss.NotFound):
                        method(handler, *args)

    def test_engine_docs_usage_hint_is_400_not_404(self):
        handler = _CapturingHandler()
        with mock.patch.object(mss, "engine_docs", {"effects": []}):
            with self.assertRaises(mss.BadRequest) as ctx:
                mss.ModStateHandler._engine_docs(handler, ["origin"], {})
            self.assertIn("Usage:", ctx.exception.payload["error"])
            with self.assertRaises(mss.BadRequest):
                mss.ModStateHandler._engine_docs(handler, ["usage"], {})

    def test_unknown_engine_doc_type_is_404(self):
        handler = _CapturingHandler()
        with mock.patch.object(mss, "engine_docs", {"effects": []}):
            with self.assertRaises(mss.NotFound):
                mss.ModStateHandler._engine_docs(handler, ["bogus"], {})


class ErrorBodyStatusTests(unittest.TestCase):
    """`{"error": ...}` bodies no longer come back with HTTP 200 (#254 §4)."""

    def setUp(self):
        self.handler = _CapturingHandler()

    def test_missing_query_param_is_400_and_keeps_the_body_shape(self):
        with mock.patch.object(mss, "ms", _StubModState()):
            with self.assertRaises(mss.BadRequest) as ctx:
                mss.ModStateHandler._search(self.handler, {})
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("error", ctx.exception.payload)
        self.assertEqual(ctx.exception.payload["error"], "Provide ?q=search_term")

    def test_unloaded_collection_is_503(self):
        with mock.patch.object(mss, "ms", _StubModState()):
            for method, args in (
                (mss.ModStateHandler._laws, ([],)),
                (mss.ModStateHandler._events, ([], {})),
                (mss.ModStateHandler._decrees, ([],)),
            ):
                with self.subTest(method=method.__name__):
                    with self.assertRaises(mss._ServiceNotReady) as ctx:
                        method(self.handler, *args)
                    self.assertEqual(ctx.exception.status, 503)
                    self.assertIn("data not loaded", ctx.exception.payload["error"])

    def test_service_not_ready_reaches_the_wire_as_503(self):
        h = _CapturingHandler("/laws")
        with mock.patch.object(mss, "ms", _StubModState()):
            h.do_GET()
        status, body = h.last
        self.assertEqual(status, 503)
        self.assertEqual(body["error"], "Laws data not loaded")

    def test_bad_request_reaches_the_wire_as_400(self):
        h = _CapturingHandler("/search")
        with mock.patch.object(mss, "ms", _StubModState()):
            h.do_GET()
        self.assertEqual(h.last[0], 400)
        self.assertIn("error", h.last[1])

    def test_event_balance_without_a_selector_is_400(self):
        stub = _StubModState({"Events": {"ev.1": ("=", {})}})
        with mock.patch.object(mss, "ms", stub):
            with self.assertRaises(mss.BadRequest):
                mss.ModStateHandler._event_balance(self.handler, [], {})

    def test_logs_diff_without_a_backup_generation_is_404(self):
        info = types.SimpleNamespace(
            family="debug", generation=0, path="/nonexistent/debug.log",
            to_dict=lambda: {"family": "debug"},
        )
        with mock.patch("game_log_reader.list_logs", return_value=[info]):
            with self.assertRaises(mss._EndpointError) as ctx:
                mss.ModStateHandler._logs(self.handler, ["debug", "diff"], {})
        self.assertEqual(ctx.exception.status, 404)
        self.assertIn("to diff against", ctx.exception.payload["error"])

    def test_logs_debug_log_param_hides_and_isolates_trace_output(self):
        fd, path = tempfile.mkstemp(suffix=".log")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(
                "[20:00:01][jomini_effect_impl.cpp:454]: common/scripted_effects/x.txt:5: TE_X: probe line\n"
                "[20:00:01][jomini_effect_impl.cpp:2501]: State X (x1)\n"
                "Root: Country Y (2)\n"
                "[20:00:02][jomini_scriptvalue.cpp:1659]: Value of wrong type in 'common/scripted_effects/x.txt:9'. Got value of type 'none'\n"
            )
        info = types.SimpleNamespace(family="debug", generation=0, path=path,
                                     to_dict=lambda: {"family": "debug"})
        base = {"mod_only": ["false"], "dedupe": ["false"]}
        try:
            with mock.patch("game_log_reader.list_logs", return_value=[info]):
                shown = mss.ModStateHandler._logs(self.handler, ["debug"], dict(base))
                hidden = mss.ModStateHandler._logs(self.handler, ["debug"], {**base, "debug_log": ["hide"]})
                only = mss.ModStateHandler._logs(self.handler, ["debug"], {**base, "debug_log": ["only"]})
        finally:
            os.remove(path)
        self.assertEqual(shown["total"], 3)
        self.assertEqual([e["source"] for e in hidden["entries"]], ["jomini_scriptvalue.cpp:1659"])
        self.assertEqual({e["category"] for e in only["entries"]}, {"debug_log"})
        self.assertEqual(only["total"], 2)

    def test_logs_untag_a_mod_gui_context_failure_under_a_source_only_vanilla_entry(self):
        """#1269: `PdxDataFetchLocalizedData failed for '<key>'` names no file,
        so the source-only vanilla entry hid it from the canonical triage view
        even when the mod's own widget drew the key."""
        import game_log_reader
        failed = "PdxDataFetchLocalizedData failed for '{}'"
        with tempfile.TemporaryDirectory() as tmp:
            mod, install = os.path.join(tmp, "mod"), os.path.join(tmp, "install")
            files = {
                (mod, "docs/vanilla/vanilla_known_bugs.md"):
                    "## Engine noise (source-anchored)\n\n"
                    "### `pdx_gui_localize.cpp:140` — vanilla GUI loc fetch failure\n"
                    "- source: `pdx_gui_localize.cpp:140`\n\n"
                    "```\nPdxDataFetchLocalizedData failed for\n```\n",
                (mod, "docs/audits/mod_known_noise.md"): "## Entries\n",
                (mod, "docs/audits/open_issues.md"): "",
                # The mod's own widget draws a vanilla key; its override of
                # vanilla's panel draws vanilla's title and a key of the mod's.
                (mod, "gui/te_census_widgets.gui"):
                    'textbox = { text = "POPS_OVERVIEW_AVERAGE_INCOME_UPPER_LABEL" }\n',
                (mod, "gui/pops_overview.gui"):
                    'textbox = { text = "POPS_OVERVIEW_TITLE" }\ntextbox = { text = "te_panel_income" }\n',
                (mod, "localization/english/te_l_english.yml"): 'l_english:\n te_panel_income:0 "y"\n',
                (install, "game/gui/pops_overview.gui"): "",
                (tmp, "debug.log"): "".join(
                    f"[02:19:22][pdx_gui_localize.cpp:140]: {failed.format(key)}\n"
                    for key in ("POPS_OVERVIEW_AVERAGE_INCOME_UPPER_LABEL", "POPS_OVERVIEW_TITLE", "te_panel_income")),
            }
            for (root, rel), text in files.items():
                path = os.path.join(root, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            info = types.SimpleNamespace(family="debug", generation=0, path=os.path.join(tmp, "debug.log"),
                                         to_dict=lambda: {"family": "debug"})
            params = {"mod_only": ["unknown"], "vanilla_bugs": ["hide"], "mod_noise": ["hide"],
                      "dedupe": ["false"]}

            def logs(base_game, **more):
                game_log_reader._vanilla_bug_cache.clear()
                with mock.patch("game_log_reader.list_logs", return_value=[info]), \
                        mock.patch.object(mss, "mod_path", mod), \
                        mock.patch.object(mss, "base_game_path", base_game):
                    return mss.ModStateHandler._logs(self.handler, ["debug"], {**params, **more})

            shown = logs(install)
            # Vanilla's title, drawn by the override of vanilla's panel, stays
            # vanilla's. The key only the mod's loc defines is the mod's
            # whichever file draws it.
            self.assertEqual([e["message"] for e in shown["entries"]],
                             [failed.format("POPS_OVERVIEW_AVERAGE_INCOME_UPPER_LABEL"),
                              failed.format("te_panel_income")])
            self.assertNotIn("vanilla_bug_ref", shown["entries"][0])
            self.assertEqual(shown["entries"][0]["mod_gui_context"], {
                "key": "POPS_OVERVIEW_AVERAGE_INCOME_UPPER_LABEL", "files": ["gui/te_census_widgets.gui"],
                "file_count": 1, "untagged_from": "vanilla GUI loc fetch failure"})
            self.assertEqual(shown["entries"][1]["mod_gui_context"]["files"], ["gui/pops_overview.gui"])
            self.assertNotIn("mod_gui_untagging", shown)
            # No install to tell the two files apart: the vanilla key the mod's
            # widget draws stays hidden, the reply says so in every shape, and
            # the server log says it once.
            game_log_reader._mod_gui_warned.clear()
            no_install = os.path.join(tmp, "no_install")
            with self.assertLogs("mod_state_server", level="WARNING") as logged:
                limited = logs(no_install)
            self.assertEqual([e["message"] for e in limited["entries"]], [failed.format("te_panel_income")])
            self.assertEqual(limited["mod_gui_untagging"], [game_log_reader.MOD_GUI_UNTAG_NO_INSTALL])
            self.assertEqual(sum("mod GUI untagging is limited" in line for line in logged.output), 1)
            with self.assertNoLogs("mod_state_server", level="WARNING"):
                for shape in ({}, {"summary": ["true"]}, {"raw": ["true"]}, {"dedupe": ["true"]}):
                    self.assertEqual(logs(no_install, **shape)["mod_gui_untagging"],
                                     [game_log_reader.MOD_GUI_UNTAG_NO_INSTALL], shape)

    def test_loc_keys_usage_is_400_and_unknown_type_is_404(self):
        with mock.patch.object(mss, "ms", _StubModState()):
            with self.assertRaises(mss.BadRequest):
                mss.ModStateHandler._loc_keys(self.handler, ["Laws"])
            with self.assertRaises(mss._EndpointError) as ctx:
                mss.ModStateHandler._loc_keys(self.handler, ["Bogus Type", "x"])
        self.assertEqual(ctx.exception.status, 404)
        self.assertIn("known_types", ctx.exception.payload)

    def test_gui_usage_errors_are_400(self):
        with self.assertRaises(mss.BadRequest):
            mss.ModStateHandler._gui(self.handler, [], {})

    def test_modifier_grants_without_a_name_is_400(self):
        with self.assertRaises(mss.BadRequest):
            mss.ModStateHandler._modifier_grants(self.handler, [], {})

    def test_modifier_grants_with_a_malformed_name_is_400(self):
        with self.assertRaises(mss._EndpointError) as ctx:
            mss.ModStateHandler._modifier_grants(self.handler, ["Not A Modifier!"], {})
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("Invalid target name", ctx.exception.payload["error"])
        # The finder's body shape survives the status change.
        self.assertEqual(ctx.exception.payload["grants"], [])
        self.assertEqual(ctx.exception.payload["name"], "Not A Modifier!")

    def test_modifier_grants_passes_the_coverage_params_through(self):
        # #327: ?entity_types= (comma-separated, repeatable) and ?effective=.
        stub = {"name": "x", "grants": []}
        with mock.patch.object(mss, "_find_modifier_grants", return_value=stub) as find:
            mss.ModStateHandler._modifier_grants(
                self.handler, ["x"],
                {"entity_types": ["Laws, PMs", "country_ranks"], "effective": ["TRUE"],
                 "scope": ["mod"], "limit": ["7"]})
            find.assert_called_once_with(
                "x", scope="mod", limit=7,
                entity_types=["Laws", "PMs", "country_ranks"], effective=True)
            find.reset_mock()
            mss.ModStateHandler._modifier_grants(self.handler, ["x"], {})
            find.assert_called_once_with(
                "x", scope="both", limit=200, entity_types=None, effective=False)

    def test_principle_detail_lists_modifier_bags_by_name(self):
        # `/principles/<id>` shares _is_modifier_bag with /modifier-grants (it
        # used to import a fixed list that the grants rewrite removed).
        raw = ("=", {
            "member_modifier": ("=", {"target_mod": ("=", "0.2")}),
            "institution_modifier": ("=", {"target_mod": ("=", "0.1")}),
            "possible": ("=", {"target_mod": ("=", "5")}),
            "ai_weight_modifier": ("=", {"target_mod": ("=", "9")}),
        })
        with mock.patch.object(mss, "ms", _StubModState(data={"Principle Groups": {}})):
            info = mss.ModStateHandler._format_principle_detail(self.handler, "p_x", raw)
        self.assertEqual([b["block"] for b in info["modifier_blocks"]],
                         ["member_modifier", "institution_modifier"])

    def test_modifier_grants_unknown_entity_type_is_400_with_known_types(self):
        with self.assertRaises(mss._EndpointError) as ctx:
            mss.ModStateHandler._modifier_grants(
                self.handler, ["target_mod"],
                {"scope": ["mod"], "entity_types": ["Not A Type"]})
        self.assertEqual(ctx.exception.status, 400)
        self.assertIn("notatype", ctx.exception.payload["error"])
        self.assertIsInstance(ctx.exception.payload["known_types"], list)
        self.assertEqual(ctx.exception.payload["grants"], [])


class UnlocalizeFormTests(unittest.TestCase):
    """/help must describe the form the handler implements (#254 §7)."""

    def test_help_documents_the_path_form_and_mentions_q(self):
        entries = mss.ModStateHandler._help(_CapturingHandler())["get"]
        row = next(e for e in entries if e["path"].startswith("/unlocalize/"))
        self.assertEqual(row["path"], "/unlocalize/<text>")
        self.assertIn("?q=", row["desc"])

    def test_help_documents_the_local_only_gate(self):
        help_body = mss.ModStateHandler._help(_CapturingHandler())
        self.assertIn("403", help_body["access"])

    def test_handler_accepts_both_forms(self):
        stub = _StubModState(localization={"law_monarchy": "Monarchy"})
        handler = _CapturingHandler()
        with mock.patch.object(mss, "ms", stub):
            by_path = mss.ModStateHandler._unlocalize(handler, ["Monarchy"], {})
            by_query = mss.ModStateHandler._unlocalize(handler, [], {"q": ["Monarchy"]})
        self.assertEqual(by_path, by_query)
        self.assertEqual(by_path["keys"], ["law_monarchy"])

    def test_no_text_is_400(self):
        handler = _CapturingHandler()
        with mock.patch.object(mss, "ms", _StubModState()):
            with self.assertRaises(mss.BadRequest):
                mss.ModStateHandler._unlocalize(handler, [], {})


class ClientErrorReportingTests(unittest.TestCase):
    """mod_state_client prints the status + body instead of "not running" (#254 §5)."""

    def _http_error(self, code, body):
        return HTTPError(
            "http://127.0.0.1:8950/laws", code, "Service Unavailable",
            {}, io.BytesIO(body),
        )

    def test_http_error_prints_status_and_body(self):
        err = self._http_error(503, b'{"error": "Laws data not loaded"}')
        stderr = io.StringIO()
        with mock.patch.object(mod_state_client, "urlopen", side_effect=err),                 mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as ctx:
                mod_state_client.query("laws")
        self.assertEqual(ctx.exception.code, 1)
        out = stderr.getvalue()
        self.assertIn("HTTP 503", out)
        self.assertIn("Laws data not loaded", out)
        self.assertNotIn("not running", out)

    def test_connection_error_keeps_the_not_running_message(self):
        from urllib.error import URLError as _URLError
        stderr = io.StringIO()
        with mock.patch.object(mod_state_client, "urlopen",
                               side_effect=_URLError("Connection refused")),                 mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as ctx:
                mod_state_client.query("laws")
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("not running", stderr.getvalue())

    def test_non_json_error_body_is_still_printed(self):
        err = self._http_error(403, b"Forbidden: non-local Host header")
        stderr = io.StringIO()
        with mock.patch.object(mod_state_client, "urlopen", side_effect=err),                 mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit):
                mod_state_client.query("status")
        self.assertIn("non-local Host header", stderr.getvalue())



class MovementEndpointTests(unittest.TestCase):
    """GET /movements and /movement-stances through do_GET (#838), on the
    test_movement_stances fixture."""

    def setUp(self):
        from test_movement_stances import _state
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name, value in (("ms", _state(tmp.name)), ("mod_path", tmp.name)):
            patch = mock.patch.object(mss, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        # The handler reads carriers from gen_law_consistency.py under mod_path.
        patch = mock.patch("ideology_lawgroup_audit.carrier_laws", return_value={"law_carrier"})
        patch.start()
        self.addCleanup(patch.stop)

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_movement_list_and_detail(self):
        status, body = self.get("/movements")
        self.assertEqual(status, 200)
        rows = {r["id"]: r for r in body}
        self.assertEqual(rows["movement_modernizer"]["alternate_ideologies"], ["ideology_modern_2"])
        status, body = self.get("/movements/movement_pacifist")
        self.assertEqual(status, 200)
        self.assertEqual(body["tech_gate"], ["anti_war_movement", "doubly_negated", "pacifism"])
        self.assertIn("raw", body)
        self.assertEqual(self.get("/movements/movement_nope")[0], 404)

    def test_stances_by_lawgroup_and_by_law_agree(self):
        status, by_group = self.get("/movement-stances?lawgroup=lawgroup_rules_of_war")
        self.assertEqual(status, 200)
        status, by_law = self.get("/movement-stances?law=law_total_war")
        self.assertEqual(status, 200)
        self.assertEqual(by_group, by_law)
        self.assertEqual(by_group["unbacked_laws"], ["law_humane_war"])
        self.assertEqual(by_group["carriers"], ["law_carrier"])

    def test_comparative_mode(self):
        status, body = self.get(
            "/movement-stances?lawgroup=lawgroup_rules_of_war&mode=comparative&current=law_total_war")
        self.assertEqual(status, 200)
        self.assertEqual(body["current"], "law_total_war")
        self.assertTrue(all("backs" in r for r in body["movements"]))

    def test_bad_requests(self):
        for path, status in (
            ("/movement-stances", 400),
            ("/movement-stances?lawgroup=lawgroup_rules_of_war&law=law_total_war", 400),
            ("/movement-stances?lawgroup=lawgroup_rules_of_war&mode=comparative", 400),
            ("/movement-stances?lawgroup=lawgroup_rules_of_war&mode=other&current=law_total_war", 400),
            ("/movement-stances?lawgroup=lawgroup_rules_of_war&current=law_privacy_a", 400),
            ("/movement-stances?lawgroup=lawgroup_nope", 404),
            ("/movement-stances?law=law_nope", 404),
            ("/movement-stances/other", 404),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], status)

    def test_standing(self):
        status, body = self.get("/movement-stances/standing")
        self.assertEqual(status, 200)
        self.assertEqual(set(body), {"made_by_the_mod", "vanilla", "unknown_technologies"})

    def test_gaps(self):
        status, body = self.get("/movement-stances/gaps")
        self.assertEqual(status, 200)
        self.assertEqual([r["lawgroup"] for r in body["lawgroups_without_stance"]],
                         ["lawgroup_privacy"])


class StateAdjacencyRouteTests(unittest.TestCase):
    """GET /state-adjacency through do_GET (#2420), on the committed snapshots."""

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_a_split_region_answers_for_each_owner_s_part(self):
        status, body = self.get("/state-adjacency?region=ulster&owner=gbr")
        self.assertEqual(status, 200)
        self.assertIn("STATE_LEINSTER|GBR", json.dumps(body))
        self.assertEqual(self.get("/state-adjacency?region=STATE_ULSTER&level=region")[0], 200)

    def test_bad_requests(self):
        for path, status in (
            ("/state-adjacency", 400),
            ("/state-adjacency?region=STATE_ULSTER&level=other", 400),
            ("/state-adjacency?region=STATE_ULSTER&owner=GBR&level=region", 400),
            ("/state-adjacency?region=STATE_NOPE", 404),
            ("/state-adjacency?region=STATE_ULSTER&owner=ZZZ", 404),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], status)


class ExternalModOverlapEndpointTests(unittest.TestCase):
    """GET /external-mod-overlap through do_GET (#1170), on
    test_external_mod_overlap's two fake mods."""

    def setUp(self):
        import external_mod_overlap as emo
        import test_external_mod_overlap as temo
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ours, self.theirs = temo.build_fake_mods(tmp.name)
        self.missing = os.path.join(tmp.name, "missing")
        self.empty = os.path.join(tmp.name, "empty")
        os.makedirs(self.empty)
        vanilla = emo.VanillaIndex(keys=temo.FAKE_VANILLA)
        for patch in (mock.patch.object(mss, "mod_path", self.ours),
                      mock.patch.object(mss, "_overlap_vanilla_index", return_value=vanilla)):
            patch.start()
            self.addCleanup(patch.stop)

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_report(self):
        status, body = self.get(f"/external-mod-overlap?path={quote(self.theirs)}")
        self.assertEqual(status, 200)
        self.assertEqual(body["mod_name"], "Fake Pop Mod")
        verdicts = {c["key"]: c["verdict"] for c in body["key_collisions"]}
        # law_a: our plain REPLACE outlasts their TRY_REPLACE (#1185, probe round 5).
        self.assertEqual(verdicts, {"law_a": "theirs_wiped", "great_power": "both_merge",
                                    "state_turmoil": "both_merge",
                                    "decree_x": "depends_on_playset"})
        self.assertNotIn("trace", body["key_collisions"][0])
        self.assertEqual([p["path"] for p in body["path_collisions"]][0],
                         "common/decrees/modified.txt")
        status, body = self.get(f"/external-mod-overlap?path={quote(self.theirs)}&trace=true")
        self.assertEqual(status, 200)
        self.assertIn("trace", body["key_collisions"][0])

    def test_errors(self):
        for path, status in (
            ("/external-mod-overlap", 400),
            (f"/external-mod-overlap?path={quote(self.missing)}", 400),
            (f"/external-mod-overlap?path={quote(self.empty)}", 400),
            (f"/external-mod-overlap?path={quote(self.ours)}", 400),
            (f"/external-mod-overlap?path={quote(self.theirs)}&trace=maybe", 400),
            (f"/external-mod-overlap/extra?path={quote(self.theirs)}", 404),
        ):
            with self.subTest(path=path):
                status_got, body = self.get(path)
                self.assertEqual(status_got, status)
                self.assertIn("error", body)

    def test_a_full_reload_drops_the_vanilla_index(self):
        mss._overlap_vanilla_cache["x"] = object()
        self.addCleanup(mss._overlap_vanilla_cache.clear)
        with mock.patch.object(mss, "_choose_vanilla_source",
                               side_effect=RuntimeError("stop after the cache step")):
            with self.assertRaises(RuntimeError):
                mss._load_mod_state()
        self.assertEqual(mss._overlap_vanilla_cache, {})


class ExternalModStateEndpointTests(unittest.TestCase):
    """GET /external-mod-overlap/state through do_GET (#1184), on
    test_external_mod_overlap's layered-state fixture."""

    def setUp(self):
        import external_mod_overlap as emo
        import test_external_mod_overlap as temo
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        game, self.ours, self.theirs = temo.build_fake_layer_mods(tmp.name)
        fake_ms = temo.fake_layer_mod_state(game, self.ours)
        vanilla = emo.VanillaIndex(game_common=game, snapshot_dir=None)
        for patch in (mock.patch.object(mss, "mod_path", self.ours),
                      mock.patch.object(mss, "ms", fake_ms),
                      mock.patch.object(mss, "_overlap_vanilla_index", return_value=vanilla),
                      mock.patch.dict(mss._overlap_state_cache, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)
        self.q = f"path={quote(self.theirs)}"

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_summary_type_and_key(self):
        status, body = self.get(f"/external-mod-overlap/state?{self.q}")
        self.assertEqual(status, 200)
        self.assertFalse(body["cached"])
        self.assertIn("Laws", [t["entity_type"] for t in body["entity_types"]])
        status, body = self.get(f"/external-mod-overlap/state/laws?{self.q}")
        self.assertEqual(status, 200)
        self.assertTrue(body["cached"])
        self.assertEqual(body["entity_type"], "Laws")
        self.assertIn({"key": "te_law", "status": "changed"}, body["keys"])
        status, body = self.get(f"/external-mod-overlap/state/Laws/te_law?{self.q}")
        self.assertEqual(status, 200)
        self.assertEqual(body["value"][1]["modifier"][1]["b_add"], ["=", "2"])
        status, body = self.get(f"/external-mod-overlap/state/Laws/te_law?{self.q}&refresh=true")
        self.assertFalse(body["cached"])

    def test_errors(self):
        for path, status in (
            ("/external-mod-overlap/state", 400),
            (f"/external-mod-overlap/state?path={quote(self.ours)}", 400),
            (f"/external-mod-overlap/state?{self.q}&refresh=maybe", 400),
            (f"/external-mod-overlap/state/NoSuchType?{self.q}", 404),
            (f"/external-mod-overlap/state/Laws/law_missing?{self.q}", 404),
            (f"/external-mod-overlap/state/Laws/te_law/extra?{self.q}", 404),
        ):
            with self.subTest(path=path):
                status_got, body = self.get(path)
                self.assertEqual(status_got, status)
                self.assertIn("error", body)

    def test_a_reload_drops_the_layered_states(self):
        mss._overlap_state_cache["x"] = object()
        # No cached vanilla loc: mod_only falls back to a full load, which
        # stops at the patched raise before any file is read or written.
        with mock.patch.object(mss, "_VANILLA_LOC_CACHE", None), \
                mock.patch.object(mss, "_choose_vanilla_source",
                                  side_effect=RuntimeError("stop after the cache step")):
            with self.assertRaises(RuntimeError):
                mss._load_mod_state(mod_only=True)
        self.assertEqual(mss._overlap_state_cache, {})

    def test_the_post_load_reparse_drops_the_layered_states(self):
        mss._overlap_state_cache["x"] = object()
        stub = mock.Mock()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(mss, "_VANILLA_LOC_CACHE", None), \
                mock.patch.object(mss, "mod_path", tmp):
            self.assertIsNone(mss._reparse_mod_after_writes(stub))
        stub.reload_mod.assert_called_once()
        self.assertEqual(mss._overlap_state_cache, {})


class OverlapVanillaIndexTests(unittest.TestCase):
    """_overlap_vanilla_index follows the vanilla the server parsed (#1184)."""

    def test_a_stale_snapshot_keeps_the_vanilla_index_on_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "game", "common"))
            with mock.patch.object(mss, "base_game_path", tmp), \
                    mock.patch.dict(mss._overlap_vanilla_cache, clear=True):
                for source, uses_game in (
                    ({"kind": "vanilla_parsed", "freshness": {"fresh": False}}, False),
                    ({"kind": "vanilla_parsed", "freshness": {"fresh": True}}, True),
                    ({"kind": "game_files"}, True),
                ):
                    with self.subTest(source=source), \
                            mock.patch.object(mss, "_vanilla_source", source):
                        index = mss._overlap_vanilla_index()
                        self.assertEqual(index.game_common is not None, uses_game)


class PmEmploymentEndpointTests(unittest.TestCase):
    """GET /pm-employment through do_GET (#990), on test_pm_employment_audit's
    fixture."""

    def setUp(self):
        from test_pm_employment_audit import EmploymentCombinationTests
        fx = EmploymentCombinationTests()
        fx.setUp()
        stub = _StubModState(data={"Buildings": fx.buildings, "PM Groups": fx.pmgs,
                                   "PMs": fx.pms})
        patch = mock.patch.object(mss, "ms", stub)
        patch.start()
        self.addCleanup(patch.stop)

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_building_and_select(self):
        status, body = self.get("/pm-employment/building_x")
        self.assertEqual(status, 200)
        self.assertEqual(body["combinations"], 12)
        status, body = self.get("/pm-employment/building_x?select=pm_ai_managed_*&bucket=unscaled")
        self.assertEqual(status, 200)
        self.assertEqual(body["combinations"], 5)
        self.assertEqual(body["buckets"], ["unscaled"])
        self.assertEqual(body["select_matched"], ["pm_ai_managed_x"])

    def test_cross_building_select(self):
        status, body = self.get("/pm-employment?select=pm_low,pm_ai_managed_x")
        self.assertEqual(status, 200)
        self.assertEqual([b["building"] for b in body["buildings"]],
                         ["building_x", "building_y"])
        self.assertEqual(body["select_unmatched"], [])

    def test_errors(self):
        for path, status in (
            ("/pm-employment", 400),
            ("/pm-employment/building_x?bucket=other", 400),
            ("/pm-employment/building_x?limit=x", 400),
            ("/pm-employment/building_x?select=pm_nope", 400),
            ("/pm-employment/building_nope", 404),
            ("/pm-employment/building_x/extra", 404),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], status)


class VariableUsageEndpointTests(unittest.TestCase):
    """GET /variable-usage through do_GET (#973), on test_variable_usage's
    fixture."""

    def setUp(self):
        import test_variable_usage as tvu
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tvu._write(tmp.name, "common/scripted_effects/te_ops_effects.txt", tvu.EFFECTS)
        tvu._write(tmp.name, "common/scripted_triggers/te_ops_triggers.txt", tvu.TRIGGERS)
        tvu._write(tmp.name, "gui/te_ops.gui", tvu.GUI)
        for name, value in (("mod_path", tmp.name), ("_variable_usage_cache", None)):
            patch = mock.patch.object(mss, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_name_and_filters(self):
        status, body = self.get("/variable-usage/te_ops")
        self.assertEqual(status, 200)
        self.assertEqual(body["summary"]["iterations"], 4)
        self.assertIn("gui_GetList", [s["op"] for s in body["sites"]])
        status, body = self.get("/variable-usage/te_ops?store=global")
        self.assertEqual([s["op"] for s in body["sites"]], ["every_in_global_list"])
        status, body = self.get("/variable-usage/te_ops?unfiltered_by=te_op_is_hostile")
        self.assertEqual(status, 200)
        self.assertEqual(body["unfiltered_by"]["wrappers"], ["te_op_is_wrapped"])
        self.assertEqual(sorted(s["line"] for s in body["sites"]), [13, 28])

    def test_patterns_toggle(self):
        self.assertEqual(self.get("/variable-usage/te_steel_stock")[0], 200)
        self.assertEqual(self.get("/variable-usage/te_steel_stock?patterns=false")[0], 404)

    def test_names_listing(self):
        status, body = self.get("/variable-usage?prefix=te_ops&kind=list")
        self.assertEqual(status, 200)
        self.assertEqual([r["name"] for r in body["names"]], ["te_ops"])

    def test_index_cached_per_generation(self):
        self.get("/variable-usage/te_ops")
        first = mss._variable_usage_cache[1]
        self.get("/variable-usage/te_ops_count")
        self.assertIs(mss._variable_usage_cache[1], first)
        with mock.patch.object(mss, "_call_index_generation", mss._call_index_generation + 1):
            self.get("/variable-usage/te_ops")
            self.assertIsNot(mss._variable_usage_cache[1], first)

    def test_errors(self):
        for path, status in (
            ("/variable-usage/te_nothing", 404),
            ("/variable-usage/te_ops/extra", 404),
            ("/variable-usage/te_ops?kind=other", 400),
            ("/variable-usage/te_ops?store=other", 400),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], status)


class LocAccessorsEndpointTests(unittest.TestCase):
    """GET /loc-accessors through do_GET (#1246), on test_loc_accessor_usage's
    fixture."""

    def setUp(self):
        import test_loc_accessor_usage as tlau
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tlau._write(tmp.name, "game/gui/panel.gui", 'text = "[PoliticalLobby.GetName]"\n')
        self.loc = dict(tlau.LOC)
        for target, name, value in (
            (mss, "_VANILLA_LOC_CACHE", self.loc),
            (mss, "_loc_accessor_cache", None),
            (mss, "ms", None),
            (mss, "base_game_path", tmp.name),
        ):
            patch = mock.patch.object(target, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(mss.loc_accessor_usage, "load_catalog",
                                  return_value=tlau.CATALOG)
        patch.start()
        self.addCleanup(patch.stop)

    def get(self, path):
        handler = _CapturingHandler(path)
        handler.do_GET()
        return handler.last

    def test_type_lookup(self):
        status, body = self.get("/loc-accessors/PoliticalLobby")
        self.assertEqual(status, 200)
        self.assertEqual(body["type"], "political_lobby")
        self.assertEqual(body["scope_accessor"], "SCOPE.sPoliticalLobby")
        self.assertTrue(body["gui_scanned"])
        names = {a["name"]: a for a in body["accessors"]}
        self.assertEqual(names["GetName"]["contexts"], {"events": 2, "gui": 1, "ui": 1})
        self.assertEqual(names["GetMembersDesc"]["contexts"], {"notification": 1})
        self.assertEqual(self.get("/loc-accessors/political_lobby")[1]["type"], "political_lobby")

    def test_context_min_uses_and_examples(self):
        status, body = self.get("/loc-accessors/PoliticalLobby?context=notification")
        self.assertEqual(status, 200)
        self.assertEqual([a["name"] for a in body["accessors"]], ["GetMembersDesc"])
        body = self.get("/loc-accessors/PoliticalLobby?min_uses=4")[1]
        self.assertEqual([a["name"] for a in body["accessors"]], ["GetName"])
        body = self.get("/loc-accessors/PoliticalLobby?examples=0")[1]
        self.assertTrue(all(a["examples"] == [] for a in body["accessors"]))
        body = self.get("/loc-accessors/PoliticalLobby?examples=1")[1]
        self.assertTrue(all(len(a["examples"]) <= 1 for a in body["accessors"]))

    def test_listing(self):
        status, body = self.get("/loc-accessors")
        self.assertEqual(status, 200)
        self.assertIn("PoliticalLobby", [t["name"] for t in body["types"]])
        self.assertIn("gui", body["contexts"])

    def test_index_is_kept_until_vanilla_loc_is_replaced(self):
        self.get("/loc-accessors/PoliticalLobby")
        first = mss._loc_accessor_cache[1]
        self.get("/loc-accessors/Country")
        self.assertIs(mss._loc_accessor_cache[1], first)
        # A mod-only reload bumps the call-index generation and keeps the loc.
        with mock.patch.object(mss, "_call_index_generation", mss._call_index_generation + 1):
            self.get("/loc-accessors/Country")
        self.assertIs(mss._loc_accessor_cache[1], first)
        # A full load replaces the vanilla loc object.
        with mock.patch.object(mss, "_VANILLA_LOC_CACHE", dict(self.loc)):
            self.get("/loc-accessors/Country")
            self.assertIsNot(mss._loc_accessor_cache[1], first)

    def test_unknown_type_is_404_with_suggestions(self):
        status, body = self.get("/loc-accessors/PoliticalLobbi")
        self.assertEqual(status, 404)
        self.assertIn("PoliticalLobby", body["did_you_mean"])

    def test_errors(self):
        for path, status in (
            ("/loc-accessors/PoliticalLobby/extra", 404),
            ("/loc-accessors/PoliticalLobby?context=nonsense", 400),
            ("/loc-accessors/PoliticalLobby?examples=x", 400),
            ("/loc-accessors/PoliticalLobby?min_uses=x", 400),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], status)

    def test_not_ready_before_the_first_load(self):
        with mock.patch.object(mss, "_VANILLA_LOC_CACHE", None):
            status, body = self.get("/loc-accessors/PoliticalLobby")
        self.assertEqual(status, 503)
        self.assertIn("Localization", body["error"])


if __name__ == "__main__":
    unittest.main()
