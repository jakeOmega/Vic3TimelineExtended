---
description: Build, rework or detail one of the mod's own 3D ship models (GitHub issue #2228) in headless Blender, from the model script to the owner's in-game look. Use whenever the user asks for a ship model or a 3D model for a ship type, the next model of #2228 (modern destroyer, cruiser, submarine, carrier, missile capital ship, amphibious ship), more detail or larger turrets on a model, or mentions `scripts/ship_models/`, `build_ship_model.py`, `gen_fleet_entities.py`'s MODELS, io_pdx_mesh, a `.mesh` file or a navy `.asset`.
---

# Building a ship model

The procedure and the reference are `docs/guides/ship_models.md`; read it whole first. Its "What a finished model looks like" section is the owner's bar, and the steps below follow its "Adding a model".

## Ask the owner first

- **Which model comes next**, and **which ship types take it**. The issue's grouping table is a proposal. Template mismatches (`stealth_battlecruiser` clones the dreadnought) are the owner's call.
- Nothing else needs asking: the guide settles names, budget, scale, motion and module levels.

## Build

1. **Measure the vanilla template.** Run `python3 scripts/ship_models/pdx_mesh_names.py <vanilla mirror>/game/gfx/models/military/navy_modular/<class>/*.mesh` (the mirror is `vanilla_source_repo_path`) for its triangles per LOD, length, locators and yaws, and `--damage-uv <hull.mesh>` for its damage UV layout. Then read its block in vanilla's `01_fleet_entities.txt`.
2. **Write the model module** in `scripts/ship_models/models/`. `blender_build.py`'s docstring is the contract; `destroyer_modern.py` is the example. Add any new attachments to `weapons_modern.py`, and add a `TARGETS` row to `build_ship_model.py`.
3. **Write the `.asset`** from the destroyer's before the first preview, which reads it.
4. **Build and review.** Run `<main checkout>/.venv/bin/python scripts/ship_models/build_ship_model.py <target> --preview`, then read every preview as the guide's "Reviewing the previews" says, rendering vanilla's template beside it. Repeat until the model holds up beside vanilla's ship of the class and stays within the triangle budget. An in-game look costs the owner a launch; previews cost a minute.
5. **Wire it** through `MODELS` and `SHIPS` in `gen_fleet_entities.py`, and run the generator.

## Check and deliver

- Run `test_ship_models.py` and `scripts/preflight.py --quick` (timeouts as CLAUDE.md gives them).
- Deploy by copying the model folders and the fleet file, as the guide's step 9 says. Then add a section to `docs/testing/ship-models-playtest.md`, open the PR ("Part of #2228", Player guide: below the guide's level of detail), and ask the owner to look.
- Record the owner's verdict in the play-test list. Put anything that broke, and the numbers, in the guide's "What broke, and the numbers".

## Engine facts to keep straight

- Textures are found by file name anywhere under `gfx/models/`: every mod texture needs a `te_` name.
- A `meshsettings` name that the mesh lacks, a locator that an `attach` names but the mesh lacks, or LOD switches that disagree all fail without a word. `test_ship_models.py` catches each one.
- A dump's `tri[N]` is three indices per triangle. `pdx_mesh_names.py` already divides.
