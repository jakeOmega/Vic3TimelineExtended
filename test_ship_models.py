"""The mod's own ship models (issue #2228): the .mesh, .asset and fleet entity files agree.

The engine says nothing when they don't. A ``meshsettings`` name the .mesh lacks leaves
that part undrawn; an ``attach`` on a locator the base mesh lacks drops the attachment; a
fire event on a node the weapon's mesh lacks fires from nowhere; a texture name that
resolves to no file draws the part untextured. These tests read the binary meshes with
scripts/ship_models/pdx_mesh_names.py and check them against the .asset files and the
MODELS table of scripts/generators/gen_fleet_entities.py, which writes the fleet blocks.
"""

import importlib.util
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAVY = ROOT / "gfx" / "models" / "military" / "navy_modular"
GENERATOR = ROOT / "scripts" / "generators" / "gen_fleet_entities.py"
GENERATED = ROOT / "gfx" / "map" / "fleet_entities" / "02_extra_fleet_entities.txt"
GENERATED_VFX = NAVY / "te_ship_vfx" / "te_ship_vfx.asset"

sys.path.insert(0, str(ROOT / "scripts" / "ship_models"))
from pdx_mesh_names import mesh_names  # noqa: E402


def load_generator():
    spec = importlib.util.spec_from_file_location("gen_fleet_entities", GENERATOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules["gen_fleet_entities"] = module  # dataclasses resolve their module by name
    spec.loader.exec_module(module)
    return module


GEN = load_generator()


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def top_blocks(text, key):
    """Bodies of the `key = { ... }` blocks at the top level of text."""
    out, depth, i = [], 0, 0
    opener = re.compile(rf"\b{re.escape(key)}\s*=\s*\{{")
    while i < len(text):
        if depth == 0:
            m = opener.match(text, i)
            if m:
                j, d = m.end() - 1, 0
                while True:
                    d += {"{": 1, "}": -1}.get(text[j], 0)
                    if d == 0:
                        break
                    j += 1
                out.append(text[m.end():j])
                i = j + 1
                continue
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return out


def field(body, key):
    m = re.search(rf'\b{key}\s*=\s*"([^"]+)"', body)
    return m.group(1) if m else None


def mod_ship_assets():
    """pdxmesh and entity definitions in the mod's own navy_modular folders."""
    pdxmeshes, entities = {}, {}
    for asset in sorted(NAVY.glob("te_*/*.asset")):
        text = strip_comments(asset.read_text(encoding="utf-8-sig"))
        for body in top_blocks(text, "pdxmesh"):
            head = body.split("meshsettings")[0]
            pdxmeshes[field(head, "name")] = dict(
                asset=asset,
                file=asset.parent / field(head, "file"),
                meshsettings={field(ms, "name"): ms for ms in top_blocks(body, "meshsettings")},
                lod_percentages=[float(p) for _, p in sorted(
                    (int(i), p) for i, p in re.findall(r"\bindex\s*=\s*(\d+)\s+percent\s*=\s*([\d.]+)", head))],
            )
        for body in top_blocks(text, "entity"):
            entities[field(body, "name")] = dict(
                asset=asset, pdxmesh=field(body, "pdxmesh"),
                nodes=set(re.findall(r'\bnode\s*=\s*"([^"]+)"', body)),
                # a VFX entity has no mesh: its events fire from locators it defines itself
                locators=set(re.findall(r'\blocator\s*=\s*\{\s*name\s*=\s*"([^"]+)"', body)),
            )
    return pdxmeshes, entities


PDXMESHES, ENTITIES = mod_ship_assets()


class ApplyModelTest(unittest.TestCase):
    BLOCK = (
        "ship_type_x = {\n"
        "    ship_type = ship_type_x\n"
        "\tmotion_intensity = 0.7\n"
        "\tmax_wind_lean = 3\n"
        '\tentity = "destroyer_base_entity"\n'
        '\tflagship_signalflags_entity = "destroyer_signalflags_01_entity"\n'
        "\tlocator = {\n\t\tname = loc_foam\n\t\tposition = { 0.0 0.03 0.0 }\n\t}\n"
        "\t# VFX entity for states: 'miss'\n"
        '\tvfx_entity = {\n\t\tentity = "vfx_ship_water_miss_entity"\n\t\tlocator = loc_foam\n\t}\n'
        "\n\t# Propulsion uses the entity based on Range modification\n"
        '\tmodification = {\n\t\tname = funnel\n\t\tslot_type = ship_mod_slot_range\n'
        '\t\tentity = "funnel_a"\n\t}\n'
        "\n\t# Armour\n"
        '\tattach = {\n\t\tlocator = root\n\t\tslot_type = ship_mod_slot_armor\n'
        '\t\tmodification = { entity = "hull_a" }\n\t}\n'
        "\t# Guns\n"
        '\tattach = {\n\t\tlocator = gun_1\n\t\tslot_type = ship_mod_slot_guns\n'
        '\t\tmodification = { entity = "gun_a" fire_angle = 90 }\n\t}\n'
        "}"
    )

    def test_swaps_entity_motion_and_attach_blocks(self):
        model = GEN.Model(
            entity="te_new_base_entity", motion_intensity=0.5, max_wind_lean=1,
            attach=(GEN.Attach("root", "ship_mod_slot_armor", ("te_hull",) * 3),
                    GEN.Attach("gun_x", "ship_mod_slot_guns", (None, GEN.Weapon("te_gun", fire_angle=-90),
                                                                GEN.Weapon("te_gun", disabled=True)))),
        )
        out = GEN.apply_model(self.BLOCK, model)
        self.assertIn('entity = "te_new_base_entity"', out)
        self.assertNotIn("destroyer_base_entity", out)
        self.assertNotIn("signalflags", out)
        self.assertNotIn("hull_a", out)
        self.assertNotIn("gun_a", out)
        self.assertNotIn("funnel", out)  # the named modification block and its comment go too
        self.assertNotIn("Propulsion", out)
        self.assertNotIn("# Armour", out)
        self.assertNotIn("# Guns", out)
        self.assertIn("motion_intensity = 0.5", out)
        self.assertIn("max_wind_lean = 1", out)
        self.assertIn("# VFX entity for states: 'miss'", out)  # untouched fields keep their comments
        self.assertIn('vfx_entity = {\n\t\tentity = "vfx_ship_water_miss_entity"', out)
        self.assertEqual(out.count('modification = { entity = "te_hull" }'), 3)
        self.assertIn("modification = { }", out)
        self.assertIn('modification = { entity = "te_gun" fire_angle = -90 }', out)
        self.assertIn('modification = { entity = "te_gun" disabled = yes }', out)
        self.assertEqual(out.count("{"), out.count("}"))
        self.assertTrue(out.startswith("ship_type_x = {") and out.endswith("}"))


class ModelTableTest(unittest.TestCase):
    def test_rows_name_known_models_and_every_model_is_used(self):
        used = {row[2] for row in GEN.SHIPS if len(row) > 2}
        self.assertLessEqual(used, set(GEN.MODELS), "a SHIPS row names a model MODELS lacks")
        self.assertEqual(set(GEN.MODELS) - used, set(), "a model no SHIPS row uses")

    def test_attach_levels_match_the_slots(self):
        for key, model in GEN.MODELS.items():
            for a in model.attach:
                # every vanilla slot has light, medium and high; the engine wants one entry per level
                self.assertEqual(len(a.levels), 3, f"{key}: {a.locator} needs one entry per modification level")


class ModelFilesTest(unittest.TestCase):
    def entity_mesh(self, entity):
        self.assertIn(entity, ENTITIES, f"no .asset under {NAVY.relative_to(ROOT)}/te_*/ defines {entity}")
        pdxmesh = ENTITIES[entity]["pdxmesh"]
        self.assertIn(pdxmesh, PDXMESHES, f"{entity} names pdxmesh {pdxmesh}, which no mod .asset defines")
        return PDXMESHES[pdxmesh]

    def test_meshsettings_match_the_mesh(self):
        self.assertTrue(PDXMESHES, "no mod ship assets found")
        for name, pm in PDXMESHES.items():
            self.assertTrue(pm["file"].is_file(), f"{name}: {pm['file'].relative_to(ROOT)} is missing")
            in_mesh = set(mesh_names(pm["file"])["meshes"])
            self.assertEqual(set(pm["meshsettings"]), in_mesh,
                             f"{name}: meshsettings names must equal the mesh's sub-meshes")

    def test_lod_switches_match_the_mesh(self):
        """The .asset's lod_percentages repeat the mesh's lodperc, and every LOD the mesh has
        below 0 gets a switch (the exporter writes lodperc from blender_kit.export's argument)."""
        for name, pm in PDXMESHES.items():
            names = mesh_names(pm["file"])
            self.assertEqual(pm["lod_percentages"], names["lodperc"],
                             f"{name}: lod_percentages must equal the mesh's lodperc")
            levels = {int(m.group(1)) for n in names["meshes"] if (m := re.search(r"\|LOD_(\d+)\|", n))}
            self.assertEqual(len(names["lodperc"]), max(levels, default=0),
                             f"{name}: one LOD switch per level above LOD 0")

    def test_attach_locators_and_entities_exist(self):
        for key, model in GEN.MODELS.items():
            base = self.entity_mesh(model.entity)
            locators = set(mesh_names(base["file"])["locators"])
            for a in model.attach:
                self.assertIn(a.locator, locators, f"{key}: no locator {a.locator} in {base['file'].name}")
                for level in a.levels:
                    if level is None:
                        continue
                    entity = level if isinstance(level, str) else level.entity
                    if entity.startswith("te_"):
                        self.entity_mesh(entity)

    def test_fire_events_name_a_locator(self):
        for entity, e in ENTITIES.items():
            if not e["nodes"]:
                continue
            if e["pdxmesh"] is None:
                locators = e["locators"]
            else:
                locators = set(mesh_names(PDXMESHES[e["pdxmesh"]]["file"])["locators"])
            self.assertLessEqual(e["nodes"], locators, f"{entity}: an event names a node it lacks")

    def test_fleet_blocks_name_defined_vfx_entities(self):
        """A damage VFX entity of the mod's own (a model's `damage` points) is defined in te_ship_vfx.asset."""
        named = set(re.findall(r'\bentity\s*=\s*"(te_\w+_vfx_entity)"', GENERATED.read_text(encoding="utf-8-sig")))
        for entity in named:
            self.assertIn(entity, ENTITIES, f"the fleet file names {entity}, which no mod .asset defines")
            self.assertTrue(ENTITIES[entity]["locators"], f"{entity} defines no locators")
        expected = {name for model in GEN.MODELS.values() if model.damage for name in GEN.vfx_names(model).values()}
        self.assertEqual(named, expected)

    def test_every_model_places_its_damage_fires(self):
        """The template's damage fires burn at 1900s deck heights, inside a modern superstructure
        (the destroyer's bridge): every model sets its own points, the same for every ship type on
        the model, since its VFX entities are shared by stem."""
        by_stem = {}
        for name, model in GEN.MODELS.items():
            self.assertIsNotNone(model.damage, f"{name}: add the model's points to DAMAGE")
            by_stem.setdefault(model.stem, set()).add(model.damage)
        for stem, points in by_stem.items():
            self.assertEqual(len(points), 1, f"the ship types on {stem} disagree on its damage points")

    def test_every_preview_fit_is_one_the_game_draws(self):
        """Each `VARIANTS` fit of a ship module, which `--preview` renders, is what some MODELS entry on that
        model's base mounts at the high level, so the previews show what the game will."""
        models_dir = ROOT / "scripts" / "ship_models" / "models"
        sys.path.insert(0, str(models_dir))
        try:
            for path in sorted(models_dir.glob("*.py")):
                module = importlib.import_module(path.stem)
                if not hasattr(module, "VARIANTS"):
                    continue
                fits = []
                for model in GEN.MODELS.values():
                    if model.entity != f"{module.NAME}_base_entity":
                        continue
                    fits.append({a.locator: a.levels[2].entity.removesuffix("_entity")
                                 for a in model.attach if a.locator != "root" and a.levels[2]})
                for variant, fit in module.VARIANTS.items():
                    self.assertIn(dict(fit), fits, f"{path.stem} VARIANTS[{variant!r}] matches no MODELS "
                                  f"entry's high level on {module.NAME}")
        finally:
            sys.path.remove(str(models_dir))

    def test_every_ship_type_has_a_model(self):
        """Every ship type of the mod has a model of its own (#2228)."""
        self.assertEqual([row[0] for row in GEN.SHIPS if len(row) < 3], [])

    def test_own_textures_exist_with_sides_a_multiple_of_four(self):
        for name, pm in PDXMESHES.items():
            for body in pm["meshsettings"].values():
                for tex in re.findall(r'"([^"]+\.dds)"', body):
                    if not tex.startswith("te_"):
                        continue  # vanilla's (flag, damage decals): the engine finds them by name
                    path = pm["asset"].parent / tex
                    self.assertTrue(path.is_file(), f"{name}: {tex} is missing")
                    head = path.read_bytes()[:20]
                    self.assertEqual(head[:4], b"DDS ")
                    height, width = struct.unpack_from("<II", head, 12)
                    self.assertEqual((width % 4, height % 4), (0, 0), f"{tex}: {width}x{height}")


class GeneratedFileTest(unittest.TestCase):
    def test_fleet_entities_file_is_current(self):
        if not GEN.VANILLA.is_file():
            self.skipTest("no vanilla mirror (vanilla_source_repo_path)")
        expected = GEN.render(GEN.VANILLA.read_text(encoding="utf-8-sig"))
        self.assertEqual(GENERATED.read_text(encoding="utf-8-sig"), expected,
                         "re-run scripts/generators/gen_fleet_entities.py")

    def test_damage_vfx_file_is_current(self):
        if not (GEN.VANILLA.is_file() and GEN.VANILLA_VFX.is_file()):
            self.skipTest("no vanilla mirror (vanilla_source_repo_path)")
        expected = GEN.render_vfx(GEN.VANILLA.read_text(encoding="utf-8-sig"),
                                  GEN.VANILLA_VFX.read_text(encoding="utf-8-sig"))
        self.assertEqual(GENERATED_VFX.read_text(encoding="utf-8-sig"), expected,
                         "re-run scripts/generators/gen_fleet_entities.py")


if __name__ == "__main__":
    unittest.main()
