# Consumer industry methods: play-test

New production methods for Textile Mills, Furniture Manufactories and Food Industries, and a larger output for Programmable Food Synthesis (a Workshop request, 2026-11-25; `docs/systems/mod_systems/production_methods.md` § Consumer industries). `test_consumer_industry_methods.py` checked them offline: their technologies, the ladders, the gates on the other groups and every combination's staff. What the game shows, and what the AI picks, were not checked.

## How to run

Start a new game and console-research to the late game: Arc Welding (era 5) for Tubular Steel Furniture; Modern Chemical Processes, Stainless Steel Mass Production and Art Deco Architecture (era 6) for Permanent Press, Industrial Fermentation and Modern Design Furniture; Plastic Mass Production (era 7) for Molded Plywood and Plastics; Computer-Aided Design (era 8) for Computerized Cutting and Flat-Pack Furniture; Biotechnology and E-Commerce (era 9) for Enzymatic Processing, Engineered Yeast and Made-to-Order Furniture; Additive Manufacturing (era 10) for Whole-Garment Knitting; Synthetic Biology (era 11) for Bio-Composite Panels, Precision Fermentation and Molecular Spirits; Programmable Matter (era 13) to compare the top tiers. Build or find a Textile Mill, a Furniture Manufactory and a Food Industry.

## Does the AI distill? (2026-12-24)

Rye farms' Modern and Designed Potatoes now make 10 and 15 liquor a level, not 45 and 90, so that the distilleries can sell theirs (`docs/systems/mod_systems/production_methods.md` § "Liquor from farms and distilleries"). Nothing in the game shows whether AI countries took it up. In a save from era 9 or later, a year or more after this change: `python3 scripts/analysis/save_country_probe.py <save> --buildings food_industry --json`, and count the levels without `pm_disabled_distillery`. On the 2043 save it was 231 of 9,468.

## Does the AI buy services? (2026-12-31)

Twelve industries can take a Business Services contract from era 6 (`docs/systems/mod_systems/production_methods.md` § "Business services"). It should be taken where services are cheap and left where they are dear, and the game shows neither. In a save from era 7 or later, a year or more after this change, run `python3 scripts/analysis/save_country_probe.py <save> --buildings steel_mill --json` for a rich country and a poor one. Expect contracts mostly in the rich one. If the poor one's factories hold them with services near £60, the AI keeps a contract too long, and the extra goods need cutting so that it breaks even nearer £35.
