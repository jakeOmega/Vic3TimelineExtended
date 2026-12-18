"""/state-traits (#2487): a trait after the mod's INJECTs, and the state
regions that carry it, without a game install."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import mod_state_server as mss
import vanilla_parsed
from mod_state import VANILLA_COMMON_DIRS, ModState

REPO = os.path.dirname(os.path.abspath(__file__))
VANILLA = """
state_trait_cold = {
	icon = "gfx/cold.dds"
	disabling_technologies = { "heating" }
	modifier = {
		state_migration_pull_mult = -0.5
		state_construction_mult = -0.2
	}
}
state_trait_peaks = {
	icon = "gfx/peaks.dds"
	modifier = { state_infrastructure_mult = -0.1 }
	technology_modifier = {
		technologies = { dynamite }
		modifier = { state_construction_mult = 0.05 }
	}
}
"""
MOD = """
INJECT:state_trait_cold = {
	modifier = {
		state_migration_pull_mult = 0.5
		state_construction_mult = 0.1
	}
}
state_trait_ore = {
	icon = "gfx/ore.dds"
	modifier = { building_iron_mine_throughput_add = 0.2 }
}
"""
STATE_REGIONS = """
STATE_NORTH = { provinces = { "x0000A1" } traits = { "state_trait_cold" "state_trait_peaks" } }
STATE_SOUTH = { provinces = { "x0000B1" } traits = { "state_trait_ore" "state_trait_gone" } }
STATE_EAST = { provinces = { "x0000C1" } traits = { state_trait_cold } }
"""


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class StateTraitEndpointTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        base, mod = root / "install", root / "mod"
        _write(base / "game/common/state_traits/00.txt", VANILLA)
        _write(mod / "common/state_traits/te.txt", MOD)
        _write(mod / "map_data/state_regions/00.txt", STATE_REGIONS)
        base_dirs = {"State Traits": str(base / "game/common/state_traits")}
        mod_dirs = {"State Traits": str(mod / "common/state_traits")}
        state = ModState(base_dirs, mod_dirs)
        state.localization = {"state_trait_cold": "Cold"}
        for name, value in dict(ms=state, mod_path=str(mod), base_game_path=str(base),
                                mod_paths=mod_dirs, base_game_paths=base_dirs,
                                _vanilla_source={"kind": "game_files"}).items():
            p = mock.patch.object(mss, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.handler = object.__new__(mss.ModStateHandler)

    def request(self, path):
        self.handler.path = path
        self.handler._local_request_ok = mock.Mock(return_value=True)
        self.handler._respond_json = mock.Mock()
        self.handler.do_GET()
        args = self.handler._respond_json.call_args.args
        json.dumps(args[0])
        return (args[1] if len(args) > 1 else 200), args[0]

    def test_an_injected_trait_shows_the_merged_modifier_beside_vanillas(self):
        status, body = self.request("/state-traits/state_trait_cold")
        self.assertEqual(status, 200)
        self.assertEqual(body["source"], "modified")
        self.assertEqual(body["localized"], "Cold")
        # The INJECT's lines sum with vanilla's; float noise is rounded off.
        self.assertEqual(body["modifier"], {"state_migration_pull_mult": 0.0, "state_construction_mult": -0.1})
        self.assertEqual(body["vanilla_modifier"],
                         {"state_migration_pull_mult": -0.5, "state_construction_mult": -0.2})
        self.assertEqual(body["disabling_technologies"], ["heating"])
        self.assertEqual(body["mod_files"], ["common/state_traits/te.txt"])
        # Quoted or bare in the region's traits list.
        self.assertEqual(body["state_regions"], ["STATE_EAST", "STATE_NORTH"])

    def test_a_technology_modifier_is_kept_apart_from_the_base_modifier(self):
        status, body = self.request("/state-traits/state_trait_peaks")
        self.assertEqual((status, body["source"]), (200, "vanilla"))
        self.assertEqual(body["modifier"], {"state_infrastructure_mult": -0.1})
        self.assertEqual(body["technology_modifier"],
                         [{"technologies": ["dynamite"], "modifier": {"state_construction_mult": 0.05}}])
        self.assertNotIn("vanilla_modifier", body)
        self.assertNotIn("mod_files", body)

    def test_the_mods_own_trait(self):
        status, body = self.request("/state-traits/state_trait_ore")
        self.assertEqual((status, body["source"], body["state_regions"]), (200, "mod", ["STATE_SOUTH"]))
        self.assertEqual(body["icon"], "gfx/ore.dds")

    def test_an_unknown_trait_is_a_404_with_a_suggestion(self):
        status, body = self.request("/state-traits/state_trait_peak")
        self.assertEqual(status, 404)
        self.assertIn("state_trait_peaks", body["did_you_mean"])

    def test_modifier_query_lists_the_traits_carrying_a_field(self):
        status, body = self.request("/state-traits?modifier=state_construction_mult")
        self.assertEqual((status, body["count"], body["modifier"]), (200, 2, "state_construction_mult"))
        rows = {r["trait"]: r for r in body["traits"]}
        self.assertEqual(rows["state_trait_cold"]["value"], -0.1)
        self.assertEqual(rows["state_trait_cold"]["state_regions"], 2)
        # Only a technology_modifier carries it: no base value, and the block says which technology.
        self.assertIsNone(rows["state_trait_peaks"]["value"])
        self.assertEqual(rows["state_trait_peaks"]["technology_modifier"],
                         [{"technologies": ["dynamite"], "value": 0.05}])

    def test_the_listing_names_traits_a_region_carries_that_nothing_defines(self):
        status, body = self.request("/state-traits")
        self.assertEqual((status, body["count"]), (200, 3))
        self.assertEqual(body["undefined_traits"], {"state_trait_gone": ["STATE_SOUTH"]})


class RepoStateTraitTests(unittest.TestCase):
    """The committed snapshot and the mod's own files."""

    def test_the_snapshot_holds_vanillas_state_traits(self):
        self.assertIn("State Traits", VANILLA_COMMON_DIRS)
        data = vanilla_parsed.load().data["State Traits"]
        self.assertIn("state_trait_malaria", data)
        self.assertGreater(len(data), 200)

    def test_every_trait_a_mod_region_carries_is_defined(self):
        import state_history
        snapshot = vanilla_parsed.load()
        dirs = {"State Traits": os.path.join(REPO, "common", "state_traits")}
        traits = ModState(dirs, dirs, vanilla_data=snapshot.data).get_data("State Traits")
        regions = state_history.state_regions(os.path.join(REPO, *state_history.STATE_REGIONS_REL_DIR.split("/")))
        carried = {t for region in regions.values() for t in region["traits"]}
        self.assertGreater(len(carried), 100)
        self.assertEqual(sorted(carried - set(traits)), [])


if __name__ == "__main__":
    unittest.main()
