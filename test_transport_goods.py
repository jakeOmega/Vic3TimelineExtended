"""Transport goods (#1050): transportation is all movement inside a state,
merchant marine movement between markets.

The classification lives in scripts/generators/convert_transport_goods.py;
these tests read the same tables, so the construction fallback
(CONSTRUCTION_GOOD = "merchant_marine" plus a rerun) keeps them passing.
Design: docs/superpowers/archive/specs/2026-10-21-transport-goods-design.md.
"""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import convert_transport_goods as ctg  # noqa: E402


def _pm(name, body):
    return f"{name} = {{\n\tbuilding_modifiers = {{\n\t\tworkforce_scaled = {{\n{body}\t\t}}\n\t}}\n}}\n"


INFRASTRUCTURE_PMS = ctg.RAILWAY_BASE_PMS | {
    "pm_vactrain_freight", "pm_vactrain_freight_principle_transport_3", "pm_bullet_trains", "pm_maglev_trains", "pm_vactrains",
    "pm_basic_port", "pm_industrial_port", "pm_modern_port",
    "pm_container_ports", "pm_global_ports", "pm_magnetic_drive_ports",
}


def _sub(text, key):
    """The body of the first `key = { ... }` block in `text`, or "" if none."""
    m = re.search(r"\b" + key + r"\s*=\s*\{", text)
    if not m:
        return ""
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def _blocks(rel):
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    lines = text.split("\n")
    return {name: "\n".join(lines[lo:hi]) for name, (lo, hi) in ctg.pm_blocks(text).items()}


class TestConvert(unittest.TestCase):
    def test_bom_and_first_pm(self):
        text = "﻿﻿" + _pm("pm_a", "\t\t\tgoods_input_merchant_marine_add = 3   # Price: 50\n")
        out = ctg.convert(text)
        self.assertTrue(out.startswith("﻿"))
        self.assertFalse(out.startswith("﻿﻿"))
        self.assertIn("\t\t\tgoods_input_transportation_add = 5\n", out)
        self.assertNotIn("merchant_marine", out)

    def test_merges_into_existing_input(self):
        out = ctg.convert(_pm("pm_department_stores", "\t\t\tgoods_input_merchant_marine_add = 0.5\n"
                                                      "\t\t\tgoods_input_transportation_add = 3\n"))
        self.assertEqual(re.findall(r"goods_input_\w+_add = [0-9.]+", out), ["goods_input_transportation_add = 4"])

    def test_trade_keeps_merchant_marine(self):
        text = _pm("pm_trade_center_trade_quantity_advanced_1", "\t\t\tgoods_input_merchant_marine_add = 8\n")
        self.assertEqual(ctg.convert(text), text)

    def test_only_listed_producers_convert(self):
        rail = ctg.convert(_pm("pm_autonomous_trains", "\t\t\tgoods_output_merchant_marine_add = 80\n"))
        self.assertIn("goods_output_transportation_add = 133.5", rail)
        port = _pm("pm_global_ports", "\t\t\tgoods_output_merchant_marine_add = 95\n")
        self.assertEqual(ctg.convert(port), port)

    def test_construction_round_trip(self):
        for qty in ("0.5", "3", "10", "20", "25"):
            with self.subTest(qty=qty):
                text = _pm("pm_steel_frame_buildings", f"\t\t\tgoods_input_merchant_marine_add = {qty}\n")
                there = ctg.convert(text, "transportation")
                self.assertIn("goods_input_transportation_add", there)
                back = ctg.convert(there, "merchant_marine")
                self.assertEqual(float(re.search(r"merchant_marine_add = ([0-9.]+)", back).group(1)), float(qty))


class TestLiveFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = {}
        for rel in ctg.FILES:
            cls.blocks.update(_blocks(rel))

    def test_single_bom(self):
        for rel in ctg.FILES:
            with self.subTest(file=rel):
                raw = (ROOT / rel).read_bytes()
                self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
                self.assertFalse(raw.startswith(b"\xef\xbb\xbf\xef\xbb\xbf"))

    def test_no_stray_merchant_marine_consumers(self):
        allowed = set(ctg.KEEP_MM_INPUT)
        if ctg.CONSTRUCTION_GOOD == "merchant_marine":
            allowed |= ctg.CONSTRUCTION_PMS
        stray = sorted(n for n, b in self.blocks.items() if "goods_input_merchant_marine_add" in b and n not in allowed)
        self.assertEqual(stray, [])

    def test_no_merchant_marine_input_in_other_pm_files(self):
        # The converter and the test above only see FILES, and only blocks
        # pm_blocks parses; a raw scan catches a consumer anywhere else.
        for path in sorted((ROOT / "common" / "production_methods").glob("*.txt")):
            if path.relative_to(ROOT).as_posix() in ctg.FILES:
                continue
            with self.subTest(file=path.name):
                text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
                self.assertNotIn("goods_input_merchant_marine_add", text)

    def test_raw_count_matches_parsed_blocks(self):
        # Every merchant marine input line in FILES sits in a block pm_blocks
        # found, so none escaped the conversion unparsed.
        for rel in ctg.FILES:
            with self.subTest(file=rel):
                text = re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))
                raw = len(re.findall(r"\bgoods_input_merchant_marine_add\b", text))
                parsed = sum(re.sub(r"#[^\n]*", "", b).count("goods_input_merchant_marine_add") for b in _blocks(rel).values())
                self.assertEqual(raw, parsed)

    def test_construction_buys_the_configured_good(self):
        for name in sorted(ctg.CONSTRUCTION_PMS):
            with self.subTest(pm=name):
                self.assertIn(f"goods_input_{ctg.CONSTRUCTION_GOOD}_add", self.blocks[name])

    def test_infrastructure_per_level(self):
        # An unstaffed or loss-making railway or port still supplies its
        # network, so no AI subsidy is needed to keep infrastructure up.
        for name in sorted(INFRASTRUCTURE_PMS):
            with self.subTest(pm=name):
                state = _sub(self.blocks[name], "state_modifiers")
                self.assertNotIn("state_infrastructure_add", _sub(state, "workforce_scaled"))
                self.assertIn("state_infrastructure_add", _sub(state, "level_scaled"))

    def test_every_railway_method_has_a_joint_variant(self):
        # The Transportation Infrastructure principle's railway bonus ended at Diesel until 2026-12-29.
        groups = (ROOT / "common/production_method_groups/extra_pm_groups.txt").read_text(encoding="utf-8-sig")
        listed = _sub(groups[groups.index("INJECT:pmg_base_building_railway"):], "production_methods").split()
        later = [m for m in listed if not m.endswith("_principle_transport_3")]
        self.assertIn("pm_vactrain_freight", later)
        codes_text = (ROOT / "common/script_values/te_construction_market_current_values.txt").read_text(encoding="utf-8-sig")
        codes = {m: int(n) for m, n in re.findall(
            r"has_active_production_method = (\S+) \}\s*add = (\d+)", codes_text)}
        for base in ["pm_steam_trains", "pm_electric_trains", "pm_diesel_trains"] + later:
            joint = base + "_principle_transport_3"
            with self.subTest(pm=base):
                a, b = self.blocks[base], self.blocks[joint]
                self.assertIn(f"replacement_if_valid = {joint}\n", a)
                self.assertNotIn("replacement_if_valid", b)
                self.assertIn("is_hidden_when_unavailable = yes", b)
                self.assertEqual(_sub(b, "unlocking_principles").split(),
                                 [f"principle_transport_{n}" for n in (3, 4, 5)])
                for key in ("unlocking_technologies", "disallowing_laws"):
                    self.assertEqual(_sub(a, key).split(), _sub(b, key).split())
                staff = r"building_employment_\w+_add = \d+"
                self.assertEqual(re.findall(staff, a), re.findall(staff, b))
                for key in ("goods_output_transportation_add", "state_infrastructure_add"):
                    self.assertGreater(self._value(joint, key), self._value(base, key))
                # the free swap is read off a difference of exactly 10
                self.assertEqual(codes[joint] - codes[base], 10)
        self.assertEqual(len(set(codes.values())), len(codes))
        for joint in (m + "_principle_transport_3" for m in later):
            self.assertIn(joint, listed)

    def test_converted_producers(self):
        for name in sorted(ctg.MM_OUTPUT_TO_TRANSPORTATION):
            with self.subTest(pm=name):
                self.assertNotIn("goods_output_merchant_marine_add", self.blocks[name])
                self.assertIn("goods_output_transportation_add", self.blocks[name])

    def _value(self, name, key):
        """The sum of a method's `key = N` lines (key is a regex). A method the
        mod doesn't define is read from vanilla_parsed/, so a vanilla patch to
        it is checked once the snapshot is rebuilt. pm_road_carts is the mod's
        INJECT, which is the whole method: vanilla's is empty."""
        if name in self.blocks:
            body = re.sub(r"#[^\n]*", "", self.blocks[name])
            return sum(float(v) for v in re.findall(r"\b" + key + r"\s*=\s*(-?[\d.]+)", body))
        if not hasattr(type(self), "vanilla_pms"):
            type(self).vanilla_pms = json.loads((ROOT / "vanilla_parsed" / "common" / "pms.json").read_text(encoding="utf-8"))
        text = json.dumps(self.vanilla_pms[name])
        return sum(float(v) for v in re.findall(r'"' + key + r'": \["=", "(-?[\d.]+)"\]', text))

    def test_mine_and_plantation_transport_tiers_ascend(self):
        # Each tier buys more transportation and needs fewer workers than the
        # one before it, so Partial Bulk Transport sits between Road Carts and
        # Rail, vanilla's rail methods (owner, 2026-11-07). The 1.9 update
        # wrote the mod's rail tiers' 5 Merchant Marine as 0.50, which left
        # Partial Bulk dearer than Rail for 17 months (transport_goods.md,
        # "Mine and plantation transport tiers").
        value = self._value
        for rail in ("pm_rail_transport_mine", "pm_steam_rail_transport"):
            tiers = ["pm_road_carts", "pm_partial_bulk_transport", rail]
            if rail == "pm_rail_transport_mine":
                tiers.append("pm_rail_transport_mine_infrastructure_4")
            bought = [value(t, "goods_input_transportation_add") for t in tiers]
            staff = [value(t, r"building_employment_\w+_add") for t in tiers]
            with self.subTest(tiers=tiers):
                self.assertEqual(bought, sorted(set(bought)), "transportation must rise tier by tier")
                self.assertEqual(staff, sorted(set(staff), reverse=True), "staff must fall tier by tier")

    def test_later_tiers_buy_no_less_transportation(self):
        # The 1.9 update's 10 -> 0.50 slip left these ladders buying less
        # transportation at a later tier than an earlier one, which nothing
        # caught for 17 months (transport_goods.md, "The 1.9 slip").
        ladders = [
            ["pm_wooden_buildings", "pm_iron_frame_buildings", "pm_steel_frame_buildings",
             "pm_arc_welded_buildings", "pm_reinforced_concrete_buildings"],
            ["pm_continuous_processing", "pm_advanced_process_control",
             "pm_distributed_control_systems", "pm_ai_managed_chemical_plant"],
            ["pm_continuous_processing", "pm_advanced_process_control_explosives_factory",
             "pm_distributed_control_systems_explosives_factory", "pm_ai_managed_explosives_factory"],
            ["pm_power_centralized_control_systems", "pm_power_integrated_smart_systems", "pm_ai_managed_power_plant"],
            ["pm_department_stores", "pm_shopping_malls", "pm_e-commerce",
             "pm_drone_delivery_systems", "pm_robotic_service_providers"],
            ["pm_automated_assembly_lines", "pm_cleanroom_fabs", "pm_ai_managed_fab"],
        ]
        for variant in ("_reactor", "_aneutronic", "_hydro"):
            ladders.append(["pm_power_centralized_control_systems", "pm_power_integrated_smart_systems",
                            "pm_ai_managed_power_plant" + variant])

        for ladder in ladders:
            with self.subTest(ladder=ladder):
                amounts = [self._value(t, "goods_input_transportation_add") for t in ladder]
                self.assertEqual(amounts, sorted(amounts), dict(zip(ladder, amounts)))


if __name__ == "__main__":
    unittest.main()
