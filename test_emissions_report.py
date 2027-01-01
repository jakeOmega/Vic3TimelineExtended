"""Tests for scripts/analysis/emissions_report.py (emissions by sector and country from a plain-text save)."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "analysis"))
import emissions_report as er  # noqa: E402

SAVE = """SAV01
meta_data={
	game_date=2026.4.1
}
country_manager={
	database={
0={	definition="GER"
}
7={
	definition="CHI"
}
	}
}
states={
	database={
1={
	country=0
	variables={
		data={ {
				flag=gw_state_emis
				tick=0
				data={
					type=value
					identity=150000
				}
			} }
	}
}
2={
	country=7
	variables={
		data={ {
				flag=other
				data={
					type=value
					identity=900000
				}
			} {
				flag=gw_state_emis
				data={
					type=value
					identity=450000
				}
			} }
	}
}
	}
}
building_manager={
	database={
10={
	building=building_power_plant
	levels=900
	state=2
	staffing=500
	throughput=1.5
	production_methods={ "pm_coal" "pm_manual" }
}
11={
	building=building_livestock_ranch
	levels=100
	state=1
	staffing=100
	production_methods={ "pm_ranch" }
}
12={
	building=building_power_plant
	state=4294967295
	staffing=100
	production_methods={ "pm_coal" }
}
	}
}
"""


def method(name, amount, modifier="state_greenhouse_gas_emissions_add"):
    return f"{name} = {{\n\tstate_modifiers = {{ workforce_scaled = {{ {modifier} = {amount} }} }}\n}}\n"


class EmissionsReportTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def methods(self, **folders):
        for folder, text in folders.items():
            (self.root / folder).mkdir()
            (self.root / folder / "a.txt").write_text(text, encoding="utf-8-sig")
        return er.method_emissions([self.root / folder for folder in folders])

    def test_staffed_levels_and_throughput_price_each_building(self):
        path = self.root / "save.v3"
        path.write_text(SAVE)
        result = er.report(path, {"pm_coal": 4, "pm_ranch": 3})
        self.assertEqual(result["snapshot"], {"GER": 1.5, "CHI": 4.5})
        self.assertEqual(result["sectors"], {"electricity": {"CHI": 3.0}, "farms": {"GER": 0.3}})
        printed = er.render(result, 3)
        self.assertIn("2026", printed)
        self.assertEqual(er.share(result["snapshot"], "EU"), 25)

    def test_an_inject_adds_and_a_later_copy_replaces(self):
        amounts = self.methods(
            main=method("INJECT:pm_a", 2) + method("pm_b", 1) + method("INJECT:pm_b", 3, er.PROCESS_MODIFIER)
            + "# " + method("pm_c", 9).replace("\n", " ") + "\n",
            start=method("REPLACE:pm_a", 2) + method("INJECT:pm_b", -0.5))
        self.assertEqual(amounts, {"pm_a": 2, "pm_b": 3.5})

    def test_the_mods_own_methods_are_read(self):
        amounts = er.method_emissions([er.ROOT / "common/production_methods"])
        self.assertEqual(amounts["pm_modern_coal-fired_plant"], 4)
        self.assertGreater(len(amounts), 200)

    def test_sectors(self):
        for building, name in {"building_power_plant": "electricity", "building_rice_farm": "farms",
                               "building_iron_mine": "other mines", "building_coal_mine": "coal and oil fields",
                               "building_steel_mill": "steel", "building_glassworks": "other industry"}.items():
            self.assertEqual(er.sector(building), name)


if __name__ == "__main__":
    unittest.main()
